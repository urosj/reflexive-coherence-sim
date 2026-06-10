#!/usr/bin/env python3
"""P30 Step 53M: design the native-generator test for domain transport."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53L_SUMMARY = (
    ROOT
    / "outputs/p30/step53l-domain-to-late-composition-boundary-audit-v1"
    / "p30_step53l_domain_to_late_composition_boundary_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53m-domain-transport-native-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53m_domain_transport_native_generator_design_summary_v1.json"


INTRO = """\
Step 53M turns the 53L boundary into a native-generator design.

53L did not say "optimize near-delta." It identified a function: at the domain
step, the full context-role sequence is selected when support mass moves into
the near carrier region. The next naturalization question is whether the
regime forms a pre-domain condition that makes this transport happen, without
externally supplying the transport and without treating the metric itself as
the target.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 53 native-generator design for domain transport.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53l-summary", type=Path, default=SOURCE_53L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53m_domain_transport_native_generator_design")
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

    source = _load_json(args.source_53l_summary)
    source_class = (source.get("post_result_classification") or {}).get("overall_class")
    ready = source_class == "domain_step_support_to_near_transport_selects_full_context_sequence"
    design_contract = {
        "object": "domain_transport_native_generator_candidate",
        "function_to_naturalize": "domain_step_support_to_near_transport",
        "not_object": [
            "maximize split eligibility",
            "maximize late closure births",
            "maximize near_delta as a scalar",
            "deplete support by direct intervention",
            "continue C snapshots",
            "tune support mass",
        ],
        "required_observations_before_cuda": [
            "pre-domain condition separates transport rows from non-transport rows",
            "selector is measured before the domain step, not at the outcome window",
            "selector is local/coupled enough to avoid broad state matching",
            "selector distinguishes full sequence from late-only rows",
        ],
        "transport_gate_for_future_cuda": {
            "domain_reference_step": 150,
            "transport_shape": "support_delta_negative_and_near_delta_positive",
            "full_sequence_reference": "domain role at 150 followed by late role at 260",
            "split_eligibility_status": "telemetry_marker_only",
        },
        "minimal_next_step": {
            "step_id": "53N",
            "title": "Pre-Domain Transport Selector Audit",
            "mode": "analysis_only",
            "purpose": (
                "Use existing 53F/53J rows to find whether a pre-domain coupled-context selector exists before "
                "running any further CUDA."
            ),
        },
        "cuda_allowed_after": (
            "Only if 53N finds a reusable pre-domain selector class. The next CUDA gate must validate that "
            "selector availability, not tune the transport metric."
        ),
    }
    if ready:
        overall_class = "domain_transport_native_generator_design_defined"
        verdict = "step53m_domain_transport_native_generator_design_defined_non_promoting"
    else:
        overall_class = "domain_transport_native_generator_design_blocked"
        verdict = "step53m_domain_transport_native_generator_design_blocked_non_promoting"
    checks = {
        "source_53l_loaded": bool(source),
        "source_53l_expected_boundary": ready,
        "design_defines_function_not_proxy": True,
        "next_step_analysis_before_cuda": True,
        "no_cuda_run": True,
    }
    result = {
        "schema_name": "P30Step53MDomainTransportNativeGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "design_contract": design_contract,
            "interpretation": (
                "The next native-generator question is whether a pre-domain condition makes support-to-near "
                "transport available. This prevents the 53L metric from becoming a new local optimization target."
            ),
            "next_step": design_contract["minimal_next_step"],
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
        "source_artifacts": {"source_53l_summary": _rel(args.source_53l_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53M - Domain-Transport Native Generator Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: none; analysis-only design.",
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
                "next_step": "53N",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
