#!/usr/bin/env python3
"""P30 Step 53Q: classify pre-domain selector availability after 53P."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53P_SUMMARY = (
    ROOT
    / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
    / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
)
SOURCE_53L_SUMMARY = (
    ROOT
    / "outputs/p30/step53l-domain-to-late-composition-boundary-audit-v1"
    / "p30_step53l_domain_to_late_composition_boundary_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53q-pre-domain-selector-availability-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53q_pre_domain_selector_availability_classifier_summary_v1.json"


INTRO = """\
Step 53Q classifies the 53P selector-availability result.

53P showed that the pre-domain near-carrier selector can appear in extension
seeds, but it is not sufficient. The stricter question is whether selector
availability produces the 53L transport function: near-region lift together
with support release at the domain step. 53Q therefore reclassifies 53P with
the 53L transport boundary, not the looser context-role label.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 53P pre-domain selector availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-53l-summary", type=Path, default=SOURCE_53L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53q_pre_domain_selector_availability_classifier")
    parser.add_argument("--domain-near-threshold", type=float, default=0.04)
    parser.add_argument("--domain-support-release-threshold", type=float, default=0.0)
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


def _domain_role(row: dict[str, Any]) -> dict[str, Any]:
    for role in row.get("reference_roles") or []:
        if int(role.get("reference_step")) == 150:
            return role
    return {}


def _late_role(row: dict[str, Any]) -> dict[str, Any]:
    for role in row.get("reference_roles") or []:
        if int(role.get("reference_step")) == 260:
            return role
    return {}


def _float(row: dict[str, Any], key: str) -> float:
    value = row.get(key)
    return float(value) if value is not None else 0.0


def _classify_row(row: dict[str, Any], near_threshold: float, release_threshold: float) -> dict[str, Any]:
    domain = _domain_role(row)
    late = _late_role(row)
    selector = bool(row.get("selector_available"))
    domain_near = _float(domain, "near_fraction_delta_reference_to_plus40")
    domain_support = _float(domain, "support_fraction_delta_reference_to_plus40")
    late_context = "late_context_role" in str(late.get("context_role_class"))
    strict_transport = bool(domain_near >= near_threshold and domain_support < release_threshold)
    if selector and strict_transport and late_context:
        strict_class = "selector_available_transport_release_and_late_context"
    elif selector and domain_near > 0.0 and domain_support >= release_threshold:
        strict_class = "selector_available_near_lift_without_support_release"
    elif selector:
        strict_class = "selector_available_without_domain_transport"
    elif late_context:
        strict_class = "late_context_without_selector_or_domain_transport"
    else:
        strict_class = "selector_absent_transport_absent"
    return {
        "seed": int(row["seed"]),
        "selector_available": selector,
        "original_row_class": row.get("row_class"),
        "seed_context_class": row.get("seed_context_class"),
        "domain_near_delta": domain_near,
        "domain_support_delta": domain_support,
        "late_context_role": late.get("context_role_class"),
        "strict_transport_release": strict_transport,
        "strict_class": strict_class,
        "pre_domain_near": row.get("pre_domain_near"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53p = _load_json(args.source_53p_summary)
    source_53l = _load_json(args.source_53l_summary)
    rows = (source_53p.get("post_result_classification") or {}).get("row_classifications") or []
    strict_rows = [
        _classify_row(row, float(args.domain_near_threshold), float(args.domain_support_release_threshold))
        for row in rows
    ]
    selector_count = sum(1 for row in strict_rows if row["selector_available"])
    strict_count = sum(1 for row in strict_rows if row["strict_transport_release"])
    near_without_release = sum(
        1 for row in strict_rows if row["strict_class"] == "selector_available_near_lift_without_support_release"
    )
    late_without_selector = sum(
        1 for row in strict_rows if row["strict_class"] == "late_context_without_selector_or_domain_transport"
    )
    if strict_count:
        overall_class = "pre_domain_selector_can_compose_to_strict_transport_in_extension"
        verdict = "step53q_pre_domain_selector_can_compose_to_strict_transport_in_extension_non_promoting"
    elif selector_count and near_without_release:
        overall_class = "pre_domain_selector_available_but_release_bottlenecked"
        verdict = "step53q_pre_domain_selector_available_but_release_bottlenecked_non_promoting"
    elif selector_count:
        overall_class = "pre_domain_selector_available_but_transport_absent"
        verdict = "step53q_pre_domain_selector_available_but_transport_absent_non_promoting"
    elif late_without_selector:
        overall_class = "late_context_available_without_selector_transport"
        verdict = "step53q_late_context_available_without_selector_transport_non_promoting"
    else:
        overall_class = "pre_domain_selector_transport_path_absent"
        verdict = "step53q_pre_domain_selector_transport_path_absent_non_promoting"
    checks = {
        "source_53p_loaded": bool(source_53p),
        "source_53p_completed": source_53p.get("phase_status") == "completed_pre_domain_near_carrier_availability_gate",
        "source_53l_loaded": bool(source_53l),
        "three_rows_classified": len(strict_rows) >= 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53QPreDomainSelectorAvailabilityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "strict_rows": strict_rows,
            "counts": {
                "selector_available_rows": selector_count,
                "strict_transport_release_rows": strict_count,
                "selector_near_lift_without_release_rows": near_without_release,
                "late_context_without_selector_transport_rows": late_without_selector,
            },
            "interpretation": (
                "Pre-domain near-carrier presence is available, but the missing function is now stricter: "
                "domain-step support release. Selector availability can lift near context without releasing the "
                "support body, so it is not yet a native generator for the 53L transport/composition function."
            ),
            "next_step": {
                "step_id": "53R",
                "title": "Domain Release Boundary Reframing",
                "mode": "analysis_only",
                "purpose": (
                    "Reframe the native-generator object from near-carrier selector availability to "
                    "selector-plus-domain-release composition, without launching another CUDA search."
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
            "source_53p_summary": _rel(args.source_53p_summary),
            "source_53l_summary": _rel(args.source_53l_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53Q - Pre-Domain Selector Availability Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selector rows: {selector_count}",
                f"- Strict transport-release rows: {strict_count}",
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
                "counts": result["post_result_classification"]["counts"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53R",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
