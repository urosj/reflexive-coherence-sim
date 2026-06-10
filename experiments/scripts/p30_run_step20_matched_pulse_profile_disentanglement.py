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

from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _load_c0,
    _load_json,
    _load_mask,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _source_params,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import (  # noqa: E402
    DEFAULT_SOURCE_MANIFESTS,
    _analyze_row,
    _dilate,
    _seed_from_manifest,
    _shift_no_overlap,
    _write_masks,
)


OUT_ROOT = ROOT / "outputs/p30/step20-matched-pulse-profile-disentanglement-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step20_matched_pulse_profile_disentanglement_v1.json"
STEP19_SUMMARY = ROOT / "experiments/configs/p30_step19_shifted_pocket_pair_replication_v1.json"

CROSSOVER_PROFILE_BY_ORIGINAL = {
    "uniform_region_load": "curvature_strength_weighted_load",
    "curvature_strength_weighted_load": "uniform_region_load",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 20 matched pulse-profile crossover controls.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--source-manifests", nargs="+", type=Path, default=DEFAULT_SOURCE_MANIFESTS)
    parser.add_argument("--step19-summary", type=Path, default=STEP19_SUMMARY)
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


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    out_root = _repo_path(args.out_root)
    for source_manifest_path in args.source_manifests:
        source_manifest_ref = _repo_path(source_manifest_path)
        source_manifest = _load_json(source_manifest_ref)
        params = _source_params(source_manifest)
        seed = _seed_from_manifest(source_manifest)
        original_profile = str(params["pulse_profile"])
        crossover_profile = CROSSOVER_PROFILE_BY_ORIGINAL.get(original_profile)
        if crossover_profile is None:
            raise ValueError(f"no crossover profile declared for {original_profile!r}")
        source_c0 = _load_c0(_repo_path(params["initial_field"]))
        pocket = _load_mask(_repo_path(params["perturb_mask_npz"]), params["perturb_mask_key"])
        if source_c0.shape != pocket.shape:
            raise ValueError(f"shape mismatch source={source_c0.shape} pocket={pocket.shape}")
        for placement in args.placements:
            support = _shift_no_overlap(pocket, placement)
            c0 = np.maximum(source_c0, support.astype(np.float32) * np.float32(args.support_floor)).astype(np.float32)
            row_id = (
                f"20_seed{seed}_{placement}_shifted_pocket_pair_0p25_"
                f"{crossover_profile}_crossover_full_p29_replay"
            )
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
                "schema_name": "P30Step20MatchedPulseProfileInitField",
                "schema_version": "1.0.0",
                "row_id": row_id,
                "seed": seed,
                "placement": placement,
                "support_floor": float(args.support_floor),
                "source_manifest": _rel(source_manifest_ref),
                "source_initial_field": params["initial_field"],
                "source_initial_field_sha256": _sha256(_repo_path(params["initial_field"])),
                "source_pulse_profile": original_profile,
                "crossover_pulse_profile": crossover_profile,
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
                "audit_scope": "matched_pulse_profile_crossover_not_p29_aftereffect_evidence",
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
                "source_pulse_profile": original_profile,
                "crossover_pulse_profile": crossover_profile,
                "init_field": _rel(init_path),
                "init_sidecar": sidecar["sidecar_path"],
                **{**params, "pulse_profile": crossover_profile},
            }
            rows.append(row)
            sidecars[row_id] = sidecar
    return rows, sidecars


def _positive_count(rows: list[dict[str, Any]]) -> int:
    return sum(1 for row in rows if row.get("paired_placement_outcome_class") == "replicated_target_preserving_candidate")


def _profile_rows(rows: list[dict[str, Any]], profile: str) -> list[dict[str, Any]]:
    return [row for row in rows if row.get("pulse_profile") == profile]


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path, step19_summary_path: Path) -> dict[str, Any]:
    step19_summary = _load_json(_repo_path(step19_summary_path)) if _repo_path(step19_summary_path).exists() else {}
    step19_rows = [row for row in step19_summary.get("rows", []) if row.get("analysis_status") == "emitted"]
    class_counts: dict[str, int] = {}
    by_seed: dict[str, dict[str, int]] = {}
    by_profile: dict[str, dict[str, int]] = {}
    for row in rows:
        klass = str(row.get("paired_placement_outcome_class"))
        class_counts[klass] = class_counts.get(klass, 0) + 1
        seed_key = str(row.get("seed"))
        profile_key = str(row.get("pulse_profile"))
        by_seed.setdefault(seed_key, {})
        by_seed[seed_key][klass] = by_seed[seed_key].get(klass, 0) + 1
        by_profile.setdefault(profile_key, {})
        by_profile[profile_key][klass] = by_profile[profile_key].get(klass, 0) + 1
    original_uniform_positive = _positive_count(_profile_rows(step19_rows, "uniform_region_load"))
    original_curvature_positive = _positive_count(_profile_rows(step19_rows, "curvature_strength_weighted_load"))
    crossover_uniform_positive = _positive_count(_profile_rows(rows, "uniform_region_load"))
    crossover_curvature_positive = _positive_count(_profile_rows(rows, "curvature_strength_weighted_load"))
    if crossover_curvature_positive > 0 and crossover_uniform_positive == 0:
        verdict = "pulse_profile_dominant_curvature_weighted_candidate_non_promoting"
    elif crossover_curvature_positive == 0 and crossover_uniform_positive > 0:
        verdict = "source_state_or_interaction_dominant_non_promoting"
    elif crossover_curvature_positive > 0 and crossover_uniform_positive > 0:
        verdict = "pulse_profile_crossover_mixed_both_profiles_non_promoting"
    else:
        verdict = "pulse_profile_crossover_no_candidate_recovery_non_promoting"
    return {
        "schema_name": "P30Step20MatchedPulseProfileDisentanglementSummary",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_refs": [_rel(manifest_path), _rel(_repo_path(step19_summary_path))],
        "rows": rows,
        "step19_reference": {
            "verdict": step19_summary.get("verdict"),
            "uniform_region_load_positive_count": original_uniform_positive,
            "curvature_strength_weighted_load_positive_count": original_curvature_positive,
            "row_count": len(step19_rows),
        },
        "crossover": {
            "uniform_region_load_positive_count": crossover_uniform_positive,
            "curvature_strength_weighted_load_positive_count": crossover_curvature_positive,
            "row_count": len(rows),
            "class_counts": dict(sorted(class_counts.items())),
            "by_seed": by_seed,
            "by_profile": by_profile,
        },
        "claim_boundary": {
            "mechanism_disentanglement_only": True,
            "paired_placement_audit_not_full_active_null_audit": True,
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
    (out_root / "p30_step20_matched_pulse_profile_disentanglement_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step20_matched_pulse_profile_disentanglement_summary.json"
    summary_md = out_root / "p30_step20_matched_pulse_profile_disentanglement_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 20 - Matched Pulse-Profile Disentanglement",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Step 19 Reference",
        "",
        "```text",
        f"uniform positives: {summary['step19_reference']['uniform_region_load_positive_count']}",
        f"curvature-weighted positives: {summary['step19_reference']['curvature_strength_weighted_load_positive_count']}",
        "```",
        "",
        "## Crossover Rows",
        "",
        "| row | seed | placement | source profile | crossover profile | class | pocket final delta | support final delta |",
        "|---|---:|---|---|---|---|---:|---:|",
    ]
    for row in summary["rows"]:
        pocket_delta = row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final")
        support_delta = row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final")
        lines.append(
            f"| {row['row_id']} | {row['seed']} | {row['placement']} | {row.get('source_pulse_profile')} | "
            f"{row.get('crossover_pulse_profile')} | {row.get('paired_placement_outcome_class')} | "
            f"{_fmt(pocket_delta)} | {_fmt(support_delta)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 20 is a pulse-profile/source-state disentanglement probe only.",
            "It is not a full active-null audit and emits no P29 G-rung or learning claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step20_matched_pulse_profile_disentanglement_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args.step19_summary))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step20MatchedPulseProfileDisentanglementManifest",
        "schema_version": "1.0.0",
        "purpose": "Cross over pulse profiles from Step 19 sources to separate source-state and pulse-profile effects.",
        "step19_summary": _rel(_repo_path(args.step19_summary)),
        "claim_boundary": {
            "mechanism_disentanglement_only": True,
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
    _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args.step19_summary))
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
