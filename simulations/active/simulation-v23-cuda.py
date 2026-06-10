"""
RC-PDE v16 CUDA: PDE-boundary scaffold with nonlocal/operator/domain hooks.

What v16 iteration-1 is trying to achieve:
  - Keep v15-equivalent default runtime behavior for baseline parity.
  - Introduce explicit v16 scaffold flags: nonlocal/operator/domain modes.
  - Preserve closure-mode ablations (`off|soft|full`) from v15.

Quick run commands (copy/paste):
  # Best full-v16 run (interactive / non-headless)
  python simulations/active/simulation-v16-cuda.py --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50

  # Best full-v16 run (headless, reproducible artifacts)
  python simulations/active/simulation-v16-cuda.py --headless --headless-steps 2000 --nx 1024 --ny 1024 --dx 0.1 --seed 1 --storage-mode disk --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50

  # Telemetry-focused run (JSONL hook stream in outputs/readback-telemetry)
  RC_READBACK_HOOKS=1 python simulations/active/simulation-v16-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50

  # Telemetry + sparse field dump + explicit read-back ablation strength
  RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 RC_READBACK_FIELD_INTERVAL=10 RC_READBACK_BETA_RB=1.0 python simulations/active/simulation-v16-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50

  # Interactive run (VisPy if available)
  python simulations/active/simulation-v16-cuda.py

  # Force matplotlib UI
  python simulations/active/simulation-v16-cuda.py --no-vispy

  # Headless long run with disk snapshots (recommended)
  python simulations/active/simulation-v16-cuda.py --headless --headless-steps 5000 --storage-mode disk --snapshot-interval 50

  # Large grid run
  python simulations/active/simulation-v16-cuda.py --headless --storage-mode disk --snapshot-interval 100 --nx 1024 --ny 1024

  # Core-only run (L0 only; no event/closure identity layer)
  python simulations/active/simulation-v16-cuda.py --headless --closure-mode off --seed 1

  # Core+events run (L0+L1 signal, no L2 closure identities)
  python simulations/active/simulation-v16-cuda.py --headless --closure-mode off --events-control-in-core --seed 1

  # Closure routing (default behavior: closure active)
  python simulations/active/simulation-v16-cuda.py --headless --closure-mode soft --seed 1

  # Closure softness family
  python simulations/active/simulation-v16-cuda.py --headless --closure-softness 0.8 --spark-softness 0.08 --collapse-softness 0.5

  # Identity budget controls
  python simulations/active/simulation-v16-cuda.py --identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9

  # v16 scaffold flags (iteration-1 parity defaults shown)
  python simulations/active/simulation-v16-cuda.py --nonlocal-mode off --domain-mode fixed --operator-diagnostics

  # Build compiled landscape init field (Cell-4 example)
  python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-nx512
  # Run with compiled landscape init field
  python simulations/active/simulation-v16-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --domain-mode adaptive --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3 --domain-adapt-strength 0.3
  # Agent wrapper (single-request analyze flow)
  bash experiments/scripts/run_landscape_agent_request.sh --mode analyze --input-type spec --input-path configs/landscapes/cell-4.json --nx 512 --ny 512 --dx 0.1 --steps 200 --sim-script simulations/active/simulation-v16-cuda.py --out-root outputs/p15-agent-v16-cell4

Help:
  python simulations/active/simulation-v16-cuda.py --help
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
SCRIPTS_DIR = ROOT_DIR / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import os
import atexit
import json
import hashlib
import math
import argparse
from datetime import datetime, timezone
from collections import Counter, deque
from typing import Any
import torch
import torch.nn.functional as F
# CuPy removed - using pure PyTorch for identity birth selection (torch.randperm)
import numpy as np      # Still needed for some CPU operations
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from configs.blob_config import load_blob_specs
from configs.activity_config import map_activity
from simulations.helpers.readback_hooks import InMemoryHookRecorder, default_telemetry_jsonl_path
from simulations.helpers.field_persistence_metrics import compute_field_persistence_scalars
from simulations.helpers.init_field_loader import load_compiled_init_field
from simulations.helpers.v19_guard_math import nearest_rank_quantile, relative_intervention_severity
from simulations.helpers.v21_spark_threshold_formula import (
    CANONICALIZATION as SPARK_THRESHOLD_FORMULA_CANONICALIZATION,
    DEFAULT_BASE as SPARK_THRESHOLD_BASE_DEFAULT,
    DEFAULT_CLOSURE_SLOPE as SPARK_THRESHOLD_CLOSURE_SLOPE_DEFAULT,
    FORMULA_EXPRESSION as SPARK_THRESHOLD_FORMULA_EXPRESSION,
    POLICY_ID as SPARK_THRESHOLD_FORMULA_POLICY_ID,
    build_policy_payload as build_spark_threshold_policy_payload,
    canonical_hash as canonical_spark_threshold_policy_hash,
    compute_threshold as compute_spark_threshold,
    validate_coefficients as validate_spark_threshold_coefficients,
)
import p22_guardrails as p22_guardrails
import p22_normal_form_witness as p22_nf_witness

SIM_FAMILY = "v22"
SIM_VERSION = "v22"
GUARD_SCHEMA_VERSION = "v19_guard_v1"
SIM_SCRIPT_PATH = Path(__file__).resolve()
SIM_SCRIPT_NAME = SIM_SCRIPT_PATH.name
SIM_SCRIPT_RELATIVE = str(Path("simulations/active") / SIM_SCRIPT_NAME)
SIM_SCRIPT_HASH = hashlib.sha256(SIM_SCRIPT_PATH.read_bytes()).hexdigest()
PARENT_SIM_FAMILY = "v21"
PARENT_SIM_PATH = Path(__file__).with_name("simulation-v21-cuda.py")
PARENT_SIM_SHA256 = "5437186c624eecaebb5770b1c5ff49c7519b15814475bab2ab25480746201a84"
EXPLORE_LANE_NOTE = "v22_explore_only_normal_form_witness_fork"
SPARK_SEMANTICS = "proxy_instability"
SPLIT_SEMANTICS = "none"
SHADOW_SPLIT_SEMANTICS = "p21e_shadow_partition_carryforward_non_gating"
WITNESS_SURFACE = "none"
WITNESS_KIND = "phase0_lineage_freeze_no_normal_form_fit"
WITNESS_NON_PROMOTION = True
TOPOLOGY_WITNESS_POLICY_ID = "p21e_i11_split_topology_witness_policy_v1"
SHADOW_PARTITION_POLICY_ID = "p21e_i17_shadow_semantic_partition_policy_v1"
NORMAL_FORM_WITNESS_POLICY_ID = "p22_phase0_normal_form_witness_disabled_v1"
NORMAL_FORM_WITNESS_ACTIVE_POLICY_ID_DEFAULT = "p22_normal_form_witness_policy_v1"
NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE_POLICY_ID_DEFAULT = "p22_authoritative_fitting_surface_lock_v1"
NORMAL_FORM_CANDIDATE_POLICY_ID_DEFAULT = "p22_normal_form_candidate_detection_policy_v1"
NORMAL_FORM_QUARTIC_FIT_POLICY_ID_DEFAULT = "p22_normal_form_quartic_fit_policy_v1"
NORMAL_FORM_PERSISTENCE_POLICY_ID_DEFAULT = "p22_normal_form_temporal_persistence_policy_v1"
APPENDIX_C_EVENT_POLICY_ID_DEFAULT = "p22_appendix_c_event_policy_report_only_v1"
APPENDIX_C_EVENT_RUNTIME_ACTION_CAP_DEFAULT = "emit_only"
APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND_DEFAULT = "later_daughter_support_centroids"
APPENDIX_C_ACTION_POLICY_ID_DEFAULT = "p22_appendix_c_action_policy_bifurcation_preview_v1"
APPENDIX_C_ACTION_POLICY_PATH_DEFAULT = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json"
)
APPENDIX_C_INSTRUMENTATION_POLICY_ID_DEFAULT = (
    "p22_appendix_c_instrumentation_policy_split_era_validation_v1"
)
APPENDIX_C_INSTRUMENTATION_POLICY_PATH_DEFAULT = (
    "experiments/policies/v22/appendix_c_instrumentation/"
    "p22_appendix_c_instrumentation_policy_split_era_validation_v1.json"
)
APPENDIX_C_SPLIT_POLICY_ID_DEFAULT = "p22_appendix_c_split_execution_policy_v1"
APPENDIX_C_SPLIT_POLICY_PATH_DEFAULT = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json"
)
APPENDIX_C_SPLIT_MODE_DEFAULT = "split_execution_prepare_only"
APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH_DEFAULT = ""
APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID_DEFAULT = "p22_appendix_c_split_feedback_execution_policy_v1"
APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH_DEFAULT = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json"
)
APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY = "masked_flux_coefficients_v1"
APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR = "scalar_pair_feedback_v1"
APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE = "local_c_polarity_probe_v1"
APPENDIX_C_SPLIT_FEEDBACK_KNOWN_MODES = {
    APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY,
    APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR,
    APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE,
}
APPENDIX_C_EVENT_V2B_MULTISCALE_SIGMA = 0.80
APPENDIX_C_EVENT_V2B_CANDIDATE_FRACTION_MIN = 0.019
APPENDIX_C_EVENT_V2B_FIT_OK_FRACTION_MIN = 0.019
APPENDIX_C_EVENT_V2B_MU_POSITIVE_FRACTION_MIN = 0.99
APPENDIX_C_EVENT_S032_SAMPLE_EVERY_N_STEPS = 20
SPARK_PROXY_DIRECT_FORCE_SCALE = float(
    os.environ.get("RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE", "0.05")
)
SPARK_PROXY_DIRECT_FORCE_MODE = "explicit_same_step_potential_shift"

# Section-1/Step-1 lock: hard radial J guard is authoritative in v19.
# Rational saturation path is implementation-ready but remains schema-incompatible
# with v19_guard_v1 unless a future schema/policy bump explicitly enables it.
J_GUARD_MODE = str(os.environ.get("RC_V19_J_GUARD_MODE", "hard_radial")).strip().lower()
if J_GUARD_MODE not in {"hard_radial", "rational_saturation_p2"}:
    raise ValueError("RC_V19_J_GUARD_MODE must be one of: hard_radial, rational_saturation_p2")
J_GUARD_RADIUS_MAX = max(
    float(os.environ.get("RC_V19_J_GUARD_RADIUS_MAX", f"{math.sqrt(2.0) * 10.0:.16g}")),
    1e-9,
)
J_GUARD_RATIONAL_P = max(
    1.0,
    float(os.environ.get("RC_V19_J_GUARD_RATIONAL_P", "2.0")),
)
J_GUARD_RADIUS_EPS = max(
    1e-18,
    float(os.environ.get("RC_V19_J_GUARD_RADIUS_EPS", "1e-12")),
)
J_GUARD_AGGREGATION_POLICY_ID = "v19_j_guard_agg_v1_step_mean_and_step_p95"
# Section-1/Step-3 lock: adaptive radial velocity guard replaces axis clip.
V_GUARD_MODE = "adaptive_radial_p95"
V_GUARD_REF_QUANTILE = min(
    0.999,
    max(0.50, float(os.environ.get("RC_V19_V_GUARD_REF_QUANTILE", "0.95"))),
)
V_GUARD_REF_MULTIPLIER = max(
    1.0,
    float(os.environ.get("RC_V19_V_GUARD_REF_MULTIPLIER", "1.25")),
)
V_GUARD_RADIUS_MIN = max(
    1e-9,
    float(os.environ.get("RC_V19_V_GUARD_RADIUS_MIN", "1e-6")),
)
V_GUARD_QUANTILE_METHOD = "nearest_rank_kthvalue"
V_GUARD_REFERENCE_STAT = f"p{int(round(V_GUARD_REF_QUANTILE * 100.0))}(|v|)"
V_GUARD_STAGE = "post_phi_gradient_pre_J_transport"
V_GUARD_CLAIM_GATE_ENABLED = False
V_GUARD_CLAIM_GATE_POLICY_ID = "v21_v_guard_claim_gate_disabled_explore_v1"
V_GUARD_AGGREGATION_POLICY_ID = "v19_v_guard_agg_v1_step_mean_and_step_p95"
C_EMERGENCY_FALLBACK_POLICY_ID = "v19_c_emergency_fallback_v1_nonfinite_nan_to_num"
HOMEOSTAT_SAT_SEVERITY_POLICY_ID = "v19_homeostat_sat_severity_v1_step_saturation_fraction"
DOMAIN_SCALE_CAP_SEVERITY_POLICY_ID = "v19_domain_scale_cap_severity_v1_step_cap_hit"
I_CAP_SEVERITY_POLICY_ID = "v19_identity_cap_severity_v1_scale_complement"
I_BIRTH_GATE_PRESSURE_POLICY_ID = "v19_identity_birth_gate_pressure_v1_mass_factor_complement"
COHERENCE_PROJECTION_OBSERVABILITY_POLICY_ID = "v21_coherence_projection_observability_v1"

LINEAGE_DECLARATION = {
    "schema_id": "v22_lineage_declaration_v1",
    "sim_family": SIM_FAMILY,
    "sim_version": SIM_VERSION,
    "guard_schema_version": GUARD_SCHEMA_VERSION,
    "parent_sim_family": PARENT_SIM_FAMILY,
    "parent_sim_path": str(PARENT_SIM_PATH),
    "parent_sim_sha256": PARENT_SIM_SHA256,
    "semantic_state": "explore_only_normal_form_witness_fork",
    "lineage_rationale": "Appendix-C witness machinery bridge over validated P21E I14-I18 carry-forward baseline",
    "explore_lane_note": EXPLORE_LANE_NOTE,
    "spark_semantics": SPARK_SEMANTICS,
    "split_semantics": SPLIT_SEMANTICS,
    "shadow_split_semantics": SHADOW_SPLIT_SEMANTICS,
    "witness_surface": WITNESS_SURFACE,
    "witness_kind": WITNESS_KIND,
    "witness_non_promotion": bool(WITNESS_NON_PROMOTION),
    "topology_witness_policy_id": TOPOLOGY_WITNESS_POLICY_ID,
    "shadow_partition_policy_id": SHADOW_PARTITION_POLICY_ID,
    "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
    "semantic_deltas": [
        "v22_identity_distinct_from_v21",
        "v21_carryforward_topology_shadow_baseline",
        "explicit_spark_proxy_semantics",
        "appendix_c_witness_surface_not_enabled_phase0",
    ],
}


def _resolve_animation_outputs() -> tuple[Path, Path]:
    cli_video_out = ""
    if "ARGS" in globals():
        cli_video_out = str(getattr(ARGS, "video_out", "") or "").strip()
    env_video_out = os.environ.get("RC_ANIMATION_OUTPUT_PATH", "").strip()
    raw_path = cli_video_out or env_video_out or "simulation_output.mp4"
    mp4_path = Path(raw_path)
    if mp4_path.suffix.lower() != ".mp4":
        mp4_path = mp4_path.with_suffix(".mp4")
    gif_path = mp4_path.with_suffix(".gif")
    return mp4_path, gif_path


def _save_animation_atomic(anim: FuncAnimation, *, fps: int) -> None:
    output_file, output_gif = _resolve_animation_outputs()
    output_file.parent.mkdir(parents=True, exist_ok=True)
    strict_mp4 = bool(str(getattr(ARGS, "video_out", "") or "").strip())

    tmp_mp4 = output_file.with_name(f"{output_file.stem}.tmp{output_file.suffix}")
    try:
        if tmp_mp4.exists():
            tmp_mp4.unlink()
    except OSError:
        pass

    try:
        anim.save(str(tmp_mp4), writer="ffmpeg", fps=fps)
        os.replace(tmp_mp4, output_file)
        print(f"✓ Animation saved: {output_file}")
        return
    except Exception as exc:
        try:
            if tmp_mp4.exists():
                tmp_mp4.unlink()
        except OSError:
            pass
        if strict_mp4:
            raise RuntimeError(f"Failed to save MP4 to requested --video-out path: {output_file}") from exc
        print(f"FFmpeg not available ({exc}), saving as GIF...")

    tmp_gif = output_gif.with_name(f"{output_gif.stem}.tmp{output_gif.suffix}")
    try:
        if tmp_gif.exists():
            tmp_gif.unlink()
    except OSError:
        pass
    anim.save(str(tmp_gif), writer="pillow", fps=fps)
    os.replace(tmp_gif, output_gif)
    print(f"✓ Animation saved: {output_gif}")


# CUDA-preferred runtime with CPU fallback
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
SIM_DEVICE_CLASS = str(device.type)
print(f"Using device: {device}")
if torch.cuda.is_available():
    print(f"GPU: {torch.cuda.get_device_name(0)}")

def _parse_args():
    parser = argparse.ArgumentParser(
        description="RC-PDE v19 CUDA simulation",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python simulations/active/simulation-v19-cuda.py\n"
            "  python simulations/active/simulation-v19-cuda.py --no-vispy\n"
            "  python simulations/active/simulation-v19-cuda.py --headless --closure-mode off --seed 1\n"
            "  python simulations/active/simulation-v19-cuda.py --headless --closure-mode off --events-control-in-core --seed 1\n"
            "  python simulations/active/simulation-v19-cuda.py --headless --storage-mode disk --snapshot-interval 50\n"
            "  python simulations/active/simulation-v19-cuda.py --headless --storage-mode disk --snapshot-interval 100 --nx 1024 --ny 1024\n"
            "  python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-nx512\n"
            "  python simulations/active/simulation-v19-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --homeostat-mode off --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --init-flux-hints off\n"
            "  RC_READBACK_HOOKS=1 python simulations/active/simulation-v19-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50 --homeostat-mode off\n"
            "  RC_READBACK_HOOKS=1 RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=4 RC_READBACK_FIELD_INTERVAL=10 RC_READBACK_BETA_RB=1.0 python simulations/active/simulation-v19-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50 --homeostat-mode off\n"
        ),
    )

    # Core grid / discretization
    parser.add_argument("--nx", type=int, default=512, help="Grid size in x")
    parser.add_argument("--ny", type=int, default=512, help="Grid size in y")
    parser.add_argument("--dx", type=float, default=0.1, help="Grid spacing (dx=dy)")
    parser.add_argument(
        "--init-mode",
        choices=["auto", "blob", "field"],
        default="auto",
        help="Initialization source: blob (legacy), field (compiled), auto (field if --init-field provided else blob)",
    )
    parser.add_argument("--init-field", type=str, default=None, help="Path to compiled init-field .npz artifact")
    parser.add_argument("--init-field-key", type=str, default="C0", help="Field key in --init-field artifact")
    parser.add_argument(
        "--init-flux-hints",
        choices=["off", "on"],
        default="off",
        help="Whether to load optional J0_hint_x/J0_hint_y channels from --init-field artifact",
    )

    # Runtime modes
    parser.add_argument("--headless", action="store_true", help="Run without live UI")
    parser.add_argument("--headless-steps", type=int, default=2000, help="Steps for headless mode")
    parser.add_argument("--render-interval", type=int, default=10, help="Render every N frames")

    # VisPy / Matplotlib
    vispy_group = parser.add_mutually_exclusive_group()
    vispy_group.add_argument("--use-vispy", action="store_true", help="Force VisPy viewer")
    vispy_group.add_argument("--no-vispy", action="store_true", help="Disable VisPy (use matplotlib)")

    # Snapshotting
    parser.add_argument("--snapshot-interval", type=int, default=10, help="Store snapshots every N steps")
    parser.add_argument("--downsample", type=int, default=0, help="Downsample factor (0/1 = none)")
    parser.add_argument("--storage-mode", choices=["memory", "disk"], default="memory", help="Snapshot storage mode")
    parser.add_argument("--snapshot-dir", type=str, default="./snapshots", help="Snapshot directory (disk mode)")
    parser.add_argument("--max-snapshots-memory", type=int, default=500, help="Warn after this many snapshots in memory")

    # Animation export
    parser.add_argument("--fps", type=int, default=10, help="Export FPS for offline animation")
    parser.add_argument("--animate-interval", type=int, default=100, help="Animation frame interval (ms)")
    parser.add_argument("--two-pass", action="store_true", help="Two-pass global sqrt_g scaling for streaming animation")
    parser.add_argument("--video-out", type=str, default="", help="Optional MP4 output path for headless animation export.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--identity-cap-fraction", type=float, default=0.25, help="Identity mass cap as fraction of initial structured coherence mass")
    parser.add_argument("--coherence-bg-floor", type=float, default=0.02, help="Background coherence floor for structured mass estimate")
    parser.add_argument("--identity-birth-gate-fraction", type=float, default=0.9, help="Birth gate threshold as fraction of identity mass cap")
    parser.add_argument("--closure-mode", choices=["off", "soft", "full"], default="soft", help="v16 routing mode: off=L0 core-only (no events/closure identities), soft/full=closure active")
    parser.add_argument("--events-control-in-core", action="store_true", help="Ablation helper: allow L1 spark control signal in closure-mode=off (L0+L1, no L2)")
    parser.add_argument("--closure-softness", type=float, default=0.6, help="Blend from hard RC-III gates (0) to smoother field-driven closures (1)")
    parser.add_argument("--spark-softness", type=float, default=0.08, help="Soft spark transition width for continuous spark intensity")
    parser.add_argument(
        "--spark-threshold-base",
        type=float,
        default=SPARK_THRESHOLD_BASE_DEFAULT,
        help="Section-3A affine spark threshold base coefficient.",
    )
    parser.add_argument(
        "--spark-threshold-closure-slope",
        type=float,
        default=SPARK_THRESHOLD_CLOSURE_SLOPE_DEFAULT,
        help="Section-3A affine spark threshold closure-softness slope coefficient.",
    )
    parser.add_argument("--collapse-softness", type=float, default=0.5, help="Soft collapse damping strength near id_min_mass")
    parser.add_argument("--nonlocal-mode", choices=["off", "on"], default="off", help="v16 scaffold: enable nonlocal PDE path")
    parser.add_argument("--nonlocal-strength", type=float, default=0.05, help="v16 scaffold: nonlocal contribution strength")
    parser.add_argument("--nonlocal-kernel-passes", type=int, default=3, help="v16 scaffold: smoothing passes used by nonlocal proxy")
    parser.add_argument("--operator-diagnostics", action="store_true", help="v16 scaffold: emit operator diagnostics metadata fields")
    parser.add_argument("--operator-diagnostics-interval", type=int, default=10, help="v16 scaffold: interval for operator diagnostics collection")
    parser.add_argument("--domain-mode", choices=["fixed", "adaptive"], default="fixed", help="v16 scaffold: fixed domain or adaptive proxy mode")
    parser.add_argument("--domain-adapt-strength", type=float, default=0.0, help="v16 scaffold: adaptive-domain proxy strength (0 keeps fixed behavior)")
    parser.add_argument("--domain-adapt-interval", type=int, default=50, help="v16 scaffold: adaptive-domain proxy update interval")
    parser.add_argument(
        "--homeostat-mode",
        choices=["off", "domain", "balanced", "domain_plus_balanced"],
        default="off",
        help="Paper-17 homeostasis scaffold mode (Iteration 1: parsing/metadata only).",
    )
    parser.add_argument(
        "--homeostat-target",
        choices=["A_active", "Rg", "core_mass_frac"],
        default="A_active",
        help="Paper-17 scaffold target selector.",
    )
    parser.add_argument(
        "--homeostat-setpoint",
        choices=["init", "EMA", "VALUE"],
        default="init",
        help="Paper-17 scaffold setpoint policy selector.",
    )
    parser.add_argument("--homeostat-gain", type=float, default=0.0, help="Paper-17 scaffold gain.")
    parser.add_argument("--homeostat-cap", type=float, default=0.0, help="Paper-17 scaffold cap.")
    parser.add_argument(
        "--homeostat-ema-gamma",
        type=float,
        default=0.05,
        help="Paper-17 scaffold EMA gamma for setpoint tracking.",
    )
    parser.add_argument(
        "--homeostat-source-shape",
        choices=["mask_high", "gradC_band"],
        default="mask_high",
        help="Balanced-only scaffold source shape.",
    )
    parser.add_argument(
        "--homeostat-source-cap",
        type=float,
        default=0.0,
        help="Balanced-only scaffold source cap.",
    )
    parser.add_argument(
        "--homeostat-source-balance",
        choices=["global", "local"],
        default="global",
        help="Balanced-only scaffold source balancing policy.",
    )
    parser.add_argument("--activity", type=float, default=None, help="Single slider in [0, 1] that overrides closure/budget knobs (for quick regime search)")
    parser.add_argument("--metric-blend", type=float, default=None, help="Override metric update blend; defaults to simulator constant when unset")
    parser.add_argument("--detk-min", type=float, default=1e-6, help="Minimum determinant floor used for K regularization")
    parser.add_argument(
        "--detk-reg-mode",
        choices=["abs_clamp", "pos_floor", "spd_shift"],
        default="abs_clamp",
        help="K determinant regularization mode: abs clamp (legacy), positive floor, or SPD eigenvalue shift",
    )
    parser.add_argument("--eig-min", type=float, default=1e-6, help="Minimum eigenvalue target used by --detk-reg-mode spd_shift")
    parser.add_argument("--eig-shift-max", type=float, default=None, help="Optional cap on per-pixel SPD shift (None = uncapped)")
    parser.add_argument("--k-iso-eps", type=float, default=0.0, help="Global isotropic lift added to K diagonal before determinant regularization")
    parser.add_argument(
        "--v-guard-claim-gate-enabled",
        action="store_true",
        help=(
            "Enable explicit Paper-25 v-guard claim-gate metadata for claim-envelope runs. "
            "Default off; does not change v-guard mechanics or PDE evolution."
        ),
    )
    parser.add_argument(
        "--v-guard-claim-gate-policy-id",
        type=str,
        default="p25_v_guard_claim_gate_explicit_optin_v1",
        help="Policy id emitted when --v-guard-claim-gate-enabled is set.",
    )
    parser.add_argument(
        "--normal-form-witness-enabled",
        action="store_true",
        help="Enable additive-only diagnostic normal-form witness extraction (no gating/promotion effects).",
    )
    parser.add_argument(
        "--normal-form-authoritative-fitting-surface",
        choices=["smoothed_C", "phi"],
        default="smoothed_C",
        help="Authoritative fitting surface for diagnostic normal-form witness.",
    )
    parser.add_argument(
        "--normal-form-comparison-surface",
        choices=["none", "smoothed_C", "phi"],
        default="phi",
        help="Optional comparison-only fitting surface for disagreement diagnostics.",
    )
    parser.add_argument(
        "--normal-form-witness-smoothing-sigma",
        type=float,
        default=1.1,
        help="Gaussian smoothing sigma used when a witness surface is smoothed_C.",
    )
    parser.add_argument(
        "--normal-form-witness-every-n-steps",
        type=int,
        default=10,
        help="Sampling cadence for witness extraction (step 1 is always sampled when enabled).",
    )
    parser.add_argument(
        "--normal-form-witness-policy-id",
        type=str,
        default=NORMAL_FORM_WITNESS_ACTIVE_POLICY_ID_DEFAULT,
        help="Policy id emitted for diagnostic normal-form witness extraction.",
    )
    parser.add_argument(
        "--normal-form-authoritative-fitting-surface-policy-id",
        type=str,
        default=NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE_POLICY_ID_DEFAULT,
        help="Policy id for authoritative fitting-surface lock semantics.",
    )
    parser.add_argument(
        "--normal-form-candidate-policy-id",
        type=str,
        default=NORMAL_FORM_CANDIDATE_POLICY_ID_DEFAULT,
        help="Policy id for candidate detection witness settings.",
    )
    parser.add_argument(
        "--normal-form-quartic-fit-policy-id",
        type=str,
        default=NORMAL_FORM_QUARTIC_FIT_POLICY_ID_DEFAULT,
        help="Policy id for local quartic fit witness settings.",
    )
    parser.add_argument(
        "--normal-form-persistence-policy-id",
        type=str,
        default=NORMAL_FORM_PERSISTENCE_POLICY_ID_DEFAULT,
        help="Policy id for temporal persistence witness settings.",
    )
    parser.add_argument(
        "--appendix-c-event-enabled",
        action="store_true",
        help="Enable report-only Appendix-C semantic-event emission (no state mutation, no split execution).",
    )
    parser.add_argument(
        "--appendix-c-event-policy-id",
        type=str,
        default=APPENDIX_C_EVENT_POLICY_ID_DEFAULT,
        help="Policy id emitted for Appendix-C semantic-event admissibility and emission.",
    )
    parser.add_argument(
        "--appendix-c-event-runtime-action-cap",
        choices=["none", "emit_only"],
        default=APPENDIX_C_EVENT_RUNTIME_ACTION_CAP_DEFAULT,
        help="Current-stage runtime action cap for Appendix-C event layer.",
    )
    parser.add_argument(
        "--appendix-c-event-primary-daughter-target-kind",
        type=str,
        default=APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND_DEFAULT,
        help="Primary daughter-target semantics tag emitted by Appendix-C event layer.",
    )
    parser.add_argument(
        "--appendix-c-event-regime-label",
        choices=[
            "unknown",
            "routeb_legible_split_support",
            "interface_replacement_split_adjacent",
            "blocked_split_adjacent",
            "negative_control",
        ],
        default="unknown",
        help=(
            "Optional regime label for pilot admissibility checks; "
            "unknown keeps regime-exclusion gate fail-closed at semantic_event level."
        ),
    )
    parser.add_argument(
        "--appendix-c-action-enabled",
        action="store_true",
        help="Enable bounded Appendix-F action-layer emission (preview-only, additive, mechanically neutral).",
    )
    parser.add_argument(
        "--appendix-c-action-policy-id",
        type=str,
        default=APPENDIX_C_ACTION_POLICY_ID_DEFAULT,
        help="Policy id emitted for Appendix-F bounded action-layer gating.",
    )
    parser.add_argument(
        "--appendix-c-action-policy-path",
        type=str,
        default=APPENDIX_C_ACTION_POLICY_PATH_DEFAULT,
        help="Path to Appendix-F action-policy artifact used for runtime gate contract.",
    )
    parser.add_argument(
        "--appendix-c-action-packet-id",
        type=str,
        default="",
        help="Optional packet id for packet-level action admissibility checks against allowed_packet_ids.",
    )
    parser.add_argument(
        "--appendix-c-instrumentation-enabled",
        action="store_true",
        help="Enable Appendix-H split-era instrumentation validation layer (additive, non-overriding).",
    )
    parser.add_argument(
        "--appendix-c-instrumentation-policy-id",
        type=str,
        default=APPENDIX_C_INSTRUMENTATION_POLICY_ID_DEFAULT,
        help="Policy id emitted for Appendix-H instrumentation validation.",
    )
    parser.add_argument(
        "--appendix-c-instrumentation-policy-path",
        type=str,
        default=APPENDIX_C_INSTRUMENTATION_POLICY_PATH_DEFAULT,
        help="Path to Appendix-H instrumentation policy artifact used for runtime validation contract.",
    )
    parser.add_argument(
        "--appendix-c-instrumentation-validation-path",
        choices=["authoritative_acceptance", "comparator_probe"],
        default="authoritative_acceptance",
        help="Appendix-H validation path selector for authoritative acceptance vs comparator/probe.",
    )
    parser.add_argument(
        "--appendix-c-split-enabled",
        action="store_true",
        help="Enable Appendix-I split-execution layer wiring (I2 prepare-only by default, additive and non-overriding).",
    )
    parser.add_argument(
        "--appendix-c-split-policy-id",
        type=str,
        default=APPENDIX_C_SPLIT_POLICY_ID_DEFAULT,
        help="Policy id emitted for Appendix-I split execution gating.",
    )
    parser.add_argument(
        "--appendix-c-split-policy-path",
        type=str,
        default=APPENDIX_C_SPLIT_POLICY_PATH_DEFAULT,
        help="Path to Appendix-I split execution policy artifact used for runtime contract checks.",
    )
    parser.add_argument(
        "--appendix-c-split-mode",
        choices=["split_execution_prepare_only", "execute_split"],
        default=APPENDIX_C_SPLIT_MODE_DEFAULT,
        help=(
            "Split runtime mode. execute_split is permitted only when split policy/two-phase checks pass, "
            "including expected prepare-hash match when required."
        ),
    )
    parser.add_argument(
        "--appendix-c-split-expected-prepare-hash",
        type=str,
        default=APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH_DEFAULT,
        help=(
            "Expected prepare hash for execute_split two-phase matching. "
            "Required when split policy enforces execute_requires_prepare_hash_match."
        ),
    )
    parser.add_argument(
        "--appendix-c-split-packet-id",
        type=str,
        default="",
        help="Optional split packet id override; defaults to --appendix-c-action-packet-id when unset.",
    )
    parser.add_argument(
        "--appendix-c-split-feedback-enabled",
        action="store_true",
        help=(
            "Enable Appendix-J split-feedback runtime layer field wiring. "
            "J2 is additive-only; no core evolution coupling is introduced here."
        ),
    )
    parser.add_argument(
        "--appendix-c-split-feedback-policy-id",
        type=str,
        default=APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID_DEFAULT,
        help="Policy id emitted for Appendix-J split-feedback layer.",
    )
    parser.add_argument(
        "--appendix-c-split-feedback-policy-path",
        type=str,
        default=APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH_DEFAULT,
        help="Path to Appendix-J split-feedback policy artifact used for J2 wiring contract checks.",
    )

    return parser.parse_args()


ARGS = _parse_args()

if ARGS.seed is not None:
    np.random.seed(ARGS.seed)
    torch.manual_seed(ARGS.seed)

if ARGS.identity_cap_fraction <= 0.0:
    raise ValueError("--identity-cap-fraction must be > 0")
if not (0.0 < ARGS.identity_birth_gate_fraction <= 1.0):
    raise ValueError("--identity-birth-gate-fraction must be in (0, 1]")
if ARGS.coherence_bg_floor < 0.0:
    raise ValueError("--coherence-bg-floor must be >= 0")
if not (0.0 <= ARGS.closure_softness <= 1.0):
    raise ValueError("--closure-softness must be in [0, 1]")
if ARGS.spark_softness <= 0.0:
    raise ValueError("--spark-softness must be > 0")
validate_spark_threshold_coefficients(
    base=float(ARGS.spark_threshold_base),
    closure_slope=float(ARGS.spark_threshold_closure_slope),
)
if not (0.0 <= ARGS.collapse_softness <= 1.0):
    raise ValueError("--collapse-softness must be in [0, 1]")
if ARGS.nonlocal_strength < 0.0:
    raise ValueError("--nonlocal-strength must be >= 0")
if ARGS.nonlocal_kernel_passes < 1:
    raise ValueError("--nonlocal-kernel-passes must be >= 1")
if ARGS.operator_diagnostics_interval < 1:
    raise ValueError("--operator-diagnostics-interval must be >= 1")
if ARGS.domain_adapt_strength < 0.0:
    raise ValueError("--domain-adapt-strength must be >= 0")
if ARGS.domain_adapt_interval < 1:
    raise ValueError("--domain-adapt-interval must be >= 1")
if ARGS.homeostat_gain < 0.0:
    raise ValueError("--homeostat-gain must be >= 0")
if ARGS.homeostat_cap < 0.0:
    raise ValueError("--homeostat-cap must be >= 0")
if not (0.0 <= ARGS.homeostat_ema_gamma <= 1.0):
    raise ValueError("--homeostat-ema-gamma must be in [0, 1]")
if ARGS.homeostat_source_cap < 0.0:
    raise ValueError("--homeostat-source-cap must be >= 0")
if ARGS.activity is not None and not (0.0 <= ARGS.activity <= 1.0):
    raise ValueError("--activity must be in [0, 1]")
if ARGS.metric_blend is not None and not (0.0 <= ARGS.metric_blend <= 1.0):
    raise ValueError("--metric-blend must be in [0, 1]")
if ARGS.detk_min <= 0.0:
    raise ValueError("--detk-min must be > 0")
if ARGS.eig_min <= 0.0:
    raise ValueError("--eig-min must be > 0")
if ARGS.eig_shift_max is not None and ARGS.eig_shift_max <= 0.0:
    raise ValueError("--eig-shift-max must be > 0 when provided")
if ARGS.k_iso_eps < 0.0:
    raise ValueError("--k-iso-eps must be >= 0")
if ARGS.init_mode == "field" and not ARGS.init_field:
    raise ValueError("--init-mode field requires --init-field")
if ARGS.normal_form_witness_smoothing_sigma < 0.0:
    raise ValueError("--normal-form-witness-smoothing-sigma must be >= 0")
if ARGS.normal_form_witness_every_n_steps < 1:
    raise ValueError("--normal-form-witness-every-n-steps must be >= 1")
if ARGS.v_guard_claim_gate_enabled:
    v_guard_claim_gate_policy_id = str(ARGS.v_guard_claim_gate_policy_id).strip()
    if not v_guard_claim_gate_policy_id:
        raise ValueError("--v-guard-claim-gate-policy-id must be non-empty when claim gate is enabled")
    V_GUARD_CLAIM_GATE_ENABLED = True
    V_GUARD_CLAIM_GATE_POLICY_ID = v_guard_claim_gate_policy_id

if ARGS.activity is not None:
    mapped = map_activity(float(ARGS.activity))
    ARGS.identity_cap_fraction = mapped["identity_cap_fraction"]
    ARGS.identity_birth_gate_fraction = mapped["identity_birth_gate_fraction"]
    ARGS.closure_softness = mapped["closure_softness"]
    ARGS.spark_softness = mapped["spark_softness"]
    ARGS.collapse_softness = mapped["collapse_softness"]


NORMAL_FORM_WITNESS_ENABLED = bool(ARGS.normal_form_witness_enabled)
NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE = (
    str(ARGS.normal_form_authoritative_fitting_surface).strip() if NORMAL_FORM_WITNESS_ENABLED else "none"
)
NORMAL_FORM_COMPARISON_SURFACE = (
    str(ARGS.normal_form_comparison_surface).strip() if NORMAL_FORM_WITNESS_ENABLED else "none"
)
if NORMAL_FORM_WITNESS_ENABLED and NORMAL_FORM_COMPARISON_SURFACE == NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE:
    raise ValueError("comparison surface must differ from authoritative fitting surface when witness is enabled")

NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME = (
    str(ARGS.normal_form_witness_policy_id).strip()
    if NORMAL_FORM_WITNESS_ENABLED
    else NORMAL_FORM_WITNESS_POLICY_ID
)
NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE_POLICY_ID = str(
    ARGS.normal_form_authoritative_fitting_surface_policy_id
).strip()
NORMAL_FORM_CANDIDATE_POLICY_ID = str(ARGS.normal_form_candidate_policy_id).strip()
NORMAL_FORM_QUARTIC_FIT_POLICY_ID = str(ARGS.normal_form_quartic_fit_policy_id).strip()
NORMAL_FORM_PERSISTENCE_POLICY_ID = str(ARGS.normal_form_persistence_policy_id).strip()
NORMAL_FORM_WITNESS_NON_PROMOTION = True
NORMAL_FORM_WITNESS_SAMPLE_EVERY_N_STEPS = int(ARGS.normal_form_witness_every_n_steps)
NORMAL_FORM_WITNESS_SMOOTHING_SIGMA = float(ARGS.normal_form_witness_smoothing_sigma)
APPENDIX_C_EVENT_ENABLED = bool(ARGS.appendix_c_event_enabled)
APPENDIX_C_EVENT_POLICY_ID = str(ARGS.appendix_c_event_policy_id).strip()
APPENDIX_C_EVENT_RUNTIME_ACTION_CAP = str(ARGS.appendix_c_event_runtime_action_cap).strip()
APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND = str(
    ARGS.appendix_c_event_primary_daughter_target_kind
).strip()
APPENDIX_C_EVENT_REGIME_LABEL = str(ARGS.appendix_c_event_regime_label).strip()
APPENDIX_C_ACTION_ENABLED = bool(ARGS.appendix_c_action_enabled)
APPENDIX_C_ACTION_POLICY_ID = str(ARGS.appendix_c_action_policy_id).strip()
APPENDIX_C_ACTION_POLICY_PATH_RAW = str(ARGS.appendix_c_action_policy_path).strip()
APPENDIX_C_ACTION_PACKET_ID = str(ARGS.appendix_c_action_packet_id).strip()
APPENDIX_C_INSTRUMENTATION_ENABLED = bool(ARGS.appendix_c_instrumentation_enabled)
APPENDIX_C_INSTRUMENTATION_POLICY_ID = str(ARGS.appendix_c_instrumentation_policy_id).strip()
APPENDIX_C_INSTRUMENTATION_POLICY_PATH_RAW = str(ARGS.appendix_c_instrumentation_policy_path).strip()
APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH = str(
    ARGS.appendix_c_instrumentation_validation_path
).strip()
APPENDIX_C_SPLIT_ENABLED = bool(ARGS.appendix_c_split_enabled)
APPENDIX_C_SPLIT_POLICY_ID = str(ARGS.appendix_c_split_policy_id).strip()
APPENDIX_C_SPLIT_POLICY_PATH_RAW = str(ARGS.appendix_c_split_policy_path).strip()
APPENDIX_C_SPLIT_MODE = str(ARGS.appendix_c_split_mode).strip()
APPENDIX_C_SPLIT_PACKET_ID_RAW = str(ARGS.appendix_c_split_packet_id).strip()
APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH = str(ARGS.appendix_c_split_expected_prepare_hash).strip()
APPENDIX_C_SPLIT_FEEDBACK_ENABLED = bool(ARGS.appendix_c_split_feedback_enabled)
APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID = str(ARGS.appendix_c_split_feedback_policy_id).strip()
APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH_RAW = str(ARGS.appendix_c_split_feedback_policy_path).strip()


def _load_json_object(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {path}")
    return payload


def _resolve_policy_path(raw_path: str) -> Path:
    candidate = Path(raw_path)
    if not candidate.is_absolute():
        candidate = (ROOT_DIR / candidate).resolve()
    return candidate


APPENDIX_C_ACTION_POLICY_PATH = _resolve_policy_path(APPENDIX_C_ACTION_POLICY_PATH_RAW)
APPENDIX_C_ACTION_POLICY_PAYLOAD: dict[str, Any] = {}
APPENDIX_C_ACTION_POLICY_SHA256 = ""
APPENDIX_C_ACTION_ALLOWED_WITNESS_POLICY_IDS: list[str] = []
APPENDIX_C_ACTION_ALLOWED_EVENT_POLICY_IDS: list[str] = []
APPENDIX_C_ACTION_ALLOWED_PREVIEW_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE: list[str] = []
APPENDIX_C_ACTION_ALLOWED_PACKET_IDS: list[str] = []
APPENDIX_C_ACTION_PROHIBITED_TRANCHES: list[str] = []
APPENDIX_C_ACTION_NEGATIVE_CONTROL_HARD_FAIL = True
APPENDIX_C_ACTION_ALLOWED_RUNTIME_ACTIONS: list[str] = []
APPENDIX_C_ACTION_MAX_RUNTIME_ACTION = "none"
APPENDIX_C_ACTION_PROHIBITED_RUNTIME_ACTIONS: list[str] = []
APPENDIX_C_ACTION_ALLOWED_FAILURE_CODES: list[str] = ["none"]
APPENDIX_C_ACTION_DISALLOWED_CODES_FAIL_CLOSED = True
APPENDIX_C_ACTION_PACKET_REDUCER_POLICY = ""
APPENDIX_C_ACTION_PACKET_MUST_BE_IN_ALLOWED_IDS = False
APPENDIX_C_ACTION_PACKET_LEVEL_PREVIEW_REQUIRED = False
APPENDIX_C_ACTION_PACKET_LEVEL_SEEDABLE_REQUIRED = False
APPENDIX_C_ACTION_MATCHED_BASELINE_REQUIRED = False
APPENDIX_C_ACTION_BASELINE_DIFF_ADDITIVE_ONLY = True
APPENDIX_C_ACTION_POSITIVE_RUNTIME_VALUE = "none"
APPENDIX_C_ACTION_EVENT_ONLY_FALLBACK_ALLOWED = True
APPENDIX_C_ACTION_PREVIEW_ONLY_FALLBACK_PRESERVES_F_SEMANTICS = True
APPENDIX_C_ACTION_PRIMARY_TARGET_KIND = APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND
APPENDIX_C_ACTION_SECONDARY_TARGET_KIND = "local_extrema_supplemental_only"
APPENDIX_C_ACTION_SECONDARY_CANNOT_OVERRIDE_PRIMARY = True
APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED = True
APPENDIX_C_ACTION_BOUNDEDNESS_EXPECTED = True
APPENDIX_C_ACTION_MATCHED_BASELINE_ID = ""
APPENDIX_C_ACTION_REQUIRES_PREVIEW_ADMISSIBILITY = False
APPENDIX_C_ACTION_PREVIEW_GATE_PRECEDES_SEEDABLE = True
APPENDIX_C_ACTION_SEEDABLE_GATE_SELF_REFERENTIAL_FORBIDDEN = True
APPENDIX_C_ACTION_SEEDABLE_GATE_REQUIRES_PREVIEW_ADMISSIBLE = False
APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID = ""
APPENDIX_C_ACTION_SUPPORT_SEED_CUMULATIVE_BOUNDED = False
APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING = True
APPENDIX_C_ACTION_DEBUG_SENTINEL_OUT_OF_BAND = False
APPENDIX_C_ACTION_FAILURE_CODE_STRICT_FOR_AUTHORITATIVE = True

if APPENDIX_C_ACTION_ENABLED:
    if not APPENDIX_C_ACTION_POLICY_ID:
        raise ValueError("--appendix-c-action-policy-id must be non-empty when action layer is enabled")
    if not APPENDIX_C_ACTION_POLICY_PATH_RAW:
        raise ValueError("--appendix-c-action-policy-path must be non-empty when action layer is enabled")
    if not APPENDIX_C_ACTION_POLICY_PATH.exists():
        raise ValueError(f"Action policy file not found: {APPENDIX_C_ACTION_POLICY_PATH}")
    APPENDIX_C_ACTION_POLICY_PAYLOAD = _load_json_object(APPENDIX_C_ACTION_POLICY_PATH)
    payload_policy_id = str(APPENDIX_C_ACTION_POLICY_PAYLOAD.get("policy_id") or "")
    if payload_policy_id != APPENDIX_C_ACTION_POLICY_ID:
        raise ValueError(
            "Action policy id mismatch: "
            f"--appendix-c-action-policy-id={APPENDIX_C_ACTION_POLICY_ID!r} "
            f"but file declares {payload_policy_id!r}"
        )
    contract = APPENDIX_C_ACTION_POLICY_PAYLOAD.get("policy_contract") or {}
    lineage = APPENDIX_C_ACTION_POLICY_PAYLOAD.get("lineage") or {}
    mechanical_neutrality = APPENDIX_C_ACTION_POLICY_PAYLOAD.get("mechanical_neutrality") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    packet_admissibility = contract.get("packet_level_action_admissibility") or {}
    support_seed_budget_contract = contract.get("support_seed_budget_contract") or {}
    admissibility_resolution_contract = contract.get("admissibility_resolution_contract") or {}
    debug_sentinel_contract = contract.get("debug_sentinel_contract") or {}
    baseline_contract = contract.get("baseline_comparison_contract") or {}
    stage_expectation = contract.get("current_stage_expectation") or {}
    boundedness_contract = APPENDIX_C_ACTION_POLICY_PAYLOAD.get("boundedness_contract") or {}
    APPENDIX_C_ACTION_ALLOWED_WITNESS_POLICY_IDS = [
        str(x) for x in (contract.get("allowed_witness_policy_ids") or [])
    ]
    APPENDIX_C_ACTION_ALLOWED_EVENT_POLICY_IDS = [
        str(x) for x in (contract.get("allowed_event_policy_ids") or [])
    ]
    APPENDIX_C_ACTION_ALLOWED_PREVIEW_ACTION_POLICY_IDS = [
        str(x) for x in (contract.get("allowed_preview_action_policy_ids") or [])
    ]
    APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE = [
        str(x) for x in (lineage.get("preview_action_policy_id_lineage") or [])
    ]
    APPENDIX_C_ACTION_ALLOWED_PACKET_IDS = [
        str(x) for x in ((contract.get("admissible_tranche") or {}).get("allowed_packet_ids") or [])
    ]
    APPENDIX_C_ACTION_PROHIBITED_TRANCHES = [str(x) for x in (contract.get("prohibited_tranches") or [])]
    APPENDIX_C_ACTION_NEGATIVE_CONTROL_HARD_FAIL = bool(contract.get("negative_control_hard_fail"))
    APPENDIX_C_ACTION_ALLOWED_RUNTIME_ACTIONS = [
        str(x) for x in (contract.get("allowed_runtime_actions") or [])
    ]
    APPENDIX_C_ACTION_MAX_RUNTIME_ACTION = str(contract.get("max_runtime_action") or "none")
    APPENDIX_C_ACTION_PROHIBITED_RUNTIME_ACTIONS = [
        str(x) for x in (contract.get("prohibited_runtime_actions") or [])
    ]
    APPENDIX_C_ACTION_ALLOWED_FAILURE_CODES = [
        str(x) for x in (failure_uncertainty.get("allowed_codes") or ["none"])
    ]
    APPENDIX_C_ACTION_DISALLOWED_CODES_FAIL_CLOSED = bool(
        failure_uncertainty.get("disallowed_codes_fail_closed")
    )
    APPENDIX_C_ACTION_PACKET_REDUCER_POLICY = str(packet_admissibility.get("packet_reducer_policy") or "")
    APPENDIX_C_ACTION_PACKET_MUST_BE_IN_ALLOWED_IDS = bool(
        packet_admissibility.get("packet_must_be_in_allowed_packet_ids")
    )
    APPENDIX_C_ACTION_PACKET_LEVEL_PREVIEW_REQUIRED = bool(
        packet_admissibility.get("packet_level_preview_required")
    )
    APPENDIX_C_ACTION_PACKET_LEVEL_SEEDABLE_REQUIRED = bool(
        packet_admissibility.get("packet_level_seedable_required")
    )
    APPENDIX_C_ACTION_MATCHED_BASELINE_REQUIRED = bool(
        baseline_contract.get("matched_non_preview_baseline_required")
        or baseline_contract.get("matched_non_seedable_baseline_required")
    )
    APPENDIX_C_ACTION_BASELINE_DIFF_ADDITIVE_ONLY = bool(
        baseline_contract.get("baseline_diff_must_be_additive_action_fields_only")
    )
    APPENDIX_C_ACTION_POSITIVE_RUNTIME_VALUE = str(
        stage_expectation.get("positive_action_runtime_value") or "bifurcation_preview_only"
    )
    APPENDIX_C_ACTION_EVENT_ONLY_FALLBACK_ALLOWED = bool(
        stage_expectation.get("event_only_fallback_allowed")
        or stage_expectation.get("preview_only_fallback_allowed")
    )
    APPENDIX_C_ACTION_PREVIEW_ONLY_FALLBACK_PRESERVES_F_SEMANTICS = bool(
        stage_expectation.get("preview_only_fallback_preserves_appendix_f_semantics")
    )
    APPENDIX_C_ACTION_PRIMARY_TARGET_KIND = str(
        contract.get("primary_daughter_target_kind") or APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND
    )
    APPENDIX_C_ACTION_SECONDARY_TARGET_KIND = str(
        contract.get("secondary_target_kind") or "local_extrema_supplemental_only"
    )
    APPENDIX_C_ACTION_SECONDARY_CANNOT_OVERRIDE_PRIMARY = bool(
        contract.get("secondary_cannot_override_primary")
    )
    has_mechanical_neutrality_keys = any(
        key in mechanical_neutrality
        for key in ("pde_evolution_mutation_allowed", "support_mutation_allowed", "preview_fields_additive_only")
    )
    if has_mechanical_neutrality_keys:
        APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED = bool(
            (not bool(mechanical_neutrality.get("pde_evolution_mutation_allowed")))
            and (not bool(mechanical_neutrality.get("support_mutation_allowed")))
            and bool(mechanical_neutrality.get("preview_fields_additive_only"))
        )
    else:
        APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED = bool(
            (not bool(boundedness_contract.get("split_transition_mutation_allowed")))
            and bool(boundedness_contract.get("action_fields_additive_only"))
        )
    if len(boundedness_contract) > 0:
        APPENDIX_C_ACTION_BOUNDEDNESS_EXPECTED = bool(
            bool(boundedness_contract.get("support_affecting_action_allowed"))
            and bool(boundedness_contract.get("cumulative_support_affecting_action_policy_bounded"))
            and (not bool(boundedness_contract.get("split_transition_mutation_allowed")))
            and (not bool(boundedness_contract.get("support_severance_allowed")))
            and (not bool(boundedness_contract.get("lineage_state_transition_allowed")))
            and (not bool(boundedness_contract.get("autonomous_daughter_state_allowed")))
            and bool(boundedness_contract.get("action_fields_additive_only"))
        )
    else:
        APPENDIX_C_ACTION_BOUNDEDNESS_EXPECTED = bool(APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED)
    APPENDIX_C_ACTION_REQUIRES_PREVIEW_ADMISSIBILITY = bool(
        contract.get("requires_preview_admissibility_under_preview_lineage")
    )
    APPENDIX_C_ACTION_PREVIEW_GATE_PRECEDES_SEEDABLE = bool(
        admissibility_resolution_contract.get("preview_gate_precedes_seedable", True)
    )
    APPENDIX_C_ACTION_SEEDABLE_GATE_SELF_REFERENTIAL_FORBIDDEN = bool(
        admissibility_resolution_contract.get("seedable_gate_self_referential_forbidden", True)
    )
    APPENDIX_C_ACTION_SEEDABLE_GATE_REQUIRES_PREVIEW_ADMISSIBLE = bool(
        admissibility_resolution_contract.get("seedable_gate_requires_preview_admissible", False)
    )
    APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID = str(
        support_seed_budget_contract.get("budget_policy_id") or ""
    )
    APPENDIX_C_ACTION_SUPPORT_SEED_CUMULATIVE_BOUNDED = bool(
        support_seed_budget_contract.get("cumulative_bounded")
    )
    APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING = bool(
        support_seed_budget_contract.get("require_nonleaking", True)
    )
    APPENDIX_C_ACTION_DEBUG_SENTINEL_OUT_OF_BAND = bool(
        debug_sentinel_contract.get("sentinel_runs_out_of_band_non_authoritative")
    )
    APPENDIX_C_ACTION_FAILURE_CODE_STRICT_FOR_AUTHORITATIVE = bool(
        debug_sentinel_contract.get("failure_code_allowed_set_strict_for_authoritative", True)
    )
    APPENDIX_C_ACTION_MATCHED_BASELINE_ID = str(
        lineage.get("stable_runtime_lineage_policy_id") or APPENDIX_C_ACTION_POLICY_ID
    )
    APPENDIX_C_ACTION_POLICY_SHA256 = hashlib.sha256(
        APPENDIX_C_ACTION_POLICY_PATH.read_bytes()
    ).hexdigest()

APPENDIX_C_INSTRUMENTATION_POLICY_PATH = _resolve_policy_path(
    APPENDIX_C_INSTRUMENTATION_POLICY_PATH_RAW
)
APPENDIX_C_INSTRUMENTATION_POLICY_PAYLOAD: dict[str, Any] = {}
APPENDIX_C_INSTRUMENTATION_POLICY_SHA256 = ""
APPENDIX_C_INSTRUMENTATION_MODE = "split_era_instrumentation_validation"
APPENDIX_C_INSTRUMENTATION_ALLOWED_WITNESS_POLICY_IDS: list[str] = []
APPENDIX_C_INSTRUMENTATION_ALLOWED_EVENT_POLICY_IDS: list[str] = []
APPENDIX_C_INSTRUMENTATION_REQUIRED_PREVIEW_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_INSTRUMENTATION_REQUIRED_SEEDABLE_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND = "sampled_witness_steps_only"
APPENDIX_C_INSTRUMENTATION_REINTERPRETATION_STATUS_ENUM_LOCK: list[str] = [
    "preserved",
    "drifted",
    "replaced",
    "transitional",
]
APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH_ACCEPTANCE: dict[str, bool] = {
    "authoritative_acceptance": True,
    "comparator_probe": False,
}
APPENDIX_C_INSTRUMENTATION_AUTHORITATIVE_PACKET_IDS: list[str] = []
APPENDIX_C_INSTRUMENTATION_COMPARATOR_PACKET_IDS: list[str] = []
APPENDIX_C_INSTRUMENTATION_ALLOWED_FAILURE_CODES: list[str] = ["none"]
APPENDIX_C_INSTRUMENTATION_DISALLOWED_CODES_FAIL_CLOSED = True
APPENDIX_C_INSTRUMENTATION_LEGACY_ONLY_FORBIDDEN = True
APPENDIX_C_INSTRUMENTATION_PROBE_EXCLUDED_BY_RULE = True
APPENDIX_C_INSTRUMENTATION_ROUTE_ALLOWED_VALUES: list[str] = []
APPENDIX_C_INSTRUMENTATION_WINDOW_ALLOWED_VALUES: list[str] = []
APPENDIX_C_INSTRUMENTATION_TOPOLOGY_ALLOWED_VALUES: list[str] = []
APPENDIX_C_INSTRUMENTATION_BLOCKED_ALLOWED_VALUES: list[str] = []
APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED = False
APPENDIX_C_INSTRUMENTATION_REQUIRED_CELLS: list[str] = []
APPENDIX_C_INSTRUMENTATION_DIVERGENCE_CLASSES: list[str] = []

if APPENDIX_C_INSTRUMENTATION_ENABLED:
    if not APPENDIX_C_INSTRUMENTATION_POLICY_ID:
        raise ValueError(
            "--appendix-c-instrumentation-policy-id must be non-empty when instrumentation layer is enabled"
        )
    if not APPENDIX_C_INSTRUMENTATION_POLICY_PATH_RAW:
        raise ValueError(
            "--appendix-c-instrumentation-policy-path must be non-empty when instrumentation layer is enabled"
        )
    if not APPENDIX_C_INSTRUMENTATION_POLICY_PATH.exists():
        raise ValueError(
            f"Instrumentation policy file not found: {APPENDIX_C_INSTRUMENTATION_POLICY_PATH}"
        )
    APPENDIX_C_INSTRUMENTATION_POLICY_PAYLOAD = _load_json_object(
        APPENDIX_C_INSTRUMENTATION_POLICY_PATH
    )
    payload_policy_id = str(APPENDIX_C_INSTRUMENTATION_POLICY_PAYLOAD.get("policy_id") or "")
    if payload_policy_id != APPENDIX_C_INSTRUMENTATION_POLICY_ID:
        raise ValueError(
            "Instrumentation policy id mismatch: "
            f"--appendix-c-instrumentation-policy-id={APPENDIX_C_INSTRUMENTATION_POLICY_ID!r} "
            f"but file declares {payload_policy_id!r}"
        )
    scope = APPENDIX_C_INSTRUMENTATION_POLICY_PAYLOAD.get("scope") or {}
    lineage = APPENDIX_C_INSTRUMENTATION_POLICY_PAYLOAD.get("lineage") or {}
    contract = APPENDIX_C_INSTRUMENTATION_POLICY_PAYLOAD.get("policy_contract") or {}
    validation_paths = contract.get("validation_paths") or {}
    denominator_contract = contract.get("sampled_step_denominator_contract") or {}
    validation_tranche = contract.get("validation_tranche") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    semantic_status_fields = contract.get("semantic_status_fields") or {}
    cross_cell_parity = contract.get("cross_cell_parity") or {}
    divergence_classification_policy = contract.get("divergence_classification_policy") or {}
    non_authoritative_probe_contract = contract.get("non_authoritative_probe_contract") or {}

    APPENDIX_C_INSTRUMENTATION_MODE = str(
        scope.get("instrumentation_mode") or APPENDIX_C_INSTRUMENTATION_MODE
    )
    APPENDIX_C_INSTRUMENTATION_ALLOWED_WITNESS_POLICY_IDS = [
        str(x) for x in (lineage.get("allowed_witness_policy_ids") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_ALLOWED_EVENT_POLICY_IDS = [
        str(x) for x in (lineage.get("allowed_event_policy_ids") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_REQUIRED_PREVIEW_ACTION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_preview_action_policy_ids") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_REQUIRED_SEEDABLE_ACTION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_seedable_action_policy_ids") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH_ACCEPTANCE = {
        str(k): bool((v or {}).get("acceptance_eligible"))
        for k, v in validation_paths.items()
    }
    APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND = str(
        denominator_contract.get("denominator_kind") or APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND
    )
    APPENDIX_C_INSTRUMENTATION_REINTERPRETATION_STATUS_ENUM_LOCK = [
        str(x) for x in (contract.get("reinterpretation_status_enum_lock") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_AUTHORITATIVE_PACKET_IDS = [
        str(x)
        for x in (validation_tranche.get("authoritative_stable_anchor_packet_ids") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_COMPARATOR_PACKET_IDS = [
        str(x) for x in (validation_tranche.get("comparator_control_packet_ids") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_ALLOWED_FAILURE_CODES = [
        str(x) for x in (failure_uncertainty.get("allowed_codes") or ["none"])
    ]
    APPENDIX_C_INSTRUMENTATION_DISALLOWED_CODES_FAIL_CLOSED = bool(
        failure_uncertainty.get("disallowed_codes_fail_closed")
    )
    APPENDIX_C_INSTRUMENTATION_LEGACY_ONLY_FORBIDDEN = bool(
        contract.get("legacy_only_acceptance_forbidden")
    )
    APPENDIX_C_INSTRUMENTATION_PROBE_EXCLUDED_BY_RULE = bool(
        non_authoritative_probe_contract.get("excluded_from_authoritative_acceptance_by_rule")
    )
    APPENDIX_C_INSTRUMENTATION_ROUTE_ALLOWED_VALUES = [
        str(x)
        for x in ((semantic_status_fields.get("route_semantics_status") or {}).get("allowed_values") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_WINDOW_ALLOWED_VALUES = [
        str(x)
        for x in ((semantic_status_fields.get("window_semantics_status") or {}).get("allowed_values") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_TOPOLOGY_ALLOWED_VALUES = [
        str(x)
        for x in ((semantic_status_fields.get("topology_semantics_status") or {}).get("allowed_values") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_BLOCKED_ALLOWED_VALUES = [
        str(x)
        for x in ((semantic_status_fields.get("blocked_semantics_status") or {}).get("allowed_values") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED = bool(
        cross_cell_parity.get("required")
    )
    APPENDIX_C_INSTRUMENTATION_REQUIRED_CELLS = [
        str(x) for x in (cross_cell_parity.get("required_cells") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_DIVERGENCE_CLASSES = [
        str(x) for x in (divergence_classification_policy.get("classes") or [])
    ]
    APPENDIX_C_INSTRUMENTATION_POLICY_SHA256 = hashlib.sha256(
        APPENDIX_C_INSTRUMENTATION_POLICY_PATH.read_bytes()
    ).hexdigest()

APPENDIX_C_SPLIT_POLICY_PATH = _resolve_policy_path(APPENDIX_C_SPLIT_POLICY_PATH_RAW)
APPENDIX_C_SPLIT_POLICY_PAYLOAD: dict[str, Any] = {}
APPENDIX_C_SPLIT_POLICY_SHA256 = ""
APPENDIX_C_SPLIT_ALLOWED_WITNESS_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_ALLOWED_EVENT_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_REQUIRED_SEEDABLE_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_REQUIRED_INSTRUMENTATION_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_LINEAGE_POLICY_SOURCE = "policy_artifacts_only"
APPENDIX_C_SPLIT_LINEAGE_HARDCODED_CONSTANTS_FORBIDDEN = True
APPENDIX_C_SPLIT_EXECUTION_TRANCHE_STABLE_ONLY = True
APPENDIX_C_SPLIT_ALLOWED_PACKET_IDS: list[str] = []
APPENDIX_C_SPLIT_PROHIBITED_TRANCHES: list[str] = []
APPENDIX_C_SPLIT_PACKET_REDUCER_POLICY_ID = ""
APPENDIX_C_SPLIT_PACKET_EXECUTION_ELIGIBILITY_REQUIRED = True
APPENDIX_C_SPLIT_PACKET_MUST_BE_IN_ALLOWED_IDS = True
APPENDIX_C_SPLIT_SAMPLING_CADENCE_POLICY_ID = ""
APPENDIX_C_SPLIT_AUTHORITATIVE_CADENCE_SET: list[int] = []
APPENDIX_C_SPLIT_COMPARATOR_CADENCE_SET: list[int] = []
APPENDIX_C_SPLIT_ESCALATION_ONLY_CADENCE_SET: list[int] = []
APPENDIX_C_SPLIT_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED = True
APPENDIX_C_SPLIT_STATUS_LADDER: list[str] = []
APPENDIX_C_SPLIT_RUNTIME_LADDER: list[str] = []
APPENDIX_C_SPLIT_PREPARE_MODE_REQUIRED = True
APPENDIX_C_SPLIT_EXECUTE_REQUIRES_PREPARE_HASH_MATCH = True
APPENDIX_C_SPLIT_PREPARE_HASH_FIELD = "appendix_c_split_prepare_hash"
APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID_FIELD = "appendix_c_split_prepare_hash_rounding_contract_id"
APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID = "p22_appendix_c_split_prepare_hash_rounding_contract_v1"
APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS: list[str] = []
APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS_CANONICAL: tuple[str, ...] = tuple()
APPENDIX_C_SPLIT_PREPARE_HASH_CANONICAL_KEY_ORDER_REQUIRED = True
APPENDIX_C_SPLIT_PREPARE_HASH_FORBID_CLOCK_RANDOM_DEVICE_ORDER_INPUTS = True
APPENDIX_C_SPLIT_EXECUTE_BLOCK_IF_POLICY_IDS_DIFFER_FROM_PREPARE = True
APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT_REQUIRED = True
APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT = 2
APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE = "partition_parent_support_into_two_daughters"
APPENDIX_C_SPLIT_SUPPORT_PARTITION_ALLOWED_MODES: list[str] = []
APPENDIX_C_SPLIT_SUPPORT_PARTITION_BOUNDEDNESS_REQUIRED = True
APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE = "parent_partitioned"
APPENDIX_C_SPLIT_PARENT_POST_SPLIT_ALLOWED_VALUES: list[str] = []
APPENDIX_C_SPLIT_REVERSIBILITY_MODE = "irreversible"
APPENDIX_C_SPLIT_REVERSIBILITY_ALLOWED_VALUES: list[str] = []
APPENDIX_C_SPLIT_ALLOWED_FAILURE_CODES: list[str] = ["none"]
APPENDIX_C_SPLIT_DISALLOWED_CODES_FAIL_CLOSED = True
APPENDIX_C_SPLIT_ZERO_LEAKAGE_INTERFACE_ZERO = True
APPENDIX_C_SPLIT_ZERO_LEAKAGE_BLOCKED_ZERO = True
APPENDIX_C_SPLIT_ZERO_LEAKAGE_NEGATIVE_ZERO = True
APPENDIX_C_SPLIT_ZERO_LEAKAGE_PROBE_ZERO = True
APPENDIX_C_SPLIT_POST_EXECUTION_SPLIT_AWARE_REQUIRED = True
APPENDIX_C_SPLIT_POST_EXECUTION_LEGACY_BASELINE_ONLY = True
APPENDIX_C_SPLIT_POST_EXECUTION_LEGACY_ONLY_CERT_FORBIDDEN = True
APPENDIX_C_SPLIT_DETERMINISM_MATCHED_DEVICE_REQUIRED = True
APPENDIX_C_SPLIT_DETERMINISM_MATCHED_CADENCE_REQUIRED = True
APPENDIX_C_SPLIT_DETERMINISM_MATCHED_REDUCER_REQUIRED = True
APPENDIX_C_SPLIT_CLASSIFICATION_DETERMINISM_REQUIRED = True
APPENDIX_C_SPLIT_SEMANTIC_PROJECTION_DETERMINISM_REQUIRED = True
APPENDIX_C_SPLIT_CROSS_DEVICE_GEOMETRY_HASH_DIAGNOSTIC_ONLY = True
APPENDIX_C_SPLIT_PER_STEP_BOUNDEDNESS_REQUIRED = True
APPENDIX_C_SPLIT_CUMULATIVE_SUPPORT_BOUNDEDNESS_REQUIRED = True
APPENDIX_C_SPLIT_CUMULATIVE_DAUGHTER_COUNT_BOUNDEDNESS_REQUIRED = True
APPENDIX_C_SPLIT_UNBOUNDED_PROLIFERATION_FORBIDDEN = True
APPENDIX_C_SPLIT_NON_OVERRIDE_LOWER_LAYER_TRUTH_IMMUTABLE = True
APPENDIX_C_SPLIT_PACKET_ID = APPENDIX_C_SPLIT_PACKET_ID_RAW
APPENDIX_C_SPLIT_RUN_ID = ""

if APPENDIX_C_SPLIT_ENABLED:
    if not APPENDIX_C_SPLIT_POLICY_ID:
        raise ValueError("--appendix-c-split-policy-id must be non-empty when split layer is enabled")
    if not APPENDIX_C_SPLIT_POLICY_PATH_RAW:
        raise ValueError("--appendix-c-split-policy-path must be non-empty when split layer is enabled")
    if not APPENDIX_C_SPLIT_POLICY_PATH.exists():
        raise ValueError(f"Split policy file not found: {APPENDIX_C_SPLIT_POLICY_PATH}")
    APPENDIX_C_SPLIT_POLICY_PAYLOAD = _load_json_object(APPENDIX_C_SPLIT_POLICY_PATH)
    payload_policy_id = str(APPENDIX_C_SPLIT_POLICY_PAYLOAD.get("policy_id") or "")
    if payload_policy_id != APPENDIX_C_SPLIT_POLICY_ID:
        raise ValueError(
            "Split policy id mismatch: "
            f"--appendix-c-split-policy-id={APPENDIX_C_SPLIT_POLICY_ID!r} "
            f"but file declares {payload_policy_id!r}"
        )
    lineage = APPENDIX_C_SPLIT_POLICY_PAYLOAD.get("lineage") or {}
    contract = APPENDIX_C_SPLIT_POLICY_PAYLOAD.get("policy_contract") or {}
    non_override = APPENDIX_C_SPLIT_POLICY_PAYLOAD.get("non_override") or {}
    split_packet_reducer_contract = contract.get("split_packet_reducer_contract") or {}
    split_sampling_cadence_contract = contract.get("split_sampling_cadence_contract") or {}
    execution_tranche = contract.get("execution_tranche") or {}
    two_phase_commit_contract = contract.get("two_phase_commit_contract") or {}
    daughter_count_contract = contract.get("daughter_count_contract") or {}
    support_partition_contract = contract.get("support_partition_contract") or {}
    parent_post_split_lifecycle_contract = contract.get("parent_post_split_lifecycle_contract") or {}
    reversibility_contract = contract.get("reversibility_contract") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    zero_leakage_contract = contract.get("zero_leakage_contract") or {}
    post_execution_observer_contract = contract.get("post_execution_observer_contract") or {}
    determinism_scope_contract = contract.get("determinism_scope_contract") or {}
    boundedness_contract = contract.get("boundedness_contract") or {}

    APPENDIX_C_SPLIT_ALLOWED_WITNESS_POLICY_IDS = [
        str(x) for x in (lineage.get("allowed_witness_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_ALLOWED_EVENT_POLICY_IDS = [
        str(x) for x in (lineage.get("allowed_event_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_preview_action_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_REQUIRED_SEEDABLE_ACTION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_seedable_action_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_REQUIRED_INSTRUMENTATION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_instrumentation_policy_ids") or [])
    ]
    lineage_resolution = lineage.get("lineage_resolution") or {}
    APPENDIX_C_SPLIT_LINEAGE_POLICY_SOURCE = str(
        lineage_resolution.get("source") or APPENDIX_C_SPLIT_LINEAGE_POLICY_SOURCE
    )
    APPENDIX_C_SPLIT_LINEAGE_HARDCODED_CONSTANTS_FORBIDDEN = bool(
        lineage_resolution.get("hardcoded_runtime_constants_forbidden")
    )

    APPENDIX_C_SPLIT_EXECUTION_TRANCHE_STABLE_ONLY = bool(
        execution_tranche.get("stable_trusted_anchors_only")
    )
    APPENDIX_C_SPLIT_ALLOWED_PACKET_IDS = [
        str(x) for x in (execution_tranche.get("allowed_packet_ids") or [])
    ]
    APPENDIX_C_SPLIT_PROHIBITED_TRANCHES = [
        str(x) for x in (execution_tranche.get("prohibited_tranches") or [])
    ]

    APPENDIX_C_SPLIT_PACKET_REDUCER_POLICY_ID = str(
        split_packet_reducer_contract.get("policy_id") or ""
    )
    APPENDIX_C_SPLIT_PACKET_EXECUTION_ELIGIBILITY_REQUIRED = bool(
        split_packet_reducer_contract.get("packet_level_execution_eligibility_required")
    )
    APPENDIX_C_SPLIT_PACKET_MUST_BE_IN_ALLOWED_IDS = bool(
        split_packet_reducer_contract.get("packet_must_be_in_allowed_packet_ids")
    )
    APPENDIX_C_SPLIT_SAMPLING_CADENCE_POLICY_ID = str(
        split_sampling_cadence_contract.get("policy_id") or ""
    )
    APPENDIX_C_SPLIT_AUTHORITATIVE_CADENCE_SET = [
        int(x) for x in (split_sampling_cadence_contract.get("authoritative_cadence_set") or [])
    ]
    APPENDIX_C_SPLIT_COMPARATOR_CADENCE_SET = [
        int(x) for x in (split_sampling_cadence_contract.get("comparator_cadence_set") or [])
    ]
    APPENDIX_C_SPLIT_ESCALATION_ONLY_CADENCE_SET = [
        int(x) for x in (split_sampling_cadence_contract.get("escalation_only_cadence_set") or [])
    ]
    APPENDIX_C_SPLIT_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED = bool(
        split_sampling_cadence_contract.get("escalation_only_non_authoritative_unless_reversioned")
    )
    APPENDIX_C_SPLIT_STATUS_LADDER = [str(x) for x in (contract.get("split_status_ladder") or [])]
    APPENDIX_C_SPLIT_RUNTIME_LADDER = [str(x) for x in (contract.get("split_runtime_ladder") or [])]

    APPENDIX_C_SPLIT_PREPARE_MODE_REQUIRED = bool(two_phase_commit_contract.get("prepare_mode_required"))
    APPENDIX_C_SPLIT_EXECUTE_REQUIRES_PREPARE_HASH_MATCH = bool(
        two_phase_commit_contract.get("execute_requires_prepare_hash_match")
    )
    APPENDIX_C_SPLIT_PREPARE_HASH_FIELD = str(
        two_phase_commit_contract.get("prepare_hash_field") or APPENDIX_C_SPLIT_PREPARE_HASH_FIELD
    )
    APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID_FIELD = str(
        two_phase_commit_contract.get("prepare_hash_rounding_contract_id_field")
        or APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID_FIELD
    )
    APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID = str(
        two_phase_commit_contract.get("prepare_hash_rounding_contract_id")
        or APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID
    )
    APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS = [
        str(x) for x in (two_phase_commit_contract.get("prepare_hash_input_keys") or [])
    ]
    APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS_CANONICAL = tuple(APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS)
    APPENDIX_C_SPLIT_PREPARE_HASH_CANONICAL_KEY_ORDER_REQUIRED = bool(
        two_phase_commit_contract.get("canonical_key_order_required")
    )
    APPENDIX_C_SPLIT_PREPARE_HASH_FORBID_CLOCK_RANDOM_DEVICE_ORDER_INPUTS = bool(
        two_phase_commit_contract.get("forbid_clock_random_device_order_inputs")
    )
    APPENDIX_C_SPLIT_EXECUTE_BLOCK_IF_POLICY_IDS_DIFFER_FROM_PREPARE = bool(
        two_phase_commit_contract.get("execute_block_if_policy_ids_differ_from_prepare")
    )
    APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT_REQUIRED = bool(
        daughter_count_contract.get("fixed_daughter_count_required")
    )
    APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT = int(
        daughter_count_contract.get("fixed_daughter_count") or 0
    )
    APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE = str(
        support_partition_contract.get("selected_mode") or APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE
    )
    APPENDIX_C_SPLIT_SUPPORT_PARTITION_ALLOWED_MODES = [
        str(x) for x in (support_partition_contract.get("allowed_modes") or [])
    ]
    APPENDIX_C_SPLIT_SUPPORT_PARTITION_BOUNDEDNESS_REQUIRED = bool(
        support_partition_contract.get("boundedness_accounting_required")
    )
    APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE = str(
        parent_post_split_lifecycle_contract.get("selected_value")
        or APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE
    )
    APPENDIX_C_SPLIT_PARENT_POST_SPLIT_ALLOWED_VALUES = [
        str(x) for x in (parent_post_split_lifecycle_contract.get("allowed_values") or [])
    ]
    APPENDIX_C_SPLIT_REVERSIBILITY_MODE = str(
        reversibility_contract.get("selected_value") or APPENDIX_C_SPLIT_REVERSIBILITY_MODE
    )
    APPENDIX_C_SPLIT_REVERSIBILITY_ALLOWED_VALUES = [
        str(x) for x in (reversibility_contract.get("allowed_values") or [])
    ]
    APPENDIX_C_SPLIT_ALLOWED_FAILURE_CODES = [
        str(x) for x in (failure_uncertainty.get("allowed_codes") or ["none"])
    ]
    APPENDIX_C_SPLIT_DISALLOWED_CODES_FAIL_CLOSED = bool(
        failure_uncertainty.get("disallowed_codes_fail_closed")
    )
    APPENDIX_C_SPLIT_ZERO_LEAKAGE_INTERFACE_ZERO = bool(
        zero_leakage_contract.get("executed_split_count_interface_must_be_zero")
    )
    APPENDIX_C_SPLIT_ZERO_LEAKAGE_BLOCKED_ZERO = bool(
        zero_leakage_contract.get("executed_split_count_blocked_must_be_zero")
    )
    APPENDIX_C_SPLIT_ZERO_LEAKAGE_NEGATIVE_ZERO = bool(
        zero_leakage_contract.get("executed_split_count_negative_must_be_zero")
    )
    APPENDIX_C_SPLIT_ZERO_LEAKAGE_PROBE_ZERO = bool(
        zero_leakage_contract.get("executed_split_count_probe_must_be_zero")
    )
    APPENDIX_C_SPLIT_POST_EXECUTION_SPLIT_AWARE_REQUIRED = bool(
        post_execution_observer_contract.get("split_aware_observers_required")
    )
    APPENDIX_C_SPLIT_POST_EXECUTION_LEGACY_BASELINE_ONLY = bool(
        post_execution_observer_contract.get("legacy_observers_baseline_only")
    )
    APPENDIX_C_SPLIT_POST_EXECUTION_LEGACY_ONLY_CERT_FORBIDDEN = bool(
        post_execution_observer_contract.get("legacy_only_execution_certification_forbidden")
    )
    APPENDIX_C_SPLIT_DETERMINISM_MATCHED_DEVICE_REQUIRED = bool(
        determinism_scope_contract.get("authoritative_requires_matched_device_mapping")
    )
    APPENDIX_C_SPLIT_DETERMINISM_MATCHED_CADENCE_REQUIRED = bool(
        determinism_scope_contract.get("authoritative_requires_matched_cadence_policy")
    )
    APPENDIX_C_SPLIT_DETERMINISM_MATCHED_REDUCER_REQUIRED = bool(
        determinism_scope_contract.get("authoritative_requires_matched_reducer_policy")
    )
    APPENDIX_C_SPLIT_CLASSIFICATION_DETERMINISM_REQUIRED = bool(
        determinism_scope_contract.get("classification_determinism_required")
    )
    APPENDIX_C_SPLIT_SEMANTIC_PROJECTION_DETERMINISM_REQUIRED = bool(
        determinism_scope_contract.get("semantic_projection_determinism_required")
    )
    APPENDIX_C_SPLIT_CROSS_DEVICE_GEOMETRY_HASH_DIAGNOSTIC_ONLY = bool(
        determinism_scope_contract.get("cross_device_geometry_hash_diagnostic_only_unless_promoted")
    )
    APPENDIX_C_SPLIT_PER_STEP_BOUNDEDNESS_REQUIRED = bool(
        boundedness_contract.get("per_step_boundedness_required")
    )
    APPENDIX_C_SPLIT_CUMULATIVE_SUPPORT_BOUNDEDNESS_REQUIRED = bool(
        boundedness_contract.get("cumulative_support_budget_boundedness_required")
    )
    APPENDIX_C_SPLIT_CUMULATIVE_DAUGHTER_COUNT_BOUNDEDNESS_REQUIRED = bool(
        boundedness_contract.get("cumulative_daughter_count_boundedness_required")
    )
    APPENDIX_C_SPLIT_UNBOUNDED_PROLIFERATION_FORBIDDEN = bool(
        boundedness_contract.get("unbounded_proliferation_forbidden")
    )
    APPENDIX_C_SPLIT_NON_OVERRIDE_LOWER_LAYER_TRUTH_IMMUTABLE = bool(
        non_override.get("lower_layer_truth_fields_immutable_post_execution")
    )
    APPENDIX_C_SPLIT_POLICY_SHA256 = hashlib.sha256(
        APPENDIX_C_SPLIT_POLICY_PATH.read_bytes()
    ).hexdigest()

if APPENDIX_C_SPLIT_ENABLED:
    APPENDIX_C_SPLIT_PACKET_ID = (
        APPENDIX_C_SPLIT_PACKET_ID_RAW
        if APPENDIX_C_SPLIT_PACKET_ID_RAW
        else APPENDIX_C_ACTION_PACKET_ID
    )
    APPENDIX_C_SPLIT_RUN_ID = (
        f"{SIM_FAMILY}:{SIM_VERSION}:seed={ARGS.seed}:nx={ARGS.nx}:ny={ARGS.ny}:steps={ARGS.headless_steps}"
    )

APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH = _resolve_policy_path(APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH_RAW)
APPENDIX_C_SPLIT_FEEDBACK_POLICY_PAYLOAD: dict[str, Any] = {}
APPENDIX_C_SPLIT_FEEDBACK_POLICY_SHA256 = ""
APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_SPLIT_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_WITNESS_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_EVENT_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_PREVIEW_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_SEEDABLE_ACTION_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_INSTRUMENTATION_POLICY_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_LINEAGE_POLICY_SOURCE = "policy_artifacts_only"
APPENDIX_C_SPLIT_FEEDBACK_LINEAGE_HARDCODED_CONSTANTS_FORBIDDEN = True
APPENDIX_C_SPLIT_FEEDBACK_PACKET_REDUCER_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_PACKET_ACTIVATION_REQUIRED = True
APPENDIX_C_SPLIT_FEEDBACK_PACKET_MUST_BE_IN_ALLOWED_IDS = True
APPENDIX_C_SPLIT_FEEDBACK_SAMPLING_CADENCE_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_AUTHORITATIVE_CADENCE_SET: list[int] = []
APPENDIX_C_SPLIT_FEEDBACK_COMPARATOR_CADENCE_SET: list[int] = []
APPENDIX_C_SPLIT_FEEDBACK_ESCALATION_ONLY_CADENCE_SET: list[int] = []
APPENDIX_C_SPLIT_FEEDBACK_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED = True
APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_PACKET_IDS: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_PROHIBITED_TRANCHES: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_STATUS = "split_executed"
APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_RUNTIME_ACTION = "execute_split"
APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_PREPARE_HASH_MATCH = True
APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_EXECUTION_ELIGIBILITY = True
APPENDIX_C_SPLIT_FEEDBACK_COMMIT_STEP_SYMBOL = "t_star"
APPENDIX_C_SPLIT_FEEDBACK_ACTIVATION_STEP_EXPRESSION = "t_star_plus_1"
APPENDIX_C_SPLIT_FEEDBACK_CORE_APPLIES_NEXT_STEP = True
APPENDIX_C_SPLIT_FEEDBACK_NO_RETROACTIVE_MODIFICATION = True
APPENDIX_C_SPLIT_FEEDBACK_LATCHING_REQUIRED = True
APPENDIX_C_SPLIT_FEEDBACK_PERSISTS_UNTIL_TERMINATION = True
APPENDIX_C_SPLIT_FEEDBACK_CADENCE_FLICKER_FORBIDDEN = True
APPENDIX_C_SPLIT_FEEDBACK_UNSAMPLED_PERSISTENCE_REQUIRED = True
APPENDIX_C_SPLIT_FEEDBACK_MODE = APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY
APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_MODES: list[str] = []
APPENDIX_C_SPLIT_FEEDBACK_TERMINATION_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_MASK_CONSTRUCTION_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_COEFFICIENT_MAP_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_DIVERGENCE_THRESHOLD_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA = float(
    os.environ.get("RC_APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA", "0.15")
)
APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_DISABLE_COUPLING_ONLY = True
APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_PRESERVE_SPLIT_EVENT_HISTORY = True
APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_PRESERVE_SPLIT_COMMIT_HISTORY = True
APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_ACTIVE_FALSE = True
APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_REASON_REQUIRED = True
APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_FAILURE_CODES: list[str] = ["none"]
APPENDIX_C_SPLIT_FEEDBACK_DISALLOWED_CODES_FAIL_CLOSED = True
APPENDIX_C_SPLIT_FEEDBACK_NON_OVERRIDE_LOWER_LAYER_TRUTH_IMMUTABLE = True
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CONTRACT: dict[str, Any] = {}
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ENABLED = False
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE = "live_C"
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE = "live_C"
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_POLICY_ID = ""
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_MODE = "high_C_component_pair_v1"
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_COMPONENT_PIXELS = 12
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_CENTROID_SEPARATION_PX = 4.0
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_CENTROID_SEPARATION_PX = 180.0
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_PAIR_LOCAL_FLUX = "pair_local_flux_coefficient_map"
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER = (
    "split_local_two_center_flux_coefficient_map"
)
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER = (
    "split_local_differential_two_center_flux_coefficient_map"
)
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TARGET_ACTIONS = {
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_PAIR_LOCAL_FLUX,
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER,
}
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION = (
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_PAIR_LOCAL_FLUX
)
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_FAIL_CLOSED_IF_NOT_DETECTED = True
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE = 0.985
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_COMPONENTS_CONSIDERED = 16
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_COMPONENT_CONNECTIVITY = "8"
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MULTIPLIER = 1.5
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX = 2.0
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_UNION_WEIGHT = 0.25
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_NECK_WEIGHT = 0.75
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_SIGMA_PX = 3.0
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_HALF_SEPARATION_PX = 8.0
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_AXIS_SOURCE = "scalar_pair_axis"
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TWO_CENTER_AXIS_SOURCES = {
    "scalar_pair_axis",
    "split_primary_axis",
    "split_primary_axis_perpendicular",
}
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_RUNTIME_IMPLEMENTED = True
APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CHECKPOINT_C0_TENSOR: torch.Tensor | None = None
APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY_CONTRACT: dict[str, Any] = {}
APPENDIX_C_LOCAL_C_POLARITY_PROBE_CONTRACT: dict[str, Any] = {}
APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED = False
APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY = "p30_probe_only_intervention"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY = "non_admissible_for_native_rc_claims"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE = False
APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY = "substrate_expressivity_probe_only"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTENDED_USE = "substrate_expressivity_probe"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATURALIZATION_REQUIRED = True
APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE = "checkpoint_C0"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE = "local_C"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE = "split_primary_local_polarity_v1"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE = "bounded_signed_local_C_delta_v1"
APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C = 0.01
APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX = 10.0
APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX = 3.0
APPENDIX_C_LOCAL_C_POLARITY_PROBE_FAIL_CLOSED_IF_DETECTOR_MISSING = True

if APPENDIX_C_SPLIT_FEEDBACK_ENABLED:
    if not APPENDIX_C_SPLIT_ENABLED:
        raise ValueError("--appendix-c-split-feedback-enabled requires --appendix-c-split-enabled")
    if not APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID:
        raise ValueError(
            "--appendix-c-split-feedback-policy-id must be non-empty when feedback layer is enabled"
        )
    if not APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH_RAW:
        raise ValueError(
            "--appendix-c-split-feedback-policy-path must be non-empty when feedback layer is enabled"
        )
    if not APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH.exists():
        raise ValueError(f"Split-feedback policy file not found: {APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH}")
    APPENDIX_C_SPLIT_FEEDBACK_POLICY_PAYLOAD = _load_json_object(APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH)
    payload_policy_id = str(APPENDIX_C_SPLIT_FEEDBACK_POLICY_PAYLOAD.get("policy_id") or "")
    if payload_policy_id != APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID:
        raise ValueError(
            "Split-feedback policy id mismatch: "
            f"--appendix-c-split-feedback-policy-id={APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID!r} "
            f"but file declares {payload_policy_id!r}"
        )
    lineage = APPENDIX_C_SPLIT_FEEDBACK_POLICY_PAYLOAD.get("lineage") or {}
    contract = APPENDIX_C_SPLIT_FEEDBACK_POLICY_PAYLOAD.get("policy_contract") or {}
    non_override = APPENDIX_C_SPLIT_FEEDBACK_POLICY_PAYLOAD.get("non_override") or {}
    split_packet_reducer_contract = contract.get("split_packet_reducer_contract") or {}
    split_sampling_cadence_contract = contract.get("split_sampling_cadence_contract") or {}
    execution_tranche = contract.get("execution_tranche") or {}
    prerequisite_contract = contract.get("feedback_prerequisite_contract") or {}
    activation_latency_contract = contract.get("feedback_activation_latency_contract") or {}
    persistence_contract = contract.get("feedback_state_persistence_contract") or {}
    feedback_mode_contract = contract.get("feedback_mode_contract") or {}
    termination_contract = contract.get("feedback_termination_contract") or {}
    mask_construction_contract = contract.get("feedback_mask_construction_contract") or {}
    coefficient_map_contract = contract.get("feedback_coefficient_map_contract") or {}
    scalar_pair_feedback_contract = contract.get("scalar_pair_feedback_contract") or {}
    probe_authority_contract = contract.get("probe_authority_contract") or {}
    local_c_polarity_probe_contract = contract.get("local_c_polarity_probe_contract") or {}
    divergence_threshold_contract = contract.get("divergence_threshold_contract") or {}
    fail_closed_disable_contract = contract.get("feedback_fail_closed_disable_contract") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    if not isinstance(scalar_pair_feedback_contract, dict):
        raise ValueError("scalar_pair_feedback_contract must be an object when present.")
    if not isinstance(probe_authority_contract, dict):
        raise ValueError("probe_authority_contract must be an object when present.")
    if not isinstance(local_c_polarity_probe_contract, dict):
        raise ValueError("local_c_polarity_probe_contract must be an object when present.")

    APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_SPLIT_POLICY_IDS = [
        str(x) for x in (lineage.get("required_split_execution_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_WITNESS_POLICY_IDS = [
        str(x) for x in (lineage.get("allowed_witness_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_EVENT_POLICY_IDS = [
        str(x) for x in (lineage.get("allowed_event_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_PREVIEW_ACTION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_preview_action_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_SEEDABLE_ACTION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_seedable_action_policy_ids") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_INSTRUMENTATION_POLICY_IDS = [
        str(x) for x in (lineage.get("required_instrumentation_policy_ids") or [])
    ]
    lineage_resolution = lineage.get("lineage_resolution") or {}
    APPENDIX_C_SPLIT_FEEDBACK_LINEAGE_POLICY_SOURCE = str(
        lineage_resolution.get("source") or APPENDIX_C_SPLIT_FEEDBACK_LINEAGE_POLICY_SOURCE
    )
    APPENDIX_C_SPLIT_FEEDBACK_LINEAGE_HARDCODED_CONSTANTS_FORBIDDEN = bool(
        lineage_resolution.get("hardcoded_runtime_constants_forbidden")
    )

    APPENDIX_C_SPLIT_FEEDBACK_PACKET_REDUCER_POLICY_ID = str(
        split_packet_reducer_contract.get("policy_id") or ""
    )
    APPENDIX_C_SPLIT_FEEDBACK_PACKET_ACTIVATION_REQUIRED = bool(
        split_packet_reducer_contract.get("packet_level_feedback_activation_required")
    )
    APPENDIX_C_SPLIT_FEEDBACK_PACKET_MUST_BE_IN_ALLOWED_IDS = bool(
        split_packet_reducer_contract.get("packet_must_be_in_allowed_packet_ids")
    )
    APPENDIX_C_SPLIT_FEEDBACK_SAMPLING_CADENCE_POLICY_ID = str(
        split_sampling_cadence_contract.get("policy_id") or ""
    )
    APPENDIX_C_SPLIT_FEEDBACK_AUTHORITATIVE_CADENCE_SET = [
        int(x) for x in (split_sampling_cadence_contract.get("authoritative_cadence_set") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_COMPARATOR_CADENCE_SET = [
        int(x) for x in (split_sampling_cadence_contract.get("comparator_cadence_set") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_ESCALATION_ONLY_CADENCE_SET = [
        int(x) for x in (split_sampling_cadence_contract.get("escalation_only_cadence_set") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED = bool(
        split_sampling_cadence_contract.get("escalation_only_non_authoritative_unless_reversioned")
    )

    APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_PACKET_IDS = [
        str(x) for x in (execution_tranche.get("allowed_packet_ids") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_PROHIBITED_TRANCHES = [
        str(x) for x in (execution_tranche.get("prohibited_tranches") or [])
    ]

    APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_STATUS = str(
        prerequisite_contract.get("split_status_required") or APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_STATUS
    )
    APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_RUNTIME_ACTION = str(
        prerequisite_contract.get("split_runtime_action_required")
        or APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_RUNTIME_ACTION
    )
    APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_PREPARE_HASH_MATCH = bool(
        prerequisite_contract.get("prepare_hash_match_pass_required")
    )
    APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_EXECUTION_ELIGIBILITY = bool(
        prerequisite_contract.get("execution_eligibility_required")
    )
    APPENDIX_C_SPLIT_FEEDBACK_COMMIT_STEP_SYMBOL = str(
        activation_latency_contract.get("commit_step_symbol") or APPENDIX_C_SPLIT_FEEDBACK_COMMIT_STEP_SYMBOL
    )
    APPENDIX_C_SPLIT_FEEDBACK_ACTIVATION_STEP_EXPRESSION = str(
        activation_latency_contract.get("feedback_activation_step_expression")
        or APPENDIX_C_SPLIT_FEEDBACK_ACTIVATION_STEP_EXPRESSION
    )
    APPENDIX_C_SPLIT_FEEDBACK_CORE_APPLIES_NEXT_STEP = bool(
        activation_latency_contract.get("core_feedback_applies_starting_next_step")
    )
    APPENDIX_C_SPLIT_FEEDBACK_NO_RETROACTIVE_MODIFICATION = bool(
        activation_latency_contract.get("no_retroactive_modification_to_commit_step")
    )
    APPENDIX_C_SPLIT_FEEDBACK_LATCHING_REQUIRED = bool(persistence_contract.get("latching_required"))
    APPENDIX_C_SPLIT_FEEDBACK_PERSISTS_UNTIL_TERMINATION = bool(
        persistence_contract.get("persists_until_explicit_termination_policy")
    )
    APPENDIX_C_SPLIT_FEEDBACK_CADENCE_FLICKER_FORBIDDEN = bool(
        persistence_contract.get("cadence_flicker_forbidden")
    )
    APPENDIX_C_SPLIT_FEEDBACK_UNSAMPLED_PERSISTENCE_REQUIRED = bool(
        persistence_contract.get("unsampled_step_persistence_required")
    )
    APPENDIX_C_SPLIT_FEEDBACK_MODE = str(
        feedback_mode_contract.get("selected_mode") or APPENDIX_C_SPLIT_FEEDBACK_MODE
    )
    APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_MODES = [
        str(x) for x in (feedback_mode_contract.get("allowed_modes") or [])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CONTRACT = dict(scalar_pair_feedback_contract)
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ENABLED = bool(
        scalar_pair_feedback_contract.get("enabled", False)
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE = str(
        scalar_pair_feedback_contract.get("source_surface")
        or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE = str(
        scalar_pair_feedback_contract.get("anchor_surface")
        or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_POLICY_ID = str(
        scalar_pair_feedback_contract.get("detector_policy_id")
        or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_POLICY_ID
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_MODE = str(
        scalar_pair_feedback_contract.get("detector_mode")
        or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_MODE
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_COMPONENT_PIXELS = int(
        scalar_pair_feedback_contract.get(
            "min_component_pixels",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_COMPONENT_PIXELS,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_CENTROID_SEPARATION_PX = float(
        scalar_pair_feedback_contract.get(
            "min_centroid_separation_px",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_CENTROID_SEPARATION_PX,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_CENTROID_SEPARATION_PX = float(
        scalar_pair_feedback_contract.get(
            "max_centroid_separation_px",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_CENTROID_SEPARATION_PX,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION = str(
        scalar_pair_feedback_contract.get("target_action")
        or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_FAIL_CLOSED_IF_NOT_DETECTED = bool(
        scalar_pair_feedback_contract.get(
            "fail_closed_if_pair_not_detected",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_FAIL_CLOSED_IF_NOT_DETECTED,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE = float(
        scalar_pair_feedback_contract.get(
            "threshold_quantile",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_COMPONENTS_CONSIDERED = int(
        scalar_pair_feedback_contract.get(
            "max_components_considered",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_COMPONENTS_CONSIDERED,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_COMPONENT_CONNECTIVITY = str(
        scalar_pair_feedback_contract.get(
            "component_connectivity",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_COMPONENT_CONNECTIVITY,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MULTIPLIER = float(
        scalar_pair_feedback_contract.get(
            "map_sigma_multiplier",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MULTIPLIER,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX = float(
        scalar_pair_feedback_contract.get(
            "map_sigma_min_px",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_UNION_WEIGHT = float(
        scalar_pair_feedback_contract.get(
            "map_union_weight",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_UNION_WEIGHT,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_NECK_WEIGHT = float(
        scalar_pair_feedback_contract.get(
            "map_neck_weight",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_NECK_WEIGHT,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_SIGMA_PX = float(
        scalar_pair_feedback_contract.get(
            "two_center_sigma_px",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_SIGMA_PX,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_HALF_SEPARATION_PX = float(
        scalar_pair_feedback_contract.get(
            "two_center_half_separation_px",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_HALF_SEPARATION_PX,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_AXIS_SOURCE = str(
        scalar_pair_feedback_contract.get(
            "two_center_axis_source",
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_AXIS_SOURCE,
        )
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY_CONTRACT = dict(probe_authority_contract)
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_CONTRACT = dict(local_c_polarity_probe_contract)
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY = str(
        probe_authority_contract.get("authority")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY = str(
        probe_authority_contract.get("proof_admissibility")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE = bool(
        probe_authority_contract.get(
            "native_rc_evidence",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE,
        )
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY = str(
        probe_authority_contract.get("result_authority")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTENDED_USE = str(
        probe_authority_contract.get("intended_use")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTENDED_USE
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATURALIZATION_REQUIRED = bool(
        probe_authority_contract.get(
            "naturalization_required_before_native_claim",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATURALIZATION_REQUIRED,
        )
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED = bool(
        local_c_polarity_probe_contract.get("enabled", False)
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE = str(
        local_c_polarity_probe_contract.get("source_surface")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE = str(
        local_c_polarity_probe_contract.get("target_surface")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE = str(
        local_c_polarity_probe_contract.get("detector_mode")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE = str(
        local_c_polarity_probe_contract.get("intervention_mode")
        or APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C = float(
        local_c_polarity_probe_contract.get(
            "max_delta_C",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C,
        )
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX = float(
        local_c_polarity_probe_contract.get(
            "support_radius_px",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX,
        )
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX = float(
        local_c_polarity_probe_contract.get(
            "sigma_px",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX,
        )
    )
    APPENDIX_C_LOCAL_C_POLARITY_PROBE_FAIL_CLOSED_IF_DETECTOR_MISSING = bool(
        local_c_polarity_probe_contract.get(
            "fail_closed_if_detector_missing",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_FAIL_CLOSED_IF_DETECTOR_MISSING,
        )
    )
    APPENDIX_C_SPLIT_FEEDBACK_TERMINATION_POLICY_ID = str(
        termination_contract.get("policy_id") or APPENDIX_C_SPLIT_FEEDBACK_TERMINATION_POLICY_ID
    )
    APPENDIX_C_SPLIT_FEEDBACK_MASK_CONSTRUCTION_POLICY_ID = str(
        mask_construction_contract.get("policy_id") or APPENDIX_C_SPLIT_FEEDBACK_MASK_CONSTRUCTION_POLICY_ID
    )
    APPENDIX_C_SPLIT_FEEDBACK_COEFFICIENT_MAP_POLICY_ID = str(
        coefficient_map_contract.get("policy_id") or APPENDIX_C_SPLIT_FEEDBACK_COEFFICIENT_MAP_POLICY_ID
    )
    APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA = float(
        coefficient_map_contract.get("coupling_beta", APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA)
    )
    APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA = float(
        min(0.95, max(0.0, APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA))
    )
    APPENDIX_C_SPLIT_FEEDBACK_DIVERGENCE_THRESHOLD_POLICY_ID = str(
        divergence_threshold_contract.get("policy_id") or APPENDIX_C_SPLIT_FEEDBACK_DIVERGENCE_THRESHOLD_POLICY_ID
    )
    APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_DISABLE_COUPLING_ONLY = bool(
        fail_closed_disable_contract.get("invalid_feedback_prerequisites_disable_coupling_only")
    )
    APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_PRESERVE_SPLIT_EVENT_HISTORY = bool(
        fail_closed_disable_contract.get("preserve_split_event_history")
    )
    APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_PRESERVE_SPLIT_COMMIT_HISTORY = bool(
        fail_closed_disable_contract.get("preserve_split_commit_history")
    )
    APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_ACTIVE_FALSE = bool(
        fail_closed_disable_contract.get("feedback_active_forced_false_on_fail_closed")
    )
    APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_REASON_REQUIRED = bool(
        fail_closed_disable_contract.get("explicit_fail_closed_reason_required")
    )
    APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_FAILURE_CODES = [
        str(x) for x in (failure_uncertainty.get("allowed_codes") or ["none"])
    ]
    APPENDIX_C_SPLIT_FEEDBACK_DISALLOWED_CODES_FAIL_CLOSED = bool(
        failure_uncertainty.get("disallowed_codes_fail_closed")
    )
    APPENDIX_C_SPLIT_FEEDBACK_NON_OVERRIDE_LOWER_LAYER_TRUTH_IMMUTABLE = bool(
        non_override.get("lower_layer_truth_fields_immutable_post_feedback")
    )
    APPENDIX_C_SPLIT_FEEDBACK_POLICY_SHA256 = hashlib.sha256(
        APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH.read_bytes()
    ).hexdigest()

RUNTIME_WITNESS_SURFACE = (
    NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE if NORMAL_FORM_WITNESS_ENABLED else WITNESS_SURFACE
)
RUNTIME_WITNESS_KIND = (
    "phaseb_diagnostic_normal_form_observability_additive_only"
    if NORMAL_FORM_WITNESS_ENABLED
    else WITNESS_KIND
)

p22_guardrails.assert_v22_authoritative_fitting_surface_lock(
    {
        "normal_form_witness_enabled": bool(NORMAL_FORM_WITNESS_ENABLED),
        "authoritative_fitting_surface": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
        "comparison_surfaces": []
        if NORMAL_FORM_COMPARISON_SURFACE in ("", "none")
        else [NORMAL_FORM_COMPARISON_SURFACE],
        "mixed_surface_summary": bool(
            NORMAL_FORM_WITNESS_ENABLED and NORMAL_FORM_COMPARISON_SURFACE not in ("", "none")
        ),
        "disagreement_field_present": bool(
            NORMAL_FORM_WITNESS_ENABLED and NORMAL_FORM_COMPARISON_SURFACE not in ("", "none")
        ),
    }
)
if APPENDIX_C_EVENT_ENABLED and not APPENDIX_C_EVENT_POLICY_ID:
    raise ValueError("--appendix-c-event-policy-id must be non-empty when event layer is enabled")
if APPENDIX_C_EVENT_ENABLED and not APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND:
    raise ValueError(
        "--appendix-c-event-primary-daughter-target-kind must be non-empty when event layer is enabled"
    )
if APPENDIX_C_ACTION_ENABLED and not APPENDIX_C_EVENT_ENABLED:
    raise ValueError("--appendix-c-action-enabled requires --appendix-c-event-enabled")
if APPENDIX_C_ACTION_ENABLED and APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_ACTION_ALLOWED_EVENT_POLICY_IDS:
    raise ValueError(
        f"Event policy {APPENDIX_C_EVENT_POLICY_ID!r} is not allowed by action policy "
        f"{APPENDIX_C_ACTION_POLICY_ID!r}"
    )
if APPENDIX_C_ACTION_ENABLED and NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_ACTION_ALLOWED_WITNESS_POLICY_IDS:
    raise ValueError(
        f"Witness policy {NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME!r} is not allowed by action policy "
        f"{APPENDIX_C_ACTION_POLICY_ID!r}"
    )
if APPENDIX_C_ACTION_ENABLED and APPENDIX_C_ACTION_POSITIVE_RUNTIME_VALUE not in APPENDIX_C_ACTION_ALLOWED_RUNTIME_ACTIONS:
    raise ValueError(
        "Action policy current_stage_expectation.positive_action_runtime_value must be within "
        "policy_contract.allowed_runtime_actions"
    )
if APPENDIX_C_ACTION_ENABLED and APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND != APPENDIX_C_ACTION_PRIMARY_TARGET_KIND:
    raise ValueError(
        "Action policy primary_daughter_target_kind must match Appendix-C event primary daughter target kind"
    )
if APPENDIX_C_INSTRUMENTATION_ENABLED and not APPENDIX_C_ACTION_ENABLED:
    raise ValueError("--appendix-c-instrumentation-enabled requires --appendix-c-action-enabled")
if APPENDIX_C_INSTRUMENTATION_ENABLED and APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_INSTRUMENTATION_ALLOWED_EVENT_POLICY_IDS:
    raise ValueError(
        f"Event policy {APPENDIX_C_EVENT_POLICY_ID!r} is not allowed by instrumentation policy "
        f"{APPENDIX_C_INSTRUMENTATION_POLICY_ID!r}"
    )
if (
    APPENDIX_C_INSTRUMENTATION_ENABLED
    and NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_INSTRUMENTATION_ALLOWED_WITNESS_POLICY_IDS
):
    raise ValueError(
        f"Witness policy {NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME!r} is not allowed by instrumentation policy "
        f"{APPENDIX_C_INSTRUMENTATION_POLICY_ID!r}"
    )
if APPENDIX_C_INSTRUMENTATION_ENABLED and APPENDIX_C_ACTION_POLICY_ID not in APPENDIX_C_INSTRUMENTATION_REQUIRED_SEEDABLE_ACTION_POLICY_IDS:
    raise ValueError(
        f"Seedable action policy {APPENDIX_C_ACTION_POLICY_ID!r} is not allowed by instrumentation policy "
        f"{APPENDIX_C_INSTRUMENTATION_POLICY_ID!r}"
    )
if APPENDIX_C_INSTRUMENTATION_ENABLED and APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH not in APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH_ACCEPTANCE:
    raise ValueError(
        f"--appendix-c-instrumentation-validation-path={APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH!r} "
        f"is not declared by instrumentation policy {APPENDIX_C_INSTRUMENTATION_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_ENABLED and not APPENDIX_C_INSTRUMENTATION_ENABLED:
    raise ValueError("--appendix-c-split-enabled requires --appendix-c-instrumentation-enabled")
if APPENDIX_C_SPLIT_ENABLED and APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_SPLIT_ALLOWED_EVENT_POLICY_IDS:
    raise ValueError(
        f"Event policy {APPENDIX_C_EVENT_POLICY_ID!r} is not allowed by split policy "
        f"{APPENDIX_C_SPLIT_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_ENABLED and NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_SPLIT_ALLOWED_WITNESS_POLICY_IDS:
    raise ValueError(
        f"Witness policy {NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME!r} is not allowed by split policy "
        f"{APPENDIX_C_SPLIT_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_ENABLED and APPENDIX_C_ACTION_POLICY_ID not in APPENDIX_C_SPLIT_REQUIRED_SEEDABLE_ACTION_POLICY_IDS:
    raise ValueError(
        f"Seedable action policy {APPENDIX_C_ACTION_POLICY_ID!r} is not allowed by split policy "
        f"{APPENDIX_C_SPLIT_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_ENABLED and APPENDIX_C_INSTRUMENTATION_POLICY_ID not in APPENDIX_C_SPLIT_REQUIRED_INSTRUMENTATION_POLICY_IDS:
    raise ValueError(
        f"Instrumentation policy {APPENDIX_C_INSTRUMENTATION_POLICY_ID!r} is not allowed by split policy "
        f"{APPENDIX_C_SPLIT_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_ENABLED and len(APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS) > 0 and not set(
    APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS
).issubset(set(APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE)):
    raise ValueError(
        "Split policy requires preview-action lineage not present in current action policy lineage."
    )
if APPENDIX_C_SPLIT_ENABLED and APPENDIX_C_SPLIT_PACKET_MUST_BE_IN_ALLOWED_IDS and (
    (not APPENDIX_C_SPLIT_PACKET_ID) or (APPENDIX_C_SPLIT_PACKET_ID not in APPENDIX_C_SPLIT_ALLOWED_PACKET_IDS)
):
    raise ValueError(
        "--appendix-c-split-packet-id (or fallback --appendix-c-action-packet-id) must be set to an allowed "
        "execution tranche packet id when split layer is enabled."
    )
if APPENDIX_C_SPLIT_ENABLED and APPENDIX_C_SPLIT_MODE not in APPENDIX_C_SPLIT_RUNTIME_LADDER:
    raise ValueError(
        f"--appendix-c-split-mode={APPENDIX_C_SPLIT_MODE!r} not declared in split runtime ladder."
    )
if APPENDIX_C_SPLIT_ENABLED and APPENDIX_C_SPLIT_PREPARE_HASH_CANONICAL_KEY_ORDER_REQUIRED and (
    len(APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS_CANONICAL) == 0
):
    raise ValueError("Split policy requires non-empty canonical prepare hash input keys.")
if APPENDIX_C_SPLIT_ENABLED:
    cadence = int(NORMAL_FORM_WITNESS_SAMPLE_EVERY_N_STEPS)
    if APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH == "authoritative_acceptance":
        if cadence not in set(APPENDIX_C_SPLIT_AUTHORITATIVE_CADENCE_SET):
            raise ValueError(
                "Authoritative split validation requires cadence in "
                f"{APPENDIX_C_SPLIT_AUTHORITATIVE_CADENCE_SET}, got {cadence}."
            )
    elif APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH == "comparator_probe":
        if cadence not in set(APPENDIX_C_SPLIT_COMPARATOR_CADENCE_SET):
            raise ValueError(
                "Comparator split validation requires cadence in "
                f"{APPENDIX_C_SPLIT_COMPARATOR_CADENCE_SET}, got {cadence}."
            )
    if (
        APPENDIX_C_SPLIT_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED
        and cadence in set(APPENDIX_C_SPLIT_ESCALATION_ONLY_CADENCE_SET)
        and APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH == "authoritative_acceptance"
    ):
        raise ValueError(
            "Escalation-only cadence is non-authoritative for split acceptance unless policy is re-versioned."
        )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_SPLIT_POLICY_ID not in APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_SPLIT_POLICY_IDS:
    raise ValueError(
        f"Split policy {APPENDIX_C_SPLIT_POLICY_ID!r} is not allowed by split-feedback policy "
        f"{APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID!r}"
    )
if (
    APPENDIX_C_SPLIT_FEEDBACK_ENABLED
    and NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_WITNESS_POLICY_IDS
):
    raise ValueError(
        f"Witness policy {NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME!r} is not allowed by split-feedback policy "
        f"{APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_EVENT_POLICY_IDS:
    raise ValueError(
        f"Event policy {APPENDIX_C_EVENT_POLICY_ID!r} is not allowed by split-feedback policy "
        f"{APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_ACTION_POLICY_ID not in APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_SEEDABLE_ACTION_POLICY_IDS:
    raise ValueError(
        f"Seedable action policy {APPENDIX_C_ACTION_POLICY_ID!r} is not allowed by split-feedback policy "
        f"{APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID!r}"
    )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_INSTRUMENTATION_POLICY_ID not in APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_INSTRUMENTATION_POLICY_IDS:
    raise ValueError(
        f"Instrumentation policy {APPENDIX_C_INSTRUMENTATION_POLICY_ID!r} is not allowed by split-feedback policy "
        f"{APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID!r}"
    )
if (
    APPENDIX_C_SPLIT_FEEDBACK_ENABLED
    and len(APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_PREVIEW_ACTION_POLICY_IDS) > 0
    and not set(APPENDIX_C_SPLIT_FEEDBACK_REQUIRED_PREVIEW_ACTION_POLICY_IDS).issubset(
        set(APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE)
    )
):
    raise ValueError(
        "Split-feedback policy requires preview-action lineage not present in current action policy lineage."
    )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_SPLIT_FEEDBACK_PACKET_MUST_BE_IN_ALLOWED_IDS and (
    (not APPENDIX_C_SPLIT_PACKET_ID) or (APPENDIX_C_SPLIT_PACKET_ID not in APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_PACKET_IDS)
):
    raise ValueError(
        "Split-feedback packet id must be present and allowed under feedback execution tranche."
    )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED:
    cadence = int(NORMAL_FORM_WITNESS_SAMPLE_EVERY_N_STEPS)
    if APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH == "authoritative_acceptance":
        if cadence not in set(APPENDIX_C_SPLIT_FEEDBACK_AUTHORITATIVE_CADENCE_SET):
            raise ValueError(
                "Authoritative split-feedback validation requires cadence in "
                f"{APPENDIX_C_SPLIT_FEEDBACK_AUTHORITATIVE_CADENCE_SET}, got {cadence}."
            )
    elif APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH == "comparator_probe":
        if cadence not in set(APPENDIX_C_SPLIT_FEEDBACK_COMPARATOR_CADENCE_SET):
            raise ValueError(
                "Comparator split-feedback validation requires cadence in "
                f"{APPENDIX_C_SPLIT_FEEDBACK_COMPARATOR_CADENCE_SET}, got {cadence}."
            )
    if (
        APPENDIX_C_SPLIT_FEEDBACK_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED
        and cadence in set(APPENDIX_C_SPLIT_FEEDBACK_ESCALATION_ONLY_CADENCE_SET)
        and APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH == "authoritative_acceptance"
    ):
        raise ValueError(
            "Escalation-only cadence is non-authoritative for split-feedback acceptance unless policy is re-versioned."
        )
if (
    APPENDIX_C_SPLIT_FEEDBACK_ENABLED
    and APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_MODES
    and APPENDIX_C_SPLIT_FEEDBACK_MODE not in set(APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_MODES)
):
    raise ValueError(
        f"Split-feedback mode {APPENDIX_C_SPLIT_FEEDBACK_MODE!r} is not declared in feedback policy allowed modes."
    )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_SPLIT_FEEDBACK_MODE not in APPENDIX_C_SPLIT_FEEDBACK_KNOWN_MODES:
    raise ValueError(f"Unknown split-feedback mode {APPENDIX_C_SPLIT_FEEDBACK_MODE!r}.")
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_SPLIT_FEEDBACK_MODE != APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR:
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ENABLED:
        raise ValueError(
            "scalar_pair_feedback_contract.enabled=true requires "
            f"feedback mode {APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR!r}."
        )
if (
    APPENDIX_C_SPLIT_FEEDBACK_ENABLED
    and APPENDIX_C_SPLIT_FEEDBACK_MODE != APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE
):
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED:
        raise ValueError(
            "local_c_polarity_probe_contract.enabled=true requires "
            f"feedback mode {APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE!r}."
        )
if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR:
    allowed_scalar_pair_contract_keys = {
        "enabled",
        "source_surface",
        "anchor_surface",
        "detector_policy_id",
        "detector_mode",
        "min_component_pixels",
        "min_centroid_separation_px",
        "max_centroid_separation_px",
        "target_action",
        "fail_closed_if_pair_not_detected",
        "threshold_quantile",
        "max_components_considered",
        "component_connectivity",
        "map_sigma_multiplier",
        "map_sigma_min_px",
        "map_union_weight",
        "map_neck_weight",
        "two_center_sigma_px",
        "two_center_half_separation_px",
        "two_center_axis_source",
    }
    unknown_scalar_pair_contract_keys = sorted(
        set(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CONTRACT) - allowed_scalar_pair_contract_keys
    )
    if unknown_scalar_pair_contract_keys:
        raise ValueError(
            "Unknown scalar_pair_feedback_contract keys for scalar-pair feedback mode: "
            f"{unknown_scalar_pair_contract_keys}"
        )
    if not APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ENABLED:
        raise ValueError("scalar_pair_feedback_v1 requires scalar_pair_feedback_contract.enabled=true.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE not in {"live_C", "checkpoint_C0"}:
        raise ValueError("scalar_pair_feedback_v1 source_surface must be one of: live_C, checkpoint_C0.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE not in {"live_C", "checkpoint_C0"}:
        raise ValueError("scalar_pair_feedback_v1 anchor_surface must be one of: live_C, checkpoint_C0.")
    if (
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE
        != APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE
    ):
        raise ValueError("scalar_pair_feedback_v1 H4 requires source_surface and anchor_surface to match.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_MODE != "high_C_component_pair_v1":
        raise ValueError("scalar_pair_feedback_v1 detector_mode must be high_C_component_pair_v1 in H4.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_COMPONENT_PIXELS < 1:
        raise ValueError("scalar_pair_feedback_v1 min_component_pixels must be positive.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_CENTROID_SEPARATION_PX < 0.0:
        raise ValueError("scalar_pair_feedback_v1 min_centroid_separation_px must be non-negative.")
    if (
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_CENTROID_SEPARATION_PX
        < APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_CENTROID_SEPARATION_PX
    ):
        raise ValueError(
            "scalar_pair_feedback_v1 max_centroid_separation_px must be >= min_centroid_separation_px."
        )
    if (
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION
        not in APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TARGET_ACTIONS
    ):
        allowed_actions = sorted(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TARGET_ACTIONS)
        raise ValueError(
            "scalar_pair_feedback_v1 target_action must be one of: "
            f"{', '.join(allowed_actions)}."
        )
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE = float(
        min(0.999999, max(0.0, APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE))
    )
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_COMPONENTS_CONSIDERED < 2:
        raise ValueError("scalar_pair_feedback_v1 max_components_considered must be at least 2.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_COMPONENT_CONNECTIVITY not in {"4", "8"}:
        raise ValueError("scalar_pair_feedback_v1 component_connectivity must be one of: 4, 8.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MULTIPLIER <= 0.0:
        raise ValueError("scalar_pair_feedback_v1 map_sigma_multiplier must be positive.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX <= 0.0:
        raise ValueError("scalar_pair_feedback_v1 map_sigma_min_px must be positive.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_UNION_WEIGHT < 0.0:
        raise ValueError("scalar_pair_feedback_v1 map_union_weight must be non-negative.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_NECK_WEIGHT < 0.0:
        raise ValueError("scalar_pair_feedback_v1 map_neck_weight must be non-negative.")
    if (
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_UNION_WEIGHT
        + APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_NECK_WEIGHT
    ) <= 0.0:
        raise ValueError("scalar_pair_feedback_v1 map weights must have positive total weight.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_SIGMA_PX <= 0.0:
        raise ValueError("scalar_pair_feedback_v1 two_center_sigma_px must be positive.")
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_HALF_SEPARATION_PX <= 0.0:
        raise ValueError("scalar_pair_feedback_v1 two_center_half_separation_px must be positive.")
    if (
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_AXIS_SOURCE
        not in APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TWO_CENTER_AXIS_SOURCES
    ):
        allowed_sources = sorted(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ALLOWED_TWO_CENTER_AXIS_SOURCES)
        raise ValueError(
            "scalar_pair_feedback_v1 two_center_axis_source must be one of: "
            f"{', '.join(allowed_sources)}."
        )
if (
    APPENDIX_C_SPLIT_FEEDBACK_ENABLED
    and APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE
):
    allowed_probe_authority_keys = {
        "authority",
        "proof_admissibility",
        "native_rc_evidence",
        "result_authority",
        "intended_use",
        "naturalization_required_before_native_claim",
    }
    unknown_probe_authority_keys = sorted(
        set(APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY_CONTRACT) - allowed_probe_authority_keys
    )
    if unknown_probe_authority_keys:
        raise ValueError(
            "Unknown probe_authority_contract keys for local C/polarity probe mode: "
            f"{unknown_probe_authority_keys}"
        )
    allowed_local_probe_contract_keys = {
        "enabled",
        "source_surface",
        "target_surface",
        "detector_mode",
        "intervention_mode",
        "max_delta_C",
        "support_radius_px",
        "sigma_px",
        "activation_step",
        "no_retroactive_modification",
        "fail_closed_if_detector_missing",
    }
    unknown_local_probe_contract_keys = sorted(
        set(APPENDIX_C_LOCAL_C_POLARITY_PROBE_CONTRACT) - allowed_local_probe_contract_keys
    )
    if unknown_local_probe_contract_keys:
        raise ValueError(
            "Unknown local_c_polarity_probe_contract keys for local C/polarity probe mode: "
            f"{unknown_local_probe_contract_keys}"
        )
    if not APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED:
        raise ValueError("local_c_polarity_probe_v1 requires local_c_polarity_probe_contract.enabled=true.")
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY != "p30_probe_only_intervention":
        raise ValueError("local_c_polarity_probe_v1 requires authority=p30_probe_only_intervention.")
    if (
        APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY
        != "non_admissible_for_native_rc_claims"
    ):
        raise ValueError(
            "local_c_polarity_probe_v1 requires proof_admissibility="
            "non_admissible_for_native_rc_claims."
        )
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE:
        raise ValueError("local_c_polarity_probe_v1 requires native_rc_evidence=false.")
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY != "substrate_expressivity_probe_only":
        raise ValueError(
            "local_c_polarity_probe_v1 requires result_authority=substrate_expressivity_probe_only."
        )
    if not APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATURALIZATION_REQUIRED:
        raise ValueError(
            "local_c_polarity_probe_v1 requires naturalization_required_before_native_claim=true."
        )
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE not in {"live_C", "checkpoint_C0"}:
        raise ValueError("local_c_polarity_probe_v1 source_surface must be one of: live_C, checkpoint_C0.")
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE not in {"local_C", "local_polarity_proxy"}:
        raise ValueError(
            "local_c_polarity_probe_v1 target_surface must be one of: local_C, local_polarity_proxy."
        )
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE != "split_primary_local_polarity_v1":
        raise ValueError(
            "local_c_polarity_probe_v1 detector_mode must be split_primary_local_polarity_v1 in H8."
        )
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE != "bounded_signed_local_C_delta_v1":
        raise ValueError(
            "local_c_polarity_probe_v1 intervention_mode must be bounded_signed_local_C_delta_v1."
        )
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C <= 0.0:
        raise ValueError("local_c_polarity_probe_v1 max_delta_C must be positive.")
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX <= 0.0:
        raise ValueError("local_c_polarity_probe_v1 support_radius_px must be positive.")
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX <= 0.0:
        raise ValueError("local_c_polarity_probe_v1 sigma_px must be positive.")
    if not APPENDIX_C_LOCAL_C_POLARITY_PROBE_FAIL_CLOSED_IF_DETECTOR_MISSING:
        raise ValueError(
            "local_c_polarity_probe_v1 H8 requires fail_closed_if_detector_missing=true."
        )

NORMAL_FORM_CANDIDATE_CFG = p22_nf_witness.CandidateDetectionConfig(
    grad_mag_max=0.020,
    soft_eig_abs_max=0.085,
    transverse_eig_min=0.10,
    local_minima_required=True,
    min_border_margin=2,
)
NORMAL_FORM_QUARTIC_FIT_CFG = p22_nf_witness.QuarticFitConfig(
    patch_radius=6,
    min_points=40,
    max_rmse=0.050,
    sigma_positive_required=True,
)
APPENDIX_C_EVENT_S032_CANDIDATE_CFG = p22_nf_witness.CandidateDetectionConfig()
APPENDIX_C_EVENT_S032_QUARTIC_FIT_CFG = p22_nf_witness.QuarticFitConfig()


def _resolve_homeostat_source(mode: str) -> str:
    if mode == "off":
        return "none"
    if mode == "domain":
        return "domain_remap_policy"
    if mode == "balanced":
        return "balanced_source_sink"
    return "domain_remap_policy+balanced_source_sink"


def _resolve_model_class(mode: str) -> str:
    if mode == "off":
        return "rc_v16"
    if mode == "domain":
        return "homeostat_domain_v1"
    if mode == "balanced":
        return "homeostat_balanced_v1"
    return "homeostat_domain+balanced_v1"


def _canonical_json_dumps(payload: dict[str, object]) -> str:
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )


CANON_FLOAT_SIG_DIGITS = 12
CANON_FLOAT_ZERO_EPS = 1e-15


def _canonicalize_jsonish_for_hash(value):
    if isinstance(value, dict):
        return {
            str(k): _canonicalize_jsonish_for_hash(v)
            for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))
        }
    if isinstance(value, list):
        return [_canonicalize_jsonish_for_hash(v) for v in value]
    if isinstance(value, tuple):
        return [_canonicalize_jsonish_for_hash(v) for v in value]
    if isinstance(value, np.generic):
        return _canonicalize_jsonish_for_hash(value.item())
    if isinstance(value, float):
        if not np.isfinite(value):
            return None
        out = float(f"{float(value):.{CANON_FLOAT_SIG_DIGITS}g}")
        if abs(out) < CANON_FLOAT_ZERO_EPS:
            out = 0.0
        return out
    if isinstance(value, (int, str, bool)) or value is None:
        return value
    return str(value)


def _hash_jsonish(value) -> str:
    canonical = _canonicalize_jsonish_for_hash(value)
    payload = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _split_prepare_hash_payload(
    *,
    normal_form_step_payload: dict[str, Any],
    event_step_payload: dict[str, Any],
    action_step_payload: dict[str, Any],
    instrumentation_step_payload: dict[str, Any],
) -> dict[str, Any]:
    step_value = int(normal_form_step_payload.get("normal_form_step") or 0)
    parent_identity_id = f"parent::{APPENDIX_C_SPLIT_PACKET_ID or 'unbound'}"
    preview_policy_id = (
        APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS[0]
        if len(APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS) > 0
        else ""
    )
    key_values: dict[str, Any] = {
        "run_id": APPENDIX_C_SPLIT_RUN_ID,
        "packet_id": APPENDIX_C_SPLIT_PACKET_ID,
        "step": int(step_value),
        "parent_identity_id": parent_identity_id,
        "witness_policy_id": str(normal_form_step_payload.get("normal_form_witness_policy_id") or ""),
        "event_policy_id": str(event_step_payload.get("appendix_c_event_policy_id") or ""),
        "preview_action_policy_id": str(preview_policy_id),
        "seedable_action_policy_id": str(action_step_payload.get("appendix_c_action_policy_id") or ""),
        "instrumentation_policy_id": str(
            instrumentation_step_payload.get("appendix_c_instrumentation_policy_id") or ""
        ),
        "split_policy_id": APPENDIX_C_SPLIT_POLICY_ID,
        "split_packet_reducer_policy_id": APPENDIX_C_SPLIT_PACKET_REDUCER_POLICY_ID,
        "split_sampling_cadence_policy_id": APPENDIX_C_SPLIT_SAMPLING_CADENCE_POLICY_ID,
        "primary_daughter_targets": action_step_payload.get("appendix_c_action_primary_daughter_centroids") or [],
        "support_partition_mode": APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE,
        "parent_post_split_lifecycle": APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE,
        "reversibility_mode": APPENDIX_C_SPLIT_REVERSIBILITY_MODE,
    }
    if (
        APPENDIX_C_SPLIT_PREPARE_HASH_CANONICAL_KEY_ORDER_REQUIRED
        and APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS_CANONICAL
    ):
        ordered: dict[str, Any] = {}
        for key in APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS_CANONICAL:
            ordered[str(key)] = key_values.get(str(key))
        return ordered
    return key_values


def _split_prepare_hash_value(
    *,
    normal_form_step_payload: dict[str, Any],
    event_step_payload: dict[str, Any],
    action_step_payload: dict[str, Any],
    instrumentation_step_payload: dict[str, Any],
) -> str:
    payload = _split_prepare_hash_payload(
        normal_form_step_payload=normal_form_step_payload,
        event_step_payload=event_step_payload,
        action_step_payload=action_step_payload,
        instrumentation_step_payload=instrumentation_step_payload,
    )
    canonical = _canonicalize_jsonish_for_hash(payload)
    text = json.dumps(canonical, sort_keys=False, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _split_event_id_value(
    *,
    normal_form_step_payload: dict[str, Any],
    event_step_payload: dict[str, Any],
    action_step_payload: dict[str, Any],
) -> str:
    basis = {
        "run_id": APPENDIX_C_SPLIT_RUN_ID,
        "packet_id": APPENDIX_C_SPLIT_PACKET_ID,
        "step": int(normal_form_step_payload.get("normal_form_step") or 0),
        "parent_identity_id": f"parent::{APPENDIX_C_SPLIT_PACKET_ID or 'unbound'}",
        "event_policy_id": str(event_step_payload.get("appendix_c_event_policy_id") or ""),
        "seedable_action_policy_id": str(action_step_payload.get("appendix_c_action_policy_id") or ""),
        "split_policy_id": APPENDIX_C_SPLIT_POLICY_ID,
        "support_partition_mode": APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE,
        "parent_post_split_lifecycle": APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE,
        "reversibility_mode": APPENDIX_C_SPLIT_REVERSIBILITY_MODE,
    }
    return _hash_jsonish(basis)[:16]


def _to_float_or_none(value):
    try:
        out = float(value)
    except Exception:
        return None
    if not np.isfinite(out):
        return None
    return out


def _dt_policy_and_summary(dt_values):
    clean = [float(v) for v in dt_values if np.isfinite(v) and float(v) > 0.0]
    if not clean:
        return "unknown", {
            "dt_min": None,
            "dt_median": None,
            "dt_max": None,
            "dt_mean": None,
            "dt_count": 0,
            "dt_unique_rounded": 0,
            "dt_hash": None,
        }
    arr = np.asarray(clean, dtype=np.float64)
    rounded = np.round(arr, decimals=12)
    unique_count = int(np.unique(rounded).size)
    policy = "fixed" if unique_count <= 1 else "adaptive"
    dt_hash = hashlib.sha256(rounded.tobytes()).hexdigest()
    return policy, {
        "dt_min": float(np.min(arr)),
        "dt_median": float(np.median(arr)),
        "dt_max": float(np.max(arr)),
        "dt_mean": float(np.mean(arr)),
        "dt_count": int(arr.size),
        "dt_unique_rounded": unique_count,
        "dt_hash": dt_hash,
    }


HOMEOSTAT_MODE = ARGS.homeostat_mode
HOMEOSTAT_SOURCE = _resolve_homeostat_source(HOMEOSTAT_MODE)
MODEL_CLASS = _resolve_model_class(HOMEOSTAT_MODE)
HOMEOSTAT_H1_ENABLED = HOMEOSTAT_MODE in {"domain", "domain_plus_balanced"}
HOMEOSTAT_H2_REQUESTED = HOMEOSTAT_MODE in {"balanced", "domain_plus_balanced"}
# Iteration-2 contract guard: keep balanced H2 insertion disabled in v18.
HOMEOSTAT_H2_ENABLED = False
HOMEOSTAT_RUNTIME_INSERTION_ENABLED = HOMEOSTAT_H1_ENABLED
if HOMEOSTAT_H1_ENABLED:
    HOMEOSTAT_RUNTIME_GUARD_REASON = "H1 domain insertion active; H2 balanced path deferred."
elif HOMEOSTAT_H2_REQUESTED:
    HOMEOSTAT_RUNTIME_GUARD_REASON = "H1 inactive in current mode; H2 balanced path deferred."
else:
    HOMEOSTAT_RUNTIME_GUARD_REASON = "Homeostat mode off: no controller insertion active."
HOMEOSTAT_BALANCED_PENDING_NOTE = (
    "Balanced source-sink mode is not implemented in Iteration-2; runtime keeps H2 disabled."
)

HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO = float(
    os.environ.get("RC_HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO", "1.25")
)
HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH = float(
    os.environ.get("RC_HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH", "0.10")
)
HOMEOSTAT_A_ACTIVE_THRESHOLD = float(os.environ.get("RC_HOMEOSTAT_A_ACTIVE_THRESHOLD", "0.5"))
HOMEOSTAT_A_ACTIVE_MASK_SOURCE = "current"
HOMEOSTAT_A_ACTIVE_MORPH_CLEANUP = "none"
HOMEOSTAT_A_ACTIVE_POLICY_ID = "A0_postRK2_preRemap_thr0p5_nomorph"
HOMEOSTAT_CORE_THRESHOLD = float(os.environ.get("RC_HOMEOSTAT_CORE_THRESHOLD", "0.7"))
HOMEOSTAT_SETPOINT_VALUE_DEFAULTS = {
    "A_active": float(os.environ.get("RC_HOMEOSTAT_VALUE_A_ACTIVE", "0.15")),
    "Rg": float(os.environ.get("RC_HOMEOSTAT_VALUE_RG", "0.35")),
    "core_mass_frac": float(os.environ.get("RC_HOMEOSTAT_VALUE_CORE_MASS_FRAC", "0.50")),
}
HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID = "domain_remap_interval_gate_v1"
HOMEOSTAT_SATURATION_INVALID_THRESH = float(
    os.environ.get("RC_HOMEOSTAT_SATURATION_INVALID_THRESH", "0.10")
)
# Saturation means the bounded action differs from raw action (controller clamp occurred).
HOMEOSTAT_SATURATION_EPS = 1e-12
HOMEOSTAT_SATURATION_STEP_POLICY_ID = "clamp_delta_action_eps1e-12_v1"
HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID = (
    "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
)
HOMEOSTAT_THRESHOLD_MANIFEST = {
    "saturation_eps": float(HOMEOSTAT_SATURATION_EPS),
    "saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
    "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
    "validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
}
HOMEOSTAT_SEMANTICS_MANIFEST = {
    "homeostat_saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
    "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
    "homeostat_saturation_step_policy_id": HOMEOSTAT_SATURATION_STEP_POLICY_ID,
    "homeostat_sat_severity_policy_id": HOMEOSTAT_SAT_SEVERITY_POLICY_ID,
    "domain_scale_cap_severity_policy_id": DOMAIN_SCALE_CAP_SEVERITY_POLICY_ID,
    "homeostat_validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
    "low_bandwidth_policy_id": HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
    "A_active_policy_id": HOMEOSTAT_A_ACTIVE_POLICY_ID,
    "homeostat_threshold_manifest": HOMEOSTAT_THRESHOLD_MANIFEST,
}

if HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO <= 1.0:
    raise ValueError("RC_HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO must be > 1")
if not (0.0 <= HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH <= 1.0):
    raise ValueError("RC_HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH must be in [0, 1]")
if not (0.0 <= HOMEOSTAT_SATURATION_INVALID_THRESH <= 1.0):
    raise ValueError("RC_HOMEOSTAT_SATURATION_INVALID_THRESH must be in [0, 1]")
if not (0.0 <= HOMEOSTAT_A_ACTIVE_THRESHOLD <= 1.0):
    raise ValueError("RC_HOMEOSTAT_A_ACTIVE_THRESHOLD must be in [0, 1]")
if not (0.0 <= HOMEOSTAT_CORE_THRESHOLD <= 1.0):
    raise ValueError("RC_HOMEOSTAT_CORE_THRESHOLD must be in [0, 1]")
for _name, _value in HOMEOSTAT_SETPOINT_VALUE_DEFAULTS.items():
    if not np.isfinite(_value):
        raise ValueError(f"Default fixed setpoint for {_name} must be finite")
HOMEOSTAT_PARAMS_CANONICALIZATION = {
    "json_sort_keys": True,
    "json_separators": [",", ":"],
    "json_ensure_ascii": True,
    "json_allow_nan": False,
    "hash": "sha256(utf8(canonical_json))",
}
HOMEOSTAT_PARAMS_RESOLVED = {
    "homeostat_mode": HOMEOSTAT_MODE,
    "homeostat_target": ARGS.homeostat_target,
    "homeostat_setpoint": ARGS.homeostat_setpoint,
    "homeostat_setpoint_value": None,
    "homeostat_gain": float(ARGS.homeostat_gain),
    "homeostat_cap": float(ARGS.homeostat_cap),
    "homeostat_ema_gamma": float(ARGS.homeostat_ema_gamma),
    "homeostat_source_shape": ARGS.homeostat_source_shape,
    "homeostat_source_cap": float(ARGS.homeostat_source_cap),
    "homeostat_source_balance": ARGS.homeostat_source_balance,
    "homeostat_h1_enabled": bool(HOMEOSTAT_H1_ENABLED),
    "homeostat_h2_requested": bool(HOMEOSTAT_H2_REQUESTED),
    "homeostat_h2_enabled": bool(HOMEOSTAT_H2_ENABLED),
    "homeostat_scaffold_only": bool(not HOMEOSTAT_H1_ENABLED),
    "homeostat_balanced_pending_note": HOMEOSTAT_BALANCED_PENDING_NOTE if HOMEOSTAT_H2_REQUESTED and not HOMEOSTAT_H2_ENABLED else None,
    "domain_radius_max_ratio": float(HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO),
    "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
    "homeostat_saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
    "homeostat_saturation_step_policy_id": HOMEOSTAT_SATURATION_STEP_POLICY_ID,
    "homeostat_sat_severity_policy_id": HOMEOSTAT_SAT_SEVERITY_POLICY_ID,
    "domain_scale_cap_severity_policy_id": DOMAIN_SCALE_CAP_SEVERITY_POLICY_ID,
    "homeostat_validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
    "homeostat_threshold_manifest": HOMEOSTAT_THRESHOLD_MANIFEST,
    "homeostat_semantics_manifest": HOMEOSTAT_SEMANTICS_MANIFEST,
    "A_active_threshold": float(HOMEOSTAT_A_ACTIVE_THRESHOLD),
    "A_active_mask_source": HOMEOSTAT_A_ACTIVE_MASK_SOURCE,
    "A_active_morph_cleanup": HOMEOSTAT_A_ACTIVE_MORPH_CLEANUP,
    "A_active_policy_id": HOMEOSTAT_A_ACTIVE_POLICY_ID,
    "core_mass_threshold": float(HOMEOSTAT_CORE_THRESHOLD),
    "setpoint_fixed_defaults": HOMEOSTAT_SETPOINT_VALUE_DEFAULTS,
    "low_bandwidth_policy_id": HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
    "identity_cap_severity_policy_id": I_CAP_SEVERITY_POLICY_ID,
    "identity_birth_gate_pressure_policy_id": I_BIRTH_GATE_PRESSURE_POLICY_ID,
}
HOMEOSTAT_PARAMS_CANONICAL_JSON = _canonical_json_dumps(HOMEOSTAT_PARAMS_RESOLVED)
HOMEOSTAT_PARAMS_HASH = hashlib.sha256(
    HOMEOSTAT_PARAMS_CANONICAL_JSON.encode("utf-8")
).hexdigest()
HOMEOSTAT_HASH_CANONICALIZATION = {
    "json_sort_keys": True,
    "json_separators": [",", ":"],
    "json_ensure_ascii": True,
    "float_sig_digits": CANON_FLOAT_SIG_DIGITS,
    "signed_zero_normalized": True,
    "nonfinite_to_null": True,
    "hash": "sha256(utf8(canonical_json))",
}
HOMEOSTAT_PROVENANCE_SOURCE_SCOPE = "rc_only"
HOMEOSTAT_ALLOW_POST_INTERVENTION_SOURCE = False
HOMEOSTAT_SOURCE_GUARD_POLICY_ID = "homeostat_provenance_rc_only_v1"


def _assert_homeostat_runtime_contract() -> None:
    if HOMEOSTAT_H2_ENABLED:
        raise RuntimeError(
            "Iteration-2 contract violation: H2 insertion must remain disabled in v18."
        )


def _build_homeostat_config_payload(*, homeostat_run_summary, dt_policy, dt_summary):
    resolved = {
        "dt_policy": dt_policy,
        "dt": dt_summary.get("dt_median"),
        "dt_min": dt_summary.get("dt_min"),
        "dt_max": dt_summary.get("dt_max"),
        "dt_mean": dt_summary.get("dt_mean"),
        "dt_hash": dt_summary.get("dt_hash"),
        "dt_count": dt_summary.get("dt_count"),
        "dt_unique_rounded": dt_summary.get("dt_unique_rounded"),
        "homeostat_target": ARGS.homeostat_target,
        "homeostat_setpoint_policy": ARGS.homeostat_setpoint,
        "homeostat_setpoint_value": _to_float_or_none(homeostat_run_summary.get("homeostat_setpoint_value")),
        "homeostat_gain": float(ARGS.homeostat_gain),
        "homeostat_cap": float(ARGS.homeostat_cap),
        "homeostat_ema_gamma": float(ARGS.homeostat_ema_gamma),
        "homeostat_source_shape": ARGS.homeostat_source_shape,
        "homeostat_source_cap": float(ARGS.homeostat_source_cap),
        "homeostat_source_balance": ARGS.homeostat_source_balance,
        "domain_radius_max_ratio": float(HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO),
        "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
        "homeostat_saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
        "homeostat_saturation_step_policy_id": HOMEOSTAT_SATURATION_STEP_POLICY_ID,
        "homeostat_validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
        "low_bandwidth_policy_id": HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
    }
    thresholds = {
        "saturation_eps": float(HOMEOSTAT_SATURATION_EPS),
        "saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
        "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
        "validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
        "dominance_invalid_threshold": None,
    }
    active_area_policy = {
        "A_active_policy_id": HOMEOSTAT_A_ACTIVE_POLICY_ID,
        "A_active_threshold": float(HOMEOSTAT_A_ACTIVE_THRESHOLD),
        "A_active_mask_source": HOMEOSTAT_A_ACTIVE_MASK_SOURCE,
        "A_active_morph_cleanup": HOMEOSTAT_A_ACTIVE_MORPH_CLEANUP,
    }
    provenance = {
        "homeostat_source_scope": HOMEOSTAT_PROVENANCE_SOURCE_SCOPE,
        "allow_post_intervention_source": bool(HOMEOSTAT_ALLOW_POST_INTERVENTION_SOURCE),
        "uses_post_intervention_source": False,
        "source_guard_policy_id": HOMEOSTAT_SOURCE_GUARD_POLICY_ID,
    }
    payload = {
        "homeostat_mode": HOMEOSTAT_MODE,
        "homeostat_source": HOMEOSTAT_SOURCE,
        "model_class": MODEL_CLASS,
        "homeostat_version": "v1",
        "resolved": resolved,
        "thresholds": thresholds,
        "active_area_policy": active_area_policy,
        "provenance": provenance,
        "semantics_manifest": HOMEOSTAT_SEMANTICS_MANIFEST,
        "homeostat_params_resolved": HOMEOSTAT_PARAMS_RESOLVED,
        "homeostat_params_hash": HOMEOSTAT_PARAMS_HASH,
        "homeostat_params_canonicalization": HOMEOSTAT_PARAMS_CANONICALIZATION,
        "homeostat_config_hash_canonicalization": HOMEOSTAT_HASH_CANONICALIZATION,
    }
    payload["homeostat_config_hash"] = _hash_jsonish(payload)
    return payload


def _write_homeostat_config_sidecar(path: Path, payload: dict[str, object]) -> str | None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    except Exception:
        return None
    return str(path.resolve())


def _configure_vispy_backend(require_gui_backend=False):
    """Choose a GUI-capable VisPy backend for interactive mode."""
    from vispy import app as vispy_app

    preferred_backends = ("pyqt5", "pyside2", "pyqt6", "pyside6", "glfw", "pyglet", "sdl2", "tkinter")
    for backend in preferred_backends:
        try:
            app_instance = vispy_app.use_app(backend)
            print(f"[INFO] VisPy backend: {app_instance.backend_name}")
            return True
        except Exception:
            continue

    # Let VisPy pick whatever is available; reject offscreen-only backends for live UI.
    try:
        app_instance = vispy_app.use_app()
        backend_name = (app_instance.backend_name or "").lower()
    except Exception as exc:
        msg = (
            "VisPy installed but no usable GUI backend found. "
            "Install one of: PyQt5, PySide2, PyQt6, or PySide6."
        )
        if require_gui_backend:
            raise RuntimeError(msg) from exc
        print(f"[WARN] {msg} Falling back to matplotlib UI.")
        return False

    if backend_name in ("egl", "osmesa", ""):
        msg = (
            f"VisPy selected offscreen backend '{app_instance.backend_name}'. "
            "Install one of: PyQt5, PySide2, PyQt6, or PySide6 for an on-screen GUI."
        )
        if require_gui_backend:
            raise RuntimeError(msg)
        print(f"[WARN] {msg} Falling back to matplotlib UI.")
        return False

    print(f"[INFO] VisPy backend: {app_instance.backend_name}")
    return True

# ============================================================
# GLOBAL PARAMETERS - Easily scalable for large grids
# ============================================================
Nx, Ny = ARGS.nx, ARGS.ny
dx = dy = ARGS.dx

# Coherence & potential
try:
    negctrl_lam_scale = max(0.0, float(os.environ.get("RC_NEGCTRL_LAM_SCALE", "1.0")))
except ValueError:
    negctrl_lam_scale = 1.0
def _env_scale(name: str, *, default: float = 1.0) -> float:
    try:
        return max(0.0, float(os.environ.get(name, str(default))))
    except ValueError:
        return float(default)

core_xi_scale = _env_scale("RC_CORE_XI_SCALE")
core_zeta_scale = _env_scale("RC_CORE_ZETA_SCALE")
core_kappa_scale = _env_scale("RC_CORE_KAPPA_SCALE")
core_mobility_scale = _env_scale("RC_CORE_MOBILITY_SCALE")
core_eta_id_scale = _env_scale("RC_CORE_ETA_ID_SCALE")
core_alpha_id_scale = _env_scale("RC_CORE_ALPHA_ID_SCALE")
lam_pot     = 0.5 * negctrl_lam_scale
xi_grad     = 0.2 * core_xi_scale
zeta_flux   = 0.001 * core_zeta_scale
try:
    readback_beta_rb = max(0.0, float(os.environ.get("RC_READBACK_BETA_RB", "1.0")))
except ValueError:
    readback_beta_rb = 1.0
zeta_flux_eff = zeta_flux * readback_beta_rb
READBACK_NULL_MODE = str(os.environ.get("RC_READBACK_NULL_MODE", "off")).strip().lower()
if READBACK_NULL_MODE not in {"off", "shuffle", "delay"}:
    print(f"[WARN] Invalid RC_READBACK_NULL_MODE='{READBACK_NULL_MODE}', falling back to 'off'.")
    READBACK_NULL_MODE = "off"
try:
    READBACK_DELAY_STEPS = max(0, int(os.environ.get("RC_READBACK_DELAY_STEPS", "20")))
except ValueError:
    READBACK_DELAY_STEPS = 20
try:
    READBACK_SHUFFLE_SEED = int(os.environ.get("RC_READBACK_SHUFFLE_SEED", str(ARGS.seed if ARGS.seed is not None else 0)))
except ValueError:
    READBACK_SHUFFLE_SEED = int(ARGS.seed if ARGS.seed is not None else 0)
READBACK_NULL_POLICY_ID = "v19_readback_null_controls_v1"
READBACK_SHUFFLE_POLICY = "fixed_per_seed_spatial_permutation"
OPERATOR_TENSOR_TELEMETRY_CONTRACT_ID = "p28c_operator_tensor_telemetry_contract_v1"
OPERATOR_TENSOR_TELEMETRY_CONTRACT_VERSION = "1.0.0"
OPERATOR_TENSOR_DUMP_ENV = "RC_READBACK_OPERATOR_TENSOR_DUMP"
OPERATOR_TENSOR_DUMP_ENABLED = os.environ.get(OPERATOR_TENSOR_DUMP_ENV, "0").strip() == "1"
OPERATOR_TENSOR_COORDINATE_CONVENTION = {
    "basis": "grid_xy",
    "component_order": ["xx", "xy", "yy"],
    "symmetry_assumed": True,
    "tensor_form": "[[xx, xy], [xy, yy]]",
    "units_or_scaling": "runtime_native",
    "downsample_policy": "same_as_field_dump",
    "vector_alignment_basis": "same_grid_xy_as_Jx_Jy_and_gradC_dx_gradC_dy",
}
OPERATOR_TENSOR_STAGE_SEMANTICS = {
    "post_K_raw": "raw operator tensor before regularization/effective inversion",
    "post_K_regularized": "regularized/effective operator tensor if emitted by a later contract version",
    "post_g_postblend": "metric tensor after blend and regularization",
}
OPERATOR_TENSOR_REQUIRED_FIELD_KEYS = [
    "post_K_raw__K_raw_xx_field",
    "post_K_raw__K_raw_xy_field",
    "post_K_raw__K_raw_yy_field",
]
OPERATOR_TENSOR_PREFERRED_FIELD_KEYS = [
    "post_K_raw__grad_term_xx_field",
    "post_K_raw__grad_term_xy_field",
    "post_K_raw__grad_term_yy_field",
    "post_K_raw__rb_term_xx_field",
    "post_K_raw__rb_term_xy_field",
    "post_K_raw__rb_term_yy_field",
    "post_K_raw__id_term_xx_field",
    "post_K_raw__id_term_xy_field",
    "post_K_raw__id_term_yy_field",
    "post_g_postblend__g_xx_field",
    "post_g_postblend__g_xy_field",
    "post_g_postblend__g_yy_field",
]
P29_NATIVE_C_CHECKPOINT_CONTRACT_ID = "p29c_native_c_checkpoint_contract_v1"
P29_NATIVE_C_CHECKPOINT_CONTRACT_VERSION = "1.0.0"
P29_NATIVE_C_CHECKPOINT_DUMP_ENV = "RC_P29_NATIVE_C_CHECKPOINT_DUMP"
P29_NATIVE_C_CHECKPOINT_STEPS_ENV = "RC_P29_NATIVE_C_CHECKPOINT_STEPS"
P29_NATIVE_C_CHECKPOINT_ROLES_ENV = "RC_P29_NATIVE_C_CHECKPOINT_ROLES"
P29_NATIVE_C_CHECKPOINT_DIR_ENV = "RC_P29_NATIVE_C_CHECKPOINT_DIR"
P29_NATIVE_C_CHECKPOINT_DEFAULT_DIR = "outputs/p29/native-c-checkpoints"
P29_NATIVE_C_CHECKPOINT_ALLOWED_ROLES = {"S0", "S1", "declared_checkpoint"}


def _parse_p29_native_c_checkpoint_config() -> dict[str, Any]:
    """Parse Paper-29C checkpoint env vars without exporting checkpoints yet."""
    raw_enabled = os.environ.get(P29_NATIVE_C_CHECKPOINT_DUMP_ENV)
    raw_enabled_norm = "" if raw_enabled is None else raw_enabled.strip()
    if raw_enabled is None:
        enabled = False
        enabled_state = "absent"
    elif raw_enabled_norm in {"", "0"}:
        enabled = False
        enabled_state = "disabled"
    elif raw_enabled_norm == "1":
        enabled = True
        enabled_state = "enabled"
    else:
        raise ValueError(
            f"{P29_NATIVE_C_CHECKPOINT_DUMP_ENV} must be exactly '1' to enable "
            "or absent/'0'/empty to disable; got "
            f"{raw_enabled!r}"
        )

    requested_steps: list[int] = []
    checkpoint_roles: dict[int, str] = {}
    output_dir = os.environ.get(P29_NATIVE_C_CHECKPOINT_DIR_ENV, P29_NATIVE_C_CHECKPOINT_DEFAULT_DIR).strip()
    if not output_dir:
        output_dir = P29_NATIVE_C_CHECKPOINT_DEFAULT_DIR

    if enabled:
        raw_steps = os.environ.get(P29_NATIVE_C_CHECKPOINT_STEPS_ENV, "")
        if raw_steps.strip():
            seen_steps: set[int] = set()
            for token in raw_steps.split(","):
                part = token.strip()
                if not part:
                    raise ValueError(f"{P29_NATIVE_C_CHECKPOINT_STEPS_ENV} contains an empty step token")
                try:
                    step_value = int(part)
                except ValueError as exc:
                    raise ValueError(
                        f"{P29_NATIVE_C_CHECKPOINT_STEPS_ENV} must contain integer steps; got {part!r}"
                    ) from exc
                if step_value < 0:
                    raise ValueError(f"{P29_NATIVE_C_CHECKPOINT_STEPS_ENV} cannot contain negative step {step_value}")
                if step_value in seen_steps:
                    raise ValueError(f"{P29_NATIVE_C_CHECKPOINT_STEPS_ENV} contains duplicate step {step_value}")
                seen_steps.add(step_value)
                requested_steps.append(step_value)
            requested_steps.sort()

        raw_roles = os.environ.get(P29_NATIVE_C_CHECKPOINT_ROLES_ENV, "")
        if raw_roles.strip():
            for token in raw_roles.split(","):
                part = token.strip()
                if not part or ":" not in part:
                    raise ValueError(
                        f"{P29_NATIVE_C_CHECKPOINT_ROLES_ENV} entries must be step:role pairs; got {part!r}"
                    )
                step_text, role_text = [item.strip() for item in part.split(":", 1)]
                try:
                    role_step = int(step_text)
                except ValueError as exc:
                    raise ValueError(
                        f"{P29_NATIVE_C_CHECKPOINT_ROLES_ENV} role step must be an integer; got {step_text!r}"
                    ) from exc
                if role_step not in requested_steps:
                    raise ValueError(
                        f"{P29_NATIVE_C_CHECKPOINT_ROLES_ENV} names step {role_step}, "
                        f"which is not requested by {P29_NATIVE_C_CHECKPOINT_STEPS_ENV}"
                    )
                if role_text not in P29_NATIVE_C_CHECKPOINT_ALLOWED_ROLES:
                    raise ValueError(
                        f"{P29_NATIVE_C_CHECKPOINT_ROLES_ENV} role must be one of "
                        f"{sorted(P29_NATIVE_C_CHECKPOINT_ALLOWED_ROLES)}; got {role_text!r}"
                    )
                if role_step in checkpoint_roles:
                    raise ValueError(f"{P29_NATIVE_C_CHECKPOINT_ROLES_ENV} duplicates role for step {role_step}")
                checkpoint_roles[role_step] = role_text
        for step_value in requested_steps:
            checkpoint_roles.setdefault(step_value, "declared_checkpoint")

    return {
        "contract_id": P29_NATIVE_C_CHECKPOINT_CONTRACT_ID,
        "contract_version": P29_NATIVE_C_CHECKPOINT_CONTRACT_VERSION,
        "dump_env": P29_NATIVE_C_CHECKPOINT_DUMP_ENV,
        "steps_env": P29_NATIVE_C_CHECKPOINT_STEPS_ENV,
        "roles_env": P29_NATIVE_C_CHECKPOINT_ROLES_ENV,
        "dir_env": P29_NATIVE_C_CHECKPOINT_DIR_ENV,
        "enabled": enabled,
        "enabled_state": enabled_state,
        "requested_steps": requested_steps,
        "roles": {str(key): checkpoint_roles[key] for key in sorted(checkpoint_roles)},
        "output_dir": output_dir,
        "step": "p29c_step3_flag_plumbing_no_export",
        "export_enabled_in_this_step": bool(enabled and requested_steps),
        "availability_hint": (
            "native_C_checkpoint_export_requested"
            if enabled and requested_steps
            else "native_C_checkpoint_unavailable_no_requested_steps"
            if enabled
            else "native_C_checkpoint_unavailable_dump_disabled"
        ),
        "replay_authority": "unavailable_until_29c_step7_export_reload_validation",
    }


P29_NATIVE_C_CHECKPOINT_CONFIG = _parse_p29_native_c_checkpoint_config()


def _p29_native_c_checkpoint_safe_token(value: object, *, fallback: str = "unknown") -> str:
    text = str(value if value is not None else fallback).strip() or fallback
    out = []
    for ch in text:
        if ch.isalnum() or ch in ("-", "_"):
            out.append(ch)
        else:
            out.append("-")
    token = "".join(out).strip("-_")
    return token[:80] if token else fallback


def _p29_native_c_checkpoint_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _p29_native_c_checkpoint_role(step: int) -> str:
    return str(P29_NATIVE_C_CHECKPOINT_CONFIG["roles"].get(str(int(step)), "declared_checkpoint"))


def _p29_native_c_checkpoint_run_id() -> str:
    if APPENDIX_C_SPLIT_RUN_ID:
        return _p29_native_c_checkpoint_safe_token(APPENDIX_C_SPLIT_RUN_ID)
    return _p29_native_c_checkpoint_safe_token(
        f"{SIM_FAMILY}-{SIM_VERSION}-seed{ARGS.seed}-nx{ARGS.nx}-ny{ARGS.ny}-steps{ARGS.headless_steps}"
    )


def _p29_native_c_checkpoint_source_short() -> str:
    if "INIT_SOURCE" in globals() and INIT_SOURCE == "compiled_field" and INIT_FIELD_PATH:
        return _p29_native_c_checkpoint_safe_token(Path(str(INIT_FIELD_PATH)).parent.name)
    return _p29_native_c_checkpoint_safe_token("blob-init")


def _p29_native_c_checkpoint_envelope_short() -> str:
    return _p29_native_c_checkpoint_safe_token(
        f"{domain_mode}-homeostat-{HOMEOSTAT_MODE}-nonlocal-{nonlocal_mode}-closure-{closure_mode}"
    )


def _p29_native_c_checkpoint_sidecar(
    *,
    step: int,
    role: str,
    npz_path: Path,
    c_shape: tuple[int, int],
    c_dtype: str,
    npz_sha256: str,
) -> dict[str, Any]:
    source_ref = INIT_FIELD_PATH if "INIT_FIELD_PATH" in globals() and INIT_FIELD_PATH else "configs/blobs.json"
    source_sha = INIT_FIELD_SHA256 if "INIT_FIELD_SHA256" in globals() and INIT_FIELD_SHA256 else ""
    envelope_id = (
        f"domain={domain_mode};homeostat={HOMEOSTAT_MODE};nonlocal={nonlocal_mode};"
        f"closure={closure_mode};domain_adapt_interval={domain_adapt_interval}"
    )
    return {
        "schema_id": "p29c_native_C_checkpoint_sidecar_v1",
        "contract_id": P29_NATIVE_C_CHECKPOINT_CONTRACT_ID,
        "contract_version": P29_NATIVE_C_CHECKPOINT_CONTRACT_VERSION,
        "created_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "checkpoint_id": npz_path.stem,
        "checkpoint_role": role,
        "step_id": int(step),
        "seed": ARGS.seed,
        "runtime_shape": [int(Nx), int(Ny)],
        "C_key": "C0",
        "C_dtype": c_dtype,
        "C_shape": [int(c_shape[0]), int(c_shape[1])],
        "C_layout": "native_simulator_C_array_order_nx_ny",
        "axis0_semantics": "x",
        "axis1_semantics": "y",
        "dx": float(dx),
        "export_command": {
            "argv": sys.argv,
            "env": {
                P29_NATIVE_C_CHECKPOINT_DUMP_ENV: os.environ.get(P29_NATIVE_C_CHECKPOINT_DUMP_ENV),
                P29_NATIVE_C_CHECKPOINT_STEPS_ENV: os.environ.get(P29_NATIVE_C_CHECKPOINT_STEPS_ENV),
                P29_NATIVE_C_CHECKPOINT_ROLES_ENV: os.environ.get(P29_NATIVE_C_CHECKPOINT_ROLES_ENV),
                P29_NATIVE_C_CHECKPOINT_DIR_ENV: os.environ.get(P29_NATIVE_C_CHECKPOINT_DIR_ENV),
            },
        },
        "runtime_script": SIM_SCRIPT_RELATIVE,
        "runtime_script_hash": SIM_SCRIPT_HASH,
        "runtime_script_sha256": SIM_SCRIPT_HASH,
        "source_landscape_ref": source_ref,
        "source_landscape_sha256": source_sha,
        "envelope_id": envelope_id,
        "runtime_envelope_id": envelope_id,
        "init_field_compatibility_marker": "p29c_C0_native_init_field_v1",
        "npz_path": str(npz_path),
        "npz_ref": str(npz_path),
        "npz_sha256": npz_sha256,
        "replay_authority": "C_initialized_replay_only",
        "unsupported_state": {
            "operator_runtime_state_restored": False,
            "domain_dynamic_state_restored": False,
            "random_state_restored": False,
            "identity_tensor_state_restored": False,
            "claim_downgrades": [
                "operator_state_claims_downgraded",
                "exact_domain_state_claims_downgraded",
                "deterministic_native_snapshot_restore_claims_blocked",
                "native_snapshot_restore_authority_blocked",
                "C_initialized_replay_authority_only",
            ],
        },
        "optional_metadata": {
            "domain_homeostat_config_refs": [],
            "readback_field_dump_refs": [],
            "perturbation_id": None,
            "run_id": _p29_native_c_checkpoint_run_id(),
            "telemetry_jsonl_ref": telemetry_jsonl_path_for_run,
            "field_dump_ref": (
                str(Path(telemetry_jsonl_path_for_run).with_suffix(".fields.npz"))
                if telemetry_jsonl_path_for_run
                else None
            ),
            "artifact_hashes": {},
            "notes": ["v1 checkpoint exports C only and does not restore operator/domain/random/identity state."],
        },
    }


def _load_p29_native_c_checkpoint_reload_provenance() -> dict[str, Any]:
    if INIT_SOURCE != "compiled_field" or not INIT_FIELD_PATH:
        return {
            "is_p29_native_c_checkpoint_reload": False,
            "checkpoint_sidecar_ref": None,
            "checkpoint_sidecar_sha256": None,
            "checkpoint_step_id": None,
            "checkpoint_role": None,
            "checkpoint_replay_authority": None,
            "checkpoint_unsupported_state": {},
            "checkpoint_runtime_shape": None,
            "checkpoint_runtime_envelope_id": None,
            "checkpoint_runtime_script_hash": None,
        }
    sidecar_path = Path(str(INIT_FIELD_PATH)).with_suffix(".json")
    if not sidecar_path.exists():
        return {
            "is_p29_native_c_checkpoint_reload": False,
            "checkpoint_sidecar_ref": None,
            "checkpoint_sidecar_sha256": None,
            "checkpoint_step_id": None,
            "checkpoint_role": None,
            "checkpoint_replay_authority": None,
            "checkpoint_unsupported_state": {},
            "checkpoint_runtime_shape": None,
            "checkpoint_runtime_envelope_id": None,
            "checkpoint_runtime_script_hash": None,
        }
    try:
        sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "is_p29_native_c_checkpoint_reload": False,
            "checkpoint_sidecar_ref": str(sidecar_path),
            "checkpoint_sidecar_sha256": None,
            "checkpoint_sidecar_error": str(exc),
            "checkpoint_step_id": None,
            "checkpoint_role": None,
            "checkpoint_replay_authority": None,
            "checkpoint_unsupported_state": {},
            "checkpoint_runtime_shape": None,
            "checkpoint_runtime_envelope_id": None,
            "checkpoint_runtime_script_hash": None,
        }
    is_checkpoint = sidecar.get("schema_id") == "p29c_native_C_checkpoint_sidecar_v1"
    return {
        "is_p29_native_c_checkpoint_reload": bool(is_checkpoint),
        "checkpoint_sidecar_ref": str(sidecar_path),
        "checkpoint_sidecar_sha256": (
            _p29_native_c_checkpoint_sha256(sidecar_path) if is_checkpoint else None
        ),
        "checkpoint_step_id": sidecar.get("step_id") if is_checkpoint else None,
        "checkpoint_role": sidecar.get("checkpoint_role") if is_checkpoint else None,
        "checkpoint_replay_authority": sidecar.get("replay_authority") if is_checkpoint else None,
        "checkpoint_unsupported_state": sidecar.get("unsupported_state", {}) if is_checkpoint else {},
        "checkpoint_runtime_shape": sidecar.get("runtime_shape") if is_checkpoint else None,
        "checkpoint_runtime_envelope_id": sidecar.get("runtime_envelope_id") if is_checkpoint else None,
        "checkpoint_runtime_script_hash": sidecar.get("runtime_script_hash") if is_checkpoint else None,
    }


def _maybe_export_p29_native_c_checkpoint(step: int, C_tensor: torch.Tensor) -> None:
    if not P29_NATIVE_C_CHECKPOINT_CONFIG["enabled"]:
        return
    requested_steps = set(int(x) for x in P29_NATIVE_C_CHECKPOINT_CONFIG["requested_steps"])
    if int(step) not in requested_steps:
        return
    role = _p29_native_c_checkpoint_role(int(step))
    output_root = Path(str(P29_NATIVE_C_CHECKPOINT_CONFIG["output_dir"]))
    run_id = _p29_native_c_checkpoint_run_id()
    out_dir = output_root / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    runtime_hash8 = SIM_SCRIPT_HASH[:8]
    source_short = _p29_native_c_checkpoint_source_short()
    envelope_short = _p29_native_c_checkpoint_envelope_short()
    seed_token = _p29_native_c_checkpoint_safe_token(ARGS.seed, fallback="none")
    stem = (
        f"p29c-native-C-{source_short}-{envelope_short}-"
        f"seed{seed_token}-step{int(step)}-{role}-{runtime_hash8}"
    )
    npz_path = out_dir / f"{stem}.npz"
    sidecar_path = out_dir / f"{stem}.json"
    if npz_path.exists() or sidecar_path.exists():
        raise FileExistsError(f"P29 native C checkpoint target already exists: {npz_path} or {sidecar_path}")
    arr = C_tensor.detach().to(dtype=torch.float32).cpu().numpy()
    if arr.ndim != 2 or arr.shape != (int(Nx), int(Ny)):
        raise ValueError(f"P29 native C checkpoint C shape must be {(int(Nx), int(Ny))}; got {arr.shape}")
    if not np.isfinite(arr).all():
        raise ValueError("P29 native C checkpoint C contains non-finite values")
    np.savez_compressed(npz_path, C0=arr.astype(np.float32, copy=False))
    npz_sha = _p29_native_c_checkpoint_sha256(npz_path)
    sidecar = _p29_native_c_checkpoint_sidecar(
        step=int(step),
        role=role,
        npz_path=npz_path,
        c_shape=(int(arr.shape[0]), int(arr.shape[1])),
        c_dtype=str(arr.dtype),
        npz_sha256=npz_sha,
    )
    sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[P29C_CHECKPOINT] step={int(step)} role={role} npz={npz_path} sidecar={sidecar_path}")
kappa_grad  = 2.0 * core_kappa_scale
metric_blend = 0.0225
if ARGS.metric_blend is not None:
    metric_blend = ARGS.metric_blend
mobility    = 0.2 * core_mobility_scale
C_min = 0.0
C_display_max = 5.0
C_emergency_abs_cap = max(
    C_display_max,
    float(os.environ.get("RC_V19_C_EMERGENCY_ABS_CAP", f"{C_display_max:.16g}")),
)
C_init_clip_max = max(
    C_emergency_abs_cap,
    float(os.environ.get("RC_V19_C_INIT_CLIP_MAX", "1000000.0")),
)

# Identity parameters (increased for larger grids)
max_identities        = 64
g_id                  = 0.35   # growth from coherence
d_id                  = 0.28   # decay
D_id                  = 0.12   # diffusion
id_birth_amp          = 0.6
id_birth_sigma        = 1.5
id_birth_interval     = 25
id_birth_per_step     = 2
id_min_mass           = 3e-3
eta_id                = 0.1 * core_eta_id_scale   # identity -> geometry coupling
alpha_id              = 0.08 * core_alpha_id_scale   # identity -> coherence source
id_cont_source_scale  = 0.15  # continuous substrate source from intrinsic spark field
id_cont_collapse_ref  = 0.08  # collapse observability reference level

# New: birth conditions (v11)
spark_birth_sparks_min = 20     # need this many spark pixels to allow birth
I_global_mass_cap      = None    # set from initial structured coherence mass after initialization
I_cap_fraction         = ARGS.identity_cap_fraction
coherence_bg_floor     = ARGS.coherence_bg_floor
I_birth_gate_fraction  = ARGS.identity_birth_gate_fraction
closure_mode           = ARGS.closure_mode
events_control_in_core = ARGS.events_control_in_core
closure_softness       = ARGS.closure_softness
spark_softness         = ARGS.spark_softness
spark_threshold_base   = float(ARGS.spark_threshold_base)
spark_threshold_closure_slope = float(ARGS.spark_threshold_closure_slope)
collapse_softness      = ARGS.collapse_softness
nonlocal_mode          = ARGS.nonlocal_mode
nonlocal_strength      = ARGS.nonlocal_strength
nonlocal_kernel_passes = ARGS.nonlocal_kernel_passes
operator_diagnostics   = ARGS.operator_diagnostics
operator_diag_interval = ARGS.operator_diagnostics_interval
domain_mode            = ARGS.domain_mode
domain_adapt_strength  = ARGS.domain_adapt_strength
domain_adapt_interval  = ARGS.domain_adapt_interval
NONLOCAL_KERNEL_SIGMA_CELLS = float(nonlocal_kernel_passes)
NONLOCAL_KERNEL_FFT = None
DOMAIN_BASE_GRID_X = None
DOMAIN_BASE_GRID_Y = None

# CFL / dt
cfl_safety  = 0.3

# Spark detection
spark_rel_det_thresh  = 0.15
spark_rel_grad_thresh = 0.30

# v19 metric/K regularization: relative scale-aware semantics with explicit emergency floors.
METRIC_REG_POLICY_ID = "v19_metric_reg_relative_spd_v1"
METRIC_REG_MODE = "relative_spd"
METRIC_DETG_REF_QUANTILE = 0.50
METRIC_DETG_REF_METHOD = "nearest_rank_quantile_finite_fill0"
METRIC_DETG_FLOOR_FRAC = 1e-3
METRIC_DETG_CAP_MULT = 1e3
METRIC_EIG_FLOOR_FRAC = 1e-3
METRIC_EIG_SHIFT_MAX_FRAC = 2.0
METRIC_EMERGENCY_DETG_MIN = 1e-9
K_REG_POLICY_ID = "v19_k_reg_relative_spd_v1"
K_REG_MODE = "relative_spd"
K_REL_EIG_FLOOR_FRAC = 1e-3
K_REL_EIG_SHIFT_MAX_FRAC = 2.0
K_REL_DET_FLOOR_FRAC = 1e-6
K_EMERGENCY_DET_MIN = float(ARGS.detk_min)
K_EMERGENCY_EIG_MIN = float(ARGS.eig_min)
K_ISO_EPS = float(ARGS.k_iso_eps)
OP_CONDK_OCC_THRESH = 1e3
OP_DETK_OCC_THRESH  = 10.0 * K_EMERGENCY_DET_MIN
OP_DETG_OCC_THRESH  = 10.0 * METRIC_EMERGENCY_DETG_MIN
DOMAIN_SCALE_GAIN = 0.15

SPARK_THRESHOLD_FORMULA_POLICY_PAYLOAD = build_spark_threshold_policy_payload(
    base=spark_threshold_base,
    closure_slope=spark_threshold_closure_slope,
)
SPARK_THRESHOLD_FORMULA_POLICY_HASH = canonical_spark_threshold_policy_hash(
    SPARK_THRESHOLD_FORMULA_POLICY_PAYLOAD
)

eps = 1e-12
FIELD_PERSIST_Q = float(os.environ.get("RC_FIELD_PERSIST_Q", "0.05"))
FIELD_PERSIST_DOWNSAMPLE = max(1, int(os.environ.get("RC_FIELD_PERSIST_DOWNSAMPLE", "4")))
METRIC_REG_SEVERITY_SAMPLES: list[float] = []
METRIC_REG_FALLBACK_FRAC_SAMPLES: list[float] = []
K_REG_SEVERITY_SAMPLES: list[float] = []
K_REG_EIG_SHIFT_REL_SAMPLES: list[float] = []
K_REG_TRACE_ABS_REF_SAMPLES: list[float] = []
K_REG_TRACE_ABS_MAX_SAMPLES: list[float] = []
READBACK_INJECTION_NORM_STEP_SAMPLES: list[float] = []
READBACK_TERM_UPDATE_NORM_STEP_SAMPLES: list[float] = []
READBACK_DELAY_QUEUE_X: deque[torch.Tensor] = deque(maxlen=max(1, READBACK_DELAY_STEPS))
READBACK_DELAY_QUEUE_Y: deque[torch.Tensor] = deque(maxlen=max(1, READBACK_DELAY_STEPS))
READBACK_DELAY_WARMUP_COUNT = 0
READBACK_DELAY_ACTIVE_COUNT = 0
READBACK_SHUFFLE_PERM_CACHE: dict[tuple[str, int], torch.Tensor] = {}


def _emit_p18_knob_echo() -> None:
    applied_knobs = {
        "closure_mode": str(closure_mode),
        "domain_mode": str(domain_mode),
        "nonlocal_mode": str(nonlocal_mode),
        "nonlocal_strength": float(nonlocal_strength),
        "nonlocal_kernel_passes": int(nonlocal_kernel_passes),
        "homeostat_mode": str(HOMEOSTAT_MODE),
        "homeostat_target": str(ARGS.homeostat_target),
        "homeostat_setpoint": str(ARGS.homeostat_setpoint),
        "homeostat_gain": float(ARGS.homeostat_gain),
        "homeostat_cap": float(ARGS.homeostat_cap),
        "homeostat_ema_gamma": float(ARGS.homeostat_ema_gamma),
        "homeostat_source_shape": str(ARGS.homeostat_source_shape),
        "homeostat_source_cap": float(ARGS.homeostat_source_cap),
        "homeostat_source_balance": str(ARGS.homeostat_source_balance),
        "identity_cap_fraction": float(ARGS.identity_cap_fraction),
        "identity_birth_gate_fraction": float(ARGS.identity_birth_gate_fraction),
        "spark_threshold_policy_id": SPARK_THRESHOLD_FORMULA_POLICY_ID,
        "spark_threshold_formula": SPARK_THRESHOLD_FORMULA_EXPRESSION,
        "spark_threshold_base": float(spark_threshold_base),
        "spark_threshold_closure_slope": float(spark_threshold_closure_slope),
        "spark_threshold_policy_hash": SPARK_THRESHOLD_FORMULA_POLICY_HASH,
        "spark_threshold_policy_hash_canonicalization": SPARK_THRESHOLD_FORMULA_CANONICALIZATION,
        "j_guard_mode": J_GUARD_MODE,
        "j_guard_radius_max": float(J_GUARD_RADIUS_MAX),
        "j_guard_rational_p": float(J_GUARD_RATIONAL_P),
        "j_guard_radius_eps": float(J_GUARD_RADIUS_EPS),
        "metric_blend": float(metric_blend),
        "metric_reg_policy_id": METRIC_REG_POLICY_ID,
        "metric_reg_mode": METRIC_REG_MODE,
        "metric_detg_ref_method": METRIC_DETG_REF_METHOD,
        "metric_detg_ref_quantile": float(METRIC_DETG_REF_QUANTILE),
        "metric_detg_floor_frac": float(METRIC_DETG_FLOOR_FRAC),
        "metric_detg_cap_mult": float(METRIC_DETG_CAP_MULT),
        "metric_eig_floor_frac": float(METRIC_EIG_FLOOR_FRAC),
        "metric_eig_shift_max_frac": float(METRIC_EIG_SHIFT_MAX_FRAC),
        "metric_emergency_detg_min": float(METRIC_EMERGENCY_DETG_MIN),
        "k_reg_policy_id": K_REG_POLICY_ID,
        "k_reg_mode": K_REG_MODE,
        "k_rel_eig_floor_frac": float(K_REL_EIG_FLOOR_FRAC),
        "k_rel_eig_shift_max_frac": float(K_REL_EIG_SHIFT_MAX_FRAC),
        "k_rel_det_floor_frac": float(K_REL_DET_FLOOR_FRAC),
        "k_emergency_det_min": float(K_EMERGENCY_DET_MIN),
        "k_emergency_eig_min": float(K_EMERGENCY_EIG_MIN),
        "k_iso_eps": float(K_ISO_EPS),
        "legacy_arg_detk_reg_mode": str(ARGS.detk_reg_mode),
        "legacy_arg_detk_min": float(ARGS.detk_min),
        "legacy_arg_eig_min": float(ARGS.eig_min),
        "legacy_arg_eig_shift_max": (None if ARGS.eig_shift_max is None else float(ARGS.eig_shift_max)),
        "xi_grad_scale": float(core_xi_scale),
        "zeta_flux_scale": float(core_zeta_scale),
        "readback_beta_rb": float(readback_beta_rb),
        "readback_null_mode": READBACK_NULL_MODE,
        "readback_delay_steps": int(READBACK_DELAY_STEPS),
        "readback_shuffle_seed": int(READBACK_SHUFFLE_SEED),
        "readback_null_policy_id": READBACK_NULL_POLICY_ID,
        "operator_tensor_telemetry_contract_id": OPERATOR_TENSOR_TELEMETRY_CONTRACT_ID,
        "operator_tensor_telemetry_contract_version": OPERATOR_TENSOR_TELEMETRY_CONTRACT_VERSION,
        "operator_tensor_dump_env": OPERATOR_TENSOR_DUMP_ENV,
        "operator_tensor_dump_enabled": bool(OPERATOR_TENSOR_DUMP_ENABLED),
        "operator_tensor_runtime_script_hash": SIM_SCRIPT_HASH,
        "p29_native_c_checkpoint_contract_id": P29_NATIVE_C_CHECKPOINT_CONTRACT_ID,
        "p29_native_c_checkpoint_contract_version": P29_NATIVE_C_CHECKPOINT_CONTRACT_VERSION,
        "p29_native_c_checkpoint_dump_env": P29_NATIVE_C_CHECKPOINT_DUMP_ENV,
        "p29_native_c_checkpoint_dump_enabled": bool(P29_NATIVE_C_CHECKPOINT_CONFIG["enabled"]),
        "p29_native_c_checkpoint_requested_steps": list(P29_NATIVE_C_CHECKPOINT_CONFIG["requested_steps"]),
        "p29_native_c_checkpoint_export_enabled": bool(
            P29_NATIVE_C_CHECKPOINT_CONFIG["export_enabled_in_this_step"]
        ),
        "p29_native_c_checkpoint_availability_hint": P29_NATIVE_C_CHECKPOINT_CONFIG["availability_hint"],
        "kappa_grad_scale": float(core_kappa_scale),
        "mobility_scale": float(core_mobility_scale),
        "eta_id_scale": float(core_eta_id_scale),
        "alpha_id_scale": float(core_alpha_id_scale),
        "lam_pot_scale": float(negctrl_lam_scale),
    }
    payload = {"applied_knobs": applied_knobs}
    print("[P18_KNOB_ECHO] " + json.dumps(payload, sort_keys=True, separators=(",", ":")))


_emit_p18_knob_echo()

# Paper-14 iteration-2.1: in-memory stage hooks (no persistence yet).
readback_hooks = InMemoryHookRecorder(enabled=(os.environ.get("RC_READBACK_HOOKS", "1") != "0"))
hook_missing_steps = []
telemetry_jsonl_path_for_run: str | None = None
atexit.register(readback_hooks.close)


def _hook_step():
    return int(step_counter) if "step_counter" in globals() else None


def _hook(stage, **payload):
    global telemetry_jsonl_path_for_run
    if not readback_hooks.enabled:
        return
    if not getattr(_hook, "_configured", False):
        if "HEADLESS_MODE" in globals() and HEADLESS_MODE:
            telemetry_base_dir = os.environ.get("RC_READBACK_TELEMETRY_BASE_DIR", "outputs/readback-telemetry").strip()
            if not telemetry_base_dir:
                telemetry_base_dir = "outputs/readback-telemetry"
            telemetry_path = default_telemetry_jsonl_path(
                sim_tag=os.path.splitext(os.path.basename(__file__))[0],
                seed=ARGS.seed,
                base_dir=telemetry_base_dir,
            )
            readback_hooks.enable_jsonl(
                telemetry_path,
                metadata={
                    "sim_version": os.path.splitext(os.path.basename(__file__))[0],
                    "sim_family": SIM_FAMILY,
                    "sim_device": SIM_DEVICE_CLASS,
                    "sim_script": SIM_SCRIPT_RELATIVE,
                    "sim_script_name": SIM_SCRIPT_NAME,
                    "sim_script_hash": SIM_SCRIPT_HASH,
                    "explore_lane_note": EXPLORE_LANE_NOTE,
                    "spark_semantics": SPARK_SEMANTICS,
                    "split_semantics": SPLIT_SEMANTICS,
                    "shadow_split_semantics": SHADOW_SPLIT_SEMANTICS,
                    "witness_surface": RUNTIME_WITNESS_SURFACE,
                    "witness_kind": RUNTIME_WITNESS_KIND,
                    "witness_non_promotion": bool(WITNESS_NON_PROMOTION),
                    "topology_witness_policy_id": TOPOLOGY_WITNESS_POLICY_ID,
                    "shadow_partition_policy_id": SHADOW_PARTITION_POLICY_ID,
                    "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME,
                    "normal_form_witness_enabled": bool(NORMAL_FORM_WITNESS_ENABLED),
                    "normal_form_authoritative_fitting_surface": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
                    "normal_form_comparison_surface": NORMAL_FORM_COMPARISON_SURFACE,
                    "normal_form_authoritative_fitting_surface_policy_id": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE_POLICY_ID,
                    "normal_form_candidate_policy_id": NORMAL_FORM_CANDIDATE_POLICY_ID,
                    "normal_form_quartic_fit_policy_id": NORMAL_FORM_QUARTIC_FIT_POLICY_ID,
                    "normal_form_persistence_policy_id": NORMAL_FORM_PERSISTENCE_POLICY_ID,
                    "appendix_c_event_enabled": bool(APPENDIX_C_EVENT_ENABLED),
                    "appendix_c_event_policy_id": APPENDIX_C_EVENT_POLICY_ID,
                    "appendix_c_action_enabled": bool(APPENDIX_C_ACTION_ENABLED),
                    "appendix_c_action_policy_id": APPENDIX_C_ACTION_POLICY_ID,
                    "appendix_c_action_policy_sha256": APPENDIX_C_ACTION_POLICY_SHA256,
                    "appendix_c_instrumentation_enabled": bool(APPENDIX_C_INSTRUMENTATION_ENABLED),
                    "appendix_c_instrumentation_policy_id": APPENDIX_C_INSTRUMENTATION_POLICY_ID,
                    "appendix_c_instrumentation_policy_sha256": APPENDIX_C_INSTRUMENTATION_POLICY_SHA256,
                    "appendix_c_instrumentation_mode": APPENDIX_C_INSTRUMENTATION_MODE,
                    "appendix_c_instrumentation_validation_path": APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH,
                    "appendix_c_instrumentation_sample_denominator_kind": APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND,
                    "appendix_c_split_enabled": bool(APPENDIX_C_SPLIT_ENABLED),
                    "appendix_c_split_policy_id": APPENDIX_C_SPLIT_POLICY_ID,
                    "appendix_c_split_policy_sha256": APPENDIX_C_SPLIT_POLICY_SHA256,
                    "appendix_c_split_mode": APPENDIX_C_SPLIT_MODE,
                    "appendix_c_split_packet_id": APPENDIX_C_SPLIT_PACKET_ID,
                    "appendix_c_split_packet_reducer_policy_id": APPENDIX_C_SPLIT_PACKET_REDUCER_POLICY_ID,
                    "appendix_c_split_sampling_cadence_policy_id": APPENDIX_C_SPLIT_SAMPLING_CADENCE_POLICY_ID,
                    "appendix_c_split_run_id": APPENDIX_C_SPLIT_RUN_ID,
                    "appendix_c_split_feedback_enabled": bool(APPENDIX_C_SPLIT_FEEDBACK_ENABLED),
                    "appendix_c_split_feedback_policy_id": APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID,
                    "appendix_c_split_feedback_policy_sha256": APPENDIX_C_SPLIT_FEEDBACK_POLICY_SHA256,
                    "appendix_c_split_feedback_mode": APPENDIX_C_SPLIT_FEEDBACK_MODE,
                    "appendix_c_split_feedback_termination_policy_id": APPENDIX_C_SPLIT_FEEDBACK_TERMINATION_POLICY_ID,
                    "appendix_c_split_feedback_coupling_beta": float(
                        APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA
                    ),
                    "spark_proxy_direct_force_mode": SPARK_PROXY_DIRECT_FORCE_MODE,
                    "spark_proxy_direct_force_scale": float(SPARK_PROXY_DIRECT_FORCE_SCALE),
                    "guard_schema_version": GUARD_SCHEMA_VERSION,
                    "J_guard_mode": J_GUARD_MODE,
                    "J_guard_radius_max": float(J_GUARD_RADIUS_MAX),
                    "J_guard_rational_p": float(J_GUARD_RATIONAL_P),
                    "J_guard_radius_eps": float(J_GUARD_RADIUS_EPS),
                    "v_guard_mode": V_GUARD_MODE,
                    "v_guard_ref_quantile": float(V_GUARD_REF_QUANTILE),
                    "v_guard_ref_multiplier": float(V_GUARD_REF_MULTIPLIER),
                    "v_guard_radius_min": float(V_GUARD_RADIUS_MIN),
                    "v_guard_quantile_method": V_GUARD_QUANTILE_METHOD,
                    "v_guard_reference_stat": V_GUARD_REFERENCE_STAT,
                    "v_guard_stage": V_GUARD_STAGE,
                    "v_guard_claim_gate_enabled": bool(V_GUARD_CLAIM_GATE_ENABLED),
                    "v_guard_claim_gate_policy_id": V_GUARD_CLAIM_GATE_POLICY_ID,
                    "seed": ARGS.seed,
                    "headless": True,
                    "storage_mode": STORAGE_MODE if "STORAGE_MODE" in globals() else None,
                    "domain_mode": domain_mode,
                    "nonlocal_mode": nonlocal_mode,
                    "closure_mode": closure_mode,
                    "model_class": MODEL_CLASS,
                    "homeostat_mode": HOMEOSTAT_MODE,
                    "homeostat_source": HOMEOSTAT_SOURCE,
                    "homeostat_params_resolved": HOMEOSTAT_PARAMS_RESOLVED,
                    "homeostat_semantics_manifest": HOMEOSTAT_SEMANTICS_MANIFEST,
                    "homeostat_params_canonicalization": HOMEOSTAT_PARAMS_CANONICALIZATION,
                    "homeostat_params_hash": HOMEOSTAT_PARAMS_HASH,
                    "homeostat_h1_enabled": HOMEOSTAT_H1_ENABLED,
                    "homeostat_h2_requested": HOMEOSTAT_H2_REQUESTED,
                    "homeostat_h2_enabled": HOMEOSTAT_H2_ENABLED,
                    "homeostat_runtime_guard_reason": HOMEOSTAT_RUNTIME_GUARD_REASON,
                    "homeostat_source_scope": HOMEOSTAT_PROVENANCE_SOURCE_SCOPE,
                    "homeostat_allow_post_intervention_source": HOMEOSTAT_ALLOW_POST_INTERVENTION_SOURCE,
                    "homeostat_uses_post_intervention_source": False,
                    "homeostat_source_guard_policy_id": HOMEOSTAT_SOURCE_GUARD_POLICY_ID,
                    "beta_rb": readback_beta_rb,
                    "zeta_flux_eff": zeta_flux_eff,
                    "readback_null_mode": READBACK_NULL_MODE,
                    "readback_delay_steps": int(READBACK_DELAY_STEPS),
                    "readback_shuffle_seed": int(READBACK_SHUFFLE_SEED),
                    "readback_shuffle_policy": READBACK_SHUFFLE_POLICY,
                    "readback_null_policy_id": READBACK_NULL_POLICY_ID,
                    "operator_tensor_telemetry_contract_id": OPERATOR_TENSOR_TELEMETRY_CONTRACT_ID,
                    "operator_tensor_telemetry_contract_version": OPERATOR_TENSOR_TELEMETRY_CONTRACT_VERSION,
                    "operator_tensor_dump_env": OPERATOR_TENSOR_DUMP_ENV,
                    "operator_tensor_dump_enabled": bool(OPERATOR_TENSOR_DUMP_ENABLED),
                    "operator_tensor_dump_step": "p28c_step4_read_only_payloads_flag_gated",
                    "operator_tensor_runtime_script_hash": SIM_SCRIPT_HASH,
                    "operator_tensor_coordinate_convention": OPERATOR_TENSOR_COORDINATE_CONVENTION,
                    "operator_tensor_stage_semantics": OPERATOR_TENSOR_STAGE_SEMANTICS,
                    "operator_tensor_required_fields_emitted": (
                        OPERATOR_TENSOR_REQUIRED_FIELD_KEYS if OPERATOR_TENSOR_DUMP_ENABLED else []
                    ),
                    "operator_tensor_preferred_fields_emitted": (
                        OPERATOR_TENSOR_PREFERRED_FIELD_KEYS if OPERATOR_TENSOR_DUMP_ENABLED else []
                    ),
                    "operator_tensor_missing_preferred_tensor_fields": [],
                    "operator_tensor_l4_availability_hint": (
                        "tensor_payloads_present_l4_analyzer_not_yet_enabled"
                        if OPERATOR_TENSOR_DUMP_ENABLED
                        else "L4_unavailable_operator_tensor_dump_disabled"
                    ),
                    "p29_native_c_checkpoint_contract_id": P29_NATIVE_C_CHECKPOINT_CONTRACT_ID,
                    "p29_native_c_checkpoint_contract_version": P29_NATIVE_C_CHECKPOINT_CONTRACT_VERSION,
                    "p29_native_c_checkpoint_dump_env": P29_NATIVE_C_CHECKPOINT_DUMP_ENV,
                    "p29_native_c_checkpoint_steps_env": P29_NATIVE_C_CHECKPOINT_STEPS_ENV,
                    "p29_native_c_checkpoint_roles_env": P29_NATIVE_C_CHECKPOINT_ROLES_ENV,
                    "p29_native_c_checkpoint_dir_env": P29_NATIVE_C_CHECKPOINT_DIR_ENV,
                    "p29_native_c_checkpoint_dump_enabled": bool(P29_NATIVE_C_CHECKPOINT_CONFIG["enabled"]),
                    "p29_native_c_checkpoint_enabled_state": P29_NATIVE_C_CHECKPOINT_CONFIG["enabled_state"],
                    "p29_native_c_checkpoint_requested_steps": list(
                        P29_NATIVE_C_CHECKPOINT_CONFIG["requested_steps"]
                    ),
                    "p29_native_c_checkpoint_roles": dict(P29_NATIVE_C_CHECKPOINT_CONFIG["roles"]),
                    "p29_native_c_checkpoint_output_dir": P29_NATIVE_C_CHECKPOINT_CONFIG["output_dir"],
                    "p29_native_c_checkpoint_step": "p29c_step4_read_only_native_C_export_flag_gated",
                    "p29_native_c_checkpoint_export_enabled": bool(
                        P29_NATIVE_C_CHECKPOINT_CONFIG["export_enabled_in_this_step"]
                    ),
                    "p29_native_c_checkpoint_availability_hint": P29_NATIVE_C_CHECKPOINT_CONFIG[
                        "availability_hint"
                    ],
                    "p29_native_c_checkpoint_replay_authority": P29_NATIVE_C_CHECKPOINT_CONFIG[
                        "replay_authority"
                    ],
                    "init_mode": ARGS.init_mode,
                    "init_source": INIT_SOURCE,
                    "init_field_path": INIT_FIELD_PATH,
                    "init_field_key": INIT_FIELD_KEY,
                    "init_field_sha256": INIT_FIELD_SHA256,
                    "init_field_layout": INIT_FIELD_LAYOUT,
                    "init_field_meta_path": INIT_FIELD_META_PATH,
                    "init_field_manifest_summary": INIT_FIELD_MANIFEST_SUMMARY,
                    "init_flux_hints_mode": INIT_FLUX_HINTS_MODE,
                    "init_flux_hints_loaded": INIT_FLUX_HINTS_LOADED,
                    "p29_native_c_checkpoint_reload_provenance": P29_NATIVE_C_CHECKPOINT_RELOAD_PROVENANCE,
                    "negctrl_lam_scale": negctrl_lam_scale,
                    "metric_reg_policy_id": METRIC_REG_POLICY_ID,
                    "metric_reg_mode": METRIC_REG_MODE,
                    "metric_detg_ref_method": METRIC_DETG_REF_METHOD,
                    "metric_detg_ref_quantile": float(METRIC_DETG_REF_QUANTILE),
                    "metric_detg_floor_frac": float(METRIC_DETG_FLOOR_FRAC),
                    "metric_detg_cap_mult": float(METRIC_DETG_CAP_MULT),
                    "metric_eig_floor_frac": float(METRIC_EIG_FLOOR_FRAC),
                    "metric_eig_shift_max_frac": float(METRIC_EIG_SHIFT_MAX_FRAC),
                    "metric_emergency_detg_min": float(METRIC_EMERGENCY_DETG_MIN),
                    "k_reg_policy_id": K_REG_POLICY_ID,
                    "k_reg_mode": K_REG_MODE,
                    "k_rel_eig_floor_frac": float(K_REL_EIG_FLOOR_FRAC),
                    "k_rel_eig_shift_max_frac": float(K_REL_EIG_SHIFT_MAX_FRAC),
                    "k_rel_det_floor_frac": float(K_REL_DET_FLOOR_FRAC),
                    "k_emergency_det_min": float(K_EMERGENCY_DET_MIN),
                    "k_emergency_eig_min": float(K_EMERGENCY_EIG_MIN),
                    "k_iso_eps": K_ISO_EPS,
                    "field_support_q": FIELD_PERSIST_Q,
                    "field_metric_downsample": FIELD_PERSIST_DOWNSAMPLE,
                },
            )
            telemetry_jsonl_path_for_run = telemetry_path
            print(f"[TELEMETRY] hook_stream={telemetry_path}")
            if os.environ.get("RC_READBACK_FIELD_DUMP", "0") == "1":
                field_npz = telemetry_path.replace(".jsonl", ".fields.npz")
                readback_hooks.enable_field_dump(
                    field_npz,
                    downsample=int(os.environ.get("RC_READBACK_FIELD_DOWNSAMPLE", "4")),
                    every_n_steps=int(os.environ.get("RC_READBACK_FIELD_INTERVAL", "10")),
                )
                print(f"[TELEMETRY] field_dump={field_npz}")
        _hook._configured = True
    readback_hooks.emit(stage, step=_hook_step(), **payload)


def _operator_tensor_payload(**fields):
    """Return read-only tensor fields only when P28C operator telemetry is explicitly enabled."""
    if not OPERATOR_TENSOR_DUMP_ENABLED:
        return {}
    return fields

# Optional extra potential terms
USE_SPARK_DEEPENING = True
USE_IDENTITY_TILT   = True

# Visualization throttling (for performance on large grids)
RENDER_INTERVAL = ARGS.render_interval
HEADLESS_MODE = ARGS.headless
HEADLESS_STEPS = ARGS.headless_steps
USE_VISPY = not ARGS.no_vispy
if ARGS.use_vispy:
    USE_VISPY = True

if USE_VISPY and not HEADLESS_MODE:
    try:
        if _configure_vispy_backend(require_gui_backend=ARGS.use_vispy):
            from simulations.helpers.vispy_viewer import RCVispyViewer
        else:
            USE_VISPY = False
    except ModuleNotFoundError as exc:
        if exc.name != "vispy":
            raise
        if ARGS.use_vispy:
            raise ModuleNotFoundError(
                "VisPy viewer requested but vispy is not installed. "
                "Install dependencies with: pip install -r requirements-cuda.txt"
            ) from exc
        print("[WARN] VisPy not installed; falling back to matplotlib UI.")
        USE_VISPY = False

# HEADLESS MODE SNAPSHOT & ANIMATION PARAMETERS
SNAPSHOT_INTERVAL = ARGS.snapshot_interval
DOWNSAMPLE_FACTOR = None if ARGS.downsample in (0, 1) else ARGS.downsample
STORAGE_MODE = ARGS.storage_mode
SNAPSHOT_DIR = ARGS.snapshot_dir
MAX_SNAPSHOTS_MEMORY = ARGS.max_snapshots_memory
SKIP_HEADLESS_ANIMATION = os.environ.get("RC_HEADLESS_SKIP_ANIMATION", "0") == "1"

# ============================================================
# BASIC HELPERS (CUDA-compatible)
# ============================================================
def compute_gradients(A):
    dAx = torch.empty_like(A)
    dAy = torch.empty_like(A)

    dAx[1:-1] = (A[2:] - A[:-2]) / (2*dx)
    dAy[:,1:-1] = (A[:,2:] - A[:, :-2]) / (2*dy)

    dAx[0]  = (A[1] - A[-1]) / (2*dx)
    dAx[-1] = (A[0] - A[-2]) / (2*dx)
    dAy[:,0]  = (A[:,1] - A[:,-1]) / (2*dy)
    dAy[:, -1] = (A[:,0] - A[:,-2]) / (2*dy)
    return dAx, dAy

def laplacian(A):
    """Compute Laplacian for 2D or 3D tensor. Rolls over spatial dimensions."""
    # For 3D [*, Nx, Ny], roll over dims 1 and 2 (spatial)
    ndim = A.dim()
    if ndim == 2:
        dim0, dim1 = 0, 1
    else:  # 3D
        dim0, dim1 = 1, 2
    
    return ((torch.roll(A, -1, dim0) - 2*A + torch.roll(A, 1, dim0))/dx**2 +
            (torch.roll(A, -1, dim1) - 2*A + torch.roll(A, 1, dim1))/dy**2)

def laplacian_3d(I):
    """Fully vectorized Laplacian for 3D tensor [n_id, Nx, Ny]."""
    return ((torch.roll(I, -1, 1) - 2*I + torch.roll(I, 1, 1))/dx**2 +
            (torch.roll(I, -1, 2) - 2*I + torch.roll(I, 1, 2))/dy**2)

def smooth_gaussian(A):
    w00 = 1/16; w01 = 2/16; w02 = 1/16
    A0 = A
    Axp = torch.roll(A,-1,0)
    Axm = torch.roll(A,1,0)
    Ayp = torch.roll(A,-1,1)
    Aym = torch.roll(A,1,1)
    Axpyp = torch.roll(Axp,-1,1)
    Axpym = torch.roll(Axp, 1,1)
    Axmyp = torch.roll(Axm,-1,1)
    Axmym = torch.roll(Axm, 1,1)
    return (w00*(Axmym+Axmyp+Axpym+Axpyp) +
            w01*(Axm+Axp+Aym+Ayp) +
            w02*A0)


def _build_nonlocal_kernel_fft(shape, dev):
    """Build FFT of a normalized periodic Gaussian kernel for nonlocal convolution."""
    nx, ny = shape
    x = torch.arange(nx, device=dev, dtype=torch.float32)
    y = torch.arange(ny, device=dev, dtype=torch.float32)
    x = torch.minimum(x, torch.tensor(float(nx), device=dev) - x)
    y = torch.minimum(y, torch.tensor(float(ny), device=dev) - y)
    r2 = (x.unsqueeze(1) * dx) ** 2 + (y.unsqueeze(0) * dy) ** 2

    sigma = max(dx, dy) * max(1.0, NONLOCAL_KERNEL_SIGMA_CELLS)
    kernel = torch.exp(-r2 / (2.0 * sigma * sigma))
    kernel = kernel / (torch.sum(kernel) + eps)
    return torch.fft.rfft2(kernel)


def compute_nonlocal_proxy(C):
    """
    v16 iteration-2 nonlocal core:
    explicit integral-like operator via periodic FFT convolution with a broad Gaussian kernel.
    """
    global NONLOCAL_KERNEL_FFT

    if nonlocal_mode != "on" or nonlocal_strength <= 0.0:
        return torch.zeros_like(C)

    fft_width = C.shape[1] // 2 + 1
    if (
        NONLOCAL_KERNEL_FFT is None
        or NONLOCAL_KERNEL_FFT.device != C.device
        or NONLOCAL_KERNEL_FFT.shape != (C.shape[0], fft_width)
    ):
        NONLOCAL_KERNEL_FFT = _build_nonlocal_kernel_fft(C.shape, C.device)

    conv = torch.fft.irfft2(torch.fft.rfft2(C) * NONLOCAL_KERNEL_FFT, s=C.shape)
    return conv - C


def compute_nonlocal_diagnostics(C):
    """Return mean-abs and RMS magnitude of the active nonlocal term."""
    if nonlocal_mode != "on" or nonlocal_strength <= 0.0:
        return 0.0, 0.0
    nonlocal_term = nonlocal_strength * compute_nonlocal_proxy(C)
    nonlocal_mean = torch.mean(torch.abs(nonlocal_term))
    nonlocal_rms = torch.sqrt(torch.mean(nonlocal_term * nonlocal_term) + eps)
    return float(nonlocal_mean.item()), float(nonlocal_rms.item())


def _zero_operator_state():
    zero = torch.tensor(0.0, device=device)
    return {
        "detK_mean_t": zero,
        "detK_min_t": zero,
        "condK_mean_t": zero,
        "condK_max_t": zero,
        "detg_mean_t": zero,
        "detg_min_t": zero,
        "g_drift_rms_t": zero,
        "degeneracy_detK_frac_t": zero,
        "degeneracy_condK_frac_t": zero,
        "degeneracy_detg_frac_t": zero,
    }


def _zero_domain_state():
    zero = torch.tensor(0.0, device=device)
    one = torch.tensor(1.0, device=device)
    return {
        "applied_t": zero,
        "scale_t": one,
        "scale_policy_t": one,
        "scale_ratio_t": one,
        "radius_ratio_t": one,
        "cap_hit_t": zero,
        "pressure_t": zero,
        "mass_before_t": zero,
        "mass_after_t": zero,
        "mass_rel_error_t": zero,
        "mass_target_rel_error_t": zero,
        "I_mass_before_t": zero,
        "I_mass_after_t": zero,
        "I_mass_rel_error_t": zero,
        "homeostat_enabled_t": zero,
        "homeostat_measure_t": zero,
        "homeostat_setpoint_t": zero,
        "homeostat_error_t": zero,
        "homeostat_action_t": zero,
        "homeostat_action_raw_t": zero,
        "homeostat_cap_used_t": zero,
        "homeostat_saturation_frac_step_t": zero,
        "homeostat_outside_domain_l1_t": zero,
    }


def _ensure_domain_base_grid(shape, dev):
    """Cache normalized sampling grid components for adaptive-domain remap."""
    global DOMAIN_BASE_GRID_X, DOMAIN_BASE_GRID_Y
    nx, ny = shape
    if (
        DOMAIN_BASE_GRID_X is not None
        and DOMAIN_BASE_GRID_Y is not None
        and DOMAIN_BASE_GRID_X.device == dev
        and DOMAIN_BASE_GRID_X.shape == (nx, ny)
    ):
        return DOMAIN_BASE_GRID_X, DOMAIN_BASE_GRID_Y

    ys = torch.linspace(-1.0, 1.0, nx, device=dev, dtype=torch.float32)
    xs = torch.linspace(-1.0, 1.0, ny, device=dev, dtype=torch.float32)
    gy, gx = torch.meshgrid(ys, xs, indexing='ij')
    DOMAIN_BASE_GRID_X = gx
    DOMAIN_BASE_GRID_Y = gy
    return DOMAIN_BASE_GRID_X, DOMAIN_BASE_GRID_Y


def remap_field_bilinear(A, scale_t):
    """Remap 2D/3D fields with a uniform zoom proxy using bilinear sampling."""
    gx, gy = _ensure_domain_base_grid((A.shape[-2], A.shape[-1]), A.device)
    grid = torch.stack((gx * scale_t, gy * scale_t), dim=-1).unsqueeze(0)

    if A.dim() == 2:
        sampled = F.grid_sample(
            A.unsqueeze(0).unsqueeze(0),
            grid,
            mode='bilinear',
            padding_mode='border',
            align_corners=True,
        )
        return sampled[0, 0]

    if A.dim() == 3:
        n = A.shape[0]
        sampled = F.grid_sample(
            A.unsqueeze(1),
            grid.expand(n, -1, -1, -1),
            mode='bilinear',
            padding_mode='border',
            align_corners=True,
        )
        return sampled[:, 0]

    raise ValueError(f"Unsupported tensor rank for remap_field_bilinear: {A.dim()}")


def effective_domain_mask(scale_t, shape, dev):
    """Binary mask of points sampled from in-bounds coordinates under domain remap."""
    gx, gy = _ensure_domain_base_grid(shape, dev)
    in_bounds = (torch.abs(gx * scale_t) <= 1.0) & (torch.abs(gy * scale_t) <= 1.0)
    return in_bounds.to(dtype=torch.float32)


def _homeostat_measure_target(C_pre, scale_reference):
    c = torch.nan_to_num(C_pre, nan=0.0, posinf=0.0, neginf=0.0)
    c_pos = torch.clamp(c, min=0.0)
    if HOMEOSTAT_A_ACTIVE_MASK_SOURCE == "current":
        mask = effective_domain_mask(scale_reference, (C_pre.shape[-2], C_pre.shape[-1]), C_pre.device)
    else:
        mask = torch.ones_like(c_pos, dtype=torch.float32)

    if ARGS.homeostat_target == "A_active":
        support = (c_pos >= HOMEOSTAT_A_ACTIVE_THRESHOLD).to(torch.float32) * mask
        denom = torch.sum(mask) + eps
        value = torch.sum(support) / denom
        return torch.clamp(value, min=0.0, max=1.0)

    weighted = c_pos * mask
    wsum = torch.sum(weighted)
    if float(wsum.item()) <= eps:
        return torch.tensor(0.0, device=C_pre.device)

    if ARGS.homeostat_target == "Rg":
        gx, gy = _ensure_domain_base_grid((C_pre.shape[-2], C_pre.shape[-1]), C_pre.device)
        mux = torch.sum(weighted * gx) / (wsum + eps)
        muy = torch.sum(weighted * gy) / (wsum + eps)
        rg2 = torch.sum(weighted * ((gx - mux) ** 2 + (gy - muy) ** 2)) / (wsum + eps)
        return torch.sqrt(torch.clamp(rg2, min=0.0))

    core_mass = torch.sum(torch.where(c_pos >= HOMEOSTAT_CORE_THRESHOLD, c_pos, torch.zeros_like(c_pos)) * mask)
    return torch.clamp(core_mass / (wsum + eps), min=0.0, max=1.0)


def _homeostat_resolve_setpoint(measure_value: float) -> float:
    if homeostat_runtime_state["target_init"] is None:
        homeostat_runtime_state["target_init"] = float(measure_value)

    if ARGS.homeostat_setpoint == "init":
        if homeostat_runtime_state["setpoint"] is None:
            homeostat_runtime_state["setpoint"] = float(homeostat_runtime_state["target_init"])
    elif ARGS.homeostat_setpoint == "EMA":
        if homeostat_runtime_state["target_ema"] is None:
            homeostat_runtime_state["target_ema"] = float(measure_value)
        else:
            gamma = float(ARGS.homeostat_ema_gamma)
            prev = float(homeostat_runtime_state["target_ema"])
            homeostat_runtime_state["target_ema"] = gamma * float(measure_value) + (1.0 - gamma) * prev
        homeostat_runtime_state["setpoint"] = float(homeostat_runtime_state["target_ema"])
    else:
        homeostat_runtime_state["setpoint"] = float(HOMEOSTAT_SETPOINT_VALUE_DEFAULTS[ARGS.homeostat_target])

    return float(homeostat_runtime_state["setpoint"])


def _homeostat_domain_controller(C_pre, domain_scale_policy):
    measure_t = _homeostat_measure_target(C_pre, domain_scale_prev_t)
    measure = float(measure_t.item())
    setpoint = _homeostat_resolve_setpoint(measure)
    setpoint_t = torch.tensor(setpoint, device=C_pre.device)

    denom = max(abs(setpoint), 1e-6)
    error = (measure - setpoint) / denom
    action_raw = float(ARGS.homeostat_gain) * error

    cap = float(ARGS.homeostat_cap)
    if cap > 0.0:
        action_bounded = float(np.clip(action_raw, -cap, cap))
        cap_used = abs(action_bounded) / cap
        saturation = 1.0 if abs(action_raw - action_bounded) > HOMEOSTAT_SATURATION_EPS else 0.0
    else:
        action_bounded = 0.0
        cap_used = 0.0
        saturation = 0.0

    min_scale = 1.0 / float(HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO)
    max_scale = 1.0 + DOMAIN_SCALE_GAIN * domain_adapt_strength
    scale_unclipped = domain_scale_policy * (1.0 + action_bounded)
    domain_scale_used = torch.clamp(scale_unclipped, min=min_scale, max=max_scale)
    domain_scale_ratio = domain_scale_used / (domain_scale_policy + eps)
    action_effective = float((domain_scale_ratio - 1.0).item())
    radius_ratio = 1.0 / torch.clamp(domain_scale_used, min=1e-6)
    cap_hit = (domain_scale_used <= (min_scale + 1e-9)).to(torch.float32)

    outside_mask = 1.0 - effective_domain_mask(domain_scale_used, (C_pre.shape[-2], C_pre.shape[-1]), C_pre.device)
    outside_domain_l1 = torch.mean(torch.abs(torch.clamp(C_pre, min=0.0)) * outside_mask)

    return {
        "measure_t": measure_t,
        "setpoint_t": setpoint_t,
        "error_t": torch.tensor(error, device=C_pre.device),
        "action_t": torch.tensor(action_effective, device=C_pre.device),
        "action_raw_t": torch.tensor(action_raw, device=C_pre.device),
        "cap_used_t": torch.tensor(cap_used, device=C_pre.device),
        "saturation_t": torch.tensor(saturation, device=C_pre.device),
        "scale_used_t": domain_scale_used,
        "scale_ratio_t": domain_scale_ratio,
        "radius_ratio_t": radius_ratio,
        "cap_hit_t": cap_hit,
        "outside_domain_l1_t": outside_domain_l1,
    }

# ============================================================
# METRIC & GEOMETRY
# ============================================================
def regularise_metric(g_xx, g_xy, g_yy):
    g_xx = torch.nan_to_num(g_xx, nan=1.0, posinf=1.0, neginf=1.0)
    g_xy = torch.nan_to_num(g_xy, nan=0.0, posinf=0.0, neginf=0.0)
    g_yy = torch.nan_to_num(g_yy, nan=1.0, posinf=1.0, neginf=1.0)

    det_raw = g_xx * g_yy - g_xy * g_xy
    det_ref_input = torch.where(
        torch.isfinite(det_raw) & (det_raw > 0.0),
        det_raw,
        torch.zeros_like(det_raw),
    )
    detg_ref_t, _ = nearest_rank_quantile(
        det_ref_input,
        METRIC_DETG_REF_QUANTILE,
        nonfinite_fill=0.0,
    )
    detg_ref_t = torch.clamp(detg_ref_t, min=METRIC_EMERGENCY_DETG_MIN)
    eig_floor_t = torch.clamp(
        METRIC_EIG_FLOOR_FRAC * torch.sqrt(detg_ref_t + eps),
        min=math.sqrt(METRIC_EMERGENCY_DETG_MIN),
    )
    det_floor_t = torch.clamp(
        METRIC_DETG_FLOOR_FRAC * detg_ref_t,
        min=METRIC_EMERGENCY_DETG_MIN,
    )
    det_cap_t = torch.clamp(
        METRIC_DETG_CAP_MULT * detg_ref_t,
        min=det_floor_t * (1.0 + 1.0e-6),
    )

    trace = g_xx + g_yy
    disc = torch.sqrt(torch.clamp((g_xx - g_yy) ** 2 + 4.0 * g_xy * g_xy, min=0.0))
    eig2 = 0.5 * (trace - disc)
    local_scale = torch.clamp(0.5 * torch.abs(trace), min=eig_floor_t)
    eig_shift = torch.clamp(eig_floor_t - eig2, min=0.0)
    eig_shift_cap = METRIC_EIG_SHIFT_MAX_FRAC * local_scale
    eig_shift = torch.clamp(eig_shift, max=eig_shift_cap)
    g_xx = g_xx + eig_shift
    g_yy = g_yy + eig_shift

    det_reg = g_xx * g_yy - g_xy * g_xy
    bad = (~torch.isfinite(det_reg)) | (~torch.isfinite(g_xx)) | (~torch.isfinite(g_xy)) | (~torch.isfinite(g_yy))
    fallback_frac = torch.mean(bad.to(torch.float32))
    if torch.any(bad):
        fallback_diag = torch.sqrt(detg_ref_t + eps)
        g_xx = torch.where(bad, fallback_diag, g_xx)
        g_xy = torch.where(bad, torch.zeros_like(g_xy), g_xy)
        g_yy = torch.where(bad, fallback_diag, g_yy)
        det_reg = g_xx * g_yy - g_xy * g_xy

    floor_mask = det_reg < det_floor_t
    if torch.any(floor_mask):
        alpha_floor = torch.sqrt(det_floor_t / (det_reg + eps))
        alpha_floor = torch.where(floor_mask, alpha_floor, torch.ones_like(alpha_floor))
        g_xx = g_xx * alpha_floor
        g_xy = g_xy * alpha_floor
        g_yy = g_yy * alpha_floor
        det_reg = g_xx * g_yy - g_xy * g_xy

    cap_mask = det_reg > det_cap_t
    if torch.any(cap_mask):
        alpha_cap = torch.sqrt(det_cap_t / (det_reg + eps))
        alpha_cap = torch.where(cap_mask, alpha_cap, torch.ones_like(alpha_cap))
        g_xx = g_xx * alpha_cap
        g_xy = g_xy * alpha_cap
        g_yy = g_yy * alpha_cap
        det_reg = g_xx * g_yy - g_xy * g_xy

    det_reg = torch.minimum(torch.maximum(det_reg, det_floor_t), det_cap_t)

    eig_shift_rel = torch.clamp(eig_shift / (local_scale + eps), min=0.0, max=1.0)
    det_floor_hit = floor_mask.to(torch.float32)
    det_cap_hit = cap_mask.to(torch.float32)
    severity = relative_intervention_severity(
        eig_shift_rel,
        det_floor_hit,
        cap_hit_mask=det_cap_hit,
    )
    METRIC_REG_SEVERITY_SAMPLES.append(float(torch.mean(severity).item()))
    METRIC_REG_FALLBACK_FRAC_SAMPLES.append(float(fallback_frac.item()))

    return g_xx, g_xy, g_yy, det_reg

def metric_det_and_inv(g_xx, g_xy, g_yy):
    g_xx, g_xy, g_yy, det_g = regularise_metric(g_xx, g_xy, g_yy)
    sqrt_g = torch.sqrt(det_g)
    inv_det = 1.0 / (det_g + eps)
    gxx_inv =  g_yy * inv_det
    gxy_inv = -g_xy * inv_det
    gyy_inv =  g_xx * inv_det
    return det_g, sqrt_g, gxx_inv, gxy_inv, gyy_inv

# ============================================================
# POTENTIAL & SPARKS
# ============================================================
def Vprime_base(C):
    return lam_pot * (C - C*C)

def Vprime_with_sparks_and_identity(C, spark_mask, I_sum):
    dV = Vprime_base(C)
    if USE_SPARK_DEEPENING:
        dV -= SPARK_PROXY_DIRECT_FORCE_SCALE * spark_mask
    if USE_IDENTITY_TILT and I_sum is not None:
        dV -= 0.02 * I_sum
    return dV

def compute_intrinsic_spark_fields(C, g_xx, g_xy, g_yy):
    """Compute intrinsic spark instability fields (L1)."""
    C_s = smooth_gaussian(C)

    Cxx = (torch.roll(C_s,-1,0) - 2*C_s + torch.roll(C_s,1,0))/dx**2
    Cyy = (torch.roll(C_s,-1,1) - 2*C_s + torch.roll(C_s,1,1))/dy**2
    Cxy = (torch.roll(torch.roll(C_s,-1,0),-1,1)
         - torch.roll(torch.roll(C_s,-1,0), 1,1)
         - torch.roll(torch.roll(C_s, 1,0),-1,1)
         + torch.roll(torch.roll(C_s, 1,0), 1,1))/(4*dx*dy)

    detH = Cxx*Cyy - Cxy*Cxy
    abs_detH = torch.abs(detH)
    max_abs = torch.max(abs_detH)
    if max_abs < 1e-12:
        zeros = torch.zeros_like(C)
        return zeros, zeros

    rel_det = abs_detH / (max_abs + eps)

    dC_dx, dC_dy = compute_gradients(C_s)
    det_g, sqrt_g, gxx_inv, gxy_inv, gyy_inv = metric_det_and_inv(g_xx, g_xy, g_yy)
    grad_up = gxx_inv*dC_dx + gxy_inv*dC_dy
    grad_vp = gxy_inv*dC_dx + gyy_inv*dC_dy
    grad_norm = grad_up**2 + grad_vp**2
    max_grad = torch.max(grad_norm)
    if max_grad < 1e-12:
        zeros = torch.zeros_like(C)
        return zeros, zeros

    rel_grad = grad_norm / (max_grad + eps)

    # Hard detector (RC-III style) and soft detector (continuous intrinsic instability field).
    spark_hard = ((rel_det < spark_rel_det_thresh) &
                  (rel_grad > spark_rel_grad_thresh)).to(torch.float32)
    det_score = torch.sigmoid((spark_rel_det_thresh - rel_det) / spark_softness)
    grad_score = torch.sigmoid((rel_grad - spark_rel_grad_thresh) / spark_softness)
    spark_soft = det_score * grad_score
    return spark_hard, spark_soft

# ============================================================
# IDENTITY FIELDS - VECTORIZED (3D tensor [n_id, Nx, Ny])
# ============================================================
def seed_identity_at(ix, iy):
    """Seed a new identity field at position (ix, iy). Returns 2D tensor."""
    # Use precomputed index grids Xg_idx/Yg_idx to match integer ix/iy from torch.where
    r2 = (Xg_idx - ix)**2 + (Yg_idx - iy)**2
    I_new = id_birth_amp * torch.exp(-r2 / (2 * (id_birth_sigma/dx)**2))
    return I_new

def seed_identities_at_batch(ix_coords, iy_coords):
    """Seed multiple identity fields at once using vectorized operations.
    
    Args:
        ix_coords: 1D tensor of x-indices (row indices in ij indexing)
        iy_coords: 1D tensor of y-indices (col indices in ij indexing)
    Returns:
        Tensor of shape [n_new, Nx, Ny] with identity fields for each seed
    """
    n_new = ix_coords.shape[0]
    # Broadcast: diff_x[i, j, k] = Xg_idx[j,k] - ix_coords[i]
    diff_x = Xg_idx.unsqueeze(0) - ix_coords.view(n_new, 1, 1)
    diff_y = Yg_idx.unsqueeze(0) - iy_coords.view(n_new, 1, 1)
    r2 = diff_x**2 + diff_y**2
    I_batch = id_birth_amp * torch.exp(-r2 / (2 * (id_birth_sigma/dx)**2))
    return I_batch


def compute_intrinsic_collapse_scores(I_tensor, n_active, sqrt_g):
    """Compute intrinsic collapse-instability diagnostics (L1)."""
    if n_active <= 0:
        zero = torch.tensor(0.0, device=device)
        return zero, zero

    mass_weight = sqrt_g.unsqueeze(0)
    masses = torch.sum(I_tensor[:n_active] * mass_weight, dim=(1, 2)) * dx * dy
    relative_margin = (masses - id_min_mass) / (id_min_mass + eps)
    collapse_scores = torch.sigmoid(-relative_margin / 0.25)
    return torch.mean(collapse_scores), torch.max(collapse_scores)


def update_continuous_identity(I_cont, C, spark_soft, sqrt_g, dt):
    """Evolve continuous identity substrate used in intrinsic/core paths."""
    lapI = laplacian(I_cont)
    source = id_cont_source_scale * id_birth_amp * spark_soft
    dIdt = g_id * C * I_cont - d_id * I_cont + D_id * lapI + source
    I_new = I_cont + dt * dIdt
    torch.clamp_(I_new, min=0.0)

    total_mass = torch.sum(I_new * sqrt_g) * dx * dy
    scale = torch.clamp(I_global_mass_cap / (total_mass + eps), max=1.0)
    scale = torch.where(torch.isfinite(scale), scale, torch.zeros_like(scale))
    I_new *= scale
    I_mass = torch.sum(I_new * sqrt_g) * dx * dy
    return I_new, I_mass


def compute_continuous_collapse_scores(I_cont):
    """Collapse observability scores for continuous identity substrate."""
    ref = max(1e-4, id_cont_collapse_ref * id_birth_amp)
    score = torch.sigmoid((ref - I_cont) / (0.5 * ref + eps))
    return torch.mean(score), torch.max(score)


def compute_closure_observables(identity_mass_t, spark_soft, step):
    """Readout-only birth observables for closure-mode=off intrinsic runs."""
    sparks_factor_t = torch.clamp(torch.mean(spark_soft), min=0.0, max=1.0)
    birth_gate_mass_cap = I_birth_gate_fraction * I_global_mass_cap
    mass_factor_t = torch.clamp((birth_gate_mass_cap - identity_mass_t) / (birth_gate_mass_cap + eps), min=0.0, max=1.0)
    slots_factor_t = torch.tensor(1.0, device=device)

    if id_birth_interval <= 1:
        interval_factor_t = torch.tensor(1.0, device=device)
    else:
        phase_t = torch.scalar_tensor(float(step % id_birth_interval), device=device)
        interval_t = torch.scalar_tensor(float(id_birth_interval), device=device)
        dist_t = torch.minimum(phase_t, interval_t - phase_t) / (0.5 * interval_t + eps)
        interval_sigma = 0.30
        interval_factor_t = torch.exp(-(dist_t * dist_t) / (2.0 * interval_sigma * interval_sigma))

    birth_score_t = sparks_factor_t * mass_factor_t * slots_factor_t * interval_factor_t
    n_new_t = torch.clamp(id_birth_per_step * birth_score_t, min=0.0)
    i_birth_gate_pressure_t = torch.clamp(1.0 - mass_factor_t, min=0.0, max=1.0)
    zero = torch.tensor(0.0, device=device)
    one = torch.tensor(1.0, device=device)
    return {
        "birth_score_t": birth_score_t,
        "sparks_factor_t": sparks_factor_t,
        "mass_factor_t": mass_factor_t,
        "slots_factor_t": slots_factor_t,
        "interval_factor_t": interval_factor_t,
        "n_survived_t": zero,
        "n_new_t": n_new_t,
        "n_candidates_t": zero,
        "i_cap_scale_t": one,
        "i_cap_severity_t": zero,
        "i_birth_gate_pressure_t": i_birth_gate_pressure_t,
    }


def update_identities(C, I_tensor, n_active, spark_mask, sqrt_g, dt, step, closure_softness_local):
    """Evolve identities with Heun RK2, apply collapse, and conditionally create new ones.
    
    Args:
        C: coherence field [Nx, Ny]
        I_tensor: identity fields tensor [max_identities, Nx, Ny] (padded for unused slots)
        n_active: number of active identities
        spark_mask: spark locations mask [Nx, Ny]
        sqrt_g: metric density factor [Nx, Ny]
        dt: timestep
        step: current step count
        closure_softness_local: per-mode closure softness (0 = hard, 1 = fully soft blend)
    
    Returns:
        I_tensor (updated in-place): identity fields tensor [max_identities, Nx, Ny]
        n_active: updated number of active identities
        I_sum: combined identity richness [Nx, Ny] or None if no active identities
        closure_state: per-step closure diagnostics tensors
    """
    mass_weight = sqrt_g.unsqueeze(0)
    hard_prune_mass = id_min_mass * (1.0 - 0.5 * closure_softness_local)
    spark_threshold = compute_spark_threshold(
        closure_softness_local=closure_softness_local,
        base=spark_threshold_base,
        closure_slope=spark_threshold_closure_slope,
    )
    spark_activity_scale = max(1e-6, 1.0 - spark_threshold)
    spark_activity = torch.clamp(spark_mask - spark_threshold, min=0.0)
    old_n_active = int(n_active)

    # 1. Evolve identities (Heun / RK2) and apply softened collapse near threshold.
    if n_active > 0:
        I_active = I_tensor[:n_active]

        lapI = laplacian_3d(I_active)
        dIdt1 = g_id * C.unsqueeze(0) * I_active - d_id * I_active + D_id * lapI
        I_mid = I_active + 0.5 * dt * dIdt1

        lapI_mid = laplacian_3d(I_mid)
        dIdt2 = g_id * C.unsqueeze(0) * I_mid - d_id * I_mid + D_id * lapI_mid

        I_new = I_active + dt * dIdt2
        torch.clamp_(I_new, min=0.0)

        masses = torch.sum(I_new * mass_weight, dim=(1, 2)) * dx * dy
        if closure_softness_local > 0.0:
            mass_band = id_min_mass * (0.5 + 2.0 * collapse_softness)
            survive_weight = torch.sigmoid((masses - id_min_mass) / (mass_band + eps))
            I_new *= survive_weight.view(-1, 1, 1)
            masses = torch.sum(I_new * mass_weight, dim=(1, 2)) * dx * dy

        alive_mask = masses >= hard_prune_mass
        n_survived_t = alive_mask.sum(dtype=torch.int32)
    else:
        n_survived_t = torch.tensor(0, dtype=torch.int32, device=device)

    # 2. Birth gating with soft factors blended with hard RC-III constraints.
    effective_sparks_t = torch.sum(spark_activity / spark_activity_scale)
    sparks_hard_t = (effective_sparks_t >= spark_birth_sparks_min).to(torch.float32)
    sparks_soft_t = torch.clamp(effective_sparks_t / (spark_birth_sparks_min + eps), max=1.0)
    sparks_factor_t = (1.0 - closure_softness_local) * sparks_hard_t + closure_softness_local * sparks_soft_t

    total_I_mass_t = torch.tensor(0.0, device=device)
    if n_active > 0:
        surviving_mass = torch.sum(I_new[alive_mask] * mass_weight) * dx * dy
        total_I_mass_t = surviving_mass.detach()

    birth_gate_mass_cap = I_birth_gate_fraction * I_global_mass_cap
    mass_hard_t = (total_I_mass_t < birth_gate_mass_cap).to(torch.float32)
    mass_soft_t = torch.clamp((birth_gate_mass_cap - total_I_mass_t) / (birth_gate_mass_cap + eps), min=0.0, max=1.0)
    mass_factor_t = (1.0 - closure_softness_local) * mass_hard_t + closure_softness_local * mass_soft_t

    slots_hard_t = (n_survived_t < max_identities).to(torch.float32)
    slots_soft_t = torch.clamp(
        (max_identities - n_survived_t.to(torch.float32)) / max(1, id_birth_per_step),
        min=0.0,
        max=1.0,
    )
    slots_factor_t = (1.0 - closure_softness_local) * slots_hard_t + closure_softness_local * slots_soft_t

    interval_hard_t = torch.scalar_tensor(float(step % id_birth_interval == 0), device=device)
    if id_birth_interval <= 1:
        interval_soft_t = torch.tensor(1.0, device=device)
    else:
        phase_t = torch.scalar_tensor(float(step % id_birth_interval), device=device)
        interval_t = torch.scalar_tensor(float(id_birth_interval), device=device)
        dist_t = torch.minimum(phase_t, interval_t - phase_t) / (0.5 * interval_t + eps)
        interval_sigma = 0.25 + 0.25 * closure_softness_local
        interval_soft_t = torch.exp(-(dist_t * dist_t) / (2.0 * interval_sigma * interval_sigma))
    interval_factor_t = (1.0 - closure_softness_local) * interval_hard_t + closure_softness_local * interval_soft_t

    birth_score_t = sparks_factor_t * mass_factor_t * slots_factor_t * interval_factor_t
    n_new_cont_t = id_birth_per_step * birth_score_t
    n_new_floor_t = torch.floor(n_new_cont_t).to(torch.int32)
    fractional_t = n_new_cont_t - n_new_floor_t.to(torch.float32)
    n_new_t = n_new_floor_t + (torch.rand((), device=device) < fractional_t).to(torch.int32)
    max_new_t = torch.clamp(
        torch.scalar_tensor(max_identities, device=device, dtype=torch.int32) - n_survived_t,
        min=0,
    )
    n_new_t = torch.minimum(n_new_t, max_new_t)

    spark_weights = spark_activity.reshape(-1)
    n_candidates_t = (spark_weights > 0.0).sum(dtype=torch.int32)

    # Single host sync for prune + birth sizing decisions.
    decision = torch.stack([n_survived_t, n_new_t, n_candidates_t])
    n_survived, n_new, n_candidates = decision.cpu().tolist()

    # Apply prune results.
    if n_active > 0:
        I_tensor[:n_survived] = I_new[alive_mask]
        old_n_active = int(n_active)
        if n_survived < old_n_active:
            I_tensor[n_survived:old_n_active].zero_()

    n_active = n_survived

    # 3. Births sampled from continuous spark intensity field.
    n_births_applied = 0
    if n_new > 0 and n_candidates > 0:
        n_new = min(n_new, n_candidates, max_identities - n_active)
        selected_flat = torch.multinomial(spark_weights, n_new, replacement=False)
        selected_ix = torch.div(selected_flat, Ny, rounding_mode='floor')
        selected_iy = selected_flat % Ny
        I_tensor[n_active:n_active+n_new] = seed_identities_at_batch(selected_ix, selected_iy)
        n_active += n_new
        n_births_applied = n_new

    # 4. Enforce global identity cap and prune tiny identities after cap rescaling.
    i_cap_scale_t = torch.tensor(1.0, device=device)
    if n_active > 0:
        I_tensor[:n_active] = torch.nan_to_num(
            I_tensor[:n_active], nan=0.0, posinf=0.0, neginf=0.0
        )
        total_mass = torch.sum(I_tensor[:n_active] * mass_weight) * dx * dy
        scale = torch.clamp(I_global_mass_cap / (total_mass + eps), max=1.0)
        scale = torch.where(torch.isfinite(scale), scale, torch.zeros_like(scale))
        i_cap_scale_t = torch.clamp(scale, min=0.0, max=1.0)
        I_tensor[:n_active] *= scale

        masses_post = torch.sum(I_tensor[:n_active] * mass_weight, dim=(1, 2)) * dx * dy
        alive_post = masses_post >= hard_prune_mass
        n_post = int(alive_post.sum().item())
        if n_post < n_active:
            I_kept = I_tensor[:n_active][alive_post]
            I_tensor[:n_post] = I_kept
            I_tensor[n_post:n_active].zero_()
            n_active = n_post

    # 3. Combined identity richness - sum over active identities
    if n_active == 0:
        I_sum = None
    else:
        I_sum = torch.sum(I_tensor[:n_active], dim=0)
        torch.nan_to_num(I_sum, nan=0.0, posinf=0.0, neginf=0.0, out=I_sum)

    n_pruned_total = max(0, old_n_active + int(n_births_applied) - int(n_active))
    closure_state = {
        "birth_score_t": birth_score_t,
        "sparks_factor_t": sparks_factor_t,
        "mass_factor_t": mass_factor_t,
        "slots_factor_t": slots_factor_t,
        "interval_factor_t": interval_factor_t,
        "n_active_pre_t": torch.scalar_tensor(float(old_n_active), device=device),
        "n_active_post_t": torch.scalar_tensor(float(n_active), device=device),
        "n_survived_t": n_survived_t.to(torch.float32),
        "n_new_t": torch.scalar_tensor(float(n_births_applied), device=device),
        "n_pruned_t": torch.scalar_tensor(float(n_pruned_total), device=device),
        "n_candidates_t": n_candidates_t.to(torch.float32),
        "i_cap_scale_t": i_cap_scale_t.to(torch.float32),
        "i_cap_severity_t": torch.clamp(1.0 - i_cap_scale_t, min=0.0, max=1.0).to(torch.float32),
        "i_birth_gate_pressure_t": torch.clamp(1.0 - mass_factor_t, min=0.0, max=1.0).to(torch.float32),
    }

    return I_tensor, n_active, I_sum, closure_state

# ============================================================
# COHERENCE FUNCTIONAL + FLUX
# ============================================================
def delta_P_over_delta_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum):
    det_g, sqrt_g, gxx_inv, gxy_inv, gyy_inv = metric_det_and_inv(g_xx, g_xy, g_yy)
    dC_dx, dC_dy = compute_gradients(C)

    dC_up = gxx_inv*dC_dx + gxy_inv*dC_dy
    dC_vp = gxy_inv*dC_dx + gyy_inv*dC_dy

    flux_x = sqrt_g * dC_up
    flux_y = sqrt_g * dC_vp

    div_x = (torch.roll(flux_x,-1,0) - torch.roll(flux_x,1,0))/(2*dx)
    div_y = (torch.roll(flux_y,-1,1) - torch.roll(flux_y,1,1))/(2*dy)

    laplace_B = (div_x + div_y) / (sqrt_g + eps)

    dV = Vprime_with_sparks_and_identity(C, spark_mask, I_sum)
    phi = -kappa_grad * laplace_B + dV
    laplace_B_rms = torch.sqrt(torch.mean(laplace_B * laplace_B) + eps)
    dV_rms = torch.sqrt(torch.mean(dV * dV) + eps)
    l_proxy_scalar = torch.sqrt(kappa_grad * kappa_grad * laplace_B_rms * laplace_B_rms + dV_rms * dV_rms + eps)
    return phi, l_proxy_scalar


def _compute_j_guard_scale(j_mag_pre: torch.Tensor) -> torch.Tensor:
    """Compute native J guard scale from the active operator semantics."""
    # Numerical contract for both hard-radial and rational-saturation variants:
    # - radius in FP32 with explicit eps,
    # - scale bounded to (0,1] up to float noise clipping.
    j_mag_fp32 = torch.sqrt(torch.clamp(j_mag_pre.to(torch.float32) * j_mag_pre.to(torch.float32), min=0.0) + float(J_GUARD_RADIUS_EPS))
    if J_GUARD_MODE == "hard_radial":
        scale_fp32 = float(J_GUARD_RADIUS_MAX) / j_mag_fp32
    elif J_GUARD_MODE == "rational_saturation_p2":
        ratio = j_mag_fp32 / float(J_GUARD_RADIUS_MAX)
        scale_fp32 = torch.pow(1.0 + torch.pow(ratio, float(J_GUARD_RATIONAL_P)), -1.0 / float(J_GUARD_RATIONAL_P))
    else:
        raise ValueError(f"Unsupported J_GUARD_MODE={J_GUARD_MODE!r}")
    scale_fp32 = torch.where(torch.isfinite(scale_fp32), scale_fp32, torch.zeros_like(scale_fp32))
    scale_fp32 = torch.clamp(scale_fp32, min=0.0, max=1.0)
    return scale_fp32.to(dtype=j_mag_pre.dtype)


def compute_flux(
    C,
    g_xx,
    g_xy,
    g_yy,
    spark_mask,
    I_sum,
    *,
    split_feedback_core_state: dict[str, Any] | None = None,
):
    phi, l_proxy_scalar = delta_P_over_delta_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum)
    _hook(
        "post_phi",
        phi_rms=torch.sqrt(torch.mean(phi * phi) + eps),
        L_proxy_scalar=l_proxy_scalar,
    )
    dphi_dx, dphi_dy = compute_gradients(phi)

    det_g, sqrt_g, gxx_inv, gxy_inv, gyy_inv = metric_det_and_inv(g_xx, g_xy, g_yy)
    grad_phi_up = gxx_inv*dphi_dx + gxy_inv*dphi_dy
    grad_phi_vp = gxy_inv*dphi_dx + gyy_inv*dphi_dy

    v_up = -mobility * grad_phi_up
    v_vp = -mobility * grad_phi_vp
    v_mag_pre = torch.sqrt(v_up * v_up + v_vp * v_vp + eps)
    v_guard_ref_value_t, v_guard_nonfinite_input_frac_t = nearest_rank_quantile(
        v_mag_pre,
        float(V_GUARD_REF_QUANTILE),
        nonfinite_fill=0.0,
    )
    v_guard_radius_t = torch.clamp(
        v_guard_ref_value_t * float(V_GUARD_REF_MULTIPLIER),
        min=float(V_GUARD_RADIUS_MIN),
    )
    v_guard_floor_active_step_t = (
        v_guard_radius_t <= (float(V_GUARD_RADIUS_MIN) * (1.0 + 1e-12))
    ).to(torch.float32)
    v_guard_scale = torch.clamp(v_guard_radius_t / (v_mag_pre + eps), max=1.0)
    v_guard_scale = torch.where(torch.isfinite(v_guard_scale), v_guard_scale, torch.zeros_like(v_guard_scale))
    v_guard_scale = torch.clamp(v_guard_scale, min=0.0, max=1.0)
    v_up = v_up * v_guard_scale
    v_vp = v_vp * v_guard_scale
    v_guard_scale_mean_step_t = torch.mean(v_guard_scale)
    v_guard_scale_p95_step_t, _ = nearest_rank_quantile(v_guard_scale, 0.95, nonfinite_fill=0.0)
    # Canonical pair contract: severity is derived directly from aggregate scale.
    v_guard_severity_mean_step_t = 1.0 - v_guard_scale_mean_step_t
    v_guard_severity_p95_step_t = 1.0 - v_guard_scale_p95_step_t
    v_mag = torch.sqrt(v_up * v_up + v_vp * v_vp + eps)
    _hook(
        "post_v_guard",
        v_guard_mode=V_GUARD_MODE,
        v_guard_ref_quantile=float(V_GUARD_REF_QUANTILE),
        v_guard_ref_multiplier=float(V_GUARD_REF_MULTIPLIER),
        v_guard_radius_min=float(V_GUARD_RADIUS_MIN),
        v_guard_quantile_method=V_GUARD_QUANTILE_METHOD,
        v_guard_reference_stat=V_GUARD_REFERENCE_STAT,
        v_guard_stage=V_GUARD_STAGE,
        v_guard_nonfinite_input_frac=v_guard_nonfinite_input_frac_t,
        v_guard_ref_value=v_guard_ref_value_t,
        v_guard_radius=v_guard_radius_t,
        v_guard_floor_active_step=v_guard_floor_active_step_t,
        v_rms_pre=torch.sqrt(torch.mean(v_mag_pre * v_mag_pre) + eps),
        v_rms_post=torch.sqrt(torch.mean(v_mag * v_mag) + eps),
        v_guard_scale_mean=v_guard_scale_mean_step_t,
        v_guard_scale_p95=v_guard_scale_p95_step_t,
        v_guard_severity_mean=v_guard_severity_mean_step_t,
        v_guard_severity_p95=v_guard_severity_p95_step_t,
    )

    Jx = C * (g_xx*v_up + g_xy*v_vp)
    Jy = C * (g_xy*v_up + g_yy*v_vp)
    J_mag_pre = torch.sqrt(Jx * Jx + Jy * Jy + eps)
    _hook(
        "post_J_preclamp",
        J_rms_pre=torch.sqrt(torch.mean(J_mag_pre * J_mag_pre) + eps),
        J_max_pre=torch.max(J_mag_pre),
    )

    # v19 step-1: native J guard scale is emitted by the active operator itself.
    J_guard_scale = _compute_j_guard_scale(J_mag_pre)
    Jx = Jx * J_guard_scale
    Jy = Jy * J_guard_scale
    J_guard_severity = 1.0 - J_guard_scale
    J_guard_scale_mean_step_t = torch.mean(J_guard_scale)
    J_guard_scale_p95_step_t, _ = nearest_rank_quantile(J_guard_scale, 0.95, nonfinite_fill=0.0)
    # Canonical pair contract: severity is derived directly from aggregate scale.
    J_guard_severity_mean_step_t = 1.0 - J_guard_scale_mean_step_t
    J_guard_severity_p95_step_t = 1.0 - J_guard_scale_p95_step_t
    J_mag = torch.sqrt(Jx * Jx + Jy * Jy + eps)
    J_mag_mean = torch.mean(J_mag)
    _hook(
        "post_J_postclamp",
        J_rms=torch.sqrt(torch.mean(J_mag * J_mag) + eps),
        J_max=torch.max(J_mag),
        J_cv=torch.std(J_mag) / (J_mag_mean + eps),
        J_guard_scale_mean_step=J_guard_scale_mean_step_t,
        J_guard_scale_p95_step=J_guard_scale_p95_step_t,
        J_guard_severity_mean_step=J_guard_severity_mean_step_t,
        J_guard_severity_p95_step=J_guard_severity_p95_step_t,
        Jx_field=Jx,
        Jy_field=Jy,
        J_mag_field=J_mag,
    )
    _hook(
        "post_J_guard",
        J_guard_mode=J_GUARD_MODE,
        J_guard_radius_max=float(J_GUARD_RADIUS_MAX),
        J_guard_rational_p=float(J_GUARD_RATIONAL_P),
        J_guard_radius_eps=float(J_GUARD_RADIUS_EPS),
        J_guard_scale_mean=J_guard_scale_mean_step_t,
        J_guard_scale_p95=J_guard_scale_p95_step_t,
        J_guard_severity_mean=J_guard_severity_mean_step_t,
        J_guard_severity_p95=J_guard_severity_p95_step_t,
    )

    split_feedback_core_active = False
    split_feedback_core_coeff_mean = 1.0
    split_feedback_core_coeff_min = 1.0
    split_feedback_core_coeff_max = 1.0
    split_feedback_core_coeff_map_applied = False
    split_feedback_activation_step = None
    split_feedback_owner_mask_digest = ""
    split_feedback_daughter_footprint_digest = ""
    split_feedback_coefficient_map_digest = ""
    if APPENDIX_C_SPLIT_FEEDBACK_ENABLED and isinstance(split_feedback_core_state, dict):
        split_feedback_core_active = bool(split_feedback_core_state.get("active"))
        split_feedback_activation_step = split_feedback_core_state.get("activation_step")
        split_feedback_owner_mask_digest = str(
            split_feedback_core_state.get("owner_mask_digest") or ""
        )
        split_feedback_daughter_footprint_digest = str(
            split_feedback_core_state.get("daughter_footprint_digest") or ""
        )
        split_feedback_coefficient_map_digest = str(
            split_feedback_core_state.get("coefficient_map_digest") or ""
        )
        coeff_map = split_feedback_core_state.get("coefficient_map_tensor")
        if split_feedback_core_active and isinstance(coeff_map, torch.Tensor):
            if coeff_map.shape == Jx.shape:
                coeff_map_t = coeff_map.to(device=Jx.device, dtype=Jx.dtype)
            else:
                coeff_map_t = torch.ones_like(Jx)
            Jx = Jx * coeff_map_t
            Jy = Jy * coeff_map_t
            split_feedback_core_coeff_map_applied = True
            split_feedback_core_coeff_mean = float(torch.mean(coeff_map_t).item())
            split_feedback_core_coeff_min = float(torch.min(coeff_map_t).item())
            split_feedback_core_coeff_max = float(torch.max(coeff_map_t).item())
        _hook(
            "post_split_feedback_core_coupling",
            appendix_c_split_feedback_core_active=torch.tensor(
                1.0 if split_feedback_core_active else 0.0, device=device
            ),
            appendix_c_split_feedback_core_coeff_mean=torch.tensor(
                split_feedback_core_coeff_mean, device=device
            ),
            appendix_c_split_feedback_core_coeff_min=torch.tensor(
                split_feedback_core_coeff_min, device=device
            ),
            appendix_c_split_feedback_core_coeff_max=torch.tensor(
                split_feedback_core_coeff_max, device=device
            ),
            appendix_c_split_feedback_activation_step=(
                -1 if split_feedback_activation_step is None else int(split_feedback_activation_step)
            ),
        )

    j_guard_state = {
        "v_guard_mode": V_GUARD_MODE,
        "v_guard_ref_quantile": float(V_GUARD_REF_QUANTILE),
        "v_guard_ref_multiplier": float(V_GUARD_REF_MULTIPLIER),
        "v_guard_radius_min": float(V_GUARD_RADIUS_MIN),
        "v_guard_quantile_method": V_GUARD_QUANTILE_METHOD,
        "v_guard_reference_stat": V_GUARD_REFERENCE_STAT,
        "v_guard_stage": V_GUARD_STAGE,
        "v_guard_nonfinite_input_frac_step": float(v_guard_nonfinite_input_frac_t.item()),
        "v_guard_ref_value_step": float(v_guard_ref_value_t.item()),
        "v_guard_radius_step": float(v_guard_radius_t.item()),
        "v_guard_floor_active_step": bool(v_guard_floor_active_step_t.item() > 0.5),
        "v_guard_scale_mean_step": float(v_guard_scale_mean_step_t.item()),
        "v_guard_scale_p95_step": float(v_guard_scale_p95_step_t.item()),
        "v_guard_severity_mean_step": float(v_guard_severity_mean_step_t.item()),
        "v_guard_severity_p95_step": float(v_guard_severity_p95_step_t.item()),
        "J_guard_mode": J_GUARD_MODE,
        "J_guard_radius_max": float(J_GUARD_RADIUS_MAX),
        "J_guard_rational_p": float(J_GUARD_RATIONAL_P),
        "J_guard_radius_eps": float(J_GUARD_RADIUS_EPS),
        "J_guard_scale_mean_step": float(J_guard_scale_mean_step_t.item()),
        "J_guard_scale_p95_step": float(J_guard_scale_p95_step_t.item()),
        "J_guard_severity_mean_step": float(J_guard_severity_mean_step_t.item()),
        "J_guard_severity_p95_step": float(J_guard_severity_p95_step_t.item()),
        "appendix_c_split_feedback_core_coupling_applied_step": bool(
            split_feedback_core_coeff_map_applied
        ),
        "appendix_c_split_feedback_core_coefficient_mean_step": float(
            split_feedback_core_coeff_mean
        ),
        "appendix_c_split_feedback_core_coefficient_min_step": float(
            split_feedback_core_coeff_min
        ),
        "appendix_c_split_feedback_core_coefficient_max_step": float(
            split_feedback_core_coeff_max
        ),
        "appendix_c_split_feedback_core_activation_step": (
            None if split_feedback_activation_step is None else int(split_feedback_activation_step)
        ),
        "appendix_c_split_feedback_core_owner_mask_digest_step": split_feedback_owner_mask_digest,
        "appendix_c_split_feedback_core_daughter_footprint_digest_step": (
            split_feedback_daughter_footprint_digest
        ),
        "appendix_c_split_feedback_core_coefficient_map_digest_step": (
            split_feedback_coefficient_map_digest
        ),
    }
    return Jx, Jy, v_up, v_vp, sqrt_g, j_guard_state

def covariant_divergence(Jx, Jy, g_xx, g_xy, g_yy):
    det_g, sqrt_g, gxx_inv, gxy_inv, gyy_inv = metric_det_and_inv(g_xx, g_xy, g_yy)

    J_up = gxx_inv*Jx + gxy_inv*Jy
    J_vp = gxy_inv*Jx + gyy_inv*Jy

    flux_x = sqrt_g * J_up
    flux_y = sqrt_g * J_vp

    div_x = (torch.roll(flux_x,-1,0) - torch.roll(flux_x,1,0))/(2*dx)
    div_y = (torch.roll(flux_y,-1,1) - torch.roll(flux_y,1,1))/(2*dy)

    return -(div_x + div_y) / (sqrt_g + eps)

def update_metric_from_K(C, Jx, Jy, g_xx, g_xy, g_yy, I_sum):
    """Update metric with explicit ξ-gradient and η-identity terms."""
    global READBACK_DELAY_WARMUP_COUNT
    global READBACK_DELAY_ACTIVE_COUNT
    old_g_xx = g_xx
    old_g_xy = g_xy
    old_g_yy = g_yy
    dC_dx, dC_dy = compute_gradients(C)
    grad_sq = dC_dx * dC_dx + dC_dy * dC_dy
    _hook(
        "post_gradC",
        gradC_rms=torch.sqrt(torch.mean(grad_sq) + eps),
        gradC_max=torch.sqrt(torch.max(grad_sq) + eps),
        gradC_dx_field=dC_dx,
        gradC_dy_field=dC_dy,
    )

    # ordinary gradient contribution (ξ term)
    grad_term_xx = xi_grad * dC_dx * dC_dx
    grad_term_xy = xi_grad * dC_dx * dC_dy
    grad_term_yy = xi_grad * dC_dy * dC_dy

    # identity-only curvature contribution (η term)
    if I_sum is not None:
        id_term_xx = eta_id * I_sum * dC_dx * dC_dx
        id_term_xy = eta_id * I_sum * dC_dx * dC_dy
        id_term_yy = eta_id * I_sum * dC_dy * dC_dy
    else:
        id_term_xx = torch.zeros_like(C)
        id_term_xy = torch.zeros_like(C)
        id_term_yy = torch.zeros_like(C)

    Jx_rb = Jx
    Jy_rb = Jy
    if READBACK_NULL_MODE == "shuffle":
        key = (str(Jx.device), int(Jx.numel()))
        perm = READBACK_SHUFFLE_PERM_CACHE.get(key)
        if perm is None:
            perm_np = np.random.default_rng(READBACK_SHUFFLE_SEED).permutation(int(Jx.numel())).astype(np.int64)
            perm = torch.from_numpy(perm_np).to(device=Jx.device)
            READBACK_SHUFFLE_PERM_CACHE[key] = perm
        Jx_rb = Jx.reshape(-1).index_select(0, perm).reshape_as(Jx)
        Jy_rb = Jy.reshape(-1).index_select(0, perm).reshape_as(Jy)
    elif READBACK_NULL_MODE == "delay" and READBACK_DELAY_STEPS > 0:
        if len(READBACK_DELAY_QUEUE_X) >= READBACK_DELAY_STEPS:
            Jx_rb = READBACK_DELAY_QUEUE_X[0]
            Jy_rb = READBACK_DELAY_QUEUE_Y[0]
            READBACK_DELAY_ACTIVE_COUNT += 1
        else:
            Jx_rb = torch.zeros_like(Jx)
            Jy_rb = torch.zeros_like(Jy)
            READBACK_DELAY_WARMUP_COUNT += 1
        READBACK_DELAY_QUEUE_X.append(Jx.detach().clone())
        READBACK_DELAY_QUEUE_Y.append(Jy.detach().clone())

    rb_term_xx = zeta_flux_eff * Jx_rb * Jx_rb
    rb_term_xy = zeta_flux_eff * Jx_rb * Jy_rb
    rb_term_yy = zeta_flux_eff * Jy_rb * Jy_rb
    K_xx = lam_pot*C*g_xx + grad_term_xx + id_term_xx + rb_term_xx
    K_xy = lam_pot*C*g_xy + grad_term_xy + id_term_xy + rb_term_xy
    K_yy = lam_pot*C*g_yy + grad_term_yy + id_term_yy + rb_term_yy
    t_grad_sq = grad_term_xx * grad_term_xx + 2.0 * grad_term_xy * grad_term_xy + grad_term_yy * grad_term_yy
    t_rb_sq = rb_term_xx * rb_term_xx + 2.0 * rb_term_xy * rb_term_xy + rb_term_yy * rb_term_yy
    t_id_sq = id_term_xx * id_term_xx + 2.0 * id_term_xy * id_term_xy + id_term_yy * id_term_yy
    rb_gt_grad_mask = t_rb_sq > t_grad_sq
    rb_gt_grad_count = int(torch.count_nonzero(rb_gt_grad_mask).item())
    rb_gt_grad_total = int(rb_gt_grad_mask.numel())
    rb_gt_grad_frac = torch.mean(rb_gt_grad_mask.to(torch.float32))
    T_grad_rms_t = torch.sqrt(torch.mean(t_grad_sq) + eps)
    # No-epsilon readback norm over the actual injected metric-update term.
    t_rb_sq_mean_t = torch.mean(t_rb_sq)
    T_rb_update_norm_t = torch.sqrt(torch.clamp(t_rb_sq_mean_t, min=0.0))
    READBACK_TERM_UPDATE_NORM_STEP_SAMPLES.append(float(T_rb_update_norm_t.item()))
    T_rb_rms_t = torch.sqrt(torch.mean(t_rb_sq) + eps)
    READBACK_INJECTION_NORM_STEP_SAMPLES.append(float(T_rb_rms_t.item()))
    T_rb_mag = torch.sqrt(t_rb_sq + eps)
    T_rb_mag_mean = torch.mean(T_rb_mag)
    K_raw_xx = K_xx
    K_raw_xy = K_xy
    K_raw_yy = K_yy
    detK_raw = K_raw_xx * K_raw_yy - K_raw_xy * K_raw_xy
    traceK_raw = K_raw_xx + K_raw_yy
    k_scale_raw = torch.clamp(0.5 * torch.abs(traceK_raw), min=K_EMERGENCY_EIG_MIN)
    detK_raw_floor = torch.clamp(K_REL_DET_FLOOR_FRAC * (k_scale_raw * k_scale_raw), min=K_EMERGENCY_DET_MIN)
    detK_raw_abs = torch.abs(detK_raw)
    detK_raw_abs_lt_floor = detK_raw_abs < detK_raw_floor
    detK_raw_neg = detK_raw < 0.0
    detK_raw_flat = detK_raw.reshape(-1)
    detK_raw_q10 = torch.quantile(detK_raw_flat, 0.10)
    detK_raw_q50 = torch.quantile(detK_raw_flat, 0.50)
    detK_raw_q90 = torch.quantile(detK_raw_flat, 0.90)
    discK_raw = torch.sqrt(torch.clamp((K_raw_xx - K_raw_yy) ** 2 + 4.0 * K_raw_xy * K_raw_xy, min=0.0))
    lambda1_raw = 0.5 * (traceK_raw + discK_raw)
    lambda2_raw = 0.5 * (traceK_raw - discK_raw)
    lambda2_raw_flat = lambda2_raw.reshape(-1)
    lambda2_raw_q10 = torch.quantile(lambda2_raw_flat, 0.10)
    lambda2_raw_q50 = torch.quantile(lambda2_raw_flat, 0.50)
    lambda2_raw_q90 = torch.quantile(lambda2_raw_flat, 0.90)
    Kxx_abs_median = torch.quantile(torch.abs(K_raw_xx).reshape(-1), 0.50)
    Kyy_abs_median = torch.quantile(torch.abs(K_raw_yy).reshape(-1), 0.50)
    traceK_median = torch.quantile(traceK_raw.reshape(-1), 0.50)
    froK_median = torch.quantile(
        torch.sqrt(K_raw_xx * K_raw_xx + 2.0 * K_raw_xy * K_raw_xy + K_raw_yy * K_raw_yy + eps).reshape(-1),
        0.50,
    )
    _hook(
        "post_K_raw",
        T_grad_rms=T_grad_rms_t,
        T_rb_rms=T_rb_rms_t,
        rb_term_metric_update_norm=T_rb_update_norm_t,
        T_rb_trace_mean=torch.mean(rb_term_xx + rb_term_yy),
        T_rb_cv=torch.std(T_rb_mag) / (T_rb_mag_mean + eps),
        T_id_rms=torch.sqrt(torch.mean(t_id_sq) + eps),
        rb_vs_grad=T_rb_rms_t / (T_grad_rms_t + eps),
        rb_gt_grad_count=rb_gt_grad_count,
        rb_gt_grad_total=rb_gt_grad_total,
        rb_gt_grad_frac=rb_gt_grad_frac,
        rb_gt_grad_pct=100.0 * rb_gt_grad_frac,
        detK_raw_min=torch.min(detK_raw),
        detK_raw_mean=torch.mean(detK_raw),
        detK_raw_q10=detK_raw_q10,
        detK_raw_q50=detK_raw_q50,
        detK_raw_q90=detK_raw_q90,
        detK_raw_abs_lt_floor_frac=torch.mean(detK_raw_abs_lt_floor.to(torch.float32)),
        detK_raw_neg_frac=torch.mean(detK_raw_neg.to(torch.float32)),
        K_xx_abs_median=Kxx_abs_median,
        K_yy_abs_median=Kyy_abs_median,
        traceK_median=traceK_median,
        froK_median=froK_median,
        lambda1_raw_median=torch.quantile(lambda1_raw.reshape(-1), 0.50),
        lambda2_raw_median=lambda2_raw_q50,
        lambda2_raw_q10=lambda2_raw_q10,
        lambda2_raw_q50=lambda2_raw_q50,
        lambda2_raw_q90=lambda2_raw_q90,
        T_grad_trace_field=(grad_term_xx + grad_term_yy),
        T_rb_trace_field=(rb_term_xx + rb_term_yy),
        readback_null_mode=READBACK_NULL_MODE,
        **_operator_tensor_payload(
            K_raw_xx_field=K_raw_xx,
            K_raw_xy_field=K_raw_xy,
            K_raw_yy_field=K_raw_yy,
            grad_term_xx_field=grad_term_xx,
            grad_term_xy_field=grad_term_xy,
            grad_term_yy_field=grad_term_yy,
            rb_term_xx_field=rb_term_xx,
            rb_term_xy_field=rb_term_xy,
            rb_term_yy_field=rb_term_yy,
            id_term_xx_field=id_term_xx,
            id_term_xy_field=id_term_xy,
            id_term_yy_field=id_term_yy,
        ),
    )

    K_pre_xx = K_raw_xx + K_ISO_EPS
    K_pre_xy = K_raw_xy
    K_pre_yy = K_raw_yy + K_ISO_EPS
    traceK = K_pre_xx + K_pre_yy
    discK = torch.sqrt(torch.clamp((K_pre_xx - K_pre_yy) ** 2 + 4.0 * K_pre_xy * K_pre_xy, min=0.0))
    eig2 = 0.5 * (traceK - discK)
    k_local_scale = torch.clamp(0.5 * torch.abs(traceK), min=K_EMERGENCY_EIG_MIN)
    eig_floor = torch.clamp(K_REL_EIG_FLOOR_FRAC * k_local_scale, min=K_EMERGENCY_EIG_MIN)
    eig_shift = torch.clamp(eig_floor - eig2, min=0.0)
    eig_shift_cap = K_REL_EIG_SHIFT_MAX_FRAC * k_local_scale
    eig_shift = torch.clamp(eig_shift, max=eig_shift_cap)

    K_eff_xx = K_pre_xx + eig_shift
    K_eff_xy = K_pre_xy
    K_eff_yy = K_pre_yy + eig_shift
    detK_postshift_preclamp = K_eff_xx * K_eff_yy - K_eff_xy * K_eff_xy
    detK_floor = torch.clamp(K_REL_DET_FLOOR_FRAC * (k_local_scale * k_local_scale), min=K_EMERGENCY_DET_MIN)
    detK_floor_hit = detK_postshift_preclamp < detK_floor
    detK = torch.where(detK_floor_hit, detK_floor, detK_postshift_preclamp)
    detK_clamp_hit_frac = torch.mean(detK_floor_hit.to(torch.float32))
    detK_postshift_flat = detK_postshift_preclamp.reshape(-1)
    detK_postshift_q10 = torch.quantile(detK_postshift_flat, 0.10)
    detK_postshift_q50 = torch.quantile(detK_postshift_flat, 0.50)
    detK_postshift_q90 = torch.quantile(detK_postshift_flat, 0.90)
    detK_postshift_abs_lt_floor_frac = torch.mean((torch.abs(detK_postshift_preclamp) < detK_floor).to(torch.float32))
    traceK_post = K_eff_xx + K_eff_yy
    discK_post = torch.sqrt(torch.clamp((K_eff_xx - K_eff_yy) ** 2 + 4.0 * K_eff_xy * K_eff_xy, min=0.0))
    lambda2_post = 0.5 * (traceK_post - discK_post)
    lambda2_post_flat = lambda2_post.reshape(-1)
    lambda2_post_q10 = torch.quantile(lambda2_post_flat, 0.10)
    lambda2_post_q50 = torch.quantile(lambda2_post_flat, 0.50)
    lambda2_post_q90 = torch.quantile(lambda2_post_flat, 0.90)
    detK_used_floor_frac = torch.mean(detK_floor_hit.to(torch.float32))
    eig_shift_rel = torch.clamp(eig_shift / (k_local_scale + eps), min=0.0, max=1.0)
    k_reg_severity = relative_intervention_severity(
        eig_shift_rel,
        detK_floor_hit,
    )
    K_REG_SEVERITY_SAMPLES.append(float(torch.mean(k_reg_severity).item()))
    K_REG_EIG_SHIFT_REL_SAMPLES.append(float(torch.mean(eig_shift_rel).item()))
    K_REG_TRACE_ABS_REF_SAMPLES.append(float(torch.mean(k_local_scale).item()))
    K_REG_TRACE_ABS_MAX_SAMPLES.append(float(torch.max(torch.abs(traceK_post)).item()))
    _hook(
        "post_K_regularized",
        detK_min=torch.min(detK),
        detK_mean=torch.mean(detK),
        detK_postshift_q10=detK_postshift_q10,
        detK_postshift_q50=detK_postshift_q50,
        detK_postshift_q90=detK_postshift_q90,
        detK_postshift_abs_lt_floor_frac=detK_postshift_abs_lt_floor_frac,
        lambda2_post_q10=lambda2_post_q10,
        lambda2_post_q50=lambda2_post_q50,
        lambda2_post_q90=lambda2_post_q90,
        detK_clamp_hit_frac=detK_clamp_hit_frac,
        detK_used_floor_frac=detK_used_floor_frac,
        detK_reg_floor_frac=detK_used_floor_frac,
        eig_shift_mean=torch.mean(eig_shift),
        eig_shift_max=torch.max(eig_shift),
        eig_shift_rel_mean=torch.mean(eig_shift_rel),
        eig_shift_rel_max=torch.max(eig_shift_rel),
        k_reg_severity_mean=torch.mean(k_reg_severity),
        k_reg_severity_p95=torch.quantile(k_reg_severity.reshape(-1), 0.95),
    )
    inv_detK = 1.0 / detK

    g_new_xx = K_eff_yy * inv_detK
    g_new_xy = -K_eff_xy * inv_detK
    g_new_yy = K_eff_xx * inv_detK

    torch.nan_to_num(g_new_xx, nan=1.0, out=g_new_xx)
    torch.nan_to_num(g_new_xy, nan=0.0, out=g_new_xy)
    torch.nan_to_num(g_new_yy, nan=1.0, out=g_new_yy)
    _hook(
        "post_g_preblend",
        g_new_rms=torch.sqrt(
            torch.mean(g_new_xx * g_new_xx + 2.0 * g_new_xy * g_new_xy + g_new_yy * g_new_yy) + eps
        ),
    )

    blend = metric_blend
    g_xx = (1-blend)*g_xx + blend*g_new_xx
    g_xy = (1-blend)*g_xy + blend*g_new_xy
    g_yy = (1-blend)*g_yy + blend*g_new_yy

    g_xx, g_xy, g_yy, det_g_after = regularise_metric(g_xx, g_xy, g_yy)
    _hook(
        "post_g_postblend",
        detg_min=torch.min(det_g_after),
        detg_mean=torch.mean(det_g_after),
        G_frob_field=torch.sqrt(g_xx * g_xx + 2.0 * g_xy * g_xy + g_yy * g_yy + eps),
        **_operator_tensor_payload(
            g_xx_field=g_xx,
            g_xy_field=g_xy,
            g_yy_field=g_yy,
        ),
    )

    if operator_diagnostics:
        traceK = K_eff_xx + K_eff_yy
        discK = torch.sqrt(torch.clamp((K_eff_xx - K_eff_yy) ** 2 + 4.0 * K_eff_xy * K_eff_xy, min=0.0))
        eig1 = 0.5 * (traceK + discK)
        eig2 = 0.5 * (traceK - discK)
        eig_abs1 = torch.abs(eig1)
        eig_abs2 = torch.abs(eig2)
        eig_max = torch.maximum(eig_abs1, eig_abs2)
        eig_min = torch.minimum(eig_abs1, eig_abs2)
        condK = eig_max / (eig_min + eps)

        g_drift = torch.sqrt(
            torch.mean(
                (g_xx - old_g_xx) ** 2
                + 2.0 * (g_xy - old_g_xy) ** 2
                + (g_yy - old_g_yy) ** 2
            )
            + eps
        )

        operator_state = {
            "detK_mean_t": torch.mean(detK),
            "detK_min_t": torch.min(detK),
            "condK_mean_t": torch.mean(condK),
            "condK_max_t": torch.max(condK),
            "detg_mean_t": torch.mean(det_g_after),
            "detg_min_t": torch.min(det_g_after),
            "g_drift_rms_t": g_drift,
            "degeneracy_detK_frac_t": torch.mean((torch.abs(detK) <= OP_DETK_OCC_THRESH).to(torch.float32)),
            "degeneracy_condK_frac_t": torch.mean((condK >= OP_CONDK_OCC_THRESH).to(torch.float32)),
            "degeneracy_detg_frac_t": torch.mean((det_g_after <= OP_DETG_OCC_THRESH).to(torch.float32)),
        }
    else:
        zero = torch.tensor(0.0, device=device)
        operator_state = {
            "detK_mean_t": zero,
            "detK_min_t": zero,
            "condK_mean_t": zero,
            "condK_max_t": zero,
            "detg_mean_t": zero,
            "detg_min_t": zero,
            "g_drift_rms_t": zero,
            "degeneracy_detK_frac_t": zero,
            "degeneracy_condK_frac_t": zero,
            "degeneracy_detg_frac_t": zero,
        }

    return g_xx, g_xy, g_yy, operator_state

# ============================================================
# COHERENCE RHS & STEP
# ============================================================
def rhs_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum, *, split_feedback_core_state: dict[str, Any] | None = None):
    Jx, Jy, v_up, v_vp, sqrt_g, j_guard_state = compute_flux(
        C,
        g_xx,
        g_xy,
        g_yy,
        spark_mask,
        I_sum,
        split_feedback_core_state=split_feedback_core_state,
    )
    dCdt_flux = covariant_divergence(Jx, Jy, g_xx, g_xy, g_yy)
    _hook("post_divergence", dCdt_flux_rms=torch.sqrt(torch.mean(dCdt_flux * dCdt_flux) + eps))
    if I_sum is not None:
        dCdt = dCdt_flux + alpha_id * I_sum
    else:
        dCdt = dCdt_flux
    dCdt = dCdt + nonlocal_strength * compute_nonlocal_proxy(C)
    return dCdt, Jx, Jy, v_up, v_vp, j_guard_state

def estimate_dt(v_up, v_vp):
    """Combined CFL: advection (coherence) + diffusion (identities)."""
    vmax = torch.max(torch.sqrt(v_up*v_up + v_vp*v_vp))
    dt_adv_fallback_used = bool(vmax < 1e-6)
    if vmax < 1e-6:
        dt_adv = 1e-3
    else:
        dt_adv = cfl_safety * min(dx, dy) / (vmax.item() + eps)

    dt_diff = cfl_safety * min(dx**2, dy**2) / (4.0 * D_id + eps)
    return min(dt_adv, dt_diff), dt_adv_fallback_used

def project_to_invariant(C, g_xx, g_xy, g_yy, target_mass):
    """
    Enforce ∫ C√|g| = target_mass while preserving spatial pattern
    as much as possible: correct by adding a small term ∝ C, rather
    than uniform rescaling.
    """
    det_g, sqrt_g, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
    current_mass = torch.sum(C * sqrt_g) * dx * dy
    delta_mass = target_mass - current_mass.item()

    if abs(delta_mass) > eps:
        # Weight proportional to existing C, with a tiny floor
        weight = torch.where(C > 0.0, C, torch.tensor(1e-12, device=device))
        weight_sum = torch.sum(weight * sqrt_g) * dx * dy
        correction = (delta_mass / (weight_sum.item() + eps)) * weight
        C = C + correction
        # v19 primary path enforces non-negativity only (no fixed absolute C_max cap).
        torch.clamp_(C, min=C_min)

    return C

def rk2_step(
    C,
    g_xx,
    g_xy,
    g_yy,
    target_mass,
    spark_mask,
    I_sum,
    *,
    split_feedback_core_state: dict[str, Any] | None = None,
):
    metric_samples_start = len(METRIC_REG_SEVERITY_SAMPLES)
    metric_fallback_start = len(METRIC_REG_FALLBACK_FRAC_SAMPLES)
    k_severity_start = len(K_REG_SEVERITY_SAMPLES)
    k_eig_rel_start = len(K_REG_EIG_SHIFT_REL_SAMPLES)
    dCdt1, Jx1, Jy1, v1, w1, j_guard_state_1 = rhs_C(
        C,
        g_xx,
        g_xy,
        g_yy,
        spark_mask,
        I_sum,
        split_feedback_core_state=split_feedback_core_state,
    )
    dt, dt_adv_fallback_used = estimate_dt(v1, w1)

    C_tilde = C + dt*dCdt1
    torch.clamp_(C_tilde, min=C_min)

    dCdt2, Jx2, Jy2, v2, w2, j_guard_state_2 = rhs_C(
        C_tilde,
        g_xx,
        g_xy,
        g_yy,
        spark_mask,
        I_sum,
        split_feedback_core_state=split_feedback_core_state,
    )

    C_new = C + 0.5*dt*(dCdt1 + dCdt2)
    # v19 step-2: explicit emergency fallback accounting (non-finite containment only).
    nonfinite_mask = ~torch.isfinite(C_new)
    fallback_frac_step = float(torch.mean(nonfinite_mask.to(torch.float32)).item())
    if fallback_frac_step > 0.0:
        torch.nan_to_num(C_new, nan=0.0, posinf=C_emergency_abs_cap, neginf=C_min, out=C_new)
        torch.clamp_(C_new, min=C_min, max=C_emergency_abs_cap)
    else:
        torch.clamp_(C_new, min=C_min)

    C_new, local_c_polarity_probe_guard_state = _apply_local_c_polarity_probe(
        C_new,
        split_feedback_core_state,
    )

    # First projection enforces mass on the pre-update metric.
    C_new = project_to_invariant(C_new, g_xx, g_xy, g_yy, target_mass)
    g_xx, g_xy, g_yy, operator_state = update_metric_from_K(C_new, Jx2, Jy2, g_xx, g_xy, g_yy, I_sum)
    # Re-project after metric update so reported mass stays invariant on the final metric.
    C_new = project_to_invariant(C_new, g_xx, g_xy, g_yy, target_mass)

    metric_step_values = METRIC_REG_SEVERITY_SAMPLES[metric_samples_start:]
    metric_fallback_step_values = METRIC_REG_FALLBACK_FRAC_SAMPLES[metric_fallback_start:]
    k_step_values = K_REG_SEVERITY_SAMPLES[k_severity_start:]
    k_eig_rel_step_values = K_REG_EIG_SHIFT_REL_SAMPLES[k_eig_rel_start:]
    if metric_step_values:
        metric_reg_severity_mean_step = float(np.mean(np.asarray(metric_step_values, dtype=np.float64)))
        metric_reg_severity_p95_step = float(np.quantile(np.asarray(metric_step_values, dtype=np.float64), 0.95))
    else:
        metric_reg_severity_mean_step = 0.0
        metric_reg_severity_p95_step = 0.0
    if metric_fallback_step_values:
        metric_reg_fallback_frac_step = float(np.mean(np.asarray(metric_fallback_step_values, dtype=np.float64)))
    else:
        metric_reg_fallback_frac_step = 0.0
    if k_step_values:
        k_reg_severity_mean_step = float(np.mean(np.asarray(k_step_values, dtype=np.float64)))
        k_reg_severity_p95_step = float(np.quantile(np.asarray(k_step_values, dtype=np.float64), 0.95))
    else:
        k_reg_severity_mean_step = 0.0
        k_reg_severity_p95_step = 0.0
    if k_eig_rel_step_values:
        eig_shift_rel_mean_step = float(np.mean(np.asarray(k_eig_rel_step_values, dtype=np.float64)))
        eig_shift_rel_max_step = float(np.max(np.asarray(k_eig_rel_step_values, dtype=np.float64)))
    else:
        eig_shift_rel_mean_step = 0.0
        eig_shift_rel_max_step = 0.0

    guard_state = dict(j_guard_state_2 if isinstance(j_guard_state_2, dict) else j_guard_state_1)
    guard_state["dt_adv_fallback_used_step"] = bool(dt_adv_fallback_used)
    guard_state["C_emergency_fallback_frac_step"] = float(fallback_frac_step)
    # Severity is defined as attenuation/fallback scale in [0,1); fallback fraction is the native proxy here.
    guard_state["C_emergency_fallback_severity_step"] = float(max(0.0, min(1.0, fallback_frac_step)))
    guard_state["fallback_triggered_step"] = bool(fallback_frac_step > 0.0)
    guard_state["C_primary_upper_clip_applied_step"] = bool(fallback_frac_step > 0.0)
    guard_state["metric_reg_severity_mean_step"] = float(metric_reg_severity_mean_step)
    guard_state["metric_reg_severity_p95_step"] = float(metric_reg_severity_p95_step)
    guard_state["metric_reg_fallback_frac_step"] = float(metric_reg_fallback_frac_step)
    guard_state["K_reg_severity_mean_step"] = float(k_reg_severity_mean_step)
    guard_state["K_reg_severity_p95_step"] = float(k_reg_severity_p95_step)
    guard_state["eig_shift_rel_mean_step"] = float(eig_shift_rel_mean_step)
    guard_state["eig_shift_rel_max_step"] = float(eig_shift_rel_max_step)
    guard_state.update(local_c_polarity_probe_guard_state)

    return C_new, g_xx, g_xy, g_yy, dt, v2, w2, operator_state, guard_state

# ============================================================
# INITIAL CONDITIONS
# ============================================================
def gaussian_blob(Xg, Yg, cx, cy, s):
    """Create a Gaussian blob centered at (cx, cy) with width s."""
    return torch.exp(-((Xg-cx)**2 + (Yg-cy)**2)/(2*s*s))

# Create meshgrid on device (both physical units and integer indices)
X = torch.arange(Nx, device=device) * dx
Y = torch.arange(Ny, device=device) * dy
Xg, Yg = torch.meshgrid(X, Y, indexing='ij')
domain_x_max = dx * max(Nx - 1, 1)
domain_y_max = dy * max(Ny - 1, 1)
# Integer index grids for identity seeding (use these in seed_identity_at to match ix/iy indices)
X_idx = torch.arange(Nx, device=device)
Y_idx = torch.arange(Ny, device=device)
Xg_idx, Yg_idx = torch.meshgrid(X_idx, Y_idx, indexing='ij')

# Initialize coherence field from compiled artifact or legacy blobs.
init_hints = {}
if ARGS.init_mode == "field" or (ARGS.init_mode == "auto" and ARGS.init_field):
    C, init_provenance, init_hints = load_compiled_init_field(
        init_field_path=str(ARGS.init_field),
        key=ARGS.init_field_key,
        nx=Nx,
        ny=Ny,
        device=device,
        c_min=C_min,
        c_max=C_init_clip_max,
        init_flux_hints=ARGS.init_flux_hints,
    )
    print(
        f"[INIT] source=compiled_field path={init_provenance['init_field_path']} "
        f"key={init_provenance['init_field_key']} layout={init_provenance['init_field_layout']}"
    )
    if ARGS.init_flux_hints == "on":
        print(
            f"[INIT] flux_hints_mode=on loaded={init_provenance['init_flux_hints_loaded']} "
            "(hints are metadata-only in v16)"
        )
else:
    blob_specs = load_blob_specs("configs/blobs.json")
    C = torch.zeros(Nx, Ny, device=device)
    for blob in blob_specs:
        C += gaussian_blob(
            Xg,
            Yg,
            blob["x"] * domain_x_max,
            blob["y"] * domain_y_max,
            blob["sigma"],
        )
    C += 0.05 * torch.randn(Nx, Ny, device=device)
    torch.clamp_(C, min=C_min)
    init_provenance = {
        "init_source": "blob",
        "init_field_path": None,
        "init_field_sha256": None,
        "init_field_key": None,
        "init_field_layout": None,
        "init_flux_hints_mode": ARGS.init_flux_hints,
        "init_flux_hints_loaded": False,
        "init_field_manifest_summary": {},
        "init_field_meta_path": None,
    }

INIT_SOURCE = init_provenance["init_source"]
INIT_FIELD_PATH = init_provenance["init_field_path"]
INIT_FIELD_KEY = init_provenance["init_field_key"]
INIT_FIELD_SHA256 = init_provenance["init_field_sha256"]
INIT_FIELD_LAYOUT = init_provenance["init_field_layout"]
INIT_FIELD_META_PATH = init_provenance["init_field_meta_path"]
INIT_FIELD_MANIFEST_SUMMARY = init_provenance["init_field_manifest_summary"]
INIT_FLUX_HINTS_MODE = init_provenance["init_flux_hints_mode"]
INIT_FLUX_HINTS_LOADED = init_provenance["init_flux_hints_loaded"]
P29_NATIVE_C_CHECKPOINT_RELOAD_PROVENANCE = _load_p29_native_c_checkpoint_reload_provenance()
if (
    APPENDIX_C_SPLIT_FEEDBACK_ENABLED
    and (
        (
            APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR
            and (
                APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE == "checkpoint_C0"
                or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE == "checkpoint_C0"
            )
        )
        or (
            APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE
            and APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE == "checkpoint_C0"
        )
    )
):
    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CHECKPOINT_C0_TENSOR = C.detach().clone()

# Initialize metric (flat space initially)
g_xx = torch.ones_like(C)
g_xy = torch.zeros_like(C)
g_yy = torch.ones_like(C)

# Compute initial mass target for invariant projection
det_g0, sqrt_g0, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
target_mass0 = torch.sum(C * sqrt_g0) * dx * dy
target_mass0_value = float(target_mass0.item())
# Identity mass cap follows a fraction of structured coherence mass.
structured_C0 = torch.clamp(C - coherence_bg_floor, min=0.0)
structured_mass0 = torch.sum(structured_C0 * sqrt_g0) * dx * dy
structured_mass0_value = float(structured_mass0.item())
I_global_mass_cap = I_cap_fraction * structured_mass0_value
print(f"Initial coherence mass (metric-weighted): {target_mass0_value:.4f}")
print(
    f"Initial structured coherence mass (C>{coherence_bg_floor:.3f}): "
    f"{structured_mass0_value:.4f}"
)
print(
    f"Identity mass cap: {I_global_mass_cap:.4f} "
    f"(fraction={I_cap_fraction:.3f}, birth_gate={I_birth_gate_fraction:.3f}, "
    f"closure_mode={closure_mode}, events_control_in_core={events_control_in_core}, "
    f"closure_softness={closure_softness:.2f})"
)
print(
    f"v18 scaffold: nonlocal_mode={nonlocal_mode}, nonlocal_strength={nonlocal_strength:.3f}, "
    f"domain_mode={domain_mode}, domain_adapt_strength={domain_adapt_strength:.3f}, "
    f"operator_diagnostics={operator_diagnostics}"
)
print(
    f"homeostat scaffold: mode={HOMEOSTAT_MODE}, source={HOMEOSTAT_SOURCE}, "
    f"model_class={MODEL_CLASS}, target={ARGS.homeostat_target}, "
    f"setpoint={ARGS.homeostat_setpoint}, gain={ARGS.homeostat_gain}, cap={ARGS.homeostat_cap}, "
    f"ema_gamma={ARGS.homeostat_ema_gamma}, source_shape={ARGS.homeostat_source_shape}, "
    f"source_cap={ARGS.homeostat_source_cap}, source_balance={ARGS.homeostat_source_balance}"
)
print(f"[HOMEOSTAT] runtime contract: {HOMEOSTAT_RUNTIME_GUARD_REASON}")
if HOMEOSTAT_H2_REQUESTED and not HOMEOSTAT_H2_ENABLED:
    print(f"[HOMEOSTAT] {HOMEOSTAT_BALANCED_PENDING_NOTE}")
if HOMEOSTAT_H1_ENABLED:
    print(
        f"[HOMEOSTAT] H1 domain controller active at remap stage; "
        f"radius_max_ratio={HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO:.3f}, "
        f"cap_hit_invalid_thresh={HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH:.3f}"
    )

# Identity fields tensor [max_identities, Nx, Ny] - vectorized storage (padded with zeros)
I_tensor = torch.zeros(max_identities, Nx, Ny, device=device)
n_active = 0  # number of active identities
I_cont = torch.zeros_like(C)
I_sum = None
zero_spark_mask = torch.zeros_like(C)

# ============================================================
# HEADLESS MODE SNAPSHOT MANAGER
# ============================================================
class SnapshotManager:
    """Manage headless mode snapshots with memory or disk storage."""
    
    def __init__(self, storage_mode='memory', snapshot_dir='./snapshots'):
        self.storage_mode = storage_mode
        self.snapshot_dir = snapshot_dir
        self.warned_about_memory = False
        self.meta = {
            'Nx': Nx,
            'Ny': Ny,
            'dx': dx,
            'dy': dy,
            'C_min': C_min,
            'C_display_max': C_display_max,
            'C_emergency_abs_cap': C_emergency_abs_cap,
            'C_init_clip_max': C_init_clip_max,
            'lam_pot': lam_pot,
            'negctrl_lam_scale': negctrl_lam_scale,
            'xi_grad': xi_grad,
            'zeta_flux': zeta_flux,
            'zeta_flux_eff': zeta_flux_eff,
            'beta_rb': readback_beta_rb,
            'kappa_grad': kappa_grad,
            'metric_blend': metric_blend,
            'mobility': mobility,
            'max_identities': max_identities,
            'g_id': g_id,
            'd_id': d_id,
            'D_id': D_id,
            'id_birth_amp': id_birth_amp,
            'id_birth_sigma': id_birth_sigma,
            'id_birth_interval': id_birth_interval,
            'id_birth_per_step': id_birth_per_step,
            'id_min_mass': id_min_mass,
            'eta_id': eta_id,
            'alpha_id': alpha_id,
            'id_cont_source_scale': id_cont_source_scale,
            'id_cont_collapse_ref': id_cont_collapse_ref,
            'spark_birth_sparks_min': spark_birth_sparks_min,
            'I_global_mass_cap': I_global_mass_cap,
            'I_cap_fraction': I_cap_fraction,
            'coherence_bg_floor': coherence_bg_floor,
            'I_birth_gate_fraction': I_birth_gate_fraction,
            'closure_mode': closure_mode,
            'events_control_in_core': events_control_in_core,
            'closure_softness': closure_softness,
            'spark_softness': spark_softness,
            'spark_threshold_base': spark_threshold_base,
            'spark_threshold_closure_slope': spark_threshold_closure_slope,
            'spark_threshold_formula': SPARK_THRESHOLD_FORMULA_EXPRESSION,
            'spark_threshold_policy_id': SPARK_THRESHOLD_FORMULA_POLICY_ID,
            'spark_threshold_policy_hash': SPARK_THRESHOLD_FORMULA_POLICY_HASH,
            'spark_threshold_policy_hash_canonicalization': SPARK_THRESHOLD_FORMULA_CANONICALIZATION,
            'collapse_softness': collapse_softness,
            'model_class': MODEL_CLASS,
            'homeostat_mode': HOMEOSTAT_MODE,
            'homeostat_source': HOMEOSTAT_SOURCE,
            'homeostat_params_resolved': HOMEOSTAT_PARAMS_RESOLVED,
            'homeostat_params_canonicalization': HOMEOSTAT_PARAMS_CANONICALIZATION,
            'homeostat_params_hash': HOMEOSTAT_PARAMS_HASH,
            'homeostat_h1_enabled': HOMEOSTAT_H1_ENABLED,
            'homeostat_h2_requested': HOMEOSTAT_H2_REQUESTED,
            'homeostat_h2_enabled': HOMEOSTAT_H2_ENABLED,
            'homeostat_runtime_insertion_enabled': HOMEOSTAT_RUNTIME_INSERTION_ENABLED,
            'homeostat_runtime_guard_reason': HOMEOSTAT_RUNTIME_GUARD_REASON,
            'homeostat_source_scope': HOMEOSTAT_PROVENANCE_SOURCE_SCOPE,
            'homeostat_allow_post_intervention_source': HOMEOSTAT_ALLOW_POST_INTERVENTION_SOURCE,
            'homeostat_uses_post_intervention_source': False,
            'homeostat_source_guard_policy_id': HOMEOSTAT_SOURCE_GUARD_POLICY_ID,
            'A_active_threshold': HOMEOSTAT_A_ACTIVE_THRESHOLD,
            'A_active_mask_source': HOMEOSTAT_A_ACTIVE_MASK_SOURCE,
            'A_active_morph_cleanup': HOMEOSTAT_A_ACTIVE_MORPH_CLEANUP,
            'A_active_policy_id': HOMEOSTAT_A_ACTIVE_POLICY_ID,
            'core_mass_threshold': HOMEOSTAT_CORE_THRESHOLD,
            'domain_radius_max_ratio': HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO,
            'domain_cap_hit_invalid_threshold': HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH,
            'homeostat_saturation_invalid_threshold': HOMEOSTAT_SATURATION_INVALID_THRESH,
            'homeostat_saturation_step_policy_id': HOMEOSTAT_SATURATION_STEP_POLICY_ID,
            'homeostat_validity_precedence_policy_id': HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
            'homeostat_low_bandwidth_policy_id': HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
            'low_bandwidth_policy_id': HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
            'homeostat_semantics_manifest': HOMEOSTAT_SEMANTICS_MANIFEST,
            'activity': float(ARGS.activity) if ARGS.activity is not None else None,
            'nonlocal_mode': nonlocal_mode,
            'nonlocal_strength': nonlocal_strength,
            'nonlocal_kernel_passes': nonlocal_kernel_passes,
            'domain_mode': domain_mode,
            'domain_adapt_strength': domain_adapt_strength,
            'domain_adapt_interval': domain_adapt_interval,
            'domain_scale_gain': DOMAIN_SCALE_GAIN,
            'operator_diagnostics': operator_diagnostics,
            'operator_diag_interval': operator_diag_interval,
            'operator_condk_occupancy_threshold': OP_CONDK_OCC_THRESH,
            'metric_reg_policy_id': METRIC_REG_POLICY_ID,
            'metric_detg_ref_quantile': METRIC_DETG_REF_QUANTILE,
            'metric_detg_floor_frac': METRIC_DETG_FLOOR_FRAC,
            'metric_detg_cap_mult': METRIC_DETG_CAP_MULT,
            'metric_eig_floor_frac': METRIC_EIG_FLOOR_FRAC,
            'metric_eig_shift_max_frac': METRIC_EIG_SHIFT_MAX_FRAC,
            'metric_emergency_detg_min': METRIC_EMERGENCY_DETG_MIN,
            'k_reg_policy_id': K_REG_POLICY_ID,
            'k_rel_eig_floor_frac': K_REL_EIG_FLOOR_FRAC,
            'k_rel_eig_shift_max_frac': K_REL_EIG_SHIFT_MAX_FRAC,
            'k_rel_det_floor_frac': K_REL_DET_FLOOR_FRAC,
            'k_emergency_det_min': K_EMERGENCY_DET_MIN,
            'k_emergency_eig_min': K_EMERGENCY_EIG_MIN,
            'operator_k_iso_eps': K_ISO_EPS,
            'operator_detk_occupancy_threshold': OP_DETK_OCC_THRESH,
            'operator_detg_occupancy_threshold': OP_DETG_OCC_THRESH,
            'initial_structured_coherence_mass': structured_mass0_value,
            'spark_rel_det_thresh': spark_rel_det_thresh,
            'spark_rel_grad_thresh': spark_rel_grad_thresh,
            'l1_metrics': [
                'spark_score_mean',
                'spark_score_max',
                'collapse_score_mean',
                'collapse_score_max',
            ],
            'closure_metrics': [
                'closure_birth_score',
                'closure_sparks_factor',
                'closure_mass_factor',
                'closure_slots_factor',
                'closure_interval_factor',
                'closure_births',
            ],
            'operator_metrics': [
                'operator_detK_mean',
                'operator_detK_min',
                'operator_condK_mean',
                'operator_condK_max',
                'operator_detg_mean',
                'operator_detg_min',
                'operator_g_drift_rms',
                'operator_degeneracy_detK_frac',
                'operator_degeneracy_condK_frac',
                'operator_degeneracy_detg_frac',
            ],
            'nonlocal_metrics': [
                'nonlocal_term_mean',
                'nonlocal_term_rms',
            ],
            'domain_metrics': [
                'domain_applied',
                'domain_scale_policy',
                'domain_scale',
                'domain_scale_ratio',
                'domain_radius_ratio',
                'domain_cap_hit',
                'domain_pressure',
                'domain_mass_before',
                'domain_mass_after',
                'domain_mass_rel_error',
                'domain_mass_target_rel_error',
                'domain_I_mass_before',
                'domain_I_mass_after',
                'domain_I_mass_rel_error',
            ],
            'homeostat_metrics': [
                'homeostat_enabled',
                'homeostat_measure',
                'homeostat_setpoint',
                'homeostat_error',
                'homeostat_action',
                'homeostat_action_raw',
                'homeostat_cap_used',
                'homeostat_saturation_frac_step',
                'homeostat_outside_domain_l1',
            ],
            'cfl_safety': cfl_safety,
            'v_guard_mode': V_GUARD_MODE,
            'v_guard_ref_quantile': float(V_GUARD_REF_QUANTILE),
            'v_guard_ref_multiplier': float(V_GUARD_REF_MULTIPLIER),
            'v_guard_radius_min': float(V_GUARD_RADIUS_MIN),
            'v_guard_quantile_method': V_GUARD_QUANTILE_METHOD,
            'v_guard_reference_stat': V_GUARD_REFERENCE_STAT,
            'v_guard_stage': V_GUARD_STAGE,
            'v_guard_claim_gate_enabled': bool(V_GUARD_CLAIM_GATE_ENABLED),
            'v_guard_claim_gate_policy_id': V_GUARD_CLAIM_GATE_POLICY_ID,
            'init_mode': ARGS.init_mode,
            'init_source': INIT_SOURCE,
            'init_field_path': INIT_FIELD_PATH,
            'init_field_key': INIT_FIELD_KEY,
            'init_field_sha256': INIT_FIELD_SHA256,
            'init_field_layout': INIT_FIELD_LAYOUT,
            'init_field_meta_path': INIT_FIELD_META_PATH,
            'init_field_manifest_summary': INIT_FIELD_MANIFEST_SUMMARY,
            'init_flux_hints_mode': INIT_FLUX_HINTS_MODE,
            'init_flux_hints_loaded': INIT_FLUX_HINTS_LOADED,
        }
        
        if storage_mode == 'disk':
            os.makedirs(snapshot_dir, exist_ok=True)
        
        # Initialize storage containers
        self.steps = []
        if storage_mode == 'memory':
            self.C_snapshots = []
            self.sqrt_g_snapshots = []
            self.spark_snapshots = []  # bool type for clean semantics
            self.spark_soft_snapshots = []
            self.diagnostics = {}      # dict of lists: dt, mass, I_mass, ids

    def add_snapshot(self, step, C, sqrt_g, spark_mask, spark_soft=None,
                    dt_val=None, mass_val=None, I_mass_val=None, n_active_val=None,
                    spark_score_mean_val=None, spark_score_max_val=None,
                    collapse_score_mean_val=None, collapse_score_max_val=None,
                    closure_birth_score_val=None, closure_sparks_factor_val=None,
                    closure_mass_factor_val=None, closure_slots_factor_val=None,
                    closure_interval_factor_val=None, closure_births_val=None,
                    nonlocal_term_mean_val=None, nonlocal_term_rms_val=None,
                    operator_detK_mean_val=None, operator_detK_min_val=None,
                    operator_condK_mean_val=None, operator_condK_max_val=None,
                    operator_detg_mean_val=None, operator_detg_min_val=None,
                    operator_g_drift_rms_val=None,
                    operator_degeneracy_detK_frac_val=None, operator_degeneracy_condK_frac_val=None,
                    operator_degeneracy_detg_frac_val=None,
                    domain_applied_val=None, domain_scale_val=None, domain_pressure_val=None,
                    domain_mass_before_val=None, domain_mass_after_val=None,
                    domain_mass_rel_error_val=None, domain_mass_target_rel_error_val=None,
                    domain_I_mass_before_val=None, domain_I_mass_after_val=None,
                    domain_I_mass_rel_error_val=None):
        """Store a snapshot with optional diagnostics."""
        
        self.steps.append(step)
        ds = DOWNSAMPLE_FACTOR
        
        def maybe_downsample(tensor):
            if ds is not None and ds > 1:
                return tensor[::ds, ::ds].cpu().numpy()
            else:
                return tensor.cpu().numpy()
        
        C_np = maybe_downsample(C)
        sqrt_g_np = maybe_downsample(sqrt_g)
        
        # Store spark as bool for clean semantics (0 or 1, not 255)
        spark_bool = (spark_mask > 0.5).cpu().bool().numpy()
        if ds is not None and ds > 1:
            spark_bool = spark_bool[::ds, ::ds]
        if spark_soft is None:
            spark_soft_np = spark_bool.astype(np.float32)
        else:
            spark_soft_np = maybe_downsample(spark_soft).astype(np.float32, copy=False)
            np.clip(spark_soft_np, 0.0, 1.0, out=spark_soft_np)

        if self.storage_mode == 'memory':
            # Memory mode: check cap warning
            n_snapshots = len(self.C_snapshots) + 1
            if n_snapshots >= MAX_SNAPSHOTS_MEMORY and not self.warned_about_memory:
                print(f"[WARNING] Snapshot count ({n_snapshots}) approaching memory limit. "
                      f"Consider switching to STORAGE_MODE='disk' for long runs.")
                self.warned_about_memory = True
            
            self.C_snapshots.append(C_np)
            self.sqrt_g_snapshots.append(sqrt_g_np)
            self.spark_snapshots.append(spark_bool)
            self.spark_soft_snapshots.append(spark_soft_np)
            
            # Store diagnostics
            if dt_val is not None:
                self.diagnostics.setdefault('dt', []).append(dt_val)
            if mass_val is not None:
                self.diagnostics.setdefault('mass', []).append(mass_val)
            if I_mass_val is not None:
                self.diagnostics.setdefault('I_mass', []).append(I_mass_val)
            if n_active_val is not None:
                self.diagnostics.setdefault('ids', []).append(n_active_val)
            if spark_score_mean_val is not None:
                self.diagnostics.setdefault('spark_score_mean', []).append(spark_score_mean_val)
            if spark_score_max_val is not None:
                self.diagnostics.setdefault('spark_score_max', []).append(spark_score_max_val)
            if collapse_score_mean_val is not None:
                self.diagnostics.setdefault('collapse_score_mean', []).append(collapse_score_mean_val)
            if collapse_score_max_val is not None:
                self.diagnostics.setdefault('collapse_score_max', []).append(collapse_score_max_val)
            if closure_birth_score_val is not None:
                self.diagnostics.setdefault('closure_birth_score', []).append(closure_birth_score_val)
            if closure_sparks_factor_val is not None:
                self.diagnostics.setdefault('closure_sparks_factor', []).append(closure_sparks_factor_val)
            if closure_mass_factor_val is not None:
                self.diagnostics.setdefault('closure_mass_factor', []).append(closure_mass_factor_val)
            if closure_slots_factor_val is not None:
                self.diagnostics.setdefault('closure_slots_factor', []).append(closure_slots_factor_val)
            if closure_interval_factor_val is not None:
                self.diagnostics.setdefault('closure_interval_factor', []).append(closure_interval_factor_val)
            if closure_births_val is not None:
                self.diagnostics.setdefault('closure_births', []).append(closure_births_val)
            if nonlocal_term_mean_val is not None:
                self.diagnostics.setdefault('nonlocal_term_mean', []).append(nonlocal_term_mean_val)
            if nonlocal_term_rms_val is not None:
                self.diagnostics.setdefault('nonlocal_term_rms', []).append(nonlocal_term_rms_val)
            if operator_detK_mean_val is not None:
                self.diagnostics.setdefault('operator_detK_mean', []).append(operator_detK_mean_val)
            if operator_detK_min_val is not None:
                self.diagnostics.setdefault('operator_detK_min', []).append(operator_detK_min_val)
            if operator_condK_mean_val is not None:
                self.diagnostics.setdefault('operator_condK_mean', []).append(operator_condK_mean_val)
            if operator_condK_max_val is not None:
                self.diagnostics.setdefault('operator_condK_max', []).append(operator_condK_max_val)
            if operator_detg_mean_val is not None:
                self.diagnostics.setdefault('operator_detg_mean', []).append(operator_detg_mean_val)
            if operator_detg_min_val is not None:
                self.diagnostics.setdefault('operator_detg_min', []).append(operator_detg_min_val)
            if operator_g_drift_rms_val is not None:
                self.diagnostics.setdefault('operator_g_drift_rms', []).append(operator_g_drift_rms_val)
            if operator_degeneracy_detK_frac_val is not None:
                self.diagnostics.setdefault('operator_degeneracy_detK_frac', []).append(operator_degeneracy_detK_frac_val)
            if operator_degeneracy_condK_frac_val is not None:
                self.diagnostics.setdefault('operator_degeneracy_condK_frac', []).append(operator_degeneracy_condK_frac_val)
            if operator_degeneracy_detg_frac_val is not None:
                self.diagnostics.setdefault('operator_degeneracy_detg_frac', []).append(operator_degeneracy_detg_frac_val)
            if domain_applied_val is not None:
                self.diagnostics.setdefault('domain_applied', []).append(domain_applied_val)
            if domain_scale_val is not None:
                self.diagnostics.setdefault('domain_scale', []).append(domain_scale_val)
            if domain_pressure_val is not None:
                self.diagnostics.setdefault('domain_pressure', []).append(domain_pressure_val)
            if domain_mass_before_val is not None:
                self.diagnostics.setdefault('domain_mass_before', []).append(domain_mass_before_val)
            if domain_mass_after_val is not None:
                self.diagnostics.setdefault('domain_mass_after', []).append(domain_mass_after_val)
            if domain_mass_rel_error_val is not None:
                self.diagnostics.setdefault('domain_mass_rel_error', []).append(domain_mass_rel_error_val)
            if domain_mass_target_rel_error_val is not None:
                self.diagnostics.setdefault('domain_mass_target_rel_error', []).append(domain_mass_target_rel_error_val)
            if domain_I_mass_before_val is not None:
                self.diagnostics.setdefault('domain_I_mass_before', []).append(domain_I_mass_before_val)
            if domain_I_mass_after_val is not None:
                self.diagnostics.setdefault('domain_I_mass_after', []).append(domain_I_mass_after_val)
            if domain_I_mass_rel_error_val is not None:
                self.diagnostics.setdefault('domain_I_mass_rel_error', []).append(domain_I_mass_rel_error_val)
        
        elif self.storage_mode == 'disk':
            if len(self.steps) == 1:
                meta_path = os.path.join(self.snapshot_dir, 'meta.json')
                if not os.path.exists(meta_path):
                    with open(meta_path, 'w', encoding='utf-8') as f:
                        json.dump(self.meta, f, indent=2)
            # Disk mode: stream to file immediately (no RAM accumulation)
            filename = f"{self.snapshot_dir}/snap_{step:06d}.npz"
            np.savez(filename,
                     C=C_np, sqrt_g=sqrt_g_np, spark=spark_bool, spark_soft=spark_soft_np,
                     step=np.int64(step) if hasattr(np, 'int64') else int(step),
                     dt=float(dt_val) if dt_val is not None else 0.0,
                     mass=float(mass_val) if mass_val is not None else 0.0,
                     I_mass=float(I_mass_val) if I_mass_val is not None else 0.0,
                     n_active=int(n_active_val) if n_active_val is not None else 0,
                     spark_score_mean=float(spark_score_mean_val) if spark_score_mean_val is not None else 0.0,
                     spark_score_max=float(spark_score_max_val) if spark_score_max_val is not None else 0.0,
                     collapse_score_mean=float(collapse_score_mean_val) if collapse_score_mean_val is not None else 0.0,
                     collapse_score_max=float(collapse_score_max_val) if collapse_score_max_val is not None else 0.0,
                     closure_birth_score=float(closure_birth_score_val) if closure_birth_score_val is not None else 0.0,
                     closure_sparks_factor=float(closure_sparks_factor_val) if closure_sparks_factor_val is not None else 0.0,
                     closure_mass_factor=float(closure_mass_factor_val) if closure_mass_factor_val is not None else 0.0,
                     closure_slots_factor=float(closure_slots_factor_val) if closure_slots_factor_val is not None else 0.0,
                     closure_interval_factor=float(closure_interval_factor_val) if closure_interval_factor_val is not None else 0.0,
                     closure_births=float(closure_births_val) if closure_births_val is not None else 0.0,
                     nonlocal_term_mean=float(nonlocal_term_mean_val) if nonlocal_term_mean_val is not None else 0.0,
                     nonlocal_term_rms=float(nonlocal_term_rms_val) if nonlocal_term_rms_val is not None else 0.0,
                     operator_detK_mean=float(operator_detK_mean_val) if operator_detK_mean_val is not None else 0.0,
                     operator_detK_min=float(operator_detK_min_val) if operator_detK_min_val is not None else 0.0,
                     operator_condK_mean=float(operator_condK_mean_val) if operator_condK_mean_val is not None else 0.0,
                     operator_condK_max=float(operator_condK_max_val) if operator_condK_max_val is not None else 0.0,
                     operator_detg_mean=float(operator_detg_mean_val) if operator_detg_mean_val is not None else 0.0,
                     operator_detg_min=float(operator_detg_min_val) if operator_detg_min_val is not None else 0.0,
                     operator_g_drift_rms=float(operator_g_drift_rms_val) if operator_g_drift_rms_val is not None else 0.0,
                     operator_degeneracy_detK_frac=float(operator_degeneracy_detK_frac_val) if operator_degeneracy_detK_frac_val is not None else 0.0,
                     operator_degeneracy_condK_frac=float(operator_degeneracy_condK_frac_val) if operator_degeneracy_condK_frac_val is not None else 0.0,
                     operator_degeneracy_detg_frac=float(operator_degeneracy_detg_frac_val) if operator_degeneracy_detg_frac_val is not None else 0.0,
                     domain_applied=float(domain_applied_val) if domain_applied_val is not None else 0.0,
                     domain_scale=float(domain_scale_val) if domain_scale_val is not None else 1.0,
                     domain_pressure=float(domain_pressure_val) if domain_pressure_val is not None else 0.0,
                     domain_mass_before=float(domain_mass_before_val) if domain_mass_before_val is not None else 0.0,
                     domain_mass_after=float(domain_mass_after_val) if domain_mass_after_val is not None else 0.0,
                     domain_mass_rel_error=float(domain_mass_rel_error_val) if domain_mass_rel_error_val is not None else 0.0,
                     domain_mass_target_rel_error=float(domain_mass_target_rel_error_val) if domain_mass_target_rel_error_val is not None else 0.0,
                     domain_I_mass_before=float(domain_I_mass_before_val) if domain_I_mass_before_val is not None else 0.0,
                     domain_I_mass_after=float(domain_I_mass_after_val) if domain_I_mass_after_val is not None else 0.0,
                     domain_I_mass_rel_error=float(domain_I_mass_rel_error_val) if domain_I_mass_rel_error_val is not None else 0.0)
    
    def get_all(self):
        """Load all snapshots (for disk mode: loads into memory at end)."""
        
        if self.storage_mode == 'memory':
            return {
                'steps': self.steps,
                'C': self.C_snapshots,
                'sqrt_g': self.sqrt_g_snapshots,
                'spark': self.spark_snapshots,
                'spark_soft': self.spark_soft_snapshots,
                'diagnostics': self.diagnostics,
                'meta': self.meta
            }

        elif self.storage_mode == 'disk':
            # Load all .npz files and consolidate (WARNING: loads into RAM)
            files = sorted(f for f in os.listdir(self.snapshot_dir) if f.endswith('.npz'))

            steps, C_list, sqrt_g_list, spark_list, spark_soft_list = [], [], [], [], []
            diagnostics = {
                'dt': [],
                'mass': [],
                'I_mass': [],
                'ids': [],
                'spark_score_mean': [],
                'spark_score_max': [],
                'collapse_score_mean': [],
                'collapse_score_max': [],
                'closure_birth_score': [],
                'closure_sparks_factor': [],
                'closure_mass_factor': [],
                'closure_slots_factor': [],
                'closure_interval_factor': [],
                'closure_births': [],
                'nonlocal_term_mean': [],
                'nonlocal_term_rms': [],
                'operator_detK_mean': [],
                'operator_detK_min': [],
                'operator_condK_mean': [],
                'operator_condK_max': [],
                'operator_detg_mean': [],
                'operator_detg_min': [],
                'operator_g_drift_rms': [],
                'operator_degeneracy_detK_frac': [],
                'operator_degeneracy_condK_frac': [],
                'operator_degeneracy_detg_frac': [],
                'domain_applied': [],
                'domain_scale': [],
                'domain_pressure': [],
                'domain_mass_before': [],
                'domain_mass_after': [],
                'domain_mass_rel_error': [],
                'domain_mass_target_rel_error': [],
                'domain_I_mass_before': [],
                'domain_I_mass_after': [],
                'domain_I_mass_rel_error': [],
            }
            
            for f in files:
                data = np.load(f"{self.snapshot_dir}/{f}")
                steps.append(int(data['step']))
                C_list.append(data['C'])
                sqrt_g_list.append(data['sqrt_g'])
                spark_list.append(data['spark'].astype(bool))
                if 'spark_soft' in data:
                    spark_soft_list.append(data['spark_soft'].astype(np.float32, copy=False))
                else:
                    spark_soft_list.append(data['spark'].astype(np.float32, copy=False))
                diagnostics['dt'].append(float(data['dt']))
                diagnostics['mass'].append(float(data['mass']))
                diagnostics['I_mass'].append(float(data['I_mass']))
                diagnostics['ids'].append(int(data['n_active']))
                diagnostics['spark_score_mean'].append(float(data['spark_score_mean']) if 'spark_score_mean' in data else 0.0)
                diagnostics['spark_score_max'].append(float(data['spark_score_max']) if 'spark_score_max' in data else 0.0)
                diagnostics['collapse_score_mean'].append(float(data['collapse_score_mean']) if 'collapse_score_mean' in data else 0.0)
                diagnostics['collapse_score_max'].append(float(data['collapse_score_max']) if 'collapse_score_max' in data else 0.0)
                diagnostics['closure_birth_score'].append(float(data['closure_birth_score']) if 'closure_birth_score' in data else 0.0)
                diagnostics['closure_sparks_factor'].append(float(data['closure_sparks_factor']) if 'closure_sparks_factor' in data else 0.0)
                diagnostics['closure_mass_factor'].append(float(data['closure_mass_factor']) if 'closure_mass_factor' in data else 0.0)
                diagnostics['closure_slots_factor'].append(float(data['closure_slots_factor']) if 'closure_slots_factor' in data else 0.0)
                diagnostics['closure_interval_factor'].append(float(data['closure_interval_factor']) if 'closure_interval_factor' in data else 0.0)
                diagnostics['closure_births'].append(float(data['closure_births']) if 'closure_births' in data else 0.0)
                diagnostics['nonlocal_term_mean'].append(float(data['nonlocal_term_mean']) if 'nonlocal_term_mean' in data else 0.0)
                diagnostics['nonlocal_term_rms'].append(float(data['nonlocal_term_rms']) if 'nonlocal_term_rms' in data else 0.0)
                diagnostics['operator_detK_mean'].append(float(data['operator_detK_mean']) if 'operator_detK_mean' in data else 0.0)
                diagnostics['operator_detK_min'].append(float(data['operator_detK_min']) if 'operator_detK_min' in data else 0.0)
                diagnostics['operator_condK_mean'].append(float(data['operator_condK_mean']) if 'operator_condK_mean' in data else 0.0)
                diagnostics['operator_condK_max'].append(float(data['operator_condK_max']) if 'operator_condK_max' in data else 0.0)
                diagnostics['operator_detg_mean'].append(float(data['operator_detg_mean']) if 'operator_detg_mean' in data else 0.0)
                diagnostics['operator_detg_min'].append(float(data['operator_detg_min']) if 'operator_detg_min' in data else 0.0)
                diagnostics['operator_g_drift_rms'].append(float(data['operator_g_drift_rms']) if 'operator_g_drift_rms' in data else 0.0)
                diagnostics['operator_degeneracy_detK_frac'].append(float(data['operator_degeneracy_detK_frac']) if 'operator_degeneracy_detK_frac' in data else 0.0)
                diagnostics['operator_degeneracy_condK_frac'].append(float(data['operator_degeneracy_condK_frac']) if 'operator_degeneracy_condK_frac' in data else 0.0)
                diagnostics['operator_degeneracy_detg_frac'].append(float(data['operator_degeneracy_detg_frac']) if 'operator_degeneracy_detg_frac' in data else 0.0)
                diagnostics['domain_applied'].append(float(data['domain_applied']) if 'domain_applied' in data else 0.0)
                diagnostics['domain_scale'].append(float(data['domain_scale']) if 'domain_scale' in data else 1.0)
                diagnostics['domain_pressure'].append(float(data['domain_pressure']) if 'domain_pressure' in data else 0.0)
                diagnostics['domain_mass_before'].append(float(data['domain_mass_before']) if 'domain_mass_before' in data else 0.0)
                diagnostics['domain_mass_after'].append(float(data['domain_mass_after']) if 'domain_mass_after' in data else 0.0)
                diagnostics['domain_mass_rel_error'].append(float(data['domain_mass_rel_error']) if 'domain_mass_rel_error' in data else 0.0)
                diagnostics['domain_mass_target_rel_error'].append(float(data['domain_mass_target_rel_error']) if 'domain_mass_target_rel_error' in data else 0.0)
                diagnostics['domain_I_mass_before'].append(float(data['domain_I_mass_before']) if 'domain_I_mass_before' in data else 0.0)
                diagnostics['domain_I_mass_after'].append(float(data['domain_I_mass_after']) if 'domain_I_mass_after' in data else 0.0)
                diagnostics['domain_I_mass_rel_error'].append(float(data['domain_I_mass_rel_error']) if 'domain_I_mass_rel_error' in data else 0.0)
            
            meta_path = os.path.join(self.snapshot_dir, 'meta.json')
            meta = None
            if os.path.exists(meta_path):
                with open(meta_path, 'r', encoding='utf-8') as f:
                    meta = json.load(f)

            return {
                'steps': steps,
                'C': C_list,
                'sqrt_g': sqrt_g_list,
                'spark': spark_list,
                'spark_soft': spark_soft_list,
                'diagnostics': diagnostics,
                'meta': meta
            }

    def update_meta(self, **updates):
        self.meta.update(updates)
        if self.storage_mode == 'disk':
            meta_path = os.path.join(self.snapshot_dir, 'meta.json')
            if os.path.exists(meta_path):
                with open(meta_path, 'w', encoding='utf-8') as f:
                    json.dump(self.meta, f, indent=2)
    
    def cleanup(self):
        """Clean up disk files after animation creation."""
        import shutil
        if self.storage_mode == 'disk' and os.path.exists(self.snapshot_dir):
            shutil.rmtree(self.snapshot_dir)
            print(f"[CLEANUP] Removed snapshot directory: {self.snapshot_dir}")
    
    def has_data(self):
        """Check if any snapshots have been stored."""
        return len(self.steps) > 0

# ============================================================
# OFFLINE ANIMATION FROM SNAPSHOTS
# ============================================================
def _robust_range_from_arrays(arrays, *, q_low=0.01, q_high=0.99):
    lows = []
    highs = []
    finite_blocks = []
    for arr in arrays:
        a = np.asarray(arr, dtype=np.float32)
        if a.size == 0:
            continue
        a = a[np.isfinite(a)]
        if a.size == 0:
            continue
        lows.append(float(np.quantile(a, q_low)))
        highs.append(float(np.quantile(a, q_high)))
        finite_blocks.append(np.ravel(a))
    if not lows or not highs:
        return 0.0, 1.0
    vmin = min(lows)
    vmax = max(highs)
    if not np.isfinite(vmin) or not np.isfinite(vmax) or not (vmax > vmin):
        if not finite_blocks:
            return 0.0, 1.0
        flat = np.concatenate(finite_blocks, axis=0)
        if flat.size == 0:
            return 0.0, 1.0
        vmin = float(np.min(flat))
        vmax = float(np.max(flat))
        if not np.isfinite(vmin) or not np.isfinite(vmax):
            return 0.0, 1.0
        if not (vmax > vmin):
            pad = max(1e-6, abs(vmin) * 1e-6)
            vmin -= pad
            vmax += pad
    return vmin, vmax


def _robust_range_from_array(arr, *, q_low=0.01, q_high=0.99):
    return _robust_range_from_arrays([arr], q_low=q_low, q_high=q_high)


def _set_line_ylim(ax, values, *, clamp_nonnegative=False, pad_frac=0.05):
    vals = np.asarray(values, dtype=np.float64)
    if vals.size == 0:
        return
    vals = vals[np.isfinite(vals)]
    if vals.size == 0:
        return
    ymin = float(np.min(vals))
    ymax = float(np.max(vals))
    if clamp_nonnegative:
        ymin = max(0.0, ymin)
    if ymax <= ymin:
        pad = max(1e-6, abs(ymax) * 0.05 + 1e-6)
        y0, y1 = ymin - pad, ymax + pad
    else:
        pad = max(1e-9, pad_frac * (ymax - ymin))
        y0, y1 = ymin - pad, ymax + pad
    if clamp_nonnegative:
        y0 = max(0.0, y0)
    if not np.isfinite(y0) or not np.isfinite(y1) or not (y1 > y0):
        return
    ax.set_ylim(y0, y1)


def _spark_display_field(spark_field: np.ndarray) -> np.ndarray:
    """Thicken sparse spark activations for human-visible video diagnostics."""
    s = np.asarray(spark_field, dtype=np.float32)
    np.clip(s, 0.0, 1.0, out=s)
    # 8-neighborhood max-dilation by one pixel.
    s_vis = s.copy()
    for ax0 in (-1, 0, 1):
        for ax1 in (-1, 0, 1):
            if ax0 == 0 and ax1 == 0:
                continue
            s_vis = np.maximum(s_vis, np.roll(np.roll(s, ax0, axis=0), ax1, axis=1))
    return s_vis


def create_animation_from_snapshots(snapshot_data):
    """Create full animation including diagnostic plots from saved data."""
    steps = snapshot_data.get('steps', [])
    C_snaps = snapshot_data.get('C', [])
    sqrt_g_snaps = snapshot_data.get('sqrt_g', [])
    spark_snaps = snapshot_data.get('spark', [])
    spark_soft_snaps = snapshot_data.get('spark_soft', None)
    diag = snapshot_data.get('diagnostics', {})

    n_frames = len(C_snaps)
    if n_frames == 0:
        print("[WARNING] No snapshots available for animation.")
        return None

    fig = plt.figure(figsize=(13, 7))
    gs = fig.add_gridspec(2, 3, height_ratios=[6, 1])

    # Main visualizations
    axC = fig.add_subplot(gs[0, 0])
    c_low, c_high = _robust_range_from_arrays(C_snaps, q_low=0.005, q_high=0.995)
    c_low = min(float(C_min), c_low)
    imC = axC.imshow(C_snaps[0].T, origin='lower', cmap='viridis',
                     vmin=c_low, vmax=c_high)
    axC.set_title("Coherence C")

    axG = fig.add_subplot(gs[0, 1])
    sg_min, sg_max = _robust_range_from_arrays(sqrt_g_snaps)
    imG = axG.imshow(sqrt_g_snaps[0].T, origin='lower', cmap='magma',
                     vmin=sg_min, vmax=sg_max)
    axG.set_title("Geometry √|g|")

    axS = fig.add_subplot(gs[0, 2])
    spark0 = spark_soft_snaps[0] if (spark_soft_snaps is not None and len(spark_soft_snaps) > 0) else spark_snaps[0].astype(np.float32)
    imS = axS.imshow(_spark_display_field(spark0).T, origin='lower', cmap='inferno',
                     vmin=0.0, vmax=1.0)
    axS.set_title("Sparks")

    # Diagnostic plots
    ax_dt = fig.add_subplot(gs[1, 0])
    line_dt, = ax_dt.plot([], [])
    ax_dt.set_ylabel("dt")

    ax_mass = fig.add_subplot(gs[1, 1])
    line_mass, = ax_mass.plot([], [], label='C mass')
    if diag.get('I_mass'):
        line_Imass, = ax_mass.plot([], [], label='I mass', color='orange')
    else:
        line_Imass = None
    ax_mass.legend()
    ax_mass.set_ylabel("mass")

    ax_ids = fig.add_subplot(gs[1, 2])
    line_ids, = ax_ids.plot([], [])
    ax_ids.set_ylabel("# identities")

    title = fig.suptitle("")

    def animate(i):
        imC.set_data(C_snaps[i].T)
        imG.set_data(sqrt_g_snaps[i].T)
        s_frame = spark_soft_snaps[i] if (spark_soft_snaps is not None and i < len(spark_soft_snaps)) else spark_snaps[i].astype(np.float32)
        imS.set_data(_spark_display_field(s_frame).T)

        title.set_text(f"step={steps[i] if i < len(steps) else i}")

        n = i + 1
        line_dt.set_data(range(n), diag.get('dt', [])[:n])
        ax_dt.set_xlim(0, max(10, n))
        _set_line_ylim(ax_dt, diag.get('dt', [])[:n], clamp_nonnegative=True)

        line_mass.set_data(range(n), diag.get('mass', [])[:n])
        if line_Imass is not None:
            line_Imass.set_data(range(n), diag.get('I_mass', [])[:n])
        ax_mass.set_xlim(0, max(10, n))
        if line_Imass is not None:
            _set_line_ylim(
                ax_mass,
                list(diag.get('mass', [])[:n]) + list(diag.get('I_mass', [])[:n]),
                clamp_nonnegative=True,
            )
        else:
            _set_line_ylim(ax_mass, diag.get('mass', [])[:n], clamp_nonnegative=True)

        line_ids.set_data(range(n), diag.get('ids', [])[:n])
        ax_ids.set_xlim(0, max(10, n))
        ids_vals = diag.get('ids', [])[:n]
        if ids_vals:
            ax_ids.set_ylim(0.0, max(1.0, float(max(ids_vals)) + 1.0))

        artists = [imC, imG, imS, title, line_dt, line_mass, line_ids]
        if line_Imass is not None:
            artists.append(line_Imass)
        return artists

    anim = FuncAnimation(fig, animate, frames=n_frames, interval=ARGS.animate_interval, blit=False)
    plt.tight_layout()

    _save_animation_atomic(anim, fps=ARGS.fps)

    plt.close(fig)
    return anim

def create_animation_streaming(snapshot_dir, fps=10, interval=100, two_pass=True):
    """Stream snapshots from disk without loading all into RAM."""
    files = sorted(f for f in os.listdir(snapshot_dir) if f.endswith('.npz'))
    if not files:
        print("[WARNING] No snapshots found for streaming animation.")
        return None

    # Optional two-pass for global sqrt_g range
    if two_pass:
        c_lows, c_highs = [], []
        sg_lows, sg_highs = [], []
        for f in files:
            data = np.load(os.path.join(snapshot_dir, f), mmap_mode='r')
            c = data['C']
            sg = data['sqrt_g']
            c_lows.append(float(np.quantile(c, 0.005)))
            c_highs.append(float(np.quantile(c, 0.995)))
            sg_lows.append(float(np.quantile(sg, 0.01)))
            sg_highs.append(float(np.quantile(sg, 0.99)))
        c_min = min(c_lows) if c_lows else None
        c_max = max(c_highs) if c_highs else None
        sg_min = min(sg_lows) if sg_lows else None
        sg_max = max(sg_highs) if sg_highs else None
    else:
        c_min = c_max = None
        sg_min = sg_max = None

    # Load first frame for initialization
    first = np.load(os.path.join(snapshot_dir, files[0]), mmap_mode='r')
    C0 = first['C']
    sqrt_g0 = first['sqrt_g']
    spark0 = first['spark'].astype(bool)
    spark_soft0 = first['spark_soft'] if 'spark_soft' in first else spark0.astype(np.float32)

    if c_min is None or c_max is None:
        c_min, c_max = _robust_range_from_arrays([C0], q_low=0.005, q_high=0.995)
    c_min = min(float(C_min), c_min)
    if sg_min is None or sg_max is None:
        sg_min, sg_max = _robust_range_from_arrays([sqrt_g0])

    fig = plt.figure(figsize=(13, 7))
    gs = fig.add_gridspec(2, 3, height_ratios=[6, 1])

    axC = fig.add_subplot(gs[0, 0])
    imC = axC.imshow(C0.T, origin='lower', cmap='viridis', vmin=c_min, vmax=c_max)
    axC.set_title("Coherence C")

    axG = fig.add_subplot(gs[0, 1])
    imG = axG.imshow(sqrt_g0.T, origin='lower', cmap='magma', vmin=sg_min, vmax=sg_max)
    axG.set_title("Geometry √|g|")

    axS = fig.add_subplot(gs[0, 2])
    imS = axS.imshow(_spark_display_field(spark_soft0).T, origin='lower', cmap='inferno', vmin=0.0, vmax=1.0)
    axS.set_title("Sparks")

    ax_dt = fig.add_subplot(gs[1, 0])
    line_dt, = ax_dt.plot([], [])
    ax_dt.set_ylabel("dt")

    ax_mass = fig.add_subplot(gs[1, 1])
    line_mass, = ax_mass.plot([], [], label='C mass')
    line_Imass, = ax_mass.plot([], [], label='I mass', color='orange')
    ax_mass.legend()
    ax_mass.set_ylabel("mass")

    ax_ids = fig.add_subplot(gs[1, 2])
    line_ids, = ax_ids.plot([], [])
    ax_ids.set_ylabel("# identities")

    title = fig.suptitle("")

    dt_vals, mass_vals, I_mass_vals, ids_vals, steps = [], [], [], [], []
    spark_score_mean_vals, spark_score_max_vals = [], []
    collapse_score_mean_vals, collapse_score_max_vals = [], []

    def animate(i):
        path = os.path.join(snapshot_dir, files[i])
        data = np.load(path, mmap_mode='r')

        C = data['C']
        sqrt_g = data['sqrt_g']
        spark = data['spark'].astype(bool)
        spark_soft = data['spark_soft'] if 'spark_soft' in data else spark.astype(np.float32)

        imC.set_data(C.T)
        imG.set_data(sqrt_g.T)
        imS.set_data(_spark_display_field(spark_soft).T)
        if not two_pass:
            c_frame_min, c_frame_max = _robust_range_from_array(C, q_low=0.005, q_high=0.995)
            c_frame_min = min(float(C_min), c_frame_min)
            imC.set_clim(c_frame_min, c_frame_max)
            sg_frame_min, sg_frame_max = _robust_range_from_array(sqrt_g, q_low=0.01, q_high=0.99)
            imG.set_clim(sg_frame_min, sg_frame_max)

        step = int(data['step'])
        title.set_text(f"step={step}")

        steps.append(step)
        dt_vals.append(float(data['dt']))
        mass_vals.append(float(data['mass']))
        I_mass_vals.append(float(data['I_mass']))
        ids_vals.append(int(data['n_active']))
        spark_score_mean_vals.append(float(data['spark_score_mean']) if 'spark_score_mean' in data else 0.0)
        spark_score_max_vals.append(float(data['spark_score_max']) if 'spark_score_max' in data else 0.0)
        collapse_score_mean_vals.append(float(data['collapse_score_mean']) if 'collapse_score_mean' in data else 0.0)
        collapse_score_max_vals.append(float(data['collapse_score_max']) if 'collapse_score_max' in data else 0.0)

        n = len(steps)
        line_dt.set_data(range(n), dt_vals)
        ax_dt.set_xlim(0, max(10, n))
        _set_line_ylim(ax_dt, dt_vals, clamp_nonnegative=True)

        line_mass.set_data(range(n), mass_vals)
        line_Imass.set_data(range(n), I_mass_vals)
        ax_mass.set_xlim(0, max(10, n))
        _set_line_ylim(ax_mass, mass_vals + I_mass_vals, clamp_nonnegative=True)

        line_ids.set_data(range(n), ids_vals)
        ax_ids.set_xlim(0, max(10, n))
        if ids_vals:
            ax_ids.set_ylim(0.0, max(1.0, float(max(ids_vals)) + 1.0))

        return [imC, imG, imS, title, line_dt, line_mass, line_Imass, line_ids]

    anim = FuncAnimation(fig, animate, frames=len(files), interval=interval, blit=False)

    _save_animation_atomic(anim, fps=fps)

    plt.close(fig)
    return anim

# ============================================================
# VISUALISATION - only build if not headless
# ============================================================
fig = None
imC = imG = imS = quiv = None
line_dt = line_mass = line_Imass = line_ids = title = None
ax_dt = ax_mass = ax_ids = None
viewer = None

if not HEADLESS_MODE:
    if USE_VISPY:
        viewer = RCVispyViewer(Nx, Ny, C_min, C_display_max, title="RC-PDE v19 CUDA")
    else:
        fig = plt.figure(figsize=(13,7))
        gs = fig.add_gridspec(2, 3, height_ratios=[6,1])

        axC = fig.add_subplot(gs[0,0])
        imC = axC.imshow(C.cpu().detach().T.numpy(), origin='lower', cmap='viridis',
                         vmin=C_min, vmax=C_display_max)
        axC.set_title("Coherence C")

        axG = fig.add_subplot(gs[0,1])
        imG = axG.imshow(sqrt_g0.cpu().detach().T.numpy(), origin='lower', cmap='magma')
        axG.set_title("Geometry √|g|")

        axS = fig.add_subplot(gs[0,2])
        imS = axS.imshow(torch.zeros_like(C).cpu().T.numpy(), origin='lower', cmap='inferno', vmin=0, vmax=1)
        axS.set_title("Sparks")

        # Quiver plot for velocity field
        step_skip = 8
        Xq, Yq = np.meshgrid(np.arange(0, Nx, step_skip), np.arange(0, Ny, step_skip), indexing='ij')
        quiv = axC.quiver(
            Xq, Yq,
            np.zeros_like(Xq, dtype=float),
            np.zeros_like(Xq, dtype=float),
            angles='xy',
            scale_units='xy',
            scale=1.0,
            width=0.002
        )

        ax_dt = fig.add_subplot(gs[1,0])
        line_dt, = ax_dt.plot([],[])
        ax_dt.set_ylabel("dt")

        ax_mass = fig.add_subplot(gs[1,1])
        line_mass, = ax_mass.plot([],[])
        line_Imass, = ax_mass.plot([],[])
        ax_mass.set_ylabel("mass (C, I_tot)")

        ax_ids = fig.add_subplot(gs[1,2])
        line_ids, = ax_ids.plot([],[])
        ax_ids.set_ylabel("# identities")

        # Title for animation display
        title = fig.suptitle("")
else:
    # Initialize snapshot manager for headless mode
    snap_mgr = SnapshotManager(storage_mode=STORAGE_MODE, snapshot_dir=SNAPSHOT_DIR)

# History for diagnostics (collected on sampled frames)
dt_hist = []
mass_hist = []
ids_hist = []
I_mass_hist = []
closure_birth_score_hist = []
closure_sparks_factor_hist = []
closure_mass_factor_hist = []
closure_slots_factor_hist = []
closure_interval_factor_hist = []
closure_births_hist = []
homeostat_enabled_hist = []
homeostat_action_hist = []
homeostat_error_hist = []
homeostat_scale_policy_hist = []
homeostat_scale_used_hist = []
homeostat_scale_ratio_hist = []
homeostat_cap_used_hist = []
homeostat_saturation_hist = []
homeostat_cap_hit_hist = []
homeostat_sat_severity_hist = []
domain_scale_cap_severity_hist = []
homeostat_outside_domain_l1_hist = []
homeostat_measure_hist = []
homeostat_setpoint_hist = []
spark_proxy_direct_force_l1_hist = []
spark_proxy_direct_force_abs_max_hist = []
spark_proxy_pixels_hist = []
spark_proxy_score_mean_hist = []
spark_proxy_score_max_hist = []
spark_proxy_active_step_hist = []
spark_proxy_interface_concentration_hist = []
n_active_step_hist = []
I_mass_step_hist = []
I_cont_mass_step_hist = []
closure_births_step_hist = []
closure_prunes_step_hist = []
coherence_conservation_error_hist = []
coherence_projection_applied_step_hist = []
identity_proxy_band_ratio_hist = []
v_guard_radius_hist = []
v_guard_nonfinite_input_frac_hist = []
v_guard_floor_active_hist = []
v_guard_scale_mean_hist = []
v_guard_scale_p95_hist = []
v_guard_severity_mean_hist = []
v_guard_severity_p95_hist = []
j_guard_scale_mean_hist = []
j_guard_scale_p95_hist = []
j_guard_severity_mean_hist = []
j_guard_severity_p95_hist = []
dt_adv_fallback_used_hist = []
c_emergency_fallback_frac_hist = []
c_emergency_fallback_severity_hist = []
metric_reg_severity_mean_step_hist = []
metric_reg_severity_p95_step_hist = []
metric_reg_fallback_frac_step_hist = []
k_reg_severity_mean_step_hist = []
k_reg_severity_p95_step_hist = []
eig_shift_rel_mean_step_hist = []
eig_shift_rel_max_step_hist = []
i_cap_severity_hist = []
i_birth_gate_pressure_hist = []
fallback_triggered_step_hist = []
c_primary_upper_clip_applied_hist = []
normal_form_witness_sampled_step_hist = []
normal_form_authoritative_candidate_count_step_hist = []
normal_form_comparison_candidate_count_step_hist = []
normal_form_authoritative_fit_ok_step_hist = []
normal_form_comparison_fit_ok_step_hist = []
normal_form_mu_sign_mismatch_step_hist = []
normal_form_best_candidate_distance_step_hist = []
normal_form_sigma080_candidate_present_step_hist = []
normal_form_sigma080_fit_ok_step_hist = []
normal_form_sigma080_mu_positive_step_hist = []
appendix_c_event_sampled_step_hist = []
appendix_c_event_candidate_step_hist = []
appendix_c_event_positive_step_hist = []
appendix_c_event_emit_only_action_step_hist = []
appendix_c_event_status_step_hist = []
appendix_c_event_reason_step_hist = []
appendix_c_action_candidate_step_hist = []
appendix_c_action_positive_step_hist = []
appendix_c_action_preview_action_step_hist = []
appendix_c_action_seedable_action_step_hist = []
appendix_c_action_status_step_hist = []
appendix_c_action_reason_step_hist = []
appendix_c_action_packet_admissible_step_hist = []
appendix_c_instrumentation_sampled_step_hist = []
appendix_c_instrumentation_dual_track_step_hist = []
appendix_c_instrumentation_divergence_reported_step_hist = []
appendix_c_instrumentation_acceptance_eligible_step_hist = []
appendix_c_instrumentation_authoritative_case_step_hist = []
appendix_c_instrumentation_probe_case_step_hist = []
appendix_c_instrumentation_status_step_hist = []
appendix_c_instrumentation_reason_step_hist = []
appendix_c_instrumentation_agreement_class_step_hist = []
appendix_c_instrumentation_validation_path_step_hist = []
appendix_c_instrumentation_route_status_step_hist = []
appendix_c_instrumentation_window_status_step_hist = []
appendix_c_instrumentation_topology_status_step_hist = []
appendix_c_instrumentation_blocked_status_step_hist = []
appendix_c_instrumentation_divergence_report_id_step_hist = []
appendix_c_split_candidate_step_hist = []
appendix_c_split_execution_eligible_step_hist = []
appendix_c_split_prepare_action_step_hist = []
appendix_c_split_execute_action_step_hist = []
appendix_c_split_status_step_hist = []
appendix_c_split_reason_step_hist = []
appendix_c_split_prepare_hash_step_hist = []
appendix_c_split_event_id_step_hist = []
appendix_c_split_fail_closed_step_hist = []
appendix_c_split_committed_support_budget_used_step_hist = []
appendix_c_split_committed_daughter_count_step_hist = []
appendix_c_split_cumulative_support_budget_used_step_hist = []
appendix_c_split_cumulative_daughter_count_step_hist = []
appendix_c_split_feedback_active_step_hist = []
appendix_c_split_feedback_fail_closed_step_hist = []
appendix_c_split_feedback_activation_step_step_hist = []
appendix_c_split_feedback_owner_mask_digest_step_hist = []
appendix_c_split_feedback_daughter_footprint_digest_step_hist = []
appendix_c_split_feedback_coefficient_map_digest_step_hist = []
appendix_c_split_feedback_core_coupling_applied_step_hist = []
appendix_c_split_feedback_core_coefficient_mean_step_hist = []
appendix_c_local_c_polarity_probe_applied_step_hist = []
appendix_c_local_c_polarity_probe_delta_l1_step_hist = []
appendix_c_local_c_polarity_probe_delta_abs_max_step_hist = []
appendix_c_local_c_polarity_probe_support_digest_step_hist = []

normal_form_sigma080_sampled_count = 0
normal_form_sigma080_candidate_present_count = 0
normal_form_sigma080_fit_ok_count = 0
normal_form_sigma080_mu_positive_count = 0

step_counter = 0
prev_mask_field_for_churn = None
domain_scale_prev_t = torch.tensor(1.0, device=device)
homeostat_runtime_state = {
    "target_init": None,
    "target_ema": None,
    "setpoint": None,
}
last_dt = 0.0
last_mass = float(target_mass0_value)
last_I_mass = 0.0
last_collapse_score_mean = 0.0
last_collapse_score_max = 0.0
last_event_state = {
    "spark_score_mean_t": torch.tensor(0.0, device=device),
    "spark_score_max_t": torch.tensor(0.0, device=device),
}
last_closure_state = {
    "birth_score_t": torch.tensor(0.0, device=device),
    "sparks_factor_t": torch.tensor(0.0, device=device),
    "mass_factor_t": torch.tensor(0.0, device=device),
    "slots_factor_t": torch.tensor(0.0, device=device),
    "interval_factor_t": torch.tensor(0.0, device=device),
    "n_new_t": torch.tensor(0.0, device=device),
}
last_operator_state = _zero_operator_state()
last_domain_state = _zero_domain_state()


def _empty_appendix_c_split_feedback_latched_state() -> dict[str, Any]:
    return {
        "scheduled": False,
        "active": False,
        "activation_step": None,
        "packet_id": "",
        "parent_identity_id": "",
        "daughter_identity_ids": [],
        "owner_mask_digest": "",
        "daughter_footprint_digest": "",
        "coefficient_map_digest": "",
        "parent_lifecycle_enum": APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE,
        "coefficient_map_tensor": None,
        "owner_weight_a_tensor": None,
        "owner_weight_b_tensor": None,
        "scalar_pair_detection": {},
        "scalar_pair_map_metadata": {},
        "local_c_polarity_probe_detection": {},
        "local_c_polarity_probe_metadata": {},
        "local_c_polarity_probe_delta_tensor": None,
        "last_reason": "uninitialized",
    }


appendix_c_split_feedback_latched_state = _empty_appendix_c_split_feedback_latched_state()


def _digest_unit_interval(seed: str, salt: str) -> float:
    text = f"{seed}|{salt}"
    h = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return float(int(h[:16], 16) / float(0xFFFFFFFFFFFFFFFF))


def _build_split_feedback_maps(
    *,
    seed_digest: str,
    shape: tuple[int, int],
    device_for_maps: torch.device,
) -> dict[str, torch.Tensor]:
    nx, ny = int(shape[0]), int(shape[1])
    grid_x = torch.arange(nx, device=device_for_maps, dtype=torch.float32).view(nx, 1)
    grid_y = torch.arange(ny, device=device_for_maps, dtype=torch.float32).view(1, ny)
    cx = 0.5 * float(nx - 1)
    cy = 0.5 * float(ny - 1)

    angle = 2.0 * math.pi * _digest_unit_interval(seed_digest, "theta")
    radius_scale = 0.08 + 0.10 * _digest_unit_interval(seed_digest, "radius")
    radius = radius_scale * float(min(nx, ny))
    sigma_scale = 0.06 + 0.08 * _digest_unit_interval(seed_digest, "sigma")
    sigma = max(1.5, sigma_scale * float(min(nx, ny)))
    beta = float(APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA)

    off_x = radius * math.cos(angle)
    off_y = radius * math.sin(angle)
    c1x, c1y = cx - off_x, cy - off_y
    c2x, c2y = cx + off_x, cy + off_y

    d1 = (grid_x - c1x) ** 2 + (grid_y - c1y) ** 2
    d2 = (grid_x - c2x) ** 2 + (grid_y - c2y) ** 2
    g1 = torch.exp(-0.5 * d1 / (sigma * sigma))
    g2 = torch.exp(-0.5 * d2 / (sigma * sigma))
    mix = g1 + g2 + eps
    w1 = g1 / mix
    w2 = g2 / mix

    # masked_flux_coefficients_v1:
    # attenuate overlap (neck) region while preserving bounded, positive coefficients.
    neck_overlap = torch.clamp(4.0 * w1 * w2, min=0.0, max=1.0)
    coeff = torch.clamp(1.0 - beta * neck_overlap, min=max(1e-6, 1.0 - beta), max=1.0)
    return {
        "owner_weight_a_tensor": w1.to(torch.float32),
        "owner_weight_b_tensor": w2.to(torch.float32),
        "coefficient_map_tensor": coeff.to(torch.float32),
    }


def _scalar_pair_feedback_surface(
    *,
    live_C: torch.Tensor | None,
    surface_name: str,
) -> torch.Tensor | None:
    if surface_name == "live_C":
        return live_C
    if surface_name == "checkpoint_C0":
        checkpoint = APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CHECKPOINT_C0_TENSOR
        return checkpoint if isinstance(checkpoint, torch.Tensor) else None
    return None


def _scalar_pair_component_neighbors() -> tuple[tuple[int, int], ...]:
    if APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_COMPONENT_CONNECTIVITY == "4":
        return ((1, 0), (-1, 0), (0, 1), (0, -1))
    return (
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1),
        (1, 1),
        (1, -1),
        (-1, 1),
        (-1, -1),
    )


def _empty_scalar_pair_detection_payload(reason: str) -> dict[str, Any]:
    return {
        "detected": False,
        "reason": str(reason),
        "source_surface": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE,
        "detector_policy_id": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_POLICY_ID,
        "detector_mode": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_MODE,
        "threshold_quantile": float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE),
        "threshold_value": None,
        "component_count": 0,
        "eligible_component_count": 0,
        "selected_pair": None,
    }


def _detect_scalar_pair_components(
    *,
    scalar_surface: torch.Tensor | None,
    source_surface: str,
) -> dict[str, Any]:
    if not isinstance(scalar_surface, torch.Tensor):
        return _empty_scalar_pair_detection_payload("scalar_pair_surface_unavailable")
    if scalar_surface.ndim != 2:
        return _empty_scalar_pair_detection_payload("scalar_pair_surface_not_2d")

    surface_t = scalar_surface.detach().to(dtype=torch.float32)
    finite_t = torch.isfinite(surface_t)
    finite_count = int(torch.sum(finite_t).item())
    if finite_count <= 0:
        return _empty_scalar_pair_detection_payload("scalar_pair_surface_no_finite_values")

    finite_values = surface_t[finite_t]
    c_min = float(torch.min(finite_values).item())
    c_max = float(torch.max(finite_values).item())
    if not (math.isfinite(c_min) and math.isfinite(c_max)) or (c_max - c_min) <= 1e-9:
        return _empty_scalar_pair_detection_payload("scalar_pair_surface_low_dynamic_range")

    threshold_q = float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE)
    threshold_t = torch.quantile(finite_values, threshold_q)
    threshold_value = float(threshold_t.item())
    high_mask_t = finite_t & (surface_t >= threshold_t)
    high_pixel_count = int(torch.sum(high_mask_t).item())
    if high_pixel_count <= 0:
        return _empty_scalar_pair_detection_payload("scalar_pair_high_c_mask_empty")

    mask_np = high_mask_t.detach().cpu().numpy().astype(bool, copy=False)
    surface_np = surface_t.detach().cpu().numpy().astype(np.float64, copy=False)
    nx, ny = mask_np.shape
    visited = np.zeros(mask_np.shape, dtype=bool)
    neighbors = _scalar_pair_component_neighbors()
    components: list[dict[str, Any]] = []

    starts = np.argwhere(mask_np)
    for sx_raw, sy_raw in starts:
        sx, sy = int(sx_raw), int(sy_raw)
        if visited[sx, sy] or not mask_np[sx, sy]:
            continue
        stack = [(sx, sy)]
        visited[sx, sy] = True
        pixels: list[tuple[int, int]] = []
        while stack:
            px, py = stack.pop()
            pixels.append((px, py))
            for dx_i, dy_i in neighbors:
                qx, qy = px + dx_i, py + dy_i
                if qx < 0 or qx >= nx or qy < 0 or qy >= ny:
                    continue
                if visited[qx, qy] or not mask_np[qx, qy]:
                    continue
                visited[qx, qy] = True
                stack.append((qx, qy))

        pixel_count = int(len(pixels))
        if pixel_count <= 0:
            continue
        coords = np.asarray(pixels, dtype=np.float64)
        values = surface_np[coords[:, 0].astype(np.int64), coords[:, 1].astype(np.int64)]
        weights = np.maximum(values - float(threshold_value), 0.0) + 1e-9
        weight_sum = float(np.sum(weights))
        if weight_sum <= 0.0 or not math.isfinite(weight_sum):
            weights = np.ones_like(values, dtype=np.float64)
            weight_sum = float(np.sum(weights))
        cx = float(np.sum(coords[:, 0] * weights) / weight_sum)
        cy = float(np.sum(coords[:, 1] * weights) / weight_sum)
        mass = float(np.sum(np.maximum(values, 0.0)))
        contrast_mass = float(np.sum(np.maximum(values - float(threshold_value), 0.0)))
        peak = float(np.max(values))
        equivalent_radius = float(math.sqrt(max(pixel_count, 1) / math.pi))
        components.append(
            {
                "component_id": int(len(components)),
                "pixel_count": pixel_count,
                "centroid_x": cx,
                "centroid_y": cy,
                "mass": mass,
                "contrast_mass": contrast_mass,
                "peak": peak,
                "equivalent_radius_px": equivalent_radius,
            }
        )

    components.sort(
        key=lambda item: (
            float(item.get("contrast_mass") or 0.0),
            float(item.get("mass") or 0.0),
            int(item.get("pixel_count") or 0),
        ),
        reverse=True,
    )
    for idx, component in enumerate(components):
        component["component_rank"] = int(idx)

    eligible = [
        item
        for item in components
        if int(item.get("pixel_count") or 0)
        >= int(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_COMPONENT_PIXELS)
    ]
    eligible = eligible[: int(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_COMPONENTS_CONSIDERED)]

    best_pair: dict[str, Any] | None = None
    best_score = -1.0
    for idx_a, comp_a in enumerate(eligible):
        for comp_b in eligible[idx_a + 1 :]:
            dx_c = float(comp_a["centroid_x"]) - float(comp_b["centroid_x"])
            dy_c = float(comp_a["centroid_y"]) - float(comp_b["centroid_y"])
            separation = float(math.sqrt(dx_c * dx_c + dy_c * dy_c))
            if separation < float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MIN_CENTROID_SEPARATION_PX):
                continue
            if separation > float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAX_CENTROID_SEPARATION_PX):
                continue
            mass_a = float(comp_a.get("contrast_mass") or comp_a.get("mass") or 0.0)
            mass_b = float(comp_b.get("contrast_mass") or comp_b.get("mass") or 0.0)
            balance = min(mass_a, mass_b) / (max(mass_a, mass_b) + 1e-9)
            score = (mass_a + mass_b) * (0.5 + 0.5 * balance)
            if score > best_score:
                best_score = float(score)
                best_pair = {
                    "component_a": dict(comp_a),
                    "component_b": dict(comp_b),
                    "separation_px": separation,
                    "balance": float(balance),
                    "score": float(score),
                }

    reason = "scalar_pair_detected" if best_pair is not None else "scalar_pair_no_eligible_pair"
    return {
        "detected": best_pair is not None,
        "reason": reason,
        "source_surface": str(source_surface),
        "detector_policy_id": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_POLICY_ID,
        "detector_mode": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_DETECTOR_MODE,
        "threshold_quantile": threshold_q,
        "threshold_value": threshold_value,
        "high_pixel_count": high_pixel_count,
        "component_count": int(len(components)),
        "eligible_component_count": int(len(eligible)),
        "selected_pair": best_pair,
        "components_considered": [dict(item) for item in eligible],
    }


def _split_local_two_center_primary_targets(
    primary_targets: list[Any] | None,
) -> list[tuple[float, float]] | None:
    if not isinstance(primary_targets, list) or len(primary_targets) < 2:
        return None
    parsed: list[tuple[float, float]] = []
    for raw in primary_targets[:2]:
        if isinstance(raw, dict):
            x_raw = raw.get("x", raw.get("centroid_x"))
            y_raw = raw.get("y", raw.get("centroid_y"))
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            x_raw = raw[0]
            y_raw = raw[1]
        else:
            return None
        try:
            x = float(x_raw)
            y = float(y_raw)
        except (TypeError, ValueError):
            return None
        if not (math.isfinite(x) and math.isfinite(y)):
            return None
        parsed.append((x, y))
    return parsed


def _build_scalar_pair_feedback_maps(
    *,
    scalar_pair_detection: dict[str, Any],
    shape: tuple[int, int],
    device_for_maps: torch.device,
    primary_targets: list[Any] | None = None,
) -> dict[str, torch.Tensor | dict[str, Any]]:
    selected_pair = scalar_pair_detection.get("selected_pair")
    if not isinstance(selected_pair, dict):
        raise ValueError("scalar_pair_feedback_v1 requires a detected selected_pair.")
    comp_a = selected_pair.get("component_a")
    comp_b = selected_pair.get("component_b")
    if not isinstance(comp_a, dict) or not isinstance(comp_b, dict):
        raise ValueError("scalar_pair_feedback_v1 selected_pair components are missing.")

    nx, ny = int(shape[0]), int(shape[1])
    grid_x = torch.arange(nx, device=device_for_maps, dtype=torch.float32).view(nx, 1)
    grid_y = torch.arange(ny, device=device_for_maps, dtype=torch.float32).view(1, ny)
    ax = float(comp_a.get("centroid_x") or 0.0)
    ay = float(comp_a.get("centroid_y") or 0.0)
    bx = float(comp_b.get("centroid_x") or 0.0)
    by = float(comp_b.get("centroid_y") or 0.0)
    radius_a = float(comp_a.get("equivalent_radius_px") or 1.0)
    radius_b = float(comp_b.get("equivalent_radius_px") or 1.0)
    target_action = str(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION)
    metadata: dict[str, Any] = {
        "map_mode": APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR,
        "target_action": target_action,
        "carrier_pair_centroid_a_xy": [float(ax), float(ay)],
        "carrier_pair_centroid_b_xy": [float(bx), float(by)],
    }

    split_local_two_center_actions = {
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER,
    }
    if target_action in split_local_two_center_actions:
        parsed_targets = _split_local_two_center_primary_targets(primary_targets)
        if parsed_targets is None:
            raise ValueError("scalar_pair_feedback_v1 split-local two-center map requires two primary targets.")
        axis_source = str(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_AXIS_SOURCE)
        if axis_source in {"split_primary_axis", "split_primary_axis_perpendicular"}:
            dx_axis = float(parsed_targets[1][0]) - float(parsed_targets[0][0])
            dy_axis = float(parsed_targets[1][1]) - float(parsed_targets[0][1])
            if axis_source == "split_primary_axis_perpendicular":
                dx_axis, dy_axis = -dy_axis, dx_axis
        else:
            dx_axis = float(bx - ax)
            dy_axis = float(by - ay)
        axis_norm = float(math.sqrt(dx_axis * dx_axis + dy_axis * dy_axis))
        if axis_norm <= 1e-9 or not math.isfinite(axis_norm):
            ux, uy = 1.0, 0.0
        else:
            ux, uy = dx_axis / axis_norm, dy_axis / axis_norm
        midpoint_x = 0.5 * (float(parsed_targets[0][0]) + float(parsed_targets[1][0]))
        midpoint_y = 0.5 * (float(parsed_targets[0][1]) + float(parsed_targets[1][1]))
        half_sep = float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_HALF_SEPARATION_PX)
        center_a_x = min(max(midpoint_x - ux * half_sep, 0.0), float(nx - 1))
        center_a_y = min(max(midpoint_y - uy * half_sep, 0.0), float(ny - 1))
        center_b_x = min(max(midpoint_x + ux * half_sep, 0.0), float(nx - 1))
        center_b_y = min(max(midpoint_y + uy * half_sep, 0.0), float(ny - 1))
        sigma = max(
            float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX),
            float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_SIGMA_PX),
        )
        d1 = (grid_x - center_a_x) ** 2 + (grid_y - center_a_y) ** 2
        d2 = (grid_x - center_b_x) ** 2 + (grid_y - center_b_y) ** 2
        g1 = torch.exp(-0.5 * d1 / (sigma * sigma))
        g2 = torch.exp(-0.5 * d2 / (sigma * sigma))
        mix = g1 + g2 + eps
        w1 = g1 / mix
        w2 = g2 / mix
        if (
            target_action
            == APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER
        ):
            target = torch.clamp(g1 - g2, min=-1.0, max=1.0)
            map_class = "split_local_differential_two_center_flux_coefficient_map"
            coefficient_mode = "signed_differential_two_center"
        else:
            target = torch.clamp(g1 + g2, min=0.0, max=1.0)
            map_class = "split_local_two_center_flux_coefficient_map"
            coefficient_mode = "symmetric_attenuation_two_center"
        metadata.update(
            {
                "map_class": map_class,
                "coefficient_mode": coefficient_mode,
                "axis_source": axis_source,
                "axis_unit_xy": [float(ux), float(uy)],
                "axis_norm_px": float(axis_norm),
                "split_local_midpoint_xy": [float(midpoint_x), float(midpoint_y)],
                "split_local_center_a_xy": [float(center_a_x), float(center_a_y)],
                "split_local_center_b_xy": [float(center_b_x), float(center_b_y)],
                "two_center_sigma_px": float(sigma),
                "two_center_half_separation_px": float(half_sep),
            }
        )
    elif target_action == APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_PAIR_LOCAL_FLUX:
        sigma_a = max(
            float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX),
            radius_a * float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MULTIPLIER),
        )
        sigma_b = max(
            float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MIN_PX),
            radius_b * float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_SIGMA_MULTIPLIER),
        )
        d1 = (grid_x - ax) ** 2 + (grid_y - ay) ** 2
        d2 = (grid_x - bx) ** 2 + (grid_y - by) ** 2
        g1 = torch.exp(-0.5 * d1 / (sigma_a * sigma_a))
        g2 = torch.exp(-0.5 * d2 / (sigma_b * sigma_b))
        mix = g1 + g2 + eps
        w1 = g1 / mix
        w2 = g2 / mix
        pair_union = torch.clamp(g1 + g2, min=0.0, max=1.0)
        neck_overlap = torch.clamp(4.0 * w1 * w2 * pair_union, min=0.0, max=1.0)
        union_weight = float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_UNION_WEIGHT)
        neck_weight = float(APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_MAP_NECK_WEIGHT)
        total_weight = max(union_weight + neck_weight, 1e-9)
        target = torch.clamp(
            (union_weight * pair_union + neck_weight * neck_overlap) / total_weight,
            min=0.0,
            max=1.0,
        )
        metadata.update(
            {
                "map_class": "pair_local_flux_coefficient_map",
                "sigma_a_px": float(sigma_a),
                "sigma_b_px": float(sigma_b),
                "union_weight": float(union_weight),
                "neck_weight": float(neck_weight),
            }
        )
    else:
        raise RuntimeError(f"Unsupported scalar-pair feedback target_action {target_action!r}.")

    beta = float(APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA)
    if (
        target_action
        == APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER
    ):
        coeff = torch.clamp(
            1.0 - beta * target,
            min=max(1e-6, 1.0 - beta),
            max=1.0 + beta,
        )
    else:
        coeff = torch.clamp(1.0 - beta * target, min=max(1e-6, 1.0 - beta), max=1.0)
    metadata.update(
        {
            "coefficient_min": float(torch.min(coeff).item()),
            "coefficient_max": float(torch.max(coeff).item()),
            "coefficient_mean": float(torch.mean(coeff).item()),
        }
    )
    return {
        "owner_weight_a_tensor": w1.to(torch.float32),
        "owner_weight_b_tensor": w2.to(torch.float32),
        "coefficient_map_tensor": coeff.to(torch.float32),
        "scalar_pair_map_metadata": metadata,
    }


def _empty_local_c_polarity_probe_detection_payload(reason: str) -> dict[str, Any]:
    return {
        "detected": False,
        "reason": str(reason),
        "source_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE,
        "target_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE,
        "detector_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE,
        "intervention_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE,
        "primary_targets": [],
        "center_a_xy": None,
        "center_b_xy": None,
        "lobe_mean_a": None,
        "lobe_mean_b": None,
        "signed_lobe_delta": None,
        "polarity_sign": 1.0,
        "center_separation_px": None,
        "support_pixel_count": 0,
    }


def _detect_local_c_polarity_probe(
    *,
    scalar_surface: torch.Tensor | None,
    primary_targets: list[Any] | None,
) -> dict[str, Any]:
    if APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE != "split_primary_local_polarity_v1":
        return _empty_local_c_polarity_probe_detection_payload("local_c_polarity_probe_detector_unsupported")
    if not isinstance(scalar_surface, torch.Tensor):
        return _empty_local_c_polarity_probe_detection_payload("local_c_polarity_probe_surface_unavailable")
    if scalar_surface.ndim != 2:
        return _empty_local_c_polarity_probe_detection_payload("local_c_polarity_probe_surface_not_2d")
    parsed_targets = _split_local_two_center_primary_targets(primary_targets)
    if parsed_targets is None:
        return _empty_local_c_polarity_probe_detection_payload(
            "local_c_polarity_probe_primary_targets_missing_or_invalid"
        )

    nx, ny = int(scalar_surface.shape[0]), int(scalar_surface.shape[1])
    ax = min(max(float(parsed_targets[0][0]), 0.0), float(nx - 1))
    ay = min(max(float(parsed_targets[0][1]), 0.0), float(ny - 1))
    bx = min(max(float(parsed_targets[1][0]), 0.0), float(nx - 1))
    by = min(max(float(parsed_targets[1][1]), 0.0), float(ny - 1))
    dx_ab = bx - ax
    dy_ab = by - ay
    separation = float(math.sqrt(dx_ab * dx_ab + dy_ab * dy_ab))
    if separation <= 1e-9 or not math.isfinite(separation):
        return _empty_local_c_polarity_probe_detection_payload(
            "local_c_polarity_probe_primary_targets_degenerate"
        )

    surface_t = scalar_surface.detach().to(dtype=torch.float32)
    finite_t = torch.isfinite(surface_t)
    finite_count = int(torch.sum(finite_t).item())
    if finite_count <= 0:
        return _empty_local_c_polarity_probe_detection_payload("local_c_polarity_probe_surface_no_finite_values")

    grid_x = torch.arange(nx, device=surface_t.device, dtype=torch.float32).view(nx, 1)
    grid_y = torch.arange(ny, device=surface_t.device, dtype=torch.float32).view(1, ny)
    sigma = float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX)
    radius = float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX)
    radius_sq = radius * radius
    d1 = (grid_x - ax) ** 2 + (grid_y - ay) ** 2
    d2 = (grid_x - bx) ** 2 + (grid_y - by) ** 2
    g1 = torch.exp(-0.5 * d1 / (sigma * sigma))
    g2 = torch.exp(-0.5 * d2 / (sigma * sigma))
    support_t = finite_t & ((d1 <= radius_sq) | (d2 <= radius_sq))
    support_pixel_count = int(torch.sum(support_t).item())
    if support_pixel_count <= 0:
        return _empty_local_c_polarity_probe_detection_payload("local_c_polarity_probe_support_empty")
    g1_support = torch.where(support_t, g1, torch.zeros_like(g1))
    g2_support = torch.where(support_t, g2, torch.zeros_like(g2))
    weight_a = torch.sum(g1_support)
    weight_b = torch.sum(g2_support)
    if float(weight_a.item()) <= 1e-12 or float(weight_b.item()) <= 1e-12:
        return _empty_local_c_polarity_probe_detection_payload("local_c_polarity_probe_lobe_weight_empty")
    lobe_mean_a = float((torch.sum(surface_t * g1_support) / (weight_a + eps)).item())
    lobe_mean_b = float((torch.sum(surface_t * g2_support) / (weight_b + eps)).item())
    signed_delta = float(lobe_mean_b - lobe_mean_a)
    polarity_sign = -1.0 if signed_delta < 0.0 else 1.0
    support_mean = float(torch.mean(surface_t[support_t]).item())
    support_abs_mean = float(torch.mean(torch.abs(surface_t[support_t])).item())

    return {
        "detected": True,
        "reason": "local_c_polarity_probe_detected",
        "source_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE,
        "target_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE,
        "detector_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE,
        "intervention_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE,
        "primary_targets": [[float(ax), float(ay)], [float(bx), float(by)]],
        "center_a_xy": [float(ax), float(ay)],
        "center_b_xy": [float(bx), float(by)],
        "lobe_mean_a": float(lobe_mean_a),
        "lobe_mean_b": float(lobe_mean_b),
        "signed_lobe_delta": float(signed_delta),
        "polarity_sign": float(polarity_sign),
        "center_separation_px": float(separation),
        "support_pixel_count": int(support_pixel_count),
        "support_mean": float(support_mean),
        "support_abs_mean": float(support_abs_mean),
    }


def _build_local_c_polarity_probe_maps(
    *,
    local_c_polarity_probe_detection: dict[str, Any],
    shape: tuple[int, int],
    device_for_maps: torch.device,
) -> dict[str, torch.Tensor | dict[str, Any]]:
    if not bool(local_c_polarity_probe_detection.get("detected")):
        raise ValueError("local_c_polarity_probe_v1 requires a detected local polarity support.")
    centers = local_c_polarity_probe_detection.get("primary_targets")
    if not isinstance(centers, list) or len(centers) < 2:
        raise ValueError("local_c_polarity_probe_v1 requires two detected primary targets.")

    nx, ny = int(shape[0]), int(shape[1])
    grid_x = torch.arange(nx, device=device_for_maps, dtype=torch.float32).view(nx, 1)
    grid_y = torch.arange(ny, device=device_for_maps, dtype=torch.float32).view(1, ny)
    ax = min(max(float(centers[0][0]), 0.0), float(nx - 1))
    ay = min(max(float(centers[0][1]), 0.0), float(ny - 1))
    bx = min(max(float(centers[1][0]), 0.0), float(nx - 1))
    by = min(max(float(centers[1][1]), 0.0), float(ny - 1))
    sigma = float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX)
    radius = float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX)
    radius_sq = radius * radius
    d1 = (grid_x - ax) ** 2 + (grid_y - ay) ** 2
    d2 = (grid_x - bx) ** 2 + (grid_y - by) ** 2
    g1 = torch.exp(-0.5 * d1 / (sigma * sigma))
    g2 = torch.exp(-0.5 * d2 / (sigma * sigma))
    support_t = ((d1 <= radius_sq) | (d2 <= radius_sq)).to(torch.float32)
    g1 = g1 * support_t
    g2 = g2 * support_t
    mix = g1 + g2 + eps
    w1 = g1 / mix
    w2 = g2 / mix
    polarity_sign = float(local_c_polarity_probe_detection.get("polarity_sign") or 1.0)
    raw_delta = polarity_sign * (g2 - g1)
    raw_max_abs = float(torch.max(torch.abs(raw_delta)).item())
    if raw_max_abs <= 1e-12 or not math.isfinite(raw_max_abs):
        raise ValueError("local_c_polarity_probe_v1 detected support has zero local delta support.")
    delta_bound = float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C)
    delta = torch.clamp((delta_bound / raw_max_abs) * raw_delta, min=-delta_bound, max=delta_bound)
    coeff = torch.ones((nx, ny), device=device_for_maps, dtype=torch.float32)
    support_digest = _hash_jsonish(
        {
            "mode": APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE,
            "authority": APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY,
            "proof_admissibility": APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY,
            "native_rc_evidence": bool(APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE),
            "detector_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE,
            "intervention_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE,
            "source_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE,
            "target_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE,
            "centers": [[float(ax), float(ay)], [float(bx), float(by)]],
            "max_delta_C": float(delta_bound),
            "support_radius_px": float(radius),
            "sigma_px": float(sigma),
            "polarity_sign": float(polarity_sign),
        }
    )
    metadata: dict[str, Any] = {
        "map_mode": APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE,
        "probe_authority": APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY,
        "proof_admissibility": APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY,
        "native_rc_evidence": bool(APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE),
        "result_authority": APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY,
        "intended_use": APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTENDED_USE,
        "naturalization_required_before_native_claim": bool(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATURALIZATION_REQUIRED
        ),
        "detector_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE,
        "intervention_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE,
        "source_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE,
        "target_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE,
        "center_a_xy": [float(ax), float(ay)],
        "center_b_xy": [float(bx), float(by)],
        "max_delta_C": float(delta_bound),
        "support_radius_px": float(radius),
        "sigma_px": float(sigma),
        "polarity_sign": float(polarity_sign),
        "delta_l1": float(torch.mean(torch.abs(delta)).item()),
        "delta_abs_max": float(torch.max(torch.abs(delta)).item()),
        "support_pixel_count": int(torch.sum(support_t > 0.0).item()),
        "support_digest": support_digest,
        "claim_boundary": {
            "probe_only": True,
            "native_rc_evidence": False,
            "proof_admissibility": "non_admissible_for_native_rc_claims",
            "naturalization_required_before_native_claim": True,
        },
    }
    return {
        "owner_weight_a_tensor": w1.to(torch.float32),
        "owner_weight_b_tensor": w2.to(torch.float32),
        "coefficient_map_tensor": coeff.to(torch.float32),
        "local_c_polarity_probe_delta_tensor": delta.to(torch.float32),
        "local_c_polarity_probe_metadata": metadata,
    }


def _apply_local_c_polarity_probe(
    C: torch.Tensor,
    split_feedback_core_state: dict[str, Any] | None,
) -> tuple[torch.Tensor, dict[str, Any]]:
    guard_state: dict[str, Any] = {
        "appendix_c_local_c_polarity_probe_applied_step": False,
        "appendix_c_local_c_polarity_probe_delta_l1_step": 0.0,
        "appendix_c_local_c_polarity_probe_delta_abs_max_step": 0.0,
        "appendix_c_local_c_polarity_probe_support_digest_step": "",
        "appendix_c_local_c_polarity_probe_authority_step": APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY,
        "appendix_c_local_c_polarity_probe_proof_admissibility_step": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY
        ),
        "appendix_c_local_c_polarity_probe_native_rc_evidence_step": bool(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE
        ),
        "appendix_c_local_c_polarity_probe_result_authority_step": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY
        ),
    }
    if (
        not APPENDIX_C_SPLIT_FEEDBACK_ENABLED
        or APPENDIX_C_SPLIT_FEEDBACK_MODE != APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE
        or not isinstance(split_feedback_core_state, dict)
        or not bool(split_feedback_core_state.get("active"))
    ):
        return C, guard_state
    delta_tensor = split_feedback_core_state.get("local_c_polarity_probe_delta_tensor")
    metadata = split_feedback_core_state.get("local_c_polarity_probe_metadata") or {}
    if not isinstance(delta_tensor, torch.Tensor) or delta_tensor.shape != C.shape:
        return C, guard_state
    delta_t = delta_tensor.to(device=C.device, dtype=C.dtype)
    delta_bound = float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C)
    delta_t = torch.clamp(delta_t, min=-delta_bound, max=delta_bound)
    C_out = C + delta_t
    torch.clamp_(C_out, min=C_min)
    delta_l1 = float(torch.mean(torch.abs(delta_t)).item())
    delta_abs_max = float(torch.max(torch.abs(delta_t)).item())
    support_digest = str(metadata.get("support_digest") or "")
    _hook(
        "post_local_c_polarity_probe",
        appendix_c_local_c_polarity_probe_applied=torch.tensor(1.0, device=device),
        appendix_c_local_c_polarity_probe_delta_l1=torch.tensor(delta_l1, device=device),
        appendix_c_local_c_polarity_probe_delta_abs_max=torch.tensor(delta_abs_max, device=device),
        appendix_c_local_c_polarity_probe_delta_field=delta_t,
        appendix_c_local_c_polarity_probe_authority=APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY,
        appendix_c_local_c_polarity_probe_proof_admissibility=(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY
        ),
        appendix_c_local_c_polarity_probe_native_rc_evidence=bool(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE
        ),
        appendix_c_local_c_polarity_probe_result_authority=(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY
        ),
    )
    guard_state.update(
        {
            "appendix_c_local_c_polarity_probe_applied_step": True,
            "appendix_c_local_c_polarity_probe_delta_l1_step": float(delta_l1),
            "appendix_c_local_c_polarity_probe_delta_abs_max_step": float(delta_abs_max),
            "appendix_c_local_c_polarity_probe_support_digest_step": support_digest,
        }
    )
    return C_out, guard_state


def _split_feedback_core_state_for_step(step_now: int) -> dict[str, Any]:
    state = appendix_c_split_feedback_latched_state
    activation_step = state.get("activation_step")
    active_now = bool(
        state.get("scheduled")
        and isinstance(activation_step, int)
        and int(step_now) >= int(activation_step)
    )
    state["active"] = bool(active_now)
    coeff_map = (
        state.get("coefficient_map_tensor")
        if active_now and APPENDIX_C_SPLIT_FEEDBACK_MODE != APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE
        else None
    )
    local_c_delta = state.get("local_c_polarity_probe_delta_tensor") if active_now else None
    return {
        "active": bool(active_now),
        "activation_step": activation_step,
        "coefficient_map_tensor": coeff_map,
        "local_c_polarity_probe_delta_tensor": local_c_delta,
        "owner_mask_digest": str(state.get("owner_mask_digest") or ""),
        "daughter_footprint_digest": str(state.get("daughter_footprint_digest") or ""),
        "coefficient_map_digest": str(state.get("coefficient_map_digest") or ""),
        "parent_lifecycle_enum": str(state.get("parent_lifecycle_enum") or ""),
        "scalar_pair_detection": dict(state.get("scalar_pair_detection") or {}),
        "scalar_pair_map_metadata": dict(state.get("scalar_pair_map_metadata") or {}),
        "local_c_polarity_probe_detection": dict(
            state.get("local_c_polarity_probe_detection") or {}
        ),
        "local_c_polarity_probe_metadata": dict(
            state.get("local_c_polarity_probe_metadata") or {}
        ),
        "last_reason": str(state.get("last_reason") or ""),
    }


def _schedule_split_feedback_latch(
    *,
    activation_step: int,
    packet_id: str,
    parent_identity_id: str,
    daughter_identity_ids: list[str],
    owner_mask_digest: str,
    daughter_footprint_digest: str,
    coefficient_map_digest: str,
    parent_lifecycle_enum: str,
    scalar_pair_detection: dict[str, Any] | None = None,
    local_c_polarity_probe_detection: dict[str, Any] | None = None,
    primary_targets: list[Any] | None = None,
) -> dict[str, Any]:
    if APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY:
        maps = _build_split_feedback_maps(
            seed_digest=(coefficient_map_digest or owner_mask_digest or daughter_footprint_digest or packet_id),
            shape=(int(Nx), int(Ny)),
            device_for_maps=device,
        )
    elif APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR:
        maps = _build_scalar_pair_feedback_maps(
            scalar_pair_detection=dict(scalar_pair_detection or {}),
            shape=(int(Nx), int(Ny)),
            device_for_maps=device,
            primary_targets=primary_targets,
        )
    elif APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE:
        maps = _build_local_c_polarity_probe_maps(
            local_c_polarity_probe_detection=dict(local_c_polarity_probe_detection or {}),
            shape=(int(Nx), int(Ny)),
            device_for_maps=device,
        )
    else:
        raise RuntimeError(f"Unsupported split-feedback mode {APPENDIX_C_SPLIT_FEEDBACK_MODE!r}.")
    state = appendix_c_split_feedback_latched_state
    state["scheduled"] = True
    state["active"] = False
    state["activation_step"] = int(activation_step)
    state["packet_id"] = str(packet_id)
    state["parent_identity_id"] = str(parent_identity_id)
    state["daughter_identity_ids"] = list(daughter_identity_ids)
    state["owner_mask_digest"] = str(owner_mask_digest)
    state["daughter_footprint_digest"] = str(daughter_footprint_digest)
    state["coefficient_map_digest"] = str(coefficient_map_digest)
    state["parent_lifecycle_enum"] = str(parent_lifecycle_enum)
    state["coefficient_map_tensor"] = maps["coefficient_map_tensor"]
    state["owner_weight_a_tensor"] = maps["owner_weight_a_tensor"]
    state["owner_weight_b_tensor"] = maps["owner_weight_b_tensor"]
    state["scalar_pair_detection"] = dict(scalar_pair_detection or {})
    state["scalar_pair_map_metadata"] = dict(maps.get("scalar_pair_map_metadata") or {})
    state["local_c_polarity_probe_detection"] = dict(local_c_polarity_probe_detection or {})
    state["local_c_polarity_probe_metadata"] = dict(
        maps.get("local_c_polarity_probe_metadata") or {}
    )
    state["local_c_polarity_probe_delta_tensor"] = maps.get("local_c_polarity_probe_delta_tensor")
    state["last_reason"] = "activation_scheduled_next_step"
    return dict(
        maps.get("scalar_pair_map_metadata")
        or maps.get("local_c_polarity_probe_metadata")
        or {}
    )


def _normal_form_select_surface(
    *,
    surface_name: str,
    C: torch.Tensor,
    phi: torch.Tensor | None,
) -> np.ndarray:
    if surface_name == "smoothed_C":
        raw = C.detach().to(torch.float32).cpu().numpy()
        if NORMAL_FORM_WITNESS_SMOOTHING_SIGMA <= 0.0:
            return raw
        return p22_nf_witness.gaussian_smooth_2d(raw, sigma=NORMAL_FORM_WITNESS_SMOOTHING_SIGMA)
    if surface_name == "phi":
        if phi is None:
            raise ValueError("phi surface requested but unavailable")
        return phi.detach().to(torch.float32).cpu().numpy()
    raise ValueError(f"Unsupported normal-form surface: {surface_name!r}")


def _resolve_appendix_c_event(
    *,
    normal_form_step_payload: dict[str, Any],
) -> dict[str, Any]:
    event_payload: dict[str, Any] = {
        "appendix_c_event_enabled": bool(APPENDIX_C_EVENT_ENABLED),
        "appendix_c_event_policy_id": APPENDIX_C_EVENT_POLICY_ID,
        "appendix_c_event_status": "none",
        "appendix_c_event_reason": "event_layer_disabled",
        "appendix_c_event_authoritative_surface": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
        "appendix_c_event_primary_daughter_target_kind": APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND,
        "appendix_c_event_seedable": False,
        "appendix_c_event_runtime_action": "none",
        "appendix_c_event_runtime_action_cap": APPENDIX_C_EVENT_RUNTIME_ACTION_CAP,
        "appendix_c_event_regime_label": APPENDIX_C_EVENT_REGIME_LABEL,
        "witness_policy_id": str(normal_form_step_payload.get("normal_form_witness_policy_id") or ""),
        "appendix_c_event_witness_positive": False,
        "appendix_c_event_admissibility_pass": False,
        "appendix_c_event_routeb_support_present": False,
        "appendix_c_event_window_stability_present": False,
        "appendix_c_event_topology_compatible": False,
        "appendix_c_event_primary_target_admissible": False,
        "appendix_c_event_regime_exclusion_pass": False,
        "appendix_c_event_negative_control_pass": False,
    }

    if not APPENDIX_C_EVENT_ENABLED:
        return event_payload
    if not NORMAL_FORM_WITNESS_ENABLED:
        event_payload["appendix_c_event_reason"] = "normal_form_witness_disabled"
        return event_payload
    if not bool(normal_form_step_payload.get("normal_form_witness_sampled")):
        event_payload["appendix_c_event_reason"] = "unsampled_step"
        return event_payload

    label = APPENDIX_C_EVENT_REGIME_LABEL
    regime_exclusion_pass = bool(label == "routeb_legible_split_support")
    negative_control_pass = bool(label != "negative_control")

    if APPENDIX_C_EVENT_POLICY_ID == "p22_appendix_c_event_policy_report_only_v1":
        # Align runtime admissibility with S032 report-only v2b contract:
        # multiscale sigma=0.80 witness fractions + routeb-legible regime guard.
        cand_frac = float(normal_form_step_payload.get("normal_form_sigma080_candidate_present_fraction") or 0.0)
        fit_frac = float(normal_form_step_payload.get("normal_form_sigma080_fit_ok_fraction") or 0.0)
        mu_frac = float(normal_form_step_payload.get("normal_form_sigma080_mu_positive_fraction") or 0.0)
        routeb_support_present = bool(regime_exclusion_pass)
        window_stability_present = bool(fit_frac >= APPENDIX_C_EVENT_V2B_FIT_OK_FRACTION_MIN)
        topology_compatible = bool(mu_frac >= APPENDIX_C_EVENT_V2B_MU_POSITIVE_FRACTION_MIN)
        primary_target_admissible = bool(cand_frac >= APPENDIX_C_EVENT_V2B_CANDIDATE_FRACTION_MIN)
        witness_positive = bool(
            routeb_support_present
            and window_stability_present
            and topology_compatible
            and primary_target_admissible
        )
    else:
        candidate_count = int(normal_form_step_payload.get("normal_form_authoritative_candidate_count") or 0)
        fit_ok = bool(normal_form_step_payload.get("normal_form_authoritative_fit_ok"))
        mu_hat = normal_form_step_payload.get("normal_form_authoritative_mu_hat")
        mu_positive = isinstance(mu_hat, (int, float)) and float(mu_hat) > 0.0
        witness_positive = bool(candidate_count > 0 and fit_ok and mu_positive)

        routeb_support_present = bool(fit_ok)
        if NORMAL_FORM_COMPARISON_SURFACE in ("", "none"):
            window_stability_present = True
        else:
            comp_fit_ok = bool(normal_form_step_payload.get("normal_form_comparison_fit_ok"))
            mu_sign_mismatch = bool(normal_form_step_payload.get("normal_form_mu_sign_mismatch"))
            window_stability_present = bool(comp_fit_ok and (not mu_sign_mismatch))

        best_dist = normal_form_step_payload.get("normal_form_best_candidate_distance_px")
        topology_compatible = True if not isinstance(best_dist, (int, float)) else bool(float(best_dist) <= 8.0)

        daughter_distance = normal_form_step_payload.get("normal_form_authoritative_daughter_distance_hat")
        daughter_count = int(normal_form_step_payload.get("normal_form_authoritative_predicted_daughter_count") or 0)
        primary_target_admissible = bool(
            isinstance(daughter_distance, (int, float)) and float(daughter_distance) > 0.0 and daughter_count >= 2
        )

    event_payload["appendix_c_event_witness_positive"] = witness_positive

    event_payload["appendix_c_event_routeb_support_present"] = bool(routeb_support_present)
    event_payload["appendix_c_event_window_stability_present"] = bool(window_stability_present)
    event_payload["appendix_c_event_topology_compatible"] = bool(topology_compatible)
    event_payload["appendix_c_event_primary_target_admissible"] = bool(primary_target_admissible)
    event_payload["appendix_c_event_regime_exclusion_pass"] = bool(regime_exclusion_pass)
    event_payload["appendix_c_event_negative_control_pass"] = bool(negative_control_pass)

    admissibility_pass = bool(
        witness_positive
        and routeb_support_present
        and window_stability_present
        and topology_compatible
        and primary_target_admissible
        and negative_control_pass
    )
    event_payload["appendix_c_event_admissibility_pass"] = admissibility_pass

    if witness_positive:
        event_payload["appendix_c_event_status"] = "candidate"
        event_payload["appendix_c_event_reason"] = "candidate_witness_positive"
    else:
        event_payload["appendix_c_event_reason"] = "witness_not_positive"

    if admissibility_pass and regime_exclusion_pass:
        event_payload["appendix_c_event_status"] = "semantic_event_report_only"
        event_payload["appendix_c_event_reason"] = "admissibility_pass_report_only"
    elif admissibility_pass and (not regime_exclusion_pass):
        event_payload["appendix_c_event_reason"] = "regime_exclusion_fail_closed"

    if (
        event_payload["appendix_c_event_status"] == "semantic_event_report_only"
        and APPENDIX_C_EVENT_RUNTIME_ACTION_CAP == "emit_only"
    ):
        event_payload["appendix_c_event_runtime_action"] = "emit_only"
    else:
        event_payload["appendix_c_event_runtime_action"] = "none"
    event_payload["appendix_c_event_seedable"] = False
    return event_payload


def _normalize_regime_tranche(label: str) -> str:
    if label == "routeb_legible_split_support":
        return "stable_trusted_anchor"
    if label == "interface_replacement_split_adjacent":
        return "interface_replacement"
    if label == "blocked_split_adjacent":
        return "blocked_partial"
    if label == "negative_control":
        return "negative_control"
    return "unknown"


def _derive_action_failure_uncertainty_code(
    *,
    normal_form_step_payload: dict[str, Any],
    event_payload: dict[str, Any],
) -> str:
    if not bool(normal_form_step_payload.get("normal_form_witness_sampled")):
        return "unsampled_step"
    if not bool(event_payload.get("appendix_c_event_witness_positive")):
        return "nonpersistent_candidate"
    if bool(event_payload.get("appendix_c_event_admissibility_pass")):
        return "none"
    return "nonpersistent_candidate"


def _build_action_preview_payload(
    *,
    normal_form_step_payload: dict[str, Any],
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "appendix_c_action_primary_daughter_count": 0,
        "appendix_c_action_primary_daughter_centroids": [],
        "appendix_c_action_primary_daughter_strengths": [],
        "appendix_c_action_preview_support_bbox": None,
        "appendix_c_action_preview_nonleaking": True,
        "appendix_c_action_preview_build_reason": "preview_unavailable",
    }
    x = normal_form_step_payload.get("normal_form_authoritative_best_candidate_x")
    y = normal_form_step_payload.get("normal_form_authoritative_best_candidate_y")
    daughter_distance = normal_form_step_payload.get("normal_form_authoritative_daughter_distance_hat")
    if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
        out["appendix_c_action_preview_build_reason"] = "missing_authoritative_candidate"
        return out
    if not isinstance(daughter_distance, (int, float)) or float(daughter_distance) <= 0.0:
        out["appendix_c_action_preview_build_reason"] = "missing_daughter_distance"
        return out
    half = max(float(daughter_distance) * 0.5, 1.0)
    cx = float(x)
    cy = float(y)
    c0x = float(np.clip(cx - half, 0.0, float(Nx - 1)))
    c1x = float(np.clip(cx + half, 0.0, float(Nx - 1)))
    c0y = float(np.clip(cy, 0.0, float(Ny - 1)))
    c1y = c0y
    centroids = [[c0x, c0y], [c1x, c1y]]
    strengths = [0.5, 0.5]
    min_x = float(min(c0x, c1x))
    max_x = float(max(c0x, c1x))
    min_y = float(min(c0y, c1y))
    max_y = float(max(c0y, c1y))
    nonleaking = bool(
        0.0 <= min_x <= float(Nx - 1)
        and 0.0 <= max_x <= float(Nx - 1)
        and 0.0 <= min_y <= float(Ny - 1)
        and 0.0 <= max_y <= float(Ny - 1)
    )
    out.update(
        {
            "appendix_c_action_primary_daughter_count": 2,
            "appendix_c_action_primary_daughter_centroids": centroids,
            "appendix_c_action_primary_daughter_strengths": strengths,
            "appendix_c_action_preview_support_bbox": [min_x, min_y, max_x, max_y],
            "appendix_c_action_preview_nonleaking": nonleaking,
            "appendix_c_action_preview_build_reason": "preview_ready",
        }
    )
    return out


def _build_action_seedable_payload(
    *,
    normal_form_step_payload: dict[str, Any],
    preview_payload: dict[str, Any],
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "appendix_c_action_support_seed_count": 0,
        "appendix_c_action_support_seed_footprints": [],
        "appendix_c_action_support_seed_strengths": [],
        "appendix_c_action_support_seed_nonleaking": True,
        "appendix_c_action_support_seed_budget_policy_id": APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID,
        "appendix_c_action_support_seed_budget": {
            "policy_id": APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID,
            "cumulative_bounded": bool(APPENDIX_C_ACTION_SUPPORT_SEED_CUMULATIVE_BOUNDED),
            "require_nonleaking": bool(APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING),
            "allocated_count": 0,
        },
        "appendix_c_action_seedable_build_reason": "seedable_unavailable",
    }
    preview_count = int(preview_payload.get("appendix_c_action_primary_daughter_count") or 0)
    if preview_count < 2:
        out["appendix_c_action_seedable_build_reason"] = "seedable_missing_preview_payload"
        return out
    centroids = preview_payload.get("appendix_c_action_primary_daughter_centroids") or []
    strengths = preview_payload.get("appendix_c_action_primary_daughter_strengths") or []
    if not isinstance(centroids, list) or len(centroids) < 2:
        out["appendix_c_action_seedable_build_reason"] = "seedable_missing_centroids"
        return out
    daughter_distance = normal_form_step_payload.get("normal_form_authoritative_daughter_distance_hat")
    if not isinstance(daughter_distance, (int, float)):
        out["appendix_c_action_seedable_build_reason"] = "seedable_missing_daughter_distance"
        return out
    seed_radius = max(float(daughter_distance) * 0.25, 1.0)
    footprints: list[list[float]] = []
    nonleaking = True
    for idx, centroid in enumerate(centroids[:2]):
        if not isinstance(centroid, list) or len(centroid) < 2:
            out["appendix_c_action_seedable_build_reason"] = "seedable_invalid_centroid_shape"
            return out
        cx = float(centroid[0])
        cy = float(centroid[1])
        x0 = float(np.clip(cx - seed_radius, 0.0, float(Nx - 1)))
        y0 = float(np.clip(cy - seed_radius, 0.0, float(Ny - 1)))
        x1 = float(np.clip(cx + seed_radius, 0.0, float(Nx - 1)))
        y1 = float(np.clip(cy + seed_radius, 0.0, float(Ny - 1)))
        footprints.append([x0, y0, x1, y1])
        nonleaking = nonleaking and bool(
            0.0 <= x0 <= float(Nx - 1)
            and 0.0 <= x1 <= float(Nx - 1)
            and 0.0 <= y0 <= float(Ny - 1)
            and 0.0 <= y1 <= float(Ny - 1)
        )
    seed_strengths = []
    if isinstance(strengths, list) and len(strengths) >= 2:
        seed_strengths = [float(strengths[0]), float(strengths[1])]
    else:
        seed_strengths = [0.5, 0.5]

    out.update(
        {
            "appendix_c_action_support_seed_count": int(len(footprints)),
            "appendix_c_action_support_seed_footprints": footprints,
            "appendix_c_action_support_seed_strengths": seed_strengths,
            "appendix_c_action_support_seed_nonleaking": bool(nonleaking),
            "appendix_c_action_support_seed_budget": {
                "policy_id": APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID,
                "cumulative_bounded": bool(APPENDIX_C_ACTION_SUPPORT_SEED_CUMULATIVE_BOUNDED),
                "require_nonleaking": bool(APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING),
                "allocated_count": int(len(footprints)),
            },
            "appendix_c_action_seedable_build_reason": "seedable_ready",
        }
    )
    return out


def _resolve_appendix_c_action(
    *,
    normal_form_step_payload: dict[str, Any],
    event_step_payload: dict[str, Any],
) -> dict[str, Any]:
    action_payload: dict[str, Any] = {
        "appendix_c_action_enabled": bool(APPENDIX_C_ACTION_ENABLED),
        "appendix_c_action_policy_id": APPENDIX_C_ACTION_POLICY_ID,
        "appendix_c_action_status": "none",
        "appendix_c_action_reason": "action_layer_disabled",
        "appendix_c_action_runtime_action": "none",
        "appendix_c_action_runtime_action_cap": APPENDIX_C_ACTION_MAX_RUNTIME_ACTION,
        "appendix_c_action_packet_id": APPENDIX_C_ACTION_PACKET_ID,
        "appendix_c_action_packet_admissible": False,
        "appendix_c_action_packet_admissibility_reason": "packet_not_evaluated",
        "appendix_c_action_matched_baseline_id": APPENDIX_C_ACTION_MATCHED_BASELINE_ID,
        "appendix_c_action_mechanical_neutrality_expected": bool(APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED),
        "appendix_c_action_mechanical_neutrality_observed": True,
        "appendix_c_action_mechanical_neutrality_semantics": "split_transition_neutrality_only",
        "appendix_c_action_boundedness_expected": bool(APPENDIX_C_ACTION_BOUNDEDNESS_EXPECTED),
        "appendix_c_action_boundedness_observed": True,
        "appendix_c_action_primary_daughter_count": 0,
        "appendix_c_action_primary_daughter_centroids": [],
        "appendix_c_action_primary_daughter_strengths": [],
        "appendix_c_action_preview_support_bbox": None,
        "appendix_c_action_preview_nonleaking": True,
        "appendix_c_action_preview_build_reason": "preview_unavailable",
        "appendix_c_action_support_seed_count": 0,
        "appendix_c_action_support_seed_footprints": [],
        "appendix_c_action_support_seed_strengths": [],
        "appendix_c_action_support_seed_nonleaking": True,
        "appendix_c_action_seedable_build_reason": "seedable_unavailable",
        "appendix_c_action_support_seed_budget_policy_id": APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID,
        "appendix_c_action_support_seed_budget": {
            "policy_id": APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID,
            "cumulative_bounded": bool(APPENDIX_C_ACTION_SUPPORT_SEED_CUMULATIVE_BOUNDED),
            "require_nonleaking": bool(APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING),
            "allocated_count": 0,
        },
        "appendix_c_action_primary_target_kind": APPENDIX_C_ACTION_PRIMARY_TARGET_KIND,
        "appendix_c_action_secondary_target_kind": APPENDIX_C_ACTION_SECONDARY_TARGET_KIND,
        "appendix_c_action_secondary_cannot_override_primary": bool(
            APPENDIX_C_ACTION_SECONDARY_CANNOT_OVERRIDE_PRIMARY
        ),
        "appendix_c_action_authoritative_surface": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
        "appendix_c_action_comparison_override_applied": False,
        "appendix_c_action_failure_uncertainty_code": "none",
        "appendix_c_action_regime_tranche": _normalize_regime_tranche(
            str(event_step_payload.get("appendix_c_event_regime_label") or "unknown")
        ),
    }

    if not APPENDIX_C_ACTION_ENABLED:
        return action_payload

    failure_code = _derive_action_failure_uncertainty_code(
        normal_form_step_payload=normal_form_step_payload,
        event_payload=event_step_payload,
    )
    action_payload["appendix_c_action_failure_uncertainty_code"] = failure_code

    witness_positive = bool(event_step_payload.get("appendix_c_event_witness_positive"))
    event_positive = str(event_step_payload.get("appendix_c_event_status") or "none") == "semantic_event_report_only"
    routeb_ok = bool(event_step_payload.get("appendix_c_event_routeb_support_present"))
    window_ok = bool(event_step_payload.get("appendix_c_event_window_stability_present"))
    topology_ok = bool(event_step_payload.get("appendix_c_event_topology_compatible"))
    primary_target_ok = bool(event_step_payload.get("appendix_c_event_primary_target_admissible"))
    negative_control_pass = bool(event_step_payload.get("appendix_c_event_negative_control_pass"))
    tranche = str(action_payload.get("appendix_c_action_regime_tranche") or "unknown")
    desired_mode_seedable = bool(
        APPENDIX_C_ACTION_POSITIVE_RUNTIME_VALUE == "bifurcation_seedable_only"
        or APPENDIX_C_ACTION_MAX_RUNTIME_ACTION == "bifurcation_seedable_only"
    )

    common_gate_failures: list[str] = []
    if APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_ACTION_ALLOWED_EVENT_POLICY_IDS:
        common_gate_failures.append("event_policy_not_allowed")
    if NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_ACTION_ALLOWED_WITNESS_POLICY_IDS:
        common_gate_failures.append("witness_policy_not_allowed")
    if len(APPENDIX_C_ACTION_ALLOWED_PREVIEW_ACTION_POLICY_IDS) > 0:
        if len(APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE) == 0:
            common_gate_failures.append("preview_policy_lineage_missing")
        elif not set(APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE).issubset(
            set(APPENDIX_C_ACTION_ALLOWED_PREVIEW_ACTION_POLICY_IDS)
        ):
            common_gate_failures.append("preview_policy_lineage_not_allowed")
    if APPENDIX_C_ACTION_REQUIRES_PREVIEW_ADMISSIBILITY and (
        (not APPENDIX_C_ACTION_PREVIEW_GATE_PRECEDES_SEEDABLE)
        or (not APPENDIX_C_ACTION_SEEDABLE_GATE_SELF_REFERENTIAL_FORBIDDEN)
        or (not APPENDIX_C_ACTION_SEEDABLE_GATE_REQUIRES_PREVIEW_ADMISSIBLE)
    ):
        common_gate_failures.append("resolution_contract_invalid")
    if not witness_positive:
        common_gate_failures.append("witness_not_positive")
    if not event_positive:
        common_gate_failures.append("event_not_positive")
    if tranche != "stable_trusted_anchor":
        common_gate_failures.append("tranche_not_stable_trusted_anchor")
    if tranche in APPENDIX_C_ACTION_PROHIBITED_TRANCHES:
        common_gate_failures.append(f"tranche_prohibited_{tranche}")
    if not routeb_ok:
        common_gate_failures.append("routeb_missing")
    if not window_ok:
        common_gate_failures.append("window_stability_missing")
    if not topology_ok:
        common_gate_failures.append("topology_incompatible")
    if not primary_target_ok:
        common_gate_failures.append("primary_target_not_admissible")
    if APPENDIX_C_ACTION_NEGATIVE_CONTROL_HARD_FAIL and not negative_control_pass:
        common_gate_failures.append("negative_control_fail")
    if (
        APPENDIX_C_ACTION_DISALLOWED_CODES_FAIL_CLOSED
        and APPENDIX_C_ACTION_FAILURE_CODE_STRICT_FOR_AUTHORITATIVE
        and failure_code not in APPENDIX_C_ACTION_ALLOWED_FAILURE_CODES
    ):
        common_gate_failures.append(f"failure_code_not_allowed_{failure_code}")
    if APPENDIX_C_ACTION_PACKET_MUST_BE_IN_ALLOWED_IDS:
        if not APPENDIX_C_ACTION_PACKET_ID:
            common_gate_failures.append("packet_id_missing")
        elif APPENDIX_C_ACTION_PACKET_ID not in APPENDIX_C_ACTION_ALLOWED_PACKET_IDS:
            common_gate_failures.append("packet_id_not_allowed")

    preview_payload = _build_action_preview_payload(normal_form_step_payload=normal_form_step_payload)
    preview_ready = bool(preview_payload.get("appendix_c_action_primary_daughter_count", 0) >= 2)
    preview_gate_failures = list(common_gate_failures)
    if APPENDIX_C_ACTION_PACKET_LEVEL_PREVIEW_REQUIRED and not preview_ready:
        preview_gate_failures.append("preview_not_ready")
    preview_admissible = len(preview_gate_failures) == 0

    seedable_payload = _build_action_seedable_payload(
        normal_form_step_payload=normal_form_step_payload,
        preview_payload=preview_payload,
    )
    seedable_ready = bool(seedable_payload.get("appendix_c_action_support_seed_count", 0) >= 2)
    seedable_nonleaking = bool(seedable_payload.get("appendix_c_action_support_seed_nonleaking", True))
    seedable_gate_failures = list(common_gate_failures)
    if APPENDIX_C_ACTION_REQUIRES_PREVIEW_ADMISSIBILITY and not preview_admissible:
        seedable_gate_failures.append("preview_admissibility_required")
    if APPENDIX_C_ACTION_PACKET_LEVEL_SEEDABLE_REQUIRED and not seedable_ready:
        seedable_gate_failures.append("seedable_not_ready")
    if APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING and not seedable_nonleaking:
        seedable_gate_failures.append("seedable_nonleaking_failed")
    if APPENDIX_C_ACTION_PACKET_LEVEL_SEEDABLE_REQUIRED and not APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID:
        seedable_gate_failures.append("seed_budget_policy_missing")
    seedable_admissible = len(seedable_gate_failures) == 0

    if witness_positive and event_positive:
        action_payload["appendix_c_action_status"] = "candidate"
    # Fail-closed for structural/lineage/packet/failure-code violations.
    fatal_gate_prefixes = (
        "event_policy_not_allowed",
        "witness_policy_not_allowed",
        "preview_policy_lineage_not_allowed",
        "resolution_contract_invalid",
        "packet_id_missing",
        "packet_id_not_allowed",
        "failure_code_not_allowed_",
    )
    fatal_gate_failure = any(
        reason.startswith(fatal_gate_prefixes) for reason in common_gate_failures
    )
    final_status = "none"
    final_reason = "action_not_admissible"
    final_runtime_action = "none"
    final_mode = "none"
    if fatal_gate_failure:
        final_status = "none"
        final_reason = "fatal_fail_closed"
    else:
        if desired_mode_seedable:
            if seedable_admissible:
                final_status = "bifurcation_seedable_only"
                final_reason = "action_gate_pass_seedable_ready"
                final_runtime_action = "bifurcation_seedable_only"
                final_mode = "seedable"
            elif APPENDIX_C_ACTION_EVENT_ONLY_FALLBACK_ALLOWED and preview_admissible:
                final_status = "bifurcation_preview_only"
                final_reason = "seedable_blocked_preview_fallback"
                final_runtime_action = "bifurcation_preview_only"
                final_mode = "preview_fallback"
            else:
                failure_vec = seedable_gate_failures if len(seedable_gate_failures) > 0 else preview_gate_failures
                final_status = "none"
                final_reason = failure_vec[0] if len(failure_vec) > 0 else "action_not_admissible"
        else:
            if preview_admissible:
                final_status = "bifurcation_preview_only"
                final_reason = "action_gate_pass_preview_ready"
                final_runtime_action = "bifurcation_preview_only"
                final_mode = "preview"
            else:
                final_status = "none"
                final_reason = preview_gate_failures[0] if len(preview_gate_failures) > 0 else "action_not_admissible"

    rank_map = {
        "none": 0,
        "emit_only": 1,
        "bifurcation_preview_only": 2,
        "bifurcation_seedable_only": 3,
    }
    max_rank = int(rank_map.get(APPENDIX_C_ACTION_MAX_RUNTIME_ACTION, 0))
    if final_runtime_action not in APPENDIX_C_ACTION_ALLOWED_RUNTIME_ACTIONS:
        final_runtime_action = "none"
    if int(rank_map.get(final_runtime_action, 0)) > max_rank:
        final_runtime_action = "none"

    if final_status == "bifurcation_seedable_only" and final_runtime_action == "none":
        final_status = "none"
        final_reason = "runtime_action_cap_fail_closed"
        final_mode = "none"
    if final_status == "bifurcation_preview_only" and final_runtime_action == "none":
        final_status = "none"
        final_reason = "runtime_action_cap_fail_closed"
        final_mode = "none"

    action_payload["appendix_c_action_status"] = final_status
    action_payload["appendix_c_action_reason"] = final_reason
    action_payload["appendix_c_action_runtime_action"] = final_runtime_action

    if final_mode in ("preview", "preview_fallback", "seedable"):
        action_payload.update(preview_payload)
    else:
        action_payload["appendix_c_action_preview_build_reason"] = str(
            preview_payload.get("appendix_c_action_preview_build_reason") or "preview_not_emitted_non_admissible"
        )
    if final_mode == "seedable":
        action_payload.update(seedable_payload)
    elif final_mode == "preview_fallback":
        action_payload["appendix_c_action_seedable_build_reason"] = "seedable_blocked_preview_fallback"
    else:
        action_payload["appendix_c_action_seedable_build_reason"] = str(
            seedable_payload.get("appendix_c_action_seedable_build_reason") or "seedable_not_emitted_non_admissible"
        )

    packet_admissible = bool(
        seedable_admissible
        or (APPENDIX_C_ACTION_EVENT_ONLY_FALLBACK_ALLOWED and preview_admissible)
    )
    if not desired_mode_seedable:
        packet_admissible = bool(preview_admissible)
    action_payload["appendix_c_action_packet_admissible"] = packet_admissible
    if packet_admissible:
        action_payload["appendix_c_action_packet_admissibility_reason"] = (
            "packet_admissible_seedable" if final_mode == "seedable" else "packet_admissible_preview"
        )
    else:
        reason_vec = seedable_gate_failures if desired_mode_seedable else preview_gate_failures
        action_payload["appendix_c_action_packet_admissibility_reason"] = (
            reason_vec[0] if len(reason_vec) > 0 else "packet_not_admissible"
        )

    # Boundedness/neutrality telemetry is additive and semantics are explicit in-policy.
    runtime_action_observed = str(action_payload.get("appendix_c_action_runtime_action") or "none")
    action_payload["appendix_c_action_mechanical_neutrality_observed"] = bool(
        APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED
        and runtime_action_observed not in set(APPENDIX_C_ACTION_PROHIBITED_RUNTIME_ACTIONS)
    )
    action_payload["appendix_c_action_boundedness_observed"] = bool(
        APPENDIX_C_ACTION_BOUNDEDNESS_EXPECTED
        and runtime_action_observed not in set(APPENDIX_C_ACTION_PROHIBITED_RUNTIME_ACTIONS)
        and (
            (not APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING)
            or bool(action_payload.get("appendix_c_action_support_seed_nonleaking", True))
        )
    )
    return action_payload


def _instrumentation_enum_value(
    *,
    preferred: str,
    allowed: list[str],
    fallback: str,
) -> str:
    if preferred in allowed:
        return preferred
    if fallback in allowed:
        return fallback
    return allowed[0] if allowed else fallback


def _resolve_appendix_c_instrumentation(
    *,
    normal_form_step_payload: dict[str, Any],
    event_step_payload: dict[str, Any],
    action_step_payload: dict[str, Any],
) -> dict[str, Any]:
    validation_path = APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH
    packet_id = APPENDIX_C_ACTION_PACKET_ID
    authoritative_case = validation_path == "authoritative_acceptance"
    probe_case = validation_path == "comparator_probe"
    acceptance_path_enabled = bool(
        APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH_ACCEPTANCE.get(validation_path, False)
    )
    packet_cell = packet_id.split("::", 1)[1] if "::" in packet_id else ""
    cell_parity_pass = bool(
        (not APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED)
        or (packet_cell in set(APPENDIX_C_INSTRUMENTATION_REQUIRED_CELLS))
    )
    failure_code = str(action_step_payload.get("appendix_c_action_failure_uncertainty_code") or "none")
    payload: dict[str, Any] = {
        "appendix_c_instrumentation_enabled": bool(APPENDIX_C_INSTRUMENTATION_ENABLED),
        "appendix_c_instrumentation_policy_id": APPENDIX_C_INSTRUMENTATION_POLICY_ID,
        "appendix_c_instrumentation_mode": APPENDIX_C_INSTRUMENTATION_MODE,
        "appendix_c_instrumentation_status": "none",
        "appendix_c_instrumentation_reason": "instrumentation_layer_disabled",
        "appendix_c_instrumentation_runtime_action": "none",
        "appendix_c_instrumentation_validation_path": validation_path,
        "appendix_c_instrumentation_authoritative_case": bool(authoritative_case),
        "appendix_c_instrumentation_non_authoritative_probe_case": bool(probe_case),
        "appendix_c_instrumentation_legacy_observer_emitted": False,
        "appendix_c_instrumentation_split_aware_observer_emitted": False,
        "appendix_c_instrumentation_observer_agreement_class": "agreement",
        "appendix_c_instrumentation_observer_divergence_count": 0,
        "appendix_c_instrumentation_observer_divergence_report_id": "",
        "appendix_c_instrumentation_legacy_only_forbidden": bool(
            APPENDIX_C_INSTRUMENTATION_LEGACY_ONLY_FORBIDDEN
        ),
        "appendix_c_instrumentation_route_semantics_status": "preserved",
        "appendix_c_instrumentation_window_semantics_status": "preserved",
        "appendix_c_instrumentation_topology_semantics_status": "preserved",
        "appendix_c_instrumentation_blocked_semantics_status": "preserved",
        "appendix_c_instrumentation_replacement_needed": False,
        "appendix_c_instrumentation_replacement_scope": [],
        "appendix_c_instrumentation_diagnostic_only_disagreement": False,
        "appendix_c_instrumentation_acceptance_eligible": False,
        "appendix_c_instrumentation_authoritative_case_label": (
            "authoritative" if authoritative_case else "probe"
        ),
        "appendix_c_instrumentation_non_authoritative_probe_case_label": (
            "probe" if probe_case else "authoritative"
        ),
        "appendix_c_instrumentation_sample_denominator_kind": (
            APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND
        ),
        "appendix_c_instrumentation_classification_determinism_pass": True,
        "appendix_c_instrumentation_semantic_projection_determinism_pass": True,
        "appendix_c_instrumentation_cell_parity_required": bool(
            APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED
        ),
        "appendix_c_instrumentation_cell_parity_pass": bool(cell_parity_pass),
        "appendix_c_instrumentation_failure_uncertainty_code": failure_code,
    }
    if not APPENDIX_C_INSTRUMENTATION_ENABLED:
        return payload

    legacy_observer_emitted = bool(
        APPENDIX_C_EVENT_ENABLED and ("appendix_c_event_status" in event_step_payload)
    )
    split_aware_observer_emitted = bool(
        APPENDIX_C_ACTION_ENABLED and ("appendix_c_action_status" in action_step_payload)
    )
    payload["appendix_c_instrumentation_legacy_observer_emitted"] = bool(legacy_observer_emitted)
    payload["appendix_c_instrumentation_split_aware_observer_emitted"] = bool(split_aware_observer_emitted)

    packet_in_authoritative = packet_id in set(APPENDIX_C_INSTRUMENTATION_AUTHORITATIVE_PACKET_IDS)
    packet_in_comparator = packet_id in set(APPENDIX_C_INSTRUMENTATION_COMPARATOR_PACKET_IDS)
    packet_in_validation_tranche = bool(packet_in_authoritative or packet_in_comparator)

    failures: list[str] = []
    if NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_INSTRUMENTATION_ALLOWED_WITNESS_POLICY_IDS:
        failures.append("witness_policy_not_allowed")
    if APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_INSTRUMENTATION_ALLOWED_EVENT_POLICY_IDS:
        failures.append("event_policy_not_allowed")
    if APPENDIX_C_ACTION_POLICY_ID not in APPENDIX_C_INSTRUMENTATION_REQUIRED_SEEDABLE_ACTION_POLICY_IDS:
        failures.append("seedable_action_policy_not_allowed")
    if len(APPENDIX_C_INSTRUMENTATION_REQUIRED_PREVIEW_ACTION_POLICY_IDS) > 0 and not set(
        APPENDIX_C_INSTRUMENTATION_REQUIRED_PREVIEW_ACTION_POLICY_IDS
    ).issubset(set(APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE)):
        failures.append("preview_lineage_not_allowed")
    if validation_path not in APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH_ACCEPTANCE:
        failures.append("validation_path_not_declared")
    if not packet_in_validation_tranche:
        failures.append("packet_not_in_validation_tranche")
    if authoritative_case and not packet_in_authoritative:
        failures.append("authoritative_packet_not_allowed")
    if probe_case and not (packet_in_authoritative or packet_in_comparator):
        failures.append("probe_packet_not_allowed")
    if not legacy_observer_emitted:
        failures.append("legacy_observer_missing")
    if not split_aware_observer_emitted:
        failures.append("split_aware_observer_missing")
    if not APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND:
        failures.append("denominator_kind_missing")
    if not APPENDIX_C_INSTRUMENTATION_LEGACY_ONLY_FORBIDDEN:
        failures.append("legacy_only_forbidden_contract_missing")
    if not (authoritative_case ^ probe_case):
        failures.append("validation_path_labels_incomplete")
    if (
        APPENDIX_C_INSTRUMENTATION_DISALLOWED_CODES_FAIL_CLOSED
        and failure_code not in APPENDIX_C_INSTRUMENTATION_ALLOWED_FAILURE_CODES
    ):
        failures.append(f"failure_code_not_allowed_{failure_code}")
    if authoritative_case and not bool(action_step_payload.get("appendix_c_action_packet_admissible")):
        failures.append("packet_validation_admissibility_missing")
    if APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED and not cell_parity_pass:
        failures.append("cross_cell_parity_missing")

    if failures:
        payload["appendix_c_instrumentation_status"] = "none"
        payload["appendix_c_instrumentation_reason"] = failures[0]
        payload["appendix_c_instrumentation_runtime_action"] = "none"
        payload["appendix_c_instrumentation_acceptance_eligible"] = False
        return payload

    route_ok = bool(event_step_payload.get("appendix_c_event_routeb_support_present"))
    window_ok = bool(event_step_payload.get("appendix_c_event_window_stability_present"))
    topology_ok = bool(event_step_payload.get("appendix_c_event_topology_compatible"))
    regime_label = str(event_step_payload.get("appendix_c_event_regime_label") or "unknown")

    route_status = "preserved" if route_ok else "drifted"
    window_status = "preserved" if window_ok else "drifted"
    topology_status = "preserved" if topology_ok else "drifted"
    blocked_status = "preserved"
    if regime_label in {"interface_replacement_split_adjacent", "blocked_split_adjacent", "negative_control"}:
        blocked_status = "transitional"
    elif regime_label not in {"routeb_legible_split_support"}:
        blocked_status = "drifted"

    route_status = _instrumentation_enum_value(
        preferred=route_status,
        allowed=APPENDIX_C_INSTRUMENTATION_ROUTE_ALLOWED_VALUES,
        fallback="drifted",
    )
    window_status = _instrumentation_enum_value(
        preferred=window_status,
        allowed=APPENDIX_C_INSTRUMENTATION_WINDOW_ALLOWED_VALUES,
        fallback="drifted",
    )
    topology_status = _instrumentation_enum_value(
        preferred=topology_status,
        allowed=APPENDIX_C_INSTRUMENTATION_TOPOLOGY_ALLOWED_VALUES,
        fallback="drifted",
    )
    blocked_status = _instrumentation_enum_value(
        preferred=blocked_status,
        allowed=APPENDIX_C_INSTRUMENTATION_BLOCKED_ALLOWED_VALUES,
        fallback="drifted",
    )

    status_map = {
        "route": route_status,
        "window": window_status,
        "topology": topology_status,
        "blocked": blocked_status,
    }
    divergence_scope = [
        key
        for key, value in status_map.items()
        if value in {"drifted", "replaced", "transitional"}
    ]
    divergence_count = int(len(divergence_scope))
    agreement_class = "agreement"
    if divergence_count > 0:
        if "replaced" in status_map.values():
            agreement_class = "replacement_required"
        elif "transitional" in status_map.values():
            agreement_class = "bounded_divergence"
        else:
            agreement_class = "drift"
    if agreement_class not in APPENDIX_C_INSTRUMENTATION_DIVERGENCE_CLASSES:
        agreement_class = (
            APPENDIX_C_INSTRUMENTATION_DIVERGENCE_CLASSES[0]
            if APPENDIX_C_INSTRUMENTATION_DIVERGENCE_CLASSES
            else "agreement"
        )

    divergence_basis = {
        "policy_id": APPENDIX_C_INSTRUMENTATION_POLICY_ID,
        "validation_path": validation_path,
        "packet_id": packet_id,
        "agreement_class": agreement_class,
        "route_status": route_status,
        "window_status": window_status,
        "topology_status": topology_status,
        "blocked_status": blocked_status,
    }
    divergence_report_id = hashlib.sha256(
        json.dumps(divergence_basis, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode(
            "utf-8"
        )
    ).hexdigest()[:16]

    status = "dual_track_emitted"
    runtime_action = "emit_dual_track"
    reason = "dual_track_emitted"
    if divergence_count > 0:
        status = "divergence_reported"
        runtime_action = "emit_dual_track_with_divergence_report"
        reason = "observer_divergence_reported"
    else:
        status = "split_era_validated"
        runtime_action = "split_era_validation_only"
        reason = "observer_agreement_validated"
    if legacy_observer_emitted and not split_aware_observer_emitted:
        status = "baseline_only"
        runtime_action = "emit_baseline_only"
        reason = "legacy_only_baseline_emitted"

    acceptance_eligible = bool(acceptance_path_enabled and status != "none")
    if probe_case and APPENDIX_C_INSTRUMENTATION_PROBE_EXCLUDED_BY_RULE:
        acceptance_eligible = False
    if authoritative_case and APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED:
        acceptance_eligible = bool(acceptance_eligible and cell_parity_pass)

    payload.update(
        {
            "appendix_c_instrumentation_status": status,
            "appendix_c_instrumentation_reason": reason,
            "appendix_c_instrumentation_runtime_action": runtime_action,
            "appendix_c_instrumentation_observer_agreement_class": agreement_class,
            "appendix_c_instrumentation_observer_divergence_count": divergence_count,
            "appendix_c_instrumentation_observer_divergence_report_id": divergence_report_id,
            "appendix_c_instrumentation_route_semantics_status": route_status,
            "appendix_c_instrumentation_window_semantics_status": window_status,
            "appendix_c_instrumentation_topology_semantics_status": topology_status,
            "appendix_c_instrumentation_blocked_semantics_status": blocked_status,
            "appendix_c_instrumentation_replacement_needed": bool(
                agreement_class in {"drift", "replacement_required"}
            ),
            "appendix_c_instrumentation_replacement_scope": divergence_scope,
            "appendix_c_instrumentation_diagnostic_only_disagreement": bool(
                agreement_class != "agreement"
            ),
            "appendix_c_instrumentation_acceptance_eligible": bool(acceptance_eligible),
        }
    )
    return payload


def _resolve_appendix_c_split(
    *,
    normal_form_step_payload: dict[str, Any],
    event_step_payload: dict[str, Any],
    action_step_payload: dict[str, Any],
    instrumentation_step_payload: dict[str, Any],
) -> dict[str, Any]:
    failure_code = str(action_step_payload.get("appendix_c_action_failure_uncertainty_code") or "none")
    validation_path = str(
        instrumentation_step_payload.get("appendix_c_instrumentation_validation_path")
        or APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH
    )
    cadence_now = int(NORMAL_FORM_WITNESS_SAMPLE_EVERY_N_STEPS)
    tranche = str(action_step_payload.get("appendix_c_action_regime_tranche") or "unknown")
    parent_identity_id = f"parent::{APPENDIX_C_SPLIT_PACKET_ID or 'unbound'}"
    payload: dict[str, Any] = {
        "appendix_c_split_enabled": bool(APPENDIX_C_SPLIT_ENABLED),
        "appendix_c_split_policy_id": APPENDIX_C_SPLIT_POLICY_ID,
        "appendix_c_split_status": "none",
        "appendix_c_split_reason": "split_layer_disabled",
        "appendix_c_split_runtime_action": "none",
        "appendix_c_split_mode_requested": APPENDIX_C_SPLIT_MODE,
        "appendix_c_split_execution_eligible": False,
        "appendix_c_split_run_id": APPENDIX_C_SPLIT_RUN_ID,
        "appendix_c_split_packet_id": APPENDIX_C_SPLIT_PACKET_ID,
        "appendix_c_split_packet_reducer_policy_id": APPENDIX_C_SPLIT_PACKET_REDUCER_POLICY_ID,
        "appendix_c_split_sampling_cadence_policy_id": APPENDIX_C_SPLIT_SAMPLING_CADENCE_POLICY_ID,
        "appendix_c_split_sampling_cadence": int(cadence_now),
        "appendix_c_split_validation_path": validation_path,
        "appendix_c_split_prepare_hash": "",
        "appendix_c_split_expected_prepare_hash": APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH,
        "appendix_c_split_prepare_hash_rounding_contract_id": APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID,
        "appendix_c_split_prepare_hash_match_required": bool(APPENDIX_C_SPLIT_EXECUTE_REQUIRES_PREPARE_HASH_MATCH),
        "appendix_c_split_prepare_hash_match_pass": True,
        "appendix_c_split_event_id": "",
        "appendix_c_split_parent_identity_id": parent_identity_id,
        "appendix_c_split_daughter_identity_ids": [],
        "appendix_c_split_daughter_count": 0,
        "appendix_c_split_support_partition_mode": APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE,
        "appendix_c_split_support_partition_budget": {
            "policy_id": APPENDIX_C_SPLIT_POLICY_ID,
            "used": 0,
            "cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
        },
        "appendix_c_split_support_partition_budget_prepared": {
            "policy_id": APPENDIX_C_SPLIT_POLICY_ID,
            "used": 0,
            "cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
        },
        "appendix_c_split_support_partition_nonleaking": True,
        "appendix_c_split_reversibility_mode": APPENDIX_C_SPLIT_REVERSIBILITY_MODE,
        "appendix_c_split_parent_post_split_lifecycle": APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE,
        "appendix_c_split_prepared_observer_contract_validated": False,
        "appendix_c_split_post_execution_observer_validated": False,
        "appendix_c_split_budget_projection_only": True,
        "appendix_c_split_prepared_support_budget_used": 0,
        "appendix_c_split_prepared_daughter_count": 0,
        "appendix_c_split_committed_support_budget_used": 0,
        "appendix_c_split_committed_daughter_count": 0,
        "appendix_c_split_fail_closed": False,
        "appendix_c_split_fail_closed_reason": "",
        "appendix_c_split_failure_uncertainty_code": failure_code,
        "appendix_c_split_cumulative_support_budget_used": 0,
        "appendix_c_split_cumulative_support_budget_cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
        "appendix_c_split_cumulative_daughter_count": 0,
        "appendix_c_split_cumulative_daughter_count_cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
        "appendix_c_split_classification_determinism_pass": bool(
            APPENDIX_C_SPLIT_CLASSIFICATION_DETERMINISM_REQUIRED
        ),
        "appendix_c_split_semantic_projection_determinism_pass": bool(
            APPENDIX_C_SPLIT_SEMANTIC_PROJECTION_DETERMINISM_REQUIRED
        ),
        "appendix_c_split_lower_layer_truth_non_override_pass": bool(
            APPENDIX_C_SPLIT_NON_OVERRIDE_LOWER_LAYER_TRUTH_IMMUTABLE
        ),
    }

    if not APPENDIX_C_SPLIT_ENABLED:
        return payload
    if not bool(normal_form_step_payload.get("normal_form_witness_sampled")):
        payload["appendix_c_split_reason"] = "unsampled_step"
        return payload

    execute_requested = APPENDIX_C_SPLIT_MODE == "execute_split"
    prepare_only_requested = APPENDIX_C_SPLIT_MODE == "split_execution_prepare_only"

    failures: list[str] = []
    if not (execute_requested or prepare_only_requested):
        failures.append("split_mode_invalid")
    if NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME not in APPENDIX_C_SPLIT_ALLOWED_WITNESS_POLICY_IDS:
        failures.append("witness_policy_not_allowed")
    if APPENDIX_C_EVENT_POLICY_ID not in APPENDIX_C_SPLIT_ALLOWED_EVENT_POLICY_IDS:
        failures.append("event_policy_not_allowed")
    if APPENDIX_C_ACTION_POLICY_ID not in APPENDIX_C_SPLIT_REQUIRED_SEEDABLE_ACTION_POLICY_IDS:
        failures.append("seedable_action_policy_not_allowed")
    if APPENDIX_C_INSTRUMENTATION_POLICY_ID not in APPENDIX_C_SPLIT_REQUIRED_INSTRUMENTATION_POLICY_IDS:
        failures.append("instrumentation_policy_not_allowed")
    if len(APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS) > 0 and not set(
        APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS
    ).issubset(set(APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE)):
        failures.append("preview_lineage_not_allowed")
    if not APPENDIX_C_SPLIT_PACKET_ID:
        failures.append("packet_id_missing")
    if APPENDIX_C_SPLIT_PACKET_MUST_BE_IN_ALLOWED_IDS and (
        APPENDIX_C_SPLIT_PACKET_ID not in set(APPENDIX_C_SPLIT_ALLOWED_PACKET_IDS)
    ):
        failures.append("packet_id_not_allowed")
    if APPENDIX_C_SPLIT_EXECUTION_TRANCHE_STABLE_ONLY and tranche != "stable_trusted_anchor":
        failures.append("execution_tranche_not_stable")
    if tranche in set(APPENDIX_C_SPLIT_PROHIBITED_TRANCHES):
        failures.append("prohibited_tranche_fail_closed")
    if APPENDIX_C_SPLIT_DISALLOWED_CODES_FAIL_CLOSED and failure_code not in APPENDIX_C_SPLIT_ALLOWED_FAILURE_CODES:
        failures.append(f"failure_code_not_allowed_{failure_code}")
    if str(event_step_payload.get("appendix_c_event_status") or "none") != "semantic_event_report_only":
        failures.append("event_not_positive")
    if str(action_step_payload.get("appendix_c_action_status") or "none") != "bifurcation_seedable_only":
        failures.append("seedable_not_positive")
    if not bool(instrumentation_step_payload.get("appendix_c_instrumentation_acceptance_eligible")):
        failures.append("instrumentation_not_acceptance_eligible")
    if validation_path == "authoritative_acceptance":
        if cadence_now not in set(APPENDIX_C_SPLIT_AUTHORITATIVE_CADENCE_SET):
            failures.append("authoritative_cadence_not_allowed")
    elif validation_path == "comparator_probe":
        if cadence_now not in set(APPENDIX_C_SPLIT_COMPARATOR_CADENCE_SET):
            failures.append("comparator_cadence_not_allowed")
    if (
        APPENDIX_C_SPLIT_ESCALATION_ONLY_NON_AUTHORITATIVE_UNLESS_REVERSIONED
        and cadence_now in set(APPENDIX_C_SPLIT_ESCALATION_ONLY_CADENCE_SET)
        and validation_path == "authoritative_acceptance"
    ):
        failures.append("escalation_only_cadence_non_authoritative")
    if (
        execute_requested
        and APPENDIX_C_SPLIT_PREPARE_MODE_REQUIRED
        and APPENDIX_C_SPLIT_EXECUTE_REQUIRES_PREPARE_HASH_MATCH
        and not APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH
    ):
        failures.append("expected_prepare_hash_missing")

    if failures:
        payload["appendix_c_split_status"] = "none"
        payload["appendix_c_split_reason"] = failures[0]
        payload["appendix_c_split_runtime_action"] = "none"
        payload["appendix_c_split_fail_closed"] = True
        payload["appendix_c_split_fail_closed_reason"] = failures[0]
        payload["appendix_c_split_prepare_hash_match_pass"] = False
        return payload

    primary_targets = action_step_payload.get("appendix_c_action_primary_daughter_centroids") or []
    if not isinstance(primary_targets, list):
        primary_targets = []
    daughter_count = int(len(primary_targets))
    if APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT_REQUIRED and daughter_count != int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT):
        payload["appendix_c_split_status"] = "none"
        payload["appendix_c_split_reason"] = "fixed_daughter_count_mismatch"
        payload["appendix_c_split_runtime_action"] = "none"
        payload["appendix_c_split_fail_closed"] = True
        payload["appendix_c_split_fail_closed_reason"] = "fixed_daughter_count_mismatch"
        payload["appendix_c_split_prepare_hash_match_pass"] = False
        return payload

    prepare_hash = _split_prepare_hash_value(
        normal_form_step_payload=normal_form_step_payload,
        event_step_payload=event_step_payload,
        action_step_payload=action_step_payload,
        instrumentation_step_payload=instrumentation_step_payload,
    )
    split_event_id = _split_event_id_value(
        normal_form_step_payload=normal_form_step_payload,
        event_step_payload=event_step_payload,
        action_step_payload=action_step_payload,
    )
    payload["appendix_c_split_prepare_hash"] = str(prepare_hash)
    payload["appendix_c_split_event_id"] = str(split_event_id)
    prepare_hash_match_pass = True
    if execute_requested and APPENDIX_C_SPLIT_EXECUTE_REQUIRES_PREPARE_HASH_MATCH:
        prepare_hash_match_pass = bool(APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH == str(prepare_hash))
    payload["appendix_c_split_prepare_hash_match_pass"] = bool(prepare_hash_match_pass)
    if execute_requested and not prepare_hash_match_pass:
        payload["appendix_c_split_status"] = "none"
        payload["appendix_c_split_reason"] = "prepare_hash_mismatch_execute"
        payload["appendix_c_split_runtime_action"] = "none"
        payload["appendix_c_split_execution_eligible"] = False
        payload["appendix_c_split_fail_closed"] = True
        payload["appendix_c_split_fail_closed_reason"] = "prepare_hash_mismatch_execute"
        return payload

    daughter_ids = [f"{split_event_id}:d{idx + 1}" for idx in range(daughter_count)]
    payload["appendix_c_split_daughter_identity_ids"] = daughter_ids
    payload["appendix_c_split_daughter_count"] = int(daughter_count)
    payload["appendix_c_split_support_partition_budget"] = {
        "policy_id": APPENDIX_C_SPLIT_POLICY_ID,
        "used": 0,
        "cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
    }
    payload["appendix_c_split_support_partition_budget_prepared"] = {
        "policy_id": APPENDIX_C_SPLIT_POLICY_ID,
        "used": int(daughter_count),
        "cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
    }
    payload["appendix_c_split_support_partition_nonleaking"] = bool(
        action_step_payload.get("appendix_c_action_support_seed_nonleaking", True)
    )
    payload["appendix_c_split_prepared_observer_contract_validated"] = bool(
        instrumentation_step_payload.get("appendix_c_instrumentation_split_aware_observer_emitted")
    ) and bool(instrumentation_step_payload.get("appendix_c_instrumentation_legacy_observer_emitted"))
    payload["appendix_c_split_prepared_support_budget_used"] = int(daughter_count)
    payload["appendix_c_split_prepared_daughter_count"] = int(daughter_count)
    if execute_requested:
        payload["appendix_c_split_status"] = "split_executed"
        payload["appendix_c_split_reason"] = "execute_split_gate_pass"
        payload["appendix_c_split_runtime_action"] = "execute_split"
        payload["appendix_c_split_execution_eligible"] = True
        payload["appendix_c_split_post_execution_observer_validated"] = bool(
            instrumentation_step_payload.get("appendix_c_instrumentation_split_aware_observer_emitted")
        ) and bool(instrumentation_step_payload.get("appendix_c_instrumentation_legacy_observer_emitted"))
        payload["appendix_c_split_budget_projection_only"] = False
        payload["appendix_c_split_committed_support_budget_used"] = int(daughter_count)
        payload["appendix_c_split_committed_daughter_count"] = int(daughter_count)
        payload["appendix_c_split_support_partition_budget"] = {
            "policy_id": APPENDIX_C_SPLIT_POLICY_ID,
            "used": int(daughter_count),
            "cap": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
        }
    else:
        payload["appendix_c_split_status"] = "execution_eligible"
        payload["appendix_c_split_reason"] = "execution_gate_pass_prepare_only"
        payload["appendix_c_split_runtime_action"] = "split_execution_prepare_only"
        payload["appendix_c_split_execution_eligible"] = True
        payload["appendix_c_split_post_execution_observer_validated"] = False
        payload["appendix_c_split_budget_projection_only"] = True
        payload["appendix_c_split_committed_support_budget_used"] = 0
        payload["appendix_c_split_committed_daughter_count"] = 0

    payload["appendix_c_split_cumulative_support_budget_used"] = int(
        payload.get("appendix_c_split_committed_support_budget_used") or 0
    )
    payload["appendix_c_split_cumulative_support_budget_cap"] = int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT)
    payload["appendix_c_split_cumulative_daughter_count"] = int(
        payload.get("appendix_c_split_committed_daughter_count") or 0
    )
    payload["appendix_c_split_cumulative_daughter_count_cap"] = int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT)
    return payload


def _resolve_appendix_c_split_feedback(
    *,
    normal_form_step_payload: dict[str, Any],
    action_step_payload: dict[str, Any],
    split_step_payload: dict[str, Any],
    C: torch.Tensor | None = None,
) -> dict[str, Any]:
    step_now = int(normal_form_step_payload.get("normal_form_step") or 0)
    core_state_now = _split_feedback_core_state_for_step(step_now)
    core_active_now = bool(core_state_now.get("active"))
    split_status = str(split_step_payload.get("appendix_c_split_status") or "none")
    split_runtime = str(split_step_payload.get("appendix_c_split_runtime_action") or "none")
    split_fail_closed = bool(split_step_payload.get("appendix_c_split_fail_closed"))
    split_fail_reason = str(split_step_payload.get("appendix_c_split_fail_closed_reason") or "")
    split_failure_code = str(split_step_payload.get("appendix_c_split_failure_uncertainty_code") or "none")

    payload: dict[str, Any] = {
        "appendix_c_split_feedback_enabled": bool(APPENDIX_C_SPLIT_FEEDBACK_ENABLED),
        "appendix_c_split_feedback_policy_id": APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID,
        "appendix_c_split_feedback_active": bool(core_active_now),
        "appendix_c_split_feedback_activation_step": core_state_now.get("activation_step"),
        "appendix_c_split_feedback_policy_sha256": APPENDIX_C_SPLIT_FEEDBACK_POLICY_SHA256,
        "appendix_c_split_feedback_mode": APPENDIX_C_SPLIT_FEEDBACK_MODE,
        "appendix_c_split_feedback_parent_lifecycle_enum": str(
            core_state_now.get("parent_lifecycle_enum")
            or split_step_payload.get("appendix_c_split_parent_post_split_lifecycle")
            or APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE
        ),
        "appendix_c_split_feedback_owner_mask_digest": str(
            core_state_now.get("owner_mask_digest") or ""
        ),
        "appendix_c_split_feedback_daughter_footprint_digest": str(
            core_state_now.get("daughter_footprint_digest") or ""
        ),
        "appendix_c_split_feedback_coefficient_map_digest": str(
            core_state_now.get("coefficient_map_digest") or ""
        ),
        "appendix_c_split_feedback_termination_policy_id": APPENDIX_C_SPLIT_FEEDBACK_TERMINATION_POLICY_ID,
        "appendix_c_split_feedback_mask_construction_policy_id": APPENDIX_C_SPLIT_FEEDBACK_MASK_CONSTRUCTION_POLICY_ID,
        "appendix_c_split_feedback_coefficient_map_policy_id": APPENDIX_C_SPLIT_FEEDBACK_COEFFICIENT_MAP_POLICY_ID,
        "appendix_c_split_feedback_divergence_threshold_policy_id": (
            APPENDIX_C_SPLIT_FEEDBACK_DIVERGENCE_THRESHOLD_POLICY_ID
        ),
        "appendix_c_split_feedback_latched_state_source": "split_commit_lineage",
        "appendix_c_split_feedback_fail_closed": False,
        "appendix_c_split_feedback_fail_closed_reason": "",
        "appendix_c_split_feedback_failure_uncertainty_code": split_failure_code,
        "appendix_c_local_c_polarity_probe_enabled": bool(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED
        ),
        "appendix_c_local_c_polarity_probe_authority": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY
        ),
        "appendix_c_local_c_polarity_probe_proof_admissibility": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY
        ),
        "appendix_c_local_c_polarity_probe_native_rc_evidence": bool(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE
        ),
        "appendix_c_local_c_polarity_probe_result_authority": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY
        ),
        "appendix_c_local_c_polarity_probe_intervention_mode": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE
        ),
        "appendix_c_local_c_polarity_probe_source_surface": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE
        ),
        "appendix_c_local_c_polarity_probe_target_surface": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE
        ),
        "appendix_c_local_c_polarity_probe_detector_mode": (
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE
        ),
        "appendix_c_local_c_polarity_probe_support_digest": str(
            (core_state_now.get("local_c_polarity_probe_metadata") or {}).get("support_digest") or ""
        ),
        "appendix_c_local_c_polarity_probe_delta_bound": float(
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C
        ),
        "appendix_c_local_c_polarity_probe_applied": bool(
            normal_form_step_payload.get("appendix_c_local_c_polarity_probe_applied", False)
        ),
        "appendix_c_local_c_polarity_probe_fail_closed": False,
        "appendix_c_local_c_polarity_probe_fail_closed_reason": "",
    }

    if not APPENDIX_C_SPLIT_FEEDBACK_ENABLED:
        payload["appendix_c_split_feedback_fail_closed_reason"] = "split_feedback_layer_disabled"
        return payload

    status_ok = split_status == APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_STATUS
    runtime_ok = split_runtime == APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_SPLIT_RUNTIME_ACTION
    activation_attempt = bool(status_ok and runtime_ok)
    hash_ok = (
        bool(split_step_payload.get("appendix_c_split_prepare_hash_match_pass"))
        if APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_PREPARE_HASH_MATCH
        else True
    )
    eligibility_ok = (
        bool(split_step_payload.get("appendix_c_split_execution_eligible"))
        if APPENDIX_C_SPLIT_FEEDBACK_REQUIRES_EXECUTION_ELIGIBILITY
        else True
    )

    if not activation_attempt:
        if not core_active_now:
            payload["appendix_c_split_feedback_fail_closed_reason"] = (
                "split_not_executed_or_prereq_not_met"
            )
        return payload

    if APPENDIX_C_SPLIT_FEEDBACK_DISALLOWED_CODES_FAIL_CLOSED and (
        split_failure_code not in set(APPENDIX_C_SPLIT_FEEDBACK_ALLOWED_FAILURE_CODES)
    ):
        payload["appendix_c_split_feedback_fail_closed"] = True
        payload["appendix_c_split_feedback_fail_closed_reason"] = (
            f"failure_code_not_allowed_{split_failure_code}"
        )
        return payload

    if split_fail_closed and APPENDIX_C_SPLIT_FEEDBACK_FAIL_CLOSED_DISABLE_COUPLING_ONLY:
        payload["appendix_c_split_feedback_fail_closed"] = True
        payload["appendix_c_split_feedback_fail_closed_reason"] = (
            f"split_fail_closed:{split_fail_reason or 'unknown'}"
        )
        return payload

    if not (hash_ok and eligibility_ok):
        payload["appendix_c_split_feedback_fail_closed"] = True
        payload["appendix_c_split_feedback_fail_closed_reason"] = (
            "split_not_executed_or_prereq_not_met"
        )
        return payload

    primary_targets = action_step_payload.get("appendix_c_action_primary_daughter_centroids") or []
    scalar_pair_detection: dict[str, Any] | None = None
    local_c_polarity_probe_detection: dict[str, Any] | None = None
    if APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR:
        scalar_surface = _scalar_pair_feedback_surface(
            live_C=C,
            surface_name=APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE,
        )
        scalar_pair_detection = _detect_scalar_pair_components(
            scalar_surface=scalar_surface,
            source_surface=APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE,
        )
        selected_pair = scalar_pair_detection.get("selected_pair")
        payload.update(
            {
                "appendix_c_split_feedback_scalar_pair_enabled": bool(
                    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ENABLED
                ),
                "appendix_c_split_feedback_scalar_pair_source_surface": (
                    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_SOURCE_SURFACE
                ),
                "appendix_c_split_feedback_scalar_pair_anchor_surface": (
                    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_ANCHOR_SURFACE
                ),
                "appendix_c_split_feedback_scalar_pair_detected": bool(
                    scalar_pair_detection.get("detected")
                ),
                "appendix_c_split_feedback_scalar_pair_reason": str(
                    scalar_pair_detection.get("reason") or ""
                ),
                "appendix_c_split_feedback_scalar_pair_component_count": int(
                    scalar_pair_detection.get("component_count") or 0
                ),
                "appendix_c_split_feedback_scalar_pair_eligible_component_count": int(
                    scalar_pair_detection.get("eligible_component_count") or 0
                ),
                "appendix_c_split_feedback_scalar_pair_threshold_value": (
                    scalar_pair_detection.get("threshold_value")
                ),
                "appendix_c_split_feedback_scalar_pair_selected_separation_px": (
                    float(selected_pair.get("separation_px"))
                    if isinstance(selected_pair, dict) and selected_pair.get("separation_px") is not None
                    else None
                ),
                "appendix_c_split_feedback_scalar_pair_selected_balance": (
                    float(selected_pair.get("balance"))
                    if isinstance(selected_pair, dict) and selected_pair.get("balance") is not None
                    else None
                ),
            }
        )
        if (
            not bool(scalar_pair_detection.get("detected"))
            and APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_FAIL_CLOSED_IF_NOT_DETECTED
        ):
            payload["appendix_c_split_feedback_fail_closed"] = True
            payload["appendix_c_split_feedback_fail_closed_reason"] = (
                "scalar_pair_feedback:"
                f"{str(scalar_pair_detection.get('reason') or 'pair_not_detected')}"
            )
            return payload
        if not bool(scalar_pair_detection.get("detected")):
            payload["appendix_c_split_feedback_fail_closed_reason"] = (
                "scalar_pair_feedback_pair_not_detected_no_coupling_scheduled"
            )
            return payload
    elif APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE:
        probe_surface = _scalar_pair_feedback_surface(
            live_C=C,
            surface_name=APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE,
        )
        local_c_polarity_probe_detection = _detect_local_c_polarity_probe(
            scalar_surface=probe_surface,
            primary_targets=primary_targets,
        )
        payload.update(
            {
                "appendix_c_local_c_polarity_probe_detected": bool(
                    local_c_polarity_probe_detection.get("detected")
                ),
                "appendix_c_local_c_polarity_probe_reason": str(
                    local_c_polarity_probe_detection.get("reason") or ""
                ),
                "appendix_c_local_c_polarity_probe_center_separation_px": (
                    local_c_polarity_probe_detection.get("center_separation_px")
                ),
                "appendix_c_local_c_polarity_probe_lobe_mean_a": (
                    local_c_polarity_probe_detection.get("lobe_mean_a")
                ),
                "appendix_c_local_c_polarity_probe_lobe_mean_b": (
                    local_c_polarity_probe_detection.get("lobe_mean_b")
                ),
                "appendix_c_local_c_polarity_probe_signed_lobe_delta": (
                    local_c_polarity_probe_detection.get("signed_lobe_delta")
                ),
                "appendix_c_local_c_polarity_probe_support_pixel_count": int(
                    local_c_polarity_probe_detection.get("support_pixel_count") or 0
                ),
            }
        )
        if (
            not bool(local_c_polarity_probe_detection.get("detected"))
            and APPENDIX_C_LOCAL_C_POLARITY_PROBE_FAIL_CLOSED_IF_DETECTOR_MISSING
        ):
            reason = str(local_c_polarity_probe_detection.get("reason") or "detector_missing")
            payload["appendix_c_split_feedback_fail_closed"] = True
            payload["appendix_c_split_feedback_fail_closed_reason"] = (
                "local_c_polarity_probe:" + reason
            )
            payload["appendix_c_local_c_polarity_probe_fail_closed"] = True
            payload["appendix_c_local_c_polarity_probe_fail_closed_reason"] = reason
            return payload
        if not bool(local_c_polarity_probe_detection.get("detected")):
            reason = str(local_c_polarity_probe_detection.get("reason") or "detector_missing")
            payload["appendix_c_split_feedback_fail_closed_reason"] = (
                "local_c_polarity_probe_not_detected_no_coupling_scheduled"
            )
            payload["appendix_c_local_c_polarity_probe_fail_closed_reason"] = reason
            return payload

    daughter_ids = split_step_payload.get("appendix_c_split_daughter_identity_ids") or []
    if not isinstance(daughter_ids, list):
        daughter_ids = []
    parent_id = str(split_step_payload.get("appendix_c_split_parent_identity_id") or "")
    packet_id = str(split_step_payload.get("appendix_c_split_packet_id") or "")
    daughter_count = int(split_step_payload.get("appendix_c_split_daughter_count") or 0)
    activation_step = (
        step_now + 1 if APPENDIX_C_SPLIT_FEEDBACK_CORE_APPLIES_NEXT_STEP else step_now
    )
    split_local_two_center_action_selected = (
        APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION
        in {
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER,
        }
    )
    if (
        APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR
        and split_local_two_center_action_selected
        and _split_local_two_center_primary_targets(primary_targets) is None
    ):
        payload["appendix_c_split_feedback_fail_closed"] = True
        payload["appendix_c_split_feedback_fail_closed_reason"] = (
            "scalar_pair_feedback:split_local_two_center_primary_targets_missing_or_invalid"
        )
        payload["appendix_c_split_feedback_scalar_pair_target_action"] = (
            APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION
        )
        return payload

    owner_mask_basis = {
        "policy_id": APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID,
        "mode": APPENDIX_C_SPLIT_FEEDBACK_MODE,
        "packet_id": packet_id,
        "parent_identity_id": parent_id,
        "daughter_identity_ids": list(daughter_ids),
        "primary_targets": primary_targets,
        "activation_step": int(activation_step),
    }
    daughter_footprint_basis = {
        "policy_id": APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID,
        "mask_construction_policy_id": APPENDIX_C_SPLIT_FEEDBACK_MASK_CONSTRUCTION_POLICY_ID,
        "packet_id": packet_id,
        "daughter_count": int(daughter_count),
        "daughter_identity_ids": list(daughter_ids),
        "primary_targets": primary_targets,
        "support_partition_mode": str(split_step_payload.get("appendix_c_split_support_partition_mode") or ""),
    }
    coefficient_map_basis = {
        "policy_id": APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID,
        "coefficient_map_policy_id": APPENDIX_C_SPLIT_FEEDBACK_COEFFICIENT_MAP_POLICY_ID,
        "mode": APPENDIX_C_SPLIT_FEEDBACK_MODE,
        "support_partition_mode": str(split_step_payload.get("appendix_c_split_support_partition_mode") or ""),
        "daughter_count": int(daughter_count),
        "coupling_beta": float(APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA),
    }
    if scalar_pair_detection is not None:
        coefficient_map_basis["scalar_pair_detection"] = scalar_pair_detection
    if local_c_polarity_probe_detection is not None:
        coefficient_map_basis.update(
            {
                "local_c_polarity_probe_detection": local_c_polarity_probe_detection,
                "probe_authority": APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY,
                "proof_admissibility": APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY,
                "native_rc_evidence": bool(APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE),
                "result_authority": APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY,
                "intervention_mode": APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE,
                "source_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE,
                "target_surface": APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE,
                "max_delta_C": float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C),
                "support_radius_px": float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX),
                "sigma_px": float(APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX),
            }
        )
    if (
        scalar_pair_detection is not None
        and split_local_two_center_action_selected
    ):
        coefficient_map_basis.update(
            {
                "target_action": APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION,
                "primary_targets": primary_targets,
                "two_center_sigma_px": float(
                    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_SIGMA_PX
                ),
                "two_center_half_separation_px": float(
                    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_HALF_SEPARATION_PX
                ),
                "two_center_axis_source": (
                    APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TWO_CENTER_AXIS_SOURCE
                ),
            }
        )

    owner_mask_digest = _hash_jsonish(owner_mask_basis)
    daughter_footprint_digest = _hash_jsonish(daughter_footprint_basis)
    coefficient_map_digest = _hash_jsonish(coefficient_map_basis)
    scalar_pair_map_metadata = _schedule_split_feedback_latch(
        activation_step=int(activation_step),
        packet_id=packet_id,
        parent_identity_id=parent_id,
        daughter_identity_ids=list(daughter_ids),
        owner_mask_digest=owner_mask_digest,
        daughter_footprint_digest=daughter_footprint_digest,
        coefficient_map_digest=coefficient_map_digest,
        parent_lifecycle_enum=str(
            split_step_payload.get("appendix_c_split_parent_post_split_lifecycle")
            or APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE
        ),
        scalar_pair_detection=scalar_pair_detection,
        local_c_polarity_probe_detection=local_c_polarity_probe_detection,
        primary_targets=primary_targets,
    )

    payload.update(
        {
            "appendix_c_split_feedback_activation_step": int(activation_step),
            "appendix_c_split_feedback_owner_mask_digest": owner_mask_digest,
            "appendix_c_split_feedback_daughter_footprint_digest": daughter_footprint_digest,
            "appendix_c_split_feedback_coefficient_map_digest": coefficient_map_digest,
            "appendix_c_split_feedback_fail_closed": False,
            "appendix_c_split_feedback_fail_closed_reason": "",
        }
    )
    if (
        APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR
        and scalar_pair_map_metadata
        and split_local_two_center_action_selected
    ):
        payload["appendix_c_split_feedback_scalar_pair_target_action"] = str(
            scalar_pair_map_metadata.get("target_action") or APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION
        )
        payload["appendix_c_split_feedback_scalar_pair_map_class"] = str(
            scalar_pair_map_metadata.get("map_class") or ""
        )
        payload["appendix_c_split_feedback_scalar_pair_coefficient_mode"] = str(
            scalar_pair_map_metadata.get("coefficient_mode") or ""
        )
        if (
            scalar_pair_map_metadata.get("map_class")
            in {
                APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
                APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER,
            }
        ):
            payload["appendix_c_split_feedback_scalar_pair_two_center_sigma_px"] = (
                scalar_pair_map_metadata.get("two_center_sigma_px")
            )
            payload["appendix_c_split_feedback_scalar_pair_two_center_half_separation_px"] = (
                scalar_pair_map_metadata.get("two_center_half_separation_px")
            )
            payload["appendix_c_split_feedback_scalar_pair_two_center_axis_source"] = (
                scalar_pair_map_metadata.get("axis_source")
            )
    if (
        APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LOCAL_C_POLARITY_PROBE
        and scalar_pair_map_metadata
    ):
        payload["appendix_c_local_c_polarity_probe_support_digest"] = str(
            scalar_pair_map_metadata.get("support_digest") or ""
        )
        payload["appendix_c_local_c_polarity_probe_delta_l1"] = float(
            scalar_pair_map_metadata.get("delta_l1") or 0.0
        )
        payload["appendix_c_local_c_polarity_probe_delta_abs_max"] = float(
            scalar_pair_map_metadata.get("delta_abs_max") or 0.0
        )
        payload["appendix_c_local_c_polarity_probe_probe_only"] = True
        payload["appendix_c_local_c_polarity_probe_claim_boundary"] = dict(
            scalar_pair_map_metadata.get("claim_boundary") or {}
        )
    if APPENDIX_C_SPLIT_FEEDBACK_NO_RETROACTIVE_MODIFICATION:
        payload["appendix_c_split_feedback_active"] = bool(core_active_now)
    else:
        payload["appendix_c_split_feedback_active"] = True
    return payload


def _apply_appendix_c_semantic_layers(
    payload: dict[str, Any],
    *,
    C: torch.Tensor | None = None,
) -> dict[str, Any]:
    event_payload = _resolve_appendix_c_event(normal_form_step_payload=payload)
    payload.update(event_payload)
    action_payload = _resolve_appendix_c_action(
        normal_form_step_payload=payload,
        event_step_payload=event_payload,
    )
    payload.update(action_payload)
    instrumentation_payload = _resolve_appendix_c_instrumentation(
        normal_form_step_payload=payload,
        event_step_payload=event_payload,
        action_step_payload=action_payload,
    )
    payload.update(instrumentation_payload)
    split_payload = _resolve_appendix_c_split(
        normal_form_step_payload=payload,
        event_step_payload=event_payload,
        action_step_payload=action_payload,
        instrumentation_step_payload=instrumentation_payload,
    )
    payload.update(split_payload)
    split_feedback_payload = _resolve_appendix_c_split_feedback(
        normal_form_step_payload=payload,
        action_step_payload=action_payload,
        split_step_payload=split_payload,
        C=C,
    )
    payload.update(split_feedback_payload)
    return payload


def _normal_form_witness_step_payload(
    *,
    step: int,
    C: torch.Tensor,
    g_xx: torch.Tensor,
    g_xy: torch.Tensor,
    g_yy: torch.Tensor,
    spark_mask: torch.Tensor,
    I_sum: torch.Tensor | None,
) -> dict[str, Any]:
    global normal_form_sigma080_sampled_count
    global normal_form_sigma080_candidate_present_count
    global normal_form_sigma080_fit_ok_count
    global normal_form_sigma080_mu_positive_count
    payload: dict[str, Any] = {
        "normal_form_step": int(step),
        "normal_form_witness_enabled": bool(NORMAL_FORM_WITNESS_ENABLED),
        "normal_form_witness_non_promotion": bool(NORMAL_FORM_WITNESS_NON_PROMOTION),
        "normal_form_witness_sampled": False,
        "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME,
        "normal_form_authoritative_fitting_surface_policy_id": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE_POLICY_ID,
        "normal_form_candidate_policy_id": NORMAL_FORM_CANDIDATE_POLICY_ID,
        "normal_form_quartic_fit_policy_id": NORMAL_FORM_QUARTIC_FIT_POLICY_ID,
        "normal_form_persistence_policy_id": NORMAL_FORM_PERSISTENCE_POLICY_ID,
        "normal_form_authoritative_fitting_surface": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
        "normal_form_comparison_surface": NORMAL_FORM_COMPARISON_SURFACE,
        "normal_form_authoritative_candidate_count": None,
        "normal_form_authoritative_fit_ok": None,
        "normal_form_authoritative_fit_rmse": None,
        "normal_form_authoritative_mu_hat": None,
        "normal_form_authoritative_sigma_hat": None,
        "normal_form_authoritative_daughter_distance_hat": None,
        "normal_form_authoritative_predicted_daughter_count": None,
        "normal_form_authoritative_best_candidate_x": None,
        "normal_form_authoritative_best_candidate_y": None,
        "normal_form_comparison_candidate_count": None,
        "normal_form_comparison_fit_ok": None,
        "normal_form_comparison_fit_rmse": None,
        "normal_form_comparison_mu_hat": None,
        "normal_form_comparison_sigma_hat": None,
        "normal_form_mu_sign_mismatch": None,
        "normal_form_best_candidate_distance_px": None,
        "normal_form_sigma080_candidate_present": None,
        "normal_form_sigma080_fit_ok": None,
        "normal_form_sigma080_mu_positive": None,
        "normal_form_sigma080_reducer_sampled": None,
        "normal_form_sigma080_sampled_count": None,
        "normal_form_sigma080_candidate_present_count": None,
        "normal_form_sigma080_fit_ok_count": None,
        "normal_form_sigma080_mu_positive_count": None,
        "normal_form_sigma080_candidate_present_fraction": None,
        "normal_form_sigma080_fit_ok_fraction": None,
        "normal_form_sigma080_mu_positive_fraction": None,
    }
    if not NORMAL_FORM_WITNESS_ENABLED:
        return _apply_appendix_c_semantic_layers(payload, C=C)
    if (int(step) != 1) and (int(step) % int(NORMAL_FORM_WITNESS_SAMPLE_EVERY_N_STEPS) != 0):
        return _apply_appendix_c_semantic_layers(payload, C=C)
    payload["normal_form_witness_sampled"] = True

    phi_surface = None
    if "phi" in (NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE, NORMAL_FORM_COMPARISON_SURFACE):
        phi_surface, _ = delta_P_over_delta_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum)

    auth_surface = _normal_form_select_surface(
        surface_name=NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
        C=C,
        phi=phi_surface,
    )
    step_dx = float(dx)
    auth_row = p22_nf_witness.analyze_surface_step(
        surface=auth_surface,
        step=int(step),
        candidate_cfg=NORMAL_FORM_CANDIDATE_CFG,
        fit_cfg=NORMAL_FORM_QUARTIC_FIT_CFG,
        dx=step_dx,
    )
    payload["normal_form_authoritative_candidate_count"] = int(auth_row.get("candidate_count") or 0)
    payload["normal_form_authoritative_fit_ok"] = bool(
        str(auth_row.get("fit_status") or "").startswith("fit_ok")
    )
    auth_best = auth_row.get("best_candidate")
    if isinstance(auth_best, dict):
        payload["normal_form_authoritative_best_candidate_x"] = int(auth_best.get("x") or 0)
        payload["normal_form_authoritative_best_candidate_y"] = int(auth_best.get("y") or 0)
    auth_fit = auth_row.get("fit_payload")
    if isinstance(auth_fit, dict):
        payload["normal_form_authoritative_fit_rmse"] = float(auth_fit.get("fit_rmse") or 0.0)
        payload["normal_form_authoritative_mu_hat"] = float(auth_fit.get("mu_hat") or 0.0)
        payload["normal_form_authoritative_sigma_hat"] = float(auth_fit.get("sigma_hat") or 0.0)
        dd = auth_fit.get("daughter_distance_hat")
        payload["normal_form_authoritative_daughter_distance_hat"] = (
            None if dd is None else float(dd)
        )
        daughters = auth_fit.get("predicted_daughters")
        if isinstance(daughters, list):
            payload["normal_form_authoritative_predicted_daughter_count"] = int(len(daughters))
        elif payload["normal_form_authoritative_daughter_distance_hat"] is not None:
            payload["normal_form_authoritative_predicted_daughter_count"] = 2
        else:
            payload["normal_form_authoritative_predicted_daughter_count"] = 0

    if NORMAL_FORM_COMPARISON_SURFACE not in ("", "none"):
        comp_surface = _normal_form_select_surface(
            surface_name=NORMAL_FORM_COMPARISON_SURFACE,
            C=C,
            phi=phi_surface,
        )
        comp_row = p22_nf_witness.analyze_surface_step(
            surface=comp_surface,
            step=int(step),
            candidate_cfg=NORMAL_FORM_CANDIDATE_CFG,
            fit_cfg=NORMAL_FORM_QUARTIC_FIT_CFG,
            dx=step_dx,
        )
        payload["normal_form_comparison_candidate_count"] = int(comp_row.get("candidate_count") or 0)
        payload["normal_form_comparison_fit_ok"] = bool(
            str(comp_row.get("fit_status") or "").startswith("fit_ok")
        )
        comp_best = comp_row.get("best_candidate")
        comp_fit = comp_row.get("fit_payload")
        if isinstance(comp_fit, dict):
            payload["normal_form_comparison_fit_rmse"] = float(comp_fit.get("fit_rmse") or 0.0)
            payload["normal_form_comparison_mu_hat"] = float(comp_fit.get("mu_hat") or 0.0)
            payload["normal_form_comparison_sigma_hat"] = float(comp_fit.get("sigma_hat") or 0.0)
        a_mu = payload.get("normal_form_authoritative_mu_hat")
        b_mu = payload.get("normal_form_comparison_mu_hat")
        if isinstance(a_mu, (int, float)) and isinstance(b_mu, (int, float)):
            payload["normal_form_mu_sign_mismatch"] = bool(np.sign(float(a_mu)) != np.sign(float(b_mu)))
        if isinstance(auth_best, dict) and isinstance(comp_best, dict):
            ddx = float(auth_best.get("x") or 0.0) - float(comp_best.get("x") or 0.0)
            ddy = float(auth_best.get("y") or 0.0) - float(comp_best.get("y") or 0.0)
            payload["normal_form_best_candidate_distance_px"] = float(math.sqrt(ddx * ddx + ddy * ddy))

    # S032-aligned multiscale witness reducer:
    # sigma=0.80, default witness configs, sample cadence every 20 witness steps (+step1 and final step).
    # Note: this function is only called on normal_form_witness_sampled steps.
    reducer_sampled = bool(
        int(step) == 1
        or (int(step) % int(APPENDIX_C_EVENT_S032_SAMPLE_EVERY_N_STEPS) == 0)
        or int(step) == int(ARGS.headless_steps)
    )
    sigma080_candidate_present = False
    sigma080_fit_ok = False
    sigma080_mu_positive = False
    if reducer_sampled:
        sigma080_surface = p22_nf_witness.gaussian_smooth_2d(
            C.detach().to(torch.float32).cpu().numpy(),
            sigma=float(APPENDIX_C_EVENT_V2B_MULTISCALE_SIGMA),
        )
        sigma080_row = p22_nf_witness.analyze_surface_step(
            surface=sigma080_surface,
            step=int(step),
            candidate_cfg=APPENDIX_C_EVENT_S032_CANDIDATE_CFG,
            fit_cfg=APPENDIX_C_EVENT_S032_QUARTIC_FIT_CFG,
            dx=step_dx,
        )
        sigma080_candidate_present = bool(int(sigma080_row.get("candidate_count") or 0) > 0)
        sigma080_fit_ok = bool(str(sigma080_row.get("fit_status") or "").startswith("fit_ok"))
        sigma080_fit = sigma080_row.get("fit_payload")
        sigma080_mu_positive = bool(
            isinstance(sigma080_fit, dict) and isinstance(sigma080_fit.get("mu_hat"), (int, float))
            and float(sigma080_fit.get("mu_hat")) > 0.0
        )
        normal_form_sigma080_sampled_count += 1
        if sigma080_candidate_present:
            normal_form_sigma080_candidate_present_count += 1
        if sigma080_fit_ok:
            normal_form_sigma080_fit_ok_count += 1
        if sigma080_mu_positive:
            normal_form_sigma080_mu_positive_count += 1

    sampled_count = float(max(normal_form_sigma080_sampled_count, 1))
    fit_count = float(max(normal_form_sigma080_fit_ok_count, 1))
    payload["normal_form_sigma080_candidate_present"] = bool(sigma080_candidate_present)
    payload["normal_form_sigma080_fit_ok"] = bool(sigma080_fit_ok)
    payload["normal_form_sigma080_mu_positive"] = bool(sigma080_mu_positive)
    payload["normal_form_sigma080_reducer_sampled"] = bool(reducer_sampled)
    payload["normal_form_sigma080_sampled_count"] = int(normal_form_sigma080_sampled_count)
    payload["normal_form_sigma080_candidate_present_count"] = int(normal_form_sigma080_candidate_present_count)
    payload["normal_form_sigma080_fit_ok_count"] = int(normal_form_sigma080_fit_ok_count)
    payload["normal_form_sigma080_mu_positive_count"] = int(normal_form_sigma080_mu_positive_count)
    payload["normal_form_sigma080_candidate_present_fraction"] = float(
        float(normal_form_sigma080_candidate_present_count) / sampled_count
    )
    payload["normal_form_sigma080_fit_ok_fraction"] = float(
        float(normal_form_sigma080_fit_ok_count) / sampled_count
    )
    payload["normal_form_sigma080_mu_positive_fraction"] = float(
        float(normal_form_sigma080_mu_positive_count) / fit_count
    )
    return _apply_appendix_c_semantic_layers(payload, C=C)

# ============================================================
# SIMULATION STEP
# ============================================================
def step_events(C, g_xx, g_xy, g_yy, step):
    """Event phase routing for v16 modes (L1 diagnostics + optional control signal)."""
    spark_hard, spark_soft = compute_intrinsic_spark_fields(C, g_xx, g_xy, g_yy)
    spark_mask_soft = (1.0 - closure_softness) * spark_hard + closure_softness * spark_soft
    if closure_mode == "off":
        spark_mask = spark_mask_soft if events_control_in_core else zero_spark_mask
    elif closure_mode == "full":
        spark_mask = spark_hard
    else:
        spark_mask = spark_mask_soft
    event_state = {
        "spark_score_mean_t": torch.mean(spark_soft),
        "spark_score_max_t": torch.max(spark_soft),
        "spark_pixels_t": torch.sum((spark_soft > 0.5).to(torch.int32)),
    }
    return spark_mask, event_state, spark_soft


def step_core(
    C,
    g_xx,
    g_xy,
    g_yy,
    target_mass,
    spark_mask,
    I_sum,
    *,
    split_feedback_core_state: dict[str, Any] | None = None,
):
    """Reflexive core phase."""
    return rk2_step(
        C,
        g_xx,
        g_xy,
        g_yy,
        target_mass,
        spark_mask,
        I_sum,
        split_feedback_core_state=split_feedback_core_state,
    )


def step_domain(C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, target_mass, step):
    """Adaptive-domain proxy with conservative remap and mass diagnostics."""
    global domain_scale_prev_t
    if (
        domain_mode != "adaptive"
        or domain_adapt_strength <= 0.0
        or (step % domain_adapt_interval != 0)
    ):
        domain_state = _zero_domain_state()
        domain_state["scale_t"] = domain_scale_prev_t
        domain_state["scale_policy_t"] = domain_scale_prev_t
        domain_state["radius_ratio_t"] = 1.0 / torch.clamp(domain_scale_prev_t, min=1e-6)
        outside_mask = 1.0 - effective_domain_mask(domain_scale_prev_t, (C.shape[-2], C.shape[-1]), C.device)
        domain_state["homeostat_outside_domain_l1_t"] = torch.mean(torch.abs(torch.clamp(C, min=0.0)) * outside_mask)
        return C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, domain_state

    _, sqrt_g_before, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
    mass_before_t = torch.sum(C * sqrt_g_before) * dx * dy

    structured = torch.clamp(C - coherence_bg_floor, min=0.0)
    structured_density = torch.mean(structured)
    dC_dx, dC_dy = compute_gradients(C)
    grad_rms = torch.sqrt(torch.mean(dC_dx * dC_dx + dC_dy * dC_dy) + eps)
    pressure_t = 0.5 * torch.clamp(structured_density / 0.25, 0.0, 1.0) + 0.5 * torch.clamp(grad_rms / 1.0, 0.0, 1.0)

    scale_delta = DOMAIN_SCALE_GAIN * domain_adapt_strength * pressure_t
    scale_policy_t = torch.clamp(1.0 + scale_delta, min=1.0, max=1.0 + DOMAIN_SCALE_GAIN * domain_adapt_strength)

    if HOMEOSTAT_H1_ENABLED:
        homeostat = _homeostat_domain_controller(C, scale_policy_t)
        scale_t = homeostat["scale_used_t"]
    else:
        scale_t = scale_policy_t
        homeostat = {
            "measure_t": torch.tensor(0.0, device=device),
            "setpoint_t": torch.tensor(0.0, device=device),
            "error_t": torch.tensor(0.0, device=device),
            "action_t": torch.tensor(0.0, device=device),
            "action_raw_t": torch.tensor(0.0, device=device),
            "cap_used_t": torch.tensor(0.0, device=device),
            "saturation_t": torch.tensor(0.0, device=device),
            "scale_ratio_t": torch.tensor(1.0, device=device),
            "radius_ratio_t": 1.0 / torch.clamp(scale_t, min=1e-6),
            "cap_hit_t": torch.tensor(0.0, device=device),
            "outside_domain_l1_t": torch.tensor(0.0, device=device),
        }
    domain_scale_prev_t = scale_t.detach()

    C = remap_field_bilinear(C, scale_t)
    g_xx = remap_field_bilinear(g_xx, scale_t)
    g_xy = remap_field_bilinear(g_xy, scale_t)
    g_yy = remap_field_bilinear(g_yy, scale_t)
    g_xx, g_xy, g_yy, _ = regularise_metric(g_xx, g_xy, g_yy)

    _, sqrt_g_after, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
    I_mass_before_t = torch.sum(I_cont * sqrt_g_before) * dx * dy
    I_mass_after_t = I_mass_before_t

    I_cont = remap_field_bilinear(I_cont, scale_t)
    I_cont_mass_after = torch.sum(I_cont * sqrt_g_after) * dx * dy
    I_cont_scale = torch.clamp(I_mass_before_t / (I_cont_mass_after + eps), min=0.0, max=10.0)
    I_cont *= I_cont_scale
    I_mass_after_t = torch.sum(I_cont * sqrt_g_after) * dx * dy

    I_discrete_before_t = torch.tensor(0.0, device=device)
    I_discrete_after_t = torch.tensor(0.0, device=device)
    if n_active > 0:
        I_active = remap_field_bilinear(I_tensor[:n_active], scale_t)
        I_discrete_before_t = torch.sum(I_tensor[:n_active] * sqrt_g_before.unsqueeze(0)) * dx * dy
        I_discrete_after_t = torch.sum(I_active * sqrt_g_after.unsqueeze(0)) * dx * dy
        I_scale = torch.clamp(I_discrete_before_t / (I_discrete_after_t + eps), min=0.0, max=10.0)
        I_active *= I_scale
        I_tensor[:n_active] = I_active
        I_discrete_after_t = torch.sum(I_tensor[:n_active] * sqrt_g_after.unsqueeze(0)) * dx * dy

    C = project_to_invariant(C, g_xx, g_xy, g_yy, target_mass)
    mass_after_t = torch.sum(C * sqrt_g_after) * dx * dy
    I_mass_before_t = I_mass_before_t + I_discrete_before_t
    I_mass_after_t = I_mass_after_t + I_discrete_after_t
    mass_rel_error_t = (mass_after_t - mass_before_t) / (torch.abs(mass_before_t) + eps)
    mass_target_rel_error_t = (mass_after_t - target_mass) / (abs(target_mass) + eps)
    I_mass_rel_error_t = (I_mass_after_t - I_mass_before_t) / (torch.abs(I_mass_before_t) + eps)

    domain_state = {
        "applied_t": torch.tensor(1.0, device=device),
        "scale_t": scale_t,
        "scale_policy_t": scale_policy_t,
        "scale_ratio_t": homeostat["scale_ratio_t"],
        "radius_ratio_t": homeostat["radius_ratio_t"],
        "cap_hit_t": homeostat["cap_hit_t"],
        "pressure_t": pressure_t,
        "mass_before_t": mass_before_t,
        "mass_after_t": mass_after_t,
        "mass_rel_error_t": mass_rel_error_t,
        "mass_target_rel_error_t": mass_target_rel_error_t,
        "I_mass_before_t": I_mass_before_t,
        "I_mass_after_t": I_mass_after_t,
        "I_mass_rel_error_t": I_mass_rel_error_t,
        "homeostat_enabled_t": torch.tensor(1.0 if HOMEOSTAT_H1_ENABLED else 0.0, device=device),
        "homeostat_measure_t": homeostat["measure_t"],
        "homeostat_setpoint_t": homeostat["setpoint_t"],
        "homeostat_error_t": homeostat["error_t"],
        "homeostat_action_t": homeostat["action_t"],
        "homeostat_action_raw_t": homeostat["action_raw_t"],
        "homeostat_cap_used_t": homeostat["cap_used_t"],
        "homeostat_saturation_frac_step_t": homeostat["saturation_t"],
        "homeostat_outside_domain_l1_t": homeostat["outside_domain_l1_t"],
    }
    return C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, domain_state


def step_closure(C, I_tensor, n_active, spark_mask, spark_soft, sqrt_g, dt, step, I_cont_mass_t):
    """Closure phase routing for v16 modes."""
    if closure_mode == "off":
        # Keep closure side effects disabled; expose readout-only observables.
        old_n_active = int(n_active)
        if n_active > 0:
            I_tensor[:n_active].zero_()
        closure_state = compute_closure_observables(I_cont_mass_t, spark_soft, step)
        closure_state["n_active_pre_t"] = torch.scalar_tensor(float(old_n_active), device=device)
        closure_state["n_active_post_t"] = torch.scalar_tensor(0.0, device=device)
        closure_state["n_survived_t"] = torch.scalar_tensor(0.0, device=device)
        closure_state["n_pruned_t"] = torch.scalar_tensor(float(old_n_active), device=device)
        return I_tensor, 0, None, closure_state
    if closure_mode == "soft":
        return update_identities(C, I_tensor, n_active, spark_mask, sqrt_g, dt, step, closure_softness)
    if closure_mode == "full":
        # Full mode keeps hard RC-III-style closure gates.
        return update_identities(C, I_tensor, n_active, spark_mask, sqrt_g, dt, step, 0.0)
    raise ValueError(f"Unsupported closure mode: {closure_mode}")


def update(frame):
    global C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, I_sum, step_counter, prev_mask_field_for_churn
    global last_dt, last_mass, last_I_mass, last_collapse_score_mean, last_collapse_score_max
    global last_event_state, last_closure_state, last_operator_state, last_domain_state

    sampled_frame = (frame % RENDER_INTERVAL == 0)
    render_now = (not HEADLESS_MODE) and sampled_frame
    
    # Increment counter first, then compute snapshot trigger for headless mode
    step_counter += 1
    snapshot_frame = (step_counter % SNAPSHOT_INTERVAL == 0) if HEADLESS_MODE else False

    spark_mask, event_state, spark_soft = step_events(C, g_xx, g_xy, g_yy, step_counter)
    if USE_SPARK_DEEPENING:
        spark_proxy_direct_force_t = SPARK_PROXY_DIRECT_FORCE_SCALE * spark_mask
    else:
        spark_proxy_direct_force_t = torch.zeros_like(spark_mask)
    spark_proxy_direct_force_l1_t = torch.mean(torch.abs(spark_proxy_direct_force_t))
    spark_proxy_direct_force_abs_max_t = torch.max(torch.abs(spark_proxy_direct_force_t))
    dC_evt_dx, dC_evt_dy = compute_gradients(C)
    grad_evt_mag = torch.sqrt(dC_evt_dx * dC_evt_dx + dC_evt_dy * dC_evt_dy + eps)
    grad_evt_flat = grad_evt_mag.reshape(-1)
    if grad_evt_flat.numel() > 0:
        grad_evt_q90 = torch.quantile(grad_evt_flat, 0.90)
        interface_evt_mask = (grad_evt_mag >= grad_evt_q90).to(torch.float32)
    else:
        interface_evt_mask = torch.zeros_like(grad_evt_mag)
    spark_soft_mean_t = torch.mean(spark_soft)
    spark_proxy_interface_concentration_t = (
        torch.mean(spark_soft * interface_evt_mask) / (spark_soft_mean_t + eps)
    )
    spark_active_mask_t = spark_soft > 0.0
    spark_interface_mask_t = spark_active_mask_t & (interface_evt_mask > 0.0)
    spark_mask_active_px_t = torch.sum(spark_active_mask_t.to(torch.float32))
    spark_mask_interface_px_t = torch.sum(spark_interface_mask_t.to(torch.float32))
    spark_mask_interface_fraction_t = (
        spark_mask_interface_px_t / (spark_mask_active_px_t + eps)
    )
    if I_sum is None:
        core_I_sum = I_cont
    else:
        core_I_sum = I_cont + I_sum
    split_feedback_core_state = _split_feedback_core_state_for_step(step_counter)

    # Runtime contract guard: H1/H2 mode flags must remain internally consistent.
    _assert_homeostat_runtime_contract()
    C, g_xx, g_xy, g_yy, dt, vu, vv, operator_state, guard_state = step_core(
        C,
        g_xx,
        g_xy,
        g_yy,
        target_mass0_value,
        spark_mask,
        core_I_sum,
        split_feedback_core_state=split_feedback_core_state,
    )
    C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, domain_state = step_domain(
        C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, target_mass0_value, step_counter
    )
    mask_field = effective_domain_mask(domain_state["scale_t"], (C.shape[-2], C.shape[-1]), C.device)
    normal_form_step_payload = _normal_form_witness_step_payload(
        step=step_counter,
        C=C,
        g_xx=g_xx,
        g_xy=g_xy,
        g_yy=g_yy,
        spark_mask=spark_mask,
        I_sum=core_I_sum,
    )
    normal_form_step_payload["appendix_c_split_feedback_core_coupling_applied"] = bool(
        guard_state.get("appendix_c_split_feedback_core_coupling_applied_step", False)
    )
    normal_form_step_payload["appendix_c_split_feedback_core_coefficient_mean"] = float(
        guard_state.get("appendix_c_split_feedback_core_coefficient_mean_step", 1.0)
    )
    normal_form_step_payload["appendix_c_split_feedback_core_coefficient_min"] = float(
        guard_state.get("appendix_c_split_feedback_core_coefficient_min_step", 1.0)
    )
    normal_form_step_payload["appendix_c_split_feedback_core_coefficient_max"] = float(
        guard_state.get("appendix_c_split_feedback_core_coefficient_max_step", 1.0)
    )
    normal_form_step_payload["appendix_c_split_feedback_core_activation_step"] = guard_state.get(
        "appendix_c_split_feedback_core_activation_step"
    )
    local_c_probe_applied_step = bool(
        guard_state.get("appendix_c_local_c_polarity_probe_applied_step", False)
    )
    normal_form_step_payload["appendix_c_local_c_polarity_probe_applied"] = local_c_probe_applied_step
    if local_c_probe_applied_step:
        normal_form_step_payload["appendix_c_local_c_polarity_probe_delta_l1"] = float(
            guard_state.get("appendix_c_local_c_polarity_probe_delta_l1_step", 0.0) or 0.0
        )
        normal_form_step_payload["appendix_c_local_c_polarity_probe_delta_abs_max"] = float(
            guard_state.get("appendix_c_local_c_polarity_probe_delta_abs_max_step", 0.0) or 0.0
        )
    else:
        normal_form_step_payload["appendix_c_local_c_polarity_probe_delta_l1"] = float(
            normal_form_step_payload.get("appendix_c_local_c_polarity_probe_delta_l1", 0.0)
            or 0.0
        )
        normal_form_step_payload["appendix_c_local_c_polarity_probe_delta_abs_max"] = float(
            normal_form_step_payload.get("appendix_c_local_c_polarity_probe_delta_abs_max", 0.0)
            or 0.0
        )
    local_c_probe_support_digest = str(
        guard_state.get("appendix_c_local_c_polarity_probe_support_digest_step", "") or ""
    )
    if local_c_probe_support_digest or "appendix_c_local_c_polarity_probe_support_digest" not in normal_form_step_payload:
        normal_form_step_payload["appendix_c_local_c_polarity_probe_support_digest"] = (
            local_c_probe_support_digest
        )
    normal_form_step_payload["appendix_c_local_c_polarity_probe_authority"] = str(
        guard_state.get(
            "appendix_c_local_c_polarity_probe_authority_step",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY,
        )
    )
    normal_form_step_payload["appendix_c_local_c_polarity_probe_proof_admissibility"] = str(
        guard_state.get(
            "appendix_c_local_c_polarity_probe_proof_admissibility_step",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY,
        )
    )
    normal_form_step_payload["appendix_c_local_c_polarity_probe_native_rc_evidence"] = bool(
        guard_state.get(
            "appendix_c_local_c_polarity_probe_native_rc_evidence_step",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE,
        )
    )
    normal_form_step_payload["appendix_c_local_c_polarity_probe_result_authority"] = str(
        guard_state.get(
            "appendix_c_local_c_polarity_probe_result_authority_step",
            APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY,
        )
    )
    if readback_hooks.enabled:
        ds = FIELD_PERSIST_DOWNSAMPLE
        c_metric = C[::ds, ::ds] if ds > 1 else C
        m_metric = mask_field[::ds, ::ds] if ds > 1 else mask_field
        field_scalars = compute_field_persistence_scalars(
            C=c_metric,
            mask_current=m_metric,
            mask_prev=prev_mask_field_for_churn,
            support_q=FIELD_PERSIST_Q,
        )
        prev_mask_field_for_churn = (m_metric > 0.5).detach()
        _hook(
            "post_core_pre_closure",
            dt=dt,
            C_field=C,
            M_field=mask_field,
            homeostat_enabled=domain_state["homeostat_enabled_t"],
            homeostat_measure=domain_state["homeostat_measure_t"],
            homeostat_setpoint=domain_state["homeostat_setpoint_t"],
            homeostat_error=domain_state["homeostat_error_t"],
            homeostat_action=domain_state["homeostat_action_t"],
            homeostat_action_raw=domain_state["homeostat_action_raw_t"],
            homeostat_cap_used=domain_state["homeostat_cap_used_t"],
            homeostat_saturation_frac_step=domain_state["homeostat_saturation_frac_step_t"],
            homeostat_outside_domain_l1=domain_state["homeostat_outside_domain_l1_t"],
            domain_scale_policy=domain_state["scale_policy_t"],
            domain_scale_used=domain_state["scale_t"],
            domain_scale_ratio=domain_state["scale_ratio_t"],
            domain_radius_ratio=domain_state["radius_ratio_t"],
            domain_cap_hit=domain_state["cap_hit_t"],
            spark_proxy_direct_force_l1=spark_proxy_direct_force_l1_t,
            spark_proxy_direct_force_abs_max=spark_proxy_direct_force_abs_max_t,
            spark_proxy_interface_concentration=spark_proxy_interface_concentration_t,
            spark_mask_active_px=spark_mask_active_px_t,
            spark_mask_interface_px=spark_mask_interface_px_t,
            spark_mask_interface_fraction=spark_mask_interface_fraction_t,
            spark_active_mask_field=spark_active_mask_t.to(torch.float32),
            spark_interface_mask_field=spark_interface_mask_t.to(torch.float32),
            **normal_form_step_payload,
            **field_scalars,
        )
    else:
        _hook(
            "post_core_pre_closure",
            dt=dt,
            C_field=C,
            M_field=mask_field,
            homeostat_enabled=domain_state["homeostat_enabled_t"],
            homeostat_measure=domain_state["homeostat_measure_t"],
            homeostat_setpoint=domain_state["homeostat_setpoint_t"],
            homeostat_error=domain_state["homeostat_error_t"],
            homeostat_action=domain_state["homeostat_action_t"],
            homeostat_action_raw=domain_state["homeostat_action_raw_t"],
            homeostat_cap_used=domain_state["homeostat_cap_used_t"],
            homeostat_saturation_frac_step=domain_state["homeostat_saturation_frac_step_t"],
            homeostat_outside_domain_l1=domain_state["homeostat_outside_domain_l1_t"],
            domain_scale_policy=domain_state["scale_policy_t"],
            domain_scale_used=domain_state["scale_t"],
            domain_scale_ratio=domain_state["scale_ratio_t"],
            domain_radius_ratio=domain_state["radius_ratio_t"],
            domain_cap_hit=domain_state["cap_hit_t"],
            spark_proxy_direct_force_l1=spark_proxy_direct_force_l1_t,
            spark_proxy_direct_force_abs_max=spark_proxy_direct_force_abs_max_t,
            spark_proxy_interface_concentration=spark_proxy_interface_concentration_t,
            spark_mask_active_px=spark_mask_active_px_t,
            spark_mask_interface_px=spark_mask_interface_px_t,
            spark_mask_interface_fraction=spark_mask_interface_fraction_t,
            spark_active_mask_field=spark_active_mask_t.to(torch.float32),
            spark_interface_mask_field=spark_interface_mask_t.to(torch.float32),
            **normal_form_step_payload,
        )

    det_g, sqrt_g, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
    I_cont, I_cont_mass_t = update_continuous_identity(I_cont, C, spark_soft, sqrt_g, dt)
    I_tensor, n_active, I_sum, closure_state = step_closure(
        C, I_tensor, n_active, spark_mask, spark_soft, sqrt_g, dt, step_counter, I_cont_mass_t
    )
    _hook(
        "post_closure",
        n_active=n_active,
        closure_births=closure_state["n_new_t"],
        closure_prunes=closure_state.get("n_pruned_t", torch.tensor(0.0, device=device)),
        I_cap_scale_step=closure_state["i_cap_scale_t"],
        I_cap_severity_step=closure_state["i_cap_severity_t"],
        I_birth_gate_pressure_step=closure_state["i_birth_gate_pressure_t"],
        homeostat_sat_severity_step=domain_state["homeostat_saturation_frac_step_t"],
        domain_scale_cap_severity_step=domain_state["cap_hit_t"],
        metric_reg_severity_mean_step=guard_state.get("metric_reg_severity_mean_step", 0.0),
        metric_reg_severity_p95_step=guard_state.get("metric_reg_severity_p95_step", 0.0),
        metric_reg_fallback_frac_step=guard_state.get("metric_reg_fallback_frac_step", 0.0),
        K_reg_severity_mean_step=guard_state.get("K_reg_severity_mean_step", 0.0),
        K_reg_severity_p95_step=guard_state.get("K_reg_severity_p95_step", 0.0),
        eig_shift_rel_mean_step=guard_state.get("eig_shift_rel_mean_step", 0.0),
        eig_shift_rel_max_step=guard_state.get("eig_shift_rel_max_step", 0.0),
    )
    if readback_hooks.enabled:
        missing = readback_hooks.missing_for_step(step_counter, include_closure=True)
        if missing and len(hook_missing_steps) < 20:
            hook_missing_steps.append((step_counter, missing))
    mass = torch.sum(C * sqrt_g) * dx * dy
    if closure_mode == "off":
        collapse_score_mean_t, collapse_score_max_t = compute_continuous_collapse_scores(I_cont)
    else:
        collapse_score_mean_t, collapse_score_max_t = compute_intrinsic_collapse_scores(I_tensor, n_active, sqrt_g)

    # Identity diagnostics
    if I_sum is not None:
        I_total = I_cont + I_sum
        I_mass = torch.sum(I_total * sqrt_g) * dx * dy
    else:
        I_total = I_cont
        I_mass = torch.sum(I_cont * sqrt_g) * dx * dy
    I_cont_mass_value = float(I_cont_mass_t.item())
    I_mass_value = I_mass.item() if isinstance(I_mass, torch.Tensor) else float(I_mass)
    spark_proxy_band = (spark_soft > 0.5).to(torch.float32)
    spark_proxy_band_mass = torch.sum(spark_proxy_band)
    identity_proxy_band_ratio_t = (
        torch.sum(I_total * spark_proxy_band) / (spark_proxy_band_mass + eps)
    ) / (torch.mean(I_total) + eps)
    coherence_conservation_error_t = torch.abs((mass - target_mass0_value) / (abs(target_mass0_value) + eps))
    coherence_projection_applied_t = torch.tensor(1.0, device=device)

    last_dt = float(dt)
    last_mass = float(mass.item())
    last_I_mass = I_mass_value
    last_collapse_score_mean = float(collapse_score_mean_t.item())
    last_collapse_score_max = float(collapse_score_max_t.item())
    last_event_state = event_state
    last_closure_state = closure_state
    if operator_diagnostics and (step_counter % operator_diag_interval == 0):
        last_operator_state = operator_state
    elif not operator_diagnostics:
        last_operator_state = _zero_operator_state()
    last_domain_state = domain_state
    homeostat_enabled_hist.append(float(domain_state["homeostat_enabled_t"].item()))
    homeostat_action_hist.append(float(domain_state["homeostat_action_t"].item()))
    homeostat_error_hist.append(float(domain_state["homeostat_error_t"].item()))
    homeostat_scale_policy_hist.append(float(domain_state["scale_policy_t"].item()))
    homeostat_scale_used_hist.append(float(domain_state["scale_t"].item()))
    homeostat_scale_ratio_hist.append(float(domain_state["scale_ratio_t"].item()))
    homeostat_cap_used_hist.append(float(domain_state["homeostat_cap_used_t"].item()))
    homeostat_saturation_hist.append(float(domain_state["homeostat_saturation_frac_step_t"].item()))
    homeostat_cap_hit_hist.append(float(domain_state["cap_hit_t"].item()))
    homeostat_sat_severity_hist.append(float(domain_state["homeostat_saturation_frac_step_t"].item()))
    domain_scale_cap_severity_hist.append(float(domain_state["cap_hit_t"].item()))
    homeostat_outside_domain_l1_hist.append(float(domain_state["homeostat_outside_domain_l1_t"].item()))
    homeostat_measure_hist.append(float(domain_state["homeostat_measure_t"].item()))
    homeostat_setpoint_hist.append(float(domain_state["homeostat_setpoint_t"].item()))
    spark_proxy_direct_force_l1_hist.append(float(spark_proxy_direct_force_l1_t.item()))
    spark_proxy_direct_force_abs_max_hist.append(float(spark_proxy_direct_force_abs_max_t.item()))
    spark_proxy_pixels_hist.append(float(event_state["spark_pixels_t"].item()))
    spark_proxy_score_mean_hist.append(float(event_state["spark_score_mean_t"].item()))
    spark_proxy_score_max_hist.append(float(event_state["spark_score_max_t"].item()))
    spark_proxy_active_step_hist.append(1.0 if float(event_state["spark_pixels_t"].item()) > 0.0 else 0.0)
    spark_proxy_interface_concentration_hist.append(float(spark_proxy_interface_concentration_t.item()))
    n_active_step_hist.append(float(n_active))
    I_mass_step_hist.append(float(I_mass_value))
    I_cont_mass_step_hist.append(float(I_cont_mass_value))
    closure_births_step_hist.append(float(closure_state["n_new_t"].item()))
    closure_prunes_step_hist.append(float(closure_state.get("n_pruned_t", torch.tensor(0.0, device=device)).item()))
    coherence_conservation_error_hist.append(float(coherence_conservation_error_t.item()))
    coherence_projection_applied_step_hist.append(float(coherence_projection_applied_t.item()))
    identity_proxy_band_ratio_hist.append(float(identity_proxy_band_ratio_t.item()))
    v_guard_radius_hist.append(float(guard_state.get("v_guard_radius_step", 0.0)))
    v_guard_nonfinite_input_frac_hist.append(float(guard_state.get("v_guard_nonfinite_input_frac_step", 0.0)))
    v_guard_floor_active_hist.append(1.0 if bool(guard_state.get("v_guard_floor_active_step", False)) else 0.0)
    v_guard_scale_mean_hist.append(float(guard_state.get("v_guard_scale_mean_step", 1.0)))
    v_guard_scale_p95_hist.append(float(guard_state.get("v_guard_scale_p95_step", 1.0)))
    v_guard_severity_mean_hist.append(float(guard_state.get("v_guard_severity_mean_step", 0.0)))
    v_guard_severity_p95_hist.append(float(guard_state.get("v_guard_severity_p95_step", 0.0)))
    j_guard_scale_mean_hist.append(float(guard_state.get("J_guard_scale_mean_step", 1.0)))
    j_guard_scale_p95_hist.append(float(guard_state.get("J_guard_scale_p95_step", 1.0)))
    j_guard_severity_mean_hist.append(float(guard_state.get("J_guard_severity_mean_step", 0.0)))
    j_guard_severity_p95_hist.append(float(guard_state.get("J_guard_severity_p95_step", 0.0)))
    dt_adv_fallback_used_hist.append(1.0 if bool(guard_state.get("dt_adv_fallback_used_step", False)) else 0.0)
    c_emergency_fallback_frac_hist.append(float(guard_state.get("C_emergency_fallback_frac_step", 0.0)))
    c_emergency_fallback_severity_hist.append(float(guard_state.get("C_emergency_fallback_severity_step", 0.0)))
    metric_reg_severity_mean_step_hist.append(float(guard_state.get("metric_reg_severity_mean_step", 0.0)))
    metric_reg_severity_p95_step_hist.append(float(guard_state.get("metric_reg_severity_p95_step", 0.0)))
    metric_reg_fallback_frac_step_hist.append(float(guard_state.get("metric_reg_fallback_frac_step", 0.0)))
    k_reg_severity_mean_step_hist.append(float(guard_state.get("K_reg_severity_mean_step", 0.0)))
    k_reg_severity_p95_step_hist.append(float(guard_state.get("K_reg_severity_p95_step", 0.0)))
    eig_shift_rel_mean_step_hist.append(float(guard_state.get("eig_shift_rel_mean_step", 0.0)))
    eig_shift_rel_max_step_hist.append(float(guard_state.get("eig_shift_rel_max_step", 0.0)))
    i_cap_severity_hist.append(float(closure_state.get("i_cap_severity_t", torch.tensor(0.0, device=device)).item()))
    i_birth_gate_pressure_hist.append(float(closure_state.get("i_birth_gate_pressure_t", torch.tensor(0.0, device=device)).item()))
    fallback_triggered_step_hist.append(1.0 if bool(guard_state.get("fallback_triggered_step", False)) else 0.0)
    c_primary_upper_clip_applied_hist.append(
        1.0 if bool(guard_state.get("C_primary_upper_clip_applied_step", False)) else 0.0
    )
    if NORMAL_FORM_WITNESS_ENABLED:
        sampled = bool(normal_form_step_payload.get("normal_form_witness_sampled"))
        normal_form_witness_sampled_step_hist.append(1.0 if sampled else 0.0)
        if sampled:
            normal_form_authoritative_candidate_count_step_hist.append(
                float(normal_form_step_payload.get("normal_form_authoritative_candidate_count") or 0.0)
            )
            normal_form_comparison_candidate_count_step_hist.append(
                float(normal_form_step_payload.get("normal_form_comparison_candidate_count") or 0.0)
            )
            normal_form_authoritative_fit_ok_step_hist.append(
                1.0 if bool(normal_form_step_payload.get("normal_form_authoritative_fit_ok")) else 0.0
            )
            normal_form_comparison_fit_ok_step_hist.append(
                1.0 if bool(normal_form_step_payload.get("normal_form_comparison_fit_ok")) else 0.0
            )
            if normal_form_step_payload.get("normal_form_mu_sign_mismatch") is not None:
                normal_form_mu_sign_mismatch_step_hist.append(
                    1.0 if bool(normal_form_step_payload.get("normal_form_mu_sign_mismatch")) else 0.0
                )
            if isinstance(normal_form_step_payload.get("normal_form_best_candidate_distance_px"), (int, float)):
                normal_form_best_candidate_distance_step_hist.append(
                    float(normal_form_step_payload.get("normal_form_best_candidate_distance_px") or 0.0)
                )
            if bool(normal_form_step_payload.get("normal_form_sigma080_reducer_sampled")):
                normal_form_sigma080_candidate_present_step_hist.append(
                    1.0 if bool(normal_form_step_payload.get("normal_form_sigma080_candidate_present")) else 0.0
                )
                normal_form_sigma080_fit_ok_step_hist.append(
                    1.0 if bool(normal_form_step_payload.get("normal_form_sigma080_fit_ok")) else 0.0
                )
                normal_form_sigma080_mu_positive_step_hist.append(
                    1.0 if bool(normal_form_step_payload.get("normal_form_sigma080_mu_positive")) else 0.0
                )
    if APPENDIX_C_EVENT_ENABLED:
        event_status = str(normal_form_step_payload.get("appendix_c_event_status") or "none")
        event_reason = str(normal_form_step_payload.get("appendix_c_event_reason") or "")
        event_action = str(normal_form_step_payload.get("appendix_c_event_runtime_action") or "none")
        event_sampled = bool(normal_form_step_payload.get("normal_form_witness_sampled"))
        appendix_c_event_sampled_step_hist.append(1.0 if event_sampled else 0.0)
        appendix_c_event_candidate_step_hist.append(1.0 if event_status == "candidate" else 0.0)
        appendix_c_event_positive_step_hist.append(
            1.0 if event_status == "semantic_event_report_only" else 0.0
        )
        appendix_c_event_emit_only_action_step_hist.append(1.0 if event_action == "emit_only" else 0.0)
        appendix_c_event_status_step_hist.append(event_status)
        appendix_c_event_reason_step_hist.append(event_reason)
    if APPENDIX_C_ACTION_ENABLED:
        action_status = str(normal_form_step_payload.get("appendix_c_action_status") or "none")
        action_reason = str(normal_form_step_payload.get("appendix_c_action_reason") or "")
        action_runtime = str(normal_form_step_payload.get("appendix_c_action_runtime_action") or "none")
        action_packet_admissible = bool(normal_form_step_payload.get("appendix_c_action_packet_admissible"))
        appendix_c_action_candidate_step_hist.append(1.0 if action_status == "candidate" else 0.0)
        appendix_c_action_positive_step_hist.append(
            1.0 if action_status in ("bifurcation_preview_only", "bifurcation_seedable_only") else 0.0
        )
        appendix_c_action_preview_action_step_hist.append(
            1.0 if action_runtime == "bifurcation_preview_only" else 0.0
        )
        appendix_c_action_seedable_action_step_hist.append(
            1.0 if action_runtime == "bifurcation_seedable_only" else 0.0
        )
        appendix_c_action_packet_admissible_step_hist.append(1.0 if action_packet_admissible else 0.0)
        appendix_c_action_status_step_hist.append(action_status)
        appendix_c_action_reason_step_hist.append(action_reason)
    if APPENDIX_C_INSTRUMENTATION_ENABLED:
        inst_status = str(normal_form_step_payload.get("appendix_c_instrumentation_status") or "none")
        inst_reason = str(normal_form_step_payload.get("appendix_c_instrumentation_reason") or "")
        inst_class = str(
            normal_form_step_payload.get("appendix_c_instrumentation_observer_agreement_class") or "agreement"
        )
        inst_path = str(
            normal_form_step_payload.get("appendix_c_instrumentation_validation_path")
            or APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH
        )
        appendix_c_instrumentation_sampled_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("normal_form_witness_sampled")) else 0.0
        )
        appendix_c_instrumentation_dual_track_step_hist.append(
            1.0
            if bool(normal_form_step_payload.get("appendix_c_instrumentation_legacy_observer_emitted"))
            and bool(normal_form_step_payload.get("appendix_c_instrumentation_split_aware_observer_emitted"))
            else 0.0
        )
        appendix_c_instrumentation_divergence_reported_step_hist.append(
            1.0 if inst_status == "divergence_reported" else 0.0
        )
        appendix_c_instrumentation_acceptance_eligible_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("appendix_c_instrumentation_acceptance_eligible")) else 0.0
        )
        appendix_c_instrumentation_authoritative_case_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("appendix_c_instrumentation_authoritative_case")) else 0.0
        )
        appendix_c_instrumentation_probe_case_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("appendix_c_instrumentation_non_authoritative_probe_case")) else 0.0
        )
        appendix_c_instrumentation_status_step_hist.append(inst_status)
        appendix_c_instrumentation_reason_step_hist.append(inst_reason)
        appendix_c_instrumentation_agreement_class_step_hist.append(inst_class)
        appendix_c_instrumentation_validation_path_step_hist.append(inst_path)
        appendix_c_instrumentation_route_status_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_instrumentation_route_semantics_status") or "preserved")
        )
        appendix_c_instrumentation_window_status_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_instrumentation_window_semantics_status") or "preserved")
        )
        appendix_c_instrumentation_topology_status_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_instrumentation_topology_semantics_status") or "preserved")
        )
        appendix_c_instrumentation_blocked_status_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_instrumentation_blocked_semantics_status") or "preserved")
        )
        appendix_c_instrumentation_divergence_report_id_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_instrumentation_observer_divergence_report_id") or "")
        )
    if APPENDIX_C_SPLIT_ENABLED:
        split_status = str(normal_form_step_payload.get("appendix_c_split_status") or "none")
        split_reason = str(normal_form_step_payload.get("appendix_c_split_reason") or "")
        split_runtime = str(normal_form_step_payload.get("appendix_c_split_runtime_action") or "none")
        split_prepare_hash = str(normal_form_step_payload.get("appendix_c_split_prepare_hash") or "")
        split_event_id = str(normal_form_step_payload.get("appendix_c_split_event_id") or "")
        appendix_c_split_candidate_step_hist.append(1.0 if split_status == "candidate" else 0.0)
        appendix_c_split_execution_eligible_step_hist.append(
            1.0 if split_status == "execution_eligible" else 0.0
        )
        appendix_c_split_prepare_action_step_hist.append(
            1.0 if split_runtime == "split_execution_prepare_only" else 0.0
        )
        appendix_c_split_execute_action_step_hist.append(1.0 if split_runtime == "execute_split" else 0.0)
        appendix_c_split_status_step_hist.append(split_status)
        appendix_c_split_reason_step_hist.append(split_reason)
        appendix_c_split_prepare_hash_step_hist.append(split_prepare_hash)
        appendix_c_split_event_id_step_hist.append(split_event_id)
        appendix_c_split_fail_closed_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("appendix_c_split_fail_closed")) else 0.0
        )
        appendix_c_split_committed_support_budget_used_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_split_committed_support_budget_used") or 0.0)
        )
        appendix_c_split_committed_daughter_count_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_split_committed_daughter_count") or 0.0)
        )
        appendix_c_split_cumulative_support_budget_used_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_split_cumulative_support_budget_used") or 0.0)
        )
        appendix_c_split_cumulative_daughter_count_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_split_cumulative_daughter_count") or 0.0)
        )
    if APPENDIX_C_SPLIT_FEEDBACK_ENABLED:
        appendix_c_split_feedback_active_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("appendix_c_split_feedback_active")) else 0.0
        )
        appendix_c_split_feedback_fail_closed_step_hist.append(
            1.0 if bool(normal_form_step_payload.get("appendix_c_split_feedback_fail_closed")) else 0.0
        )
        appendix_c_split_feedback_activation_step_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_split_feedback_activation_step") or 0.0)
        )
        appendix_c_split_feedback_owner_mask_digest_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_split_feedback_owner_mask_digest") or "")
        )
        appendix_c_split_feedback_daughter_footprint_digest_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_split_feedback_daughter_footprint_digest") or "")
        )
        appendix_c_split_feedback_coefficient_map_digest_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_split_feedback_coefficient_map_digest") or "")
        )
        appendix_c_split_feedback_core_coupling_applied_step_hist.append(
            1.0
            if bool(normal_form_step_payload.get("appendix_c_split_feedback_core_coupling_applied"))
            else 0.0
        )
        appendix_c_split_feedback_core_coefficient_mean_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_split_feedback_core_coefficient_mean") or 1.0)
        )
        appendix_c_local_c_polarity_probe_applied_step_hist.append(
            1.0
            if bool(normal_form_step_payload.get("appendix_c_local_c_polarity_probe_applied"))
            else 0.0
        )
        appendix_c_local_c_polarity_probe_delta_l1_step_hist.append(
            float(normal_form_step_payload.get("appendix_c_local_c_polarity_probe_delta_l1") or 0.0)
        )
        appendix_c_local_c_polarity_probe_delta_abs_max_step_hist.append(
            float(
                normal_form_step_payload.get("appendix_c_local_c_polarity_probe_delta_abs_max")
                or 0.0
            )
        )
        appendix_c_local_c_polarity_probe_support_digest_step_hist.append(
            str(normal_form_step_payload.get("appendix_c_local_c_polarity_probe_support_digest") or "")
        )

    # Snapshot storage - immediate CPU transfer + optional disk stream
    if HEADLESS_MODE and snapshot_frame:
        nonlocal_mean_val, nonlocal_rms_val = compute_nonlocal_diagnostics(C)
        operator_detK_mean_val = float(last_operator_state["detK_mean_t"].item())
        operator_detK_min_val = float(last_operator_state["detK_min_t"].item())
        operator_condK_mean_val = float(last_operator_state["condK_mean_t"].item())
        operator_condK_max_val = float(last_operator_state["condK_max_t"].item())
        operator_detg_mean_val = float(last_operator_state["detg_mean_t"].item())
        operator_detg_min_val = float(last_operator_state["detg_min_t"].item())
        operator_g_drift_rms_val = float(last_operator_state["g_drift_rms_t"].item())
        operator_degeneracy_detK_frac_val = float(last_operator_state["degeneracy_detK_frac_t"].item())
        operator_degeneracy_condK_frac_val = float(last_operator_state["degeneracy_condK_frac_t"].item())
        operator_degeneracy_detg_frac_val = float(last_operator_state["degeneracy_detg_frac_t"].item())
        domain_applied_val = float(last_domain_state["applied_t"].item())
        domain_scale_val = float(last_domain_state["scale_t"].item())
        domain_pressure_val = float(last_domain_state["pressure_t"].item())
        domain_mass_before_val = float(last_domain_state["mass_before_t"].item())
        domain_mass_after_val = float(last_domain_state["mass_after_t"].item())
        domain_mass_rel_error_val = float(last_domain_state["mass_rel_error_t"].item())
        domain_mass_target_rel_error_val = float(last_domain_state["mass_target_rel_error_t"].item())
        domain_I_mass_before_val = float(last_domain_state["I_mass_before_t"].item())
        domain_I_mass_after_val = float(last_domain_state["I_mass_after_t"].item())
        domain_I_mass_rel_error_val = float(last_domain_state["I_mass_rel_error_t"].item())
        snap_mgr.add_snapshot(
            step=step_counter,
            C=C, sqrt_g=sqrt_g, spark_mask=spark_mask, spark_soft=spark_soft,
            dt_val=dt, mass_val=mass.item(),
            I_mass_val=I_mass_value,
            n_active_val=n_active,
            spark_score_mean_val=event_state["spark_score_mean_t"].item(),
            spark_score_max_val=event_state["spark_score_max_t"].item(),
            collapse_score_mean_val=collapse_score_mean_t.item(),
            collapse_score_max_val=collapse_score_max_t.item(),
            closure_birth_score_val=closure_state["birth_score_t"].item(),
            closure_sparks_factor_val=closure_state["sparks_factor_t"].item(),
            closure_mass_factor_val=closure_state["mass_factor_t"].item(),
            closure_slots_factor_val=closure_state["slots_factor_t"].item(),
            closure_interval_factor_val=closure_state["interval_factor_t"].item(),
            closure_births_val=closure_state["n_new_t"].item(),
            nonlocal_term_mean_val=nonlocal_mean_val,
            nonlocal_term_rms_val=nonlocal_rms_val,
            operator_detK_mean_val=operator_detK_mean_val,
            operator_detK_min_val=operator_detK_min_val,
            operator_condK_mean_val=operator_condK_mean_val,
            operator_condK_max_val=operator_condK_max_val,
            operator_detg_mean_val=operator_detg_mean_val,
            operator_detg_min_val=operator_detg_min_val,
            operator_g_drift_rms_val=operator_g_drift_rms_val,
            operator_degeneracy_detK_frac_val=operator_degeneracy_detK_frac_val,
            operator_degeneracy_condK_frac_val=operator_degeneracy_condK_frac_val,
            operator_degeneracy_detg_frac_val=operator_degeneracy_detg_frac_val,
            domain_applied_val=domain_applied_val,
            domain_scale_val=domain_scale_val,
            domain_pressure_val=domain_pressure_val,
            domain_mass_before_val=domain_mass_before_val,
            domain_mass_after_val=domain_mass_after_val,
            domain_mass_rel_error_val=domain_mass_rel_error_val,
            domain_mass_target_rel_error_val=domain_mass_target_rel_error_val,
            domain_I_mass_before_val=domain_I_mass_before_val,
            domain_I_mass_after_val=domain_I_mass_after_val,
            domain_I_mass_rel_error_val=domain_I_mass_rel_error_val,
        )

    # Update diagnostics on sampled frames (rendering) or snapshot frames (headless)
    if (not HEADLESS_MODE and sampled_frame) or (HEADLESS_MODE and snapshot_frame):
        dt_hist.append(dt)
        mass_hist.append(mass.item())
        ids_hist.append(n_active)
        I_mass_hist.append(I_mass_value)
        closure_birth_score_hist.append(closure_state["birth_score_t"].item())
        closure_sparks_factor_hist.append(closure_state["sparks_factor_t"].item())
        closure_mass_factor_hist.append(closure_state["mass_factor_t"].item())
        closure_slots_factor_hist.append(closure_state["slots_factor_t"].item())
        closure_interval_factor_hist.append(closure_state["interval_factor_t"].item())
        closure_births_hist.append(closure_state["n_new_t"].item())

    # Update visualizations only on render frames
    if render_now:
        if USE_VISPY and viewer is not None:
            viewer.update_images(
                C.cpu().detach().numpy(),
                sqrt_g.cpu().detach().numpy(),
                spark_mask.cpu().detach().numpy()
            )
            viewer.update_diagnostics(
                float(dt),
                float(mass.item()),
                float(I_mass.item() if isinstance(I_mass, torch.Tensor) else I_mass),
                int(n_active)
            )
        else:
            c_np = C.cpu().detach().T.numpy()
            sqrt_np = sqrt_g.cpu().detach().T.numpy()
            imC.set_data(c_np)
            c_frame_min, c_frame_max = _robust_range_from_array(c_np, q_low=0.005, q_high=0.995)
            c_frame_min = min(float(C_min), c_frame_min)
            imC.set_clim(c_frame_min, c_frame_max)

            imG.set_data(sqrt_np)
            sqrt_min, sqrt_max = _robust_range_from_array(sqrt_np, q_low=0.01, q_high=0.99)
            imG.set_clim(sqrt_min, sqrt_max)

            imS.set_data(spark_mask.cpu().detach().T.numpy())

            # Update quiver with velocity field (only on render frames)
            vx = vu[::step_skip, ::step_skip].cpu().detach().numpy()
            vy = vv[::step_skip, ::step_skip].cpu().detach().numpy()
            vx = np.nan_to_num(vx, nan=0.0, posinf=0.0, neginf=0.0)
            vy = np.nan_to_num(vy, nan=0.0, posinf=0.0, neginf=0.0)
            quiv.set_UVC(vx, vy)

    n = len(dt_hist)

    # Update plot lines and title only on render frames (matplotlib path)
    if render_now and (not USE_VISPY):
        # dt plot updates
        line_dt.set_data(range(n), dt_hist)
        ax_dt.set_xlim(0, max(10, n))
        ax_dt.set_ylim(0, max(dt_hist)*1.1 if dt_hist else 1)

        # mass plots (C mass + identity total mass)
        line_mass.set_data(range(n), mass_hist)
        line_Imass.set_data(range(n), I_mass_hist)
        ax_mass.set_xlim(0, max(10, n))

        if mass_hist and I_mass_hist:
            y_min = min(mass_hist + I_mass_hist)
            y_max = max(mass_hist + I_mass_hist)
            ax_mass.set_ylim(y_min*0.99, y_max*1.01)

        # identities count plot
        line_ids.set_data(range(n), ids_hist)
        ax_ids.set_xlim(0, max(10, n))
        ax_ids.set_ylim(0, max(1, max(ids_hist)+1) if ids_hist else 1)

        title.set_text(
            f"step={step_counter}  dt={dt:.3e}  mass={mass.item():.4f}  "
            f"I_mass={I_mass.item() if isinstance(I_mass, torch.Tensor) else I_mass:.4f}  ids={n_active}"
        )

    if USE_VISPY and not HEADLESS_MODE:
        # VisPy timer callback does not use a return value.
        return []

    return [imC, imG, imS, quiv, line_dt, line_mass, line_Imass, line_ids, title]

if not HEADLESS_MODE:
    if USE_VISPY:
        # VisPy handles its own event loop; keep stepping via the update callback
        from vispy import app
        timer = app.Timer(interval=0, connect=lambda ev: update(ev.count), start=True)
        app.run()
    else:
        anim = FuncAnimation(fig, update, interval=60, blit=False, cache_frame_data=False)
        plt.tight_layout()
        plt.show()
else:
    # Save initial state as step 0 so headless snapshots are 0, N, 2N, ...
    if snap_mgr.has_data() is False:
        _maybe_export_p29_native_c_checkpoint(0, C)
        initial_spark_mask, initial_event_state, initial_spark_soft = step_events(C, g_xx, g_xy, g_yy, step=0)
        initial_mass = torch.sum(C * sqrt_g0) * dx * dy
        initial_I_mass = float((torch.sum(I_cont * sqrt_g0) * dx * dy).item())
        initial_collapse_score_mean_t, initial_collapse_score_max_t = compute_intrinsic_collapse_scores(I_tensor, n_active, sqrt_g0)
        initial_nonlocal_mean, initial_nonlocal_rms = compute_nonlocal_diagnostics(C)
        zero_closure = 0.0
        zero_operator = 0.0
        zero_domain = 0.0
        snap_mgr.add_snapshot(
            step=0,
            C=C, sqrt_g=sqrt_g0, spark_mask=initial_spark_mask, spark_soft=initial_spark_soft,
            dt_val=0.0, mass_val=float(initial_mass.item()),
            I_mass_val=initial_I_mass, n_active_val=n_active,
            spark_score_mean_val=float(initial_event_state["spark_score_mean_t"].item()),
            spark_score_max_val=float(initial_event_state["spark_score_max_t"].item()),
            collapse_score_mean_val=float(initial_collapse_score_mean_t.item()),
            collapse_score_max_val=float(initial_collapse_score_max_t.item()),
            closure_birth_score_val=zero_closure,
            closure_sparks_factor_val=zero_closure,
            closure_mass_factor_val=zero_closure,
            closure_slots_factor_val=zero_closure,
            closure_interval_factor_val=zero_closure,
            closure_births_val=zero_closure,
            nonlocal_term_mean_val=initial_nonlocal_mean,
            nonlocal_term_rms_val=initial_nonlocal_rms,
            operator_detK_mean_val=zero_operator,
            operator_detK_min_val=zero_operator,
            operator_condK_mean_val=zero_operator,
            operator_condK_max_val=zero_operator,
            operator_detg_mean_val=zero_operator,
            operator_detg_min_val=zero_operator,
            operator_g_drift_rms_val=zero_operator,
            operator_degeneracy_detK_frac_val=zero_operator,
            operator_degeneracy_condK_frac_val=zero_operator,
            operator_degeneracy_detg_frac_val=zero_operator,
            domain_applied_val=zero_domain,
            domain_scale_val=1.0,
            domain_pressure_val=zero_domain,
            domain_mass_before_val=float(initial_mass.item()),
            domain_mass_after_val=float(initial_mass.item()),
            domain_mass_rel_error_val=zero_domain,
            domain_mass_target_rel_error_val=zero_domain,
            domain_I_mass_before_val=zero_domain,
            domain_I_mass_after_val=zero_domain,
            domain_I_mass_rel_error_val=zero_domain,
        )
        # Keep diagnostic histories aligned with snapshots from step 0
        dt_hist.append(0.0)
        mass_hist.append(float(initial_mass.item()))
        ids_hist.append(n_active)
        I_mass_hist.append(initial_I_mass)

    for frame in range(HEADLESS_STEPS):
        update(frame)
        _maybe_export_p29_native_c_checkpoint(step_counter, C)

    if step_counter > 0 and (not snap_mgr.steps or snap_mgr.steps[-1] != step_counter):
        final_spark_mask, _, final_spark_soft = step_events(C, g_xx, g_xy, g_yy, step_counter)
        _, final_sqrt_g, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
        final_nonlocal_mean, final_nonlocal_rms = compute_nonlocal_diagnostics(C)
        snap_mgr.add_snapshot(
            step=step_counter,
            C=C, sqrt_g=final_sqrt_g, spark_mask=final_spark_mask, spark_soft=final_spark_soft,
            dt_val=last_dt, mass_val=last_mass,
            I_mass_val=last_I_mass, n_active_val=n_active,
            spark_score_mean_val=float(last_event_state["spark_score_mean_t"].item()),
            spark_score_max_val=float(last_event_state["spark_score_max_t"].item()),
            collapse_score_mean_val=last_collapse_score_mean,
            collapse_score_max_val=last_collapse_score_max,
            closure_birth_score_val=float(last_closure_state["birth_score_t"].item()),
            closure_sparks_factor_val=float(last_closure_state["sparks_factor_t"].item()),
            closure_mass_factor_val=float(last_closure_state["mass_factor_t"].item()),
            closure_slots_factor_val=float(last_closure_state["slots_factor_t"].item()),
            closure_interval_factor_val=float(last_closure_state["interval_factor_t"].item()),
            closure_births_val=float(last_closure_state["n_new_t"].item()),
            nonlocal_term_mean_val=final_nonlocal_mean,
            nonlocal_term_rms_val=final_nonlocal_rms,
            operator_detK_mean_val=float(last_operator_state["detK_mean_t"].item()),
            operator_detK_min_val=float(last_operator_state["detK_min_t"].item()),
            operator_condK_mean_val=float(last_operator_state["condK_mean_t"].item()),
            operator_condK_max_val=float(last_operator_state["condK_max_t"].item()),
            operator_detg_mean_val=float(last_operator_state["detg_mean_t"].item()),
            operator_detg_min_val=float(last_operator_state["detg_min_t"].item()),
            operator_g_drift_rms_val=float(last_operator_state["g_drift_rms_t"].item()),
            operator_degeneracy_detK_frac_val=float(last_operator_state["degeneracy_detK_frac_t"].item()),
            operator_degeneracy_condK_frac_val=float(last_operator_state["degeneracy_condK_frac_t"].item()),
            operator_degeneracy_detg_frac_val=float(last_operator_state["degeneracy_detg_frac_t"].item()),
            domain_applied_val=float(last_domain_state["applied_t"].item()),
            domain_scale_val=float(last_domain_state["scale_t"].item()),
            domain_pressure_val=float(last_domain_state["pressure_t"].item()),
            domain_mass_before_val=float(last_domain_state["mass_before_t"].item()),
            domain_mass_after_val=float(last_domain_state["mass_after_t"].item()),
            domain_mass_rel_error_val=float(last_domain_state["mass_rel_error_t"].item()),
            domain_mass_target_rel_error_val=float(last_domain_state["mass_target_rel_error_t"].item()),
            domain_I_mass_before_val=float(last_domain_state["I_mass_before_t"].item()),
            domain_I_mass_after_val=float(last_domain_state["I_mass_after_t"].item()),
            domain_I_mass_rel_error_val=float(last_domain_state["I_mass_rel_error_t"].item()),
        )
        dt_hist.append(last_dt)
        mass_hist.append(last_mass)
        ids_hist.append(n_active)
        I_mass_hist.append(last_I_mass)

    if dt_hist:
        def _series_quantile(values, q):
            if not values:
                return None
            return float(np.quantile(np.asarray(values, dtype=np.float64), q))

        def _active_run_lengths(values, *, threshold=0.5):
            runs = []
            cur = 0
            for v in values:
                if float(v) > float(threshold):
                    cur += 1
                elif cur > 0:
                    runs.append(cur)
                    cur = 0
            if cur > 0:
                runs.append(cur)
            return runs

        dt_policy, dt_summary = _dt_policy_and_summary(dt_hist)
        steps_total = int(step_counter)
        homeostat_enabled_steps = int(sum(1 for v in homeostat_enabled_hist if v > 0.5))
        homeostat_engaged_steps = int(sum(1 for v in homeostat_action_hist if abs(v) > 1e-12))
        homeostat_saturation_steps = int(sum(1 for v in homeostat_saturation_hist if v > 0.5))
        homeostat_cap_hit_steps = int(sum(1 for v in homeostat_cap_hit_hist if v > 0.5))
        homeostat_enabled_fraction = (
            float(homeostat_enabled_steps) / float(steps_total) if steps_total > 0 else 0.0
        )
        homeostat_engaged_fraction = (
            float(homeostat_engaged_steps) / float(steps_total) if steps_total > 0 else 0.0
        )
        homeostat_saturation_fraction = (
            float(homeostat_saturation_steps) / float(homeostat_enabled_steps)
            if homeostat_enabled_steps > 0
            else 0.0
        )
        domain_cap_hit_fraction = (
            float(homeostat_cap_hit_steps) / float(homeostat_enabled_steps)
            if homeostat_enabled_steps > 0
            else 0.0
        )
        domain_cap_invalid = (
            domain_cap_hit_fraction > float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH)
        )
        saturation_invalid = (
            homeostat_saturation_fraction > float(HOMEOSTAT_SATURATION_INVALID_THRESH)
        )
        if domain_cap_invalid:
            homeostat_validity = "invalid_for_rc_claims"
            homeostat_invalid_reason = "domain_cap_hit"
        elif saturation_invalid:
            homeostat_validity = "invalid_for_rc_claims"
            homeostat_invalid_reason = "saturation"
        elif HOMEOSTAT_H2_REQUESTED and not HOMEOSTAT_H2_ENABLED:
            homeostat_validity = "warning"
            homeostat_invalid_reason = "balanced_not_implemented"
        else:
            homeostat_validity = "valid"
            homeostat_invalid_reason = None
        homeostat_sat_severity_mean = (
            float(np.mean(np.asarray(homeostat_sat_severity_hist, dtype=np.float64)))
            if homeostat_sat_severity_hist
            else 0.0
        )
        homeostat_sat_severity_p95 = _series_quantile(homeostat_sat_severity_hist, 0.95)
        if homeostat_sat_severity_p95 is None:
            homeostat_sat_severity_p95 = 0.0
        domain_scale_cap_severity_mean = (
            float(np.mean(np.asarray(domain_scale_cap_severity_hist, dtype=np.float64)))
            if domain_scale_cap_severity_hist
            else 0.0
        )
        domain_scale_cap_severity_p95 = _series_quantile(domain_scale_cap_severity_hist, 0.95)
        if domain_scale_cap_severity_p95 is None:
            domain_scale_cap_severity_p95 = 0.0
        spark_proxy_direct_force_l1_mean = (
            float(np.mean(np.asarray(spark_proxy_direct_force_l1_hist, dtype=np.float64)))
            if spark_proxy_direct_force_l1_hist
            else 0.0
        )
        spark_proxy_direct_force_l1_p95 = _series_quantile(spark_proxy_direct_force_l1_hist, 0.95)
        if spark_proxy_direct_force_l1_p95 is None:
            spark_proxy_direct_force_l1_p95 = 0.0
        spark_proxy_direct_force_abs_max_mean = (
            float(np.mean(np.asarray(spark_proxy_direct_force_abs_max_hist, dtype=np.float64)))
            if spark_proxy_direct_force_abs_max_hist
            else 0.0
        )
        spark_proxy_direct_force_abs_max_p95 = _series_quantile(spark_proxy_direct_force_abs_max_hist, 0.95)
        if spark_proxy_direct_force_abs_max_p95 is None:
            spark_proxy_direct_force_abs_max_p95 = 0.0
        spark_proxy_pixels_mean = (
            float(np.mean(np.asarray(spark_proxy_pixels_hist, dtype=np.float64)))
            if spark_proxy_pixels_hist
            else 0.0
        )
        spark_proxy_pixels_p95 = _series_quantile(spark_proxy_pixels_hist, 0.95)
        if spark_proxy_pixels_p95 is None:
            spark_proxy_pixels_p95 = 0.0
        spark_proxy_pixels_max = (
            max(spark_proxy_pixels_hist)
            if spark_proxy_pixels_hist
            else 0.0
        )
        spark_proxy_score_mean_mean = (
            float(np.mean(np.asarray(spark_proxy_score_mean_hist, dtype=np.float64)))
            if spark_proxy_score_mean_hist
            else 0.0
        )
        spark_proxy_score_max_mean = (
            float(np.mean(np.asarray(spark_proxy_score_max_hist, dtype=np.float64)))
            if spark_proxy_score_max_hist
            else 0.0
        )
        spark_proxy_active_step_fraction = (
            float(np.mean(np.asarray(spark_proxy_active_step_hist, dtype=np.float64)))
            if spark_proxy_active_step_hist
            else 0.0
        )
        spark_proxy_interface_concentration_mean = (
            float(np.mean(np.asarray(spark_proxy_interface_concentration_hist, dtype=np.float64)))
            if spark_proxy_interface_concentration_hist
            else 0.0
        )
        spark_proxy_interface_concentration_p95 = _series_quantile(
            spark_proxy_interface_concentration_hist, 0.95
        )
        if spark_proxy_interface_concentration_p95 is None:
            spark_proxy_interface_concentration_p95 = 0.0
        spark_proxy_active_run_lengths = _active_run_lengths(spark_proxy_active_step_hist)
        spark_proxy_active_run_count = int(len(spark_proxy_active_run_lengths))
        spark_proxy_active_run_length_mean = (
            float(np.mean(np.asarray(spark_proxy_active_run_lengths, dtype=np.float64)))
            if spark_proxy_active_run_lengths
            else 0.0
        )
        spark_proxy_active_run_length_max = (
            int(max(spark_proxy_active_run_lengths))
            if spark_proxy_active_run_lengths
            else 0
        )

        n_active_step_mean = (
            float(np.mean(np.asarray(n_active_step_hist, dtype=np.float64)))
            if n_active_step_hist
            else 0.0
        )
        n_active_step_p95 = _series_quantile(n_active_step_hist, 0.95)
        if n_active_step_p95 is None:
            n_active_step_p95 = 0.0
        n_active_step_max = (
            float(max(n_active_step_hist))
            if n_active_step_hist
            else 0.0
        )
        I_mass_step_mean = (
            float(np.mean(np.asarray(I_mass_step_hist, dtype=np.float64)))
            if I_mass_step_hist
            else 0.0
        )
        I_mass_step_p95 = _series_quantile(I_mass_step_hist, 0.95)
        if I_mass_step_p95 is None:
            I_mass_step_p95 = 0.0
        I_mass_step_max = (
            float(max(I_mass_step_hist))
            if I_mass_step_hist
            else 0.0
        )
        I_cont_mass_step_mean = (
            float(np.mean(np.asarray(I_cont_mass_step_hist, dtype=np.float64)))
            if I_cont_mass_step_hist
            else 0.0
        )
        I_cont_mass_step_p95 = _series_quantile(I_cont_mass_step_hist, 0.95)
        if I_cont_mass_step_p95 is None:
            I_cont_mass_step_p95 = 0.0
        I_cont_mass_step_max = (
            float(max(I_cont_mass_step_hist))
            if I_cont_mass_step_hist
            else 0.0
        )
        closure_births_step_total = (
            float(np.sum(np.asarray(closure_births_step_hist, dtype=np.float64)))
            if closure_births_step_hist
            else 0.0
        )
        closure_births_step_mean = (
            float(np.mean(np.asarray(closure_births_step_hist, dtype=np.float64)))
            if closure_births_step_hist
            else 0.0
        )
        closure_prunes_step_total = (
            float(np.sum(np.asarray(closure_prunes_step_hist, dtype=np.float64)))
            if closure_prunes_step_hist
            else 0.0
        )
        closure_prunes_step_mean = (
            float(np.mean(np.asarray(closure_prunes_step_hist, dtype=np.float64)))
            if closure_prunes_step_hist
            else 0.0
        )
        identity_proxy_band_ratio_mean = (
            float(np.mean(np.asarray(identity_proxy_band_ratio_hist, dtype=np.float64)))
            if identity_proxy_band_ratio_hist
            else 0.0
        )
        identity_proxy_band_ratio_p95 = _series_quantile(identity_proxy_band_ratio_hist, 0.95)
        if identity_proxy_band_ratio_p95 is None:
            identity_proxy_band_ratio_p95 = 0.0
        coherence_conservation_error_abs_mean = (
            float(np.mean(np.asarray(coherence_conservation_error_hist, dtype=np.float64)))
            if coherence_conservation_error_hist
            else 0.0
        )
        coherence_conservation_error_abs_p95 = _series_quantile(coherence_conservation_error_hist, 0.95)
        if coherence_conservation_error_abs_p95 is None:
            coherence_conservation_error_abs_p95 = 0.0
        coherence_conservation_error_abs_max = (
            float(max(coherence_conservation_error_hist))
            if coherence_conservation_error_hist
            else 0.0
        )
        coherence_projection_applied_fraction = (
            float(np.mean(np.asarray(coherence_projection_applied_step_hist, dtype=np.float64)))
            if coherence_projection_applied_step_hist
            else 0.0
        )

        v_guard_radius_mean = (
            float(np.mean(np.asarray(v_guard_radius_hist, dtype=np.float64)))
            if v_guard_radius_hist
            else float(V_GUARD_RADIUS_MIN)
        )
        v_guard_radius_p95 = _series_quantile(v_guard_radius_hist, 0.95)
        if v_guard_radius_p95 is None:
            v_guard_radius_p95 = float(V_GUARD_RADIUS_MIN)
        v_guard_nonfinite_input_frac_mean = (
            float(np.mean(np.asarray(v_guard_nonfinite_input_frac_hist, dtype=np.float64)))
            if v_guard_nonfinite_input_frac_hist
            else 0.0
        )
        v_guard_nonfinite_input_frac_p95 = _series_quantile(v_guard_nonfinite_input_frac_hist, 0.95)
        if v_guard_nonfinite_input_frac_p95 is None:
            v_guard_nonfinite_input_frac_p95 = 0.0
        v_guard_floor_active_frac = (
            float(np.mean(np.asarray(v_guard_floor_active_hist, dtype=np.float64)))
            if v_guard_floor_active_hist
            else 0.0
        )
        v_guard_scale_mean = (
            float(np.mean(np.asarray(v_guard_scale_mean_hist, dtype=np.float64)))
            if v_guard_scale_mean_hist
            else 1.0
        )
        v_guard_scale_p95 = _series_quantile(v_guard_scale_p95_hist, 0.95)
        if v_guard_scale_p95 is None:
            v_guard_scale_p95 = 1.0
        v_guard_severity_mean = float(1.0 - v_guard_scale_mean)
        v_guard_severity_p95 = float(1.0 - v_guard_scale_p95)

        j_guard_scale_mean = (
            float(np.mean(np.asarray(j_guard_scale_mean_hist, dtype=np.float64)))
            if j_guard_scale_mean_hist
            else 1.0
        )
        j_guard_scale_p95 = _series_quantile(j_guard_scale_p95_hist, 0.95)
        if j_guard_scale_p95 is None:
            j_guard_scale_p95 = 1.0
        j_guard_severity_mean = float(1.0 - j_guard_scale_mean)
        j_guard_severity_p95 = float(1.0 - j_guard_scale_p95)

        c_emergency_fallback_frac = (
            float(np.mean(np.asarray(c_emergency_fallback_frac_hist, dtype=np.float64)))
            if c_emergency_fallback_frac_hist
            else 0.0
        )
        c_emergency_fallback_severity_mean = (
            float(np.mean(np.asarray(c_emergency_fallback_severity_hist, dtype=np.float64)))
            if c_emergency_fallback_severity_hist
            else 0.0
        )
        c_emergency_fallback_severity_p95 = _series_quantile(c_emergency_fallback_severity_hist, 0.95)
        if c_emergency_fallback_severity_p95 is None:
            c_emergency_fallback_severity_p95 = 0.0
        fallback_triggered = bool(c_emergency_fallback_frac > 0.0)
        metric_reg_severity_mean = (
            float(np.mean(np.asarray(METRIC_REG_SEVERITY_SAMPLES, dtype=np.float64)))
            if METRIC_REG_SEVERITY_SAMPLES
            else 0.0
        )
        metric_reg_severity_p95 = _series_quantile(METRIC_REG_SEVERITY_SAMPLES, 0.95)
        if metric_reg_severity_p95 is None:
            metric_reg_severity_p95 = 0.0
        metric_reg_fallback_frac = (
            float(np.mean(np.asarray(METRIC_REG_FALLBACK_FRAC_SAMPLES, dtype=np.float64)))
            if METRIC_REG_FALLBACK_FRAC_SAMPLES
            else 0.0
        )
        fallback_triggered = bool(fallback_triggered or metric_reg_fallback_frac > 0.0)
        metric_reg_severity_step_mean = (
            float(np.mean(np.asarray(metric_reg_severity_mean_step_hist, dtype=np.float64)))
            if metric_reg_severity_mean_step_hist
            else 0.0
        )
        metric_reg_severity_step_p95 = _series_quantile(metric_reg_severity_p95_step_hist, 0.95)
        if metric_reg_severity_step_p95 is None:
            metric_reg_severity_step_p95 = 0.0
        metric_reg_fallback_frac_step_mean = (
            float(np.mean(np.asarray(metric_reg_fallback_frac_step_hist, dtype=np.float64)))
            if metric_reg_fallback_frac_step_hist
            else 0.0
        )
        k_reg_severity_mean = (
            float(np.mean(np.asarray(K_REG_SEVERITY_SAMPLES, dtype=np.float64)))
            if K_REG_SEVERITY_SAMPLES
            else 0.0
        )
        k_reg_severity_p95 = _series_quantile(K_REG_SEVERITY_SAMPLES, 0.95)
        if k_reg_severity_p95 is None:
            k_reg_severity_p95 = 0.0
        eig_shift_rel_mean = (
            float(np.mean(np.asarray(K_REG_EIG_SHIFT_REL_SAMPLES, dtype=np.float64)))
            if K_REG_EIG_SHIFT_REL_SAMPLES
            else 0.0
        )
        eig_shift_rel_max = (
            max(K_REG_EIG_SHIFT_REL_SAMPLES)
            if K_REG_EIG_SHIFT_REL_SAMPLES
            else 0.0
        )
        k_reg_severity_step_mean = (
            float(np.mean(np.asarray(k_reg_severity_mean_step_hist, dtype=np.float64)))
            if k_reg_severity_mean_step_hist
            else 0.0
        )
        k_reg_severity_step_p95 = _series_quantile(k_reg_severity_p95_step_hist, 0.95)
        if k_reg_severity_step_p95 is None:
            k_reg_severity_step_p95 = 0.0
        eig_shift_rel_step_mean = (
            float(np.mean(np.asarray(eig_shift_rel_mean_step_hist, dtype=np.float64)))
            if eig_shift_rel_mean_step_hist
            else 0.0
        )
        eig_shift_rel_step_max = (
            max(eig_shift_rel_max_step_hist)
            if eig_shift_rel_max_step_hist
            else 0.0
        )
        i_cap_severity_mean = (
            float(np.mean(np.asarray(i_cap_severity_hist, dtype=np.float64)))
            if i_cap_severity_hist
            else 0.0
        )
        i_cap_severity_p95 = _series_quantile(i_cap_severity_hist, 0.95)
        if i_cap_severity_p95 is None:
            i_cap_severity_p95 = 0.0
        i_birth_gate_pressure_mean = (
            float(np.mean(np.asarray(i_birth_gate_pressure_hist, dtype=np.float64)))
            if i_birth_gate_pressure_hist
            else 0.0
        )
        i_birth_gate_pressure_p95 = _series_quantile(i_birth_gate_pressure_hist, 0.95)
        if i_birth_gate_pressure_p95 is None:
            i_birth_gate_pressure_p95 = 0.0
        k_reg_trace_abs_ref_mean = (
            float(np.mean(np.asarray(K_REG_TRACE_ABS_REF_SAMPLES, dtype=np.float64)))
            if K_REG_TRACE_ABS_REF_SAMPLES
            else 0.0
        )
        k_reg_trace_abs_max_p95 = _series_quantile(K_REG_TRACE_ABS_MAX_SAMPLES, 0.95)
        if k_reg_trace_abs_max_p95 is None:
            k_reg_trace_abs_max_p95 = 0.0
        c_primary_upper_clip_applied_frac = (
            float(np.mean(np.asarray(c_primary_upper_clip_applied_hist, dtype=np.float64)))
            if c_primary_upper_clip_applied_hist
            else 0.0
        )
        dt_adv_fallback_fraction = (
            float(np.mean(np.asarray(dt_adv_fallback_used_hist, dtype=np.float64)))
            if dt_adv_fallback_used_hist
            else 0.0
        )
        rb_injection_tail = READBACK_INJECTION_NORM_STEP_SAMPLES[-200:] if READBACK_INJECTION_NORM_STEP_SAMPLES else []
        rb_injection_norm_tail200_mean = (
            float(np.mean(np.asarray(rb_injection_tail, dtype=np.float64)))
            if rb_injection_tail
            else 0.0
        )
        rb_injection_norm_tail200_p95 = _series_quantile(rb_injection_tail, 0.95)
        if rb_injection_norm_tail200_p95 is None:
            rb_injection_norm_tail200_p95 = 0.0
        rb_term_update_tail = (
            READBACK_TERM_UPDATE_NORM_STEP_SAMPLES[-200:] if READBACK_TERM_UPDATE_NORM_STEP_SAMPLES else []
        )
        rb_term_update_early = (
            READBACK_TERM_UPDATE_NORM_STEP_SAMPLES[:200] if READBACK_TERM_UPDATE_NORM_STEP_SAMPLES else []
        )
        rb_term_metric_update_norm_tail200_mean = (
            float(np.mean(np.asarray(rb_term_update_tail, dtype=np.float64)))
            if rb_term_update_tail
            else 0.0
        )
        rb_term_metric_update_norm_tail200_p95 = _series_quantile(rb_term_update_tail, 0.95)
        if rb_term_metric_update_norm_tail200_p95 is None:
            rb_term_metric_update_norm_tail200_p95 = 0.0
        rb_term_metric_update_norm_early200_mean = (
            float(np.mean(np.asarray(rb_term_update_early, dtype=np.float64)))
            if rb_term_update_early
            else 0.0
        )
        rb_term_metric_update_norm_early200_p95 = _series_quantile(rb_term_update_early, 0.95)
        if rb_term_metric_update_norm_early200_p95 is None:
            rb_term_metric_update_norm_early200_p95 = 0.0
        readback_delay_total = READBACK_DELAY_WARMUP_COUNT + READBACK_DELAY_ACTIVE_COUNT
        readback_delay_warmup_fraction = (
            float(READBACK_DELAY_WARMUP_COUNT) / float(readback_delay_total)
            if readback_delay_total > 0
            else 0.0
        )
        readback_delay_active_fraction = (
            float(READBACK_DELAY_ACTIVE_COUNT) / float(readback_delay_total)
            if readback_delay_total > 0
            else 0.0
        )
        normal_form_sampled_steps = int(
            round(float(np.sum(np.asarray(normal_form_witness_sampled_step_hist, dtype=np.float64))))
        ) if normal_form_witness_sampled_step_hist else 0
        normal_form_sampled_fraction = (
            float(normal_form_sampled_steps) / float(steps_total)
            if steps_total > 0
            else 0.0
        )
        normal_form_authoritative_fit_ok_fraction = (
            float(np.mean(np.asarray(normal_form_authoritative_fit_ok_step_hist, dtype=np.float64)))
            if normal_form_authoritative_fit_ok_step_hist
            else 0.0
        )
        normal_form_comparison_fit_ok_fraction = (
            float(np.mean(np.asarray(normal_form_comparison_fit_ok_step_hist, dtype=np.float64)))
            if normal_form_comparison_fit_ok_step_hist
            else 0.0
        )
        normal_form_authoritative_candidate_count_mean = (
            float(np.mean(np.asarray(normal_form_authoritative_candidate_count_step_hist, dtype=np.float64)))
            if normal_form_authoritative_candidate_count_step_hist
            else 0.0
        )
        normal_form_comparison_candidate_count_mean = (
            float(np.mean(np.asarray(normal_form_comparison_candidate_count_step_hist, dtype=np.float64)))
            if normal_form_comparison_candidate_count_step_hist
            else 0.0
        )
        normal_form_mu_sign_mismatch_fraction = (
            float(np.mean(np.asarray(normal_form_mu_sign_mismatch_step_hist, dtype=np.float64)))
            if normal_form_mu_sign_mismatch_step_hist
            else 0.0
        )
        normal_form_best_candidate_distance_mean_px = (
            float(np.mean(np.asarray(normal_form_best_candidate_distance_step_hist, dtype=np.float64)))
            if normal_form_best_candidate_distance_step_hist
            else 0.0
        )
        normal_form_sigma080_candidate_present_fraction = (
            float(np.mean(np.asarray(normal_form_sigma080_candidate_present_step_hist, dtype=np.float64)))
            if normal_form_sigma080_candidate_present_step_hist
            else 0.0
        )
        normal_form_sigma080_fit_ok_fraction = (
            float(np.mean(np.asarray(normal_form_sigma080_fit_ok_step_hist, dtype=np.float64)))
            if normal_form_sigma080_fit_ok_step_hist
            else 0.0
        )
        normal_form_sigma080_mu_positive_fraction = (
            float(np.mean(np.asarray(normal_form_sigma080_mu_positive_step_hist, dtype=np.float64)))
            if normal_form_sigma080_mu_positive_step_hist
            else 0.0
        )
        appendix_c_event_sampled_steps = int(
            round(float(np.sum(np.asarray(appendix_c_event_sampled_step_hist, dtype=np.float64))))
        ) if appendix_c_event_sampled_step_hist else 0
        appendix_c_event_sampled_fraction = (
            float(appendix_c_event_sampled_steps) / float(steps_total)
            if steps_total > 0
            else 0.0
        )
        appendix_c_event_candidate_fraction = (
            float(np.mean(np.asarray(appendix_c_event_candidate_step_hist, dtype=np.float64)))
            if appendix_c_event_candidate_step_hist
            else 0.0
        )
        appendix_c_event_positive_fraction = (
            float(np.mean(np.asarray(appendix_c_event_positive_step_hist, dtype=np.float64)))
            if appendix_c_event_positive_step_hist
            else 0.0
        )
        appendix_c_event_emit_only_fraction = (
            float(np.mean(np.asarray(appendix_c_event_emit_only_action_step_hist, dtype=np.float64)))
            if appendix_c_event_emit_only_action_step_hist
            else 0.0
        )
        appendix_c_event_status_counts = dict(Counter(appendix_c_event_status_step_hist))
        appendix_c_event_reason_counts = dict(Counter(appendix_c_event_reason_step_hist))
        appendix_c_action_candidate_fraction = (
            float(np.mean(np.asarray(appendix_c_action_candidate_step_hist, dtype=np.float64)))
            if appendix_c_action_candidate_step_hist
            else 0.0
        )
        appendix_c_action_positive_fraction = (
            float(np.mean(np.asarray(appendix_c_action_positive_step_hist, dtype=np.float64)))
            if appendix_c_action_positive_step_hist
            else 0.0
        )
        appendix_c_action_preview_action_fraction = (
            float(np.mean(np.asarray(appendix_c_action_preview_action_step_hist, dtype=np.float64)))
            if appendix_c_action_preview_action_step_hist
            else 0.0
        )
        appendix_c_action_seedable_action_fraction = (
            float(np.mean(np.asarray(appendix_c_action_seedable_action_step_hist, dtype=np.float64)))
            if appendix_c_action_seedable_action_step_hist
            else 0.0
        )
        appendix_c_action_packet_admissible_fraction = (
            float(np.mean(np.asarray(appendix_c_action_packet_admissible_step_hist, dtype=np.float64)))
            if appendix_c_action_packet_admissible_step_hist
            else 0.0
        )
        appendix_c_action_status_counts = dict(Counter(appendix_c_action_status_step_hist))
        appendix_c_action_reason_counts = dict(Counter(appendix_c_action_reason_step_hist))
        appendix_c_instrumentation_sampled_steps = int(
            round(float(np.sum(np.asarray(appendix_c_instrumentation_sampled_step_hist, dtype=np.float64))))
        ) if appendix_c_instrumentation_sampled_step_hist else 0
        appendix_c_instrumentation_sampled_fraction = (
            float(appendix_c_instrumentation_sampled_steps) / float(steps_total)
            if steps_total > 0
            else 0.0
        )
        appendix_c_instrumentation_dual_track_fraction = (
            float(np.mean(np.asarray(appendix_c_instrumentation_dual_track_step_hist, dtype=np.float64)))
            if appendix_c_instrumentation_dual_track_step_hist
            else 0.0
        )
        appendix_c_instrumentation_divergence_reported_fraction = (
            float(np.mean(np.asarray(appendix_c_instrumentation_divergence_reported_step_hist, dtype=np.float64)))
            if appendix_c_instrumentation_divergence_reported_step_hist
            else 0.0
        )
        appendix_c_instrumentation_acceptance_eligible_fraction = (
            float(np.mean(np.asarray(appendix_c_instrumentation_acceptance_eligible_step_hist, dtype=np.float64)))
            if appendix_c_instrumentation_acceptance_eligible_step_hist
            else 0.0
        )
        appendix_c_instrumentation_authoritative_case_fraction = (
            float(np.mean(np.asarray(appendix_c_instrumentation_authoritative_case_step_hist, dtype=np.float64)))
            if appendix_c_instrumentation_authoritative_case_step_hist
            else 0.0
        )
        appendix_c_instrumentation_probe_case_fraction = (
            float(np.mean(np.asarray(appendix_c_instrumentation_probe_case_step_hist, dtype=np.float64)))
            if appendix_c_instrumentation_probe_case_step_hist
            else 0.0
        )
        appendix_c_instrumentation_status_counts = dict(Counter(appendix_c_instrumentation_status_step_hist))
        appendix_c_instrumentation_reason_counts = dict(Counter(appendix_c_instrumentation_reason_step_hist))
        appendix_c_instrumentation_agreement_class_counts = dict(
            Counter(appendix_c_instrumentation_agreement_class_step_hist)
        )
        appendix_c_instrumentation_validation_path_counts = dict(
            Counter(appendix_c_instrumentation_validation_path_step_hist)
        )
        appendix_c_instrumentation_route_status_counts = dict(
            Counter(appendix_c_instrumentation_route_status_step_hist)
        )
        appendix_c_instrumentation_window_status_counts = dict(
            Counter(appendix_c_instrumentation_window_status_step_hist)
        )
        appendix_c_instrumentation_topology_status_counts = dict(
            Counter(appendix_c_instrumentation_topology_status_step_hist)
        )
        appendix_c_instrumentation_blocked_status_counts = dict(
            Counter(appendix_c_instrumentation_blocked_status_step_hist)
        )
        appendix_c_instrumentation_divergence_report_id_hash = hashlib.sha256(
            json.dumps(
                appendix_c_instrumentation_divergence_report_id_step_hist,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
            ).encode("utf-8")
        ).hexdigest()
        appendix_c_split_candidate_fraction = (
            float(np.mean(np.asarray(appendix_c_split_candidate_step_hist, dtype=np.float64)))
            if appendix_c_split_candidate_step_hist
            else 0.0
        )
        appendix_c_split_execution_eligible_fraction = (
            float(np.mean(np.asarray(appendix_c_split_execution_eligible_step_hist, dtype=np.float64)))
            if appendix_c_split_execution_eligible_step_hist
            else 0.0
        )
        appendix_c_split_prepare_action_fraction = (
            float(np.mean(np.asarray(appendix_c_split_prepare_action_step_hist, dtype=np.float64)))
            if appendix_c_split_prepare_action_step_hist
            else 0.0
        )
        appendix_c_split_execute_action_fraction = (
            float(np.mean(np.asarray(appendix_c_split_execute_action_step_hist, dtype=np.float64)))
            if appendix_c_split_execute_action_step_hist
            else 0.0
        )
        appendix_c_split_fail_closed_fraction = (
            float(np.mean(np.asarray(appendix_c_split_fail_closed_step_hist, dtype=np.float64)))
            if appendix_c_split_fail_closed_step_hist
            else 0.0
        )
        appendix_c_split_status_counts = dict(Counter(appendix_c_split_status_step_hist))
        appendix_c_split_reason_counts = dict(Counter(appendix_c_split_reason_step_hist))
        appendix_c_split_prepare_hash_nonempty = [
            str(x) for x in appendix_c_split_prepare_hash_step_hist if str(x)
        ]
        appendix_c_split_event_id_nonempty = [
            str(x) for x in appendix_c_split_event_id_step_hist if str(x)
        ]
        appendix_c_split_prepare_hash_digest = (
            hashlib.sha256(
                json.dumps(
                    appendix_c_split_prepare_hash_nonempty,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                ).encode("utf-8")
            ).hexdigest()
            if appendix_c_split_prepare_hash_nonempty
            else ""
        )
        appendix_c_split_event_id_digest = (
            hashlib.sha256(
                json.dumps(
                    appendix_c_split_event_id_nonempty,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                ).encode("utf-8")
            ).hexdigest()
            if appendix_c_split_event_id_nonempty
            else ""
        )
        appendix_c_split_committed_support_budget_used_max = (
            float(np.max(np.asarray(appendix_c_split_committed_support_budget_used_step_hist, dtype=np.float64)))
            if appendix_c_split_committed_support_budget_used_step_hist
            else 0.0
        )
        appendix_c_split_committed_daughter_count_max = (
            float(np.max(np.asarray(appendix_c_split_committed_daughter_count_step_hist, dtype=np.float64)))
            if appendix_c_split_committed_daughter_count_step_hist
            else 0.0
        )
        appendix_c_split_cumulative_support_budget_used_max = (
            float(np.max(np.asarray(appendix_c_split_cumulative_support_budget_used_step_hist, dtype=np.float64)))
            if appendix_c_split_cumulative_support_budget_used_step_hist
            else 0.0
        )
        appendix_c_split_cumulative_daughter_count_max = (
            float(np.max(np.asarray(appendix_c_split_cumulative_daughter_count_step_hist, dtype=np.float64)))
            if appendix_c_split_cumulative_daughter_count_step_hist
            else 0.0
        )
        appendix_c_split_cumulative_support_budget_used_final = (
            float(appendix_c_split_cumulative_support_budget_used_step_hist[-1])
            if appendix_c_split_cumulative_support_budget_used_step_hist
            else 0.0
        )
        appendix_c_split_cumulative_daughter_count_final = (
            float(appendix_c_split_cumulative_daughter_count_step_hist[-1])
            if appendix_c_split_cumulative_daughter_count_step_hist
            else 0.0
        )
        appendix_c_split_feedback_active_fraction = (
            float(np.mean(np.asarray(appendix_c_split_feedback_active_step_hist, dtype=np.float64)))
            if appendix_c_split_feedback_active_step_hist
            else 0.0
        )
        appendix_c_split_feedback_fail_closed_fraction = (
            float(np.mean(np.asarray(appendix_c_split_feedback_fail_closed_step_hist, dtype=np.float64)))
            if appendix_c_split_feedback_fail_closed_step_hist
            else 0.0
        )
        appendix_c_split_feedback_activation_step_min = (
            int(min(appendix_c_split_feedback_activation_step_step_hist))
            if appendix_c_split_feedback_activation_step_step_hist
            else 0
        )
        appendix_c_split_feedback_activation_step_max = (
            int(max(appendix_c_split_feedback_activation_step_step_hist))
            if appendix_c_split_feedback_activation_step_step_hist
            else 0
        )
        appendix_c_split_feedback_owner_mask_digest_nonempty = [
            str(x) for x in appendix_c_split_feedback_owner_mask_digest_step_hist if str(x)
        ]
        appendix_c_split_feedback_daughter_footprint_digest_nonempty = [
            str(x) for x in appendix_c_split_feedback_daughter_footprint_digest_step_hist if str(x)
        ]
        appendix_c_split_feedback_coefficient_map_digest_nonempty = [
            str(x) for x in appendix_c_split_feedback_coefficient_map_digest_step_hist if str(x)
        ]
        appendix_c_split_feedback_core_coupling_applied_fraction = (
            float(
                np.mean(
                    np.asarray(
                        appendix_c_split_feedback_core_coupling_applied_step_hist, dtype=np.float64
                    )
                )
            )
            if appendix_c_split_feedback_core_coupling_applied_step_hist
            else 0.0
        )
        appendix_c_split_feedback_core_coefficient_mean = (
            float(
                np.mean(
                    np.asarray(
                        appendix_c_split_feedback_core_coefficient_mean_step_hist, dtype=np.float64
                    )
                )
            )
            if appendix_c_split_feedback_core_coefficient_mean_step_hist
            else 1.0
        )
        appendix_c_local_c_polarity_probe_applied_fraction = (
            float(
                np.mean(
                    np.asarray(
                        appendix_c_local_c_polarity_probe_applied_step_hist, dtype=np.float64
                    )
                )
            )
            if appendix_c_local_c_polarity_probe_applied_step_hist
            else 0.0
        )
        appendix_c_local_c_polarity_probe_delta_l1_mean = (
            float(
                np.mean(
                    np.asarray(
                        appendix_c_local_c_polarity_probe_delta_l1_step_hist, dtype=np.float64
                    )
                )
            )
            if appendix_c_local_c_polarity_probe_delta_l1_step_hist
            else 0.0
        )
        appendix_c_local_c_polarity_probe_delta_abs_max = (
            float(
                np.max(
                    np.asarray(
                        appendix_c_local_c_polarity_probe_delta_abs_max_step_hist, dtype=np.float64
                    )
                )
            )
            if appendix_c_local_c_polarity_probe_delta_abs_max_step_hist
            else 0.0
        )
        appendix_c_local_c_polarity_probe_support_digest_nonempty = [
            str(x) for x in appendix_c_local_c_polarity_probe_support_digest_step_hist if str(x)
        ]
        appendix_c_local_c_polarity_probe_support_digest_hash = (
            hashlib.sha256(
                json.dumps(
                    appendix_c_local_c_polarity_probe_support_digest_nonempty,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                ).encode("utf-8")
            ).hexdigest()
            if appendix_c_local_c_polarity_probe_support_digest_nonempty
            else ""
        )
        appendix_c_split_feedback_owner_mask_digest_hash = (
            hashlib.sha256(
                json.dumps(
                    appendix_c_split_feedback_owner_mask_digest_nonempty,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                ).encode("utf-8")
            ).hexdigest()
            if appendix_c_split_feedback_owner_mask_digest_nonempty
            else ""
        )
        appendix_c_split_feedback_daughter_footprint_digest_hash = (
            hashlib.sha256(
                json.dumps(
                    appendix_c_split_feedback_daughter_footprint_digest_nonempty,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                ).encode("utf-8")
            ).hexdigest()
            if appendix_c_split_feedback_daughter_footprint_digest_nonempty
            else ""
        )
        appendix_c_split_feedback_coefficient_map_digest_hash = (
            hashlib.sha256(
                json.dumps(
                    appendix_c_split_feedback_coefficient_map_digest_nonempty,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                ).encode("utf-8")
            ).hexdigest()
            if appendix_c_split_feedback_coefficient_map_digest_nonempty
            else ""
        )

        homeostat_run_summary = {
            "steps_total": steps_total,
            "dt_policy": dt_policy,
            "dt_min": dt_summary.get("dt_min"),
            "dt_median": dt_summary.get("dt_median"),
            "dt_max": dt_summary.get("dt_max"),
            "dt_mean": dt_summary.get("dt_mean"),
            "dt_count": dt_summary.get("dt_count"),
            "dt_unique_rounded": dt_summary.get("dt_unique_rounded"),
            "dt_hash": dt_summary.get("dt_hash"),
            "homeostat_mode": HOMEOSTAT_MODE,
            "homeostat_source": HOMEOSTAT_SOURCE,
            "model_class": MODEL_CLASS,
            "closure_mode": ARGS.closure_mode,
            "domain_mode": ARGS.domain_mode,
            "nonlocal_mode": ARGS.nonlocal_mode,
            "domain_adapt_interval": int(ARGS.domain_adapt_interval),
            "homeostat_h1_enabled": HOMEOSTAT_H1_ENABLED,
            "homeostat_h2_requested": HOMEOSTAT_H2_REQUESTED,
            "homeostat_h2_enabled": HOMEOSTAT_H2_ENABLED,
            "homeostat_target": ARGS.homeostat_target,
            "homeostat_setpoint_policy": ARGS.homeostat_setpoint,
            "homeostat_setpoint_value": homeostat_runtime_state.get("setpoint"),
            "homeostat_gain": float(ARGS.homeostat_gain),
            "homeostat_cap": float(ARGS.homeostat_cap),
            "homeostat_ema_gamma": float(ARGS.homeostat_ema_gamma),
            "homeostat_enabled_steps": homeostat_enabled_steps,
            "homeostat_enabled_fraction": homeostat_enabled_fraction,
            "homeostat_engaged_steps": homeostat_engaged_steps,
            "homeostat_engaged_fraction": homeostat_engaged_fraction,
            "homeostat_saturation_steps": homeostat_saturation_steps,
            "homeostat_saturation_fraction": homeostat_saturation_fraction,
            "homeostat_sat_severity_mean": float(homeostat_sat_severity_mean),
            "homeostat_sat_severity_p95": float(homeostat_sat_severity_p95),
            "homeostat_sat_step_witness_stage": "post_closure",
            "homeostat_action_min": min(homeostat_action_hist) if homeostat_action_hist else None,
            "homeostat_action_median": _series_quantile(homeostat_action_hist, 0.50),
            "homeostat_action_max": max(homeostat_action_hist) if homeostat_action_hist else None,
            "homeostat_error_min": min(homeostat_error_hist) if homeostat_error_hist else None,
            "homeostat_error_median": _series_quantile(homeostat_error_hist, 0.50),
            "homeostat_error_max": max(homeostat_error_hist) if homeostat_error_hist else None,
            "homeostat_measure_median": _series_quantile(homeostat_measure_hist, 0.50),
            "homeostat_setpoint_median": _series_quantile(homeostat_setpoint_hist, 0.50),
            "homeostat_cap_used_max": max(homeostat_cap_used_hist) if homeostat_cap_used_hist else None,
            "homeostat_outside_domain_l1_median": _series_quantile(homeostat_outside_domain_l1_hist, 0.50),
            "homeostat_outside_domain_l1_q90": _series_quantile(homeostat_outside_domain_l1_hist, 0.90),
            "domain_scale_policy_min": min(homeostat_scale_policy_hist) if homeostat_scale_policy_hist else None,
            "domain_scale_policy_median": _series_quantile(homeostat_scale_policy_hist, 0.50),
            "domain_scale_policy_max": max(homeostat_scale_policy_hist) if homeostat_scale_policy_hist else None,
            "domain_scale_used_min": min(homeostat_scale_used_hist) if homeostat_scale_used_hist else None,
            "domain_scale_used_median": _series_quantile(homeostat_scale_used_hist, 0.50),
            "domain_scale_used_max": max(homeostat_scale_used_hist) if homeostat_scale_used_hist else None,
            "domain_scale_ratio_min": min(homeostat_scale_ratio_hist) if homeostat_scale_ratio_hist else None,
            "domain_scale_ratio_median": _series_quantile(homeostat_scale_ratio_hist, 0.50),
            "domain_scale_ratio_max": max(homeostat_scale_ratio_hist) if homeostat_scale_ratio_hist else None,
            "domain_radius_max_ratio": float(HOMEOSTAT_DOMAIN_RADIUS_MAX_RATIO),
            "domain_cap_hit_steps": homeostat_cap_hit_steps,
            "domain_cap_hit_fraction": domain_cap_hit_fraction,
            "domain_scale_cap_severity_mean": float(domain_scale_cap_severity_mean),
            "domain_scale_cap_severity_p95": float(domain_scale_cap_severity_p95),
            "domain_scale_cap_step_witness_stage": "post_closure",
            "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
            "homeostat_saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
            "homeostat_saturation_step_policy_id": HOMEOSTAT_SATURATION_STEP_POLICY_ID,
            "homeostat_sat_severity_policy_id": HOMEOSTAT_SAT_SEVERITY_POLICY_ID,
            "domain_scale_cap_severity_policy_id": DOMAIN_SCALE_CAP_SEVERITY_POLICY_ID,
            "homeostat_validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
            "homeostat_domain_cap_invalid": domain_cap_invalid,
            "homeostat_saturation_invalid": saturation_invalid,
            "homeostat_validity": homeostat_validity,
            "homeostat_invalid_reason": homeostat_invalid_reason,
            "sim_family": SIM_FAMILY,
            "sim_version": SIM_VERSION,
            "sim_device": SIM_DEVICE_CLASS,
            "sim_script": SIM_SCRIPT_RELATIVE,
            "sim_script_name": SIM_SCRIPT_NAME,
            "sim_script_hash": SIM_SCRIPT_HASH,
            "explore_lane_note": EXPLORE_LANE_NOTE,
            "spark_semantics": SPARK_SEMANTICS,
            "split_semantics": SPLIT_SEMANTICS,
            "shadow_split_semantics": SHADOW_SPLIT_SEMANTICS,
            "spark_softness": float(ARGS.spark_softness),
            "witness_surface": RUNTIME_WITNESS_SURFACE,
            "witness_kind": RUNTIME_WITNESS_KIND,
            "witness_non_promotion": bool(WITNESS_NON_PROMOTION),
            "topology_witness_policy_id": TOPOLOGY_WITNESS_POLICY_ID,
            "shadow_partition_policy_id": SHADOW_PARTITION_POLICY_ID,
            "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID_RUNTIME,
            "normal_form_witness_enabled": bool(NORMAL_FORM_WITNESS_ENABLED),
            "normal_form_witness_non_promotion": bool(NORMAL_FORM_WITNESS_NON_PROMOTION),
            "normal_form_authoritative_fitting_surface": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE,
            "normal_form_comparison_surface": NORMAL_FORM_COMPARISON_SURFACE,
            "normal_form_witness_sampling_every_n_steps": int(NORMAL_FORM_WITNESS_SAMPLE_EVERY_N_STEPS),
            "normal_form_witness_sampled_steps": int(normal_form_sampled_steps),
            "normal_form_witness_sampled_fraction": float(normal_form_sampled_fraction),
            "normal_form_authoritative_fitting_surface_policy_id": NORMAL_FORM_AUTHORITATIVE_FITTING_SURFACE_POLICY_ID,
            "normal_form_candidate_policy_id": NORMAL_FORM_CANDIDATE_POLICY_ID,
            "normal_form_quartic_fit_policy_id": NORMAL_FORM_QUARTIC_FIT_POLICY_ID,
            "normal_form_persistence_policy_id": NORMAL_FORM_PERSISTENCE_POLICY_ID,
            "normal_form_authoritative_fit_ok_fraction": float(normal_form_authoritative_fit_ok_fraction),
            "normal_form_comparison_fit_ok_fraction": float(normal_form_comparison_fit_ok_fraction),
            "normal_form_authoritative_candidate_count_mean": float(normal_form_authoritative_candidate_count_mean),
            "normal_form_comparison_candidate_count_mean": float(normal_form_comparison_candidate_count_mean),
            "normal_form_mu_sign_mismatch_fraction": float(normal_form_mu_sign_mismatch_fraction),
            "normal_form_best_candidate_distance_mean_px": float(normal_form_best_candidate_distance_mean_px),
            "normal_form_sigma080_sampled_count": int(normal_form_sigma080_sampled_count),
            "normal_form_sigma080_candidate_present_fraction": float(normal_form_sigma080_candidate_present_fraction),
            "normal_form_sigma080_fit_ok_fraction": float(normal_form_sigma080_fit_ok_fraction),
            "normal_form_sigma080_mu_positive_fraction": float(normal_form_sigma080_mu_positive_fraction),
            "appendix_c_event_enabled": bool(APPENDIX_C_EVENT_ENABLED),
            "appendix_c_event_policy_id": APPENDIX_C_EVENT_POLICY_ID,
            "appendix_c_event_runtime_action_cap": APPENDIX_C_EVENT_RUNTIME_ACTION_CAP,
            "appendix_c_event_primary_daughter_target_kind": APPENDIX_C_EVENT_PRIMARY_DAUGHTER_TARGET_KIND,
            "appendix_c_event_regime_label": APPENDIX_C_EVENT_REGIME_LABEL,
            "appendix_c_event_sampled_steps": int(appendix_c_event_sampled_steps),
            "appendix_c_event_sampled_fraction": float(appendix_c_event_sampled_fraction),
            "appendix_c_event_candidate_fraction": float(appendix_c_event_candidate_fraction),
            "appendix_c_event_positive_fraction": float(appendix_c_event_positive_fraction),
            "appendix_c_event_emit_only_fraction": float(appendix_c_event_emit_only_fraction),
            "appendix_c_event_status_counts": appendix_c_event_status_counts,
            "appendix_c_event_reason_counts": appendix_c_event_reason_counts,
            "appendix_c_event_status_counts_json": json.dumps(appendix_c_event_status_counts, sort_keys=True),
            "appendix_c_event_reason_counts_json": json.dumps(appendix_c_event_reason_counts, sort_keys=True),
            "appendix_c_action_enabled": bool(APPENDIX_C_ACTION_ENABLED),
            "appendix_c_action_policy_id": APPENDIX_C_ACTION_POLICY_ID,
            "appendix_c_action_policy_path": str(APPENDIX_C_ACTION_POLICY_PATH_RAW),
            "appendix_c_action_policy_sha256": APPENDIX_C_ACTION_POLICY_SHA256,
            "appendix_c_action_packet_id": APPENDIX_C_ACTION_PACKET_ID,
            "appendix_c_action_matched_baseline_id": APPENDIX_C_ACTION_MATCHED_BASELINE_ID,
            "appendix_c_action_matched_baseline_required": bool(APPENDIX_C_ACTION_MATCHED_BASELINE_REQUIRED),
            "appendix_c_action_baseline_diff_additive_only": bool(
                APPENDIX_C_ACTION_BASELINE_DIFF_ADDITIVE_ONLY
            ),
            "appendix_c_action_packet_reducer_policy": APPENDIX_C_ACTION_PACKET_REDUCER_POLICY,
            "appendix_c_action_packet_must_be_in_allowed_ids": bool(
                APPENDIX_C_ACTION_PACKET_MUST_BE_IN_ALLOWED_IDS
            ),
            "appendix_c_action_packet_level_preview_required": bool(
                APPENDIX_C_ACTION_PACKET_LEVEL_PREVIEW_REQUIRED
            ),
            "appendix_c_action_packet_level_seedable_required": bool(
                APPENDIX_C_ACTION_PACKET_LEVEL_SEEDABLE_REQUIRED
            ),
            "appendix_c_action_allowed_preview_action_policy_ids": list(
                APPENDIX_C_ACTION_ALLOWED_PREVIEW_ACTION_POLICY_IDS
            ),
            "appendix_c_action_preview_policy_id_lineage": list(
                APPENDIX_C_ACTION_PREVIEW_POLICY_ID_LINEAGE
            ),
            "appendix_c_action_requires_preview_admissibility_under_preview_lineage": bool(
                APPENDIX_C_ACTION_REQUIRES_PREVIEW_ADMISSIBILITY
            ),
            "appendix_c_action_preview_gate_precedes_seedable_gate": bool(
                APPENDIX_C_ACTION_PREVIEW_GATE_PRECEDES_SEEDABLE
            ),
            "appendix_c_action_seedable_gate_self_referential_forbidden": bool(
                APPENDIX_C_ACTION_SEEDABLE_GATE_SELF_REFERENTIAL_FORBIDDEN
            ),
            "appendix_c_action_seedable_gate_requires_preview_admissible": bool(
                APPENDIX_C_ACTION_SEEDABLE_GATE_REQUIRES_PREVIEW_ADMISSIBLE
            ),
            "appendix_c_action_allowed_failure_codes": list(APPENDIX_C_ACTION_ALLOWED_FAILURE_CODES),
            "appendix_c_action_disallowed_codes_fail_closed": bool(
                APPENDIX_C_ACTION_DISALLOWED_CODES_FAIL_CLOSED
            ),
            "appendix_c_action_failure_code_strict_for_authoritative": bool(
                APPENDIX_C_ACTION_FAILURE_CODE_STRICT_FOR_AUTHORITATIVE
            ),
            "appendix_c_action_debug_sentinel_out_of_band_non_authoritative": bool(
                APPENDIX_C_ACTION_DEBUG_SENTINEL_OUT_OF_BAND
            ),
            "appendix_c_action_max_runtime_action": APPENDIX_C_ACTION_MAX_RUNTIME_ACTION,
            "appendix_c_action_positive_runtime_value": APPENDIX_C_ACTION_POSITIVE_RUNTIME_VALUE,
            "appendix_c_action_event_only_fallback_allowed": bool(
                APPENDIX_C_ACTION_EVENT_ONLY_FALLBACK_ALLOWED
            ),
            "appendix_c_action_preview_only_fallback_preserves_appendix_f_semantics": bool(
                APPENDIX_C_ACTION_PREVIEW_ONLY_FALLBACK_PRESERVES_F_SEMANTICS
            ),
            "appendix_c_action_mechanical_neutrality_expected": bool(
                APPENDIX_C_ACTION_MECHANICAL_NEUTRALITY_EXPECTED
            ),
            "appendix_c_action_boundedness_expected": bool(APPENDIX_C_ACTION_BOUNDEDNESS_EXPECTED),
            "appendix_c_action_support_seed_budget_policy_id": APPENDIX_C_ACTION_SUPPORT_SEED_BUDGET_POLICY_ID,
            "appendix_c_action_support_seed_cumulative_bounded": bool(
                APPENDIX_C_ACTION_SUPPORT_SEED_CUMULATIVE_BOUNDED
            ),
            "appendix_c_action_support_seed_require_nonleaking": bool(
                APPENDIX_C_ACTION_SUPPORT_SEED_REQUIRE_NONLEAKING
            ),
            "appendix_c_action_candidate_fraction": float(appendix_c_action_candidate_fraction),
            "appendix_c_action_positive_fraction": float(appendix_c_action_positive_fraction),
            "appendix_c_action_preview_action_fraction": float(appendix_c_action_preview_action_fraction),
            "appendix_c_action_seedable_action_fraction": float(appendix_c_action_seedable_action_fraction),
            "appendix_c_action_packet_admissible_fraction": float(appendix_c_action_packet_admissible_fraction),
            "appendix_c_action_status_counts": appendix_c_action_status_counts,
            "appendix_c_action_reason_counts": appendix_c_action_reason_counts,
            "appendix_c_action_status_counts_json": json.dumps(appendix_c_action_status_counts, sort_keys=True),
            "appendix_c_action_reason_counts_json": json.dumps(appendix_c_action_reason_counts, sort_keys=True),
            "appendix_c_instrumentation_enabled": bool(APPENDIX_C_INSTRUMENTATION_ENABLED),
            "appendix_c_instrumentation_policy_id": APPENDIX_C_INSTRUMENTATION_POLICY_ID,
            "appendix_c_instrumentation_policy_path": str(APPENDIX_C_INSTRUMENTATION_POLICY_PATH_RAW),
            "appendix_c_instrumentation_policy_sha256": APPENDIX_C_INSTRUMENTATION_POLICY_SHA256,
            "appendix_c_instrumentation_mode": APPENDIX_C_INSTRUMENTATION_MODE,
            "appendix_c_instrumentation_validation_path": APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH,
            "appendix_c_instrumentation_validation_path_acceptance_map": dict(
                APPENDIX_C_INSTRUMENTATION_VALIDATION_PATH_ACCEPTANCE
            ),
            "appendix_c_instrumentation_sample_denominator_kind": APPENDIX_C_INSTRUMENTATION_DENOMINATOR_KIND,
            "appendix_c_instrumentation_allowed_witness_policy_ids": list(
                APPENDIX_C_INSTRUMENTATION_ALLOWED_WITNESS_POLICY_IDS
            ),
            "appendix_c_instrumentation_allowed_event_policy_ids": list(
                APPENDIX_C_INSTRUMENTATION_ALLOWED_EVENT_POLICY_IDS
            ),
            "appendix_c_instrumentation_required_preview_action_policy_ids": list(
                APPENDIX_C_INSTRUMENTATION_REQUIRED_PREVIEW_ACTION_POLICY_IDS
            ),
            "appendix_c_instrumentation_required_seedable_action_policy_ids": list(
                APPENDIX_C_INSTRUMENTATION_REQUIRED_SEEDABLE_ACTION_POLICY_IDS
            ),
            "appendix_c_instrumentation_authoritative_packet_ids": list(
                APPENDIX_C_INSTRUMENTATION_AUTHORITATIVE_PACKET_IDS
            ),
            "appendix_c_instrumentation_comparator_packet_ids": list(
                APPENDIX_C_INSTRUMENTATION_COMPARATOR_PACKET_IDS
            ),
            "appendix_c_instrumentation_allowed_failure_codes": list(
                APPENDIX_C_INSTRUMENTATION_ALLOWED_FAILURE_CODES
            ),
            "appendix_c_instrumentation_disallowed_codes_fail_closed": bool(
                APPENDIX_C_INSTRUMENTATION_DISALLOWED_CODES_FAIL_CLOSED
            ),
            "appendix_c_instrumentation_legacy_only_forbidden": bool(
                APPENDIX_C_INSTRUMENTATION_LEGACY_ONLY_FORBIDDEN
            ),
            "appendix_c_instrumentation_probe_excluded_by_rule": bool(
                APPENDIX_C_INSTRUMENTATION_PROBE_EXCLUDED_BY_RULE
            ),
            "appendix_c_instrumentation_reinterpretation_status_enum_lock": list(
                APPENDIX_C_INSTRUMENTATION_REINTERPRETATION_STATUS_ENUM_LOCK
            ),
            "appendix_c_instrumentation_route_allowed_values": list(
                APPENDIX_C_INSTRUMENTATION_ROUTE_ALLOWED_VALUES
            ),
            "appendix_c_instrumentation_window_allowed_values": list(
                APPENDIX_C_INSTRUMENTATION_WINDOW_ALLOWED_VALUES
            ),
            "appendix_c_instrumentation_topology_allowed_values": list(
                APPENDIX_C_INSTRUMENTATION_TOPOLOGY_ALLOWED_VALUES
            ),
            "appendix_c_instrumentation_blocked_allowed_values": list(
                APPENDIX_C_INSTRUMENTATION_BLOCKED_ALLOWED_VALUES
            ),
            "appendix_c_instrumentation_cross_cell_parity_required": bool(
                APPENDIX_C_INSTRUMENTATION_CROSS_CELL_PARITY_REQUIRED
            ),
            "appendix_c_instrumentation_cross_cell_required_cells": list(
                APPENDIX_C_INSTRUMENTATION_REQUIRED_CELLS
            ),
            "appendix_c_instrumentation_divergence_classes": list(
                APPENDIX_C_INSTRUMENTATION_DIVERGENCE_CLASSES
            ),
            "appendix_c_instrumentation_sampled_steps": int(appendix_c_instrumentation_sampled_steps),
            "appendix_c_instrumentation_sampled_fraction": float(appendix_c_instrumentation_sampled_fraction),
            "appendix_c_instrumentation_dual_track_fraction": float(
                appendix_c_instrumentation_dual_track_fraction
            ),
            "appendix_c_instrumentation_divergence_reported_fraction": float(
                appendix_c_instrumentation_divergence_reported_fraction
            ),
            "appendix_c_instrumentation_acceptance_eligible_fraction": float(
                appendix_c_instrumentation_acceptance_eligible_fraction
            ),
            "appendix_c_instrumentation_authoritative_case_fraction": float(
                appendix_c_instrumentation_authoritative_case_fraction
            ),
            "appendix_c_instrumentation_probe_case_fraction": float(
                appendix_c_instrumentation_probe_case_fraction
            ),
            "appendix_c_instrumentation_status_counts": appendix_c_instrumentation_status_counts,
            "appendix_c_instrumentation_reason_counts": appendix_c_instrumentation_reason_counts,
            "appendix_c_instrumentation_agreement_class_counts": (
                appendix_c_instrumentation_agreement_class_counts
            ),
            "appendix_c_instrumentation_validation_path_counts": (
                appendix_c_instrumentation_validation_path_counts
            ),
            "appendix_c_instrumentation_route_status_counts": appendix_c_instrumentation_route_status_counts,
            "appendix_c_instrumentation_window_status_counts": appendix_c_instrumentation_window_status_counts,
            "appendix_c_instrumentation_topology_status_counts": (
                appendix_c_instrumentation_topology_status_counts
            ),
            "appendix_c_instrumentation_blocked_status_counts": (
                appendix_c_instrumentation_blocked_status_counts
            ),
            "appendix_c_instrumentation_status_counts_json": json.dumps(
                appendix_c_instrumentation_status_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_reason_counts_json": json.dumps(
                appendix_c_instrumentation_reason_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_agreement_class_counts_json": json.dumps(
                appendix_c_instrumentation_agreement_class_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_validation_path_counts_json": json.dumps(
                appendix_c_instrumentation_validation_path_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_route_status_counts_json": json.dumps(
                appendix_c_instrumentation_route_status_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_window_status_counts_json": json.dumps(
                appendix_c_instrumentation_window_status_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_topology_status_counts_json": json.dumps(
                appendix_c_instrumentation_topology_status_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_blocked_status_counts_json": json.dumps(
                appendix_c_instrumentation_blocked_status_counts, sort_keys=True
            ),
            "appendix_c_instrumentation_divergence_report_id_hash": (
                appendix_c_instrumentation_divergence_report_id_hash
            ),
            "appendix_c_split_enabled": bool(APPENDIX_C_SPLIT_ENABLED),
            "appendix_c_split_policy_id": APPENDIX_C_SPLIT_POLICY_ID,
            "appendix_c_split_policy_path": str(APPENDIX_C_SPLIT_POLICY_PATH_RAW),
            "appendix_c_split_policy_sha256": APPENDIX_C_SPLIT_POLICY_SHA256,
            "appendix_c_split_mode": APPENDIX_C_SPLIT_MODE,
            "appendix_c_split_packet_id": APPENDIX_C_SPLIT_PACKET_ID,
            "appendix_c_split_run_id": APPENDIX_C_SPLIT_RUN_ID,
            "appendix_c_split_feedback_enabled": bool(APPENDIX_C_SPLIT_FEEDBACK_ENABLED),
            "appendix_c_split_feedback_policy_id": APPENDIX_C_SPLIT_FEEDBACK_POLICY_ID,
            "appendix_c_split_feedback_policy_path": str(APPENDIX_C_SPLIT_FEEDBACK_POLICY_PATH_RAW),
            "appendix_c_split_feedback_policy_sha256": APPENDIX_C_SPLIT_FEEDBACK_POLICY_SHA256,
            "appendix_c_split_feedback_mode": APPENDIX_C_SPLIT_FEEDBACK_MODE,
            "appendix_c_split_feedback_coupling_beta": float(APPENDIX_C_SPLIT_FEEDBACK_COUPLING_BETA),
            "appendix_c_split_feedback_termination_policy_id": APPENDIX_C_SPLIT_FEEDBACK_TERMINATION_POLICY_ID,
            "appendix_c_split_feedback_mask_construction_policy_id": (
                APPENDIX_C_SPLIT_FEEDBACK_MASK_CONSTRUCTION_POLICY_ID
            ),
            "appendix_c_split_feedback_coefficient_map_policy_id": (
                APPENDIX_C_SPLIT_FEEDBACK_COEFFICIENT_MAP_POLICY_ID
            ),
            "appendix_c_split_feedback_divergence_threshold_policy_id": (
                APPENDIX_C_SPLIT_FEEDBACK_DIVERGENCE_THRESHOLD_POLICY_ID
            ),
            "appendix_c_split_expected_prepare_hash": APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH,
            "appendix_c_split_expected_prepare_hash_present": bool(
                APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH
            ),
            "appendix_c_split_packet_reducer_policy_id": APPENDIX_C_SPLIT_PACKET_REDUCER_POLICY_ID,
            "appendix_c_split_sampling_cadence_policy_id": APPENDIX_C_SPLIT_SAMPLING_CADENCE_POLICY_ID,
            "appendix_c_split_authoritative_cadence_set": list(APPENDIX_C_SPLIT_AUTHORITATIVE_CADENCE_SET),
            "appendix_c_split_comparator_cadence_set": list(APPENDIX_C_SPLIT_COMPARATOR_CADENCE_SET),
            "appendix_c_split_escalation_only_cadence_set": list(
                APPENDIX_C_SPLIT_ESCALATION_ONLY_CADENCE_SET
            ),
            "appendix_c_split_allowed_witness_policy_ids": list(
                APPENDIX_C_SPLIT_ALLOWED_WITNESS_POLICY_IDS
            ),
            "appendix_c_split_allowed_event_policy_ids": list(APPENDIX_C_SPLIT_ALLOWED_EVENT_POLICY_IDS),
            "appendix_c_split_required_preview_action_policy_ids": list(
                APPENDIX_C_SPLIT_REQUIRED_PREVIEW_ACTION_POLICY_IDS
            ),
            "appendix_c_split_required_seedable_action_policy_ids": list(
                APPENDIX_C_SPLIT_REQUIRED_SEEDABLE_ACTION_POLICY_IDS
            ),
            "appendix_c_split_required_instrumentation_policy_ids": list(
                APPENDIX_C_SPLIT_REQUIRED_INSTRUMENTATION_POLICY_IDS
            ),
            "appendix_c_split_allowed_packet_ids": list(APPENDIX_C_SPLIT_ALLOWED_PACKET_IDS),
            "appendix_c_split_prohibited_tranches": list(APPENDIX_C_SPLIT_PROHIBITED_TRANCHES),
            "appendix_c_split_status_ladder": list(APPENDIX_C_SPLIT_STATUS_LADDER),
            "appendix_c_split_runtime_ladder": list(APPENDIX_C_SPLIT_RUNTIME_LADDER),
            "appendix_c_split_prepare_hash_field": APPENDIX_C_SPLIT_PREPARE_HASH_FIELD,
            "appendix_c_split_prepare_hash_rounding_contract_id_field": (
                APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID_FIELD
            ),
            "appendix_c_split_prepare_hash_rounding_contract_id": (
                APPENDIX_C_SPLIT_PREPARE_HASH_ROUNDING_CONTRACT_ID
            ),
            "appendix_c_split_prepare_hash_input_keys": list(
                APPENDIX_C_SPLIT_PREPARE_HASH_INPUT_KEYS_CANONICAL
            ),
            "appendix_c_split_prepare_hash_input_key_source": (
                "policy_contract.two_phase_commit_contract.prepare_hash_input_keys"
            ),
            "appendix_c_split_prepare_hash_canonical_key_order_required": bool(
                APPENDIX_C_SPLIT_PREPARE_HASH_CANONICAL_KEY_ORDER_REQUIRED
            ),
            "appendix_c_split_prepare_hash_forbid_clock_random_device_order_inputs": bool(
                APPENDIX_C_SPLIT_PREPARE_HASH_FORBID_CLOCK_RANDOM_DEVICE_ORDER_INPUTS
            ),
            "appendix_c_split_execute_requires_prepare_hash_match": bool(
                APPENDIX_C_SPLIT_EXECUTE_REQUIRES_PREPARE_HASH_MATCH
            ),
            "appendix_c_split_fixed_daughter_count_required": bool(
                APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT_REQUIRED
            ),
            "appendix_c_split_fixed_daughter_count": int(APPENDIX_C_SPLIT_FIXED_DAUGHTER_COUNT),
            "appendix_c_split_support_partition_mode": APPENDIX_C_SPLIT_SUPPORT_PARTITION_MODE,
            "appendix_c_split_parent_post_split_lifecycle": APPENDIX_C_SPLIT_PARENT_POST_SPLIT_LIFECYCLE,
            "appendix_c_split_reversibility_mode": APPENDIX_C_SPLIT_REVERSIBILITY_MODE,
            "appendix_c_split_allowed_failure_codes": list(APPENDIX_C_SPLIT_ALLOWED_FAILURE_CODES),
            "appendix_c_split_disallowed_codes_fail_closed": bool(
                APPENDIX_C_SPLIT_DISALLOWED_CODES_FAIL_CLOSED
            ),
            "appendix_c_split_candidate_fraction": float(appendix_c_split_candidate_fraction),
            "appendix_c_split_execution_eligible_fraction": float(
                appendix_c_split_execution_eligible_fraction
            ),
            "appendix_c_split_prepare_action_fraction": float(
                appendix_c_split_prepare_action_fraction
            ),
            "appendix_c_split_execute_action_fraction": float(
                appendix_c_split_execute_action_fraction
            ),
            "appendix_c_split_fail_closed_fraction": float(appendix_c_split_fail_closed_fraction),
            "appendix_c_split_status_counts": appendix_c_split_status_counts,
            "appendix_c_split_reason_counts": appendix_c_split_reason_counts,
            "appendix_c_split_status_counts_json": json.dumps(
                appendix_c_split_status_counts, sort_keys=True
            ),
            "appendix_c_split_reason_counts_json": json.dumps(
                appendix_c_split_reason_counts, sort_keys=True
            ),
            "appendix_c_split_prepare_hash_nonempty_count": int(
                len(appendix_c_split_prepare_hash_nonempty)
            ),
            "appendix_c_split_event_id_nonempty_count": int(
                len(appendix_c_split_event_id_nonempty)
            ),
            "appendix_c_split_prepare_hash_digest_semantics": (
                "sha256(nonempty_prepare_hash_list_json); empty_string_if_no_prepare_hashes"
            ),
            "appendix_c_split_event_id_digest_semantics": (
                "sha256(nonempty_event_id_list_json); empty_string_if_no_event_ids"
            ),
            "appendix_c_split_prepare_hash_digest": appendix_c_split_prepare_hash_digest,
            "appendix_c_split_event_id_digest": appendix_c_split_event_id_digest,
            "appendix_c_split_committed_support_budget_used_max": float(
                appendix_c_split_committed_support_budget_used_max
            ),
            "appendix_c_split_committed_daughter_count_max": float(
                appendix_c_split_committed_daughter_count_max
            ),
            "appendix_c_split_cumulative_support_budget_used_max": float(
                appendix_c_split_cumulative_support_budget_used_max
            ),
            "appendix_c_split_cumulative_daughter_count_max": float(
                appendix_c_split_cumulative_daughter_count_max
            ),
            "appendix_c_split_cumulative_support_budget_used_final": float(
                appendix_c_split_cumulative_support_budget_used_final
            ),
            "appendix_c_split_cumulative_daughter_count_final": float(
                appendix_c_split_cumulative_daughter_count_final
            ),
            "appendix_c_split_feedback_active_fraction": float(appendix_c_split_feedback_active_fraction),
            "appendix_c_split_feedback_fail_closed_fraction": float(
                appendix_c_split_feedback_fail_closed_fraction
            ),
            "appendix_c_split_feedback_activation_step_min": int(
                appendix_c_split_feedback_activation_step_min
            ),
            "appendix_c_split_feedback_activation_step_max": int(
                appendix_c_split_feedback_activation_step_max
            ),
            "appendix_c_split_feedback_owner_mask_digest_nonempty_count": int(
                len(appendix_c_split_feedback_owner_mask_digest_nonempty)
            ),
            "appendix_c_split_feedback_daughter_footprint_digest_nonempty_count": int(
                len(appendix_c_split_feedback_daughter_footprint_digest_nonempty)
            ),
            "appendix_c_split_feedback_coefficient_map_digest_nonempty_count": int(
                len(appendix_c_split_feedback_coefficient_map_digest_nonempty)
            ),
            "appendix_c_split_feedback_owner_mask_digest_hash": (
                appendix_c_split_feedback_owner_mask_digest_hash
            ),
            "appendix_c_split_feedback_daughter_footprint_digest_hash": (
                appendix_c_split_feedback_daughter_footprint_digest_hash
            ),
            "appendix_c_split_feedback_coefficient_map_digest_hash": (
                appendix_c_split_feedback_coefficient_map_digest_hash
            ),
            "appendix_c_split_feedback_core_coupling_applied_fraction": float(
                appendix_c_split_feedback_core_coupling_applied_fraction
            ),
            "appendix_c_split_feedback_core_coefficient_mean": float(
                appendix_c_split_feedback_core_coefficient_mean
            ),
            "appendix_c_local_c_polarity_probe_enabled": bool(
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED
            ),
            "appendix_c_local_c_polarity_probe_authority": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_AUTHORITY
            ),
            "appendix_c_local_c_polarity_probe_proof_admissibility": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_PROOF_ADMISSIBILITY
            ),
            "appendix_c_local_c_polarity_probe_native_rc_evidence": bool(
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_NATIVE_RC_EVIDENCE
            ),
            "appendix_c_local_c_polarity_probe_result_authority": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_RESULT_AUTHORITY
            ),
            "appendix_c_local_c_polarity_probe_claim_boundary": {
                "probe_only": True,
                "native_rc_evidence": False,
                "proof_admissibility": "non_admissible_for_native_rc_claims",
                "naturalization_required_before_native_claim": True,
            }
            if APPENDIX_C_LOCAL_C_POLARITY_PROBE_ENABLED
            else {},
            "appendix_c_local_c_polarity_probe_source_surface": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_SOURCE_SURFACE
            ),
            "appendix_c_local_c_polarity_probe_target_surface": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_TARGET_SURFACE
            ),
            "appendix_c_local_c_polarity_probe_detector_mode": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_DETECTOR_MODE
            ),
            "appendix_c_local_c_polarity_probe_intervention_mode": (
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_INTERVENTION_MODE
            ),
            "appendix_c_local_c_polarity_probe_delta_bound": float(
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_MAX_DELTA_C
            ),
            "appendix_c_local_c_polarity_probe_support_radius_px": float(
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_SUPPORT_RADIUS_PX
            ),
            "appendix_c_local_c_polarity_probe_sigma_px": float(
                APPENDIX_C_LOCAL_C_POLARITY_PROBE_SIGMA_PX
            ),
            "appendix_c_local_c_polarity_probe_applied_fraction": float(
                appendix_c_local_c_polarity_probe_applied_fraction
            ),
            "appendix_c_local_c_polarity_probe_delta_l1_mean": float(
                appendix_c_local_c_polarity_probe_delta_l1_mean
            ),
            "appendix_c_local_c_polarity_probe_delta_abs_max": float(
                appendix_c_local_c_polarity_probe_delta_abs_max
            ),
            "appendix_c_local_c_polarity_probe_support_digest_nonempty_count": int(
                len(appendix_c_local_c_polarity_probe_support_digest_nonempty)
            ),
            "appendix_c_local_c_polarity_probe_support_digest_hash": (
                appendix_c_local_c_polarity_probe_support_digest_hash
            ),
            "spark_proxy_direct_force_mode": SPARK_PROXY_DIRECT_FORCE_MODE,
            "spark_proxy_direct_force_scale": float(SPARK_PROXY_DIRECT_FORCE_SCALE),
            "spark_threshold_policy_id": SPARK_THRESHOLD_FORMULA_POLICY_ID,
            "spark_threshold_policy_hash": SPARK_THRESHOLD_FORMULA_POLICY_HASH,
            "spark_threshold_policy_hash_canonicalization": SPARK_THRESHOLD_FORMULA_CANONICALIZATION,
            "spark_threshold_formula": SPARK_THRESHOLD_FORMULA_EXPRESSION,
            "spark_threshold_base": float(spark_threshold_base),
            "spark_threshold_closure_slope": float(spark_threshold_closure_slope),
            "spark_proxy_direct_force_l1_mean": float(spark_proxy_direct_force_l1_mean),
            "spark_proxy_direct_force_l1_p95": float(spark_proxy_direct_force_l1_p95),
            "spark_proxy_direct_force_abs_max_mean": float(spark_proxy_direct_force_abs_max_mean),
            "spark_proxy_direct_force_abs_max_p95": float(spark_proxy_direct_force_abs_max_p95),
            "spark_proxy_direct_force_step_witness_stage": "post_core_pre_closure",
            "spark_proxy_pixels_mean": float(spark_proxy_pixels_mean),
            "spark_proxy_pixels_p95": float(spark_proxy_pixels_p95),
            "spark_proxy_pixels_max": float(spark_proxy_pixels_max),
            "spark_proxy_score_mean_mean": float(spark_proxy_score_mean_mean),
            "spark_proxy_score_max_mean": float(spark_proxy_score_max_mean),
            "spark_proxy_active_step_fraction": float(spark_proxy_active_step_fraction),
            "spark_proxy_active_run_count": int(spark_proxy_active_run_count),
            "spark_proxy_active_run_length_mean": float(spark_proxy_active_run_length_mean),
            "spark_proxy_active_run_length_max": int(spark_proxy_active_run_length_max),
            "spark_proxy_interface_concentration_mean": float(spark_proxy_interface_concentration_mean),
            "spark_proxy_interface_concentration_p95": float(spark_proxy_interface_concentration_p95),
            "spark_proxy_feedback_surface_separation_active": True,
            "spark_proxy_feedback_direct_surface_step_witness_stage": "post_core_pre_closure",
            "spark_proxy_feedback_indirect_surface_step_witness_stage": "post_closure",
            "spark_proxy_feedback_indirect_births_step_mean": float(closure_births_step_mean),
            "homeostat_source_scope": HOMEOSTAT_PROVENANCE_SOURCE_SCOPE,
            "homeostat_allow_post_intervention_source": bool(HOMEOSTAT_ALLOW_POST_INTERVENTION_SOURCE),
            "homeostat_uses_post_intervention_source": False,
            "homeostat_source_guard_policy_id": HOMEOSTAT_SOURCE_GUARD_POLICY_ID,
            "A_active_threshold": float(HOMEOSTAT_A_ACTIVE_THRESHOLD),
            "A_active_mask_source": HOMEOSTAT_A_ACTIVE_MASK_SOURCE,
            "A_active_morph_cleanup": HOMEOSTAT_A_ACTIVE_MORPH_CLEANUP,
            "A_active_policy_id": HOMEOSTAT_A_ACTIVE_POLICY_ID,
            "low_bandwidth_policy_id": HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
            "homeostat_semantics_manifest": HOMEOSTAT_SEMANTICS_MANIFEST,
            "guard_schema_version": GUARD_SCHEMA_VERSION,
            "v_guard_active": True,
            "v_guard_mode": V_GUARD_MODE,
            "v_guard_ref_quantile": float(V_GUARD_REF_QUANTILE),
            "v_guard_ref_multiplier": float(V_GUARD_REF_MULTIPLIER),
            "v_guard_radius_min": float(V_GUARD_RADIUS_MIN),
            "v_guard_quantile_q": float(V_GUARD_REF_QUANTILE),
            "v_guard_quantile_method": V_GUARD_QUANTILE_METHOD,
            "v_guard_reference_stat": V_GUARD_REFERENCE_STAT,
            "v_guard_stage": V_GUARD_STAGE,
            "v_guard_step_witness_stage": "post_v_guard",
            "v_guard_radius_floor": float(V_GUARD_RADIUS_MIN),
            "v_guard_floor_active_frac": float(v_guard_floor_active_frac),
            "v_guard_nonfinite_input_frac_mean": float(v_guard_nonfinite_input_frac_mean),
            "v_guard_nonfinite_input_frac_p95": float(v_guard_nonfinite_input_frac_p95),
            "v_guard_radius_mean": float(v_guard_radius_mean),
            "v_guard_radius_p95": float(v_guard_radius_p95),
            "v_guard_scale_mean": float(v_guard_scale_mean),
            "v_guard_scale_p95": float(v_guard_scale_p95),
            "v_guard_severity_mean": float(v_guard_severity_mean),
            "v_guard_severity_p95": float(v_guard_severity_p95),
            "v_guard_aggregation_policy_id": V_GUARD_AGGREGATION_POLICY_ID,
            "v_guard_claim_gate_enabled": bool(V_GUARD_CLAIM_GATE_ENABLED),
            "v_guard_claim_gate_policy_id": V_GUARD_CLAIM_GATE_POLICY_ID,
            "readback_beta_rb": float(readback_beta_rb),
            "readback_null_mode": READBACK_NULL_MODE,
            "readback_null_policy_id": READBACK_NULL_POLICY_ID,
            "readback_delay_steps": int(READBACK_DELAY_STEPS),
            "readback_delay_warmup_fraction": float(readback_delay_warmup_fraction),
            "readback_delay_active_fraction": float(readback_delay_active_fraction),
            "readback_shuffle_seed": int(READBACK_SHUFFLE_SEED),
            "readback_shuffle_policy": READBACK_SHUFFLE_POLICY,
            "rb_injection_norm_tail200_mean": float(rb_injection_norm_tail200_mean),
            "rb_injection_norm_tail200_p95": float(rb_injection_norm_tail200_p95),
            "rb_injection_norm_tail_window_steps": int(min(200, len(READBACK_INJECTION_NORM_STEP_SAMPLES))),
            "rb_term_metric_update_norm_tail200_mean": float(rb_term_metric_update_norm_tail200_mean),
            "rb_term_metric_update_norm_tail200_p95": float(rb_term_metric_update_norm_tail200_p95),
            "rb_term_metric_update_norm_tail_window_steps": int(
                min(200, len(READBACK_TERM_UPDATE_NORM_STEP_SAMPLES))
            ),
            "rb_term_metric_update_norm_early200_mean": float(rb_term_metric_update_norm_early200_mean),
            "rb_term_metric_update_norm_early200_p95": float(rb_term_metric_update_norm_early200_p95),
            "rb_term_metric_update_norm_early_window_steps": int(
                min(200, len(READBACK_TERM_UPDATE_NORM_STEP_SAMPLES))
            ),
            "J_guard_mode": J_GUARD_MODE,
            "J_guard_radius_max": float(J_GUARD_RADIUS_MAX),
            "J_guard_rational_p": float(J_GUARD_RATIONAL_P),
            "J_guard_radius_eps": float(J_GUARD_RADIUS_EPS),
            "J_guard_step_witness_stage": "post_J_guard",
            "J_guard_scale_mean": float(j_guard_scale_mean),
            "J_guard_scale_p95": float(j_guard_scale_p95),
            "J_guard_severity_mean": float(j_guard_severity_mean),
            "J_guard_severity_p95": float(j_guard_severity_p95),
            "J_guard_aggregation_policy_id": J_GUARD_AGGREGATION_POLICY_ID,
            "metric_reg_policy_id": METRIC_REG_POLICY_ID,
            "metric_reg_mode": METRIC_REG_MODE,
            "metric_detg_ref_method": METRIC_DETG_REF_METHOD,
            "metric_detg_ref_quantile": float(METRIC_DETG_REF_QUANTILE),
            "metric_detg_floor_frac": float(METRIC_DETG_FLOOR_FRAC),
            "metric_detg_cap_mult": float(METRIC_DETG_CAP_MULT),
            "metric_eig_floor_frac": float(METRIC_EIG_FLOOR_FRAC),
            "metric_eig_shift_max_frac": float(METRIC_EIG_SHIFT_MAX_FRAC),
            "metric_emergency_detg_min": float(METRIC_EMERGENCY_DETG_MIN),
            "metric_reg_severity_mean": float(metric_reg_severity_mean),
            "metric_reg_severity_p95": float(metric_reg_severity_p95),
            "metric_reg_fallback_frac": float(metric_reg_fallback_frac),
            "metric_reg_severity_step_mean": float(metric_reg_severity_step_mean),
            "metric_reg_severity_step_p95": float(metric_reg_severity_step_p95),
            "metric_reg_fallback_frac_step_mean": float(metric_reg_fallback_frac_step_mean),
            "metric_reg_step_witness_stage": "post_closure",
            "K_reg_policy_id": K_REG_POLICY_ID,
            "K_reg_mode": K_REG_MODE,
            "K_rel_eig_floor_frac": float(K_REL_EIG_FLOOR_FRAC),
            "K_rel_eig_shift_max_frac": float(K_REL_EIG_SHIFT_MAX_FRAC),
            "K_rel_det_floor_frac": float(K_REL_DET_FLOOR_FRAC),
            "K_emergency_det_min": float(K_EMERGENCY_DET_MIN),
            "K_emergency_eig_min": float(K_EMERGENCY_EIG_MIN),
            "K_reg_severity_mean": float(k_reg_severity_mean),
            "K_reg_severity_p95": float(k_reg_severity_p95),
            "K_reg_severity_step_mean": float(k_reg_severity_step_mean),
            "K_reg_severity_step_p95": float(k_reg_severity_step_p95),
            "eig_shift_rel_mean": float(eig_shift_rel_mean),
            "eig_shift_rel_max": float(eig_shift_rel_max),
            "eig_shift_rel_step_mean": float(eig_shift_rel_step_mean),
            "eig_shift_rel_step_max": float(eig_shift_rel_step_max),
            "K_reg_step_witness_stage": "post_closure",
            "K_reg_trace_abs_ref_mean": float(k_reg_trace_abs_ref_mean),
            "K_reg_trace_abs_max_p95": float(k_reg_trace_abs_max_p95),
            "I_cap_fraction": float(I_cap_fraction),
            "I_birth_gate_fraction": float(I_birth_gate_fraction),
            "I_cap_severity_mean": float(i_cap_severity_mean),
            "I_cap_severity_p95": float(i_cap_severity_p95),
            "I_cap_severity_policy_id": I_CAP_SEVERITY_POLICY_ID,
            "I_birth_gate_pressure_mean": float(i_birth_gate_pressure_mean),
            "I_birth_gate_pressure_p95": float(i_birth_gate_pressure_p95),
            "I_birth_gate_pressure_policy_id": I_BIRTH_GATE_PRESSURE_POLICY_ID,
            "identity_step_witness_stage": "post_closure",
            "n_active_step_mean": float(n_active_step_mean),
            "n_active_step_p95": float(n_active_step_p95),
            "n_active_step_max": float(n_active_step_max),
            "I_mass_step_mean": float(I_mass_step_mean),
            "I_mass_step_p95": float(I_mass_step_p95),
            "I_mass_step_max": float(I_mass_step_max),
            "I_cont_mass_step_mean": float(I_cont_mass_step_mean),
            "I_cont_mass_step_p95": float(I_cont_mass_step_p95),
            "I_cont_mass_step_max": float(I_cont_mass_step_max),
            "identity_births_step_total": float(closure_births_step_total),
            "identity_births_step_mean": float(closure_births_step_mean),
            "identity_prunes_step_total": float(closure_prunes_step_total),
            "identity_prunes_step_mean": float(closure_prunes_step_mean),
            "identity_proxy_band_ratio_mean": float(identity_proxy_band_ratio_mean),
            "identity_proxy_band_ratio_p95": float(identity_proxy_band_ratio_p95),
            "identity_proxy_band_step_witness_stage": "post_closure",
            "C_primary_upper_cap_mode": "nonneg_only_primary",
            "C_emergency_abs_cap": float(C_emergency_abs_cap),
            "C_init_clip_max": float(C_init_clip_max),
            "dt_adv_fallback_fraction": float(dt_adv_fallback_fraction),
            "C_primary_upper_clip_applied_frac": float(c_primary_upper_clip_applied_frac),
            "C_emergency_fallback_frac": float(c_emergency_fallback_frac),
            "C_emergency_fallback_severity_mean": float(c_emergency_fallback_severity_mean),
            "C_emergency_fallback_severity_p95": float(c_emergency_fallback_severity_p95),
            "C_emergency_fallback_policy_id": C_EMERGENCY_FALLBACK_POLICY_ID,
            "C_emergency_fallback_step_witness_stage": "post_closure",
            "coherence_conservation_error_abs_mean": float(coherence_conservation_error_abs_mean),
            "coherence_conservation_error_abs_p95": float(coherence_conservation_error_abs_p95),
            "coherence_conservation_error_abs_max": float(coherence_conservation_error_abs_max),
            "coherence_conservation_error_source": "abs((mass-target_mass0)/target_mass0)",
            "coherence_projection_observability_policy_id": COHERENCE_PROJECTION_OBSERVABILITY_POLICY_ID,
            "coherence_projection_applied_fraction": float(coherence_projection_applied_fraction),
            "coherence_projection_step_witness_stage": "post_core_pre_closure",
            "coherence_projection_restoration_logged": True,
            "fallback_triggered": fallback_triggered,
        }
        sidecar_payload = _build_homeostat_config_payload(
            homeostat_run_summary=homeostat_run_summary,
            dt_policy=dt_policy,
            dt_summary=dt_summary,
        )
        homeostat_run_summary["homeostat_config_hash"] = sidecar_payload.get("homeostat_config_hash")
        homeostat_run_summary["homeostat_config_hash_canonicalization"] = HOMEOSTAT_HASH_CANONICALIZATION
        sidecar_paths: list[Path] = []
        if telemetry_jsonl_path_for_run:
            telemetry_sidecar_base = Path(telemetry_jsonl_path_for_run)
            # Primary: per-telemetry sidecar path, safe under concurrent readback runs.
            sidecar_paths.append(telemetry_sidecar_base.with_suffix(".homeostat_config.json"))
            # Compatibility: legacy shared filename in the telemetry directory.
            sidecar_paths.append(telemetry_sidecar_base.with_name("homeostat_config.json"))
        if HEADLESS_MODE and STORAGE_MODE == "disk":
            sidecar_paths.append(Path(SNAPSHOT_DIR) / "homeostat_config.json")
        sidecar_paths_unique: list[Path] = []
        seen_sidecars: set[str] = set()
        for p in sidecar_paths:
            key = str(p.resolve()) if p.is_absolute() else str((ROOT_DIR / p).resolve())
            if key in seen_sidecars:
                continue
            seen_sidecars.add(key)
            sidecar_paths_unique.append(p)
        sidecar_written_paths: list[str] = []
        for p in sidecar_paths_unique:
            out_path = _write_homeostat_config_sidecar(p, sidecar_payload)
            if out_path is not None:
                sidecar_written_paths.append(out_path)
        if sidecar_written_paths:
            homeostat_run_summary["homeostat_config_json"] = sidecar_written_paths[0]
            homeostat_run_summary["homeostat_config_json_paths"] = sidecar_written_paths
        if HEADLESS_MODE and snap_mgr is not None:
            snap_mgr.update_meta(**homeostat_run_summary)
        _hook("run_summary", **homeostat_run_summary)

        final_nonlocal_mean, final_nonlocal_rms = compute_nonlocal_diagnostics(C)
        print(
            f"[HEADLESS DONE] steps={step_counter}  dt={dt_hist[-1]:.3e}  "
            f"mass={mass_hist[-1]:.4f}  I_mass={I_mass_hist[-1]:.4f}  ids={ids_hist[-1]}"
        )
        if readback_hooks.enabled:
            hook_summary = readback_hooks.summary()
            print(
                f"[HOOKS] records={hook_summary['records']}  steps={hook_summary['steps']}  "
                f"missing_steps={len(hook_missing_steps)}"
            )
            if hook_missing_steps:
                print(f"[HOOKS] first_missing={hook_missing_steps[0]}")
        print(
            f"[EVENT] spark_score_mean={float(last_event_state['spark_score_mean_t'].item()):.6e}  "
            f"spark_score_max={float(last_event_state['spark_score_max_t'].item()):.6e}  "
            f"collapse_score_mean={last_collapse_score_mean:.6e}  "
            f"collapse_score_max={last_collapse_score_max:.6e}  "
            f"closure_birth_score={float(last_closure_state['birth_score_t'].item()):.6e}  "
            f"closure_sparks_factor={float(last_closure_state['sparks_factor_t'].item()):.6e}  "
            f"closure_mass_factor={float(last_closure_state['mass_factor_t'].item()):.6e}  "
            f"closure_interval_factor={float(last_closure_state['interval_factor_t'].item()):.6e}  "
            f"closure_births={float(last_closure_state['n_new_t'].item()):.6e}"
        )
        print(
            f"[NONLOCAL] mode={nonlocal_mode}  strength={nonlocal_strength:.3f}  "
            f"term_mean={final_nonlocal_mean:.6e}  term_rms={final_nonlocal_rms:.6e}"
        )
        if operator_diagnostics:
            print(
                f"[OPERATOR] detK_mean={float(last_operator_state['detK_mean_t'].item()):.6e}  "
                f"detK_min={float(last_operator_state['detK_min_t'].item()):.6e}  "
                f"condK_mean={float(last_operator_state['condK_mean_t'].item()):.6e}  "
                f"condK_max={float(last_operator_state['condK_max_t'].item()):.6e}  "
                f"detg_mean={float(last_operator_state['detg_mean_t'].item()):.6e}  "
                f"detg_min={float(last_operator_state['detg_min_t'].item()):.6e}  "
                f"g_drift_rms={float(last_operator_state['g_drift_rms_t'].item()):.6e}  "
                f"deg_detK_frac={float(last_operator_state['degeneracy_detK_frac_t'].item()):.6e}  "
                f"deg_condK_frac={float(last_operator_state['degeneracy_condK_frac_t'].item()):.6e}  "
                f"deg_detg_frac={float(last_operator_state['degeneracy_detg_frac_t'].item()):.6e}"
            )
        if domain_mode == "adaptive" and domain_adapt_strength > 0.0:
            print(
                f"[DOMAIN] applied={float(last_domain_state['applied_t'].item()):.0f}  "
                f"scale={float(last_domain_state['scale_t'].item()):.6f}  "
                f"pressure={float(last_domain_state['pressure_t'].item()):.6e}  "
                f"mass_rel_error={float(last_domain_state['mass_rel_error_t'].item()):.6e}  "
                f"mass_target_rel_error={float(last_domain_state['mass_target_rel_error_t'].item()):.6e}  "
                f"I_mass_rel_error={float(last_domain_state['I_mass_rel_error_t'].item()):.6e}"
            )
        if HOMEOSTAT_H1_ENABLED or HOMEOSTAT_H2_REQUESTED:
            print(
                f"[HOMEOSTAT] enabled_fraction={homeostat_run_summary['homeostat_enabled_fraction']:.6f}  "
                f"engaged_fraction={homeostat_run_summary['homeostat_engaged_fraction']:.6f}  "
                f"saturation_fraction={homeostat_run_summary['homeostat_saturation_fraction']:.6f}  "
                f"domain_scale_ratio_med={homeostat_run_summary['domain_scale_ratio_median']:.6f}  "
                f"domain_cap_hit_fraction={homeostat_run_summary['domain_cap_hit_fraction']:.6f}  "
                f"validity={homeostat_run_summary['homeostat_validity']}"
            )

    # Create animation from saved snapshots. P29 diagnostic runs can opt out of
    # non-diagnostic animation export without changing solver/readback behavior.
    if snap_mgr.has_data():
        if SKIP_HEADLESS_ANIMATION:
            print(f"[ANIMATION] Skipped by RC_HEADLESS_SKIP_ANIMATION=1 after {len(snap_mgr.steps)} snapshots.")
        else:
            print(f"[ANIMATION] Processing {len(snap_mgr.steps)} snapshots...")
            if STORAGE_MODE == 'disk':
                create_animation_streaming(SNAPSHOT_DIR, fps=ARGS.fps, interval=ARGS.animate_interval, two_pass=ARGS.two_pass)
            else:
                snapshot_data = snap_mgr.get_all()
                create_animation_from_snapshots(snapshot_data)
        snap_mgr.cleanup()
