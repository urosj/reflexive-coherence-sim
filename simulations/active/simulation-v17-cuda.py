"""
RC-PDE v17 CUDA: Paper-16 rotation runtime lane (CLI configured; no DSL/compiler rotation block).

Purpose:
  - Compose transport as J_total = J_RC + J_rot.
  - Support rotation modes: off, seed_only, warmup_vortex, reflexive_gradC, reflexive_J2, reflexive_J2_memory.
  - Emit provenance-safe telemetry plus rotation_config.json sidecar for audits.

Quick run commands (copy/paste):
  # Baseline parity envelope (rotation disabled)
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 2000 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode off

  # Canonical seed_only preset (init perturbation only; runtime J_rot stays off)
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03

  # Canonical warmup_vortex preset (runtime rotation warmup-limited)
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode warmup_vortex --rot-warmup-steps 200 --rot-warmup-ramp 20 --rot-warmup-decay 20 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05

  # Canonical reflexive_gradC preset
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05

  # Canonical reflexive_J2_memory preset
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode reflexive_J2_memory --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --rot-memory-gamma 0.05

  # Multi-vortex warmup from JSON (content hash stored in rot_params_resolved/sidecar)
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode warmup_vortex --rot-vortex-json path/to/vortices.json --rot-warmup-steps 200 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05

  # Telemetry/audit run (JSONL + per-run rotation_config.json in outputs/readback-telemetry)
  RC_READBACK_HOOKS=1 python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05

  # Compiled landscape init-field example (Cell-4)
  python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-nx512
  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 1200 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field outputs/landscapes/cell-4-nx512/init_field.npz --init-field-key C0 --rotation-mode warmup_vortex --rot-warmup-steps 200 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05

Tier wrappers:
  - Tier B: python experiments/scripts/run_readback_tierB.py --sim-script simulations/active/simulation-v17-cuda.py ...
  - Tier C: python experiments/scripts/run_readback_tierC.py --sim-script simulations/active/simulation-v17-cuda.py ...

Help:
  python simulations/active/simulation-v17-cuda.py --help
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
import argparse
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
print(f"Using device: {device}")
if torch.cuda.is_available():
    print(f"GPU: {torch.cuda.get_device_name(0)}")

def _parse_args():
    paper16_test_mode = os.environ.get("PAPER16_TEST_MODE", "0") == "1"
    parser = argparse.ArgumentParser(
        description="RC-PDE v17 CUDA simulation",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python simulations/active/simulation-v17-cuda.py\n"
            "  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode off\n"
            "  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03\n"
            "  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode warmup_vortex --rot-warmup-steps 200 --rot-warmup-ramp 20 --rot-warmup-decay 20 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05\n"
            "  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05\n"
            "  python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode reflexive_J2_memory --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --rot-memory-gamma 0.05\n"
            "  RC_READBACK_HOOKS=1 python simulations/active/simulation-v17-cuda.py --headless --headless-steps 800 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 50 --closure-mode soft --nonlocal-mode off --domain-mode fixed --rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05\n"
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
    parser.add_argument("--closure-mode", choices=["off", "soft", "full"], default="soft", help="Closure routing mode: off=L0 core-only (no events/closure identities), soft/full=closure active")
    parser.add_argument("--events-control-in-core", action="store_true", help="Ablation helper: allow L1 spark control signal in closure-mode=off (L0+L1, no L2)")
    parser.add_argument("--closure-softness", type=float, default=0.6, help="Blend from hard RC-III gates (0) to smoother field-driven closures (1)")
    parser.add_argument("--spark-softness", type=float, default=0.08, help="Soft spark transition width for continuous spark intensity")
    parser.add_argument("--collapse-softness", type=float, default=0.5, help="Soft collapse damping strength near id_min_mass")
    parser.add_argument("--nonlocal-mode", choices=["off", "on"], default="off", help="Enable/disable nonlocal PDE term")
    parser.add_argument("--nonlocal-strength", type=float, default=0.05, help="Nonlocal contribution strength")
    parser.add_argument("--nonlocal-kernel-passes", type=int, default=3, help="Smoothing passes used by nonlocal proxy term")
    parser.add_argument("--operator-diagnostics", action="store_true", help="Emit operator diagnostics metadata fields")
    parser.add_argument("--operator-diagnostics-interval", type=int, default=10, help="Interval for operator diagnostics collection")
    parser.add_argument("--domain-mode", choices=["fixed", "adaptive"], default="fixed", help="Domain mode: fixed mask or adaptive proxy scaling")
    parser.add_argument("--domain-adapt-strength", type=float, default=0.0, help="Adaptive-domain proxy strength (0 keeps fixed behavior)")
    parser.add_argument("--domain-adapt-interval", type=int, default=50, help="Adaptive-domain proxy update interval")
    parser.add_argument(
        "--rotation-mode",
        choices=["off", "seed_only", "warmup_vortex", "reflexive_gradC", "reflexive_J2", "reflexive_J2_memory"],
        default="off",
        help="Paper-16 rotation mode contract (v17 lane).",
    )
    parser.add_argument("--rot-omega", type=float, default=0.5, help="Rotation strength coefficient.")
    parser.add_argument("--rot-sigma", type=float, default=0.05, help="Rotation sigma in world units.")
    parser.add_argument("--rot-cap-speed", type=str, default="auto", help="Rotation speed cap (float or 'auto').")
    parser.add_argument("--rot-core-radius", type=float, default=0.0, help="Reserved optional core regularization radius.")
    parser.add_argument("--rot-warmup-steps", type=int, default=0, help="Warmup gate duration for warmup_vortex mode.")
    parser.add_argument("--rot-warmup-ramp", type=int, default=0, help="Optional warmup ramp steps.")
    parser.add_argument("--rot-warmup-decay", type=int, default=0, help="Optional warmup decay steps.")
    parser.add_argument("--rot-memory-gamma", type=float, default=0.05, help="Memory blending factor for reflexive_J2_memory.")
    parser.add_argument("--rot-seed-kind", choices=["ring", "gaussian"], default="ring", help="Seed/warmup vortex primitive kind.")
    parser.add_argument("--rot-seed-center", type=str, default="auto_com", help="Seed center: 'auto_com' or 'X,Y' world coordinates.")
    parser.add_argument("--rot-seed-strength", type=float, default=1.0, help="Seed/warmup vortex strength.")
    parser.add_argument("--rot-seed-radius", type=float, default=0.32, help="Seed/warmup vortex radius in world units.")
    parser.add_argument("--rot-seed-width", type=float, default=0.03, help="Seed ring width in world units.")
    parser.add_argument("--rot-vortex-json", type=str, default=None, help="Optional multi-vortex specification JSON path.")
    parser.add_argument(
        "--homeostat-mode",
        choices=["off", "domain", "balanced", "domain_plus_balanced"],
        default="off",
        help="Paper-17 homeostasis mode contract (v17-v2 lane).",
    )
    parser.add_argument(
        "--homeostat-target",
        choices=["A_active", "Rg", "core_mass_frac"],
        default="A_active",
        help="Paper-17 homeostasis target selector.",
    )
    parser.add_argument(
        "--homeostat-setpoint",
        choices=["init", "EMA", "VALUE"],
        default="init",
        help="Paper-17 homeostasis setpoint policy.",
    )
    parser.add_argument("--homeostat-gain", type=float, default=0.0, help="Paper-17 H1 controller gain.")
    parser.add_argument("--homeostat-cap", type=float, default=0.0, help="Paper-17 H1 controller action cap.")
    parser.add_argument(
        "--homeostat-ema-gamma",
        type=float,
        default=0.05,
        help="Paper-17 homeostasis EMA gamma for setpoint tracking.",
    )
    parser.add_argument(
        "--homeostat-source-shape",
        choices=["mask_high", "gradC_band"],
        default="mask_high",
        help="Balanced-only homeostasis source shape scaffold.",
    )
    parser.add_argument(
        "--homeostat-source-cap",
        type=float,
        default=0.0,
        help="Balanced-only homeostasis source cap scaffold.",
    )
    parser.add_argument(
        "--homeostat-source-balance",
        choices=["global", "local"],
        default="global",
        help="Balanced-only homeostasis source-balance scaffold.",
    )
    parser.add_argument(
        "--rot-test-force-j2-source",
        choices=["rc", "total"],
        default="rc",
        help=(
            "Paper-16 test-only fault injection for reflexive J2 provenance checks "
            "(requires PAPER16_TEST_MODE=1)."
            if paper16_test_mode
            else argparse.SUPPRESS
        ),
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
PAPER16_TEST_MODE = os.environ.get("PAPER16_TEST_MODE", "0") == "1"
ROT_TEST_FORCE_J2_SOURCE = ARGS.rot_test_force_j2_source if ARGS.rot_test_force_j2_source != "rc" else None


def _parse_rot_seed_center(raw: str) -> tuple[str, tuple[float, float] | None]:
    center = str(raw).strip()
    if center == "auto_com":
        return "auto_com", None
    parts = [p.strip() for p in center.split(",")]
    if len(parts) != 2:
        raise ValueError("--rot-seed-center must be 'auto_com' or 'X,Y'.")
    try:
        x = float(parts[0])
        y = float(parts[1])
    except ValueError as exc:
        raise ValueError("--rot-seed-center explicit form must parse as float pair X,Y.") from exc
    return "explicit", (x, y)


def _sha256_file_bytes(path: Path) -> str:
    try:
        payload = path.read_bytes()
    except Exception as exc:
        raise ValueError(f"--rot-vortex-json exists but is not readable: {path}") from exc
    return hashlib.sha256(payload).hexdigest()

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
if ARGS.rot_sigma <= 0.0:
    raise ValueError("--rot-sigma must be > 0")
if ARGS.rot_core_radius < 0.0:
    raise ValueError("--rot-core-radius must be >= 0")
if ARGS.rot_warmup_steps < 0:
    raise ValueError("--rot-warmup-steps must be >= 0")
if ARGS.rot_warmup_ramp < 0:
    raise ValueError("--rot-warmup-ramp must be >= 0")
if ARGS.rot_warmup_decay < 0:
    raise ValueError("--rot-warmup-decay must be >= 0")
if not (0.0 <= ARGS.rot_memory_gamma <= 1.0):
    raise ValueError("--rot-memory-gamma must be in [0, 1]")
if ARGS.rot_seed_radius <= 0.0:
    raise ValueError("--rot-seed-radius must be > 0")
if ARGS.rot_seed_width <= 0.0:
    raise ValueError("--rot-seed-width must be > 0")

rot_cap_speed_raw = str(ARGS.rot_cap_speed).strip().lower()
if rot_cap_speed_raw == "auto":
    rot_cap_speed_mode = "auto"
    rot_cap_speed_explicit = None
else:
    try:
        rot_cap_speed_explicit = float(rot_cap_speed_raw)
    except ValueError as exc:
        raise ValueError("--rot-cap-speed must be 'auto' or a positive float.") from exc
    if rot_cap_speed_explicit <= 0.0:
        raise ValueError("--rot-cap-speed explicit value must be > 0.")
    rot_cap_speed_mode = "explicit"

rot_seed_center_mode, rot_seed_center_value = _parse_rot_seed_center(ARGS.rot_seed_center)
if ARGS.rot_vortex_json:
    rot_vortex_json_path = Path(ARGS.rot_vortex_json).expanduser()
    if not rot_vortex_json_path.is_absolute():
        rot_vortex_json_path = ROOT_DIR / rot_vortex_json_path
    rot_vortex_json_path = rot_vortex_json_path.resolve()
    if not rot_vortex_json_path.exists():
        raise ValueError(f"--rot-vortex-json file not found: {rot_vortex_json_path}")
    rot_vortex_json_path_str = str(rot_vortex_json_path)
    rot_vortex_json_hash = _sha256_file_bytes(rot_vortex_json_path)
else:
    rot_vortex_json_path_str = None
    rot_vortex_json_hash = None

rotation_mode = ARGS.rotation_mode
if ARGS.rot_test_force_j2_source != "rc":
    if not PAPER16_TEST_MODE:
        raise ValueError(
            "--rot-test-force-j2-source is test-only; set PAPER16_TEST_MODE=1 to enable this injection."
        )
    if rotation_mode not in {"reflexive_J2", "reflexive_J2_memory"}:
        raise ValueError(
            "--rot-test-force-j2-source=total is only valid for reflexive_J2/reflexive_J2_memory modes."
        )

if rotation_mode == "off":
    rotation_source = "none"
elif rotation_mode == "seed_only":
    rotation_source = "seed_only"
elif rotation_mode == "warmup_vortex":
    rotation_source = "warmup_vortex"
elif rotation_mode == "reflexive_J2_memory":
    rotation_source = "reflexive_memory"
else:
    rotation_source = "reflexive_state"

if rotation_mode == "warmup_vortex":
    psi_builder_source = "prescribed"
elif rotation_mode == "reflexive_gradC":
    psi_builder_source = "gradC"
elif rotation_mode in {"reflexive_J2", "reflexive_J2_memory"}:
    psi_builder_source = "J_RC"
else:
    psi_builder_source = "none"

if rotation_mode in {"off", "seed_only", "warmup_vortex"}:
    rotation_model_class = "seed_or_schedule"
elif rotation_mode == "reflexive_J2_memory":
    rotation_model_class = "reflexive_memory"
else:
    rotation_model_class = "reflexive_constitutive"

memory_gamma = float(ARGS.rot_memory_gamma) if rotation_mode == "reflexive_J2_memory" else None
warmup_steps = int(ARGS.rot_warmup_steps)
rot_sigma_px = float(ARGS.rot_sigma) / max(float(ARGS.dx), 1e-12)
rot_blur_passes = max(1, int(np.ceil(2.0 * rot_sigma_px * rot_sigma_px)))

ROT_CFL_WARN = 0.25
ROT_CFL_FAIL = 0.50
ROT_SATURATION_SCALE = 0.2
ROT_SATURATION_FRAC_MAX = 0.10
THETA_ROT_MED_THRESH = 0.5
THETA_ROT_Q90_THRESH = 1.0
EPS_ROT = 1e-12


def _resolve_homeostat_source(mode: str) -> str:
    if mode == "off":
        return "none"
    if mode == "domain":
        return "domain_remap_policy"
    if mode == "balanced":
        return "balanced_source_sink"
    return "domain_remap_policy+balanced_source_sink"


def _resolve_homeostat_model_class(mode: str) -> str:
    if mode == "off":
        return "rc_v16"
    if mode == "domain":
        return "homeostat_domain_v1"
    if mode == "balanced":
        return "homeostat_balanced_v1"
    return "homeostat_domain+balanced_v1"


def _resolve_model_class(*, rotation_mode_name: str, rotation_class_name: str, homeostat_mode_name: str) -> str:
    homeostat_class = _resolve_homeostat_model_class(homeostat_mode_name)
    rotation_class = (
        "rotation_off_v1"
        if rotation_mode_name == "off"
        else f"rotation_{rotation_class_name}_v1"
    )
    if homeostat_mode_name == "off":
        return "rc_v16" if rotation_mode_name == "off" else rotation_class
    if rotation_mode_name == "off":
        return homeostat_class
    return f"{homeostat_class}+{rotation_class}"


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


HOMEOSTAT_MODE = ARGS.homeostat_mode
HOMEOSTAT_SOURCE = _resolve_homeostat_source(HOMEOSTAT_MODE)
MODEL_CLASS = _resolve_model_class(
    rotation_mode_name=rotation_mode,
    rotation_class_name=rotation_model_class,
    homeostat_mode_name=HOMEOSTAT_MODE,
)
HOMEOSTAT_H1_ENABLED = HOMEOSTAT_MODE in {"domain", "domain_plus_balanced"}
HOMEOSTAT_H2_REQUESTED = HOMEOSTAT_MODE in {"balanced", "domain_plus_balanced"}
# Iteration-5 contract guard: keep balanced H2 insertion disabled in v17-v2.
HOMEOSTAT_H2_ENABLED = False
HOMEOSTAT_RUNTIME_INSERTION_ENABLED = HOMEOSTAT_H1_ENABLED
if HOMEOSTAT_H1_ENABLED:
    HOMEOSTAT_RUNTIME_GUARD_REASON = "H1 domain insertion active; H2 balanced path deferred."
elif HOMEOSTAT_H2_REQUESTED:
    HOMEOSTAT_RUNTIME_GUARD_REASON = "H1 inactive in current mode; H2 balanced path deferred."
else:
    HOMEOSTAT_RUNTIME_GUARD_REASON = "Homeostat mode off: no controller insertion active."
HOMEOSTAT_BALANCED_PENDING_NOTE = (
    "Balanced source-sink mode is not implemented in Iteration-5; runtime keeps H2 disabled."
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
            "Iteration-5 contract violation: H2 insertion must remain disabled in v17-v2."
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


def _build_intervention_config_payload(
    *,
    dt_policy: str,
    dt_summary: dict[str, object],
    rotation_config_payload: dict[str, object] | None,
    homeostat_config_payload: dict[str, object] | None,
) -> dict[str, object]:
    payload = {
        "intervention_bundle_version": "v1",
        "model_class": MODEL_CLASS,
        "rotation_mode": rotation_mode,
        "homeostat_mode": HOMEOSTAT_MODE,
        "homeostat_source": HOMEOSTAT_SOURCE,
        "dt_policy": dt_policy,
        "dt_hash": dt_summary.get("dt_hash"),
        "dt_summary": {
            "dt_min": dt_summary.get("dt_min"),
            "dt_median": dt_summary.get("dt_median"),
            "dt_max": dt_summary.get("dt_max"),
            "dt_mean": dt_summary.get("dt_mean"),
            "dt_count": dt_summary.get("dt_count"),
            "dt_unique_rounded": dt_summary.get("dt_unique_rounded"),
        },
        "rotation_config_hash": (
            rotation_config_payload.get("rotation_config_hash")
            if isinstance(rotation_config_payload, dict)
            else None
        ),
        "homeostat_config_hash": (
            homeostat_config_payload.get("homeostat_config_hash")
            if isinstance(homeostat_config_payload, dict)
            else None
        ),
        "homeostat_semantics_manifest": HOMEOSTAT_SEMANTICS_MANIFEST,
        "rotation_params_resolved": rot_params_resolved,
        "homeostat_params_resolved": HOMEOSTAT_PARAMS_RESOLVED,
    }
    payload["intervention_config_hash"] = _hash_jsonish(payload)
    return payload


def _write_intervention_config_sidecar(path: Path, payload: dict[str, object]) -> str | None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    except Exception:
        return None
    return str(path.resolve())

rot_params_resolved = {
    "rotation_mode": rotation_mode,
    "omega": float(ARGS.rot_omega),
    "rot_sigma_world": float(ARGS.rot_sigma),
    "rot_sigma_px": float(rot_sigma_px),
    "rot_blur_passes": int(rot_blur_passes),
    "rot_cap_speed_mode": rot_cap_speed_mode,
    "rot_cap_speed_explicit": rot_cap_speed_explicit,
    "rot_core_radius": float(ARGS.rot_core_radius),
    "rot_warmup_steps": int(ARGS.rot_warmup_steps),
    "rot_warmup_ramp": int(ARGS.rot_warmup_ramp),
    "rot_warmup_decay": int(ARGS.rot_warmup_decay),
    "rot_memory_gamma": memory_gamma,
    "rot_seed_kind": ARGS.rot_seed_kind,
    "rot_seed_center_mode": rot_seed_center_mode,
    "rot_seed_center": list(rot_seed_center_value) if rot_seed_center_value is not None else None,
    "rot_seed_strength": float(ARGS.rot_seed_strength),
    "rot_seed_radius": float(ARGS.rot_seed_radius),
    "rot_seed_width": float(ARGS.rot_seed_width),
    "rot_vortex_json_path": rot_vortex_json_path_str,
    "rot_vortex_json_hash": rot_vortex_json_hash,
}
if ARGS.rot_test_force_j2_source != "rc":
    rot_params_resolved["rot_test_force_j2_source"] = ARGS.rot_test_force_j2_source

# Resolved at runtime after C initialization.
rotation_seed_specs_resolved: list[dict[str, object]] = []
rotation_psi_preset = None
rotation_psi_memory_state = None
last_rotation_step_diag = {}
telemetry_jsonl_path_for_run: str | None = None

if ARGS.activity is not None:
    mapped = map_activity(float(ARGS.activity))
    ARGS.identity_cap_fraction = mapped["identity_cap_fraction"]
    ARGS.identity_birth_gate_fraction = mapped["identity_birth_gate_fraction"]
    ARGS.closure_softness = mapped["closure_softness"]
    ARGS.spark_softness = mapped["spark_softness"]
    ARGS.collapse_softness = mapped["collapse_softness"]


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
lam_pot     = 0.5 * negctrl_lam_scale
xi_grad     = 0.2
zeta_flux   = 0.001
try:
    readback_beta_rb = max(0.0, float(os.environ.get("RC_READBACK_BETA_RB", "1.0")))
except ValueError:
    readback_beta_rb = 1.0
zeta_flux_eff = zeta_flux * readback_beta_rb
kappa_grad  = 2.0
metric_blend = 0.0225
if ARGS.metric_blend is not None:
    metric_blend = ARGS.metric_blend
mobility    = 0.2
C_min, C_max = 0.0, 5.0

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
eta_id                = 0.1   # identity -> geometry coupling
alpha_id              = 0.08   # identity -> coherence source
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
vel_max_cap = 3.0

# Spark detection
spark_rel_det_thresh  = 0.15
spark_rel_grad_thresh = 0.30

# Metric regularisation
G_ABS_MAX   = 10.0
DETG_MIN    = 1e-3
DETG_MAX    = 1e3
DETK_MIN    = float(ARGS.detk_min)
DETK_REG_MODE = ARGS.detk_reg_mode
EIG_MIN = float(ARGS.eig_min)
EIG_SHIFT_MAX = None if ARGS.eig_shift_max is None else float(ARGS.eig_shift_max)
K_ISO_EPS = float(ARGS.k_iso_eps)
OP_CONDK_OCC_THRESH = 1e3
OP_DETK_OCC_THRESH  = 10.0 * DETK_MIN
OP_DETG_OCC_THRESH  = 10.0 * DETG_MIN
DOMAIN_SCALE_GAIN = 0.15

eps = 1e-12
FIELD_PERSIST_Q = float(os.environ.get("RC_FIELD_PERSIST_Q", "0.05"))
FIELD_PERSIST_DOWNSAMPLE = max(1, int(os.environ.get("RC_FIELD_PERSIST_DOWNSAMPLE", "4")))

# Paper-14 iteration-2.1: in-memory stage hooks (no persistence yet).
readback_hooks = InMemoryHookRecorder(enabled=(os.environ.get("RC_READBACK_HOOKS", "1") != "0"))
hook_missing_steps = []
atexit.register(readback_hooks.close)


def _hook_step():
    return int(step_counter) if "step_counter" in globals() else None


def _hook(stage, **payload):
    global telemetry_jsonl_path_for_run
    if not readback_hooks.enabled:
        return
    if not getattr(_hook, "_configured", False):
        if "HEADLESS_MODE" in globals() and HEADLESS_MODE:
            telemetry_path = default_telemetry_jsonl_path(
                sim_tag=os.path.splitext(os.path.basename(__file__))[0],
                seed=ARGS.seed,
            )
            readback_hooks.enable_jsonl(
                telemetry_path,
                metadata={
                    "sim_version": os.path.splitext(os.path.basename(__file__))[0],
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
                    "negctrl_lam_scale": negctrl_lam_scale,
                    "detk_floor": DETK_MIN,
                    "detk_reg_mode": DETK_REG_MODE,
                    "eig_min": EIG_MIN,
                    "eig_shift_max": EIG_SHIFT_MAX,
                    "k_iso_eps": K_ISO_EPS,
                    "field_support_q": FIELD_PERSIST_Q,
                    "field_metric_downsample": FIELD_PERSIST_DOWNSAMPLE,
                    "rotation_mode": rotation_mode,
                    "rotation_source": rotation_source,
                    "psi_builder_source": psi_builder_source,
                    "rotation_model_class": rotation_model_class,
                    "warmup_steps": warmup_steps,
                    "memory_gamma": memory_gamma,
                    "rot_test_force_j2_source": ROT_TEST_FORCE_J2_SOURCE,
                    "rot_vortex_json_path": rot_vortex_json_path_str,
                    "rot_vortex_json_hash": rot_vortex_json_hash,
                    "rot_params_resolved": rot_params_resolved,
                    "rot_cfl_warn": ROT_CFL_WARN,
                    "rot_cfl_fail": ROT_CFL_FAIL,
                    "rot_saturation_scale": ROT_SATURATION_SCALE,
                    "rot_saturation_frac_max": ROT_SATURATION_FRAC_MAX,
                    "theta_rot_med_thresh": THETA_ROT_MED_THRESH,
                    "theta_rot_q90_thresh": THETA_ROT_Q90_THRESH,
                    "eps_rot": EPS_ROT,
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


def _parse_rot_center_value(raw_center: object) -> tuple[str, tuple[float, float] | None]:
    if raw_center is None:
        return "auto_com", None
    if isinstance(raw_center, str):
        mode, value = _parse_rot_seed_center(raw_center)
        if mode == "auto_com":
            return "auto_com", None
        return "explicit", value
    if isinstance(raw_center, (list, tuple)) and len(raw_center) == 2:
        return "explicit", (float(raw_center[0]), float(raw_center[1]))
    if isinstance(raw_center, dict):
        if "x" in raw_center and "y" in raw_center:
            return "explicit", (float(raw_center["x"]), float(raw_center["y"]))
    raise ValueError("Vortex center must be auto_com or an explicit 2D coordinate.")


def _compute_center_of_mass_world(C_ref):
    w = torch.clamp(C_ref, min=0.0)
    w_sum = torch.sum(w)
    if float(w_sum.item()) <= eps:
        return 0.5 * domain_x_max, 0.5 * domain_y_max
    cx = float((torch.sum(w * Xg) / (w_sum + eps)).item())
    cy = float((torch.sum(w * Yg) / (w_sum + eps)).item())
    return cx, cy


def _build_vortex_psi_field(kind, cx, cy, strength, radius, width):
    r2 = (Xg - float(cx)) * (Xg - float(cx)) + (Yg - float(cy)) * (Yg - float(cy))
    r = torch.sqrt(torch.clamp(r2, min=0.0))
    radius_eff = max(float(radius), 1e-6)
    if kind == "gaussian":
        profile = torch.exp(-0.5 * (r / radius_eff) ** 2)
    elif kind == "ring":
        width_eff = max(float(width), 1e-6)
        profile = torch.exp(-0.5 * ((r - radius_eff) / width_eff) ** 2)
    else:
        raise ValueError(f"Unsupported vortex kind: {kind}")
    return float(strength) * profile


def _resolve_rotation_seed_specs(C_ref):
    if rot_vortex_json_path_str is None:
        raw_specs = [
            {
                "kind": ARGS.rot_seed_kind,
                "center": ARGS.rot_seed_center,
                "strength": ARGS.rot_seed_strength,
                "radius": ARGS.rot_seed_radius,
                "width": ARGS.rot_seed_width,
            }
        ]
    else:
        with open(rot_vortex_json_path_str, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        if isinstance(payload, dict):
            raw_specs = payload.get("vortices")
            if raw_specs is None:
                raise ValueError("Vortex JSON object must contain key 'vortices'.")
        elif isinstance(payload, list):
            raw_specs = payload
        else:
            raise ValueError("Vortex JSON must be either a list or an object with 'vortices'.")

    com_center = _compute_center_of_mass_world(C_ref)
    resolved: list[dict[str, object]] = []
    for idx, raw in enumerate(raw_specs):
        if not isinstance(raw, dict):
            raise ValueError(f"Vortex spec at index {idx} must be an object.")
        kind = str(raw.get("kind", ARGS.rot_seed_kind))
        if kind not in {"ring", "gaussian"}:
            raise ValueError(f"Unsupported vortex kind in spec index {idx}: {kind}")
        center_mode, center_val = _parse_rot_center_value(raw.get("center", ARGS.rot_seed_center))
        if center_mode == "auto_com":
            center = com_center
        else:
            center = center_val
        assert center is not None
        resolved.append(
            {
                "kind": kind,
                "center_mode": center_mode,
                "center": [float(center[0]), float(center[1])],
                "strength": float(raw.get("strength", ARGS.rot_seed_strength)),
                "radius": float(raw.get("radius", ARGS.rot_seed_radius)),
                "width": float(raw.get("width", ARGS.rot_seed_width)),
            }
        )
    return resolved


def _build_rotation_psi_from_specs(specs):
    psi = torch.zeros_like(C)
    for spec in specs:
        cx, cy = spec["center"]
        psi = psi + _build_vortex_psi_field(
            kind=str(spec["kind"]),
            cx=float(cx),
            cy=float(cy),
            strength=float(spec["strength"]),
            radius=float(spec["radius"]),
            width=float(spec["width"]),
        )
    return psi


def _rotation_step_index(step_index):
    return max(int(step_index), 0)


def _to_float(value, default=0.0):
    if isinstance(value, (int, float)):
        return float(value)
    if hasattr(value, "item"):
        try:
            return float(value.item())
        except Exception:
            return float(default)
    return float(default)


def _to_float_or_none(value):
    try:
        out = float(value)
    except Exception:
        return None
    if not np.isfinite(out):
        return None
    return out


def _safe_corrcoef_flat(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    a_flat = a.reshape(-1)
    b_flat = b.reshape(-1)
    if a_flat.numel() == 0 or b_flat.numel() == 0:
        return torch.tensor(float("nan"), device=a.device)
    a_mu = torch.mean(a_flat)
    b_mu = torch.mean(b_flat)
    a_dev = a_flat - a_mu
    b_dev = b_flat - b_mu
    denom = torch.sqrt(torch.sum(a_dev * a_dev) * torch.sum(b_dev * b_dev) + eps)
    if float(denom.item()) <= eps:
        return torch.tensor(float("nan"), device=a.device)
    return torch.sum(a_dev * b_dev) / denom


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


def _runtime_j_rot_schedule_label():
    if rotation_mode == "warmup_vortex":
        return "warmup_only"
    if rotation_mode in {"reflexive_gradC", "reflexive_J2", "reflexive_J2_memory"}:
        return "always_on"
    return "off"


def _rotation_adds_runtime_flux():
    return rotation_mode in {"warmup_vortex", "reflexive_gradC", "reflexive_J2", "reflexive_J2_memory"}


def _build_rotation_config_payload(*, rot_run_summary, dt_policy, dt_summary):
    cap_speed_used = rot_run_summary.get("cap_speed_used_median")
    cap_speed_used = _to_float_or_none(cap_speed_used)
    seed_spec = {
        "seed_kind": ARGS.rot_seed_kind,
        "seed_center_mode": rot_seed_center_mode,
        "seed_center": list(rot_seed_center_value) if rot_seed_center_value is not None else None,
        "seed_strength": float(ARGS.rot_seed_strength),
        "seed_radius": float(ARGS.rot_seed_radius),
        "seed_width": float(ARGS.rot_seed_width),
        "vortex_json_path": rot_vortex_json_path_str,
        "vortex_json_hash": rot_vortex_json_hash,
        "seed_specs_resolved": rotation_seed_specs_resolved,
    }
    if rotation_seed_specs_resolved:
        first_spec = rotation_seed_specs_resolved[0]
        if isinstance(first_spec, dict):
            seed_spec["seed_center"] = first_spec.get("center")
            seed_spec["seed_center_mode"] = first_spec.get("center_mode", seed_spec["seed_center_mode"])

    cap_speed_mode = "explicit" if rot_cap_speed_mode == "explicit" else "auto"
    resolved_block = {
        "dx": float(dx),
        "dy": float(dy),
        "dt_policy": dt_policy,
        "dt": dt_summary.get("dt_median"),
        "dt_min": dt_summary.get("dt_min"),
        "dt_max": dt_summary.get("dt_max"),
        "dt_mean": dt_summary.get("dt_mean"),
        "dt_hash": dt_summary.get("dt_hash"),
        "cap_speed_mode": cap_speed_mode,
        "cap_speed_used": cap_speed_used,
        "cap_speed_used_min": _to_float_or_none(rot_run_summary.get("cap_speed_used_min")),
        "cap_speed_used_median": _to_float_or_none(rot_run_summary.get("cap_speed_used_median")),
        "cap_speed_used_max": _to_float_or_none(rot_run_summary.get("cap_speed_used_max")),
        "omega": float(ARGS.rot_omega),
        "sigma": float(ARGS.rot_sigma),
        "sigma_px": float(rot_sigma_px),
        "vortex_json_hash": rot_vortex_json_hash,
        "warmup_steps": int(ARGS.rot_warmup_steps),
        "warmup_ramp": int(ARGS.rot_warmup_ramp),
        "warmup_decay": int(ARGS.rot_warmup_decay),
        "memory_gamma": memory_gamma,
    }
    provenance_block = {
        "rotation_source": rotation_source,
        "psi_builder_source": psi_builder_source,
        "uses_total_flux": False,
        "adds_runtime_J_rot": _rotation_adds_runtime_flux(),
        "runtime_J_rot_schedule": _runtime_j_rot_schedule_label(),
    }
    audits_block = {
        "eps_warmup": _to_float_or_none(rot_run_summary.get("eps_warmup")),
        "theta_rot_med_thresh": THETA_ROT_MED_THRESH,
        "theta_rot_q90_thresh": THETA_ROT_Q90_THRESH,
        "rot_cfl_warn": ROT_CFL_WARN,
        "rot_cfl_fail": ROT_CFL_FAIL,
    }
    payload = {
        "rotation_mode": rotation_mode,
        "rotation_version": "v1",
        "rot_vortex_json_hash": rot_vortex_json_hash,
        "resolved": resolved_block,
        "provenance": provenance_block,
        "seed_spec": seed_spec,
        "audits": audits_block,
        "rot_params_resolved": rot_params_resolved,
    }
    if ROT_TEST_FORCE_J2_SOURCE is not None:
        payload["rot_test_force_j2_source"] = ROT_TEST_FORCE_J2_SOURCE
    payload["rotation_config_hash"] = _hash_jsonish(
        {k: v for k, v in payload.items() if k != "rotation_config_hash"}
    )
    return payload


def _write_rotation_config_sidecar(path: Path, payload: dict[str, object]) -> str | None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    except Exception:
        return None
    return str(path.resolve())


def _rotation_blur(field):
    out = field
    for _ in range(rot_blur_passes):
        out = smooth_gaussian(out)
    return out


def _build_reflexive_psi(C_local, *, Jx_rc=None, Jy_rc=None, uses_total_flux=False):
    global rotation_psi_memory_state

    omega = float(ARGS.rot_omega)
    if rotation_mode == "reflexive_gradC":
        dCx, dCy = compute_gradients(C_local)
        grad_mag = torch.sqrt(torch.clamp(dCx * dCx + dCy * dCy, min=0.0))
        psi_reflexive = omega * _rotation_blur(grad_mag)
        return psi_reflexive, {
            "psi_ref_rms": torch.sqrt(torch.mean(psi_reflexive * psi_reflexive) + eps),
            "psi_ref_max": torch.max(torch.abs(psi_reflexive)),
        }

    if rotation_mode in {"reflexive_J2", "reflexive_J2_memory"}:
        if psi_builder_source != "J_RC":
            raise RuntimeError(
                "Reflexive J2 provenance violation: psi_builder_source must be 'J_RC' for reflexive_J2* modes."
            )
        if uses_total_flux:
            raise RuntimeError(
                "Reflexive J2 provenance violation: attempted to build psi from total flux. Use RC-only J_RC buffers."
            )
        if Jx_rc is None or Jy_rc is None:
            raise RuntimeError(
                "Reflexive J2 modes require RC-only Jx_rc/Jy_rc buffers computed before J_rot composition."
            )
        j2 = Jx_rc * Jx_rc + Jy_rc * Jy_rc
        psi_reflexive = omega * _rotation_blur(j2)
        if rotation_mode == "reflexive_J2_memory":
            gamma = float(ARGS.rot_memory_gamma)
            if rotation_psi_memory_state is None:
                rotation_psi_memory_state = torch.zeros_like(C_local)
            rotation_psi_memory_state = (1.0 - gamma) * rotation_psi_memory_state + gamma * psi_reflexive
            psi_out = rotation_psi_memory_state
        else:
            psi_out = psi_reflexive
        return psi_out, {
            "psi_ref_rms": torch.sqrt(torch.mean(psi_reflexive * psi_reflexive) + eps),
            "psi_ref_max": torch.max(torch.abs(psi_reflexive)),
            "psi_rms": torch.sqrt(torch.mean(psi_out * psi_out) + eps),
            "psi_max": torch.max(torch.abs(psi_out)),
        }

    raise RuntimeError(f"Unsupported reflexive rotation mode: {rotation_mode}")


def _rotation_gate_and_scale(step_index):
    idx = _rotation_step_index(step_index)
    if rotation_mode in {"off", "seed_only"}:
        return False, 0.0
    if rotation_mode == "warmup_vortex":
        if warmup_steps <= 0:
            return False, 0.0
        if idx >= warmup_steps:
            return False, 0.0
        scale = 1.0
        if ARGS.rot_warmup_ramp > 0:
            scale *= min(1.0, float(idx + 1) / float(ARGS.rot_warmup_ramp))
        if ARGS.rot_warmup_decay > 0:
            tail_start = max(warmup_steps - int(ARGS.rot_warmup_decay), 0)
            if idx >= tail_start:
                scale *= max(0.0, min(1.0, float(warmup_steps - idx) / float(ARGS.rot_warmup_decay)))
        return True, float(scale)
    if rotation_mode in {"reflexive_gradC", "reflexive_J2", "reflexive_J2_memory"}:
        return True, 1.0
    raise RuntimeError(f"Unsupported rotation mode: {rotation_mode}")


def _rotation_cap_speed(dt_hint=None):
    if rot_cap_speed_mode == "explicit":
        return float(rot_cap_speed_explicit)
    dt_value = _to_float(dt_hint, default=0.0)
    if dt_value <= 0.0:
        dt_value = float(last_dt) if "last_dt" in globals() and float(last_dt) > 0.0 else 1e-3
    return 0.25 * dx / max(dt_value, 1e-6)


def _compute_rotation_flux(C_local, step_index, domain_mask, *, Jx_rc=None, Jy_rc=None, dt_hint=None):
    gate_on, gate_scale = _rotation_gate_and_scale(step_index)
    if (not gate_on) or gate_scale <= 0.0:
        zero = torch.zeros_like(C_local)
        nan = float("nan")
        return zero, zero, zero, zero, {
            "rot_gate_on": False,
            "rot_gate_scale": 0.0,
            "rot_speed_max": nan,
            "rot_cfl_max": nan,
            "rot_scale_min": nan,
            "rot_saturation_frac": nan,
            "rot_div_rms": nan,
            "rot_div_q90": nan,
            "rot_outside_domain_l1": nan,
            "rot_cap_speed_used": nan,
            "psi_rms": nan,
            "psi_max": nan,
            "memory_corr_u_jrc": nan,
            "memory_corr_u_gradc": nan,
        }

    if rotation_mode == "warmup_vortex":
        if rotation_psi_preset is None:
            raise RuntimeError("warmup_vortex rotation requested but no preset psi was initialized.")
        psi_base = rotation_psi_preset
        psi_meta = {}
    elif rotation_mode in {"reflexive_gradC", "reflexive_J2", "reflexive_J2_memory"}:
        test_force_total_flux = (
            PAPER16_TEST_MODE
            and ARGS.rot_test_force_j2_source == "total"
            and rotation_mode in {"reflexive_J2", "reflexive_J2_memory"}
        )
        psi_base, psi_meta = _build_reflexive_psi(
            C_local,
            Jx_rc=Jx_rc,
            Jy_rc=Jy_rc,
            uses_total_flux=test_force_total_flux,
        )
    else:
        raise RuntimeError(f"Unsupported runtime rotation mode: {rotation_mode}")

    psi_t = gate_scale * psi_base
    dpsi_dx, dpsi_dy = compute_gradients(psi_t)
    u_rot_x = dpsi_dy
    u_rot_y = -dpsi_dx
    u_rot_x_uncapped = u_rot_x
    u_rot_y_uncapped = u_rot_y

    cap_speed = _rotation_cap_speed(dt_hint=dt_hint)
    speed_pre = torch.sqrt(u_rot_x * u_rot_x + u_rot_y * u_rot_y + eps)
    rot_scale = torch.clamp(cap_speed / (speed_pre + eps), max=1.0)
    u_rot_x = u_rot_x * rot_scale
    u_rot_y = u_rot_y * rot_scale
    speed_post = torch.sqrt(u_rot_x * u_rot_x + u_rot_y * u_rot_y + eps)

    dux_dx, _ = compute_gradients(u_rot_x_uncapped)
    _, duy_dy = compute_gradients(u_rot_y_uncapped)
    div_u = dux_dx + duy_dy
    if domain_mask is not None:
        div_u = div_u * domain_mask
    if div_u.shape[0] > 2 and div_u.shape[1] > 2:
        div_eval = div_u[1:-1, 1:-1]
    else:
        div_eval = div_u
    div_abs = torch.abs(div_eval).reshape(-1)

    Jx_rot_raw = C_local * u_rot_x
    Jy_rot_raw = C_local * u_rot_y
    Jx_rot = Jx_rot_raw
    Jy_rot = Jy_rot_raw
    rot_outside_domain_l1 = torch.tensor(0.0, device=C_local.device)
    if domain_mask is not None:
        outside_mask = torch.clamp(1.0 - domain_mask, min=0.0, max=1.0)
        rot_outside_domain_l1 = torch.mean(
            (torch.abs(Jx_rot_raw) + torch.abs(Jy_rot_raw)) * outside_mask
        )
        Jx_rot = Jx_rot * domain_mask
        Jy_rot = Jy_rot * domain_mask

    dt_eff = _to_float(dt_hint, default=0.0)
    if dt_eff <= 0.0:
        dt_eff = float(last_dt) if "last_dt" in globals() and float(last_dt) > 0.0 else 1e-3

    psi_rms = psi_meta.get("psi_rms", torch.sqrt(torch.mean(psi_t * psi_t) + eps))
    psi_max = psi_meta.get("psi_max", torch.max(torch.abs(psi_t)))
    speed_abs = torch.sqrt(u_rot_x * u_rot_x + u_rot_y * u_rot_y + eps)
    if Jx_rc is not None and Jy_rc is not None:
        jrc_abs = torch.sqrt(Jx_rc * Jx_rc + Jy_rc * Jy_rc + eps)
        memory_corr_u_jrc = _safe_corrcoef_flat(speed_abs, jrc_abs)
    else:
        memory_corr_u_jrc = torch.tensor(float("nan"), device=C_local.device)
    dCx, dCy = compute_gradients(C_local)
    gradC_abs = torch.sqrt(dCx * dCx + dCy * dCy + eps)
    memory_corr_u_gradc = _safe_corrcoef_flat(speed_abs, gradC_abs)
    return Jx_rot, Jy_rot, u_rot_x, u_rot_y, {
        "rot_gate_on": True,
        "rot_gate_scale": float(gate_scale),
        "rot_speed_max": torch.max(speed_post),
        "rot_cfl_max": torch.max(speed_post) * (dt_eff / max(dx, 1e-12)),
        "rot_scale_min": torch.min(rot_scale),
        "rot_saturation_frac": torch.mean((rot_scale < ROT_SATURATION_SCALE).to(torch.float32)),
        "rot_div_rms": torch.sqrt(torch.mean(div_eval * div_eval) + eps),
        "rot_div_q90": torch.quantile(div_abs, 0.90),
        "rot_outside_domain_l1": rot_outside_domain_l1,
        "rot_cap_speed_used": float(cap_speed),
        "psi_rms": psi_rms,
        "psi_max": psi_max,
        "memory_corr_u_jrc": memory_corr_u_jrc,
        "memory_corr_u_gradc": memory_corr_u_gradc,
    }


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
        mask = effective_domain_mask(
            scale_reference, (C_pre.shape[-2], C_pre.shape[-1]), C_pre.device
        )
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

    core_mass = torch.sum(
        torch.where(c_pos >= HOMEOSTAT_CORE_THRESHOLD, c_pos, torch.zeros_like(c_pos)) * mask
    )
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
            homeostat_runtime_state["target_ema"] = (
                gamma * float(measure_value) + (1.0 - gamma) * prev
            )
        homeostat_runtime_state["setpoint"] = float(homeostat_runtime_state["target_ema"])
    else:
        homeostat_runtime_state["setpoint"] = float(
            HOMEOSTAT_SETPOINT_VALUE_DEFAULTS[ARGS.homeostat_target]
        )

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

    outside_mask = 1.0 - effective_domain_mask(
        domain_scale_used, (C_pre.shape[-2], C_pre.shape[-1]), C_pre.device
    )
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
    torch.clamp(g_xx, -G_ABS_MAX, G_ABS_MAX, out=g_xx)
    torch.clamp(g_xy, -G_ABS_MAX, G_ABS_MAX, out=g_xy)
    torch.clamp(g_yy, -G_ABS_MAX, G_ABS_MAX, out=g_yy)

    det_g = g_xx*g_yy - g_xy*g_xy
    bad = (~torch.isfinite(det_g)) | (det_g <= DETG_MIN)
    if torch.any(bad):
        g_xx[bad] = 1.0
        g_xy[bad] = 0.0
        g_yy[bad] = 1.0
        det_g = g_xx*g_yy - g_xy*g_xy

    big = det_g > DETG_MAX
    if torch.any(big):
        alpha = torch.sqrt(1.0 / (det_g[big] + eps))
        g_xx[big] *= alpha
        g_xy[big] *= alpha
        g_yy[big] *= alpha

    det_g = g_xx*g_yy - g_xy*g_xy
    det_g = torch.where(det_g <= DETG_MIN, DETG_MIN, det_g)
    return g_xx, g_xy, g_yy, det_g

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
        dV -= 0.05 * spark_mask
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
    zero = torch.tensor(0.0, device=device)
    return {
        "birth_score_t": birth_score_t,
        "sparks_factor_t": sparks_factor_t,
        "mass_factor_t": mass_factor_t,
        "slots_factor_t": slots_factor_t,
        "interval_factor_t": interval_factor_t,
        "n_survived_t": zero,
        "n_new_t": n_new_t,
        "n_candidates_t": zero,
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
    spark_threshold = 0.5 - 0.35 * closure_softness_local
    spark_activity_scale = max(1e-6, 1.0 - spark_threshold)
    spark_activity = torch.clamp(spark_mask - spark_threshold, min=0.0)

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
        old_n_active = n_active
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
    if n_active > 0:
        I_tensor[:n_active] = torch.nan_to_num(
            I_tensor[:n_active], nan=0.0, posinf=0.0, neginf=0.0
        )
        total_mass = torch.sum(I_tensor[:n_active] * mass_weight) * dx * dy
        scale = torch.clamp(I_global_mass_cap / (total_mass + eps), max=1.0)
        scale = torch.where(torch.isfinite(scale), scale, torch.zeros_like(scale))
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

    closure_state = {
        "birth_score_t": birth_score_t,
        "sparks_factor_t": sparks_factor_t,
        "mass_factor_t": mass_factor_t,
        "slots_factor_t": slots_factor_t,
        "interval_factor_t": interval_factor_t,
        "n_survived_t": n_survived_t.to(torch.float32),
        "n_new_t": torch.scalar_tensor(float(n_births_applied), device=device),
        "n_candidates_t": n_candidates_t.to(torch.float32),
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

def compute_flux(C, g_xx, g_xy, g_yy, spark_mask, I_sum, *, step_index, domain_mask, rk_stage, dt_hint):
    global last_rotation_step_diag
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
    torch.clamp_(v_up, min=-vel_max_cap, max=vel_max_cap)
    torch.clamp_(v_vp, min=-vel_max_cap, max=vel_max_cap)

    # RC-only transport path (J_RC), kept explicit for provenance and future reflexive builders.
    Jx_rc = C * (g_xx*v_up + g_xy*v_vp)
    Jy_rc = C * (g_xy*v_up + g_yy*v_vp)
    J_mag_pre = torch.sqrt(Jx_rc * Jx_rc + Jy_rc * Jy_rc + eps)
    _hook(
        "post_J_preclamp",
        J_rms_pre=torch.sqrt(torch.mean(J_mag_pre * J_mag_pre) + eps),
        J_max_pre=torch.max(J_mag_pre),
    )
    torch.clamp_(Jx_rc, min=-10, max=10)
    torch.clamp_(Jy_rc, min=-10, max=10)

    # Rotation path: R1 prescribed and R2 reflexive modes compose through J_total.
    Jx_rot, Jy_rot, u_rot_x, u_rot_y, rot_meta = _compute_rotation_flux(
        C,
        step_index=step_index,
        domain_mask=domain_mask,
        Jx_rc=Jx_rc,
        Jy_rc=Jy_rc,
        dt_hint=dt_hint,
    )

    Jx = Jx_rc + Jx_rot
    Jy = Jy_rc + Jy_rot
    v_up_eff = v_up + u_rot_x
    v_vp_eff = v_vp + u_rot_y

    J_mag = torch.sqrt(Jx * Jx + Jy * Jy + eps)
    J_mag_mean = torch.mean(J_mag)
    J_rc_rms = torch.sqrt(torch.clamp(torch.mean(Jx_rc * Jx_rc + Jy_rc * Jy_rc), min=0.0))
    J_rot_rms = torch.sqrt(torch.clamp(torch.mean(Jx_rot * Jx_rot + Jy_rot * Jy_rot), min=0.0))
    _hook(
        "post_J_postclamp",
        rk_stage=int(rk_stage),
        J_rms=torch.sqrt(torch.mean(J_mag * J_mag) + eps),
        J_max=torch.max(J_mag),
        J_cv=torch.std(J_mag) / (J_mag_mean + eps),
        J_rc_rms=J_rc_rms,
        J_rot_rms=J_rot_rms,
        J_rot_over_rc=J_rot_rms / (J_rc_rms + eps),
        rot_gate_on=bool(rot_meta["rot_gate_on"]),
        rot_gate_scale=float(rot_meta["rot_gate_scale"]),
        rot_speed_max=rot_meta["rot_speed_max"],
        rot_cfl_max=rot_meta["rot_cfl_max"],
        rot_scale_min=rot_meta["rot_scale_min"],
        rot_saturation_frac=rot_meta["rot_saturation_frac"],
        rot_div_rms=rot_meta["rot_div_rms"],
        rot_div_q90=rot_meta["rot_div_q90"],
        rot_outside_domain_l1=rot_meta["rot_outside_domain_l1"],
        rot_cap_speed_used=rot_meta["rot_cap_speed_used"],
        psi_rms=rot_meta["psi_rms"],
        psi_max=rot_meta["psi_max"],
        memory_corr_u_jrc=rot_meta["memory_corr_u_jrc"],
        memory_corr_u_gradc=rot_meta["memory_corr_u_gradc"],
        Jx_field=Jx,
        Jy_field=Jy,
        J_mag_field=J_mag,
    )
    if int(rk_stage) == 2:
        last_rotation_step_diag = {
            "rot_gate_on": bool(rot_meta["rot_gate_on"]),
            "J_rot_rms": _to_float(J_rot_rms),
            "J_rc_rms": _to_float(J_rc_rms),
            "J_rot_over_rc": _to_float(J_rot_rms / (J_rc_rms + eps)),
            "rot_speed_max": _to_float(rot_meta["rot_speed_max"], default=float("nan")),
            "rot_cfl_max": _to_float(rot_meta["rot_cfl_max"], default=float("nan")),
            "rot_scale_min": _to_float(rot_meta["rot_scale_min"], default=float("nan")),
            "rot_saturation_frac": _to_float(rot_meta["rot_saturation_frac"], default=float("nan")),
            "rot_div_rms": _to_float(rot_meta["rot_div_rms"], default=float("nan")),
            "rot_div_q90": _to_float(rot_meta["rot_div_q90"], default=float("nan")),
            "rot_outside_domain_l1": _to_float(rot_meta["rot_outside_domain_l1"], default=float("nan")),
            "rot_cap_speed_used": _to_float(rot_meta["rot_cap_speed_used"], default=float("nan")),
            "psi_rms": _to_float(rot_meta["psi_rms"], default=float("nan")),
            "psi_max": _to_float(rot_meta["psi_max"], default=float("nan")),
            "memory_corr_u_jrc": _to_float(rot_meta["memory_corr_u_jrc"], default=float("nan")),
            "memory_corr_u_gradc": _to_float(rot_meta["memory_corr_u_gradc"], default=float("nan")),
        }

    return Jx, Jy, v_up_eff, v_vp_eff, sqrt_g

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

    rb_term_xx = zeta_flux_eff * Jx * Jx
    rb_term_xy = zeta_flux_eff * Jx * Jy
    rb_term_yy = zeta_flux_eff * Jy * Jy
    K_xx = lam_pot*C*g_xx + grad_term_xx + id_term_xx + rb_term_xx
    K_xy = lam_pot*C*g_xy + grad_term_xy + id_term_xy + rb_term_xy
    K_yy = lam_pot*C*g_yy + grad_term_yy + id_term_yy + rb_term_yy
    t_grad_sq = grad_term_xx * grad_term_xx + 2.0 * grad_term_xy * grad_term_xy + grad_term_yy * grad_term_yy
    t_rb_sq = rb_term_xx * rb_term_xx + 2.0 * rb_term_xy * rb_term_xy + rb_term_yy * rb_term_yy
    t_id_sq = id_term_xx * id_term_xx + 2.0 * id_term_xy * id_term_xy + id_term_yy * id_term_yy
    T_grad_rms_t = torch.sqrt(torch.mean(t_grad_sq) + eps)
    T_rb_rms_t = torch.sqrt(torch.mean(t_rb_sq) + eps)
    T_rb_mag = torch.sqrt(t_rb_sq + eps)
    T_rb_mag_mean = torch.mean(T_rb_mag)
    K_raw_xx = K_xx
    K_raw_xy = K_xy
    K_raw_yy = K_yy
    detK_raw = K_raw_xx * K_raw_yy - K_raw_xy * K_raw_xy
    detK_raw_abs = torch.abs(detK_raw)
    detK_raw_abs_lt_floor = detK_raw_abs < DETK_MIN
    detK_raw_neg = detK_raw < 0.0
    detK_raw_flat = detK_raw.reshape(-1)
    detK_raw_q10 = torch.quantile(detK_raw_flat, 0.10)
    detK_raw_q50 = torch.quantile(detK_raw_flat, 0.50)
    detK_raw_q90 = torch.quantile(detK_raw_flat, 0.90)
    traceK_raw = K_raw_xx + K_raw_yy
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
        T_rb_trace_mean=torch.mean(rb_term_xx + rb_term_yy),
        T_rb_cv=torch.std(T_rb_mag) / (T_rb_mag_mean + eps),
        T_id_rms=torch.sqrt(torch.mean(t_id_sq) + eps),
        rb_vs_grad=T_rb_rms_t / (T_grad_rms_t + eps),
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
    )

    K_pre_xx = K_raw_xx + K_ISO_EPS
    K_pre_xy = K_raw_xy
    K_pre_yy = K_raw_yy + K_ISO_EPS
    K_eff_xx = K_pre_xx
    K_eff_xy = K_pre_xy
    K_eff_yy = K_pre_yy
    eig_shift = torch.zeros_like(K_xx)
    detK_postshift_preclamp = None
    if DETK_REG_MODE == "abs_clamp":
        detK_postshift_preclamp = K_eff_xx * K_eff_yy - K_eff_xy * K_eff_xy
        detK = torch.where(torch.abs(detK_postshift_preclamp) < DETK_MIN, DETK_MIN, detK_postshift_preclamp)
        detK_clamp_hit_frac = torch.mean((torch.abs(detK_postshift_preclamp) < DETK_MIN).to(torch.float32))
    elif DETK_REG_MODE == "pos_floor":
        detK_postshift_preclamp = K_eff_xx * K_eff_yy - K_eff_xy * K_eff_xy
        detK_floor_hit = detK_postshift_preclamp < DETK_MIN
        detK = torch.clamp(detK_postshift_preclamp, min=DETK_MIN)
        detK_clamp_hit_frac = torch.mean(detK_floor_hit.to(torch.float32))
    elif DETK_REG_MODE == "spd_shift":
        traceK = K_pre_xx + K_pre_yy
        discK = torch.sqrt(torch.clamp((K_pre_xx - K_pre_yy) ** 2 + 4.0 * K_pre_xy * K_pre_xy, min=0.0))
        eig2 = 0.5 * (traceK - discK)
        eig_shift = torch.clamp(EIG_MIN - eig2, min=0.0)
        if EIG_SHIFT_MAX is not None:
            eig_shift = torch.clamp(eig_shift, max=EIG_SHIFT_MAX)
        K_eff_xx = K_pre_xx + eig_shift
        K_eff_yy = K_pre_yy + eig_shift
        detK_postshift_preclamp = K_eff_xx * K_eff_yy - K_eff_xy * K_eff_xy
        detK_floor_hit = detK_postshift_preclamp < DETK_MIN
        detK = torch.clamp(detK_postshift_preclamp, min=DETK_MIN)
        detK_clamp_hit_frac = torch.mean(detK_floor_hit.to(torch.float32))
    else:
        raise ValueError(f"Unsupported --detk-reg-mode={DETK_REG_MODE}")

    if detK_postshift_preclamp is None:
        detK_postshift_preclamp = K_eff_xx * K_eff_yy - K_eff_xy * K_eff_xy
    detK_postshift_flat = detK_postshift_preclamp.reshape(-1)
    detK_postshift_q10 = torch.quantile(detK_postshift_flat, 0.10)
    detK_postshift_q50 = torch.quantile(detK_postshift_flat, 0.50)
    detK_postshift_q90 = torch.quantile(detK_postshift_flat, 0.90)
    detK_postshift_abs_lt_floor_frac = torch.mean((torch.abs(detK_postshift_preclamp) < DETK_MIN).to(torch.float32))
    traceK_post = K_eff_xx + K_eff_yy
    discK_post = torch.sqrt(torch.clamp((K_eff_xx - K_eff_yy) ** 2 + 4.0 * K_eff_xy * K_eff_xy, min=0.0))
    lambda2_post = 0.5 * (traceK_post - discK_post)
    lambda2_post_flat = lambda2_post.reshape(-1)
    lambda2_post_q10 = torch.quantile(lambda2_post_flat, 0.10)
    lambda2_post_q50 = torch.quantile(lambda2_post_flat, 0.50)
    lambda2_post_q90 = torch.quantile(lambda2_post_flat, 0.90)
    detK_used_floor_frac = torch.mean((detK <= (DETK_MIN * (1.0 + 1.0e-6))).to(torch.float32))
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
def rhs_C(C, g_xx, g_xy, g_yy, spark_mask, I_sum, *, step_index, domain_mask, rk_stage, dt_hint):
    Jx, Jy, v_up, v_vp, sqrt_g = compute_flux(
        C,
        g_xx,
        g_xy,
        g_yy,
        spark_mask,
        I_sum,
        step_index=step_index,
        domain_mask=domain_mask,
        rk_stage=rk_stage,
        dt_hint=dt_hint,
    )
    dCdt_flux = covariant_divergence(Jx, Jy, g_xx, g_xy, g_yy)
    _hook("post_divergence", dCdt_flux_rms=torch.sqrt(torch.mean(dCdt_flux * dCdt_flux) + eps))
    if I_sum is not None:
        dCdt = dCdt_flux + alpha_id * I_sum
    else:
        dCdt = dCdt_flux
    dCdt = dCdt + nonlocal_strength * compute_nonlocal_proxy(C)
    return dCdt, Jx, Jy, v_up, v_vp

def estimate_dt(v_up, v_vp):
    """Combined CFL: advection (coherence) + diffusion (identities)."""
    vmax = torch.max(torch.sqrt(v_up*v_up + v_vp*v_vp))
    if vmax < 1e-6:
        dt_adv = 1e-3
    else:
        dt_adv = cfl_safety * min(dx, dy) / (vmax.item() + eps)

    dt_diff = cfl_safety * min(dx**2, dy**2) / (4.0 * D_id + eps)
    return min(dt_adv, dt_diff)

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
        # Optionally keep C inside bounds
        torch.clamp_(C, min=C_min, max=C_max)

    return C

def rk2_step(C, g_xx, g_xy, g_yy, target_mass, spark_mask, I_sum, *, step_index, domain_mask):
    dt_cap_hint_1 = float(last_dt) if "last_dt" in globals() and float(last_dt) > 0.0 else 1e-3
    dCdt1, Jx1, Jy1, v1, w1 = rhs_C(
        C,
        g_xx,
        g_xy,
        g_yy,
        spark_mask,
        I_sum,
        step_index=step_index,
        domain_mask=domain_mask,
        rk_stage=1,
        dt_hint=dt_cap_hint_1,
    )
    dt = estimate_dt(v1, w1)

    C_tilde = C + dt*dCdt1
    torch.clamp_(C_tilde, min=C_min, max=C_max)

    dCdt2, Jx2, Jy2, v2, w2 = rhs_C(
        C_tilde,
        g_xx,
        g_xy,
        g_yy,
        spark_mask,
        I_sum,
        step_index=step_index,
        domain_mask=domain_mask,
        rk_stage=2,
        dt_hint=dt,
    )

    C_new = C + 0.5*dt*(dCdt1 + dCdt2)
    torch.clamp_(C_new, min=C_min, max=C_max)

    # First projection enforces mass on the pre-update metric.
    C_new = project_to_invariant(C_new, g_xx, g_xy, g_yy, target_mass)
    g_xx, g_xy, g_yy, operator_state = update_metric_from_K(C_new, Jx2, Jy2, g_xx, g_xy, g_yy, I_sum)
    # Re-project after metric update so reported mass stays invariant on the final metric.
    C_new = project_to_invariant(C_new, g_xx, g_xy, g_yy, target_mass)

    return C_new, g_xx, g_xy, g_yy, dt, v2, w2, operator_state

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
        c_max=C_max,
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
    torch.clamp_(C, min=C_min, max=C_max)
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

# Resolve rotation seed specs once from initialized C and build prescribed psi template.
rotation_seed_specs_resolved = _resolve_rotation_seed_specs(C)
rotation_psi_preset = _build_rotation_psi_from_specs(rotation_seed_specs_resolved)
if rotation_mode == "reflexive_J2_memory":
    rotation_psi_memory_state = torch.zeros_like(C)
rot_params_resolved["rot_seed_specs_resolved"] = rotation_seed_specs_resolved
if rotation_seed_specs_resolved:
    first_spec = rotation_seed_specs_resolved[0]
    rot_params_resolved["rot_seed_center_resolved"] = list(first_spec["center"])
else:
    rot_params_resolved["rot_seed_center_resolved"] = None

if rotation_mode == "seed_only":
    C = C + rotation_psi_preset
    torch.clamp_(C, min=C_min, max=C_max)
    print("[ROT] Applied seed_only initialization perturbation to C_init; runtime rotation channel remains disabled.")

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
    f"v17 scaffold: nonlocal_mode={nonlocal_mode}, nonlocal_strength={nonlocal_strength:.3f}, "
    f"domain_mode={domain_mode}, domain_adapt_strength={domain_adapt_strength:.3f}, "
    f"operator_diagnostics={operator_diagnostics}"
)
print(
    f"rotation scaffold: rotation_mode={rotation_mode}, rotation_source={rotation_source}, "
    f"psi_builder_source={psi_builder_source}, warmup_steps={warmup_steps}, memory_gamma={memory_gamma}"
)
print(
    f"homeostat scaffold: mode={HOMEOSTAT_MODE}, source={HOMEOSTAT_SOURCE}, "
    f"model_class={MODEL_CLASS}, target={ARGS.homeostat_target}, "
    f"setpoint={ARGS.homeostat_setpoint}, gain={ARGS.homeostat_gain}, cap={ARGS.homeostat_cap}, "
    f"ema_gamma={ARGS.homeostat_ema_gamma}, source_shape={ARGS.homeostat_source_shape}, "
    f"source_cap={ARGS.homeostat_source_cap}, source_balance={ARGS.homeostat_source_balance}"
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
            'C_max': C_max,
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
            'collapse_softness': collapse_softness,
            'rotation_mode': rotation_mode,
            'rotation_source': rotation_source,
            'psi_builder_source': psi_builder_source,
            'rotation_model_class': rotation_model_class,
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
            'homeostat_saturation_invalid_threshold': HOMEOSTAT_SATURATION_INVALID_THRESH,
            'homeostat_saturation_step_policy_id': HOMEOSTAT_SATURATION_STEP_POLICY_ID,
            'homeostat_validity_precedence_policy_id': HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
            'homeostat_low_bandwidth_policy_id': HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
            'low_bandwidth_policy_id': HOMEOSTAT_LOW_BANDWIDTH_POLICY_ID,
            'homeostat_semantics_manifest': HOMEOSTAT_SEMANTICS_MANIFEST,
            'warmup_steps': warmup_steps,
            'memory_gamma': memory_gamma,
            'rot_test_force_j2_source': ROT_TEST_FORCE_J2_SOURCE,
            'rot_params_resolved': rot_params_resolved,
            'rot_cfl_warn': ROT_CFL_WARN,
            'rot_cfl_fail': ROT_CFL_FAIL,
            'rot_saturation_scale': ROT_SATURATION_SCALE,
            'rot_saturation_frac_max': ROT_SATURATION_FRAC_MAX,
            'theta_rot_med_thresh': THETA_ROT_MED_THRESH,
            'theta_rot_q90_thresh': THETA_ROT_Q90_THRESH,
            'eps_rot': EPS_ROT,
            'rot_enabled_steps': 0,
            'rot_enabled_fraction': 0.0,
            'rot_gate_on_fraction': 0.0,
            'rot_gate_ever_on': False,
            'rot_gate_off_after_warmup_ok': True,
            'rot_outside_domain_l1_med': None,
            'rot_outside_domain_l1_q90': None,
            'rot_outside_domain_l1_max': None,
            'memory_corr_u_jrc_med': None,
            'memory_corr_u_gradc_med': None,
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
            'operator_detk_floor': DETK_MIN,
            'operator_detk_reg_mode': DETK_REG_MODE,
            'operator_eig_min': EIG_MIN,
            'operator_eig_shift_max': EIG_SHIFT_MAX,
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
                'domain_scale',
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
            'vel_max_cap': vel_max_cap,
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
            self.diagnostics = {}      # dict of lists: dt, mass, I_mass, ids
    
    def add_snapshot(self, step, C, sqrt_g, spark_mask,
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
                     C=C_np, sqrt_g=sqrt_g_np, spark=spark_bool,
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
                'diagnostics': self.diagnostics,
                'meta': self.meta
            }
        
        elif self.storage_mode == 'disk':
            # Load all .npz files and consolidate (WARNING: loads into RAM)
            files = sorted(f for f in os.listdir(self.snapshot_dir) if f.endswith('.npz'))
            
            steps, C_list, sqrt_g_list, spark_list = [], [], [], []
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
                'diagnostics': diagnostics,
                'meta': meta
            }
    
    def cleanup(self):
        """Clean up disk files after animation creation."""
        import shutil
        if self.storage_mode == 'disk' and os.path.exists(self.snapshot_dir):
            shutil.rmtree(self.snapshot_dir)
            print(f"[CLEANUP] Removed snapshot directory: {self.snapshot_dir}")
    
    def has_data(self):
        """Check if any snapshots have been stored."""
        return len(self.steps) > 0

    def update_meta(self, **updates):
        """Update metadata in-memory and persist in disk mode."""
        self.meta.update(updates)
        if self.storage_mode == 'disk':
            meta_path = os.path.join(self.snapshot_dir, 'meta.json')
            with open(meta_path, 'w', encoding='utf-8') as f:
                json.dump(self.meta, f, indent=2)

# ============================================================
# OFFLINE ANIMATION FROM SNAPSHOTS
# ============================================================
def create_animation_from_snapshots(snapshot_data):
    """Create full animation including diagnostic plots from saved data."""
    steps = snapshot_data.get('steps', [])
    C_snaps = snapshot_data.get('C', [])
    sqrt_g_snaps = snapshot_data.get('sqrt_g', [])
    spark_snaps = snapshot_data.get('spark', [])
    diag = snapshot_data.get('diagnostics', {})

    n_frames = len(C_snaps)
    if n_frames == 0:
        print("[WARNING] No snapshots available for animation.")
        return None

    fig = plt.figure(figsize=(13, 7))
    gs = fig.add_gridspec(2, 3, height_ratios=[6, 1])

    # Main visualizations
    axC = fig.add_subplot(gs[0, 0])
    imC = axC.imshow(C_snaps[0].T, origin='lower', cmap='viridis',
                     vmin=C_min, vmax=C_max)
    axC.set_title("Coherence C")

    axG = fig.add_subplot(gs[0, 1])
    sg_min = min(s.min() for s in sqrt_g_snaps)
    sg_max = max(s.max() for s in sqrt_g_snaps)
    imG = axG.imshow(sqrt_g_snaps[0].T, origin='lower', cmap='magma',
                     vmin=sg_min, vmax=sg_max)
    axG.set_title("Geometry √|g|")

    axS = fig.add_subplot(gs[0, 2])
    imS = axS.imshow(spark_snaps[0].astype(np.float64).T, origin='lower', cmap='inferno',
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
        imS.set_data(spark_snaps[i].astype(np.float64).T)

        title.set_text(f"step={steps[i] if i < len(steps) else i}")

        n = i + 1
        line_dt.set_data(range(n), diag.get('dt', [])[:n])
        ax_dt.set_xlim(0, max(10, n))

        line_mass.set_data(range(n), diag.get('mass', [])[:n])
        if line_Imass is not None:
            line_Imass.set_data(range(n), diag.get('I_mass', [])[:n])
        ax_mass.set_xlim(0, max(10, n))

        line_ids.set_data(range(n), diag.get('ids', [])[:n])
        ax_ids.set_xlim(0, max(10, n))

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
        sg_min, sg_max = None, None
        for f in files:
            data = np.load(os.path.join(snapshot_dir, f), mmap_mode='r')
            sg = data['sqrt_g']
            vmin = sg.min()
            vmax = sg.max()
            sg_min = vmin if sg_min is None else min(sg_min, vmin)
            sg_max = vmax if sg_max is None else max(sg_max, vmax)
    else:
        sg_min = sg_max = None

    # Load first frame for initialization
    first = np.load(os.path.join(snapshot_dir, files[0]), mmap_mode='r')
    C0 = first['C']
    sqrt_g0 = first['sqrt_g']
    spark0 = first['spark'].astype(bool)

    if sg_min is None or sg_max is None:
        sg_min, sg_max = sqrt_g0.min(), sqrt_g0.max()

    fig = plt.figure(figsize=(13, 7))
    gs = fig.add_gridspec(2, 3, height_ratios=[6, 1])

    axC = fig.add_subplot(gs[0, 0])
    imC = axC.imshow(C0.T, origin='lower', cmap='viridis', vmin=C_min, vmax=C_max)
    axC.set_title("Coherence C")

    axG = fig.add_subplot(gs[0, 1])
    imG = axG.imshow(sqrt_g0.T, origin='lower', cmap='magma', vmin=sg_min, vmax=sg_max)
    axG.set_title("Geometry √|g|")

    axS = fig.add_subplot(gs[0, 2])
    imS = axS.imshow(spark0.astype(np.float64).T, origin='lower', cmap='inferno', vmin=0.0, vmax=1.0)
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

        imC.set_data(C.T)
        imG.set_data(sqrt_g.T)
        imS.set_data(spark.astype(np.float64).T)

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

        line_mass.set_data(range(n), mass_vals)
        line_Imass.set_data(range(n), I_mass_vals)
        ax_mass.set_xlim(0, max(10, n))

        line_ids.set_data(range(n), ids_vals)
        ax_ids.set_xlim(0, max(10, n))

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
        viewer = RCVispyViewer(Nx, Ny, C_min, C_max, title="RC-PDE v16 CUDA")
    else:
        fig = plt.figure(figsize=(13,7))
        gs = fig.add_gridspec(2, 3, height_ratios=[6,1])

        axC = fig.add_subplot(gs[0,0])
        imC = axC.imshow(C.cpu().detach().T.numpy(), origin='lower', cmap='viridis',
                         vmin=C_min, vmax=C_max)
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
homeostat_outside_domain_l1_hist = []
homeostat_measure_hist = []
homeostat_setpoint_hist = []

step_counter = 0
prev_mask_field_for_churn = None
domain_scale_prev_t = torch.tensor(1.0, device=device)
homeostat_runtime_state = {
    "target_init": None,
    "target_ema": None,
    "setpoint": None,
}
rot_gate_on_steps_count = 0
rot_enabled_steps = 0
rot_nontrivial_steps = 0
rot_saturation_step_hits = 0
rot_gate_ever_on = False
rot_gate_off_after_warmup_ok = True
rot_theta_series = []
rot_cfl_series = []
rot_scale_min_series = []
rot_div_rms_series = []
rot_div_q90_series = []
rot_outside_domain_l1_series = []
rot_speed_max_series = []
rot_cap_speed_used_series = []
memory_corr_u_jrc_series = []
memory_corr_u_gradc_series = []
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


def step_core(C, g_xx, g_xy, g_yy, target_mass, spark_mask, I_sum, *, step_index, domain_mask):
    """Reflexive core phase."""
    return rk2_step(
        C,
        g_xx,
        g_xy,
        g_yy,
        target_mass,
        spark_mask,
        I_sum,
        step_index=step_index,
        domain_mask=domain_mask,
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
        outside_mask = 1.0 - effective_domain_mask(
            domain_scale_prev_t, (C.shape[-2], C.shape[-1]), C.device
        )
        domain_state["homeostat_outside_domain_l1_t"] = torch.mean(
            torch.abs(torch.clamp(C, min=0.0)) * outside_mask
        )
        return C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, domain_state

    _, sqrt_g_before, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
    mass_before_t = torch.sum(C * sqrt_g_before) * dx * dy

    structured = torch.clamp(C - coherence_bg_floor, min=0.0)
    structured_density = torch.mean(structured)
    dC_dx, dC_dy = compute_gradients(C)
    grad_rms = torch.sqrt(torch.mean(dC_dx * dC_dx + dC_dy * dC_dy) + eps)
    pressure_t = 0.5 * torch.clamp(structured_density / 0.25, 0.0, 1.0) + 0.5 * torch.clamp(grad_rms / 1.0, 0.0, 1.0)

    scale_delta = DOMAIN_SCALE_GAIN * domain_adapt_strength * pressure_t
    scale_policy_t = torch.clamp(
        1.0 + scale_delta, min=1.0, max=1.0 + DOMAIN_SCALE_GAIN * domain_adapt_strength
    )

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
        if n_active > 0:
            I_tensor[:n_active].zero_()
        closure_state = compute_closure_observables(I_cont_mass_t, spark_soft, step)
        return I_tensor, 0, None, closure_state
    if closure_mode == "soft":
        return update_identities(C, I_tensor, n_active, spark_mask, sqrt_g, dt, step, closure_softness)
    if closure_mode == "full":
        # Full mode keeps hard RC-III-style closure gates.
        return update_identities(C, I_tensor, n_active, spark_mask, sqrt_g, dt, step, 0.0)
    raise ValueError(f"Unsupported closure mode: {closure_mode}")


def update(frame):
    global C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, I_sum, step_counter, prev_mask_field_for_churn
    global rot_gate_on_steps_count, rot_enabled_steps, rot_nontrivial_steps, rot_saturation_step_hits
    global rot_gate_ever_on, rot_gate_off_after_warmup_ok
    global last_dt, last_mass, last_I_mass, last_collapse_score_mean, last_collapse_score_max
    global last_event_state, last_closure_state, last_operator_state, last_domain_state

    sampled_frame = (frame % RENDER_INTERVAL == 0)
    render_now = (not HEADLESS_MODE) and sampled_frame
    
    # Increment counter first, then compute snapshot trigger for headless mode
    step_counter += 1
    snapshot_frame = (step_counter % SNAPSHOT_INTERVAL == 0) if HEADLESS_MODE else False
    step_index = step_counter - 1
    rot_gate_on_t, _ = _rotation_gate_and_scale(step_index)
    if rot_gate_on_t:
        rot_gate_on_steps_count += 1
        rot_enabled_steps += 1
        rot_gate_ever_on = True

    spark_mask, event_state, spark_soft = step_events(C, g_xx, g_xy, g_yy, step_counter)
    if I_sum is None:
        core_I_sum = I_cont
    else:
        core_I_sum = I_cont + I_sum

    # Runtime contract guard: H1/H2 mode flags must remain internally consistent.
    _assert_homeostat_runtime_contract()
    core_domain_mask = effective_domain_mask(last_domain_state["scale_t"], (C.shape[-2], C.shape[-1]), C.device)
    C, g_xx, g_xy, g_yy, dt, vu, vv, operator_state = step_core(
        C,
        g_xx,
        g_xy,
        g_yy,
        target_mass0_value,
        spark_mask,
        core_I_sum,
        step_index=step_index,
        domain_mask=core_domain_mask,
    )
    rot_diag = last_rotation_step_diag if isinstance(last_rotation_step_diag, dict) else {}
    rot_gate_reported = bool(rot_diag.get("rot_gate_on", rot_gate_on_t))
    if rotation_mode == "warmup_vortex" and step_index >= warmup_steps and rot_gate_reported:
        rot_gate_off_after_warmup_ok = False
    if rot_gate_on_t:
        j_rot_rms_t = float(rot_diag.get("J_rot_rms", 0.0) or 0.0)
        if j_rot_rms_t > EPS_ROT:
            rot_nontrivial_steps += 1
        theta_t = float(rot_diag.get("J_rot_over_rc", 0.0) or 0.0)
        if np.isfinite(theta_t):
            rot_theta_series.append(theta_t)
        rot_cfl_t = float(rot_diag.get("rot_cfl_max", float("nan")))
        if np.isfinite(rot_cfl_t):
            rot_cfl_series.append(rot_cfl_t)
        rot_scale_min_t = float(rot_diag.get("rot_scale_min", float("nan")))
        if np.isfinite(rot_scale_min_t):
            rot_scale_min_series.append(rot_scale_min_t)
            if rot_scale_min_t < ROT_SATURATION_SCALE:
                rot_saturation_step_hits += 1
        rot_div_rms_t = float(rot_diag.get("rot_div_rms", float("nan")))
        if np.isfinite(rot_div_rms_t):
            rot_div_rms_series.append(rot_div_rms_t)
        rot_div_q90_t = float(rot_diag.get("rot_div_q90", float("nan")))
        if np.isfinite(rot_div_q90_t):
            rot_div_q90_series.append(rot_div_q90_t)
        rot_speed_t = float(rot_diag.get("rot_speed_max", float("nan")))
        if np.isfinite(rot_speed_t):
            rot_speed_max_series.append(rot_speed_t)
        rot_cap_speed_t = float(rot_diag.get("rot_cap_speed_used", float("nan")))
        if np.isfinite(rot_cap_speed_t):
            rot_cap_speed_used_series.append(rot_cap_speed_t)
        rot_outside_domain_l1_t = float(rot_diag.get("rot_outside_domain_l1", float("nan")))
        if np.isfinite(rot_outside_domain_l1_t):
            rot_outside_domain_l1_series.append(rot_outside_domain_l1_t)
        memory_corr_u_jrc_t = float(rot_diag.get("memory_corr_u_jrc", float("nan")))
        if np.isfinite(memory_corr_u_jrc_t):
            memory_corr_u_jrc_series.append(memory_corr_u_jrc_t)
        memory_corr_u_gradc_t = float(rot_diag.get("memory_corr_u_gradc", float("nan")))
        if np.isfinite(memory_corr_u_gradc_t):
            memory_corr_u_gradc_series.append(memory_corr_u_gradc_t)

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
        )

    det_g, sqrt_g, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
    I_cont, I_cont_mass_t = update_continuous_identity(I_cont, C, spark_soft, sqrt_g, dt)
    I_tensor, n_active, I_sum, closure_state = step_closure(
        C, I_tensor, n_active, spark_mask, spark_soft, sqrt_g, dt, step_counter, I_cont_mass_t
    )
    _hook("post_closure", n_active=n_active)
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
        I_mass = torch.sum((I_cont + I_sum) * sqrt_g) * dx * dy
    else:
        I_mass = torch.sum(I_cont * sqrt_g) * dx * dy
    I_mass_value = I_mass.item() if isinstance(I_mass, torch.Tensor) else float(I_mass)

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
    homeostat_outside_domain_l1_hist.append(float(domain_state["homeostat_outside_domain_l1_t"].item()))
    homeostat_measure_hist.append(float(domain_state["homeostat_measure_t"].item()))
    homeostat_setpoint_hist.append(float(domain_state["homeostat_setpoint_t"].item()))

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
            C=C, sqrt_g=sqrt_g, spark_mask=spark_mask,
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
            imC.set_data(C.cpu().detach().T.numpy())

            imG.set_data(sqrt_g.cpu().detach().T.numpy())
            sqrt_min = sqrt_g.min().item()
            sqrt_max = sqrt_g.max().item()
            if sqrt_min < sqrt_max:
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
        initial_spark_mask, initial_event_state, _ = step_events(C, g_xx, g_xy, g_yy, step=0)
        initial_mass = torch.sum(C * sqrt_g0) * dx * dy
        initial_I_mass = float((torch.sum(I_cont * sqrt_g0) * dx * dy).item())
        initial_collapse_score_mean_t, initial_collapse_score_max_t = compute_intrinsic_collapse_scores(I_tensor, n_active, sqrt_g0)
        initial_nonlocal_mean, initial_nonlocal_rms = compute_nonlocal_diagnostics(C)
        zero_closure = 0.0
        zero_operator = 0.0
        zero_domain = 0.0
        snap_mgr.add_snapshot(
            step=0,
            C=C, sqrt_g=sqrt_g0, spark_mask=initial_spark_mask,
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
        final_spark_mask = step_events(C, g_xx, g_xy, g_yy, step_counter)[0]
        _, final_sqrt_g, *_ = metric_det_and_inv(g_xx, g_xy, g_yy)
        final_nonlocal_mean, final_nonlocal_rms = compute_nonlocal_diagnostics(C)
        snap_mgr.add_snapshot(
            step=step_counter,
            C=C, sqrt_g=final_sqrt_g, spark_mask=final_spark_mask,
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

    def _series_quantile(values, q):
        if not values:
            return None
        return float(np.quantile(np.asarray(values, dtype=np.float64), q))

    steps_total = int(step_counter)
    rot_enabled_fraction = (float(rot_enabled_steps) / float(steps_total)) if steps_total > 0 else 0.0
    rot_gate_on_fraction = (float(rot_gate_on_steps_count) / float(steps_total)) if steps_total > 0 else 0.0
    rot_nontrivial_fraction = (float(rot_nontrivial_steps) / float(steps_total)) if steps_total > 0 else 0.0
    eps_warmup = max(0.01, (2.0 / float(steps_total))) if steps_total > 0 else 0.01
    warmup_enabled_fraction_expected = 0.0
    warmup_audit_pass = True
    if rotation_mode == "warmup_vortex" and steps_total > 0:
        warmup_enabled_fraction_expected = min(1.0, float(warmup_steps) / float(steps_total))
        warmup_audit_pass = abs(rot_enabled_fraction - warmup_enabled_fraction_expected) <= eps_warmup

    rot_cfl_max_run = max(rot_cfl_series) if rot_cfl_series else None
    if rot_cfl_max_run is None:
        rot_cfl_status = "ok"
    elif rot_cfl_max_run >= ROT_CFL_FAIL:
        rot_cfl_status = "fail"
    elif rot_cfl_max_run >= ROT_CFL_WARN:
        rot_cfl_status = "warn"
    else:
        rot_cfl_status = "ok"

    theta_rot_med = _series_quantile(rot_theta_series, 0.50)
    theta_rot_q90 = _series_quantile(rot_theta_series, 0.90)
    forcing_like = False
    if theta_rot_med is not None and theta_rot_med > THETA_ROT_MED_THRESH:
        forcing_like = True
    if theta_rot_q90 is not None and theta_rot_q90 > THETA_ROT_Q90_THRESH:
        forcing_like = True

    rot_saturation_frac = (
        float(rot_saturation_step_hits) / float(rot_enabled_steps)
        if rot_enabled_steps > 0
        else 0.0
    )
    rot_run_summary = {
        "steps_total": steps_total,
        "rot_enabled_steps": int(rot_enabled_steps),
        "rot_enabled_fraction": float(rot_enabled_fraction),
        "rot_gate_on_fraction": float(rot_gate_on_fraction),
        "rot_nontrivial_fraction": float(rot_nontrivial_fraction),
        "rot_gate_ever_on": bool(rot_gate_ever_on),
        "rot_gate_off_after_warmup_ok": bool(rot_gate_off_after_warmup_ok),
        "warmup_enabled_fraction_expected": float(warmup_enabled_fraction_expected),
        "eps_warmup": float(eps_warmup),
        "warmup_audit_pass": bool(warmup_audit_pass),
        "rot_cfl_max": rot_cfl_max_run,
        "rot_cfl_status": rot_cfl_status,
        "rot_cfl_warn": ROT_CFL_WARN,
        "rot_cfl_fail": ROT_CFL_FAIL,
        "rot_scale_min": min(rot_scale_min_series) if rot_scale_min_series else None,
        "rot_speed_max": max(rot_speed_max_series) if rot_speed_max_series else None,
        "rot_saturation_scale": ROT_SATURATION_SCALE,
        "rot_saturation_frac": float(rot_saturation_frac),
        "rot_saturation_frac_max": ROT_SATURATION_FRAC_MAX,
        "eps_rot": EPS_ROT,
        "rot_div_rms_med": _series_quantile(rot_div_rms_series, 0.50),
        "rot_div_q90_med": _series_quantile(rot_div_q90_series, 0.50),
        "rot_outside_domain_l1_med": _series_quantile(rot_outside_domain_l1_series, 0.50),
        "rot_outside_domain_l1_q90": _series_quantile(rot_outside_domain_l1_series, 0.90),
        "rot_outside_domain_l1_max": max(rot_outside_domain_l1_series) if rot_outside_domain_l1_series else None,
        "theta_rot_med": theta_rot_med,
        "theta_rot_q90": theta_rot_q90,
        "theta_rot_med_thresh": THETA_ROT_MED_THRESH,
        "theta_rot_q90_thresh": THETA_ROT_Q90_THRESH,
        "forcing_like": bool(forcing_like),
        "cap_speed_used_min": min(rot_cap_speed_used_series) if rot_cap_speed_used_series else None,
        "cap_speed_used_median": _series_quantile(rot_cap_speed_used_series, 0.50),
        "cap_speed_used_max": max(rot_cap_speed_used_series) if rot_cap_speed_used_series else None,
        "rot_vortex_json_path": rot_vortex_json_path_str,
        "rot_vortex_json_hash": rot_vortex_json_hash,
        "rotation_model_class": rotation_model_class,
        "memory_corr_u_jrc_med": _series_quantile(memory_corr_u_jrc_series, 0.50),
        "memory_corr_u_gradc_med": _series_quantile(memory_corr_u_gradc_series, 0.50),
    }
    dt_policy, dt_summary = _dt_policy_and_summary(dt_hist)
    rot_run_summary["dt_policy"] = dt_policy
    rot_run_summary.update(dt_summary)
    rotation_sidecar_payload = _build_rotation_config_payload(
        rot_run_summary=rot_run_summary,
        dt_policy=dt_policy,
        dt_summary=dt_summary,
    )
    rot_run_summary["rotation_config_hash"] = rotation_sidecar_payload.get("rotation_config_hash")
    sidecar_paths: list[Path] = []
    if telemetry_jsonl_path_for_run:
        sidecar_paths.append(Path(telemetry_jsonl_path_for_run).with_name("rotation_config.json"))
    if HEADLESS_MODE and STORAGE_MODE == "disk":
        sidecar_paths.append(Path(SNAPSHOT_DIR) / "rotation_config.json")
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
        out_path = _write_rotation_config_sidecar(p, rotation_sidecar_payload)
        if out_path is not None:
            sidecar_written_paths.append(out_path)
    if sidecar_written_paths:
        rot_run_summary["rotation_config_json"] = sidecar_written_paths[0]
        rot_run_summary["rotation_config_json_paths"] = sidecar_written_paths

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
        "domain_cap_hit_invalid_threshold": float(HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH),
        "homeostat_saturation_invalid_threshold": float(HOMEOSTAT_SATURATION_INVALID_THRESH),
        "homeostat_saturation_step_policy_id": HOMEOSTAT_SATURATION_STEP_POLICY_ID,
        "homeostat_validity_precedence_policy_id": HOMEOSTAT_VALIDITY_PRECEDENCE_POLICY_ID,
        "homeostat_domain_cap_invalid": domain_cap_invalid,
        "homeostat_saturation_invalid": saturation_invalid,
        "homeostat_validity": homeostat_validity,
        "homeostat_invalid_reason": homeostat_invalid_reason,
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
    }
    homeostat_sidecar_payload = _build_homeostat_config_payload(
        homeostat_run_summary=homeostat_run_summary,
        dt_policy=dt_policy,
        dt_summary=dt_summary,
    )
    homeostat_run_summary["homeostat_config_hash"] = homeostat_sidecar_payload.get("homeostat_config_hash")
    homeostat_run_summary["homeostat_config_hash_canonicalization"] = HOMEOSTAT_HASH_CANONICALIZATION
    homeostat_sidecar_paths: list[Path] = []
    if telemetry_jsonl_path_for_run:
        telemetry_sidecar_base = Path(telemetry_jsonl_path_for_run)
        # Primary: per-telemetry sidecar path, safe under concurrent readback runs.
        homeostat_sidecar_paths.append(telemetry_sidecar_base.with_suffix(".homeostat_config.json"))
        # Compatibility: legacy shared filename in the telemetry directory.
        homeostat_sidecar_paths.append(telemetry_sidecar_base.with_name("homeostat_config.json"))
    if HEADLESS_MODE and STORAGE_MODE == "disk":
        homeostat_sidecar_paths.append(Path(SNAPSHOT_DIR) / "homeostat_config.json")
    homeostat_sidecar_paths_unique: list[Path] = []
    seen_homeostat_sidecars: set[str] = set()
    for p in homeostat_sidecar_paths:
        key = str(p.resolve()) if p.is_absolute() else str((ROOT_DIR / p).resolve())
        if key in seen_homeostat_sidecars:
            continue
        seen_homeostat_sidecars.add(key)
        homeostat_sidecar_paths_unique.append(p)
    homeostat_sidecar_written_paths: list[str] = []
    for p in homeostat_sidecar_paths_unique:
        out_path = _write_homeostat_config_sidecar(p, homeostat_sidecar_payload)
        if out_path is not None:
            homeostat_sidecar_written_paths.append(out_path)
    if homeostat_sidecar_written_paths:
        homeostat_run_summary["homeostat_config_json"] = homeostat_sidecar_written_paths[0]
        homeostat_run_summary["homeostat_config_json_paths"] = homeostat_sidecar_written_paths

    intervention_sidecar_payload = _build_intervention_config_payload(
        dt_policy=dt_policy,
        dt_summary=dt_summary,
        rotation_config_payload=rotation_sidecar_payload,
        homeostat_config_payload=homeostat_sidecar_payload,
    )
    intervention_sidecar_paths: list[Path] = []
    if telemetry_jsonl_path_for_run:
        intervention_sidecar_base = Path(telemetry_jsonl_path_for_run)
        intervention_sidecar_paths.append(
            intervention_sidecar_base.with_suffix(".intervention_config.json")
        )
        intervention_sidecar_paths.append(
            intervention_sidecar_base.with_name("intervention_config.json")
        )
    if HEADLESS_MODE and STORAGE_MODE == "disk":
        intervention_sidecar_paths.append(Path(SNAPSHOT_DIR) / "intervention_config.json")
    intervention_sidecar_paths_unique: list[Path] = []
    seen_intervention_sidecars: set[str] = set()
    for p in intervention_sidecar_paths:
        key = str(p.resolve()) if p.is_absolute() else str((ROOT_DIR / p).resolve())
        if key in seen_intervention_sidecars:
            continue
        seen_intervention_sidecars.add(key)
        intervention_sidecar_paths_unique.append(p)
    intervention_sidecar_written_paths: list[str] = []
    for p in intervention_sidecar_paths_unique:
        out_path = _write_intervention_config_sidecar(p, intervention_sidecar_payload)
        if out_path is not None:
            intervention_sidecar_written_paths.append(out_path)

    combined_run_summary = dict(rot_run_summary)
    combined_run_summary.update(homeostat_run_summary)
    combined_run_summary["intervention_config_hash"] = intervention_sidecar_payload.get(
        "intervention_config_hash"
    )
    if intervention_sidecar_written_paths:
        combined_run_summary["intervention_config_json"] = intervention_sidecar_written_paths[0]
        combined_run_summary["intervention_config_json_paths"] = intervention_sidecar_written_paths
    if ROT_TEST_FORCE_J2_SOURCE is not None:
        combined_run_summary["rot_test_force_j2_source"] = ROT_TEST_FORCE_J2_SOURCE
    if HEADLESS_MODE and snap_mgr is not None:
        snap_mgr.update_meta(**combined_run_summary)
    _hook("run_summary", **combined_run_summary)

    if dt_hist:
        final_nonlocal_mean, final_nonlocal_rms = compute_nonlocal_diagnostics(C)
        print(
            f"[HEADLESS DONE] steps={step_counter}  dt={dt_hist[-1]:.3e}  "
            f"mass={mass_hist[-1]:.4f}  I_mass={I_mass_hist[-1]:.4f}  ids={ids_hist[-1]}"
        )
        print(
            f"[ROT] enabled_steps={rot_run_summary['rot_enabled_steps']}  "
            f"enabled_fraction={rot_run_summary['rot_enabled_fraction']:.6f}  "
            f"gate_ever_on={rot_run_summary['rot_gate_ever_on']}  "
            f"warmup_off_ok={rot_run_summary['rot_gate_off_after_warmup_ok']}  "
            f"cfl_status={rot_run_summary['rot_cfl_status']}"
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
