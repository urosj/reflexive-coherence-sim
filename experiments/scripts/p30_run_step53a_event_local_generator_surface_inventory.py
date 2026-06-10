#!/usr/bin/env python3
"""P30 Step 53A: inventory event-local generator surfaces from existing rows."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
import sys

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52ZH_SUMMARY = (
    ROOT
    / "outputs/p30/step52zh-step52-closure-and-method-update-v1"
    / "p30_step52zh_step52_closure_and_method_update_summary.json"
)
SOURCE_MASKS = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1/prepare_search/source/source_masks.npz"
OUT_ROOT = ROOT / "outputs/p30/step53a-event-local-generator-surface-inventory-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53a_event_local_generator_surface_inventory_summary_v1.json"


INTRO = """\
Step 53A begins the selective event-local generator search.

Step 52 closed broad C snapshot, broad coupled-context state, and broad
first-difference transition signatures. The retained missing object is a
selective event-local coupled-context generator. 53A therefore does not run
CUDA and does not tune a state signature. It inventories endogenous event
surfaces in the existing native trajectory and asks which ones are local
enough and coupled enough to deserve a discriminant test.
"""


MASK_KEY = "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_union_mask"
CONTEXT_KEYS = [
    "global_peak_c",
    "high_structured_mass",
    "support_fraction_of_high_structured_mass",
    "near_fraction_of_high_structured_mass",
    "jmag_support_mean",
    "grad_support_mean",
    "k_trace_support_mean",
    "rb_trace_support_mean",
    "g_frob_support_mean",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inventory event-local generator surfaces in the Step 52E native run.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52zh-summary", type=Path, default=SOURCE_52ZH_SUMMARY)
    parser.add_argument("--source-masks", type=Path, default=SOURCE_MASKS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53a_event_local_generator_surface_inventory")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--local-event-max-count", type=int, default=8)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _baseline_run(summary_52e: dict[str, Any]) -> dict[str, Any]:
    for row in summary_52e.get("prepare_runs") or []:
        if row.get("load_id") == "52E_baseline_exact_c0_ring6_cap30":
            return row
    raise ValueError("52E baseline prepare run not found")


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): int(index) for index, step in enumerate(steps.tolist())}


def _field_at(fields: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray:
    idx = _index_by_step(fields[f"{key}__steps"])
    return np.asarray(fields[key][idx[int(step)]], dtype=np.float64)


def _mean(values: np.ndarray, mask: np.ndarray) -> float:
    return float(np.mean(values[mask]))


def _load_field_cache(fields: np.lib.npyio.NpzFile) -> dict[str, Any]:
    keys = [
        "post_core_pre_closure__C_field",
        "post_J_postclamp__J_mag_field",
        "post_gradC__gradC_dx_field",
        "post_gradC__gradC_dy_field",
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_yy_field",
        "post_K_raw__T_rb_trace_field",
        "post_g_postblend__G_frob_field",
        "post_core_pre_closure__spark_interface_mask_field",
    ]
    return {
        key: {
            "values": np.asarray(fields[key]),
            "index": _index_by_step(fields[f"{key}__steps"]),
        }
        for key in keys
    }


def _cached_field(cache: dict[str, Any], key: str, step: int) -> np.ndarray:
    item = cache[key]
    return np.asarray(item["values"][item["index"][int(step)]])


def _context_row(cache: dict[str, Any], step: int, union: np.ndarray, near: np.ndarray, background: float) -> dict[str, Any]:
    c = _cached_field(cache, "post_core_pre_closure__C_field", step)
    high = np.clip(c - background, 0.0, None)
    jmag = _cached_field(cache, "post_J_postclamp__J_mag_field", step)
    gx = _cached_field(cache, "post_gradC__gradC_dx_field", step)
    gy = _cached_field(cache, "post_gradC__gradC_dy_field", step)
    grad = np.sqrt(gx * gx + gy * gy)
    k_trace = _cached_field(cache, "post_K_raw__K_raw_xx_field", step) + _cached_field(
        cache, "post_K_raw__K_raw_yy_field", step
    )
    rb_trace = _cached_field(cache, "post_K_raw__T_rb_trace_field", step)
    g_frob = _cached_field(cache, "post_g_postblend__G_frob_field", step)
    spark = _cached_field(cache, "post_core_pre_closure__spark_interface_mask_field", step)
    high_total = float(np.sum(high)) + 1e-12
    return {
        "step": int(step),
        "global_peak_c": float(np.max(c)),
        "support_peak_c": float(np.max(c[union])),
        "global_mean_c": float(np.mean(c)),
        "support_mean_c": float(np.mean(c[union])),
        "high_structured_mass": float(np.sum(high)),
        "high_pixel_count": int(np.count_nonzero(c > background)),
        "support_fraction_of_high_structured_mass": float(np.sum(high[union]) / high_total),
        "near_fraction_of_high_structured_mass": float(np.sum(high[near]) / high_total),
        "jmag_support_mean": _mean(jmag, union),
        "grad_support_mean": _mean(grad, union),
        "k_trace_support_mean": _mean(k_trace, union),
        "rb_trace_support_mean": _mean(rb_trace, union),
        "g_frob_support_mean": _mean(g_frob, union),
        "spark_interface_support_fraction": float(np.mean(spark[union] > 0.0)),
        "spark_interface_near_fraction": float(np.mean(spark[near] > 0.0)),
    }


def _relative_delta(after: float, before: float) -> float:
    return float((after - before) / (abs(after) + abs(before) + 1e-9))


def _transition_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    ordered = sorted(rows, key=lambda item: int(item["step"]))
    for before, after in zip(ordered, ordered[1:]):
        if int(after["step"]) - int(before["step"]) != 5:
            continue
        deltas = {f"relative_delta_{key}": _relative_delta(float(after[key]), float(before[key])) for key in CONTEXT_KEYS}
        context_norm = float(np.sqrt(mean(value * value for value in deltas.values())))
        out.append(
            {
                "from_step": int(before["step"]),
                "to_step": int(after["step"]),
                "mid_step": int((int(before["step"]) + int(after["step"])) / 2),
                **deltas,
                "context_change_norm": context_norm,
                "carrier_expansion_delta": float(
                    deltas["relative_delta_near_fraction_of_high_structured_mass"]
                    - deltas["relative_delta_support_fraction_of_high_structured_mass"]
                ),
            }
        )
    return out


def _parse_hook_stream(path: Path) -> tuple[dict[int, dict[str, Any]], dict[int, dict[str, Any]]]:
    post: dict[int, dict[str, Any]] = {}
    closure: dict[int, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        stage = row.get("stage")
        step = row.get("step")
        if step is None:
            continue
        if stage == "post_core_pre_closure":
            post[int(step)] = row
        elif stage == "post_closure":
            closure[int(step)] = row
    return post, closure


def _contiguous_groups(steps: list[int], gap: int = 10) -> list[list[int]]:
    if not steps:
        return []
    groups = [[steps[0]]]
    for step in steps[1:]:
        if step - groups[-1][-1] <= gap:
            groups[-1].append(step)
        else:
            groups.append([step])
    return groups


def _nearest_transition_step(step: int, transitions: list[dict[str, Any]]) -> int:
    return int(min(transitions, key=lambda row: abs(int(row["to_step"]) - int(step)))["to_step"])


def _local_maxima(values_by_step: dict[int, float], *, top_n: int) -> list[int]:
    steps = sorted(values_by_step)
    peaks: list[tuple[float, int]] = []
    for idx, step in enumerate(steps):
        value = values_by_step[step]
        prev_value = values_by_step[steps[idx - 1]] if idx > 0 else float("-inf")
        next_value = values_by_step[steps[idx + 1]] if idx + 1 < len(steps) else float("-inf")
        if value >= prev_value and value >= next_value:
            peaks.append((value, step))
    return [step for _, step in sorted(peaks, reverse=True)[:top_n]]


def _build_surfaces(
    post: dict[int, dict[str, Any]],
    closure: dict[int, dict[str, Any]],
    transitions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    sampled = sorted(step for step in post if step % 10 == 0)
    eligible = [
        step
        for step in sampled
        if bool(post[step].get("appendix_c_split_execution_eligible"))
        or post[step].get("appendix_c_split_reason") == "execution_gate_pass_prepare_only"
    ]
    eligible_groups = _contiguous_groups(eligible, gap=10)
    onset = [group[0] for group in eligible_groups]
    loss = [group[-1] + 10 for group in eligible_groups if group[-1] + 10 in post]
    domain = [step for step, row in post.items() if bool(row.get("homeostat_enabled")) and step % 10 == 0]
    late_birth = [
        step for step, row in closure.items() if float(row.get("closure_births") or 0.0) > 0.0 and step >= 50
    ]
    all_birth = [step for step, row in closure.items() if float(row.get("closure_births") or 0.0) > 0.0]
    spark_values = {
        step: float(row.get("spark_proxy_interface_concentration") or 0.0)
        for step, row in post.items()
        if step % 10 == 0
    }
    candidate_values = {
        step: float(row.get("normal_form_authoritative_candidate_count") or 0.0)
        for step, row in post.items()
        if step % 10 == 0
    }
    transition_by_to = {int(row["to_step"]): row for row in transitions}
    j_jump = sorted(
        transition_by_to,
        key=lambda step: transition_by_to[step]["relative_delta_jmag_support_mean"],
        reverse=True,
    )[:6]
    rb_jump = sorted(
        transition_by_to,
        key=lambda step: abs(float(transition_by_to[step]["relative_delta_rb_trace_support_mean"])),
        reverse=True,
    )[:6]
    k_drop = sorted(
        transition_by_to,
        key=lambda step: transition_by_to[step]["relative_delta_k_trace_support_mean"],
    )[:6]
    carrier_shift = sorted(
        transition_by_to,
        key=lambda step: transition_by_to[step]["carrier_expansion_delta"],
        reverse=True,
    )[:6]
    return [
        {"surface_id": "split_eligibility_onset", "kind": "appendix_c_split", "steps": onset},
        {"surface_id": "split_eligible_bands", "kind": "appendix_c_split", "steps": eligible},
        {"surface_id": "split_eligibility_loss", "kind": "appendix_c_split", "steps": loss},
        {"surface_id": "domain_homeostat_update", "kind": "domain_homeostat", "steps": domain},
        {"surface_id": "late_closure_birth", "kind": "closure_identity", "steps": late_birth},
        {"surface_id": "all_closure_birth", "kind": "closure_identity", "steps": all_birth},
        {"surface_id": "spark_interface_concentration_peak", "kind": "spark_proxy", "steps": _local_maxima(spark_values, top_n=6)},
        {"surface_id": "normal_form_candidate_count_peak", "kind": "normal_form", "steps": _local_maxima(candidate_values, top_n=6)},
        {"surface_id": "support_j_flux_jump", "kind": "field_transition", "steps": j_jump},
        {"surface_id": "support_readback_trace_jump", "kind": "field_transition", "steps": rb_jump},
        {"surface_id": "support_k_trace_drop", "kind": "field_transition", "steps": k_drop},
        {"surface_id": "carrier_support_to_near_shift", "kind": "field_transition", "steps": carrier_shift},
    ]


def _score_surface(surface: dict[str, Any], transitions: list[dict[str, Any]], q75_context: float, args: argparse.Namespace) -> dict[str, Any]:
    steps = sorted(set(int(step) for step in surface["steps"]))
    mapped_to_steps = sorted(set(_nearest_transition_step(step, transitions) for step in steps))
    by_to = {int(row["to_step"]): row for row in transitions}
    mapped = [by_to[step] for step in mapped_to_steps if step in by_to]
    groups = _contiguous_groups(steps, gap=10)
    longest_group = max((len(group) for group in groups), default=0)
    event_local = len(steps) <= int(args.local_event_max_count) and longest_group <= 4
    mean_context = mean(float(row["context_change_norm"]) for row in mapped) if mapped else 0.0
    max_context = max((float(row["context_change_norm"]) for row in mapped), default=0.0)
    mean_carrier_shift = mean(float(row["carrier_expansion_delta"]) for row in mapped) if mapped else 0.0
    ca1_overlap = [step for step in steps if 150 <= step <= 190]
    late_overlap = [step for step in steps if 260 <= step <= 320]
    if event_local and max_context >= q75_context and late_overlap:
        classification = "candidate_event_local_generator_surface"
    elif event_local and max_context >= q75_context:
        classification = "event_local_context_shift_not_late_specific"
    elif not event_local and max_context >= q75_context:
        classification = "broad_event_context_shift_not_selective"
    elif event_local:
        classification = "event_local_without_strong_coupled_context_shift"
    else:
        classification = "broad_event_surface_not_selective"
    return {
        **surface,
        "steps": steps,
        "mapped_transition_to_steps": mapped_to_steps,
        "group_count": len(groups),
        "groups": groups,
        "step_count": len(steps),
        "longest_group_len": longest_group,
        "event_local": event_local,
        "mean_context_change_norm": float(mean_context),
        "max_context_change_norm": float(max_context),
        "mean_carrier_expansion_delta": float(mean_carrier_shift),
        "ca1_overlap_steps": ca1_overlap,
        "late_overlap_steps": late_overlap,
        "classification": classification,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_52e = _load_json(args.source_52e_summary)
    summary_52zh = _load_json(args.source_52zh_summary)
    baseline = _baseline_run(summary_52e)
    fields = np.load(ROOT / str(baseline["field_dump"]))
    masks = np.load(args.source_masks if args.source_masks.is_absolute() else ROOT / args.source_masks)
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    field_cache = _load_field_cache(fields)
    field_steps = sorted(int(step) for step in fields["post_core_pre_closure__C_field__steps"].tolist())
    rows = [_context_row(field_cache, step, union, near, float(args.background)) for step in field_steps]
    transitions = _transition_rows(rows)
    q75_context = float(np.quantile([row["context_change_norm"] for row in transitions], 0.75))
    post, closure = _parse_hook_stream(ROOT / str(baseline["hook_stream"]))
    raw_surfaces = _build_surfaces(post, closure, transitions)
    surfaces = [_score_surface(surface, transitions, q75_context, args) for surface in raw_surfaces]
    surfaces = sorted(
        surfaces,
        key=lambda row: (
            row["classification"] != "candidate_event_local_generator_surface",
            -float(row["max_context_change_norm"]),
            row["step_count"],
        ),
    )
    candidate_surfaces = [row for row in surfaces if row["classification"] == "candidate_event_local_generator_surface"]
    if candidate_surfaces:
        overall_class = "event_local_generator_surface_candidates_found"
        verdict = "step53a_event_local_generator_surface_candidates_found_non_promoting"
    elif any(row["classification"] == "event_local_context_shift_not_late_specific" for row in surfaces):
        overall_class = "event_local_context_shift_present_not_late_specific"
        verdict = "step53a_event_local_context_shift_present_not_late_specific_non_promoting"
    else:
        overall_class = "no_selective_event_local_generator_surface_found"
        verdict = "step53a_no_selective_event_local_generator_surface_found_non_promoting"
    checks = {
        "source_52zh_loaded": bool(summary_52zh),
        "source_52zh_closed_step52": (summary_52zh.get("post_result_classification") or {}).get("overall_class")
        == "step52_closed_selective_event_local_generator_missing",
        "baseline_field_dump_loaded": bool(fields.files),
        "hook_stream_loaded": bool(post and closure),
        "event_surfaces_scored": len(surfaces) >= 8,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step53AEventLocalGeneratorSurfaceInventorySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "context_change_q75": q75_context,
            "surfaces": surfaces,
            "candidate_surfaces": candidate_surfaces,
            "interpretation": (
                "53A inventories event surfaces rather than state signatures. A candidate must be narrow, "
                "late-overlapping, and carry above-Q75 coupled-context change."
            ),
            "next_step": {
                "step_id": "53B",
                "title": "Event-Local Coupled Context Discriminant",
                "mode": "analysis_only",
                "purpose": (
                    "For any 53A candidate surface, compare event windows against matched non-event windows "
                    "to decide whether the event class is selective enough to guide future CUDA."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(args.source_52e_summary),
            "source_52zh_summary": _rel(args.source_52zh_summary),
            "field_dump": baseline.get("field_dump"),
            "hook_stream": baseline.get("hook_stream"),
            "source_masks": _rel(args.source_masks),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_context_rows.jsonl"
    transitions_path = out_root / f"{args.artifact_stem}_transitions.jsonl"
    surfaces_path = out_root / f"{args.artifact_stem}_surfaces.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_jsonl(transitions_path, transitions)
    _write_jsonl(surfaces_path, surfaces)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53A - Event-Local Generator Surface Inventory",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Candidate surfaces: `{[row['surface_id'] for row in candidate_surfaces]}`",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "candidate_surfaces": [row["surface_id"] for row in candidate_surfaces],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
