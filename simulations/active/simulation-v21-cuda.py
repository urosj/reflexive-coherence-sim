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

import os
import atexit
import json
import hashlib
import math
import argparse
from collections import deque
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

SIM_FAMILY = "v21"
SIM_VERSION = "v21"
GUARD_SCHEMA_VERSION = "v19_guard_v1"
SIM_SCRIPT_PATH = Path(__file__).resolve()
SIM_SCRIPT_NAME = SIM_SCRIPT_PATH.name
SIM_SCRIPT_RELATIVE = str(Path("simulations/active") / SIM_SCRIPT_NAME)
SIM_SCRIPT_HASH = hashlib.sha256(SIM_SCRIPT_PATH.read_bytes()).hexdigest()
PARENT_SIM_FAMILY = "v19"
PARENT_SIM_PATH = Path(__file__).with_name("simulation-v19-cuda.py")
PARENT_SIM_SHA256 = "01de9d99873ebb92ee97275270c8c655d1833fb5dada2011c92cb48ff046bd81"
EXPLORE_LANE_NOTE = "v19_contract_compatible_explore_lane"
SPARK_SEMANTICS = "proxy_instability"
SPLIT_SEMANTICS = "none"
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
    "schema_id": "v21_lineage_declaration_v1",
    "sim_family": SIM_FAMILY,
    "sim_version": SIM_VERSION,
    "guard_schema_version": GUARD_SCHEMA_VERSION,
    "parent_sim_family": PARENT_SIM_FAMILY,
    "parent_sim_path": str(PARENT_SIM_PATH),
    "parent_sim_sha256": PARENT_SIM_SHA256,
    "semantic_state": "explore_only_contract_compatible_fork",
    "explore_lane_note": EXPLORE_LANE_NOTE,
    "spark_semantics": SPARK_SEMANTICS,
    "split_semantics": SPLIT_SEMANTICS,
    "semantic_deltas": [
        "v21_identity_distinct_from_v19",
        "v19_contract_compatible_explore_lane",
        "explicit_spark_proxy_semantics",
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

if ARGS.activity is not None:
    mapped = map_activity(float(ARGS.activity))
    ARGS.identity_cap_fraction = mapped["identity_cap_fraction"]
    ARGS.identity_birth_gate_fraction = mapped["identity_birth_gate_fraction"]
    ARGS.closure_softness = mapped["closure_softness"]
    ARGS.spark_softness = mapped["spark_softness"]
    ARGS.collapse_softness = mapped["collapse_softness"]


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


def compute_flux(C, g_xx, g_xy, g_yy, spark_mask, I_sum):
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
def rhs_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum):
    Jx, Jy, v_up, v_vp, sqrt_g, j_guard_state = compute_flux(C, g_xx, g_xy, g_yy, spark_mask, I_sum)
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

def rk2_step(C, g_xx, g_xy, g_yy, target_mass, spark_mask, I_sum):
    metric_samples_start = len(METRIC_REG_SEVERITY_SAMPLES)
    metric_fallback_start = len(METRIC_REG_FALLBACK_FRAC_SAMPLES)
    k_severity_start = len(K_REG_SEVERITY_SAMPLES)
    k_eig_rel_start = len(K_REG_EIG_SHIFT_REL_SAMPLES)
    dCdt1, Jx1, Jy1, v1, w1, j_guard_state_1 = rhs_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum)
    dt, dt_adv_fallback_used = estimate_dt(v1, w1)

    C_tilde = C + dt*dCdt1
    torch.clamp_(C_tilde, min=C_min)

    dCdt2, Jx2, Jy2, v2, w2, j_guard_state_2 = rhs_C(C_tilde, g_xx, g_xy, g_yy, spark_mask, I_sum)

    C_new = C + 0.5*dt*(dCdt1 + dCdt2)
    # v19 step-2: explicit emergency fallback accounting (non-finite containment only).
    nonfinite_mask = ~torch.isfinite(C_new)
    fallback_frac_step = float(torch.mean(nonfinite_mask.to(torch.float32)).item())
    if fallback_frac_step > 0.0:
        torch.nan_to_num(C_new, nan=0.0, posinf=C_emergency_abs_cap, neginf=C_min, out=C_new)
        torch.clamp_(C_new, min=C_min, max=C_emergency_abs_cap)
    else:
        torch.clamp_(C_new, min=C_min)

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


def step_core(C, g_xx, g_xy, g_yy, target_mass, spark_mask, I_sum):
    """Reflexive core phase."""
    return rk2_step(C, g_xx, g_xy, g_yy, target_mass, spark_mask, I_sum)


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

    # Runtime contract guard: H1/H2 mode flags must remain internally consistent.
    _assert_homeostat_runtime_contract()
    C, g_xx, g_xy, g_yy, dt, vu, vv, operator_state, guard_state = step_core(
        C, g_xx, g_xy, g_yy, target_mass0_value, spark_mask, core_I_sum
    )
    C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, domain_state = step_domain(
        C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, target_mass0_value, step_counter
    )
    mask_field = effective_domain_mask(domain_state["scale_t"], (C.shape[-2], C.shape[-1]), C.device)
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
            "homeostat_h1_enabled": HOMEOSTAT_H1_ENABLED,
            "homeostat_h2_requested": HOMEOSTAT_H2_REQUESTED,
            "homeostat_h2_enabled": HOMEOSTAT_H2_ENABLED,
            "homeostat_target": ARGS.homeostat_target,
            "homeostat_setpoint_policy": ARGS.homeostat_setpoint,
            "homeostat_setpoint_value": homeostat_runtime_state.get("setpoint"),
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

    # Create animation from saved snapshots
    if snap_mgr.has_data():
        print(f"[ANIMATION] Processing {len(snap_mgr.steps)} snapshots...")
        if STORAGE_MODE == 'disk':
            create_animation_streaming(SNAPSHOT_DIR, fps=ARGS.fps, interval=ARGS.animate_interval, two_pass=ARGS.two_pass)
        else:
            snapshot_data = snap_mgr.get_all()
            create_animation_from_snapshots(snapshot_data)
        snap_mgr.cleanup()
