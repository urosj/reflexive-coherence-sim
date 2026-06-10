#!/usr/bin/env python3
"""P30 Step 49R: expand reproduction-relevant selector availability."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from types import SimpleNamespace
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import (  # noqa: E402
    BASE_ACTION_POLICY,
    BASE_INSTRUMENTATION_POLICY,
    BASE_SPLIT_POLICY,
    _append_cli_args,
)
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    PYTHON,
    SIM,
    _envelope,
    _fmt,
    _repo_path,
    _write_json,
    _write_npz,
)
from p30_run_step47_east_b_decontamination_rung import (  # noqa: E402
    ORIGINAL_EAST_MASK,
    _load_step43_source,
    _make_loaded_c0,
)
from p30_run_step47g_gate_lift_shape_refinement import _north_cap_morph  # noqa: E402
from p30_run_step48d_paired_anchor_execute_eligibility_probe import (  # noqa: E402
    _aggregate_execution,
    _parse_execute_row,
    _run_rows as _run_no_feedback_rows,
)
from p30_run_step48f_split_feedback_intervention import (  # noqa: E402
    BASE_FEEDBACK_POLICY,
    _aggregate as _aggregate_feedback_rows,
    _parse_feedback_row,
    _run_rows as _run_feedback_rows,
)
from p30_run_step49j_selector_only_split_neck_cohort import _candidate_catalog  # noqa: E402
from p30_run_step49l_mature_low_delta_selector_validation import (  # noqa: E402
    _args_with,
    _pair_like,
    _pair_row_class,
    _safe,
)
from p30_run_step49p_prepare_backed_selector_stability import (  # noqa: E402
    _classify_prepare_candidate,
)


OUT_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49r_reproduction_selector_availability_expansion_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49q-selector-availability-leakage-classifier-v1/"
    / "p30_step49q_classification_ladder_v35.json"
)
STEP49Q_SUMMARY = (
    ROOT
    / "outputs/p30/step49q-selector-availability-leakage-classifier-v1/"
    / "p30_step49q_selector_availability_leakage_classifier_summary.json"
)


INTRO = """\
Step 49R continues Step 49 from the 49Q post-result classification.

49Q separated the 49P result into four properties:

  selector reproduction:
    the mature non-resolved-neck selector can produce low-delta pair-like
    geometry when found.

  selector availability:
    the fresh prepare surface did not provide enough independent selector
    states. In 49P the selector pool was present but narrow: two sources and
    one load family.

  scar-control availability:
    resolved-neck scar controls were absent in the fresh prepare search.

  pre-mature leakage:
    pre-mature rows are not a clean negative boundary because a high-delta
    route can also produce pair-like geometry.

For the reproduction case, the most meaningful next property is selector
availability, not selector reproduction. Reproduction is not just "can this
happen again in a selected row?" It is closer to:

  can the regime naturally make enough eligible parent-like states
  that can undergo the transform repeatedly, independently, and abundantly?

So 49R asks:

  Can we make mature non-resolved-neck selector states less rare across seeds
  and geometry/load families?

49R is a four-phase runner:

  Phase 1:
    run a broader prepare-search panel near the northcap50 selector-producing
    region.

  Phase 2:
    classify the fresh prepare surface for selector availability, scar-control
    availability, and pre-mature leakage risk.

  Phase 3:
    if availability is sufficient, run matched no-feedback/feedback validation
    rows. If availability is insufficient, do not pretend selected rows would
    establish reproduction-relevant abundance.

  Phase 4:
    automatically emit the post-result classifier inside this runner.

This implements the 49Q method update: future substantial result-bearing steps
should combine the run and the post-result classification in one step.

The claim ceiling remains P30 diagnostic only. 49R cannot promote recurrent
polarity generation, identity, abundance, basin objecthood, learning, or
collapse.
"""


CLASSES = [
    {
        "class_id": "step49r_reproduction_relevant_selector_availability_expansion",
        "definition": "49R expands prepare-search geometry around the 49P selector-producing region to test selector availability.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
    {
        "class_id": "step49r_selector_availability_expanded",
        "definition": "Mature non-resolved-neck selector candidates appear across enough independent sources and load families for validation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
    {
        "class_id": "step49r_selector_availability_still_sparse",
        "definition": "Selector candidates remain too narrow in source/load availability to validate reproduction-relevant abundance.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
    {
        "class_id": "step49r_validation_panel_executed",
        "definition": "49R availability thresholds were sufficient to run matched no-feedback/feedback validation rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
    {
        "class_id": "step49r_validation_panel_skipped_by_availability_gate",
        "definition": "49R did not run feedback validation because the availability gate was not met.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
    {
        "class_id": "step49r_automatic_post_result_classification_applied",
        "definition": "49R includes the 49Q-style post-result classifier in the same runner.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
    {
        "class_id": "step49r_no_recurrent_polarity_generation_yet",
        "definition": "49R targets selector availability only and does not test recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49R",
    },
]


LOAD_SPECS = [
    ("49R_y3180_northcap46", 0.3180, 0.46, "near_49p_selector_family_lower_cap"),
    ("49R_y3180_northcap50", 0.3180, 0.50, "49p_selector_family_center_retest"),
    ("49R_y3180_northcap54", 0.3180, 0.54, "near_49p_selector_family_higher_cap"),
    ("49R_y3175_northcap50", 0.3175, 0.50, "north_shifted_selector_family_member"),
    ("49R_y3185_northcap50", 0.3185, 0.50, "south_shifted_selector_family_member"),
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49R reproduction-relevant selector availability expansion.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49q-summary", type=Path, default=STEP49Q_SUMMARY)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49r_reproduction_selector_availability_expansion")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2731, 2732, 2733, 2734])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=None)
    parser.add_argument("--prepare-field-downsample", type=int, default=None)
    parser.add_argument(
        "--load-ids",
        nargs="+",
        default=[item[0] for item in LOAD_SPECS],
    )
    parser.add_argument("--selector-count", type=int, default=8)
    parser.add_argument("--scar-control-count", type=int, default=2)
    parser.add_argument("--premature-control-count", type=int, default=3)
    parser.add_argument("--max-selected-per-source", type=int, default=1)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--selector-roi-radius", type=int, default=20)
    parser.add_argument("--selector-sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--selector-balance-threshold", type=float, default=0.20)
    parser.add_argument("--selector-resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--selector-axis-alignment-threshold", type=float, default=0.35)
    parser.add_argument("--selector-min-component-pixels", type=int, default=3)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
    parser.add_argument("--classification-roi-radius", type=int, default=80)
    parser.add_argument("--classification-min-component-pixels", type=int, default=12)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--high-delta-threshold", type=float, default=0.25)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--min-selector-pool-rows", type=int, default=8)
    parser.add_argument("--min-selector-pool-sources", type=int, default=3)
    parser.add_argument("--min-selector-pool-loads", type=int, default=2)
    parser.add_argument("--min-selected-selector-rows", type=int, default=4)
    parser.add_argument("--selector-pass-fraction", type=float, default=0.75)
    parser.add_argument("--force-validation", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _sanitize(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value).strip("_")


def _finite(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    if not np.isfinite(out):
        return default
    return out


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step49r::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step49r_v1"
    action["namespace"] = "p30_reproduction_selector_availability"
    action["scope"]["purpose"] = "P30 Step 49R selector-availability prepare-search action wrapper."
    action["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49R prepare-search packet ids without changing Appendix-C semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packet_ids

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step49r_v1"
    instrumentation["namespace"] = "p30_reproduction_selector_availability"
    instrumentation["scope"]["purpose"] = "P30 Step 49R selector-availability instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49R prepare-search packet ids without changing Appendix-C semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packet_ids
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packet_ids if "northcap50" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step49r_v1"
    split["namespace"] = "p30_reproduction_selector_availability"
    split["scope"]["purpose"] = "P30 Step 49R selector-availability split wrapper."
    split["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49R prepare-search packet ids without changing Appendix-C semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packet_ids

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step49r_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step49r_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step49r_v1.json",
    }
    for key, path in paths.items():
        payload = {"action_policy_path": action, "instrumentation_policy_path": instrumentation, "split_policy_path": split}[key]
        path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _load_variants(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    variants: dict[str, dict[str, Any]] = {}
    for load_id, base_y, fraction, role in LOAD_SPECS:
        mask, meta = _north_cap_morph(shape, base_y=base_y, target_y=0.310, fraction=fraction)
        variants[load_id] = {
            "row_role": role,
            "row_family": "49R_reproduction_selector_availability_expansion",
            "loaded_mask_key": f"local_null_east_B_49r_{load_id}_mask",
            "mask": mask,
            "shape_strategy": "area_preserving_north_cap_south_trim_selector_availability_search",
            "shape_meta": meta,
            "description": (
                "Search near the 49P northcap50 selector-producing region for abundant "
                "mature non-resolved-neck selector states."
            ),
        }
    return variants


def _write_prepare_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _load_variants(base_masks)
    keep = {str(item) for item in args.load_ids}
    variants = {load_id: spec for load_id, spec in variants.items() if load_id in keep}
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))

    all_masks = dict(base_masks)
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
    mask_sha = _write_npz(
        source_dir / "source_masks.npz",
        **{key: value.astype(np.uint8) for key, value in all_masks.items()},
    )

    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        c0 = _make_loaded_c0(base_c0, mask, fixed_pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step49RPrepareInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "shape_strategy": spec["shape_strategy"],
            "shape_meta": spec["shape_meta"],
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step49r_prepare_surface_search_only_no_reproduction_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row = {
                "row_id": f"49r_prepare_{load_id}_seed{int(seed)}",
                "row_family": spec["row_family"],
                "row_role": spec["row_role"],
                "variant_id": "step49r_selector_availability_search",
                "load_id": load_id,
                "control_kind": spec["row_role"],
                "target_site": None,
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
                "pulse_fraction": float(setup43["pulse_fraction"]),
                "fixed_pulse_mass": fixed_pulse_mass,
                "mass_policy": "fixed_mass",
                "contract_id": contract["contract_id"],
            }
            row["packet_id"] = _packet_id(row)
            rows.append(row)

    setup = {
        "schema_name": "P30Step49RPrepareSearchSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variant_count": len(variants),
        "row_count": len(rows),
        "variants": setup_variants,
        "source_step49q_summary": _rel(_repo(args.step49q_summary)),
        "heavy_observation_surface": {
            "normal_form_witness_enabled": True,
            "v_guard_claim_gate_enabled": True,
            "appendix_c_event_enabled": True,
            "appendix_c_action_enabled": True,
            "appendix_c_split_enabled": True,
            "appendix_c_split_mode": "prepare_only_default_no_execute_split",
        },
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _build_prepare_command(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    run_dir: Path,
    policies: dict[str, Any],
) -> list[str]:
    runtime = plan["runtime_surface"]
    steps = int(args.steps or contract["base_regime"]["steps"])
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(steps),
        "--nx",
        str(contract["chamber"]["grid"]["nx"]),
        "--ny",
        str(contract["chamber"]["grid"]["ny"]),
        "--dx",
        str(runtime.get("dx", 0.1)),
        "--seed",
        str(row["seed"]),
        "--storage-mode",
        str(runtime.get("storage_mode", "disk")),
        "--snapshot-interval",
        str(runtime.get("snapshot_interval", 200)),
        "--snapshot-dir",
        str(run_dir / "snapshots"),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--init-mode",
        "field",
        "--init-field",
        str(ROOT / row["init_field"]),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    _append_cli_args(cmd, dict(_envelope(plan, row["envelope_id"])["cli_args"]))
    cmd.extend(
        [
            "--normal-form-witness-enabled",
            "--normal-form-witness-policy-id",
            "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "--normal-form-witness-every-n-steps",
            "10",
            "--v-guard-claim-gate-enabled",
            "--appendix-c-event-enabled",
            "--appendix-c-event-regime-label",
            "routeb_legible_split_support",
            "--appendix-c-action-enabled",
            "--appendix-c-action-policy-id",
            policies["action_policy_id"],
            "--appendix-c-action-policy-path",
            policies["action_policy_path"],
            "--appendix-c-action-packet-id",
            row["packet_id"],
            "--appendix-c-instrumentation-enabled",
            "--appendix-c-instrumentation-policy-id",
            policies["instrumentation_policy_id"],
            "--appendix-c-instrumentation-policy-path",
            policies["instrumentation_policy_path"],
            "--appendix-c-split-enabled",
            "--appendix-c-split-policy-id",
            policies["split_policy_id"],
            "--appendix-c-split-policy-path",
            policies["split_policy_path"],
            "--appendix-c-split-packet-id",
            row["packet_id"],
        ]
    )
    return cmd


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda item: item.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _run_prepare_row(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, Any],
    cuda_device: str,
) -> dict[str, Any]:
    out_root = _repo_path(args.out_root) / "prepare_search"
    row_dir = out_root / row["row_id"]
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_prepare_command(row, args, contract, plan, row_dir, policies)
    entry = {
        **row,
        "cuda_device": str(cuda_device),
        "run_dir": _rel(row_dir),
        "telemetry_dir": _rel(telemetry_dir),
        "checkpoint_dir": _rel(checkpoint_dir),
        "command": cmd,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry
    if args.allow_overwrite and row_dir.exists():
        shutil.rmtree(row_dir)
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    steps = int(args.steps or contract["base_regime"]["steps"])
    field_interval = int(args.prepare_field_interval or args.field_interval or contract["base_regime"]["field_interval"])
    field_downsample = int(
        args.prepare_field_downsample or args.field_downsample or contract["base_regime"]["field_downsample"]
    )
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step49r"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(field_downsample),
            "RC_READBACK_FIELD_INTERVAL": str(field_interval),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "1",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "RC_HEADLESS_SKIP_ANIMATION": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_DUMP": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_STEPS": str(steps),
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{steps}:S1",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = row_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    field_dump = _latest(telemetry_dir, "*.fields.npz")
    hook_stream = _latest(telemetry_dir, "*.jsonl")
    checkpoints = sorted(checkpoint_dir.rglob("*.npz"), key=lambda path: path.stat().st_mtime)
    checkpoint_sidecars = sorted(checkpoint_dir.rglob("*.json"), key=lambda path: path.stat().st_mtime)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": hook_stream,
            "field_dump": field_dump,
            "checkpoint_npz": _rel(checkpoints[-1]) if checkpoints else None,
            "checkpoint_sidecar": _rel(checkpoint_sidecars[-1]) if checkpoint_sidecars else None,
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _run_prepare_rows(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, Any],
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    manifest_path = _repo_path(args.out_root) / "prepare_search" / "p30_step49r_prepare_search_manifest.json"
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_prepare_row(row, args, contract, plan, policies, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(_run_prepare_row, row, args, contract, plan, policies, cuda): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(manifest_path, manifest)
            print(
                f"[{result['status'].upper()}] {result['row_id']} "
                f"gpu={result['cuda_device']} wall={result.get('wall_seconds')}"
            )
    return results


def _prepare_surface(manifest: dict[str, Any], args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    catalog = [_classify_prepare_candidate(row, args) for row in _candidate_catalog(manifest, args)]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in catalog:
        grouped[str(row.get("prepare_pool_role"))].append(row)
    role_summary: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        role_summary[role] = {
            "row_count": len(items),
            "source_count": len({str(row.get("source_run_row_id")) for row in items}),
            "seed_count": len({int(row.get("seed")) for row in items if row.get("seed") is not None}),
            "load_count": len({str(row.get("load_id")) for row in items}),
            "axis_counts": dict(sorted(Counter(str(row.get("observed_pre_split_axis")) for row in items).items())),
            "selector_class_counts": dict(sorted(Counter(str(row.get("selector_class")) for row in items).items())),
            "source_counts": dict(sorted(Counter(str(row.get("source_run_row_id")) for row in items).items())),
            "load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in items).items())),
        }
    return catalog, {
        "candidate_count": len(catalog),
        "source_run_count": len({str(row.get("source_run_row_id")) for row in catalog}),
        "role_summary": role_summary,
    }


def _availability_gate(surface: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    selector = (surface.get("role_summary") or {}).get("non_resolved_neck_selector_pool") or {}
    pool_rows = int(selector.get("row_count") or 0)
    pool_sources = int(selector.get("source_count") or 0)
    pool_loads = int(selector.get("load_count") or 0)
    passed = bool(
        pool_rows >= int(args.min_selector_pool_rows)
        and pool_sources >= int(args.min_selector_pool_sources)
        and pool_loads >= int(args.min_selector_pool_loads)
    )
    return {
        "passed": passed,
        "selector_pool_rows": pool_rows,
        "selector_pool_sources": pool_sources,
        "selector_pool_loads": pool_loads,
        "required_selector_pool_rows": int(args.min_selector_pool_rows),
        "required_selector_pool_sources": int(args.min_selector_pool_sources),
        "required_selector_pool_loads": int(args.min_selector_pool_loads),
    }


def _balanced_pick(
    pool: list[dict[str, Any]],
    *,
    count: int,
    role: str,
    expected_class: str,
    reason: str,
    used_ids: set[str],
    per_source: Counter[str],
    args: argparse.Namespace,
    prefer_high_score: bool = True,
) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    load_counts: Counter[str] = Counter()
    seed_counts: Counter[int] = Counter()
    while len(selected) < int(count):
        eligible = [
            row
            for row in pool
            if str(row["candidate_id"]) not in used_ids
            and per_source[str(row["source_run_row_id"])] < int(args.max_selected_per_source)
        ]
        if not eligible:
            break

        def sort_key(row: dict[str, Any]) -> tuple[Any, ...]:
            score = _finite(row.get("selector_score"))
            score_key = -score if prefer_high_score else score
            return (
                load_counts[str(row["load_id"])],
                seed_counts[int(row["seed"])],
                score_key,
                str(row["load_id"]),
                int(row["seed"]),
                int(row["prepare_step"]),
            )

        chosen = sorted(eligible, key=sort_key)[0]
        item = dict(chosen)
        item["selection_role"] = role
        item["selection_reason"] = reason
        item["expected_class"] = expected_class
        selected.append(item)
        used_ids.add(str(item["candidate_id"]))
        per_source[str(item["source_run_row_id"])] += 1
        load_counts[str(item["load_id"])] += 1
        seed_counts[int(item["seed"])] += 1
    return selected


def _select_panel(catalog: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    selector_pool = [row for row in catalog if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    scar_pool = [row for row in catalog if str(row.get("prepare_pool_role")) == "resolved_neck_scar_control_pool"]
    premature_pool = [row for row in catalog if str(row.get("prepare_pool_role")) == "pre_mature_unresolved_control_pool"]
    selector_pool = sorted(selector_pool, key=lambda row: (-_finite(row.get("selector_score")), int(row["prepare_step"])))
    scar_pool = sorted(scar_pool, key=lambda row: (-_finite(row.get("selector_score")), int(row["prepare_step"])))
    premature_pool = sorted(
        premature_pool,
        key=lambda row: (
            str(row.get("selector_class")) == "selector_weak_or_no_polarity",
            -_finite(row.get("selector_score")),
            int(row["prepare_step"]),
        ),
    )
    used_ids: set[str] = set()
    per_source: Counter[str] = Counter()
    selected: list[dict[str, Any]] = []
    selected.extend(
        _balanced_pick(
            selector_pool,
            count=int(args.selector_count),
            role="non_resolved_neck_selector_candidate",
            expected_class="pair_like_low_delta",
            reason="49R fresh mature/external-mature non-resolved-neck selector candidate",
            used_ids=used_ids,
            per_source=per_source,
            args=args,
        )
    )
    selected.extend(
        _balanced_pick(
            scar_pool,
            count=int(args.scar_control_count),
            role="resolved_neck_extended_scar_control",
            expected_class="resolved_single_bipolar_scar",
            reason="49R fresh resolved neck-proximal extended-polarity scar control",
            used_ids=used_ids,
            per_source=per_source,
            args=args,
        )
    )
    selected.extend(
        _balanced_pick(
            premature_pool,
            count=int(args.premature_control_count),
            role="pre_mature_unresolved_control",
            expected_class="separate_high_delta_leakage_or_not_pair_like_selector_family",
            reason="49R fresh pre-mature leakage/boundary control",
            used_ids=used_ids,
            per_source=per_source,
            args=args,
        )
    )
    return sorted(
        selected,
        key=lambda row: (str(row["selection_role"]), str(row["load_id"]), int(row["seed"]), int(row["prepare_step"])),
    )


def _row_from_candidate(candidate: dict[str, Any], source_rows: dict[str, dict[str, Any]], *, feedback: bool) -> dict[str, Any]:
    source = dict(source_rows[str(candidate["source_run_row_id"])])
    role_tag = _sanitize(str(candidate["selection_role"]))
    load_tag = _sanitize(str(candidate["load_id"]))
    row_prefix = "49r_feedback" if feedback else "49r_execute"
    row = dict(source)
    source_prepare_row_id = (
        f"{candidate['source_run_row_id']}::step{int(candidate['prepare_step'])}::"
        f"{str(candidate['prepare_hash'])[:12]}"
    )
    row.update(
        {
            "source_prepare_row_id": source_prepare_row_id,
            "source_run_row_id": candidate["source_run_row_id"],
            "row_id": (
                f"{row_prefix}_{load_tag}_seed{int(candidate['seed'])}_"
                f"step{int(candidate['prepare_step'])}_{role_tag}_{str(candidate['prepare_hash'])[:8]}"
            ),
            "row_family": "49R_reproduction_selector_availability_validation",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": candidate["prepare_hash"],
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "reproduction_relevant_selector_availability_expansion",
            "available_prepare_steps": [],
            "selected_prepare_record": candidate["record"],
            "selector_candidate_id": candidate["candidate_id"],
            "selector_class": candidate["selector_class"],
            "selector_score": float(candidate.get("selector_score") or 0.0),
            "selector_neck_metric": candidate["neck_metric"],
            "selector_pre_field_step": candidate.get("pre_field_step"),
            "selector_pre_field_available": bool(candidate.get("pre_field_available")),
            "selector_selection_role": str(candidate["selection_role"]),
            "selection_reason": str(candidate["selection_reason"]),
            "expected_class": str(candidate["expected_class"]),
            "observed_pre_split_axis": str(candidate["observed_pre_split_axis"]),
            "prepare_pool_role": str(candidate["prepare_pool_role"]),
        }
    )
    return row


def _write_feedback_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_policies: dict[str, Any],
    packet_ids: list[str],
) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    policy = _load_json(_repo(base_policy_path))
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49r_v1"
    policy["namespace"] = "p30_reproduction_selector_availability"
    policy["scope"]["purpose"] = "P30 Step 49R selector-availability feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49R selected packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49r_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _execute_summary(manifest: dict[str, Any], manifest_path: Path) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest.get("runs", []) if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(rows)
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    return {
        "verdict": (
            "step49r_selected_prepare_hashes_execute_reached_non_promoting"
            if rows and executed_rows == len(rows)
            else "step49r_selected_prepare_hashes_partial_execute_reached_non_promoting"
        ),
        "source_manifest": _rel(manifest_path),
        "execution_metrics": execution,
        "row_execute_audit": rows,
        "classification": {
            "row_count": len(rows),
            "executed_row_count": executed_rows,
            "all_selected_rows_execute": bool(rows and executed_rows == len(rows)),
        },
    }


def _feedback_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    no_feedback_manifest = _load_json(_repo(args.step49r_no_feedback_manifest))
    no_feedback = {str(row["source_prepare_row_id"]): row for row in no_feedback_manifest["runs"]}
    rows = [
        _parse_feedback_row(row, no_feedback[str(row["source_prepare_row_id"])], args)
        for row in manifest.get("runs", [])
        if str(row.get("status")) == "pass"
    ]
    aggregate = _aggregate_feedback_rows(rows)
    feedback_core = sum(1 for row in rows if bool(row["feedback_core_after_split"]))
    delta_rows = sum(1 for row in rows if bool(row["field_delta_present"]))
    return {
        "verdict": (
            "step49r_split_feedback_couples_into_geometry_non_promoting"
            if feedback_core and delta_rows
            else "step49r_split_feedback_no_detected_geometry_non_promoting"
        ),
        "source_manifest": _rel(manifest_path),
        "aggregate_by_load": aggregate,
        "row_feedback_audit": rows,
        "classification": {
            "feedback_core_rows": feedback_core,
            "field_delta_rows": delta_rows,
            "post_split_geometric_consequence_observed": bool(feedback_core and delta_rows),
        },
    }


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _run_classifier(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=ROOT, text=True, check=True)


def _run_classifiers(out_root: Path, args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    feedback_manifest = out_root / "feedback_execute/p30_step49r_feedback_execute_manifest.json"
    feedback_summary = out_root / "feedback_execute/p30_step49r_feedback_execute_summary.json"
    polarity_root = out_root / "resolvable_polarity_probe"
    pair_root = out_root / "component_pair_classifier"
    _run_classifier(
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py"),
            "--feedback-manifest",
            str(feedback_manifest),
            "--feedback-summary",
            str(feedback_summary),
            "--source-ladder",
            str(_repo(args.source_ladder)),
            "--out-root",
            str(polarity_root),
            "--artifact-stem",
            "p30_step49r_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49r_resolvable_polarity_probe_summary_v1.json"),
            "--roi-radius",
            str(int(args.classification_roi_radius)),
            "--min-component-pixels",
            str(int(args.classification_min_component_pixels)),
        ]
    )
    _run_classifier(
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py"),
            "--step49b-summary",
            str(polarity_root / "p30_step49r_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49r_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49r_component_pair_classifier_summary_v1.json"),
        ]
    )
    return (
        _load_json(polarity_root / "p30_step49r_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49r_component_pair_classifier_summary.json"),
    )


def _outcome_rows(
    selected: list[dict[str, Any]],
    feedback_manifest: dict[str, Any],
    pair_summary: dict[str, Any],
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    selected_by_id = {str(item["candidate_id"]): item for item in selected}
    manifest_by_id = {str(row["source_prepare_row_id"]): row for row in feedback_manifest.get("runs", [])}
    pair_by_row = {str(row["row_id"]): row for row in pair_summary.get("row_classifications", [])}
    rows: list[dict[str, Any]] = []
    for candidate_id, feedback_row in sorted(manifest_by_id.items()):
        selected_row = selected_by_id[candidate_id]
        pair_row = pair_by_row.get(str(feedback_row["row_id"]), {})
        label = _pair_row_class(pair_row) if pair_row else "classification_missing"
        peak_delta = _safe((pair_row.get("metrics") or {}).get("peak_delta_magnitude_max")) if pair_row else 0.0
        low_delta = peak_delta < float(args.low_delta_threshold)
        high_delta = peak_delta >= float(args.high_delta_threshold)
        pair_like = _pair_like(label)
        single_bipolar = label == "resolved_single_bipolar_scar"
        rows.append(
            {
                "candidate_id": candidate_id,
                "feedback_row_id": feedback_row["row_id"],
                "load_id": selected_row["load_id"],
                "seed": int(selected_row["seed"]),
                "prepare_step": int(selected_row["prepare_step"]),
                "selection_role": selected_row["selection_role"],
                "selection_reason": selected_row["selection_reason"],
                "expected_class": selected_row["expected_class"],
                "observed_pre_split_axis": selected_row["observed_pre_split_axis"],
                "selector_class": selected_row["selector_class"],
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "neck_distance_px": selected_row["neck_metric"].get("neck_distance_px"),
                "neck_lobe_separation_px": selected_row["neck_metric"].get("lobe_separation_px"),
                "low_delta_observed": low_delta,
                "high_delta_observed": high_delta,
                "peak_delta_magnitude_max": peak_delta,
                "observed_post_split_class": label,
                "pair_like_observed": pair_like,
                "single_bipolar_observed": single_bipolar,
                "pair_metrics": pair_row.get("metrics") or {},
                "assigned_pair_classes": pair_row.get("assigned_row_classes") or [],
            }
        )
    return rows


def _aggregate_outcomes(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["selection_role"])].append(row)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        out[role] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "single_bipolar_rows": sum(1 for row in items if bool(row["single_bipolar_observed"])),
            "low_delta_rows": sum(1 for row in items if bool(row["low_delta_observed"])),
            "high_delta_rows": sum(1 for row in items if bool(row["high_delta_observed"])),
            "load_count": len({str(row["load_id"]) for row in items}),
            "seed_count": len({int(row["seed"]) for row in items}),
            "observed_post_split_class_counts": dict(
                sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())
            ),
            "median_peak_delta": float(np.median([_safe(row["peak_delta_magnitude_max"]) for row in items]))
            if items
            else 0.0,
        }
    return out


def _post_result_classification(
    *,
    surface: dict[str, Any],
    gate: dict[str, Any],
    selected: list[dict[str, Any]],
    outcomes: list[dict[str, Any]],
    validation_executed: bool,
    args: argparse.Namespace,
) -> dict[str, Any]:
    selector_pool = (surface.get("role_summary") or {}).get("non_resolved_neck_selector_pool") or {}
    scar_pool = (surface.get("role_summary") or {}).get("resolved_neck_scar_control_pool") or {}
    premature_pool = (surface.get("role_summary") or {}).get("pre_mature_unresolved_control_pool") or {}
    selector_rows = [row for row in outcomes if row.get("selection_role") == "non_resolved_neck_selector_candidate"]
    premature_rows = [row for row in outcomes if row.get("selection_role") == "pre_mature_unresolved_control"]
    selector_pair = sum(1 for row in selector_rows if bool(row.get("pair_like_observed")))
    selector_low = sum(1 for row in selector_rows if bool(row.get("low_delta_observed")))
    premature_leak = [
        row
        for row in premature_rows
        if bool(row.get("pair_like_observed")) and bool(row.get("high_delta_observed"))
    ]
    selector_availability_class = (
        "selector_availability_expanded_for_reproduction_relevant_parent_states"
        if bool(gate["passed"])
        else "selector_availability_still_sparse_for_reproduction_relevant_parent_states"
    )
    selector_validation_class = "validation_not_run_due_to_availability_gate"
    if validation_executed:
        required = int(np.ceil(max(1, len(selector_rows)) * float(args.selector_pass_fraction)))
        selector_validation_class = (
            "expanded_selector_rows_remain_low_delta_pair_like"
            if selector_rows and selector_pair >= required and selector_low >= required
            else "expanded_selector_rows_do_not_stably_remain_low_delta_pair_like"
        )
    return {
        "selector_availability": {
            "class": selector_availability_class,
            "gate": gate,
            "selector_pool_rows": int(selector_pool.get("row_count") or 0),
            "selector_pool_sources": int(selector_pool.get("source_count") or 0),
            "selector_pool_loads": int(selector_pool.get("load_count") or 0),
            "selector_pool_load_counts": selector_pool.get("load_counts") or {},
        },
        "selector_validation": {
            "class": selector_validation_class,
            "validation_executed": validation_executed,
            "selected_selector_rows": len(selector_rows) if validation_executed else sum(
                1 for row in selected if row.get("selection_role") == "non_resolved_neck_selector_candidate"
            ),
            "pair_like_rows": selector_pair,
            "low_delta_rows": selector_low,
        },
        "scar_control_availability": {
            "class": "scar_control_available" if int(scar_pool.get("row_count") or 0) else "scar_control_unavailable",
            "scar_pool_rows": int(scar_pool.get("row_count") or 0),
            "scar_pool_sources": int(scar_pool.get("source_count") or 0),
            "scar_pool_loads": int(scar_pool.get("load_count") or 0),
        },
        "premature_boundary": {
            "class": "pre_mature_high_delta_leakage_present" if premature_leak else "pre_mature_high_delta_leakage_not_observed_in_selected_rows",
            "premature_pool_rows": int(premature_pool.get("row_count") or 0),
            "selected_premature_rows": len(premature_rows),
            "selected_high_delta_pair_like_rows": len(premature_leak),
            "leakage_rows": premature_leak,
        },
        "automatic_classification_layer": {
            "class": "post_result_classification_integrated_in_runner",
            "integrated": True,
        },
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49RReproductionSelectorAvailabilityLadderV36"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49r_reproduction_selector_availability_extension"
    out["classes"] = classes
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_transformation_family",
        "phase_placement_selector_candidate",
        "selector_stability_availability",
        "prepare_backed_selector_stability_validation",
        "post_result_classification_layer",
        "reproduction_relevant_selector_availability_expansion",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _write_final_outputs(summary: dict[str, Any], ladder: dict[str, Any], catalog: list[dict[str, Any]], selected: list[dict[str, Any]], outcomes: list[dict[str, Any]], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49r_classification_ladder_v36.json", ladder)
    _write_json(out_root / f"{args.artifact_stem}_selection_catalog.json", {"selected": selected, "selected_count": len(selected), "intro": INTRO})
    _write_jsonl(out_root / f"{args.artifact_stem}_prepare_catalog.jsonl", catalog)
    _write_jsonl(out_root / f"{args.artifact_stem}_outcome_rows.jsonl", outcomes)
    lines = [
        "# P30 Step 49R - Reproduction-Relevant Selector Availability Expansion",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Availability Gate",
        "",
        "```json",
        json.dumps(summary["availability_gate"], indent=2, sort_keys=True),
        "```",
        "",
        "## Post-Result Classification",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        "```text",
        summary["classification"]["result_interpretation"],
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        "49R targets reproduction-relevant selector availability only.",
        "It integrates post-result classification in the same runner.",
        "No recurrent polarity generation, identity, abundance, basin, learning, or collapse claim is promoted.",
        "```",
    ]
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _make_summary(
    *,
    prepare_manifest: dict[str, Any],
    surface: dict[str, Any],
    gate: dict[str, Any],
    selected: list[dict[str, Any]],
    validation_executed: bool,
    execute_summary: dict[str, Any] | None,
    feedback_summary: dict[str, Any] | None,
    polarity_summary: dict[str, Any] | None,
    pair_summary: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    args: argparse.Namespace,
) -> tuple[dict[str, Any], dict[str, Any]]:
    post = _post_result_classification(
        surface=surface,
        gate=gate,
        selected=selected,
        outcomes=outcomes,
        validation_executed=validation_executed,
        args=args,
    )
    assigned = [
        "step49r_reproduction_relevant_selector_availability_expansion",
        "step49r_automatic_post_result_classification_applied",
        "step49r_no_recurrent_polarity_generation_yet",
    ]
    if gate["passed"]:
        assigned.append("step49r_selector_availability_expanded")
    else:
        assigned.append("step49r_selector_availability_still_sparse")
    if validation_executed:
        assigned.append("step49r_validation_panel_executed")
    else:
        assigned.append("step49r_validation_panel_skipped_by_availability_gate")
    if gate["passed"] and validation_executed:
        verdict = "step49r_selector_availability_expanded_and_validation_executed_non_promoting"
    elif gate["passed"]:
        verdict = "step49r_selector_availability_expanded_validation_not_run_non_promoting"
    else:
        verdict = "step49r_selector_availability_still_sparse_non_promoting"
    interpretation = (
        "49R tests the reproduction-relevant availability property identified by 49Q. "
        f"The fresh prepare surface has {gate['selector_pool_rows']} selector-pool rows across "
        f"{gate['selector_pool_sources']} sources and {gate['selector_pool_loads']} load families. "
        + (
            "The availability gate passed, so matched execute/feedback validation was run. "
            if validation_executed
            else "The availability gate did not pass, so feedback validation was skipped rather than overstating reproduction relevance. "
        )
        + "The post-result classification is emitted in the same runner, following the 49Q method update."
    )
    summary = {
        "schema_name": "P30Step49RReproductionSelectorAvailabilityExpansionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_cuda_with_integrated_post_result_classification",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49q_summary": _rel(_repo(args.step49q_summary)),
        "method": {
            "mode": "four_phase_prepare_availability_then_conditional_validation_with_integrated_post_result_classifier",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "prepare_rows": len(prepare_manifest.get("runs", [])),
            "validation_executed": validation_executed,
            "load_specs": LOAD_SPECS,
        },
        "assigned_classes": assigned,
        "availability_gate": gate,
        "prepare_surface": surface,
        "selected_count": len(selected),
        "selected_role_counts": dict(sorted(Counter(str(row.get("selection_role")) for row in selected).items())),
        "execute_summary": execute_summary,
        "feedback_summary": feedback_summary,
        "polarity_summary": polarity_summary,
        "pair_summary": pair_summary,
        "outcome_aggregate_by_role": _aggregate_outcomes(outcomes),
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "reproduction_claim_promoted": False,
            "automatic_post_result_classification_integrated": True,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "selector_availability_not_reproduction_promotion": True,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "If 49R expands availability and validation holds, the next step can test repeated/composed split-feedback transforms. "
            "If availability remains sparse, classify which geometry/load axis suppressed selector abundance."
        ),
    }
    return summary, _build_ladder(args)


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo(args.out_root)
    prepare_root = out_root / "prepare_search"
    no_feedback_root = out_root / "no_feedback_execute"
    feedback_root = out_root / "feedback_execute"
    prepare_manifest_path = prepare_root / "p30_step49r_prepare_search_manifest.json"
    no_feedback_manifest_path = no_feedback_root / "p30_step49r_no_feedback_execute_manifest.json"
    feedback_manifest_path = feedback_root / "p30_step49r_feedback_execute_manifest.json"

    if args.analyze_only:
        prepare_manifest = _load_json(prepare_manifest_path)
        catalog, surface = _prepare_surface(prepare_manifest, args)
        gate = _availability_gate(surface, args)
        selected_payload = _load_json(out_root / f"{args.artifact_stem}_selection_catalog.json")
        selected = selected_payload.get("selected") or []
        validation_executed = feedback_manifest_path.exists()
        execute_summary = None
        feedback_summary = None
        polarity_summary = None
        pair_summary = None
        outcomes: list[dict[str, Any]] = []
        if validation_executed:
            execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path)
            feedback_args = _args_with(args, step49r_no_feedback_manifest=no_feedback_manifest_path)
            feedback_summary = _feedback_summary(_load_json(feedback_manifest_path), feedback_manifest_path, feedback_args)
            polarity_summary, pair_summary = _run_classifiers(out_root, args)
            outcomes = _outcome_rows(selected, _load_json(feedback_manifest_path), pair_summary, args)
        summary, ladder = _make_summary(
            prepare_manifest=prepare_manifest,
            surface=surface,
            gate=gate,
            selected=selected,
            validation_executed=validation_executed,
            execute_summary=execute_summary,
            feedback_summary=feedback_summary,
            polarity_summary=polarity_summary,
            pair_summary=pair_summary,
            outcomes=outcomes,
            args=args,
        )
        _write_final_outputs(summary, ladder, catalog, selected, outcomes, args)
        return 0

    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    prepare_root.mkdir(parents=True, exist_ok=True)
    no_feedback_root.mkdir(parents=True, exist_ok=True)
    feedback_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(_repo(args.contract))
    plan = _load_json(_repo(args.plan))
    rows, setup = _write_prepare_rows(args, contract)
    policies = _write_policy_wrappers(out_root=prepare_root, packet_ids=[_packet_id(row) for row in rows])
    prepare_manifest: dict[str, Any] = {
        "schema_name": "P30Step49RPrepareSearchManifest",
        "schema_version": "1.0.0",
        "purpose": "Run broadened prepare search for reproduction-relevant selector availability.",
        "intro": INTRO,
        "contract": _rel(_repo(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "policies": policies,
        "claim_boundary": {
            "prepare_search_only_phase": True,
            "no_reproduction_claim": True,
            "no_basin_object": True,
        },
        "runs": [],
    }
    _write_json(prepare_manifest_path, prepare_manifest)
    start = time.time()
    prepare_results = _run_prepare_rows(rows, args, contract, plan, policies, prepare_manifest)
    prepare_manifest["runs"] = sorted(prepare_results, key=lambda item: item["row_id"])
    prepare_manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    prepare_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(prepare_manifest_path, prepare_manifest)
    failed = [row for row in prepare_manifest["runs"] if row.get("status") == "fail"]
    if failed or args.dry_run:
        return int(failed[0].get("returncode") or 1) if failed else 0

    catalog, surface = _prepare_surface(prepare_manifest, args)
    gate = _availability_gate(surface, args)
    selected = _select_panel(catalog, args)
    _write_json(out_root / f"{args.artifact_stem}_selection_catalog.json", {"selected": selected, "selected_count": len(selected), "availability_gate": gate})

    selected_selector_count = sum(1 for row in selected if row.get("selection_role") == "non_resolved_neck_selector_candidate")
    validation_executed = bool(args.force_validation or (gate["passed"] and selected_selector_count >= int(args.min_selected_selector_rows)))
    execute_summary = None
    feedback_summary = None
    polarity_summary = None
    pair_summary = None
    outcomes: list[dict[str, Any]] = []

    if validation_executed:
        source_rows = {str(row["row_id"]): row for row in prepare_manifest.get("runs", [])}
        no_feedback_rows = [_row_from_candidate(item, source_rows, feedback=False) for item in selected]
        feedback_rows = [_row_from_candidate(item, source_rows, feedback=True) for item in selected]
        no_feedback_manifest: dict[str, Any] = {
            "schema_name": "P30Step49RNoFeedbackExecuteManifest",
            "schema_version": "1.0.0",
            "purpose": "Run 49R selected availability panel without split feedback.",
            "intro": INTRO,
            "phase_status": "runs_pending",
            "source_prepare_manifest": _rel(prepare_manifest_path),
            "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
            "policies": policies,
            "runs": [],
        }
        _write_json(no_feedback_manifest_path, no_feedback_manifest)
        no_feedback_args = _args_with(args, out_root=no_feedback_root, artifact_stem="p30_step49r_no_feedback_execute")
        start = time.time()
        no_feedback_results = _run_no_feedback_rows(no_feedback_rows, no_feedback_args, contract, plan, policies, no_feedback_manifest)
        no_feedback_manifest["runs"] = sorted(no_feedback_results, key=lambda item: item["row_id"])
        no_feedback_manifest["phase_status"] = "runs_complete"
        no_feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
        _write_json(no_feedback_manifest_path, no_feedback_manifest)
        execute_summary = _execute_summary(no_feedback_manifest, no_feedback_manifest_path)
        _write_json(no_feedback_root / "p30_step49r_no_feedback_execute_summary.json", execute_summary)
        _write_jsonl(no_feedback_root / "p30_step49r_no_feedback_execute_row_execute_audit.jsonl", execute_summary["row_execute_audit"])

        feedback_policies = dict(policies)
        feedback_policies.update(
            _write_feedback_policy_wrapper(
                out_root=out_root,
                base_policy_path=_repo(args.base_feedback_policy),
                source_policies=policies,
                packet_ids=[str(row["packet_id"]) for row in feedback_rows],
            )
        )
        feedback_manifest: dict[str, Any] = {
            "schema_name": "P30Step49RFeedbackExecuteManifest",
            "schema_version": "1.0.0",
            "purpose": "Run 49R selected availability panel with split feedback.",
            "intro": INTRO,
            "phase_status": "runs_pending",
            "source_prepare_manifest": _rel(prepare_manifest_path),
            "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
            "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
            "policies": feedback_policies,
            "runs": [],
        }
        _write_json(feedback_manifest_path, feedback_manifest)
        feedback_args = _args_with(
            args,
            out_root=feedback_root,
            artifact_stem="p30_step49r_feedback_execute",
            step49r_no_feedback_manifest=no_feedback_manifest_path,
        )
        start = time.time()
        feedback_results = _run_feedback_rows(feedback_rows, feedback_args, contract, plan, feedback_policies, feedback_manifest)
        feedback_manifest["runs"] = sorted(feedback_results, key=lambda item: item["row_id"])
        feedback_manifest["phase_status"] = "runs_complete"
        feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
        _write_json(feedback_manifest_path, feedback_manifest)
        feedback_summary = _feedback_summary(feedback_manifest, feedback_manifest_path, feedback_args)
        _write_json(feedback_root / "p30_step49r_feedback_execute_summary.json", feedback_summary)
        _write_jsonl(feedback_root / "p30_step49r_feedback_execute_row_feedback_audit.jsonl", feedback_summary["row_feedback_audit"])
        failed = [row for row in no_feedback_manifest["runs"] + feedback_manifest["runs"] if row.get("status") == "fail"]
        if failed:
            return int(failed[0].get("returncode") or 1)
        polarity_summary, pair_summary = _run_classifiers(out_root, args)
        outcomes = _outcome_rows(selected, feedback_manifest, pair_summary, args)

    summary, ladder = _make_summary(
        prepare_manifest=prepare_manifest,
        surface=surface,
        gate=gate,
        selected=selected,
        validation_executed=validation_executed,
        execute_summary=execute_summary,
        feedback_summary=feedback_summary,
        polarity_summary=polarity_summary,
        pair_summary=pair_summary,
        outcomes=outcomes,
        args=args,
    )
    _write_final_outputs(summary, ladder, catalog, selected, outcomes, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
