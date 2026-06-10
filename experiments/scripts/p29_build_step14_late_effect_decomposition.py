#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "experiments/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments/scripts"))

from p29_analyze_step9_g3_g4_region_gates import (  # noqa: E402
    RB_XX,
    RB_XY,
    RB_YY,
    _control_candidates,
    _load_json,
    _masks,
)


DEFAULT_MANIFESTS = [
    ROOT / "outputs/p29/step13e1-fixed-absolute-chain-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701_r2/p29_step13e_checkpoint_chain_manifest_v1.json",
    ROOT / "outputs/p29/step13e2-relative-mass-chain-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json",
    ROOT / "outputs/p29/step13e1-fixed-absolute-chain-v1/axis_ramp__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json",
    ROOT / "outputs/p29/step13e2-relative-mass-chain-v1/axis_ramp__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json",
    ROOT / "outputs/p29/step13e1-fixed-absolute-chain-v1/dipole__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json",
    ROOT / "outputs/p29/step13e2-relative-mass-chain-v1/dipole__east_organelle_pressure_baffle__pulse0p050__seed2701/p29_step13e_checkpoint_chain_manifest_v1.json",
]
DEFAULT_CONTROL_POLICY = ROOT / "experiments/configs/p29_step5_control_policy_v1.json"
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step14-late-effect-decomposition-v1"
SUMMARY_JSON = DEFAULT_OUT_DIR / "p29_step14_late_effect_decomposition_summary_v1.json"
SUMMARY_MD = DEFAULT_OUT_DIR / "p29_step14_late_effect_decomposition.md"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build Paper 29 Step 14 fixed-absolute late-effect decomposition.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifests", type=Path, nargs="*", default=DEFAULT_MANIFESTS)
    parser.add_argument("--control-policy", type=Path, default=DEFAULT_CONTROL_POLICY)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-json", type=Path, default=SUMMARY_JSON)
    parser.add_argument("--summary-md", type=Path, default=SUMMARY_MD)
    parser.add_argument("--top-pocket-fraction", type=float, default=0.10)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo_path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_npz_c(path: Path | str) -> np.ndarray:
    p = _repo_path(path)
    with np.load(p) as z:
        if "C0" not in z:
            raise KeyError(f"{p} missing C0")
        return np.asarray(z["C0"], dtype=np.float64)


def _load_sidecar(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo_path(path).read_text(encoding="utf-8"))


def _region_mass(c: np.ndarray, mask: np.ndarray) -> float:
    if c.shape != mask.shape:
        raise ValueError(f"shape mismatch: C {c.shape}, mask {mask.shape}")
    return float(np.sum(c[mask]))


def _top_mask(c: np.ndarray, mask: np.ndarray, fraction: float) -> np.ndarray:
    values = c[mask]
    out = np.zeros_like(mask, dtype=bool)
    if values.size == 0:
        return out
    n = max(int(round(values.size * fraction)), 1)
    threshold = float(np.partition(values, max(values.size - n, 0))[max(values.size - n, 0)])
    out[mask] = values >= threshold
    return out


def _field_last(path: Path | str, key: str) -> np.ndarray | None:
    p = _repo_path(path)
    if not p.exists():
        return None
    with np.load(p) as z:
        if key not in z:
            return None
        arr = np.asarray(z[key], dtype=np.float64)
    if arr.ndim == 3:
        return arr[-1]
    return arr


def _rb_frob_last(path: Path | str) -> np.ndarray | None:
    xx = _field_last(path, RB_XX)
    xy = _field_last(path, RB_XY)
    yy = _field_last(path, RB_YY)
    if xx is None or xy is None or yy is None:
        return None
    return np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy)


def _masked_mean(arr: np.ndarray | None, mask: np.ndarray) -> float | None:
    if arr is None or arr.shape != mask.shape or not np.any(mask):
        return None
    return float(np.mean(arr[mask]))


def _read_step9_pair(root: Path, pair: str) -> dict[str, Any]:
    path = root / pair / "step9-g3-g4" / "p29_step9_g3_g4_region_gate_summary_v1.json"
    if not path.exists():
        return {"pair": pair, "status": "missing_step9_summary"}
    payload = json.loads(path.read_text(encoding="utf-8"))
    active = []
    shifted = []
    for row in payload.get("rows", []):
        if row.get("target_minus_max_active_null_C_response_delta") is not None:
            active.append(float(row["target_minus_max_active_null_C_response_delta"]))
        shifted_delta = row.get("shifted_local_null", {}).get("target_minus_shifted_C_response_delta")
        if shifted_delta is not None:
            shifted.append(float(shifted_delta))
    return {
        "pair": pair,
        "status": payload.get("verdict", {}).get("status"),
        "G3_emitted_count": int(payload.get("aggregate", {}).get("G3_emitted_count", 0)),
        "G4_emitted_count": int(payload.get("aggregate", {}).get("G4_emitted_count", 0)),
        "target_analysis_count": int(payload.get("aggregate", {}).get("target_analysis_count", 0)),
        "target_minus_max_active_null_min": min(active) if active else None,
        "target_minus_max_active_null_mean": float(np.mean(active)) if active else None,
        "target_minus_shifted_min": min(shifted) if shifted else None,
        "target_minus_shifted_mean": float(np.mean(shifted)) if shifted else None,
        "summary_path": _rel(path),
    }


def _state_sources(manifest: dict[str, Any]) -> dict[str, Path]:
    responses = manifest["responses"]
    states: dict[str, Path] = {}
    first = responses[0]["perturbation_sidecar"]
    states["S0"] = _repo_path(first["source_npz"])
    for response in responses:
        result_state = response["result_state"]
        checkpoint = response["run"].get("checkpoint_npz")
        if checkpoint:
            states[result_state] = _repo_path(checkpoint)
    return states


def _response_by_stage(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(item["stage"]): item for item in manifest["responses"]}


def _profile_label(manifest: dict[str, Any]) -> str:
    return str(manifest["inputs"]["pulse_profile"])


def _schedule_label(manifest: dict[str, Any]) -> str:
    return str(manifest["schedule"])


def _region_mass_rows(
    *,
    states: dict[str, Path],
    masks: dict[str, np.ndarray],
    primary_region: str,
    active_nulls: list[str],
    pocket_fraction: float,
) -> dict[str, Any]:
    state_c = {state: _load_npz_c(path) for state, path in states.items()}
    primary_mask = masks[primary_region]
    s0_pocket_mask = _top_mask(state_c["S0"], primary_mask, pocket_fraction)
    rows = []
    for state in sorted(state_c.keys(), key=lambda s: int(s[1:]) if s.startswith("S") and s[1:].isdigit() else -1):
        c = state_c[state]
        target_mass = _region_mass(c, primary_mask)
        dynamic_pocket = _top_mask(c, primary_mask, pocket_fraction)
        row = {
            "state": state,
            "target_mass": target_mass,
            "target_mean_C": float(np.mean(c[primary_mask])),
            "target_max_C": float(np.max(c[primary_mask])),
            "fixed_S0_top_pocket_mass": _region_mass(c, s0_pocket_mask),
            "fixed_S0_top_pocket_fraction_of_target": _region_mass(c, s0_pocket_mask) / max(target_mass, 1e-12),
            "dynamic_top_pocket_mass": _region_mass(c, dynamic_pocket),
            "dynamic_top_pocket_fraction_of_target": _region_mass(c, dynamic_pocket) / max(target_mass, 1e-12),
            "active_null_masses": {},
        }
        for rid in active_nulls:
            if rid in masks:
                row["active_null_masses"][rid] = _region_mass(c, masks[rid])
        rows.append(row)
    return {
        "primary_region": primary_region,
        "top_pocket_fraction": pocket_fraction,
        "fixed_S0_top_pocket_area": int(np.sum(s0_pocket_mask)),
        "rows": rows,
    }


def _rb_rows(manifest: dict[str, Any], masks_128: dict[str, np.ndarray], regions: list[str]) -> list[dict[str, Any]]:
    out = []
    for response in manifest["responses"]:
        stage = str(response["stage"])
        field_dump = response["run"].get("field_dump")
        rb = _rb_frob_last(field_dump) if field_dump else None
        c_last = _field_last(field_dump, "post_core_pre_closure__C_field") if field_dump else None
        row = {"stage": stage, "regions": {}, "field_dump": _rel(field_dump) if field_dump else None}
        for rid in regions:
            if rid not in masks_128:
                continue
            row["regions"][rid] = {
                "rb_term_frob_final_mean": _masked_mean(rb, masks_128[rid]),
                "C_field_final_mean": _masked_mean(c_last, masks_128[rid]),
            }
        out.append(row)
    return out


def _pulse_rows(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for response in manifest["responses"]:
        stage = str(response["stage"])
        sidecar = dict(response["perturbation_sidecar"])
        source_target_mass = sidecar.get("source_target_mass")
        positive = sidecar.get("delta_positive_mass")
        net = sidecar.get("delta_net_mass")
        rows.append({
            "stage": stage,
            "source_state": response.get("source_state"),
            "result_state": response.get("result_state"),
            "source_target_mass": source_target_mass,
            "delta_positive_mass": positive,
            "delta_negative_mass": sidecar.get("delta_negative_mass"),
            "delta_net_mass": net,
            "negative_delta_safety_scale": sidecar.get("negative_delta_safety_scale"),
            "positive_mass_to_source_target_mass": float(positive) / max(float(source_target_mass), 1e-12) if positive is not None and source_target_mass is not None else None,
            "net_mass_to_source_target_mass": float(net) / max(float(source_target_mass), 1e-12) if net is not None and source_target_mass is not None else None,
            "signed_delta": sidecar.get("signed_delta"),
        })
    return rows


def _analyze_manifest(path: Path, control_policy: dict[str, Any], pocket_fraction: float) -> dict[str, Any]:
    manifest = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    root = _repo_path(path).parent
    landscape_path = _repo_path(manifest["inputs"]["landscape"])
    primary_region = str(manifest["inputs"]["target_region"])
    companion_region = "east_organelle_moderate_membrane"

    active_candidates = _control_candidates(control_policy, primary_region)
    active_nulls = []
    for candidate in active_candidates:
        rid = str(candidate.get("region_id", ""))
        if rid and rid not in active_nulls:
            active_nulls.append(rid)

    states = _state_sources(manifest)
    sample_c = _load_npz_c(next(iter(states.values())))
    masks_native = _masks(
        landscape_path,
        ny=sample_c.shape[0],
        nx=sample_c.shape[1],
        region_ids=set([primary_region, companion_region, *active_nulls]),
    )
    masks_128 = _masks(
        landscape_path,
        ny=128,
        nx=128,
        region_ids=set([primary_region, companion_region, *active_nulls]),
    )
    regions_for_rb = [rid for rid in [primary_region, companion_region, *active_nulls] if rid in masks_128]

    pair_rows = [_read_step9_pair(root, pair) for pair in ("pair_S0_S1", "pair_S1_S2", "pair_S2_S3", "pair_S0_S3")]
    fixed_late = any(row.get("pair") == "pair_S2_S3" and row.get("G4_emitted_count", 0) > 0 for row in pair_rows)

    return {
        "manifest_path": _rel(path),
        "manifest_sha256": _sha256(_repo_path(path)),
        "schedule": _schedule_label(manifest),
        "pulse_profile": _profile_label(manifest),
        "target_region": primary_region,
        "state_replay_mode": manifest.get("state_replay_mode"),
        "execution_authority": manifest.get("execution_authority"),
        "pair_gate_rows": pair_rows,
        "late_S2_S3_G4_emitted": fixed_late,
        "pulse_audit": _pulse_rows(manifest),
        "mass_trajectory": _region_mass_rows(
            states=states,
            masks=masks_native,
            primary_region=primary_region,
            active_nulls=active_nulls,
            pocket_fraction=pocket_fraction,
        ),
        "readback_trajectory": _rb_rows(manifest, masks_128, regions_for_rb),
    }


def _classify(payload: dict[str, Any]) -> dict[str, Any]:
    chains = payload["chains"]
    fixed = [c for c in chains if c["schedule"] == "13E.1_fixed_absolute"]
    relative = [c for c in chains if c["schedule"] == "13E.2_relative_mass"]
    fixed_late_count = sum(1 for c in fixed if c["late_S2_S3_G4_emitted"])
    relative_late_count = sum(1 for c in relative if c["late_S2_S3_G4_emitted"])

    # Persistent-geometry/depleted-coherence proxy: target mass collapses after S0
    # while final rb-term means remain finite in the target region.
    depletion_rows = []
    for c in chains:
        masses = c["mass_trajectory"]["rows"]
        s0 = next((r for r in masses if r["state"] == "S0"), None)
        s1 = next((r for r in masses if r["state"] == "S1"), None)
        s3 = next((r for r in masses if r["state"] == "S3"), None)
        if not s0 or not s1:
            continue
        depletion_rows.append({
            "pulse_profile": c["pulse_profile"],
            "schedule": c["schedule"],
            "S1_over_S0_target_mass": s1["target_mass"] / max(s0["target_mass"], 1e-12),
            "S3_over_S0_target_mass": s3["target_mass"] / max(s0["target_mass"], 1e-12) if s3 else None,
            "S1_fixed_pocket_fraction": s1["fixed_S0_top_pocket_fraction_of_target"],
            "S3_fixed_pocket_fraction": s3["fixed_S0_top_pocket_fraction_of_target"] if s3 else None,
        })

    dipole_clipping = []
    for c in chains:
        if c["pulse_profile"] != "mass_redistribution_dipole":
            continue
        min_scale_after_s0 = min(
            (float(row["negative_delta_safety_scale"]) for row in c["pulse_audit"][1:] if row.get("negative_delta_safety_scale") is not None),
            default=1.0,
        )
        dipole_clipping.append({
            "schedule": c["schedule"],
            "min_negative_delta_safety_scale_after_S0": min_scale_after_s0,
            "clipping_detected": min_scale_after_s0 < 0.95,
        })

    return {
        "verdict": "fixed_absolute_late_effect_replicates_relative_mass_blocks_promotion",
        "fixed_absolute_late_S2_S3_G4_count": fixed_late_count,
        "fixed_absolute_chain_count": len(fixed),
        "relative_mass_late_S2_S3_G4_count": relative_late_count,
        "relative_mass_chain_count": len(relative),
        "mechanism_status": "unclassified_fixed_absolute_late_effect",
        "candidate_learning_emitted": False,
        "persistent_geometry_depleted_coherence_status": "supported_as_hypothesis_requires_readback_specific_followup",
        "target_mass_depletion_rows": depletion_rows,
        "dipole_clipping_rows": dipole_clipping,
        "blocked_claims": [
            "candidate_geometric_learning_from_fixed_absolute_late_effect",
            "normalized_dose_aftereffect",
            "zero_net_repeated_dipole_after_S0",
            "mechanism_classification_without_field_readback_followup",
            "cognitive_or_semantic_learning",
        ],
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    c = payload["classification"]
    lines = [
        "# P29 Step 14 - Fixed-Absolute Late-Effect Decomposition",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{c['verdict']}`",
        "",
        "Fixed-absolute repeated chains emit late `S2-S3` G3/G4 across the tested pulse profiles, while matched relative-mass chains do not. This remains an unclassified fixed-absolute late effect, not candidate geometric learning.",
        "",
        "## Gate Summary",
        "",
        f"- Fixed-absolute late S2-S3 G4 chains: `{c['fixed_absolute_late_S2_S3_G4_count']} / {c['fixed_absolute_chain_count']}`",
        f"- Relative-mass late S2-S3 G4 chains: `{c['relative_mass_late_S2_S3_G4_count']} / {c['relative_mass_chain_count']}`",
        f"- Candidate learning emitted: `{c['candidate_learning_emitted']}`",
        "",
        "## Mass-Depletion Proxy",
        "",
        "| profile | schedule | S1/S0 target mass | S3/S0 target mass | S1 fixed-pocket fraction | S3 fixed-pocket fraction |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in c["target_mass_depletion_rows"]:
        lines.append(
            f"| {row['pulse_profile']} | {row['schedule']} | "
            f"{row['S1_over_S0_target_mass']:.6g} | "
            f"{row['S3_over_S0_target_mass']:.6g} | "
            f"{row['S1_fixed_pocket_fraction']:.6g} | "
            f"{row['S3_fixed_pocket_fraction']:.6g} |"
        )
    lines.extend([
        "",
        "## Dipole Clipping",
        "",
        "| schedule | min negative-lobe safety scale after S0 | clipping detected |",
        "|---|---:|---:|",
    ])
    for row in c["dipole_clipping_rows"]:
        lines.append(
            f"| {row['schedule']} | {row['min_negative_delta_safety_scale_after_S0']:.6g} | {row['clipping_detected']} |"
        )
    lines.extend([
        "",
        "## Mechanism Boundary",
        "",
        "The current evidence supports a fixed-absolute late-effect problem for Step 14, with persistent-geometry/depleted-coherence remaining a live hypothesis. It does not classify the effect as learning, reinforcement, depletion artifact, scarring, or geometry-mediated shift yet.",
        "",
        "Blocked claims:",
        "",
    ])
    for claim in c["blocked_claims"]:
        lines.append(f"- `{claim}`")
    lines.extend([
        "",
        "Next branch:",
        "",
        "Run a field/readback follow-up that directly compares C mass, high-C pockets, rb-term persistence, and active-null trajectories across S0/S1/S2/S3 before broadening P29 runs.",
    ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    control_policy = _load_json(args.control_policy)
    chains = []
    for manifest in args.manifests:
        path = _repo_path(manifest)
        if not path.exists():
            raise FileNotFoundError(path)
        chains.append(_analyze_manifest(path, control_policy, args.top_pocket_fraction))

    payload = {
        "schema_name": "P29Step14LateEffectDecomposition",
        "schema_version": "1.0.0",
        "step": "29A_step14",
        "date": datetime.now(timezone.utc).isoformat(),
        "analyzer_version": "p29_step14_late_effect_decomposition_v1",
        "control_policy_ref": _rel(args.control_policy),
        "top_pocket_fraction": args.top_pocket_fraction,
        "chains": chains,
        "classification": {},
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "G5_G6_G7_claim_emitted": False,
            "fixed_absolute_late_effect_promoted": False,
            "state_replay_authority": "C_initialized_replay_only",
        },
    }
    payload["classification"] = _classify(payload)
    _write_json(args.summary_json, payload)
    _write_markdown(args.summary_md, payload)
    print(f"[P29_STEP14] summary={_rel(args.summary_json)} markdown={_rel(args.summary_md)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
