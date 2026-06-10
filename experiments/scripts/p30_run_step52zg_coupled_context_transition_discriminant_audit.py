#!/usr/bin/env python3
"""P30 Step 52ZG: audit transition-level coupled-context discriminants."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52ZE_SUMMARY = (
    ROOT
    / "outputs/p30/step52ze-native-coupled-context-recurrence-audit-v1"
    / "p30_step52ze_native_coupled_context_recurrence_audit_summary.json"
)
SOURCE_52ZF_SUMMARY = (
    ROOT
    / "outputs/p30/step52zf-context-generation-branch-decision-v1"
    / "p30_step52zf_context_generation_branch_decision_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52zg-coupled-context-transition-discriminant-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52zg_coupled_context_transition_discriminant_audit_summary_v1.json"


INTRO = """\
Step 52ZG tests the correction selected by 52ZF.

52ZE showed that a static coupled-context signature was too broad. 52ZG keeps
the same existing rows, but scores transitions instead of states: step-to-step
changes in C, flux, gradient, K, readback, and metric support. This asks
whether the system's becoming is more discriminative than its momentary state.

No CUDA is run. The question is whether transition signatures give a reusable
class for native context generation, or whether the late-band object remains
phase-local and not yet recurrent.
"""


TRANSITION_KEYS = [
    "global_peak_c",
    "high_structured_mass",
    "support_fraction_of_high_structured_mass",
    "jmag_support_mean",
    "grad_support_mean",
    "k_trace_support_mean",
    "rb_trace_support_mean",
    "g_frob_support_mean",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit coupled-context transition discriminants from 52ZE rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52ze-summary", type=Path, default=SOURCE_52ZE_SUMMARY)
    parser.add_argument("--source-52zf-summary", type=Path, default=SOURCE_52ZF_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52zg_coupled_context_transition_discriminant_audit")
    parser.add_argument("--reference-start", type=int, default=260)
    parser.add_argument("--reference-end", type=int, default=320)
    parser.add_argument("--similarity-threshold", type=float, default=0.85)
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


def _transitions(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ordered = sorted(rows, key=lambda row: int(row["step"]))
    out: list[dict[str, Any]] = []
    for prev, curr in zip(ordered, ordered[1:]):
        if int(curr["step"]) - int(prev["step"]) != 5:
            continue
        item: dict[str, Any] = {
            "from_step": int(prev["step"]),
            "to_step": int(curr["step"]),
            "mid_step": int((int(prev["step"]) + int(curr["step"])) / 2),
        }
        for key in TRANSITION_KEYS:
            before = float(prev[key])
            after = float(curr[key])
            denom = abs(before) + abs(after) + 1e-9
            item[f"delta_{key}"] = float(after - before)
            item[f"relative_delta_{key}"] = float((after - before) / denom)
        out.append(item)
    return out


def _matrix(transitions: list[dict[str, Any]]) -> np.ndarray:
    keys = [f"relative_delta_{key}" for key in TRANSITION_KEYS]
    arr = np.asarray([[float(row[key]) for key in keys] for row in transitions], dtype=np.float64)
    return (arr - arr.mean(axis=0)) / (arr.std(axis=0) + 1e-9)


def _groups(steps: list[int]) -> list[list[int]]:
    if not steps:
        return []
    groups = [[steps[0]]]
    for step in steps[1:]:
        if step - groups[-1][-1] <= 5:
            groups[-1].append(step)
        else:
            groups.append([step])
    return groups


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_52ze = _load_json(args.source_52ze_summary)
    summary_52zf = _load_json(args.source_52zf_summary)
    rows = (summary_52ze.get("post_result_classification") or {}).get("rows") or []
    transitions = _transitions(rows)
    z = _matrix(transitions)
    ref_indices = [
        index
        for index, row in enumerate(transitions)
        if int(args.reference_start) <= int(row["from_step"]) and int(row["to_step"]) <= int(args.reference_end)
    ]
    if not ref_indices:
        raise ValueError("No reference transitions found")
    ref = z[ref_indices].mean(axis=0)
    distances = np.sqrt(np.mean((z - ref) ** 2, axis=1))
    for row, distance in zip(transitions, distances.tolist()):
        row["late_transition_signature_distance"] = float(distance)
        row["late_transition_signature_match"] = bool(distance <= float(args.similarity_threshold))
    matched_mid_steps = [int(row["mid_step"]) for row in transitions if row["late_transition_signature_match"]]
    outside_late_matches = [
        step for step in matched_mid_steps if not (int(args.reference_start) <= step <= int(args.reference_end))
    ]
    state_aggregate = (summary_52ze.get("post_result_classification") or {}).get("aggregate") or {}
    state_match_fraction = float(state_aggregate.get("match_fraction_all_steps") or 0.0)
    transition_match_fraction = float(len(matched_mid_steps) / max(len(transitions), 1))
    late_transitions = [
        row
        for row in transitions
        if int(args.reference_start) <= int(row["from_step"]) and int(row["to_step"]) <= int(args.reference_end)
    ]
    aggregate = {
        "reference_transition_window": [int(args.reference_start), int(args.reference_end)],
        "similarity_threshold": float(args.similarity_threshold),
        "matched_mid_steps": matched_mid_steps,
        "matched_groups": _groups(matched_mid_steps),
        "outside_late_matches": outside_late_matches,
        "state_match_fraction_all_steps": state_match_fraction,
        "transition_match_fraction_all_steps": transition_match_fraction,
        "late_transition_match_fraction": float(
            sum(1 for row in late_transitions if row["late_transition_signature_match"])
            / max(len(late_transitions), 1)
        ),
        "outside_late_match_count": len(outside_late_matches),
        "ca1_transition_mean_distance": mean(
            float(row["late_transition_signature_distance"])
            for row in transitions
            if 150 <= int(row["mid_step"]) <= 190
        ),
        "late_transition_mean_distance": mean(
            float(row["late_transition_signature_distance"]) for row in late_transitions
        ),
    }
    if transition_match_fraction >= 0.5:
        overall_class = "transition_signature_still_too_broad"
        verdict = "step52zg_transition_signature_still_too_broad_non_promoting"
    elif outside_late_matches and transition_match_fraction < state_match_fraction:
        overall_class = "transition_signature_narrows_recurrence_candidate"
        verdict = "step52zg_transition_signature_narrows_recurrence_candidate_non_promoting"
    elif not outside_late_matches and aggregate["late_transition_match_fraction"] >= 0.5:
        overall_class = "late_transition_phase_local_not_recurrent"
        verdict = "step52zg_late_transition_phase_local_not_recurrent_non_promoting"
    else:
        overall_class = "transition_signature_unresolved"
        verdict = "step52zg_transition_signature_unresolved_non_promoting"
    checks = {
        "source_52ze_loaded": bool(summary_52ze),
        "source_52zf_loaded": bool(summary_52zf),
        "source_52zf_requested_transition_discriminant": (summary_52zf.get("post_result_classification") or {}).get(
            "overall_class"
        )
        == "static_context_matching_rejected_transition_discriminant_required",
        "transitions_scored": len(transitions) > 20,
        "reference_transitions_found": len(ref_indices) >= 3,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZGCoupledContextTransitionDiscriminantAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "aggregate": aggregate,
            "transition_keys": TRANSITION_KEYS,
            "transitions": transitions,
            "interpretation": (
                "Transition scoring tests whether the becoming of the context is more selective than its static state. "
                "A narrower transition class is useful only if it avoids broad trajectory matching."
            ),
            "next_step": {
                "step_id": "52ZH",
                "title": "Step 52 Closure and Method Update",
                "mode": "analysis_only",
                "purpose": (
                    "Close the current Step 52 branch by recording whether state or transition context became "
                    "a reusable naturalization object, and define any future CUDA only if a bounded class remains."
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
            "source_52ze_summary": _rel(args.source_52ze_summary),
            "source_52zf_summary": _rel(args.source_52zf_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_transitions.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, transitions)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZG - Coupled-Context Transition Discriminant Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Transition match fraction: `{transition_match_fraction}`",
                f"- Matched transition mid-steps: `{matched_mid_steps}`",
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
                "transition_match_fraction": transition_match_fraction,
                "matched_mid_steps": matched_mid_steps,
                "outside_late_matches": outside_late_matches,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52ZH",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
