#!/usr/bin/env python3
"""Launch allowlisted P30 CUDA runners for Step 50 and later.

This wrapper exists so external-sandbox approval can be granted to one narrow
launcher command while the launcher itself prevents arbitrary Python dispatch.
Only scripts in ALLOWED_RUNNERS can be executed.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = ROOT / "experiments/scripts"


ALLOWED_RUNNERS: dict[str, str] = {
    # Step 50 is closed. These aliases remain for audit/reproduction only.
    "50b": "p30_run_step50b_endogenous_coupling_surface_candidate_search.py",
    "50i": "p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot.py",
    "50k": "p30_run_step50k_bridge_selector_lift_prepare_panel.py",
    "50m": "p30_run_step50m_neck_proximity_selector_score_lift_prepare_panel.py",
    "50o": "p30_run_step50o_compact_selector_high_focus_composition_panel.py",
    "50q": "p30_run_step50q_amplitude_lobe_repair_prepare_panel.py",
    "50s": "p30_run_step50s_load_dose_attenuation_prepare_panel.py",
    "50u": "p30_run_step50u_dose050_field_focus_restoration_prepare_panel.py",
    "50w": "p30_run_step50w_phase_bridge_prepare_panel.py",
    "50aa": "p30_run_step50aa_core_shoulder_scaffold_prepare_panel.py",
    "50ac": "p30_run_step50ac_area_preserving_shoulder_scaffold_prepare_panel.py",
    "50ae": "p30_run_step50ae_ring6_s004_local_bridge_prepare_panel.py",
    "50ag": "p30_run_step50ag_near_gate_phase_hold_micro_panel.py",
    "50ai": "p30_run_step50ai_mature_focus_selector_lift_micro_panel.py",
    "50ak": "p30_run_step50ak_temporal_overlap_microline_prepare_panel.py",
    "50am": "p30_run_step50am_lower_anchor_shoulder_topology_repair_panel.py",
    "50ao": "p30_run_step50ao_lower_anchor_placement_phase_microline.py",
    "50ap": "p30_run_step50ap_exact_c0_repeatability_audit.py",
    "50ar": "p30_run_step50ar_device_stratified_exact_c0_repeatability_audit.py",
    "50at": "p30_run_step50ar_device_stratified_exact_c0_repeatability_audit.py",
    "50av": "p30_run_step50ar_device_stratified_exact_c0_repeatability_audit.py",
    "50ax": "p30_run_step50ax_robust_margin_precondition_design.py",
    "50az": "p30_run_step50az_cross_stratum_selector_floor_design.py",
    "50bb": "p30_run_step50bb_dual_shoulder_selector_window_bridge.py",
    # Step 51 CUDA aliases should be added only after the analysis gates define
    # a reusable/generative class rather than a local proxy target.
    "52e": "p30_run_step52e_fixed_phase_retention_contrast.py",
    "52j": "p30_run_step52j_surface_preserving_selector_resolution_contrast.py",
    "52za": "p30_run_step52za_late_band_c_initialized_continuation_validation.py",
    "53f": "p30_run_step53f_fixed_role_taxonomy_replication.py",
    "53j": "p30_run_step53j_fixed_context_role_availability_gate.py",
    "53p": "p30_run_step53p_pre_domain_near_carrier_availability_gate.py",
    "54f": "p30_run_step54f_early_route_availability_gate.py",
    "54s": "p30_run_step54s_inner_near_capture_availability_gate.py",
    "55j": "p30_run_step55j_interface_capture_lip_design_probe.py",
    "55p": "p30_run_step55p_minimal_synchrony_conversion_probe.py",
    "56b": "p30_run_step56b_core_funded_lip_synchrony_conversion_probe.py",
    "59f": "p30_run_step59f_withdrawn_interface_lip_coformation_cuda_test.py",
    "59k": "p30_run_step59k_external_funded_context_lip_cuda_gate.py",
    "59v": "p30_run_step59v_cm4_on_time_edge_reproduction_gate.py",
    "59za": "p30_run_step59za_fresh_seed_gate_transition_availability_panel.py",
    "59zh": "p30_run_step59zh_fresh_completion_route_availability_gate.py",
    "60e": "p30_run_step60e_long_gaussian_relaxation_turning_point.py",
}


def _extract_launcher_flags(argv: list[str]) -> tuple[list[str], dict[str, bool]]:
    flags = {"list": False, "launcher_dry_run": False}
    cleaned: list[str] = []
    for item in argv:
        if item == "--list":
            flags["list"] = True
        elif item == "--launcher-dry-run":
            flags["launcher_dry_run"] = True
        else:
            cleaned.append(item)
    return cleaned, flags


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Launch a hardcoded P30 CUDA runner.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  ./venv/bin/python experiments/scripts/p30_run_step50_cuda_launcher.py --list\n"
            "  ./venv/bin/python experiments/scripts/p30_run_step50_cuda_launcher.py 50w -- --cuda-devices 0 1 2 3 --max-workers 4\n"
            "  ./venv/bin/python experiments/scripts/p30_run_step50_cuda_launcher.py p30_run_step50w_phase_bridge_prepare_panel.py -- --dry-run\n"
        ),
    )
    parser.add_argument("runner", nargs="?", help="Runner alias or allowlisted script filename.")
    parser.add_argument("runner_args", nargs=argparse.REMAINDER, help="Arguments passed to the selected runner.")
    return parser.parse_args(argv)


def _allowed_by_name() -> dict[str, str]:
    allowed = dict(ALLOWED_RUNNERS)
    for alias, filename in ALLOWED_RUNNERS.items():
        allowed[filename] = filename
        allowed[f"experiments/scripts/{filename}"] = filename
        allowed[f"./experiments/scripts/{filename}"] = filename
        allowed[f"step{alias}"] = filename
    return allowed


def _resolve_runner(runner: str) -> Path:
    allowed = _allowed_by_name()
    if runner not in allowed:
        choices = ", ".join(sorted(ALLOWED_RUNNERS))
        raise SystemExit(f"Runner is not allowlisted: {runner!r}. Allowed aliases: {choices}")
    script = (SCRIPT_DIR / allowed[runner]).resolve()
    script_dir = SCRIPT_DIR.resolve()
    try:
        script.relative_to(script_dir)
    except ValueError as exc:
        raise SystemExit(f"Resolved runner escaped experiments/scripts: {script}") from exc
    if not script.is_file():
        raise SystemExit(f"Allowlisted runner does not exist: {script}")
    valid_prefixes = (
        "p30_run_step50",
        "p30_run_step51",
        "p30_run_step52",
        "p30_run_step53",
        "p30_run_step54",
        "p30_run_step55",
        "p30_run_step56",
        "p30_run_step59",
        "p30_run_step60",
    )
    if script.suffix != ".py" or not script.name.startswith(valid_prefixes):
        raise SystemExit(f"Allowlisted runner has invalid P30 runner script shape: {script.name}")
    return script


def _clean_runner_args(args: list[str]) -> list[str]:
    if args and args[0] == "--":
        return args[1:]
    return args


def _list_allowed() -> None:
    payload = {
        alias: f"experiments/scripts/{filename}" for alias, filename in sorted(ALLOWED_RUNNERS.items())
    }
    print(json.dumps(payload, indent=2, sort_keys=True))


def main() -> int:
    cleaned_argv, launcher_flags = _extract_launcher_flags(sys.argv[1:])
    args = _parse_args(cleaned_argv)
    if launcher_flags["list"]:
        _list_allowed()
        return 0
    if not args.runner:
        raise SystemExit("Missing runner. Use --list to see allowlisted P30 CUDA runners.")
    script = _resolve_runner(str(args.runner))
    runner_args = _clean_runner_args(list(args.runner_args))
    command = [sys.executable, str(script), *runner_args]
    if launcher_flags["launcher_dry_run"]:
        print(json.dumps({"command": command, "runner": str(script.relative_to(ROOT))}, indent=2))
        return 0
    completed = subprocess.run(command, cwd=ROOT, check=False)
    return int(completed.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
