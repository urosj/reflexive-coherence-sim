#!/usr/bin/env python3
"""P30 Step 53B: test event-local surfaces against matched controls."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53A_ROOT = ROOT / "outputs/p30/step53a-event-local-generator-surface-inventory-v1"
SOURCE_53A_SUMMARY = SOURCE_53A_ROOT / "p30_step53a_event_local_generator_surface_inventory_summary.json"
SOURCE_53A_TRANSITIONS = SOURCE_53A_ROOT / "p30_step53a_event_local_generator_surface_inventory_transitions.jsonl"
OUT_ROOT = ROOT / "outputs/p30/step53b-event-local-coupled-context-discriminant-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53b_event_local_coupled_context_discriminant_summary_v1.json"


INTRO = """\
Step 53B tests whether the 53A event-local surfaces are discriminants.

53A found domain/homeostat update rows and split-eligibility onset rows as
candidate event surfaces. 53B does not promote those candidates by name. It
compares each event surface against neighboring non-event transitions from the
same native trajectory. A surface is useful only if it separates event windows
from matched controls; otherwise it is another broad proxy.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Test Step 53A candidate surfaces against matched non-event controls.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53a-summary", type=Path, default=SOURCE_53A_SUMMARY)
    parser.add_argument("--source-53a-transitions", type=Path, default=SOURCE_53A_TRANSITIONS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53b_event_local_coupled_context_discriminant")
    parser.add_argument("--control-offsets", type=int, nargs="+", default=[-10, -5, 5, 10])
    parser.add_argument("--min-context-margin", type=float, default=0.04)
    parser.add_argument("--min-context-ratio", type=float, default=1.35)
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


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    actual = path if path.is_absolute() else ROOT / path
    return [json.loads(line) for line in actual.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _safe_mean(values: list[float]) -> float | None:
    return float(mean(values)) if values else None


def _mean_metric(rows: list[dict[str, Any]], key: str) -> float | None:
    return _safe_mean([float(row[key]) for row in rows if row.get(key) is not None])


def _controls_for_steps(
    event_steps: list[int],
    all_steps: list[int],
    transition_by_step: dict[int, dict[str, Any]],
    offsets: list[int],
) -> list[dict[str, Any]]:
    event_set = set(event_steps)
    controls: list[dict[str, Any]] = []
    used: set[int] = set()
    for step in event_steps:
        for offset in offsets:
            candidate = step + int(offset)
            if candidate in event_set or candidate in used:
                continue
            if candidate in transition_by_step:
                controls.append(transition_by_step[candidate])
                used.add(candidate)
    if controls:
        return controls
    fallback = [step for step in all_steps if step not in event_set]
    for step in fallback[: max(len(event_steps), 1)]:
        controls.append(transition_by_step[step])
    return controls


def _surface_discriminant(surface: dict[str, Any], transitions: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    by_to = {int(row["to_step"]): row for row in transitions}
    all_steps = sorted(by_to)
    event_steps = [int(step) for step in surface.get("mapped_transition_to_steps") or [] if int(step) in by_to]
    events = [by_to[step] for step in event_steps]
    controls = _controls_for_steps(event_steps, all_steps, by_to, [int(offset) for offset in args.control_offsets])
    event_mean = _mean_metric(events, "context_change_norm") or 0.0
    control_mean = _mean_metric(controls, "context_change_norm") or 0.0
    margin = float(event_mean - control_mean)
    ratio = float(event_mean / max(control_mean, 1e-12))
    event_carrier = _mean_metric(events, "carrier_expansion_delta") or 0.0
    control_carrier = _mean_metric(controls, "carrier_expansion_delta") or 0.0
    late_steps = [step for step in surface.get("steps") or [] if 260 <= int(step) <= 320]
    ca1_steps = [step for step in surface.get("steps") or [] if 150 <= int(step) <= 190]
    if margin >= float(args.min_context_margin) and ratio >= float(args.min_context_ratio):
        row_class = "event_surface_discriminant_candidate"
    elif margin > 0.0:
        row_class = "event_surface_weak_positive_discriminant"
    elif event_mean <= control_mean and (late_steps or ca1_steps):
        row_class = "event_surface_control_competitive_despite_band_overlap"
    else:
        row_class = "event_surface_not_discriminative"
    if surface["surface_id"] == "domain_homeostat_update" and len(event_steps) >= 6 and row_class == "event_surface_discriminant_candidate":
        row_class = "periodic_event_surface_discriminant_candidate_needs_composition"
    return {
        "surface_id": surface["surface_id"],
        "kind": surface["kind"],
        "source_surface_classification": surface["classification"],
        "event_steps": event_steps,
        "control_steps": [int(row["to_step"]) for row in controls],
        "event_count": len(events),
        "control_count": len(controls),
        "event_mean_context_change_norm": event_mean,
        "control_mean_context_change_norm": control_mean,
        "event_minus_control_context_change_norm": margin,
        "event_to_control_context_change_ratio": ratio,
        "event_mean_carrier_expansion_delta": event_carrier,
        "control_mean_carrier_expansion_delta": control_carrier,
        "event_minus_control_carrier_expansion_delta": float(event_carrier - control_carrier),
        "ca1_overlap_steps": ca1_steps,
        "late_overlap_steps": late_steps,
        "row_class": row_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_53a = _load_json(args.source_53a_summary)
    transitions = _load_jsonl(args.source_53a_transitions)
    candidates = (summary_53a.get("post_result_classification") or {}).get("candidate_surfaces") or []
    rows = [_surface_discriminant(surface, transitions, args) for surface in candidates]
    strong = [row for row in rows if row["row_class"] == "event_surface_discriminant_candidate"]
    periodic = [row for row in rows if row["row_class"] == "periodic_event_surface_discriminant_candidate_needs_composition"]
    weak = [row for row in rows if row["row_class"] == "event_surface_weak_positive_discriminant"]
    if strong:
        overall_class = "event_local_discriminant_candidate_found"
        verdict = "step53b_event_local_discriminant_candidate_found_non_promoting"
    elif periodic and weak:
        overall_class = "periodic_domain_plus_split_onset_composition_candidate"
        verdict = "step53b_periodic_domain_plus_split_onset_composition_candidate_non_promoting"
    elif periodic:
        overall_class = "periodic_event_discriminant_needs_composition"
        verdict = "step53b_periodic_event_discriminant_needs_composition_non_promoting"
    elif weak:
        overall_class = "weak_event_local_discriminants_only"
        verdict = "step53b_weak_event_local_discriminants_only_non_promoting"
    else:
        overall_class = "event_local_surfaces_control_competitive"
        verdict = "step53b_event_local_surfaces_control_competitive_non_promoting"
    checks = {
        "source_53a_loaded": bool(summary_53a),
        "source_53a_has_candidates": bool(candidates),
        "transitions_loaded": len(transitions) > 20,
        "candidate_surfaces_tested": len(rows) == len(candidates),
        "matched_controls_present": all(row["control_count"] > 0 for row in rows),
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step53BEventLocalCoupledContextDiscriminantSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "surface_discriminants": rows,
            "interpretation": (
                "53B tests whether event-local surfaces separate from neighboring non-event transitions. "
                "Periodic event surfaces must be composed with another axis before they can guide CUDA."
            ),
            "next_step": {
                "step_id": "53C",
                "title": "Composite Event-Local Generator Reframing",
                "mode": "analysis_only",
                "purpose": (
                    "If no single event surface is sufficient, combine domain cadence, split-onset, and closure-birth "
                    "observations into a minimal composite event-local generator class before any CUDA."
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
            "source_53a_summary": _rel(args.source_53a_summary),
            "source_53a_transitions": _rel(args.source_53a_transitions),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_surface_discriminants.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53B - Event-Local Coupled Context Discriminant",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Tested surfaces: `{[row['surface_id'] for row in rows]}`",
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
                "surface_classes": {row["surface_id"]: row["row_class"] for row in rows},
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
