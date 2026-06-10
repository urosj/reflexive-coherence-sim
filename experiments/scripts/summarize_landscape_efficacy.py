#!/usr/bin/env python3
"""Summarize baseline-vs-composed Paper-15 efficacy metrics into stable artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, required=True, help="Root containing per-condition Tier B outputs.")
    parser.add_argument("--sim-stem", type=str, default="simulation-v16-cuda", help="Simulation stem folder in Tier B outputs.")
    parser.add_argument("--seed", type=int, default=1, help="Seed id used in Tier B runs.")
    parser.add_argument(
        "--conditions",
        type=str,
        default="blob,cell-0,cell-1,cell-2,cell-3,cell-4",
        help="Comma-separated condition order.",
    )
    parser.add_argument(
        "--thresholds-json",
        type=Path,
        required=True,
        help="Paper-15 landscape threshold file (expects OCR/FRG/LCE/RLI gates).",
    )
    parser.add_argument(
        "--allow-mixed-suites",
        action="store_true",
        help="Allow mixing frg_suite A/B rows in one summary (default: false).",
    )
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for summary artifacts.")
    return parser.parse_args()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None


def _safe_bool(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"1", "true", "yes", "y"}:
            return True
        if v in {"0", "false", "no", "n"}:
            return False
    return None


def _meets(metric: float | None, threshold: float) -> bool:
    return metric is not None and float(metric) >= float(threshold)


def _abs_meets(metric: float | None, threshold: float) -> bool:
    return metric is not None and abs(float(metric)) >= float(threshold)


def _preferred_scores_packet(run_dir: Path) -> Path:
    for name in ("tierC_scores.json", "scores_B.json"):
        p = run_dir / name
        if not p.exists():
            continue
        try:
            payload = _load_json(p)
        except Exception:
            continue
        if str(payload.get("frg_suite") or "").strip() == "B":
            return p
    return run_dir / "scores.json"


def _plot_metric_panel(out_path: Path, rows: list[dict[str, Any]]) -> None:
    labels = [row["condition"] for row in rows]
    x = np.arange(len(labels))

    ocr = np.asarray([row.get("OCR_active_median_rb") or 0.0 for row in rows], dtype=np.float64)
    frg1 = np.asarray([row.get("FRG1_median") or 0.0 for row in rows], dtype=np.float64)
    frg2 = np.asarray([row.get("FRG2_median") or 0.0 for row in rows], dtype=np.float64)
    lce = np.asarray([row.get("LCE_C_auc") or 0.0 for row in rows], dtype=np.float64)
    drli = np.asarray([row.get("DeltaRLI_auc") or 0.0 for row in rows], dtype=np.float64)

    fig, axes = plt.subplots(3, 2, figsize=(12, 10), dpi=120)
    axes = axes.ravel()

    axes[0].bar(x, ocr, color="#2563eb")
    axes[0].set_title("OCR_active (rb median)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels, rotation=20)

    axes[1].bar(x - 0.15, frg1, width=0.3, label="FRG1", color="#16a34a")
    axes[1].bar(x + 0.15, frg2, width=0.3, label="FRG2", color="#0ea5e9")
    axes[1].set_title("FRG medians")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, rotation=20)
    axes[1].legend(fontsize=8)

    axes[2].bar(x, lce, color="#7c3aed")
    axes[2].set_title("LCE_C AUC")
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(labels, rotation=20)

    axes[3].bar(x, drli, color="#ea580c")
    axes[3].set_title("DeltaRLI AUC")
    axes[3].set_xticks(x)
    axes[3].set_xticklabels(labels, rotation=20)

    # Threshold pass count panel
    pass_counts = np.asarray([int(row.get("pass_count", 0)) for row in rows], dtype=np.int64)
    axes[4].bar(x, pass_counts, color="#334155")
    axes[4].set_ylim(0, 6)
    axes[4].set_title("Gate Pass Count (6 metrics)")
    axes[4].set_xticks(x)
    axes[4].set_xticklabels(labels, rotation=20)

    # Decision panel
    decision_map = {"Formal-only": 0, "Weak-effective": 1, "Effective": 2}
    dec_vals = np.asarray([decision_map.get(str(row.get("decision_loose")), 0) for row in rows], dtype=np.int64)
    axes[5].bar(x, dec_vals, color="#0f766e")
    axes[5].set_yticks([0, 1, 2])
    axes[5].set_yticklabels(["Formal-only", "Weak-effective", "Effective"])
    axes[5].set_title("Tier-B Decision (Loose)")
    axes[5].set_xticks(x)
    axes[5].set_xticklabels(labels, rotation=20)

    for ax in axes:
        ax.grid(alpha=0.2)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _write_markdown_report(
    *,
    out_path: Path,
    rows: list[dict[str, Any]],
    thresholds: dict[str, float],
    directionality: dict[str, Any],
    runs_root: Path,
) -> None:
    lines = [
        "# Paper-15 Iteration-5 Efficacy Summary",
        "",
        f"- runs_root: `{runs_root}`",
        f"- thresholds_file: `experiments/scripts/landscape_readback_thresholds.json`",
        "",
        "## Metrics Table",
        "",
        "| condition | frg_suite | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | pass_count | all_pass | decision_loose | decision_strict |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for row in rows:
        lines.append(
            "| "
            f"{row['condition']} | {row['frg_suite']} | {row['OCR_active_median_rb']} | {row['FRG1_median']} | {row['FRG2_median']} | "
            f"{row['FRG_saturation_ratio']} | {row['LCE_C_auc']} | {row['DeltaRLI_auc']} | "
            f"{row['pass_count']} | {row['all_pass']} | {row['decision_loose']} | {row['decision_strict']} |"
        )

    lines.extend(
        [
            "",
            "## Directionality Checks",
            "",
            f"- cell0_to_cell4_present: `{directionality['cell0_to_cell4_present']}`",
            f"- movement_non_degenerate: `{directionality['movement_non_degenerate']}`",
            f"- delta_OCR_active: `{directionality['delta_OCR_active']}`",
            f"- delta_FRG1: `{directionality['delta_FRG1']}`",
            f"- delta_FRG2: `{directionality['delta_FRG2']}`",
            f"- delta_LCE_auc: `{directionality['delta_LCE_auc']}`",
            f"- delta_DeltaRLI_auc: `{directionality['delta_DeltaRLI_auc']}`",
            "",
            "## Thresholds Used",
            "",
        ]
    )
    for key in sorted(thresholds.keys()):
        lines.append(f"- `{key}` = `{thresholds[key]}`")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    args = _parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    thresholds_raw = _load_json(args.thresholds_json)
    thresholds = {
        "OCR_active_min": float(thresholds_raw["OCR_active_min"]),
        "FRG1_min": float(thresholds_raw["FRG1_min"]),
        "FRG2_min": float(thresholds_raw["FRG2_min"]),
        "FRG_saturation_ratio_min": float(thresholds_raw["FRG_saturation_ratio_min"]),
        "LCE_auc_min": float(thresholds_raw["LCE_auc_min"]),
        "DeltaRLI_auc_abs_min": float(thresholds_raw["DeltaRLI_auc_abs_min"]),
    }

    conditions = [c.strip() for c in args.conditions.split(",") if c.strip()]
    if not conditions:
        raise ValueError("No conditions provided")

    rows: list[dict[str, Any]] = []
    for condition in conditions:
        run_dir = args.runs_root / condition / args.sim_stem / f"seed-{args.seed}"
        scores_path = _preferred_scores_packet(run_dir)
        if not scores_path.exists():
            raise FileNotFoundError(f"Missing scores for condition={condition}: {scores_path}")

        scores = _load_json(scores_path)
        frg_suite = str(scores.get("frg_suite") or "").strip()
        if frg_suite not in {"A", "B"}:
            raise ValueError(f"Missing or invalid frg_suite in {scores_path}: {frg_suite!r}")
        if frg_suite == "B":
            ocr_active = _safe_float(scores.get("OCR_active_B"))
            frg1 = _safe_float(scores.get("FRG1_B"))
            frg2 = _safe_float(scores.get("FRG2_B"))
            frg_ratio = _safe_float(scores.get("FRG_ratio_B"))
            lce_auc = _safe_float(scores.get("LCE_C_auc"))
            drli_auc = _safe_float(scores.get("DeltaRLI_auc"))
            decision_loose = str(
                scores.get("decision_gain_stability", scores.get("decision_gain_stability_B", scores.get("decision_loose", scores.get("decision"))))
            )
            decision_strict = str(
                scores.get("decision_gain_stability", scores.get("decision_gain_stability_B", scores.get("decision_strict", "Not-effective")))
            )
            paper15_effective = None
        else:
            ocr_active = _safe_float(scores.get("OCR_active_median_rb"))
            frg1 = _safe_float(scores.get("FRG1_median"))
            frg2 = _safe_float(scores.get("FRG2_median"))
            frg_ratio = _safe_float(scores.get("FRG_saturation_ratio"))
            lce_auc = _safe_float(scores.get("LCE_C_auc"))
            drli_auc = _safe_float(scores.get("DeltaRLI_auc"))
            decision_loose = str(scores.get("decision_loose", scores.get("decision")))
            decision_strict = str(scores.get("decision_strict", "Not-effective"))
            paper15_effective = _safe_bool(scores.get("paper15_effective"))
        row: dict[str, Any] = {
            "condition": condition,
            "scores_path": str(scores_path),
            "frg_suite": frg_suite,
            "decision": decision_loose,
            "decision_loose": decision_loose,
            "decision_strict": decision_strict,
            "paper15_effective": paper15_effective,
            "OCR_active_median_rb": ocr_active,
            "FRG1_median": frg1,
            "FRG2_median": frg2,
            "FRG_saturation_ratio": frg_ratio,
            "LCE_C_auc": lce_auc,
            "DeltaRLI_auc": drli_auc,
        }

        gates = {
            "ocr_pass": _meets(row["OCR_active_median_rb"], thresholds["OCR_active_min"]),
            "frg1_pass": _meets(row["FRG1_median"], thresholds["FRG1_min"]),
            "frg2_pass": _meets(row["FRG2_median"], thresholds["FRG2_min"]),
            "frg_ratio_pass": _meets(row["FRG_saturation_ratio"], thresholds["FRG_saturation_ratio_min"]),
            "lce_pass": _meets(row["LCE_C_auc"], thresholds["LCE_auc_min"]),
            "drli_pass": _abs_meets(row["DeltaRLI_auc"], thresholds["DeltaRLI_auc_abs_min"]),
        }
        row.update(gates)
        row["pass_count"] = int(sum(1 for k in gates.values() if k))
        row["all_pass"] = bool(all(gates.values()))
        if row["paper15_effective"] is None:
            row["paper15_effective"] = bool(row["all_pass"])
        if "decision_strict" not in row or not row["decision_strict"]:
            row["decision_strict"] = "Effective" if row["paper15_effective"] else "Not-effective"

        rows.append(row)

    suites = {row["frg_suite"] for row in rows}
    if len(suites) > 1 and not args.allow_mixed_suites:
        raise ValueError(f"Mixed frg_suite rows detected ({sorted(suites)}). Re-run with --allow-mixed-suites to override.")

    # Directionality check: compare Cell-0 and Cell-4 metric movement.
    by_name = {row["condition"]: row for row in rows}
    c0 = by_name.get("cell-0")
    c4 = by_name.get("cell-4")

    directionality: dict[str, Any] = {
        "cell0_to_cell4_present": c0 is not None and c4 is not None,
        "movement_non_degenerate": False,
        "delta_OCR_active": None,
        "delta_FRG1": None,
        "delta_FRG2": None,
        "delta_LCE_auc": None,
        "delta_DeltaRLI_auc": None,
    }
    if c0 is not None and c4 is not None:
        d_ocr = _safe_float(c4["OCR_active_median_rb"])
        if d_ocr is not None and c0["OCR_active_median_rb"] is not None:
            d_ocr = d_ocr - float(c0["OCR_active_median_rb"])

        d_frg1 = _safe_float(c4["FRG1_median"])
        if d_frg1 is not None and c0["FRG1_median"] is not None:
            d_frg1 = d_frg1 - float(c0["FRG1_median"])

        d_frg2 = _safe_float(c4["FRG2_median"])
        if d_frg2 is not None and c0["FRG2_median"] is not None:
            d_frg2 = d_frg2 - float(c0["FRG2_median"])

        d_lce = _safe_float(c4["LCE_C_auc"])
        if d_lce is not None and c0["LCE_C_auc"] is not None:
            d_lce = d_lce - float(c0["LCE_C_auc"])

        d_drli = _safe_float(c4["DeltaRLI_auc"])
        if d_drli is not None and c0["DeltaRLI_auc"] is not None:
            d_drli = d_drli - float(c0["DeltaRLI_auc"])

        directionality.update(
            {
                "delta_OCR_active": d_ocr,
                "delta_FRG1": d_frg1,
                "delta_FRG2": d_frg2,
                "delta_LCE_auc": d_lce,
                "delta_DeltaRLI_auc": d_drli,
            }
        )

        cell4_gate = bool(c4["all_pass"])
        any_delta = any(
            val is not None and abs(float(val)) >= 1e-6
            for val in (d_ocr, d_frg1, d_frg2, d_lce, d_drli)
        )
        directionality["movement_non_degenerate"] = bool(cell4_gate and any_delta)

    json_out = {
        "schema_name": "LandscapeEfficacySummary",
        "schema_version": "1.0.0",
        "runs_root": str(args.runs_root),
        "sim_stem": args.sim_stem,
        "seed": int(args.seed),
        "conditions": rows,
        "thresholds": thresholds,
        "directionality": directionality,
    }

    out_json = args.out_dir / "comparison_summary.json"
    out_tsv = args.out_dir / "comparison_metrics.tsv"
    out_md = args.out_dir / "comparison_summary.md"
    out_panel = args.out_dir / "comparison_panel.png"

    out_json.write_text(json.dumps(json_out, indent=2, sort_keys=True), encoding="utf-8")

    with out_tsv.open("w", encoding="utf-8") as handle:
        handle.write(
            "condition\tfrg_suite\tOCR_active_median_rb\tFRG1_median\tFRG2_median\tFRG_saturation_ratio\t"
            "LCE_C_auc\tDeltaRLI_auc\tpass_count\tall_pass\tdecision_loose\tdecision_strict\tpaper15_effective\n"
        )
        for row in rows:
            handle.write(
                f"{row['condition']}\t{row['frg_suite']}\t{row['OCR_active_median_rb']}\t{row['FRG1_median']}\t{row['FRG2_median']}\t"
                f"{row['FRG_saturation_ratio']}\t{row['LCE_C_auc']}\t{row['DeltaRLI_auc']}\t"
                f"{row['pass_count']}\t{int(bool(row['all_pass']))}\t{row['decision_loose']}\t"
                f"{row['decision_strict']}\t{int(bool(row['paper15_effective']))}\n"
            )

    _plot_metric_panel(out_panel, rows)
    _write_markdown_report(
        out_path=out_md,
        rows=rows,
        thresholds=thresholds,
        directionality=directionality,
        runs_root=args.runs_root,
    )

    print(f"[OK] summary json: {out_json}")
    print(f"[OK] summary tsv: {out_tsv}")
    print(f"[OK] summary md: {out_md}")
    print(f"[OK] panel: {out_panel}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
