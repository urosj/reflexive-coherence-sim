#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step1b_background_coherence import DEFAULT_LANDSCAPE, _region_mask  # noqa: E402
from p30_run_step13_reservoir_shoulder_refinement import _dilate, _shift_nonoverlap  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    P29_POCKET_MASK,
    P29_STEP20_MANIFEST,
    ROOT,
    _analyze_row as _analyze_pocket_row,
    _classify_replay,
    _load_c0,
    _load_json,
    _load_mask,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _source_params,
    _stage_metrics,
    _write_c0,
)


OUT_ROOT = ROOT / "outputs/p30/step18-structured-support-substrate-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step18_structured_support_substrate_probe_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 18 structured support substrate probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--source-manifest", type=Path, default=P29_STEP20_MANIFEST)
    parser.add_argument("--pocket-mask", type=Path, default=P29_POCKET_MASK)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default="east_organelle_pressure_baffle")
    parser.add_argument(
        "--substrates",
        nargs="+",
        default=[
            "near_shoulder_0p10",
            "gap_ring_0p25",
            "authored_scaffold_shoulder_0p25",
            "shifted_pocket_pair_0p25",
        ],
    )
    parser.add_argument("--seed", type=int, default=2703)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _support_mask(substrate: str, pocket: np.ndarray, authored: np.ndarray) -> tuple[np.ndarray, float, str]:
    pocket = pocket.astype(bool)
    authored = authored.astype(bool)
    if substrate == "near_shoulder_0p10":
        return (_dilate(pocket, 4) & ~pocket), 0.10, "immediate_pocket_shoulder"
    if substrate == "gap_ring_0p25":
        return (_dilate(pocket, 12) & ~_dilate(pocket, 4)), 0.25, "gap_separated_ring"
    if substrate == "authored_scaffold_shoulder_0p25":
        return (authored & ~_dilate(pocket, 2)), 0.25, "authored_mask_nonpocket_shoulder"
    if substrate == "shifted_pocket_pair_0p25":
        return _shift_nonoverlap(pocket, max(18, int(round(pocket.shape[1] * 0.075)))), 0.25, "same_shape_shifted_pocket_pair"
    raise ValueError(f"unsupported substrate {substrate!r}")


def _write_masks(path: Path, **arrays: np.ndarray) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **{key: val.astype(np.uint8) for key, val in arrays.items()})
    return _sha256(path)


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    source_manifest = _load_json(_repo_path(args.source_manifest))
    params = _source_params(source_manifest)
    source_c0 = _load_c0(_repo_path(params["initial_field"]))
    pocket = _load_mask(_repo_path(args.pocket_mask), "mask")
    authored, _ = _region_mask(
        landscape_path=_repo_path(args.landscape),
        region_id=args.target_region,
        ny=source_c0.shape[0],
        nx=source_c0.shape[1],
    )
    if source_c0.shape != pocket.shape or source_c0.shape != authored.shape:
        raise ValueError(
            f"shape mismatch source={source_c0.shape} pocket={pocket.shape} authored={authored.shape}"
        )
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    out_root = _repo_path(args.out_root)
    for substrate in args.substrates:
        support, support_floor, support_kind = _support_mask(substrate, pocket, authored)
        support = support & ~pocket
        c0 = np.maximum(source_c0, support.astype(np.float32) * np.float32(support_floor)).astype(np.float32)
        row_id = f"18_{substrate}_full_p29_replay"
        init_path = out_root / row_id / "init" / "init_field.npz"
        masks_path = out_root / row_id / "init" / "masks.npz"
        init_sha = _write_c0(init_path, c0)
        masks_sha = _write_masks(
            masks_path,
            pocket_mask=pocket,
            authored_mask=authored,
            support_mask=support,
            support_near_mask=_dilate(support, 2) & ~support,
        )
        sidecar = {
            "schema_name": "P30Step18StructuredSupportInitField",
            "schema_version": "1.0.0",
            "row_id": row_id,
            "substrate": substrate,
            "support_kind": support_kind,
            "support_floor": support_floor,
            "support_policy": "max_source_C0_with_structured_non_target_support",
            "source_initial_field": params["initial_field"],
            "source_initial_field_sha256": _sha256(_repo_path(params["initial_field"])),
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "masks_npz": _rel(masks_path),
            "masks_sha256": masks_sha,
            "support_cells": int(support.sum()),
            "pocket_cells": int(pocket.sum()),
            "support_pocket_overlap_cells": int(np.count_nonzero(support & pocket)),
            "authored_cells": int(authored.sum()),
            "C0_min": float(c0.min()),
            "C0_max": float(c0.max()),
            "C0_mean": float(c0.mean()),
            "C0_sum": float(c0.sum()),
            "C0_source_mean": float(source_c0.mean()),
            "C0_source_sum": float(source_c0.sum()),
            "mass_added_by_support": float(np.sum(c0 - source_c0)),
        }
        sidecar_path = init_path.with_suffix(".json")
        sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sidecar["sidecar_path"] = _rel(sidecar_path)
        row = {
            "row_id": row_id,
            "seed": int(args.seed),
            "substrate": substrate,
            "support_kind": support_kind,
            "support_floor": support_floor,
            "init_field": _rel(init_path),
            "init_sidecar": sidecar["sidecar_path"],
            **params,
        }
        rows.append(row)
        sidecars[row_id] = sidecar
    return rows, sidecars


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    pocket_row = _analyze_pocket_row(row, args)
    if pocket_row.get("analysis_status") != "emitted":
        return pocket_row
    sidecar = _load_json(ROOT / row["init_sidecar"])
    with np.load(ROOT / sidecar["masks_npz"]) as z:
        support = np.asarray(z["support_mask"]).astype(bool)
        support_near = np.asarray(z["support_near_mask"]).astype(bool)
    harness_manifest = _load_json(ROOT / row["harness_manifest"])
    runs = harness_manifest["runs"][0]["runs"]
    support_metrics: dict[str, Any] = {}
    for stage in ("P_at_S0", "P_at_S1"):
        field_dump = ROOT / runs[stage]["field_dump"]
        support_metrics[stage] = _stage_metrics(field_dump, support, support_near)
    support_deltas = {
        "p_at_s1_minus_p_at_s0_support_mean_final": support_metrics["P_at_S1"]["mask_mean_final"] - support_metrics["P_at_S0"]["mask_mean_final"],
        "p_at_s1_minus_p_at_s0_support_near_ratio_final": support_metrics["P_at_S1"]["near_to_mask_ratio_final"] - support_metrics["P_at_S0"]["near_to_mask_ratio_final"],
        "p_at_s1_minus_p_at_s0_support_top1pct_fraction_final": support_metrics["P_at_S1"]["top1pct_mask_fraction_final"] - support_metrics["P_at_S0"]["top1pct_mask_fraction_final"],
    }
    pocket_row["support_stage_metrics"] = support_metrics
    pocket_row["support_replay_deltas"] = support_deltas
    pocket_delta = pocket_row["replay_deltas"]["p_at_s1_minus_p_at_s0_mask_mean_final"]
    support_delta = support_deltas["p_at_s1_minus_p_at_s0_support_mean_final"]
    pocket_top_delta = pocket_row["replay_deltas"]["p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final"]
    pocket_near_delta = pocket_row["replay_deltas"]["p_at_s1_minus_p_at_s0_near_to_mask_ratio_final"]
    if pocket_top_delta > 0.02 and pocket_near_delta <= 0.0 and support_delta <= pocket_delta:
        structured_class = "structured_support_candidate_pocket_contraction"
    elif pocket_delta > 0.0 and support_delta <= pocket_delta:
        structured_class = "structured_support_candidate_target_preserving"
    elif support_delta > max(pocket_delta, 0.0):
        structured_class = "structured_support_takeover_or_competition"
    else:
        structured_class = "structured_support_non_promoting"
    pocket_row["structured_support_outcome_class"] = structured_class
    pocket_row["full_replay_outcome_class"] = _classify_replay(pocket_row["replay_deltas"])
    return pocket_row


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    classes: dict[str, int] = {}
    replay_classes: dict[str, int] = {}
    for row in rows:
        classes[str(row.get("structured_support_outcome_class"))] = classes.get(str(row.get("structured_support_outcome_class")), 0) + 1
        replay_classes[str(row.get("full_replay_outcome_class"))] = replay_classes.get(str(row.get("full_replay_outcome_class")), 0) + 1
    candidate_rows = [
        row["row_id"]
        for row in rows
        if str(row.get("structured_support_outcome_class")).startswith("structured_support_candidate")
    ]
    verdict = (
        "structured_support_candidate_found_non_promoting"
        if candidate_rows
        else "structured_support_probe_complete_no_candidate"
    )
    return {
        "schema_name": "P30Step18StructuredSupportSubstrateProbeSummary",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "aggregate": {
            "row_count": len(rows),
            "structured_support_outcome_class_counts": dict(sorted(classes.items())),
            "full_replay_outcome_class_counts": dict(sorted(replay_classes.items())),
            "candidate_rows": candidate_rows,
        },
        "claim_boundary": {
            "mechanism_probe_only": True,
            "uses_full_p29_replay_harness": True,
            "no_p29_learning_claim": True,
            "no_p30_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write_manifest(out_root: Path, manifest: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step18_structured_support_substrate_probe_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step18_structured_support_substrate_probe_summary.json"
    summary_md = out_root / "p30_step18_structured_support_substrate_probe_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 18 - Structured Support Substrate Probe",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Rows",
        "",
        "| row | substrate | structured class | replay class | pocket final delta | support final delta |",
        "|---|---|---|---|---:|---:|",
    ]
    for row in summary["rows"]:
        pocket_delta = row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final")
        support_delta = row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final")
        lines.append(
            f"| {row['row_id']} | {row['substrate']} | {row.get('structured_support_outcome_class')} | "
            f"{row.get('full_replay_outcome_class')} | {_fmt(pocket_delta)} | {_fmt(support_delta)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 18 is a structured-support mechanism probe only.",
            "It does not emit P29 G-rung evidence, candidate learning, or P30 landscape-readiness claims.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step18_structured_support_substrate_probe_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step18StructuredSupportSubstrateProbeManifest",
        "schema_version": "1.0.0",
        "purpose": "Full P29 replay harness probe with structured non-target support instead of uniform background floors.",
        "source_manifest": _rel(_repo_path(args.source_manifest)),
        "pocket_mask": _rel(_repo_path(args.pocket_mask)),
        "claim_boundary": {
            "mechanism_probe_only": True,
            "no_p29_learning_claim": True,
            "no_p30_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
        "runs": [],
    }
    _write_manifest(out_root, manifest)
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = [_run_row(row, sidecars[row["row_id"]], args, cuda) for row, cuda in assignments]
    else:
        iterator = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(_run_row, row, sidecars[row["row_id"]], args, cuda): row["row_id"]
                for row, cuda in assignments
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
                _write_manifest(out_root, manifest)
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    for result in iterator:
        results.append(result)
        print(f"[{result['status'].upper()}] {result['row_id']}")
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    _write_manifest(out_root, manifest)
    analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
    _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
