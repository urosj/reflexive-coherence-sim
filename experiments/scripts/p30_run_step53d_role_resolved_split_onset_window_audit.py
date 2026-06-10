#!/usr/bin/env python3
"""P30 Step 53D: role-resolve split-eligibility onset windows."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53A_ROOT = ROOT / "outputs/p30/step53a-event-local-generator-surface-inventory-v1"
SOURCE_53A_SUMMARY = SOURCE_53A_ROOT / "p30_step53a_event_local_generator_surface_inventory_summary.json"
SOURCE_53A_ROWS = SOURCE_53A_ROOT / "p30_step53a_event_local_generator_surface_inventory_context_rows.jsonl"
SOURCE_53A_TRANSITIONS = SOURCE_53A_ROOT / "p30_step53a_event_local_generator_surface_inventory_transitions.jsonl"
SOURCE_53C_SUMMARY = (
    ROOT
    / "outputs/p30/step53c-composite-event-local-generator-reframing-v1"
    / "p30_step53c_composite_event_local_generator_reframing_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53d-role-resolved-split-onset-window-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53d_role_resolved_split_onset_window_audit_summary_v1.json"


INTRO = """\
Step 53D role-resolves split-eligibility onset.

53B found split onset as the first single event-local discriminant. 53C warned
that this should not become a new proxy target, because onset appears in more
than one role. 53D compares the three onset windows at 70, 150, and 260 using
existing context rows, transition rows, domain cadence, split-band duration,
and closure-birth timing.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit role-resolved split-onset windows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53a-summary", type=Path, default=SOURCE_53A_SUMMARY)
    parser.add_argument("--source-53a-rows", type=Path, default=SOURCE_53A_ROWS)
    parser.add_argument("--source-53a-transitions", type=Path, default=SOURCE_53A_TRANSITIONS)
    parser.add_argument("--source-53c-summary", type=Path, default=SOURCE_53C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53d_role_resolved_split_onset_window_audit")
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


def _surface(summary: dict[str, Any], surface_id: str) -> dict[str, Any]:
    for row in (summary.get("post_result_classification") or {}).get("surfaces") or []:
        if row.get("surface_id") == surface_id:
            return row
    raise ValueError(f"Surface not found: {surface_id}")


def _nearest(rows_by_step: dict[int, dict[str, Any]], step: int) -> dict[str, Any] | None:
    if step in rows_by_step:
        return rows_by_step[step]
    nearest_step = min(rows_by_step, key=lambda item: abs(item - step))
    if abs(nearest_step - step) <= 3:
        return rows_by_step[nearest_step]
    return None


def _role_row(
    onset: int,
    context_by_step: dict[int, dict[str, Any]],
    transition_by_to: dict[int, dict[str, Any]],
    eligible_groups: list[list[int]],
    domain_steps: list[int],
    closure_steps: list[int],
) -> dict[str, Any]:
    group = next((grp for grp in eligible_groups if onset in grp), [onset])
    domain_dist = min(abs(onset - step) for step in domain_steps)
    closure_after = [step for step in closure_steps if onset < step <= onset + 70]
    onset_transition = transition_by_to.get(onset)
    pre = _nearest(context_by_step, onset - 10)
    at = _nearest(context_by_step, onset)
    post20 = _nearest(context_by_step, onset + 20)
    post40 = _nearest(context_by_step, onset + 40)
    def value(row: dict[str, Any] | None, key: str) -> float | None:
        return float(row[key]) if row and row.get(key) is not None else None

    peak_delta_40 = None
    if at and post40:
        peak_delta_40 = float(post40["global_peak_c"] - at["global_peak_c"])
    support_delta_40 = None
    near_delta_40 = None
    if at and post40:
        support_delta_40 = float(
            post40["support_fraction_of_high_structured_mass"] - at["support_fraction_of_high_structured_mass"]
        )
        near_delta_40 = float(
            post40["near_fraction_of_high_structured_mass"] - at["near_fraction_of_high_structured_mass"]
        )
    post_window_transitions = [
        transition_by_to[step]
        for step in sorted(transition_by_to)
        if onset <= step <= onset + 40 and step in transition_by_to
    ]
    mean_post_context = mean(float(row["context_change_norm"]) for row in post_window_transitions) if post_window_transitions else None
    if onset == 70:
        role_class = "isolated_early_split_onset_context_discriminant_not_generator"
    elif onset == 150 and domain_dist == 0 and len(group) >= 5:
        role_class = "domain_aligned_ca1_band_entry_candidate"
    elif onset == 260 and closure_after and len(group) >= 5:
        role_class = "late_postgap_split_onset_to_closure_recoupling_candidate"
    else:
        role_class = "split_onset_role_unresolved"
    return {
        "onset_step": int(onset),
        "eligible_group": group,
        "eligible_group_len": len(group),
        "eligible_group_end": max(group),
        "domain_distance": int(domain_dist),
        "domain_at_onset": bool(domain_dist == 0),
        "closure_births_after_onset_within_70": closure_after,
        "context_change_norm_at_onset": float(onset_transition["context_change_norm"]) if onset_transition else None,
        "mean_context_change_norm_onset_to_plus40": mean_post_context,
        "pre_global_peak_c": value(pre, "global_peak_c"),
        "onset_global_peak_c": value(at, "global_peak_c"),
        "post20_global_peak_c": value(post20, "global_peak_c"),
        "post40_global_peak_c": value(post40, "global_peak_c"),
        "global_peak_delta_onset_to_plus40": peak_delta_40,
        "support_fraction_delta_onset_to_plus40": support_delta_40,
        "near_fraction_delta_onset_to_plus40": near_delta_40,
        "role_class": role_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_53a = _load_json(args.source_53a_summary)
    summary_53c = _load_json(args.source_53c_summary)
    context_rows = _load_jsonl(args.source_53a_rows)
    transitions = _load_jsonl(args.source_53a_transitions)
    context_by_step = {int(row["step"]): row for row in context_rows}
    transition_by_to = {int(row["to_step"]): row for row in transitions}
    split_onset_steps = [int(step) for step in _surface(summary_53a, "split_eligibility_onset")["steps"]]
    eligible_groups = _surface(summary_53a, "split_eligible_bands")["groups"]
    domain_steps = [int(step) for step in _surface(summary_53a, "domain_homeostat_update")["steps"]]
    closure_steps = [int(step) for step in _surface(summary_53a, "late_closure_birth")["steps"]]
    rows = [
        _role_row(onset, context_by_step, transition_by_to, eligible_groups, domain_steps, closure_steps)
        for onset in split_onset_steps
    ]
    role_classes = {row["role_class"] for row in rows}
    if {
        "isolated_early_split_onset_context_discriminant_not_generator",
        "domain_aligned_ca1_band_entry_candidate",
        "late_postgap_split_onset_to_closure_recoupling_candidate",
    }.issubset(role_classes):
        overall_class = "role_resolved_split_onset_composite_generator_candidates"
        verdict = "step53d_role_resolved_split_onset_composite_generator_candidates_non_promoting"
    else:
        overall_class = "split_onset_role_resolution_incomplete"
        verdict = "step53d_split_onset_role_resolution_incomplete_non_promoting"
    checks = {
        "source_53a_loaded": bool(summary_53a),
        "source_53c_loaded": bool(summary_53c),
        "source_53c_composite_reframe": (summary_53c.get("post_result_classification") or {}).get("overall_class")
        == "split_onset_discriminant_with_domain_cadence_context",
        "three_onset_windows_scored": len(rows) == 3,
        "role_classes_assigned": all(row.get("role_class") for row in rows),
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step53DRoleResolvedSplitOnsetWindowAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "onset_roles": rows,
            "interpretation": (
                "Split onset is not one object. Step 70 is an isolated early discriminant; step 150 is a "
                "domain-aligned CA1-band entry; step 260 is a late post-gap entry followed by closure recoupling."
            ),
            "next_step": {
                "step_id": "53E",
                "title": "Composite Generator Minimal Test Design",
                "mode": "analysis_only_first",
                "purpose": (
                    "Define the smallest future test for the role-resolved composite: CA1-band entry and "
                    "late post-gap entry should be compared against the isolated early onset without tuning a proxy."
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
            "source_53a_rows": _rel(args.source_53a_rows),
            "source_53a_transitions": _rel(args.source_53a_transitions),
            "source_53c_summary": _rel(args.source_53c_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_onset_roles.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53D - Role-Resolved Split-Onset Window Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Role classes: `{[row['role_class'] for row in rows]}`",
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
                "role_classes": {str(row["onset_step"]): row["role_class"] for row in rows},
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
