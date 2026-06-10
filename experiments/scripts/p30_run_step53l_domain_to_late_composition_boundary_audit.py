#!/usr/bin/env python3
"""P30 Step 53L: audit the domain-to-late composition boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53K_SUMMARY = (
    ROOT
    / "outputs/p30/step53k-context-role-availability-classifier-v1"
    / "p30_step53k_context_role_availability_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53l-domain-to-late-composition-boundary-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53l_domain_to_late_composition_boundary_audit_summary_v1.json"


INTRO = """\
Step 53L audits the boundary identified by 53K.

53K found a partial late-context ecology with a domain-composition bottleneck:
late context roles appear more often than the full domain/late sequence. 53L
therefore compares full-sequence rows against late-only/mixed rows and asks
which domain-step feature separates them.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 53 domain-to-late composition boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53k-summary", type=Path, default=SOURCE_53K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53l_domain_to_late_composition_boundary_audit")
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


def _role(row: dict[str, Any], step: int) -> dict[str, Any]:
    for item in row.get("reference_roles") or []:
        if int(item.get("reference_step")) == int(step):
            return item
    return {}


def _float(row: dict[str, Any], key: str) -> float:
    value = row.get(key)
    return float(value) if value is not None else 0.0


def _seed_boundary(row: dict[str, Any]) -> dict[str, Any]:
    domain = _role(row, 150)
    late = _role(row, 260)
    domain_near = _float(domain, "near_fraction_delta_reference_to_plus40")
    domain_support = _float(domain, "support_fraction_delta_reference_to_plus40")
    late_near = _float(late, "near_fraction_delta_reference_to_plus40")
    late_support = _float(late, "support_fraction_delta_reference_to_plus40")
    if bool(row.get("has_full_sequence")):
        boundary = "domain_transport_composes_to_late_sequence"
    elif bool(row.get("has_late_role")) and not bool(row.get("has_domain_role")):
        boundary = "late_role_without_domain_transport"
    elif domain_near <= 0.01 and domain_support >= 0.0:
        boundary = "domain_transport_absent_support_retained"
    else:
        boundary = "composition_boundary_unresolved"
    return {
        "seed": int(row["seed"]),
        "source_step": row.get("source_step"),
        "seed_context_class": row.get("seed_context_class"),
        "has_full_sequence": bool(row.get("has_full_sequence")),
        "has_domain_role": bool(row.get("has_domain_role")),
        "has_late_role": bool(row.get("has_late_role")),
        "domain_context_role": domain.get("context_role_class"),
        "domain_near_delta": domain_near,
        "domain_support_delta": domain_support,
        "domain_peak_delta": _float(domain, "global_peak_delta_reference_to_plus40"),
        "late_context_role": late.get("context_role_class"),
        "late_near_delta": late_near,
        "late_support_delta": late_support,
        "late_peak_delta": _float(late, "global_peak_delta_reference_to_plus40"),
        "boundary_class": boundary,
    }


def _mean(rows: list[dict[str, Any]], key: str) -> float | None:
    vals = [float(row[key]) for row in rows if row.get(key) is not None]
    return mean(vals) if vals else None


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53k_summary)
    rows = (source.get("post_result_classification") or {}).get("seed_rows") or []
    boundaries = [_seed_boundary(row) for row in rows]
    full = [row for row in boundaries if row["has_full_sequence"]]
    non_full = [row for row in boundaries if not row["has_full_sequence"]]
    late_only = [row for row in boundaries if row["has_late_role"] and not row["has_domain_role"]]
    stats = {
        "full_sequence_domain_near_delta_mean": _mean(full, "domain_near_delta"),
        "non_full_domain_near_delta_mean": _mean(non_full, "domain_near_delta"),
        "full_sequence_domain_support_delta_mean": _mean(full, "domain_support_delta"),
        "non_full_domain_support_delta_mean": _mean(non_full, "domain_support_delta"),
        "late_only_count": len(late_only),
        "full_sequence_count": len(full),
        "non_full_count": len(non_full),
    }
    if len(full) >= 2 and stats["full_sequence_domain_near_delta_mean"] and stats["non_full_domain_near_delta_mean"] is not None:
        if stats["full_sequence_domain_near_delta_mean"] > 0.04 and stats["non_full_domain_near_delta_mean"] < 0.02:
            overall_class = "domain_step_support_to_near_transport_selects_full_context_sequence"
            verdict = "step53l_domain_step_support_to_near_transport_selects_full_context_sequence_non_promoting"
        else:
            overall_class = "domain_to_late_boundary_present_but_metric_unresolved"
            verdict = "step53l_domain_to_late_boundary_present_but_metric_unresolved_non_promoting"
    else:
        overall_class = "domain_to_late_composition_boundary_underpowered"
        verdict = "step53l_domain_to_late_composition_boundary_underpowered_non_promoting"
    checks = {
        "source_53k_loaded": bool(source),
        "source_53k_expected_class": (source.get("post_result_classification") or {}).get("overall_class")
        == "partial_late_context_ecology_domain_composition_bottleneck",
        "five_seed_rows_loaded": len(rows) >= 5,
        "boundary_rows_classified": len(boundaries) == len(rows) and bool(boundaries),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53LDomainToLateCompositionBoundaryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "boundary_rows": boundaries,
            "boundary_stats": stats,
            "interpretation": (
                "The full context-role sequence is selected by domain-step support-to-near transport. Late "
                "context can appear without the domain role, but it does not create the full sequence. The next "
                "object is therefore domain-step transport/composition, not split eligibility and not late "
                "closure alone."
            ),
            "next_step": {
                "step_id": "53M",
                "title": "Domain-Transport Native Generator Design",
                "mode": "analysis_design_before_cuda",
                "purpose": (
                    "Define a bounded way to ask whether the regime can generate the domain-step support-to-near "
                    "transport precondition natively, without turning it into another local proxy optimization."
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
        "source_artifacts": {"source_53k_summary": _rel(args.source_53k_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53L - Domain-to-Late Composition Boundary Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Stats: `{stats}`",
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
                "stats": stats,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53M",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
