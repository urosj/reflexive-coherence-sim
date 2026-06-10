#!/usr/bin/env python3
"""P30 Step 56K: audit precursors for post-90 material recovery."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from statistics import mean
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _field, _normal_fields  # noqa: E402
from p30_run_step56d_event_phase_coupling_audit import (  # noqa: E402
    SOURCE_53F_SUMMARY,
    SOURCE_53J_SUMMARY,
    SOURCE_53P_SUMMARY,
    SOURCE_54F_SUMMARY,
    SOURCE_54S_SUMMARY,
    SOURCE_55J_SUMMARY,
    SOURCE_55N_SUMMARY,
    _run_map,
)


SOURCE_56I_SUMMARY = (
    ROOT
    / "outputs/p30/step56i-post90-recovery-boundary-backtest-v1"
    / "p30_step56i_post90_recovery_boundary_backtest_summary.json"
)
SOURCE_56J_SUMMARY = (
    ROOT
    / "outputs/p30/step56j-post90-recovery-evidence-classifier-v1"
    / "p30_step56j_post90_recovery_evidence_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56k_pre_recovery_precursor_audit_summary_v1.json"


INTRO = """\
Step 56K asks whether the post90 material-recovery classifier has a precursor.

56J gave us a reusable local phase classifier, but a classifier is not yet a
generator. 56K therefore looks only at local features available before the
recovery interval:

  pre90 features: step70/75/80/85 and their deltas,
  at90 features: step90 state and the 85-to-90 approach.

If neither separates the post90 boundary, the next design cannot honestly
claim to steer the boundary yet.
"""


STEPS = [70, 75, 80, 85, 90]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 56K pre-recovery precursors.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--source-55n-summary", type=Path, default=SOURCE_55N_SUMMARY)
    parser.add_argument("--source-56i-summary", type=Path, default=SOURCE_56I_SUMMARY)
    parser.add_argument("--source-56j-summary", type=Path, default=SOURCE_56J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56k_pre_recovery_precursor_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _row_features(run: dict[str, Any], args: argparse.Namespace) -> dict[str, float]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks_npz = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks_npz[MASK_KEY], dtype=bool)
    inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool) & ~union
    nx, ny, _, _ = _normal_fields(union)
    out: dict[str, float] = {}
    for step in STEPS:
        c = _field(fields, "post_core_pre_closure__C_field", step)
        high = np.clip(c - float(args.background), 0.0, None)
        jx = _field(fields, "post_J_postclamp__Jx_field", step)
        jy = _field(fields, "post_J_postclamp__Jy_field", step)
        j_out = jx * nx + jy * ny
        out[f"step{step}__mass"] = float(np.sum(high[inner]))
        out[f"step{step}__j_out"] = float(np.mean(j_out[inner]))
    for a, b in zip(STEPS, STEPS[1:]):
        out[f"delta_{a}_{b}__mass"] = float(out[f"step{b}__mass"] - out[f"step{a}__mass"])
        out[f"delta_{a}_{b}__j_out"] = float(out[f"step{b}__j_out"] - out[f"step{a}__j_out"])
    out["delta_70_90__mass"] = float(out["step90__mass"] - out["step70__mass"])
    out["delta_70_90__j_out"] = float(out["step90__j_out"] - out["step70__j_out"])
    out["delta_80_90__mass"] = float(out["step90__mass"] - out["step80__mass"])
    out["delta_80_90__j_out"] = float(out["step90__j_out"] - out["step80__j_out"])
    return out


def _rank(rows: list[dict[str, Any]], allowed) -> list[dict[str, Any]]:
    pos = [row for row in rows if row["post90_material_recovery_pass"]]
    neg = [row for row in rows if not row["post90_material_recovery_pass"]]
    if not pos or not neg:
        return []
    keys = sorted(k for k in rows[0]["features"] if allowed(k))
    ranked = []
    for key in keys:
        pos_vals = [float(row["features"][key]) for row in pos]
        neg_vals = [float(row["features"][key]) for row in neg]
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "positive_gt_negative"
        elif max(pos_vals) < min(neg_vals):
            perfect = "positive_lt_negative"
        pooled = (float(np.std(pos_vals)) + float(np.std(neg_vals)) + 1e-12) / 2.0
        ranked.append(
            {
                "feature": key,
                "positive_mean": float(mean(pos_vals)),
                "negative_mean": float(mean(neg_vals)),
                "effect_size_rough": float(abs(mean(pos_vals) - mean(neg_vals)) / pooled),
                "perfect_separation": perfect,
                "positive_values": pos_vals,
                "negative_values": neg_vals,
            }
        )
    return sorted(ranked, key=lambda item: (item["perfect_separation"] is None, -float(item["effect_size_rough"])))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_54f = _load_json(args.source_54f_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55j = _load_json(args.source_55j_summary)
    source_55n = _load_json(args.source_55n_summary)
    source_56i = _load_json(args.source_56i_summary)
    source_56j = _load_json(args.source_56j_summary)
    run_by_id = _run_map(source_53f, source_53j, source_53p, source_54f, source_54s, source_55j)
    boundary_by_id = {
        str(row["row_id"]): row
        for row in (source_56i.get("post_result_classification") or {}).get("boundary_rows") or []
    }
    class_by_id = {
        str(row["row_id"]): row
        for row in (source_55n.get("post_result_classification") or {}).get("coformation_rows") or []
    }
    rows = []
    for row_id, boundary in sorted(boundary_by_id.items()):
        run = run_by_id.get(row_id)
        if not run:
            continue
        rows.append(
            {
                "row_id": row_id,
                "coformation_class": class_by_id.get(row_id, {}).get("coformation_class"),
                "post90_material_recovery_pass": bool(boundary.get("post90_material_recovery_pass")),
                "features": _row_features(run, args),
            }
        )
    pre90_ranked = _rank(rows, lambda key: "step90" not in key and "_85_90" not in key and "_70_90" not in key and "_80_90" not in key)
    at90_ranked = _rank(rows, lambda key: True)
    pre90_perfect = [row for row in pre90_ranked if row["perfect_separation"]]
    at90_perfect = [row for row in at90_ranked if row["perfect_separation"]]
    if pre90_perfect:
        overall_class = "pre90_precursor_selects_post90_recovery_candidate"
        verdict = "step56k_pre90_precursor_selects_post90_recovery_candidate_non_promoting"
    elif at90_perfect:
        overall_class = "at90_state_selects_post90_recovery_but_pre90_unresolved"
        verdict = "step56k_at90_state_selects_post90_recovery_but_pre90_unresolved_non_promoting"
    else:
        overall_class = "post90_recovery_precursor_unresolved"
        verdict = "step56k_post90_recovery_precursor_unresolved_non_promoting"
    checks = {
        "source_56j_expected_class": (source_56j.get("post_result_classification") or {}).get("overall_class")
        == "post90_material_recovery_reusable_local_phase_classifier",
        "seventeen_rows_loaded": len(rows) == 17,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56KPreRecoveryPrecursorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "precursor_rows": rows,
            "pre90_top_features": pre90_ranked[:12],
            "pre90_perfect_features": pre90_perfect[:12],
            "at90_top_features": at90_ranked[:12],
            "at90_perfect_features": at90_perfect[:12],
            "interpretation": (
                "56K asks whether the clean post90 classifier has an earlier handle. A pre90 separator would be a "
                "candidate generator handle; an at90-only separator would mean the boundary becomes visible only "
                "at the moment of material floor formation; no separator would keep it as a classifier only."
            ),
            "next_step": {
                "step_id": "56L",
                "title": "Precursor Evidence Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether the post90 boundary is designable from pre90 or only observable at/after step90.",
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
            "source_56i_summary": _rel(args.source_56i_summary),
            "source_56j_summary": _rel(args.source_56j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_precursor_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56K - Pre-Recovery Precursor Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Pre90 perfect features: {len(pre90_perfect)}",
                f"- At90 perfect features: {len(at90_perfect)}",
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
                "pre90_perfect_count": len(pre90_perfect),
                "at90_perfect_count": len(at90_perfect),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56L",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
