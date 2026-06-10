#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import shutil
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel, _sha256  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _analyze_row,
    _fmt,
    _json_sanitize,
    _repo_path,
    _run_row,
    _write_json,
    _write_npz,
)


OUT_ROOT = ROOT / "outputs/p30/step43-combined-boundary-specificity-v1"
STEP42_ROOT = ROOT / "outputs/p30/step42-chamber-ecology-tuning-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step43_combined_boundary_specificity_summary_v1.json"
VARIANT_ID = "combined_boundary_candidate"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 43 combined-boundary load-site specificity audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--step42-root", type=Path, default=STEP42_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step43_combined_boundary_specificity")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--variant-id", default=VARIANT_ID)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701, 2702, 2703])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--pulse-fraction", type=float, default=0.01)
    parser.add_argument("--min-loaded-overlap", type=float, default=0.10)
    parser.add_argument("--min-loaded-score", type=float, default=0.60)
    parser.add_argument("--specificity-margin", type=float, default=0.05)
    parser.add_argument("--required-seed-pass-count", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _load_step42_sources(args: argparse.Namespace) -> tuple[np.ndarray, dict[str, np.ndarray], Path, Path]:
    root = _repo_path(args.step42_root)
    field_path = root / "chamber_variant_fields" / f"{args.variant_id}_base_init_field.npz"
    masks_path = root / "chamber_variant_fields" / f"{args.variant_id}_source_masks.npz"
    if not field_path.exists():
        raise FileNotFoundError(field_path)
    if not masks_path.exists():
        raise FileNotFoundError(masks_path)
    with np.load(field_path) as z:
        c0 = np.asarray(z["C0"], dtype=np.float32)
    with np.load(masks_path) as z:
        masks = {key: np.asarray(z[key]).astype(bool) for key in z.files}
    return c0, masks, field_path, masks_path


def _load_specs() -> list[dict[str, Any]]:
    return [
        {
            "load_id": "no_load",
            "control_kind": "baseline",
            "target_site": None,
            "loaded_mask_key": None,
            "description": "No additional C0 load; Step 43 internal baseline.",
        },
        {
            "load_id": "target_A_body_load",
            "control_kind": "target",
            "target_site": "A",
            "loaded_mask_key": "proposal_A_body_mask",
            "description": "Equal-mass load on stable candidate carrier A body.",
        },
        {
            "load_id": "target_D_body_load",
            "control_kind": "target",
            "target_site": "D",
            "loaded_mask_key": "proposal_D_body_mask",
            "description": "Equal-mass load on stable candidate carrier D body.",
        },
        {
            "load_id": "local_null_west_A_load",
            "control_kind": "local_null",
            "target_site": None,
            "loaded_mask_key": "local_null_west_A_mask",
            "description": "Equal-mass local-null load west of carrier A.",
        },
        {
            "load_id": "local_null_east_B_load",
            "control_kind": "local_null",
            "target_site": None,
            "loaded_mask_key": "local_null_east_B_mask",
            "description": "Equal-mass local-null load east of carrier B.",
        },
        {
            "load_id": "active_null_ne_load",
            "control_kind": "active_null",
            "target_site": None,
            "loaded_mask_key": "active_null_ne_mask",
            "description": "Equal-mass active-null load in northeast comparator body.",
        },
        {
            "load_id": "active_null_sw_load",
            "control_kind": "active_null",
            "target_site": None,
            "loaded_mask_key": "active_null_sw_mask",
            "description": "Equal-mass active-null load in southwest comparator body.",
        },
    ]


def _make_loaded_c0(base_c0: np.ndarray, mask: np.ndarray | None, pulse_mass: float) -> np.ndarray:
    c0 = np.asarray(base_c0, dtype=np.float32).copy()
    if mask is None:
        return c0
    cells = int(np.count_nonzero(mask))
    if cells <= 0:
        raise ValueError("empty load mask")
    c0[mask] = c0[mask] + np.float32(float(pulse_mass) / float(cells))
    return c0


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "specificity_source"
    base_c0, masks, source_field, source_masks = _load_step42_sources(args)
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in masks.items()})
    target_masks = [masks["proposal_A_body_mask"], masks["proposal_D_body_mask"]]
    target_mass = float(np.mean([np.sum(base_c0[mask]) for mask in target_masks]))
    pulse_mass = target_mass * float(args.pulse_fraction)
    rows: list[dict[str, Any]] = []
    specs = _load_specs()
    for spec in specs:
        mask = masks.get(spec["loaded_mask_key"]) if spec["loaded_mask_key"] else None
        c0 = _make_loaded_c0(base_c0, mask, pulse_mass)
        init_path = source_dir / f"{spec['load_id']}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step43SpecificityInitField",
            "schema_version": "1.0.0",
            "variant_id": args.variant_id,
            "load_id": spec["load_id"],
            "control_kind": spec["control_kind"],
            "target_site": spec["target_site"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "description": spec["description"],
            "source_step42_init_field": _rel(source_field),
            "source_step42_masks": _rel(source_masks),
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "pulse_fraction": float(args.pulse_fraction),
            "fixed_pulse_mass": float(pulse_mass if mask is not None else 0.0),
            "load_cells": int(np.count_nonzero(mask)) if mask is not None else 0,
            "C0_min": float(np.min(c0)),
            "C0_max": float(np.max(c0)),
            "C0_mean": float(np.mean(c0)),
            "C0_sum": float(np.sum(c0)),
            "claim_boundary": "c0_load_site_specificity_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        for seed in args.seeds:
            row_id = f"43_{args.variant_id}_{spec['load_id']}_seed{int(seed)}"
            rows.append(
                {
                    "row_id": row_id,
                    "row_family": "specificity",
                    "row_role": spec["control_kind"],
                    "variant_id": args.variant_id,
                    "load_id": spec["load_id"],
                    "control_kind": spec["control_kind"],
                    "target_site": spec["target_site"],
                    "loaded_mask_key": spec["loaded_mask_key"],
                    "regime_id": contract["base_regime"]["regime_id"],
                    "seed": int(seed),
                    "background": float(contract["base_regime"]["background"]),
                    "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
                    "envelope_mode": "adaptive_slow_design",
                    "envelope_id": contract["base_regime"]["envelope_id"],
                    "init_field": _rel(init_path),
                    "init_field_sha256": init_sha,
                    "init_sidecar": _rel(sidecar_path),
                    "source_masks_npz": _rel(source_dir / "source_masks.npz"),
                    "source_masks_sha256": mask_sha,
                    "pulse_fraction": float(args.pulse_fraction if mask is not None else 0.0),
                    "fixed_pulse_mass": float(pulse_mass if mask is not None else 0.0),
                    "contract_id": contract["contract_id"],
                }
            )
    setup = {
        "variant_id": args.variant_id,
        "source_step42_init_field": _rel(source_field),
        "source_step42_masks": _rel(source_masks),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "target_reference_mass": target_mass,
        "pulse_fraction": float(args.pulse_fraction),
        "fixed_pulse_mass": pulse_mass,
        "seeds": [int(seed) for seed in args.seeds],
        "load_specs": specs,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _run_rows(rows: list[dict[str, Any]], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], manifest: dict[str, Any]) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, args, contract, plan, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {executor.submit(_run_row, row, args, contract, plan, cuda): row["row_id"] for row, cuda in assignments}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(_repo_path(args.out_root) / f"{args.artifact_stem}_manifest.json", manifest)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _carrier_loaded_score(carrier: dict[str, Any], mask_key: str | None, min_overlap: float) -> dict[str, Any]:
    if not mask_key:
        return {
            "score": 0.0,
            "overlap": 0.0,
            "carrier_id": None,
            "peak_lineage": 0.0,
            "body_lineage": 0.0,
        }
    peak = carrier.get("final_peak") or {}
    body = carrier.get("final_body") or {}
    peak_overlap = float((peak.get("source_overlaps") or {}).get(mask_key, 0.0) or 0.0)
    body_overlap = float((body.get("source_overlaps") or {}).get(mask_key, 0.0) or 0.0)
    overlap = max(peak_overlap, body_overlap)
    if overlap < float(min_overlap):
        return {
            "score": 0.0,
            "overlap": overlap,
            "carrier_id": carrier.get("carrier_id"),
            "peak_lineage": _finite(carrier.get("peak_lineage")),
            "body_lineage": _finite(carrier.get("body_lineage")),
        }
    peak_lineage = _finite(carrier.get("peak_lineage"))
    body_lineage = _finite(carrier.get("body_lineage"))
    score = 0.5 * peak_lineage + 0.5 * body_lineage
    return {
        "score": score,
        "overlap": overlap,
        "carrier_id": carrier.get("carrier_id"),
        "peak_lineage": peak_lineage,
        "body_lineage": body_lineage,
        "final_peak_label": peak.get("label"),
        "final_body_label": body.get("label") if body else None,
    }


def _loaded_region_score(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    mask_key = row.get("loaded_mask_key")
    best: dict[str, Any] = {
        "score": 0.0,
        "overlap": 0.0,
        "carrier_id": None,
        "peak_lineage": 0.0,
        "body_lineage": 0.0,
    }
    for carrier in row.get("carrier_summaries", []):
        score = _carrier_loaded_score(carrier, mask_key, float(args.min_loaded_overlap))
        if float(score["score"]) > float(best["score"]):
            best = score
    return best


def _analyze_rows(rows: list[dict[str, Any]], args: argparse.Namespace, contract: dict[str, Any]) -> list[dict[str, Any]]:
    analyzed: list[dict[str, Any]] = []
    for row in rows:
        item = _analyze_row(row, args, contract)
        item["loaded_region_score"] = _loaded_region_score(item, args)
        analyzed.append(item)
    return analyzed


def _group_by_seed(rows: list[dict[str, Any]]) -> dict[int, list[dict[str, Any]]]:
    out: dict[int, list[dict[str, Any]]] = {}
    for row in rows:
        out.setdefault(int(row["seed"]), []).append(row)
    return out


def _target_site_key(site: str) -> str:
    return f"proposal_{site}_body_mask"


def _specificity_summary(rows: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    by_seed = _group_by_seed(rows)
    site_records: dict[str, dict[str, Any]] = {}
    seed_records: list[dict[str, Any]] = []
    null_rows = [row for row in rows if row.get("control_kind") in {"local_null", "active_null"}]
    for site in ("A", "D"):
        passes = 0
        records: list[dict[str, Any]] = []
        target_load_id = f"target_{site}_body_load"
        for seed, seed_rows in sorted(by_seed.items()):
            target_rows = [row for row in seed_rows if row.get("load_id") == target_load_id]
            if len(target_rows) != 1:
                raise ValueError(f"expected one {target_load_id} row for seed {seed}")
            target = target_rows[0]
            target_score = float(target["loaded_region_score"]["score"])
            same_seed_nulls = [row for row in null_rows if int(row["seed"]) == seed]
            max_local = max(
                (float(row["loaded_region_score"]["score"]) for row in same_seed_nulls if row.get("control_kind") == "local_null"),
                default=0.0,
            )
            max_active = max(
                (float(row["loaded_region_score"]["score"]) for row in same_seed_nulls if row.get("control_kind") == "active_null"),
                default=0.0,
            )
            max_null = max(max_local, max_active)
            margin = target_score - max_null
            row_gate_pass = bool(target.get("no_pulse_row_gate", {}).get("row_pass"))
            loaded_score_pass = bool(target_score >= float(args.min_loaded_score))
            margin_pass = bool(margin >= float(args.specificity_margin))
            seed_pass = bool(row_gate_pass and loaded_score_pass and margin_pass)
            passes += int(seed_pass)
            record = {
                "site": site,
                "seed": seed,
                "target_load_id": target_load_id,
                "target_row_id": target["row_id"],
                "target_no_pulse_row_gate_pass": row_gate_pass,
                "target_loaded_region_score": target["loaded_region_score"],
                "max_local_null_loaded_score": max_local,
                "max_active_null_loaded_score": max_active,
                "max_null_loaded_score": max_null,
                "target_minus_max_null_loaded_score": margin,
                "min_loaded_score": float(args.min_loaded_score),
                "specificity_margin": float(args.specificity_margin),
                "loaded_score_pass": loaded_score_pass,
                "margin_pass": margin_pass,
                "seed_specificity_pass": seed_pass,
            }
            records.append(record)
            seed_records.append(record)
        site_records[site] = {
            "seed_pass_count": passes,
            "required_seed_pass_count": int(args.required_seed_pass_count),
            "site_specificity_pass": bool(passes >= int(args.required_seed_pass_count)),
            "seed_records": records,
        }
    overall_pass = all(item["site_specificity_pass"] for item in site_records.values())
    return {
        "overall_specificity_pass": overall_pass,
        "site_records": site_records,
        "seed_records": seed_records,
    }


def _summary_from_manifest(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, Any]:
    analyzed = _analyze_rows(manifest["runs"], args, contract)
    spec = _specificity_summary(analyzed, args)
    if spec["overall_specificity_pass"]:
        verdict = "step43_combined_boundary_specificity_passes_non_promoting"
    else:
        verdict = "step43_combined_boundary_specificity_fails_non_promoting"
    by_control: dict[str, dict[str, Any]] = {}
    for control in ("baseline", "target", "local_null", "active_null"):
        selected = [row for row in analyzed if row.get("control_kind") == control]
        by_control[control] = {
            "row_count": len(selected),
            "no_pulse_row_gate_pass_count": sum(1 for row in selected if row.get("no_pulse_row_gate", {}).get("row_pass")),
            "mean_loaded_region_score": float(np.mean([float(row["loaded_region_score"]["score"]) for row in selected])) if selected else 0.0,
            "max_loaded_region_score": max((float(row["loaded_region_score"]["score"]) for row in selected), default=0.0),
        }
    return {
        "schema_name": "P30Step43CombinedBoundarySpecificitySummary",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "variant_id": args.variant_id,
        "step42_source_summary": "outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_chamber_ecology_tuning_summary.json",
        "contract": _rel(_repo_path(args.contract)),
        "setup": manifest.get("setup"),
        "specificity_gate": {
            "required_seed_pass_count": int(args.required_seed_pass_count),
            "seed_count": len(args.seeds),
            "min_loaded_overlap": float(args.min_loaded_overlap),
            "min_loaded_score": float(args.min_loaded_score),
            "specificity_margin": float(args.specificity_margin),
            **spec,
        },
        "by_control": by_control,
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step43_specificity_audit_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_delayed_aftereffect_claim": True,
            "no_p29_learning_claim": True,
            "no_appendix_c_execution": True,
        },
    }


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    events_jsonl = out_root / "p30_step43_specificity_events.jsonl"
    _write_json(summary_json, summary)
    _write_json(_repo_path(args.summary_config), summary)
    event_lines: list[str] = []
    for row in summary["rows"]:
        event_lines.append(
            json.dumps(
                _json_sanitize(
                    {
                        "event_id": f"{row['row_id']}::loaded_region_score",
                        "row_id": row["row_id"],
                        "seed": row["seed"],
                        "load_id": row.get("load_id"),
                        "control_kind": row.get("control_kind"),
                        "loaded_mask_key": row.get("loaded_mask_key"),
                        "loaded_region_score": row.get("loaded_region_score"),
                        "no_pulse_row_gate": row.get("no_pulse_row_gate"),
                        "claim_effect": "specificity_audit_only",
                    }
                ),
                sort_keys=True,
                allow_nan=False,
            )
        )
    events_jsonl.write_text("\n".join(event_lines) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 43 - Combined Boundary Specificity Audit",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Site Gate",
        "",
        "| site | seed pass | required | pass |",
        "|---|---:|---:|---:|",
    ]
    for site, item in summary["specificity_gate"]["site_records"].items():
        lines.append(
            f"| {site} | {item['seed_pass_count']} | {item['required_seed_pass_count']} | {int(bool(item['site_specificity_pass']))} |"
        )
    lines.extend(
        [
            "",
            "## Seed Records",
            "",
            "| site | seed | target score | max local | max active | margin | row gate | pass |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for item in summary["specificity_gate"]["seed_records"]:
        lines.append(
            f"| {item['site']} | {item['seed']} | {_fmt(item['target_loaded_region_score']['score'])} | "
            f"{_fmt(item['max_local_null_loaded_score'])} | {_fmt(item['max_active_null_loaded_score'])} | "
            f"{_fmt(item['target_minus_max_null_loaded_score'])} | "
            f"{int(bool(item['target_no_pulse_row_gate_pass']))} | {int(bool(item['seed_specificity_pass']))} |"
        )
    lines.extend(
        [
            "",
            "## Rows",
            "",
            "| row | seed | load | control | row pass | loaded score | loaded overlap | best carrier |",
            "|---|---:|---|---|---:|---:|---:|---|",
        ]
    )
    for row in summary["rows"]:
        gate = row.get("no_pulse_row_gate", {})
        score = row.get("loaded_region_score", {})
        lines.append(
            f"| {row['row_id']} | {row['seed']} | {row.get('load_id')} | {row.get('control_kind')} | "
            f"{int(bool(gate.get('row_pass')))} | {_fmt(score.get('score'))} | {_fmt(score.get('overlap'))} | "
            f"{score.get('carrier_id')} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 43 is a load-site specificity audit for combined_boundary_candidate only.",
            "It uses bounded C0 loads and compares loaded-region carrier expression against local/active null loads.",
            "It does not promote identity, abundance, commitment, delayed aftereffect, learning, or Appendix-C claims.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    contract = _load_json(_repo_path(args.contract))
    plan = _load_json(_repo_path(args.plan))
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
        return 0
    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    rows, setup = _write_rows(args, contract)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step43CombinedBoundarySpecificityManifest",
        "schema_version": "1.0.0",
        "purpose": "Run load-site specificity audit for Step42 combined_boundary_candidate.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "step42_source_summary": "outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_chamber_ecology_tuning_summary.json",
        "variant_id": args.variant_id,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step43_specificity_audit_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_appendix_c_execution": True,
        },
        "runs": [],
    }
    _write_json(manifest_path, manifest)
    start = time.time()
    results = _run_rows(rows, args, contract, plan, manifest)
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(manifest_path, manifest)
    if not args.dry_run:
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
