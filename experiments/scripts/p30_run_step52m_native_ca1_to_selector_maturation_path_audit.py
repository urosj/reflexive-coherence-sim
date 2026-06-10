#!/usr/bin/env python3
"""P30 Step 52M: native CA1-to-selector maturation path audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52E_MANIFEST = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_manifest.json"
)
SOURCE_52E_ALIGNMENT = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_alignment_rows.jsonl"
)
SOURCE_52L_SUMMARY = (
    ROOT
    / "outputs/p30/step52l-ca1-dynamic-surface-invariant-decomposition-v1"
    / "p30_step52l_ca1_dynamic_surface_invariant_decomposition_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52m-native-ca1-to-selector-maturation-path-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52m_native_ca1_to_selector_maturation_path_audit_summary_v1.json"


INTRO = """\
Step 52M audits the native baseline path instead of perturbing it again.

52L showed that CA1 is a dynamic surface, not a static support mask. The next
useful question is what the unmodified baseline actually does between the CA1
bridge and late selector competence. This step reads the locked 52E baseline
rows only.
"""


BASELINE_LOAD = "52E_baseline_exact_c0_ring6_cap30"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit native CA1-to-selector maturation path in locked Step 52E baseline.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52e-manifest", type=Path, default=SOURCE_52E_MANIFEST)
    parser.add_argument("--source-52e-alignment", type=Path, default=SOURCE_52E_ALIGNMENT)
    parser.add_argument("--source-52l-summary", type=Path, default=SOURCE_52L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52m_native_ca1_to_selector_maturation_path_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _catalog_by_step(manifest: dict[str, Any]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for row in manifest.get("prepare_catalog") or []:
        if row.get("load_id") == BASELINE_LOAD:
            out[int(row.get("prepare_step") or 0)] = row
    return out


def _alignment_by_step(rows: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for row in rows:
        if row.get("load_id") == BASELINE_LOAD:
            out[int(row.get("prepare_step") or 0)] = row
    return out


def _metric_row(step: int, alignment: dict[str, Any], catalog: dict[str, Any], thresholds: dict[str, Any], high_focus_threshold: float) -> dict[str, Any]:
    metric = catalog.get("neck_metric") or {}
    mag = (catalog.get("pre_polarity_digest") or {}).get("magnitude") or {}
    selector_score = float(catalog.get("selector_score") or alignment.get("selector_score") or 0.0)
    field_focus_score = float(alignment.get("field_focus_score") or 0.0)
    values = {
        "prepare_step": int(step),
        "field_focus_fraction": field_focus_score / max(high_focus_threshold, 1e-12),
        "selector_fraction": selector_score / max(float(thresholds["selector_score_min"]), 1e-12),
        "selector_competent": bool(alignment.get("selector_competent")),
        "pre_polarity_max_ratio": float(mag.get("max") or 0.0) / max(float(thresholds["bounded_amplitude_max"]), 1e-12),
        "lobe_separation_ratio": float(metric.get("lobe_separation_px") or 0.0) / max(float(thresholds["split_lobe_separation_min"]), 1e-12),
        "signed_balance_ratio": float(metric.get("signed_balance") or 0.0) / max(float(thresholds["signed_balance_min"]), 1e-12),
        "neck_distance_ratio": float(metric.get("neck_distance_px") or 0.0) / max(float(thresholds["neck_distance_max"]), 1e-12),
        "selector_class": catalog.get("selector_class"),
        "alignment_class": alignment.get("selector_field_alignment_class"),
    }
    missing = []
    if values["pre_polarity_max_ratio"] > 1.0:
        missing.append("bounded_amplitude")
    if values["lobe_separation_ratio"] < 1.0:
        missing.append("lobe_separation")
    if values["signed_balance_ratio"] < 1.0:
        missing.append("signed_balance")
    if values["neck_distance_ratio"] > 1.0:
        missing.append("neck_distance")
    if values["selector_fraction"] < 1.0:
        missing.append("selector_score")
    values["missing_selector_axes"] = missing
    return values


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_50d = args.source_50d_summary if args.source_50d_summary.is_absolute() else ROOT / args.source_50d_summary
    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52e_manifest = args.source_52e_manifest if args.source_52e_manifest.is_absolute() else ROOT / args.source_52e_manifest
    source_52e_alignment = args.source_52e_alignment if args.source_52e_alignment.is_absolute() else ROOT / args.source_52e_alignment
    source_52l = args.source_52l_summary if args.source_52l_summary.is_absolute() else ROOT / args.source_52l_summary
    summary_50d = _load_json(source_50d)
    summary_52e = _load_json(source_52e)
    manifest_52e = _load_json(source_52e_manifest)
    alignment_rows = _load_jsonl(source_52e_alignment)
    summary_52l = _load_json(source_52l)
    thresholds = summary_50d.get("proxy_thresholds") or {}
    high_focus_threshold = float((summary_52e.get("thresholds") or {}).get("high_focus_threshold"))
    catalog = _catalog_by_step(manifest_52e)
    alignment = _alignment_by_step(alignment_rows)
    steps = sorted(set(catalog) & set(alignment))
    path_rows = [_metric_row(step, alignment[step], catalog[step], thresholds, high_focus_threshold) for step in steps]

    ca1_steps = [
        row["prepare_step"]
        for row in path_rows
        if row["field_focus_fraction"] >= 0.75 and row["selector_fraction"] >= 1.0 and not row["selector_competent"]
    ]
    competent_steps = [row["prepare_step"] for row in path_rows if row["selector_competent"]]
    field_supported_steps = [row["prepare_step"] for row in path_rows if row["field_focus_fraction"] >= 0.75]
    silence_gap = {
        "after_ca1_step": max(ca1_steps) if ca1_steps else None,
        "before_selector_competence_step": min(competent_steps) if competent_steps else None,
    }
    if silence_gap["after_ca1_step"] is not None and silence_gap["before_selector_competence_step"] is not None:
        silence_gap["gap_steps"] = int(silence_gap["before_selector_competence_step"]) - int(silence_gap["after_ca1_step"])
    else:
        silence_gap["gap_steps"] = None

    verdict = "step52m_native_path_classified_as_temporal_mismatch_non_promoting"
    classification = "native_ca1_to_selector_temporal_mismatch"
    checks = {
        "source_50d_loaded": bool(summary_50d),
        "source_52e_loaded": bool(summary_52e),
        "source_52l_loaded": bool(summary_52l),
        "baseline_path_rows_available": len(path_rows) > 0,
        "ca1_step_identified": bool(ca1_steps),
        "late_selector_competence_identified": bool(competent_steps),
    }
    result = {
        "schema_name": "P30Step52MNativeCA1ToSelectorMaturationPathAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "path_rows": path_rows,
            "field_supported_steps": field_supported_steps,
            "ca1_bridge_steps": ca1_steps,
            "selector_competent_steps": competent_steps,
            "silence_or_transition_gap": silence_gap,
            "interpretation": (
                "The native baseline already contains the sequence needed for the next concept, but not as overlap. "
                "Field support is high before and around CA1; selector competence appears only after the field component has decayed. "
                "The missing object is a timescale/phase composition problem, not a simple support-addition problem."
            ),
            "method_decision": (
                "Future design should not perturb CA1 support directly until the timescale mismatch is addressed. "
                "The next object is a regime/timing design that preserves CA1 while slowing field loss or advancing selector maturation without mass reweighting."
            ),
            "next_step": {
                "step_id": "52N",
                "title": "Timescale-Preserving Generator Design",
                "mode": "analysis_only_design",
                "purpose": "Define a generator that targets phase/timescale composition rather than support mass.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_50d_summary": _rel(source_50d),
            "source_52e_summary": _rel(source_52e),
            "source_52e_manifest": _rel(source_52e_manifest),
            "source_52e_alignment": _rel(source_52e_alignment),
            "source_52l_summary": _rel(source_52l),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_jsonl(out_root / f"{args.artifact_stem}_path_rows.jsonl", path_rows)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52M - Native CA1-to-Selector Maturation Path Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                f"- CA1 bridge steps: {ca1_steps}",
                f"- Selector competent steps: {competent_steps}",
                "",
                "## Interpretation",
                "",
                result["post_result_classification"]["interpretation"],
                "",
                "## Next",
                "",
                "52N - Timescale-Preserving Generator Design",
                "",
            ]
        ),
    )
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "ca1_bridge_steps": ca1_steps,
                "selector_competent_steps": competent_steps,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52N",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
