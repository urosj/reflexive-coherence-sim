#!/usr/bin/env python3
"""P30 Step 53E: define the minimal test for the composite generator class."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53D_SUMMARY = (
    ROOT
    / "outputs/p30/step53d-role-resolved-split-onset-window-audit-v1"
    / "p30_step53d_role_resolved_split_onset_window_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53e-composite-generator-minimal-test-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53e_composite_generator_minimal_test_design_summary_v1.json"


INTRO = """\
Step 53E defines the smallest future test implied by 53A-53D.

The first Step 53 runs revealed a role-resolved event-local structure, not a
new scalar target. The object is a composite event sequence under protected
domain cadence:

  isolated early split onset is a control-like discriminant,
  domain-aligned split onset opens the CA1 band,
  late post-gap split onset is followed by closure recoupling.

53E does not run CUDA. It defines the validation contract so the next CUDA run,
if taken, is gated: it may test recurrence of that role taxonomy, but it may
not optimize any one metric.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define minimal validation test for Step 53 composite generator class.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53d-summary", type=Path, default=SOURCE_53D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53e_composite_generator_minimal_test_design")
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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53d_summary)
    roles = (source.get("post_result_classification") or {}).get("onset_roles") or []
    role_classes = {row.get("role_class") for row in roles}
    required = {
        "isolated_early_split_onset_context_discriminant_not_generator",
        "domain_aligned_ca1_band_entry_candidate",
        "late_postgap_split_onset_to_closure_recoupling_candidate",
    }
    ready = required.issubset(role_classes)
    if ready:
        overall_class = "minimal_role_taxonomy_validation_contract_defined"
        verdict = "step53e_minimal_role_taxonomy_validation_contract_defined_non_promoting"
    else:
        overall_class = "minimal_role_taxonomy_validation_contract_blocked"
        verdict = "step53e_minimal_role_taxonomy_validation_contract_blocked_non_promoting"
    validation_contract = {
        "object": "role_resolved_composite_event_local_generator",
        "not_object": [
            "maximize split eligibility",
            "maximize domain update effect",
            "maximize context_change_norm",
            "continue C snapshots",
            "tune support mass",
        ],
        "roles_to_reproduce": [
            {
                "role": "isolated early onset",
                "expected_class": "control_like_discriminant_not_generator",
                "reference_step": 70,
            },
            {
                "role": "domain-aligned CA1-band entry",
                "expected_class": "ca1_band_entry_candidate",
                "reference_step": 150,
            },
            {
                "role": "late post-gap onset to closure recoupling",
                "expected_class": "late_recoupling_candidate",
                "reference_step": 260,
            },
        ],
        "success_shape": [
            "same role ordering appears without changing v22 PDE logic",
            "role windows may move in time but remain event-local",
            "domain cadence remains protected",
            "split-onset role is compared against the isolated early onset control",
            "late role includes closure/recoupling marker rather than scalar C persistence",
        ],
        "failure_shape": [
            "all split onsets behave alike",
            "domain update alone explains the result",
            "roles require support mass or cadence edits",
            "only broad state or broad transition signatures recur",
        ],
        "next_cuda_boundary": (
            "A future CUDA step is allowed only as fixed role-taxonomy replication, not parameter search. "
            "The first candidate would rerun the same baseline geometry/regime and classify event roles before "
            "any intervention is considered."
        ),
    }
    checks = {
        "source_53d_loaded": bool(source),
        "source_53d_completed": source.get("phase_status") == "completed_analysis_only",
        "role_taxonomy_available": ready,
        "validation_object_is_role_taxonomy": True,
        "cuda_not_run": True,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step53ECompositeGeneratorMinimalTestDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "validation_contract": validation_contract,
            "interpretation": (
                "The first Step 53 wave found a candidate event-local generator only as a role taxonomy. "
                "Any next run must replicate the taxonomy, not optimize the proxy surfaces."
            ),
            "next_step": {
                "step_id": "53F",
                "title": "Fixed Role-Taxonomy Replication",
                "mode": "bounded_cuda_gated",
                "purpose": (
                    "Rerun the same baseline geometry/regime under fixed seeds or fixed repeat conditions and "
                    "classify whether the three-role split-onset taxonomy recurs."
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
        "source_artifacts": {"source_53d_summary": _rel(args.source_53d_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53E - Composite Generator Minimal Test Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
