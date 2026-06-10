#!/usr/bin/env python3
"""Run Paper-22 Phase-D optional closure-seeding feasibility (report-only, non-promoting)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

import p22_normal_form_witness as witness


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p22_phased_optional_closure_seeding_summary_v1"
ROWS_SCHEMA_ID = "p22_phased_optional_closure_seeding_rows_v1"
POLICY_ID = "p22_phased_optional_closure_seeding_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S017-e006-i5-phased-optional-closure-seeding-2026-03-13-r1"
DEFAULT_PHASEC_ROOT = "outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1"
DEFAULT_ANCHOR_ROOT = "outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e014-phaseb-anchor-packets"

ANCHOR_COMBOS: dict[str, str] = {
    "fs0p00-tb0p50-ss0p08-sl0p35": "stable",
    "fs0p10-tb0p50-ss0p08-sl0p50": "stable",
    "fs0p00-tb0p50-ss0p05-sl0p50": "unstable",
    "fs0p10-tb0p50-ss0p05-sl0p35": "unstable",
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _sample_indices(n_steps: int, every_n: int) -> np.ndarray:
    idx = np.arange(0, int(n_steps), int(every_n), dtype=np.int64)
    if idx.size == 0 or int(idx[-1]) != int(n_steps - 1):
        idx = np.concatenate([idx, np.asarray([int(n_steps - 1)], dtype=np.int64)])
    return idx


def _find_packets(anchor_root: Path) -> list[dict[str, Any]]:
    packets: list[dict[str, Any]] = []
    for combo_id, regime in ANCHOR_COMBOS.items():
        for cell_id in ("cell1", "cell4"):
            cell_root = anchor_root / combo_id / cell_id
            fields = sorted((cell_root / "outputs" / "readback-telemetry").glob("*.fields.npz"))
            summary_path = cell_root / "reports" / "p21e_i11_split_topology_packet_summary_v1.json"
            if not summary_path.exists():
                raise FileNotFoundError(f"Missing topology packet summary: {summary_path}")
            if not fields:
                raise FileNotFoundError(f"Missing fields bundle under: {cell_root / 'outputs' / 'readback-telemetry'}")
            packets.append(
                {
                    "combo_id": combo_id,
                    "cell_id": cell_id,
                    "regime": regime,
                    "cell_root": cell_root,
                    "summary_path": summary_path,
                    "fields_path": fields[0],
                }
            )
    return packets


def _daughter_distance_to_interface(mask: np.ndarray, y: int, x: int) -> float | None:
    ys, xs = np.where(mask > 0.5)
    if ys.size == 0:
        return None
    dy = ys.astype(np.float64) - float(y)
    dx = xs.astype(np.float64) - float(x)
    return float(np.sqrt(np.min(dy * dy + dx * dx)))


def _analyze_sigma_for_packet(
    *,
    c_field: np.ndarray,
    spark_interface_mask: np.ndarray,
    sample_idx: np.ndarray,
    sigma: float,
    daughter_hit_radius_px: int,
    candidate_cfg: witness.CandidateDetectionConfig,
    fit_cfg: witness.QuarticFitConfig,
) -> dict[str, Any]:
    candidate_present = 0
    fit_ok = 0
    mu_positive = 0
    daughter_steps = 0
    daughter_points = 0
    daughter_hits = 0
    daughter_distances: list[float] = []
    status_counts: Counter[str] = Counter()

    h, w = c_field.shape[1], c_field.shape[2]
    r = max(int(daughter_hit_radius_px), 0)

    for idx in sample_idx:
        c = np.asarray(c_field[int(idx)], dtype=np.float64)
        smoothed = witness.gaussian_smooth_2d(c, sigma=float(sigma))
        row = witness.analyze_surface_step(
            surface=smoothed,
            step=int(idx + 1),
            candidate_cfg=candidate_cfg,
            fit_cfg=fit_cfg,
            dx=1.0,
        )
        status = str(row.get("fit_status") or "")
        status_counts[status] += 1

        best = row.get("best_candidate")
        if isinstance(best, dict):
            candidate_present += 1
        fit_payload = row.get("fit_payload")
        fit_ok_now = status.startswith("fit_ok")
        if fit_ok_now:
            fit_ok += 1
        if isinstance(fit_payload, dict) and float(fit_payload.get("mu_hat") or 0.0) > 0.0:
            mu_positive += 1

        daughters = fit_payload.get("predicted_daughters") if isinstance(fit_payload, dict) else None
        if isinstance(daughters, list) and daughters:
            daughter_steps += 1
            mask_frame = np.asarray(spark_interface_mask[int(idx)], dtype=np.float64)
            for d in daughters:
                y = int(round(float(d.get("y") or 0.0)))
                x = int(round(float(d.get("x") or 0.0)))
                y = min(max(y, 0), h - 1)
                x = min(max(x, 0), w - 1)
                daughter_points += 1

                y0 = max(0, y - r)
                y1 = min(h, y + r + 1)
                x0 = max(0, x - r)
                x1 = min(w, x + r + 1)
                patch = mask_frame[y0:y1, x0:x1]
                hit = bool(np.any(patch > 0.5))
                if hit:
                    daughter_hits += 1
                dmin = _daughter_distance_to_interface(mask_frame, y, x)
                if dmin is not None:
                    daughter_distances.append(float(dmin))

    n = float(len(sample_idx))
    fit_total = max(fit_ok, 1)
    out = {
        "sampled_step_count": int(len(sample_idx)),
        "candidate_present_fraction": float(candidate_present / n),
        "fit_ok_fraction": float(fit_ok / n),
        "mu_positive_fraction": float(mu_positive / fit_total) if fit_ok > 0 else 0.0,
        "daughter_step_fraction": float(daughter_steps / n),
        "daughter_steps": int(daughter_steps),
        "daughter_points": int(daughter_points),
        "daughter_interface_hit_fraction": float(daughter_hits / daughter_points) if daughter_points > 0 else 0.0,
        "daughter_interface_distance_mean_px": (
            float(np.mean(np.asarray(daughter_distances, dtype=np.float64))) if daughter_distances else None
        ),
        "fit_status_counts": dict(status_counts),
    }
    return out


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    gate = payload["phase_d_gate"]
    lines = [
        "# P22 Phase-D Optional Closure Seeding Feasibility",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
    ]
    for k, v in checks.items():
        lines.append(f"- `{k}`: `{v}`")
    lines.extend(
        [
            "",
            "## Phase-D Gate",
            f"- status: `{gate['status']}`",
            f"- authoritative_seedable_rows: `{gate['authoritative_seedable_rows']}`",
            f"- authoritative_no_daughter_rows: `{gate['authoritative_no_daughter_rows']}`",
            f"- authoritative_nonseedable_rows: `{gate['authoritative_nonseedable_rows']}`",
            "",
            "## Scope",
            "- report_only: `true`",
            "- non_promotion: `true`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--phasec-root", default=DEFAULT_PHASEC_ROOT)
    parser.add_argument("--anchor-root", default=DEFAULT_ANCHOR_ROOT)
    parser.add_argument("--authoritative-sigma", type=float, default=1.10)
    parser.add_argument("--comparison-sigma", type=float, default=0.80)
    parser.add_argument("--sample-every-n-steps", type=int, default=20)
    parser.add_argument("--daughter-hit-radius-px", type=int, default=2)
    parser.add_argument("--seedability-hit-fraction-min", type=float, default=0.50)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if int(args.sample_every_n_steps) <= 0:
        raise ValueError("--sample-every-n-steps must be > 0")
    if float(args.authoritative_sigma) <= 0.0 or float(args.comparison_sigma) <= 0.0:
        raise ValueError("smoothing sigmas must be > 0")
    if int(args.daughter_hit_radius_px) < 0:
        raise ValueError("--daughter-hit-radius-px must be >= 0")

    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    phasec_root = (ROOT / args.phasec_root).resolve()
    phasec_summary = _read_json(phasec_root / "reports" / "p22_phasec_offline_bridge_summary_v1.json")
    phasec_checks = phasec_summary.get("checks") or {}
    phasec_prereq_pass = bool(phasec_checks.get("all_pass"))

    anchor_root = (ROOT / args.anchor_root).resolve()
    packets = _find_packets(anchor_root)
    candidate_cfg = witness.CandidateDetectionConfig()
    fit_cfg = witness.QuarticFitConfig()

    rows: list[dict[str, Any]] = []
    authoritative_seedable = 0
    authoritative_no_daughters = 0
    authoritative_nonseedable = 0

    for packet in packets:
        with np.load(Path(packet["fields_path"])) as bundle:
            c_key = "post_core_pre_closure__C_field"
            mask_key = "post_core_pre_closure__spark_interface_mask_field"
            if c_key not in bundle.files or mask_key not in bundle.files:
                raise ValueError(f"Missing required field arrays in {packet['fields_path']}")
            c_field = np.asarray(bundle[c_key], dtype=np.float64)
            spark_interface_mask = np.asarray(bundle[mask_key], dtype=np.float64)

        if c_field.shape != spark_interface_mask.shape:
            raise ValueError(
                f"C/mask shape mismatch for {packet['fields_path']}: {c_field.shape} vs {spark_interface_mask.shape}"
            )
        sample_idx = _sample_indices(int(c_field.shape[0]), int(args.sample_every_n_steps))

        auth = _analyze_sigma_for_packet(
            c_field=c_field,
            spark_interface_mask=spark_interface_mask,
            sample_idx=sample_idx,
            sigma=float(args.authoritative_sigma),
            daughter_hit_radius_px=int(args.daughter_hit_radius_px),
            candidate_cfg=candidate_cfg,
            fit_cfg=fit_cfg,
        )
        comp = _analyze_sigma_for_packet(
            c_field=c_field,
            spark_interface_mask=spark_interface_mask,
            sample_idx=sample_idx,
            sigma=float(args.comparison_sigma),
            daughter_hit_radius_px=int(args.daughter_hit_radius_px),
            candidate_cfg=candidate_cfg,
            fit_cfg=fit_cfg,
        )

        if int(auth["daughter_points"]) <= 0:
            row_status = "no_authoritative_daughter_predictions"
            authoritative_no_daughters += 1
        elif float(auth["daughter_interface_hit_fraction"]) >= float(args.seedability_hit_fraction_min):
            row_status = "seedable_authoritative"
            authoritative_seedable += 1
        else:
            row_status = "nonseedable_authoritative"
            authoritative_nonseedable += 1

        rows.append(
            {
                "combo_id": packet["combo_id"],
                "cell_id": packet["cell_id"],
                "regime": packet["regime"],
                "status": row_status,
                "authoritative_sigma": float(args.authoritative_sigma),
                "comparison_sigma": float(args.comparison_sigma),
                "sample_every_n_steps": int(args.sample_every_n_steps),
                "daughter_hit_radius_px": int(args.daughter_hit_radius_px),
                "seedability_hit_fraction_min": float(args.seedability_hit_fraction_min),
                "authoritative_candidate_present_fraction": float(auth["candidate_present_fraction"]),
                "authoritative_fit_ok_fraction": float(auth["fit_ok_fraction"]),
                "authoritative_mu_positive_fraction": float(auth["mu_positive_fraction"]),
                "authoritative_daughter_step_fraction": float(auth["daughter_step_fraction"]),
                "authoritative_daughter_points": int(auth["daughter_points"]),
                "authoritative_daughter_interface_hit_fraction": float(auth["daughter_interface_hit_fraction"]),
                "authoritative_daughter_interface_distance_mean_px": auth["daughter_interface_distance_mean_px"],
                "comparison_candidate_present_fraction": float(comp["candidate_present_fraction"]),
                "comparison_fit_ok_fraction": float(comp["fit_ok_fraction"]),
                "comparison_mu_positive_fraction": float(comp["mu_positive_fraction"]),
                "comparison_daughter_step_fraction": float(comp["daughter_step_fraction"]),
                "comparison_daughter_points": int(comp["daughter_points"]),
                "comparison_daughter_interface_hit_fraction": float(comp["daughter_interface_hit_fraction"]),
                "comparison_daughter_interface_distance_mean_px": comp["daughter_interface_distance_mean_px"],
                "authoritative_fit_status_counts_json": json.dumps(auth["fit_status_counts"], sort_keys=True),
                "comparison_fit_status_counts_json": json.dumps(comp["fit_status_counts"], sort_keys=True),
                "source_fields_path": _rel(Path(packet["fields_path"])),
                "source_summary_path": _rel(Path(packet["summary_path"])),
            }
        )

    checks = {
        "phasec_prereq_pass": bool(phasec_prereq_pass),
        "anchor_packet_count_expected": bool(len(rows) == 8),
        "authoritative_sigma_lock_pass": abs(float(args.authoritative_sigma) - 1.10) <= 1e-12,
        "report_only_non_promotion_scope": True,
    }
    checks["all_pass"] = all(checks.values())

    if authoritative_seedable > 0:
        phase_d_status = "ready_for_optional_closure_probe"
    elif authoritative_no_daughters == len(rows):
        phase_d_status = "blocked_no_authoritative_daughter_predictions"
    else:
        phase_d_status = "blocked_low_authoritative_alignment"

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseD_optional_closure_seeding_feasibility",
            "report_only": True,
        },
        "inputs": {
            "phasec_root": _rel(phasec_root),
            "anchor_root": _rel(anchor_root),
        },
        "checks": checks,
        "phase_d_gate": {
            "status": phase_d_status,
            "authoritative_seedable_rows": int(authoritative_seedable),
            "authoritative_no_daughter_rows": int(authoritative_no_daughters),
            "authoritative_nonseedable_rows": int(authoritative_nonseedable),
            "row_count": int(len(rows)),
        },
        "parameters": {
            "authoritative_sigma": float(args.authoritative_sigma),
            "comparison_sigma": float(args.comparison_sigma),
            "sample_every_n_steps": int(args.sample_every_n_steps),
            "daughter_hit_radius_px": int(args.daughter_hit_radius_px),
            "seedability_hit_fraction_min": float(args.seedability_hit_fraction_min),
        },
        "rows_schema_id": ROWS_SCHEMA_ID,
        "rows": rows,
    }

    summary_json = reports / "p22_phased_optional_closure_seeding_summary_v1.json"
    summary_md = reports / "p22_phased_optional_closure_seeding_summary_v1.md"
    rows_csv = reports / "p22_phased_optional_closure_seeding_rows_v1.csv"
    rows_json = reports / "p22_phased_optional_closure_seeding_rows_v1.json"

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": summary["generated_at_utc"],
        "row_count": len(rows),
        "rows": rows,
    }

    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))
    _write_csv(rows_csv, rows)
    _write_json(rows_json, rows_payload)

    artifacts = [summary_json, summary_md, rows_csv, rows_json]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseD_optional_closure_seeding_feasibility",
            "report_only": True,
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
