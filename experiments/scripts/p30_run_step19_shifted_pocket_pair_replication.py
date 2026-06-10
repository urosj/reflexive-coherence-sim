#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step13_reservoir_shoulder_refinement import _dilate  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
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


OUT_ROOT = ROOT / "outputs/p30/step19-shifted-pocket-pair-replication-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step19_shifted_pocket_pair_replication_v1.json"
DEFAULT_SOURCE_MANIFESTS = [
    ROOT / "outputs/p29/step18-seed-replication-v1/seed2702/pocket_curvature_fixedS3_top10/p29_step7_replay_harness_manifest_v1.json",
    ROOT / "outputs/p29/step20-evolved-pocket-support-v1/seed2703/pocket_curvature_fixedS3_top10/p29_step7_replay_harness_manifest_v1.json",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 19 shifted-pocket-pair replication/null audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--source-manifests", nargs="+", type=Path, default=DEFAULT_SOURCE_MANIFESTS)
    parser.add_argument("--placements", nargs="+", default=["east", "west", "north", "south"])
    parser.add_argument("--support-floor", type=float, default=0.25)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _shift_no_overlap(mask: np.ndarray, placement: str) -> np.ndarray:
    shift = max(18, int(round(mask.shape[1] * 0.075)))
    if placement == "east":
        shifted = np.roll(mask, shift, axis=1)
    elif placement == "west":
        shifted = np.roll(mask, -shift, axis=1)
    elif placement == "south":
        shifted = np.roll(mask, shift, axis=0)
    elif placement == "north":
        shifted = np.roll(mask, -shift, axis=0)
    else:
        raise ValueError(f"unsupported placement {placement!r}")
    shifted &= ~mask
    shifted[0, :] = shifted[-1, :] = shifted[:, 0] = shifted[:, -1] = False
    return shifted


def _write_masks(path: Path, **arrays: np.ndarray) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **{key: val.astype(np.uint8) for key, val in arrays.items()})
    return _sha256(path)


def _seed_from_manifest(source_manifest: dict[str, Any]) -> int:
    seeds = source_manifest["inputs"].get("seeds")
    if isinstance(seeds, list) and seeds:
        return int(seeds[0])
    return int(source_manifest["runs"][0]["seed"])


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    out_root = _repo_path(args.out_root)
    for source_manifest_path in args.source_manifests:
        source_manifest_ref = _repo_path(source_manifest_path)
        source_manifest = _load_json(source_manifest_ref)
        params = _source_params(source_manifest)
        seed = _seed_from_manifest(source_manifest)
        source_c0 = _load_c0(_repo_path(params["initial_field"]))
        pocket = _load_mask(_repo_path(params["perturb_mask_npz"]), params["perturb_mask_key"])
        if source_c0.shape != pocket.shape:
            raise ValueError(f"shape mismatch source={source_c0.shape} pocket={pocket.shape}")
        for placement in args.placements:
            support = _shift_no_overlap(pocket, placement)
            c0 = np.maximum(source_c0, support.astype(np.float32) * np.float32(args.support_floor)).astype(np.float32)
            row_id = f"19_seed{seed}_{placement}_shifted_pocket_pair_0p25_full_p29_replay"
            init_path = out_root / row_id / "init" / "init_field.npz"
            masks_path = out_root / row_id / "init" / "masks.npz"
            init_sha = _write_c0(init_path, c0)
            masks_sha = _write_masks(
                masks_path,
                pocket_mask=pocket,
                support_mask=support,
                support_near_mask=_dilate(support, 2) & ~support,
            )
            sidecar = {
                "schema_name": "P30Step19ShiftedPocketPairInitField",
                "schema_version": "1.0.0",
                "row_id": row_id,
                "seed": seed,
                "placement": placement,
                "support_floor": float(args.support_floor),
                "source_manifest": _rel(source_manifest_ref),
                "source_initial_field": params["initial_field"],
                "source_initial_field_sha256": _sha256(_repo_path(params["initial_field"])),
                "init_field_npz": _rel(init_path),
                "init_field_sha256": init_sha,
                "masks_npz": _rel(masks_path),
                "masks_sha256": masks_sha,
                "support_cells": int(support.sum()),
                "pocket_cells": int(pocket.sum()),
                "support_pocket_overlap_cells": int(np.count_nonzero(support & pocket)),
                "C0_min": float(c0.min()),
                "C0_max": float(c0.max()),
                "C0_mean": float(c0.mean()),
                "C0_sum": float(c0.sum()),
                "C0_source_mean": float(source_c0.mean()),
                "C0_source_sum": float(source_c0.sum()),
                "mass_added_by_support": float(np.sum(c0 - source_c0)),
                "audit_scope": "seed_and_paired_placement_audit_not_full_active_null_audit",
            }
            sidecar_path = init_path.with_suffix(".json")
            sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            sidecar["sidecar_path"] = _rel(sidecar_path)
            row = {
                "row_id": row_id,
                "seed": seed,
                "placement": placement,
                "substrate": "shifted_pocket_pair_0p25",
                "support_kind": "same_shape_shifted_pocket_pair",
                "support_floor": float(args.support_floor),
                "init_field": _rel(init_path),
                "init_sidecar": sidecar["sidecar_path"],
                **params,
            }
            rows.append(row)
            sidecars[row_id] = sidecar
    return rows, sidecars


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    pocket_args = SimpleNamespace(pocket_mask=Path(row["perturb_mask_npz"]))
    pocket_row = _analyze_pocket_row(row, pocket_args)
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
        support_metrics[stage] = _stage_metrics(ROOT / runs[stage]["field_dump"], support, support_near)
    support_deltas = {
        "p_at_s1_minus_p_at_s0_support_mean_final": support_metrics["P_at_S1"]["mask_mean_final"] - support_metrics["P_at_S0"]["mask_mean_final"],
        "p_at_s1_minus_p_at_s0_support_near_ratio_final": support_metrics["P_at_S1"]["near_to_mask_ratio_final"] - support_metrics["P_at_S0"]["near_to_mask_ratio_final"],
        "p_at_s1_minus_p_at_s0_support_top1pct_fraction_final": support_metrics["P_at_S1"]["top1pct_mask_fraction_final"] - support_metrics["P_at_S0"]["top1pct_mask_fraction_final"],
    }
    pocket_delta = pocket_row["replay_deltas"]["p_at_s1_minus_p_at_s0_mask_mean_final"]
    support_delta = support_deltas["p_at_s1_minus_p_at_s0_support_mean_final"]
    near_delta = pocket_row["replay_deltas"]["p_at_s1_minus_p_at_s0_near_to_mask_ratio_final"]
    if pocket_delta > 0.0 and support_delta <= pocket_delta and near_delta <= 0.0:
        outcome = "replicated_target_preserving_candidate"
    elif pocket_delta > 0.0 and support_delta <= pocket_delta:
        outcome = "weak_target_preserving_candidate_near_not_improved"
    elif support_delta > max(pocket_delta, 0.0):
        outcome = "paired_support_takeover_or_competition"
    else:
        outcome = "paired_support_non_promoting"
    pocket_row["support_stage_metrics"] = support_metrics
    pocket_row["support_replay_deltas"] = support_deltas
    pocket_row["paired_placement_outcome_class"] = outcome
    pocket_row["full_replay_outcome_class"] = _classify_replay(pocket_row["replay_deltas"])
    return pocket_row


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    class_counts: dict[str, int] = {}
    by_seed: dict[str, dict[str, int]] = {}
    by_placement: dict[str, dict[str, int]] = {}
    pulse_profiles_by_seed: dict[str, list[str]] = {}
    for row in rows:
        klass = str(row.get("paired_placement_outcome_class"))
        class_counts[klass] = class_counts.get(klass, 0) + 1
        seed_key = str(row.get("seed"))
        placement_key = str(row.get("placement"))
        by_seed.setdefault(seed_key, {})
        by_seed[seed_key][klass] = by_seed[seed_key].get(klass, 0) + 1
        by_placement.setdefault(placement_key, {})
        by_placement[placement_key][klass] = by_placement[placement_key].get(klass, 0) + 1
        pulse_profiles_by_seed.setdefault(seed_key, [])
        pulse_profile = str(row.get("pulse_profile", "unknown"))
        if pulse_profile not in pulse_profiles_by_seed[seed_key]:
            pulse_profiles_by_seed[seed_key].append(pulse_profile)
    replicated = class_counts.get("replicated_target_preserving_candidate", 0)
    weak = class_counts.get("weak_target_preserving_candidate_near_not_improved", 0)
    seed_keys = sorted(by_seed)
    seeds_with_replicated = [
        seed for seed, counts in by_seed.items() if counts.get("replicated_target_preserving_candidate", 0) > 0
    ]
    verdict = (
        "shifted_pocket_pair_source_protocol_dependent_mixed_non_promoting"
        if replicated > 0 and len(seeds_with_replicated) < len(seed_keys)
        else "shifted_pocket_pair_replication_supports_target_preserving_candidate"
        if replicated >= 2
        else "shifted_pocket_pair_hint_not_replicated"
        if replicated == 0 and weak == 0
        else "shifted_pocket_pair_replication_mixed_non_promoting"
    )
    return {
        "schema_name": "P30Step19ShiftedPocketPairReplicationSummary",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "aggregate": {
            "row_count": len(rows),
            "paired_placement_outcome_class_counts": dict(sorted(class_counts.items())),
            "by_seed": by_seed,
            "by_placement": by_placement,
            "pulse_profiles_by_seed": pulse_profiles_by_seed,
            "pure_seed_replication": len({tuple(v) for v in pulse_profiles_by_seed.values()}) <= 1,
        },
        "source_protocol_limitation": {
            "pure_seed_replication": len({tuple(v) for v in pulse_profiles_by_seed.values()}) <= 1,
            "interpretation": (
                "Step 19 crosses source seeds whose source manifests use different pulse profiles; "
                "mixed outcomes must be interpreted as source/protocol dependent unless matched "
                "pulse-profile controls are run."
            ),
            "pulse_profiles_by_seed": pulse_profiles_by_seed,
        },
        "claim_boundary": {
            "mechanism_probe_only": True,
            "paired_placement_audit_not_full_active_null_audit": True,
            "source_protocol_dependent_unless_matched_controls": True,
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
    (out_root / "p30_step19_shifted_pocket_pair_replication_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step19_shifted_pocket_pair_replication_summary.json"
    summary_md = out_root / "p30_step19_shifted_pocket_pair_replication_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 19 - Shifted-Pocket Pair Replication and Null Audit",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Rows",
        "",
        "| row | seed | placement | pulse profile | class | pocket final delta | support final delta |",
        "|---|---:|---|---|---|---:|---:|",
    ]
    for row in summary["rows"]:
        pocket_delta = row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final")
        support_delta = row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final")
        lines.append(
            f"| {row['row_id']} | {row['seed']} | {row['placement']} | {row.get('pulse_profile')} | "
            f"{row.get('paired_placement_outcome_class')} | "
            f"{_fmt(pocket_delta)} | {_fmt(support_delta)} |"
        )
    lines.extend(
        [
            "",
            "## Source/Protocol Limitation",
            "",
            "```text",
            f"pure_seed_replication: {summary['source_protocol_limitation']['pure_seed_replication']}",
            f"pulse_profiles_by_seed: {json.dumps(summary['source_protocol_limitation']['pulse_profiles_by_seed'], sort_keys=True)}",
            "Mixed rows are source/protocol-dependent until matched pulse-profile controls are run.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Step 19 is a seed/paired-placement audit only.",
            "It is not a full active-null audit and emits no P29 G-rung or learning claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step19_shifted_pocket_pair_replication_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step19ShiftedPocketPairReplicationManifest",
        "schema_version": "1.0.0",
        "purpose": "Replicate shifted-pocket-pair support across seeds and placements.",
        "claim_boundary": {
            "mechanism_probe_only": True,
            "paired_placement_audit_not_full_active_null_audit": True,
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
