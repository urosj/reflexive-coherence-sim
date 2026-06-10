#!/usr/bin/env python3
"""Summarize Paper-16 Iteration-5 rotation matrix runs into stable artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
import base64
import math


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest-json", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    return ap.parse_args()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except Exception:
        return None
    if not math.isfinite(out):
        return None
    return out


def _metric_or_none(flag: bool, value: float | None) -> float | None:
    if not flag:
        return None
    return value


def _fmt_metric(value: float | None, *, attributable: bool) -> str:
    if not attributable:
        return "n/a (envelope-dirty)"
    if value is None:
        return "n/a"
    return f"{value:.6g}"


def _write_tsv(path: Path, rows: list[dict[str, Any]], headers: list[str]) -> None:
    lines = ["\t".join(headers)]
    for row in rows:
        vals = []
        for h in headers:
            v = row.get(h)
            if isinstance(v, bool):
                vals.append("true" if v else "false")
            elif v is None:
                vals.append("")
            else:
                vals.append(str(v))
        lines.append("\t".join(vals))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _plot_panel(path: Path, rows: list[dict[str, Any]]) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        # Keep summary generation usable in minimal Python environments.
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(
            base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO7Zz4kAAAAASUVORK5CYII="
            )
        )
        return

    labels = [f"{r['condition']}:{r['case_id']}" for r in rows]
    x = list(range(len(rows)))
    ocr = [r.get("OCR_active_attrib") or 0.0 for r in rows]
    frg = [r.get("FRG1_attrib") or 0.0 for r in rows]
    lce = [r.get("LCE_C_auc_attrib") or 0.0 for r in rows]
    fig, axes = plt.subplots(3, 1, figsize=(max(10.0, 0.42 * len(rows)), 8.5), dpi=120, sharex=True)
    axes[0].bar(x, ocr, color="#2563eb")
    axes[0].set_ylabel("OCR_active")
    axes[0].set_title("Attributable OCR_active by case")
    axes[1].bar(x, frg, color="#16a34a")
    axes[1].set_ylabel("FRG1")
    axes[1].set_title("Attributable FRG1 by case")
    axes[2].bar(x, lce, color="#7c3aed")
    axes[2].set_ylabel("LCE_C_auc")
    axes[2].set_title("Attributable LCE_C_auc by case")
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(labels, rotation=75, ha="right", fontsize=7)
    for ax in axes:
        ax.grid(alpha=0.25)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    args = _parse_args()
    manifest = _load_json(args.manifest_json)
    cases = manifest.get("cases") or []
    if not isinstance(cases, list) or not cases:
        raise ValueError("Manifest has no cases")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    sidecar_paths: list[str] = []
    thresholds_first: dict[str, Any] | None = None
    rotation_defaults_first: dict[str, Any] | None = None
    audits_first: dict[str, Any] | None = None

    for case in cases:
        packet_dir = Path(str(case["packet_dir"]))
        scores_path = Path(str(case["scores_json"]))
        if not scores_path.exists():
            continue
        scores = _load_json(scores_path)
        frg_envelope_clean = bool(scores.get("frg_envelope_clean", True))
        attribution = "beta_attributable" if frg_envelope_clean else "non_attributable_rotation_envelope"

        ocr = _safe_float(scores.get("OCR_active_median_rb"))
        frg1 = _safe_float(scores.get("FRG1_median"))
        frg2 = _safe_float(scores.get("FRG2_median"))
        lce_auc = _safe_float(scores.get("LCE_C_auc"))
        drli_auc = _safe_float(scores.get("DeltaRLI_auc"))
        morph = scores.get("morphology_by_branch") or {}
        rb_morph = morph.get("rb") if isinstance(morph, dict) else {}
        rb_tail = rb_morph.get("metrics_tail") if isinstance(rb_morph, dict) else {}
        rb_ratios = rb_morph.get("ratios") if isinstance(rb_morph, dict) else {}
        row = {
            "run_id": f"{case.get('condition')}__{case.get('case_id')}",
            "tier": case.get("tier", "C"),
            "condition": case.get("condition"),
            "cell_id": case.get("cell_id", case.get("condition")),
            "envelope_hash": case.get("envelope_hash"),
            "case_id": case.get("case_id"),
            "group": case.get("group"),
            "preset_name": case.get("preset_name"),
            "rotation_mode": ((scores.get("rotation_mode_by_branch") or {}).get("rb")),
            "rotation_config_hash": scores.get("rotation_config_hash"),
            "frg_envelope_clean": frg_envelope_clean,
            "frg_attribution": attribution,
            "OCR_active": ocr,
            "FRG1": frg1,
            "FRG2": frg2,
            "LCE_C_auc": lce_auc,
            "DeltaRLI_auc": drli_auc,
            "OCR_active_attrib": _metric_or_none(frg_envelope_clean, ocr),
            "FRG1_attrib": _metric_or_none(frg_envelope_clean, frg1),
            "FRG2_attrib": _metric_or_none(frg_envelope_clean, frg2),
            "LCE_C_auc_attrib": _metric_or_none(frg_envelope_clean, lce_auc),
            "DeltaRLI_auc_attrib": _metric_or_none(frg_envelope_clean, drli_auc),
            "R_tail_over_init": _safe_float((rb_ratios or {}).get("R_tail_over_init")),
            "A_tail_over_init": _safe_float((rb_ratios or {}).get("A_tail_over_init")),
            "p2r_tail_over_init": _safe_float((rb_ratios or {}).get("p2r_tail_over_init")),
            "core_mass_frac_tail": _safe_float((rb_tail or {}).get("core_mass_frac_median")),
            "ringness_tail": _safe_float((rb_tail or {}).get("ringness_median")),
            "non_implosion_pass": scores.get("non_implosion_pass"),
            "implosion_detected": scores.get("implosion_detected"),
            "forcing_like": bool(scores.get("forcing_like", False)),
            "rot_cfl_status_rb": scores.get("rot_cfl_status_rb"),
            "rot_saturation_frac_rb": _safe_float(scores.get("rot_saturation_frac_rb")),
            "rot_saturation_frac_max_rb": _safe_float(scores.get("rot_saturation_frac_max_rb")),
            "theta_rot_med_rb": _safe_float(scores.get("theta_rot_med_rb")),
            "theta_rot_q90_rb": _safe_float(scores.get("theta_rot_q90_rb")),
            "J_rot_over_rc_med_rb": _safe_float(scores.get("J_rot_over_rc_med_rb")),
            "J_rot_over_rc_q90_rb": _safe_float(scores.get("J_rot_over_rc_q90_rb")),
            "rot_outside_domain_l1_max_rb": _safe_float(scores.get("rot_outside_domain_l1_max_rb")),
            "validity_label": scores.get("validity_label"),
            "validity_reason": scores.get("validity_reason"),
            "decision_loose": scores.get("decision_loose"),
            "decision_strict": scores.get("decision_strict"),
            "packet_dir": str(packet_dir),
            "run_dir": str(case.get("run_root") or ""),
        }
        sidecar = ((scores.get("rotation_sidecar_by_branch") or {}).get("rb"))
        if sidecar:
            row["rotation_config_rb"] = sidecar
            sidecar_paths.append(str(sidecar))
            sp = Path(str(sidecar))
            if sp.exists() and rotation_defaults_first is None:
                sidecar_payload = _load_json(sp)
                rotation_defaults_first = sidecar_payload.get("resolved") if isinstance(sidecar_payload, dict) else None
                audits_first = sidecar_payload.get("audits") if isinstance(sidecar_payload, dict) else None
        else:
            row["rotation_config_rb"] = ""

        if thresholds_first is None and isinstance(scores.get("thresholds"), dict):
            thresholds_first = dict(scores["thresholds"])
        rows.append(row)

    rows.sort(key=lambda r: (str(r["condition"]), str(r["case_id"])))

    headers = [
        "run_id",
        "tier",
        "condition",
        "cell_id",
        "envelope_hash",
        "case_id",
        "group",
        "preset_name",
        "rotation_mode",
        "rotation_config_hash",
        "frg_envelope_clean",
        "frg_attribution",
        "OCR_active",
        "FRG1",
        "FRG2",
        "LCE_C_auc",
        "DeltaRLI_auc",
        "OCR_active_attrib",
        "FRG1_attrib",
        "FRG2_attrib",
        "LCE_C_auc_attrib",
        "DeltaRLI_auc_attrib",
        "R_tail_over_init",
        "A_tail_over_init",
        "p2r_tail_over_init",
        "core_mass_frac_tail",
        "ringness_tail",
        "non_implosion_pass",
        "implosion_detected",
        "forcing_like",
        "rot_cfl_status_rb",
        "rot_saturation_frac_rb",
        "rot_saturation_frac_max_rb",
        "theta_rot_med_rb",
        "theta_rot_q90_rb",
        "J_rot_over_rc_med_rb",
        "J_rot_over_rc_q90_rb",
        "rot_outside_domain_l1_max_rb",
        "validity_label",
        "validity_reason",
        "decision_loose",
        "decision_strict",
        "rotation_config_rb",
        "run_dir",
        "packet_dir",
    ]
    _write_tsv(args.out_dir / "comparison_metrics.tsv", rows, headers)
    _plot_panel(args.out_dir / "comparison_panel.png", rows)

    summary = {
        "paper": "16",
        "iteration": "5",
        "row_count": len(rows),
        "tiers": sorted({str(r.get("tier")) for r in rows}),
        "cells": sorted({str(r.get("cell_id")) for r in rows}),
        "conditions": sorted({str(r["condition"]) for r in rows}),
        "groups": sorted({str(r["group"]) for r in rows}),
        "non_attributable_rows": int(sum(1 for r in rows if not bool(r["frg_envelope_clean"]))),
        "rows": rows,
    }
    (args.out_dir / "comparison_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    manifest_out = {
        "thresholds": thresholds_first or {},
        "canonical_presets_10A": manifest.get("canonical_presets_10A") or {},
        "rotation_defaults_from_sidecar": rotation_defaults_first or {},
        "rotation_audits_from_sidecar": audits_first or {},
        "referenced_rotation_sidecars": sorted(set(sidecar_paths)),
    }
    (args.out_dir / "threshold_default_manifest.json").write_text(
        json.dumps(manifest_out, indent=2),
        encoding="utf-8",
    )

    md_lines = [
        "# Paper-16 Iteration-5 Rotation Matrix Summary",
        "",
        f"- manifest: `{args.manifest_json}`",
        f"- row_count: `{len(rows)}`",
        f"- non_attributable_rows: `{summary['non_attributable_rows']}`",
        "- reporting rule: rows with `frg_envelope_clean=false` are marked `n/a (envelope-dirty)` for FRG/OCR/LCE attribution fields.",
        "",
        "## Comparison Table",
        "",
        "| tier | cell_id | case_id | rotation_mode | rotation_config_hash | frg_envelope_clean | OCR_active(attrib) | FRG1(attrib) | LCE_C_auc(attrib) | non_implosion_pass | forcing_like | rot_cfl_status_rb | validity | sidecar(rb) |",
        "|---|---|---|---|---|---|---:|---:|---:|---|---|---|---|---|",
    ]
    for row in rows:
        attributable = bool(row["frg_envelope_clean"])
        md_lines.append(
            "| "
            f"{row.get('tier')} | {row.get('cell_id')} | {row['case_id']} | {row['rotation_mode']} | "
            f"{row.get('rotation_config_hash')} | "
            f"{row['frg_envelope_clean']} | "
            f"{_fmt_metric(_safe_float(row.get('OCR_active_attrib')), attributable=attributable)} | "
            f"{_fmt_metric(_safe_float(row.get('FRG1_attrib')), attributable=attributable)} | "
            f"{_fmt_metric(_safe_float(row.get('LCE_C_auc_attrib')), attributable=attributable)} | "
            f"{row.get('non_implosion_pass')} | "
            f"{row.get('forcing_like')} | "
            f"{row.get('rot_cfl_status_rb')} | "
            f"{row.get('validity_label')} | `{row.get('rotation_config_rb')}` |"
        )
    md_lines.extend(
        [
            "",
            "## Artifacts",
            "",
            f"- `comparison_metrics.tsv`: `{args.out_dir / 'comparison_metrics.tsv'}`",
            f"- `comparison_summary.json`: `{args.out_dir / 'comparison_summary.json'}`",
            f"- `comparison_panel.png`: `{args.out_dir / 'comparison_panel.png'}`",
            f"- `threshold_default_manifest.json`: `{args.out_dir / 'threshold_default_manifest.json'}`",
            f"- upstream run ledger: `{args.manifest_json.parent / 'iteration5_run_ledger.json'}`",
        ]
    )
    (args.out_dir / "comparison_summary.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(f"[OK] summary: {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
