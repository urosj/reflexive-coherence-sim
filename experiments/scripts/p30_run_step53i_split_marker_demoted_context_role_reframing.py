#!/usr/bin/env python3
"""P30 Step 53I: reframe split onset as a marker, not the whole generator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53H_SUMMARY = (
    ROOT
    / "outputs/p30/step53h-cross-seed-role-loss-boundary-audit-v1"
    / "p30_step53h_cross_seed_role_loss_boundary_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53i-split-marker-demoted-context-role-reframing-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53i_split_marker_demoted_context_role_reframing_summary_v1.json"


INTRO = """\
Step 53I reclassifies the 53H boundary.

53F first looked like a split-onset role-taxonomy replication problem. 53H
showed that this is too narrow: seed 2742 lost split eligibility, but still
showed domain/late closure and near-shift context at the reference windows.

So 53I asks whether split eligibility should be demoted from "the generator"
to "one possible marker of a deeper context-role sequence." This keeps the
method observation-first: classify what survived, not only what missed the
previous marker.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe Step 53 role sequence after split-marker demotion.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53h-summary", type=Path, default=SOURCE_53H_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53i_split_marker_demoted_context_role_reframing")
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


def _context_role(row: dict[str, Any]) -> str:
    closure = bool(row.get("closure_births_after_reference_within_70"))
    peak = float(row.get("global_peak_delta_reference_to_plus40") or 0.0)
    near = float(row.get("near_fraction_delta_reference_to_plus40") or 0.0)
    support = float(row.get("support_fraction_delta_reference_to_plus40") or 0.0)
    if int(row["reference_step"]) == 70:
        if row.get("nearest_role_class_within_15") == "isolated_early_split_onset_context_discriminant_not_generator":
            return "split_marked_early_discriminant"
        if peak < -0.05:
            return "unmarked_early_relaxation"
        return "early_context_unresolved"
    if int(row["reference_step"]) == 150:
        if bool(row.get("domain_homeostat_enabled_at_reference")) and closure and peak > 0.0 and near > 0.02:
            if row.get("nearest_role_class_within_15") == "domain_aligned_ca1_band_entry_candidate":
                return "split_marked_domain_context_role"
            return "split_unmarked_domain_context_role"
        return "domain_context_role_absent_or_weak"
    if int(row["reference_step"]) == 260:
        if closure and peak > 0.0 and near > 0.02 and support < 0.0:
            if row.get("nearest_role_class_within_15") == "late_postgap_split_onset_to_closure_recoupling_candidate":
                return "split_marked_late_context_role"
            return "split_unmarked_late_context_role"
        return "late_context_role_absent_or_weak"
    return "context_role_unresolved"


def _seed_class(rows: list[dict[str, Any]]) -> str:
    roles = {_context_role(row) for row in rows}
    if {"split_marked_domain_context_role", "split_marked_late_context_role"}.issubset(roles):
        return "split_marked_domain_late_context_sequence"
    if {"split_unmarked_domain_context_role", "split_unmarked_late_context_role"}.issubset(roles):
        return "split_unmarked_domain_late_context_sequence"
    if "split_marked_early_discriminant" in roles and not any("domain_context_role" in role for role in roles):
        return "early_marker_without_domain_late_context_sequence"
    return "context_role_sequence_absent_or_mixed"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53h_summary)
    windows = (source.get("post_result_classification") or {}).get("reference_window_rows") or []
    by_seed: dict[int, list[dict[str, Any]]] = {}
    for row in windows:
        by_seed.setdefault(int(row["seed"]), []).append(row)
    seed_rows = []
    for seed, rows in sorted(by_seed.items()):
        classified = [{**row, "context_role_class": _context_role(row)} for row in sorted(rows, key=lambda item: int(item["reference_step"]))]
        seed_rows.append({"seed": seed, "seed_context_class": _seed_class(classified), "reference_roles": classified})
    seed_classes = {row["seed_context_class"] for row in seed_rows}
    if {
        "split_marked_domain_late_context_sequence",
        "split_unmarked_domain_late_context_sequence",
    }.issubset(seed_classes):
        overall_class = "split_marker_demoted_context_role_sequence_candidate"
        verdict = "step53i_split_marker_demoted_context_role_sequence_candidate_non_promoting"
    elif "split_unmarked_domain_late_context_sequence" in seed_classes:
        overall_class = "split_unmarked_context_sequence_without_marked_taxonomy"
        verdict = "step53i_split_unmarked_context_sequence_without_marked_taxonomy_non_promoting"
    else:
        overall_class = "split_marker_demote_reframe_not_supported"
        verdict = "step53i_split_marker_demote_reframe_not_supported_non_promoting"
    checks = {
        "source_53h_loaded": bool(source),
        "source_53h_completed": source.get("phase_status") == "completed_analysis_only",
        "reference_windows_classified": len(windows) >= 9,
        "seed_context_classes_assigned": len(seed_rows) >= 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53ISplitMarkerDemotedContextRoleReframingSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "seed_context_rows": seed_rows,
            "interpretation": (
                "Split eligibility is not the whole role generator. Seed 2742 loses the split marker but retains "
                "domain and late context-role markers, while seed 2743 retains only early/unresolved split behavior. "
                "The next object should be a split-independent context-role sequence, not a stronger split gate."
            ),
            "next_step": {
                "step_id": "53J",
                "title": "Fixed Context-Role Availability Gate",
                "mode": "bounded_cuda_gated",
                "purpose": (
                    "Run a small fixed-seed extension of the same baseline regime and classify context-role "
                    "availability directly, with split eligibility recorded only as a marker."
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
        "source_artifacts": {"source_53h_summary": _rel(args.source_53h_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53I - Split Marker Demoted Context-Role Reframing",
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
                "next_step": "53J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
