#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP40_PATH = ROOT / "experiments" / "configs" / "p28_step40_l4_l3a_target_rerun_summary_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step41_l4_comparator_policy_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step41-l4-comparator-policy-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step41_l4_comparator_policy_summary.md"


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary() -> dict[str, Any]:
    step40 = _load_json(STEP40_PATH)
    aggregate = step40["aggregate"]

    post_k_regions = aggregate["post_K_raw"]
    rb_regions = aggregate["post_K_raw__rb_term"]
    post_g_regions = aggregate["post_g_postblend"]
    target_regions = list(step40["target_scope"]["regions"])

    post_k_all_pass = all(post_k_regions[region]["pass_count"] == 3 for region in target_regions)
    rb_all_pass = all(rb_regions[region]["pass_count"] == 3 for region in target_regions)
    post_g_all_blocked = all(post_g_regions[region]["pass_count"] == 0 for region in target_regions)
    post_k_delta_floor = min(
        float(post_k_regions[region]["real_minus_max_null_delta"]["min"])
        for region in target_regions
    )
    rb_delta_floor = min(
        float(rb_regions[region]["real_minus_max_null_delta"]["min"])
        for region in target_regions
    )

    readiness_checks = {
        "targeted_three_seed_panel_passed": step40["checks"]["run_count_is_three"] and step40["checks"]["all_runs_passed"],
        "authored_target_regions_used": step40["checks"]["authored_target_regions_present"],
        "post_K_raw_passes_all_target_seed_region_corners": post_k_all_pass,
        "rb_term_passes_all_target_seed_region_corners": rb_all_pass,
        "post_g_postblend_remains_blocked": post_g_all_blocked,
        "post_K_raw_delta_floor_above_minimum": post_k_delta_floor > 0.02,
        "rb_term_delta_floor_above_strong_minimum": rb_delta_floor > 0.50,
        "formal_report_layer_still_blocked_pending_schema": "formal_L4_report_layer" in step40["blocked_claims"],
    }
    ready_for_step42 = all(readiness_checks.values())
    return {
        "schema_id": "p28_step41_l4_comparator_policy_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_41",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Define the comparator policy and report-readiness gate for targeted L4 post_K_raw/rb_term evidence.",
        "source_refs": {
            "step40_l4_l3a_target_rerun": _rel(STEP40_PATH),
        },
        "target_scope": {
            "source_family": step40["target_scope"]["source_family"],
            "envelope": step40["target_scope"]["envelope"],
            "seeds": step40["target_scope"]["seeds"],
            "regions": target_regions,
            "scope_label": "selected_authored_region_only",
        },
        "stage_policy": {
            "candidate_stages": [
                {
                    "stage": "post_K_raw",
                    "status": "candidate_targeted_L4r_stage",
                    "allowed_interpretation": "raw operator tensor direction contrast in selected authored regions",
                },
                {
                    "stage": "post_K_raw::rb_term",
                    "status": "candidate_targeted_L4rb_stage",
                    "allowed_interpretation": "readback-term tensor direction contrast in selected authored regions",
                },
            ],
            "blocked_stages": [
                {
                    "stage": "post_g_postblend",
                    "status": "blocked_null_competitive_in_step40",
                    "blocked_interpretation": "final/postblend induced metric alignment",
                }
            ],
            "stage_equivalence_forbidden": True,
        },
        "comparator_policy": {
            "required_current_comparators": [
                "rotated_flux",
                "spatial_roll_flux",
                "step_roll_flux",
            ],
            "required_before_broadening_scope": [
                "active_region_null",
                "same_region_tensor_axis_or_tensor_shuffle_null",
                "cross_stage_negative_check_against_post_g_postblend",
            ],
            "pass_rule_current_targeted": "real_alignment_mean > max(rotated_flux, spatial_roll_flux, step_roll_flux) + 0.02 for every selected seed-region corner",
            "pass_rule_strong_rb_term": "rb_term real_minus_max_null_delta floor > 0.50 across selected seed-region corners",
            "null_selection_rule": "Use max-null authority; no single weak null can promote L4.",
        },
        "readiness_checks": readiness_checks,
        "readiness_summary": {
            "post_K_raw_delta_floor": post_k_delta_floor,
            "rb_term_delta_floor": rb_delta_floor,
            "ready_for_step42_optional_layer_decision": ready_for_step42,
            "allowed_step42_options": [
                "formalize_L4r_post_K_raw_operator_direction_selected_region",
                "formalize_L4rb_readback_term_direction_selected_region",
                "keep_L4_prototype_only_if_schema_or_comparator_policy_is_too_narrow",
            ],
        },
        "allowed_language": [
            "targeted post_K_raw operator-direction contrast in selected authored regions",
            "targeted rb_term direction contrast in selected authored regions",
            "stage-specific L4 prototype evidence",
        ],
        "blocked_language": [
            "formal global L4",
            "final induced metric aligns with flux",
            "post_g_postblend alignment",
            "experience or agency claim",
            "semantic event claim",
            "PyGRC-equivalent event semantics",
        ],
        "verdict": {
            "status": "L4_comparator_policy_ready_for_narrow_optional_layer_decision"
            if ready_for_step42
            else "L4_comparator_policy_blocks_layer_decision",
            "step41_pass": ready_for_step42,
            "summary": (
                "Step 41 locks a max-null comparator policy and finds Step-40 targeted post_K_raw/rb_term evidence ready for a narrow optional layer decision. "
                "post_g_postblend remains blocked and global/formal L4 remains unavailable."
                if ready_for_step42
                else "Step 41 comparator policy blocks L4 layer decision; inspect readiness checks."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 42 - Narrow Optional L4 Layer Decision",
            "guard": "Any formalization must be selected-region, stage-specific, and non-semantic; post_g_postblend remains blocked.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 41 - L4 Comparator Policy and Report-Readiness Gate",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Readiness",
        "",
    ]
    for key, value in summary["readiness_checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Stage Policy", ""])
    for item in summary["stage_policy"]["candidate_stages"]:
        lines.append(f"- candidate `{item['stage']}`: `{item['status']}`")
    for item in summary["stage_policy"]["blocked_stages"]:
        lines.append(f"- blocked `{item['stage']}`: `{item['status']}`")
    lines.extend(["", "## Blocked Language", ""])
    lines.extend(f"- {item}" for item in summary["blocked_language"])
    return "\n".join(lines) + "\n"


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
