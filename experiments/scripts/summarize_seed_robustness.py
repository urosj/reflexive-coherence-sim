#!/usr/bin/env python3
"""Aggregate seed-robustness runs with strict-vs-loose decision diagnostics."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import pstdev
from typing import Any


GATE_ORDER = ("OCR_active", "FRG1", "FRG2", "FRG_ratio", "LCE_auc", "|DeltaRLI_auc|")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, required=True, help="Root with profile/cell/seed-*/summary.tsv runs.")
    parser.add_argument(
        "--thresholds-json",
        type=Path,
        default=Path("experiments/scripts/landscape_readback_thresholds.json"),
        help="Strict Paper-15 threshold file for fallback strict evaluation.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (default: runs-root).",
    )
    parser.add_argument(
        "--allow-mixed-suites",
        action="store_true",
        help="Allow aggregating mixed frg_suite rows together (default: false).",
    )
    return parser.parse_args()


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


def _seed_from_name(seed_dir: str) -> int | None:
    if not seed_dir.startswith("seed-"):
        return None
    try:
        return int(seed_dir.split("-", 1)[1])
    except Exception:
        return None


def _mean(vals: list[float]) -> float:
    return float(sum(vals) / len(vals)) if vals else 0.0


def _std(vals: list[float]) -> float:
    return float(pstdev(vals)) if len(vals) > 1 else 0.0


def _strict_from_metrics(row: dict[str, Any], thresholds: dict[str, float]) -> tuple[dict[str, bool], list[str], bool]:
    ocr = _safe_float(row.get("OCR_active"))
    frg1 = _safe_float(row.get("FRG1_median"))
    frg2 = _safe_float(row.get("FRG2_median"))
    frgr = _safe_float(row.get("FRG_saturation_ratio"))
    lce = _safe_float(row.get("LCE_C_auc"))
    drli = _safe_float(row.get("DeltaRLI_auc"))
    gates = {
        "OCR_active": (ocr is not None and ocr >= thresholds["OCR_active_min"]),
        "FRG1": (frg1 is not None and frg1 >= thresholds["FRG1_min"]),
        "FRG2": (frg2 is not None and frg2 >= thresholds["FRG2_min"]),
        "FRG_ratio": (frgr is not None and frgr >= thresholds["FRG_saturation_ratio_min"]),
        "LCE_auc": (lce is not None and lce >= thresholds["LCE_auc_min"]),
        "|DeltaRLI_auc|": (drli is not None and abs(drli) >= thresholds["DeltaRLI_auc_abs_min"]),
    }
    failed = [k for k in GATE_ORDER if not gates[k]]
    return gates, failed, bool(all(gates.values()))


def _load_thresholds(path: Path) -> dict[str, float]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    frg_min = float(raw.get("FRG_min", 0.005))
    return {
        "OCR_active_min": float(raw["OCR_active_min"]),
        "FRG1_min": float(raw.get("FRG1_min", frg_min)),
        "FRG2_min": float(raw.get("FRG2_min", frg_min)),
        "FRG_saturation_ratio_min": float(raw["FRG_saturation_ratio_min"]),
        "LCE_auc_min": float(raw["LCE_auc_min"]),
        "DeltaRLI_auc_abs_min": float(raw.get("DeltaRLI_auc_abs_min", 0.01)),
    }


def _load_scores_by_label(seed_dir: Path) -> dict[str, dict[str, Any]]:
    variants = seed_dir / "variants.tsv"
    if not variants.exists():
        return {}
    out: dict[str, dict[str, Any]] = {}
    with variants.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for rec in reader:
            label = str(rec.get("label") or "")
            scores_path = rec.get("scores_json")
            if not label or not scores_path:
                continue
            p = Path(scores_path)
            run_dir = p.parent
            for name in ("tierC_scores.json", "scores_B.json"):
                candidate = run_dir / name
                if not candidate.exists():
                    continue
                try:
                    packet = json.loads(candidate.read_text(encoding="utf-8"))
                except Exception:
                    continue
                if str(packet.get("frg_suite") or "").strip() == "B":
                    p = candidate
                    break
            if not p.exists():
                continue
            out[label] = json.loads(p.read_text(encoding="utf-8"))
    return out


def main() -> int:
    args = _parse_args()
    out_dir = args.out_dir or args.runs_root
    out_dir.mkdir(parents=True, exist_ok=True)
    thresholds = _load_thresholds(args.thresholds_json)
    thresholds_source = str(args.thresholds_json.resolve())

    rows: list[dict[str, Any]] = []
    for summary_path in sorted(args.runs_root.glob("*/cell-*/seed-*/summary.tsv")):
        rel = summary_path.relative_to(args.runs_root)
        if len(rel.parts) < 4:
            continue
        profile, cell, seed_dir = rel.parts[0], rel.parts[1], rel.parts[2]
        seed = _seed_from_name(seed_dir)
        if seed is None:
            continue
        scores_by_label = _load_scores_by_label(summary_path.parent)

        with summary_path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            for rec in reader:
                label = str(rec.get("label") or "")
                scores = scores_by_label.get(label, {})
                frg_suite = str(scores.get("frg_suite") or rec.get("frg_suite") or "")
                if frg_suite == "B":
                    ocr_active = _safe_float(scores.get("OCR_active_B"))
                    frg1 = _safe_float(scores.get("FRG1_B"))
                    frg2 = _safe_float(scores.get("FRG2_B"))
                    frg_ratio = _safe_float(scores.get("FRG_ratio_B"))
                    decision_loose = str(
                        scores.get("decision_gain_stability", scores.get("decision_gain_stability_B", rec.get("decision_loose", rec.get("decision", ""))))
                    )
                    decision_strict = str(
                        scores.get("decision_gain_stability", scores.get("decision_gain_stability_B", rec.get("decision_strict", "")))
                    )
                else:
                    ocr_active = _safe_float(rec.get("OCR_active_median_rb"))
                    frg1 = _safe_float(rec.get("FRG1_median"))
                    frg2 = _safe_float(rec.get("FRG2_median"))
                    frg_ratio = _safe_float(rec.get("FRG_saturation_ratio"))
                    decision_loose = str(scores.get("decision_loose", rec.get("decision_loose", rec.get("decision", ""))))
                    decision_strict = str(scores.get("decision_strict", rec.get("decision_strict", "")))
                row: dict[str, Any] = {
                    "profile": profile,
                    "cell": cell,
                    "seed": seed,
                    "label": label,
                    "frg_suite": frg_suite,
                    "blend": _safe_float(rec.get("blend")),
                    "OCR_active": ocr_active,
                    "FRG1_median": frg1,
                    "FRG2_median": frg2,
                    "FRG_saturation_ratio": frg_ratio,
                    "LCE_C_auc": _safe_float(rec.get("LCE_C_auc")),
                    "DeltaRLI_auc": _safe_float(rec.get("DeltaRLI_auc")),
                    "decision_loose": decision_loose,
                    "decision_strict": decision_strict,
                    "paper15_effective": _safe_bool(scores.get("paper15_effective")),
                    "strict_failed_thresholds": list(scores.get("strict_failed_thresholds", [])),
                    "thresholds_source": str(scores.get("thresholds_source") or thresholds_source),
                }
                gates, failed, strict_pass = _strict_from_metrics(row, thresholds)
                if row["paper15_effective"] is None:
                    row["paper15_effective"] = strict_pass
                if not row["decision_strict"]:
                    row["decision_strict"] = "Effective" if bool(row["paper15_effective"]) else "Not-effective"
                if not row["strict_failed_thresholds"]:
                    row["strict_failed_thresholds"] = failed
                row["strict_gates"] = gates
                rows.append(row)

    rows.sort(key=lambda r: (r["profile"], r["cell"], r["frg_suite"], int(r["seed"]), float(r["blend"] or 0.0)))

    suites = {str(r.get("frg_suite") or "") for r in rows if str(r.get("frg_suite") or "")}
    if len(suites) > 1 and not args.allow_mixed_suites:
        raise ValueError(f"Mixed frg_suite rows detected ({sorted(suites)}). Re-run with --allow-mixed-suites to override.")

    rows_tsv = out_dir / "seed_robustness_rows.tsv"
    rows_json = out_dir / "seed_robustness_rows.json"
    with rows_tsv.open("w", encoding="utf-8") as f:
        f.write(
            "profile\tcell\tseed\tlabel\tfrg_suite\tblend\tOCR_active\tFRG1_median\tFRG2_median\tFRG_saturation_ratio\t"
            "LCE_C_auc\tDeltaRLI_auc\tdecision_loose\tdecision_strict\tpaper15_effective\tstrict_failed_thresholds\tthresholds_source\n"
        )
        for r in rows:
            fails = ",".join(r["strict_failed_thresholds"])
            f.write(
                f"{r['profile']}\t{r['cell']}\t{r['seed']}\t{r['label']}\t{r['frg_suite']}\t{r['blend']}\t{r['OCR_active']}\t"
                f"{r['FRG1_median']}\t{r['FRG2_median']}\t{r['FRG_saturation_ratio']}\t{r['LCE_C_auc']}\t"
                f"{r['DeltaRLI_auc']}\t{r['decision_loose']}\t{r['decision_strict']}\t"
                f"{int(bool(r['paper15_effective']))}\t{fails}\t{r['thresholds_source']}\n"
            )
    rows_json.write_text(json.dumps({"rows": rows}, indent=2, sort_keys=True), encoding="utf-8")

    aggregates: list[dict[str, Any]] = []
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for r in rows:
        groups.setdefault((r["profile"], r["cell"], str(r.get("frg_suite") or "")), []).append(r)

    for (profile, cell, frg_suite), sub in sorted(groups.items()):
        ocr_vals = [float(r["OCR_active"]) for r in sub if r["OCR_active"] is not None]
        frgr_vals = [float(r["FRG_saturation_ratio"]) for r in sub if r["FRG_saturation_ratio"] is not None]
        lce_vals = [float(r["LCE_C_auc"]) for r in sub if r["LCE_C_auc"] is not None]
        drli_abs_vals = [abs(float(r["DeltaRLI_auc"])) for r in sub if r["DeltaRLI_auc"] is not None]
        strict_pass_count = int(sum(1 for r in sub if bool(r["paper15_effective"])))
        legacy_effective_count = int(sum(1 for r in sub if str(r["decision_loose"]) == "Effective"))
        gate_fail_counts = {
            gate: int(sum(1 for r in sub if gate in set(r["strict_failed_thresholds"]))) for gate in GATE_ORDER
        }
        aggregates.append(
            {
                "profile": profile,
                "cell": cell,
                "frg_suite": frg_suite,
                "blend": sub[0].get("blend"),
                "n_runs": len(sub),
                "OCR_mean": _mean(ocr_vals),
                "OCR_sd": _std(ocr_vals),
                "FRG_ratio_mean": _mean(frgr_vals),
                "FRG_ratio_sd": _std(frgr_vals),
                "LCE_auc_mean": _mean(lce_vals),
                "LCE_auc_sd": _std(lce_vals),
                "abs_DeltaRLI_auc_mean": _mean(drli_abs_vals),
                "strict_pass_count": strict_pass_count,
                "strict_pass_rate": float(strict_pass_count / len(sub)) if sub else 0.0,
                "legacy_effective_count": legacy_effective_count,
                "strict_failed_counts": gate_fail_counts,
                "thresholds_source": thresholds_source,
            }
        )

    agg_tsv = out_dir / "seed_robustness_aggregate.tsv"
    agg_json = out_dir / "seed_robustness_aggregate.json"
    with agg_tsv.open("w", encoding="utf-8") as f:
        f.write(
            "profile\tcell\tfrg_suite\tblend\tn_runs\tOCR_mean\tOCR_sd\tFRG_ratio_mean\tFRG_ratio_sd\tLCE_auc_mean\tLCE_auc_sd\t"
            "abs_DeltaRLI_auc_mean\tstrict_pass_count\tstrict_pass_rate\tlegacy_effective_count\t"
            "fail_OCR_active_count\tfail_FRG1_count\tfail_FRG2_count\tfail_FRG_ratio_count\tfail_LCE_auc_count\tfail_abs_DeltaRLI_count\tthresholds_source\n"
        )
        for a in aggregates:
            fail = a["strict_failed_counts"]
            f.write(
                f"{a['profile']}\t{a['cell']}\t{a['frg_suite']}\t{a['blend']}\t{a['n_runs']}\t{a['OCR_mean']}\t{a['OCR_sd']}\t"
                f"{a['FRG_ratio_mean']}\t{a['FRG_ratio_sd']}\t{a['LCE_auc_mean']}\t{a['LCE_auc_sd']}\t"
                f"{a['abs_DeltaRLI_auc_mean']}\t{a['strict_pass_count']}\t{a['strict_pass_rate']}\t{a['legacy_effective_count']}\t"
                f"{fail['OCR_active']}\t{fail['FRG1']}\t{fail['FRG2']}\t{fail['FRG_ratio']}\t{fail['LCE_auc']}\t{fail['|DeltaRLI_auc|']}\t"
                f"{a['thresholds_source']}\n"
            )
    agg_json.write_text(json.dumps({"aggregates": aggregates}, indent=2, sort_keys=True), encoding="utf-8")

    print(f"[OK] rows tsv: {rows_tsv}")
    print(f"[OK] rows json: {rows_json}")
    print(f"[OK] aggregate tsv: {agg_tsv}")
    print(f"[OK] aggregate json: {agg_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
