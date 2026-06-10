#!/usr/bin/env python3
"""P30 Step 60D: anti-concentration requirement definition."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60d-anti-concentration-requirement-definition-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60d_anti_concentration_requirement_definition_summary_v1.json"
SOURCE_60A = (
    ROOT
    / "outputs/p30/step60a-simulation-mechanism-code-review-v1"
    / "p30_step60a_simulation_mechanism_code_review_summary.json"
)
SOURCE_60B = (
    ROOT
    / "outputs/p30/step60b-concentration-ghost-fingerprint-audit-v1"
    / "p30_step60b_concentration_ghost_fingerprint_audit_summary.json"
)
SOURCE_60C = (
    ROOT
    / "outputs/p30/step60c-legacy-blob-init-early-relaxation-audit-v1"
    / "p30_step60c_legacy_blob_init_early_relaxation_audit_summary.json"
)


INTRO = """\
Step 60D converts the Step 60 code review and validation audits into a design
requirement.

The correction from 60C matters. The Step 60 object is not "Gaussian blobs
always collapse rapidly." Accessible short blob-init evidence shows only weak
early concentration drift, and the gaussian initializer is bypassed whenever a
compiled field or checkpoint is loaded.

The stronger, currently supported result is different:

  v22/v23 code gives high-C regions more transport authority,
  mass projection reinforces existing C support,
  metric/readback/gradient support can remain as broader body/ghost structure,
  and accessible P30 compiled-field dumps show a strong concentration/metric-
  ghost fingerprint.

Therefore the missing object is not simply more mass, broader support, or a
smooth initialization. It is a geometry/regime that lets distributed support
retain transport authority while preventing the body from becoming a passive
ghost around a small peak.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define anti-concentration requirements from Step 60 evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-60a", type=Path, default=SOURCE_60A)
    parser.add_argument("--source-60b", type=Path, default=SOURCE_60B)
    parser.add_argument("--source-60c", type=Path, default=SOURCE_60C)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60d_anti_concentration_requirement_definition")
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


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    s60a = _load_json(args.source_60a)
    s60b = _load_json(args.source_60b)
    s60c = _load_json(args.source_60c)
    p60a = _post(s60a)
    p60b = _post(s60b)
    p60c = _post(s60c)

    requirements = [
        {
            "id": "AC1_source_mode_segregation",
            "requirement": (
                "Do not transfer a claim from legacy blob initialization to compiled-field or checkpoint-loaded "
                "runs without explicit validation. The initializer path is mutually exclusive."
            ),
            "evidence": "60A code review plus 60C blob-init audit",
        },
        {
            "id": "AC2_distributed_transport_authority",
            "requirement": (
                "A broad body must retain nontrivial C-supported transport authority. Broad metric/readback "
                "support over low-C cells is a ghost, not an active support body."
            ),
            "evidence": "C-weighted flux in 60A and metric ghost fingerprint in 60B",
        },
        {
            "id": "AC3_projection_aware_mass_design",
            "requirement": (
                "Do not treat added mass as neutral reinforcement. Because projection restores mass through "
                "existing C support, designs must prevent early peak dominance before projection reinforces it."
            ),
            "evidence": "60A mass projection mechanism",
        },
        {
            "id": "AC4_body_peak_coupling_not_body_size",
            "requirement": (
                "Measure whether the body remains dynamically coupled to the peak. Body size or footprint alone "
                "is insufficient because a large body can be a passive carrier ghost."
            ),
            "evidence": "P30 peak/body ladder plus 60B concentration/ghost fingerprint",
        },
        {
            "id": "AC5_phase_coupled_relation_support",
            "requirement": (
                "Anti-concentration support must exist in the same phase as the relation/selector endpoint, not "
                "only early or late. Step 59 showed that separately available parts do not compose into closure."
            ),
            "evidence": "59ZK/59ZL component gap and 60A phase-sensitive mechanics",
        },
        {
            "id": "AC6_native_emergence_condition_before_shape",
            "requirement": (
                "Search first for conditions that keep active support distributed, then for shapes. A specific "
                "region geometry is only useful if it expresses the condition under the declared regime."
            ),
            "evidence": "Step 58 balance lesson and Step 60 mechanism review",
        },
        {
            "id": "AC7_longer_blob_validation_if_needed",
            "requirement": (
                "If gaussian collapse remains important, run a dedicated longer blob-init validation. Current "
                "short P29C blob evidence supports only weak early drift, not rapid collapse."
            ),
            "evidence": "60C",
        },
    ]

    overall_class = "anti_concentration_requires_distributed_transport_authority_not_broad_mass"
    verdict = "step60d_anti_concentration_requirements_defined_non_promoting"
    checks = {
        "analysis_only": True,
        "source_60a_code_mechanism_present": p60a.get("overall_class")
        == "code_expects_concentration_body_ghost_ecology_unless_distributed_support_is_coformed",
        "source_60b_fingerprint_present": p60b.get("overall_class")
        == "accessible_field_dumps_support_concentration_body_ghost_fingerprint",
        "source_60c_blob_boundary_present": p60c.get("overall_class")
        == "accessible_blob_init_runs_show_only_weak_early_concentration_drift",
        "requirements_defined": len(requirements) == 7,
    }
    result = {
        "schema_name": "P30Step60DAntiConcentrationRequirementDefinitionSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_anti_concentration_requirement_definition",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "requirements": requirements,
            "validated_inputs": {
                "60a": p60a.get("overall_class"),
                "60b": p60b.get("overall_class"),
                "60c": p60c.get("overall_class"),
            },
            "central_correction": (
                "The supported Step 60 lesson is concentration/body/ghost ecology in P30 compiled-field runs, "
                "not a validated universal claim that smooth Gaussian blob starts rapidly collapse."
            ),
            "design_implication": (
                "The next naturalization design should not add a bigger body. It should create conditions where "
                "broad support remains C-active, relation-coupled, and phase-aligned with the endpoint instead "
                "of becoming a low-C metric/readback ghost around a peak."
            ),
            "next_step": {
                "step_id": "60E",
                "title": "Active Body Coupling Diagnostic",
                "mode": "analysis_first_then_minimal_cuda_if_needed",
                "purpose": (
                    "Build a small diagnostic that distinguishes active distributed support from passive ghost "
                    "support before proposing new geometry."
                ),
            },
            "not_claimed": [
                "proof of RC theory",
                "naturalization",
                "abundance",
                "identity persistence",
                "new generator",
                "validated rapid gaussian collapse",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60a": _rel(args.source_60a),
            "source_60b": _rel(args.source_60b),
            "source_60c": _rel(args.source_60c),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 60D - Anti-Concentration Requirement Definition",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Requirements",
                "",
                *[f"- {item['id']}: {item['requirement']}" for item in requirements],
                "",
                f"Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only requirement definition.",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "60E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
