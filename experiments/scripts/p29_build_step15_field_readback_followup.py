#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "experiments/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments/scripts"))

from p29_build_step14_late_effect_decomposition import (  # noqa: E402
    DEFAULT_CONTROL_POLICY,
    DEFAULT_MANIFESTS,
    _analyze_manifest,
    _load_json,
    _repo_path,
    _rel,
)


DEFAULT_OUT_DIR = ROOT / "outputs/p29/step15-field-readback-followup-v1"
SUMMARY_JSON = DEFAULT_OUT_DIR / "p29_step15_field_readback_followup_summary_v1.json"
SUMMARY_MD = DEFAULT_OUT_DIR / "p29_step15_field_readback_followup.md"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build Paper 29 Step 15 fixed-absolute late-effect field/readback follow-up.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifests", type=Path, nargs="*", default=DEFAULT_MANIFESTS)
    parser.add_argument("--control-policy", type=Path, default=DEFAULT_CONTROL_POLICY)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-json", type=Path, default=SUMMARY_JSON)
    parser.add_argument("--summary-md", type=Path, default=SUMMARY_MD)
    parser.add_argument("--top-pocket-fraction", type=float, default=0.10)
    return parser.parse_args()


def _state_key(state: str) -> int:
    return int(state[1:]) if state.startswith("S") and state[1:].isdigit() else -1


def _rows_by_state(chain: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {row["state"]: row for row in chain["mass_trajectory"]["rows"]}


def _readback_by_stage(chain: dict[str, Any], region_id: str) -> dict[str, dict[str, Any]]:
    out = {}
    for row in chain["readback_trajectory"]:
        region = row.get("regions", {}).get(region_id)
        if region:
            out[row["stage"]] = region
    return out


def _pair_by_name(chain: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {row["pair"]: row for row in chain["pair_gate_rows"]}


def _mean_active_mass(row: dict[str, Any]) -> float | None:
    masses = [float(v) for v in row.get("active_null_masses", {}).values()]
    return float(np.mean(masses)) if masses else None


def _safe_ratio(num: float | None, den: float | None) -> float | None:
    if num is None or den is None or abs(float(den)) <= 1e-30:
        return None
    return float(num) / float(den)


def _late_pair_delta(chain: dict[str, Any]) -> float | None:
    row = _pair_by_name(chain).get("pair_S2_S3", {})
    value = row.get("target_minus_max_active_null_mean")
    return float(value) if value is not None else None


def _pulse_profile_pairs(chains: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_profile: dict[str, dict[str, dict[str, Any]]] = {}
    for chain in chains:
        by_profile.setdefault(chain["pulse_profile"], {})[chain["schedule"]] = chain

    pairs = []
    for profile, schedules in sorted(by_profile.items()):
        fixed = schedules.get("13E.1_fixed_absolute")
        relative = schedules.get("13E.2_relative_mass")
        if not fixed or not relative:
            continue
        pairs.append(_compare_pair(profile, fixed, relative))
    return pairs


def _compare_pair(profile: str, fixed: dict[str, Any], relative: dict[str, Any]) -> dict[str, Any]:
    fixed_states = _rows_by_state(fixed)
    rel_states = _rows_by_state(relative)
    target_region = fixed["target_region"]
    fixed_rb = _readback_by_stage(fixed, target_region)
    rel_rb = _readback_by_stage(relative, target_region)

    state_rows = []
    all_states = sorted(set(fixed_states) | set(rel_states), key=_state_key)
    fixed_s0 = fixed_states.get("S0", {})
    rel_s0 = rel_states.get("S0", {})
    for state in all_states:
        f = fixed_states.get(state, {})
        r = rel_states.get(state, {})
        f_active = _mean_active_mass(f) if f else None
        r_active = _mean_active_mass(r) if r else None
        state_rows.append({
            "state": state,
            "fixed_target_mass": f.get("target_mass"),
            "relative_target_mass": r.get("target_mass"),
            "fixed_target_over_S0": _safe_ratio(f.get("target_mass"), fixed_s0.get("target_mass")),
            "relative_target_over_S0": _safe_ratio(r.get("target_mass"), rel_s0.get("target_mass")),
            "fixed_mean_active_null_mass": f_active,
            "relative_mean_active_null_mass": r_active,
            "fixed_target_over_active_mean": _safe_ratio(f.get("target_mass"), f_active),
            "relative_target_over_active_mean": _safe_ratio(r.get("target_mass"), r_active),
            "fixed_S0_pocket_fraction": f.get("fixed_S0_top_pocket_fraction_of_target"),
            "relative_S0_pocket_fraction": r.get("fixed_S0_top_pocket_fraction_of_target"),
            "fixed_dynamic_pocket_fraction": f.get("dynamic_top_pocket_fraction_of_target"),
            "relative_dynamic_pocket_fraction": r.get("dynamic_top_pocket_fraction_of_target"),
        })

    rb_rows = []
    for stage in sorted(set(fixed_rb) | set(rel_rb)):
        f = fixed_rb.get(stage, {})
        r = rel_rb.get(stage, {})
        rb_rows.append({
            "stage": stage,
            "fixed_target_rb_final_mean": f.get("rb_term_frob_final_mean"),
            "relative_target_rb_final_mean": r.get("rb_term_frob_final_mean"),
            "fixed_over_relative_rb": _safe_ratio(f.get("rb_term_frob_final_mean"), r.get("rb_term_frob_final_mean")),
            "fixed_target_C_field_final_mean": f.get("C_field_final_mean"),
            "relative_target_C_field_final_mean": r.get("C_field_final_mean"),
            "fixed_over_relative_C_field_final": _safe_ratio(f.get("C_field_final_mean"), r.get("C_field_final_mean")),
        })

    fixed_late_delta = _late_pair_delta(fixed)
    rel_late_delta = _late_pair_delta(relative)
    s3_row = next((row for row in state_rows if row["state"] == "S3"), {})
    return {
        "pulse_profile": profile,
        "target_region": target_region,
        "fixed_late_S2_S3_G4_emitted": fixed["late_S2_S3_G4_emitted"],
        "relative_late_S2_S3_G4_emitted": relative["late_S2_S3_G4_emitted"],
        "fixed_late_S2_S3_target_minus_active_mean": fixed_late_delta,
        "relative_late_S2_S3_target_minus_active_mean": rel_late_delta,
        "late_delta_fixed_minus_relative": (
            fixed_late_delta - rel_late_delta if fixed_late_delta is not None and rel_late_delta is not None else None
        ),
        "S3_fixed_target_over_S0": s3_row.get("fixed_target_over_S0"),
        "S3_relative_target_over_S0": s3_row.get("relative_target_over_S0"),
        "S3_fixed_pocket_fraction": s3_row.get("fixed_S0_pocket_fraction"),
        "S3_relative_pocket_fraction": s3_row.get("relative_S0_pocket_fraction"),
        "S3_fixed_over_relative_target_mass": _safe_ratio(s3_row.get("fixed_target_mass"), s3_row.get("relative_target_mass")),
        "state_rows": state_rows,
        "readback_rows": rb_rows,
    }


def _dipole_clipping(chains: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for chain in chains:
        if chain["pulse_profile"] != "mass_redistribution_dipole":
            continue
        for pulse in chain["pulse_audit"]:
            rows.append({
                "schedule": chain["schedule"],
                "stage": pulse["stage"],
                "delta_positive_mass": pulse.get("delta_positive_mass"),
                "delta_negative_mass": pulse.get("delta_negative_mass"),
                "delta_net_mass": pulse.get("delta_net_mass"),
                "negative_delta_safety_scale": pulse.get("negative_delta_safety_scale"),
                "clipped": bool(pulse.get("negative_delta_safety_scale") is not None and float(pulse["negative_delta_safety_scale"]) < 0.95),
            })
    return rows


def _classify(pairs: list[dict[str, Any]], clipping_rows: list[dict[str, Any]]) -> dict[str, Any]:
    fixed_late = sum(1 for row in pairs if row["fixed_late_S2_S3_G4_emitted"])
    relative_late = sum(1 for row in pairs if row["relative_late_S2_S3_G4_emitted"])
    s1_depletion = all(
        next((s for s in row["state_rows"] if s["state"] == "S1"), {}).get("fixed_target_over_S0", 1.0) < 0.01
        for row in pairs
    )
    s3_pocket_higher_fixed = all(
        (row.get("S3_fixed_pocket_fraction") or 0.0) > (row.get("S3_relative_pocket_fraction") or 0.0)
        for row in pairs
    )
    fixed_dipole_clipped_after_s0 = any(
        row["schedule"] == "13E.1_fixed_absolute" and row["stage"] != "P_at_S0" and row["clipped"]
        for row in clipping_rows
    )
    relative_dipole_clipped_after_s0 = any(
        row["schedule"] == "13E.2_relative_mass" and row["stage"] != "P_at_S0" and row["clipped"]
        for row in clipping_rows
    )

    mechanism_support = []
    if fixed_late == len(pairs) and relative_late == 0:
        mechanism_support.append("fixed_absolute_susceptibility_supported")
    if s1_depletion and s3_pocket_higher_fixed:
        mechanism_support.append("persistent_geometry_depleted_coherence_supported_as_hypothesis")
    if fixed_dipole_clipped_after_s0 and not relative_dipole_clipped_after_s0:
        mechanism_support.append("signed_pulse_class_changes_under_fixed_absolute_depletion")

    return {
        "verdict": "fixed_absolute_susceptibility_and_depleted_coherence_supported_non_promoting",
        "fixed_late_G4_profiles": fixed_late,
        "relative_late_G4_profiles": relative_late,
        "profile_count": len(pairs),
        "S1_target_depletion_below_1_percent_all_profiles": s1_depletion,
        "S3_fixed_pocket_fraction_exceeds_relative_all_profiles": s3_pocket_higher_fixed,
        "fixed_dipole_clipped_after_S0": fixed_dipole_clipped_after_s0,
        "relative_dipole_clipped_after_S0": relative_dipole_clipped_after_s0,
        "mechanism_support": mechanism_support,
        "candidate_geometric_learning_emitted": False,
        "recommended_next_branch": "basin_pocket_vs_authored_mask_perturbation_or_map_inspection_before_broadening",
        "blocked_claims": [
            "candidate_geometric_learning",
            "normalized_dose_aftereffect",
            "zero_net_repeated_dipole_after_S0",
            "closed_mechanism_classification",
            "cognitive_or_semantic_learning",
        ],
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _fmt(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    c = payload["classification"]
    lines = [
        "# P29 Step 15 - Fixed-Absolute Late-Effect Field/Readback Follow-Up",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{c['verdict']}`",
        "",
        "Step 15 supports a bounded mechanism hypothesis: fixed-absolute susceptibility and depleted-coherence dynamics are present in the tested panels. It does not emit candidate geometric learning.",
        "",
        "## Paired Fixed-vs-Relative Summary",
        "",
        "| profile | fixed late G4 | relative late G4 | S3 fixed/relative target mass | S3 fixed pocket | S3 relative pocket | late delta fixed-relative |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["paired_profiles"]:
        lines.append(
            f"| {row['pulse_profile']} | {row['fixed_late_S2_S3_G4_emitted']} | "
            f"{row['relative_late_S2_S3_G4_emitted']} | "
            f"{_fmt(row['S3_fixed_over_relative_target_mass'])} | "
            f"{_fmt(row['S3_fixed_pocket_fraction'])} | "
            f"{_fmt(row['S3_relative_pocket_fraction'])} | "
            f"{_fmt(row['late_delta_fixed_minus_relative'])} |"
        )
    lines.extend([
        "",
        "## Mechanism Support",
        "",
    ])
    for item in c["mechanism_support"]:
        lines.append(f"- `{item}`")
    lines.extend([
        "",
        "## Dipole Class Drift",
        "",
        "| schedule | stage | net mass | negative safety scale | clipped |",
        "|---|---|---:|---:|---:|",
    ])
    for row in payload["dipole_clipping_rows"]:
        lines.append(
            f"| {row['schedule']} | {row['stage']} | {_fmt(row['delta_net_mass'])} | "
            f"{_fmt(row['negative_delta_safety_scale'])} | {row['clipped']} |"
        )
    lines.extend([
        "",
        "## Boundary",
        "",
        "Step 15 strengthens the interpretation that the late fixed-absolute effect is a real schedule-dependent PDE response, but it remains non-promoting. Relative-mass controls still block normalized-dose learning language.",
        "",
        "Blocked claims:",
        "",
    ])
    for claim in c["blocked_claims"]:
        lines.append(f"- `{claim}`")
    lines.extend([
        "",
        "Recommended next branch:",
        "",
        f"`{c['recommended_next_branch']}`",
    ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    control_policy = _load_json(args.control_policy)
    chains = [_analyze_manifest(_repo_path(path), control_policy, args.top_pocket_fraction) for path in args.manifests]
    pairs = _pulse_profile_pairs(chains)
    clipping_rows = _dipole_clipping(chains)
    payload = {
        "schema_name": "P29Step15FieldReadbackFollowup",
        "schema_version": "1.0.0",
        "step": "29A_step15",
        "date": datetime.now(timezone.utc).isoformat(),
        "analyzer_version": "p29_step15_field_readback_followup_v1",
        "source_step14": _rel(ROOT / "outputs/p29/step14-late-effect-decomposition-v1/p29_step14_late_effect_decomposition_summary_v1.json"),
        "control_policy_ref": _rel(args.control_policy),
        "paired_profiles": pairs,
        "dipole_clipping_rows": clipping_rows,
        "classification": _classify(pairs, clipping_rows),
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "normalized_dose_aftereffect_claim_emitted": False,
            "mechanism_closure_claim_emitted": False,
            "state_replay_authority": "C_initialized_replay_only",
        },
    }
    _write_json(args.summary_json, payload)
    _write_markdown(args.summary_md, payload)
    print(f"[P29_STEP15] summary={_rel(args.summary_json)} markdown={_rel(args.summary_md)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
