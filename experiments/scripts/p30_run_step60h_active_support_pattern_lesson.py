#!/usr/bin/env python3
"""P30 Step 60H: active-support pattern lesson before geometry."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60h-active-support-pattern-lesson-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60h_active_support_pattern_lesson_summary_v1.json"

SOURCE_59M = (
    ROOT
    / "outputs/p30/step59m-property-composability-retrospective-v1"
    / "p30_step59m_property_composability_retrospective_summary.json"
)
SOURCE_59ZK = (
    ROOT
    / "outputs/p30/step59zk-endpoint-closure-component-gap-classifier-v1"
    / "p30_step59zk_endpoint_closure_component_gap_classifier_summary.json"
)
SOURCE_59ZL = (
    ROOT
    / "outputs/p30/step59zl-known-positive-common-cause-comparator-v1"
    / "p30_step59zl_known_positive_common_cause_comparator_summary.json"
)
SOURCE_60G = (
    ROOT
    / "outputs/p30/step60g-active-body-coupling-turning-margin-v1"
    / "p30_step60g_active_body_coupling_turning_margin_summary.json"
)


INTRO = """\
Step 60H records the pattern lesson before any new geometry.

This is not a goal in itself and not a new optimization target. It is a
learning step about what a reproducible pattern in RC can mean after the Step
59 failure and the Step 60 active-support boundary.

Step 59 failed whenever the experiment treated observed ingredients or a
historical positive endpoint as a generator. Property A plus property B did
not reliably become AB. The PDE often routed the ingredients into a third
class: half-objects, material depletion, relation without endpoint mass,
ambient-led balance, or probe-dependent susceptibility.

Step 60 adds the missing mechanism lesson. Broad support is also not one
object. It can be active distributed C/transport support, or it can be passive
metric/readback ghost after C authority concentrates into a peak.

Therefore the next approach to reproducible patterns should not begin with
"what shape should we try?" It should begin with "what dynamic carrier relation
is being preserved through the simulator's concentration and bifurcation
pressure?"
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthesize Step 59 failure and Step 60 active-support boundary into a reproducible-pattern contract.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59m", type=Path, default=SOURCE_59M)
    parser.add_argument("--source-59zk", type=Path, default=SOURCE_59ZK)
    parser.add_argument("--source-59zl", type=Path, default=SOURCE_59ZL)
    parser.add_argument("--source-60g", type=Path, default=SOURCE_60G)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60h_active_support_pattern_lesson")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _markdown_report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 60H - Active-Support Pattern Lesson",
        "",
        INTRO.rstrip(),
        "",
        "## Verdict",
        "",
        f"`{summary['verdict']}`",
        "",
        "## Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Lesson",
        "",
        post["central_lesson"],
        "",
        "## Pattern Contract",
        "",
    ]
    for item in post["reproducible_pattern_contract"]:
        lines.append(f"- `{item['id']}`: {item['rule']}")
    lines.extend(
        [
            "",
            "## Why Step 59 Failed",
            "",
        ]
    )
    for item in post["step59_failure_translation"]:
        lines.append(f"- `{item['id']}`: {item['lesson']}")
    lines.extend(
        [
            "",
            "## Next",
            "",
            f"`{post['next_step']['step_id']}` - {post['next_step']['title']}",
            "",
            post["next_step"]["purpose"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    s59m = _load_json(args.source_59m)
    s59zk = _load_json(args.source_59zk)
    s59zl = _load_json(args.source_59zl)
    s60g = _load_json(args.source_60g)
    p59m = _post(s59m)
    p59zk = _post(s59zk)
    p59zl = _post(s59zl)
    p60g = _post(s60g)

    step59_failure_translation = [
        {
            "id": "F1_additive_composability_failed",
            "evidence": p59m.get("overall_class"),
            "lesson": (
                "Observed properties do not generally compose by addition. In RC, A+B often becomes a third "
                "class C unless the PDE already carries a compatible dynamic relation."
            ),
        },
        {
            "id": "F2_endpoint_backchain_was_not_endpoint_closure",
            "evidence": p59zk.get("overall_class"),
            "lesson": (
                "A row can satisfy component backchain parts while still missing endpoint closure. The whole must "
                "be classified after evolution, not inferred from components."
            ),
        },
        {
            "id": "F3_no_single_scalar_common_cause",
            "evidence": p59zl.get("overall_class"),
            "lesson": (
                "Known positives did not reduce to one scalar separator against both mass-rich and relation-stable "
                "half-objects. The reusable object is phase-coupled co-formation, not a larger scalar threshold."
            ),
        },
        {
            "id": "F4_support_can_be_ghost",
            "evidence": p60g.get("overall_class"),
            "lesson": (
                "Broad support has to be split into active C/J authority and passive metric/readback ghost. "
                "A geometry that preserves footprint but loses transport authority does not preserve the pattern."
            ),
        },
    ]

    reproducible_pattern_contract = [
        {
            "id": "P1_pattern_is_relation_not_shape",
            "rule": (
                "Define a candidate pattern as a dynamic relation among C mass, J authority, metric/readback "
                "support, phase, and source mode, not as an endpoint shape or static initialized region."
            ),
        },
        {
            "id": "P2_active_authority_required",
            "rule": (
                "A support body counts only if it retains non-peak C mass and non-peak J/flux authority through "
                "the relevant turning point or bifurcation."
            ),
        },
        {
            "id": "P3_same_phase_coformation_required",
            "rule": (
                "Component properties must be present as the same evolving object in the same phase window. "
                "Properties seen in separate rows or separate phases are evidence for a gap, not a composite."
            ),
        },
        {
            "id": "P4_source_mode_is_part_of_the_pattern",
            "rule": (
                "If legacy blob and compiled P30 Gaussian source modes produce different active-support classes, "
                "source mode is not metadata. It is part of the pattern condition until proven otherwise."
            ),
        },
        {
            "id": "P5_turning_point_margin_before_promotion",
            "rule": (
                "A reproducible pattern must have margin through concentration pressure, not merely pass before "
                "the turning point or appear as a post-turn metric ghost."
            ),
        },
        {
            "id": "P6_historical_reclassification_before_cuda_expansion",
            "rule": (
                "Before new CUDA search, reclassify historical rows through the new relation lens and ask whether "
                "the candidate condition already separates positives, half-objects, and ghosts."
            ),
        },
        {
            "id": "P7_design_for_generator_conditions_not_endpoint_replication",
            "rule": (
                "Geometry search should start only after a generator condition is defined: what relation causes "
                "the field to regenerate active support, rather than what shape resembled a positive endpoint."
            ),
        },
    ]

    conceptual_ladder = [
        {
            "rung": "R0 footprint",
            "meaning": "A visible broad shape or metric/readback body exists.",
            "failure_mode": "Can be passive ghost.",
        },
        {
            "rung": "R1 active body",
            "meaning": "The non-peak body retains C mass and J authority.",
            "failure_mode": "Can still be source-mode specific or transient.",
        },
        {
            "rung": "R2 active body through turning point",
            "meaning": "The active body survives concentration pressure.",
            "failure_mode": "May not couple to endpoint relation.",
        },
        {
            "rung": "R3 phase-coupled co-formation",
            "meaning": "Mass, transport authority, and relation endpoint co-form in the same phase.",
            "failure_mode": "May be historical/selected only.",
        },
        {
            "rung": "R4 generator condition",
            "meaning": "The regime produces the R3 relation across seeds/source instances.",
            "failure_mode": "May remain narrow or hardware/event sensitive.",
        },
        {
            "rung": "R5 reproducible RC pattern",
            "meaning": "The generator condition recurs with margin through bifurcation/concentration pressure.",
            "failure_mode": "Not yet shown in P30.",
        },
    ]

    overall_class = "reproducible_rc_pattern_requires_active_carrier_relation_not_endpoint_shape"
    verdict = "step60h_active_support_pattern_lesson_recorded_non_promoting"
    checks = {
        "analysis_only": True,
        "source_59m_expected": p59m.get("overall_class")
        == "non_additive_property_composability_with_relational_exceptions",
        "source_59zk_loaded": bool(p59zk.get("class_counts")),
        "source_59zl_loaded": bool(p59zl.get("feature_stats")),
        "source_60g_expected": p60g.get("overall_class") == "step60e_contains_active_body_retention_candidates",
        "contract_defined": len(reproducible_pattern_contract) == 7,
        "ladder_defined": len(conceptual_ladder) == 6,
        "non_goal_boundary_recorded": True,
    }
    result = {
        "schema_name": "P30Step60HActiveSupportPatternLessonSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_pattern_lesson_before_geometry",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "central_lesson": (
                "The Step 59 failure and Step 60 active-support boundary point to the same concept: an RC pattern "
                "is not an endpoint shape or a list of ingredients. A reproducible pattern must be a dynamic "
                "carrier relation that keeps material, transport authority, and relational geometry co-formed "
                "through the simulator's concentration and bifurcation pressure."
            ),
            "non_goal_boundary": (
                "Step 60H is a learning/understanding step. Its purpose is to improve the method for future "
                "reproducible-pattern work, not to promote the legacy blob path or optimize active-support metrics."
            ),
            "step59_failure_translation": step59_failure_translation,
            "reproducible_pattern_contract": reproducible_pattern_contract,
            "conceptual_ladder": conceptual_ladder,
            "implication_for_next_search": (
                "The next search should not begin by widening P30 Gaussian support or tuning endpoint metrics. "
                "It should first ask what the legacy active-retention source mode has that compiled Gaussian "
                "fields lack: cadence of material arrival, background coupling, flux authority distribution, "
                "source-mode injection path, or phase relation to metric/readback formation."
            ),
            "not_claimed": [
                "new geometry",
                "legacy blob promotion",
                "naturalization",
                "abundance",
                "basin identity",
                "that active support is already reproducible across source modes",
                "that Step 59 can be fixed by parameter tuning",
            ],
            "next_step": {
                "step_id": "60I",
                "title": "Legacy Active-Retention Cause Audit",
                "mode": "analysis_first",
                "purpose": (
                    "Compare legacy active-retention rows against controlled Gaussian ghost rows to identify which "
                    "carrier-relation features distinguish active support: material arrival cadence, C/J body "
                    "distribution, metric/readback overlap timing, source-mode path, and turning-point margin."
                ),
            },
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_59m": _rel(args.source_59m),
            "source_59zk": _rel(args.source_59zk),
            "source_59zl": _rel(args.source_59zl),
            "source_60g": _rel(args.source_60g),
        },
    }

    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(out_root / f"{args.artifact_stem}_report.md", _markdown_report(result))
    _write_json(_repo(args.summary_config), result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
