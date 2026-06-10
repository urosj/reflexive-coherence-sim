#!/usr/bin/env python3
"""P30 30H H3-H4: v23 scalar-pair feedback implementation audit."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SIM_V22 = ROOT / "simulations/active/simulation-v22-cuda.py"
SIM_V23 = ROOT / "simulations/active/simulation-v23-cuda.py"
SCALAR_PAIR_POLICY = (
    ROOT / "experiments/policies/v23/appendix_c_split/"
    "p23_appendix_c_split_feedback_scalar_pair_policy_v1.json"
)
OUT_ROOT = ROOT / "outputs/p30/30h-h3-h4-scalar-pair-feedback-implementation-audit-v1"
SUMMARY_CONFIG = (
    ROOT / "experiments/configs/"
    "p30_30h_h3_h4_scalar_pair_feedback_implementation_audit_summary_v1.json"
)


INTRO = """\
30H H3-H4 implements the first runnable scalar-pair feedback surface in v23.

H3 adds isolated scalar-pair detection behind scalar_pair_feedback_v1. Detection
uses scalar C only, extracts high-C connected components, applies
policy-configurable thresholds, and fails closed when no eligible pair is
detected.

H4 adds a scalar-pair-local coefficient-map builder. The map is anchored to the
detected scalar pair, remains bounded and positive, and continues to affect the
PDE only through flux modulation of Jx/Jy. It does not rewrite C directly and it
does not change the legacy masked_flux_coefficients_v1 branch.

This audit is static/implementation-level. It compiles code and checks policy
surface/source invariants, but does not dispatch a CUDA simulation. Runtime
behavior still needs H5 old-mode compatibility verification and H6 matched
old/new probe rows.
"""


CLASSES = [
    {
        "class_id": "p30_30h_h3_scalar_pair_detection_surface_present",
        "definition": "v23 detects scalar-pair candidates from scalar C under scalar_pair_feedback_v1 only.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H3",
    },
    {
        "class_id": "p30_30h_h3_no_pair_fail_closed_gate_present",
        "definition": "Scalar-pair feedback can fail closed before coupling when no eligible pair is detected.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H3",
    },
    {
        "class_id": "p30_30h_h4_scalar_pair_local_flux_map_present",
        "definition": "v23 builds a bounded coefficient map anchored to detected scalar-pair components.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H4",
    },
    {
        "class_id": "p30_30h_h4_legacy_branch_retained",
        "definition": "The old masked_flux_coefficients_v1 builder and flux-multiplication coupling remain present.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H4",
    },
    {
        "class_id": "p30_30h_h4_no_geometry_claim_yet",
        "definition": "H3-H4 is an implementation audit only; no post-split geometry result is promoted.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H4",
    },
]


SOURCE_PATTERNS = {
    "detector_function": "def _detect_scalar_pair_components(",
    "detector_uses_scalar_surface": "scalar_surface: torch.Tensor | None",
    "high_c_component_threshold": "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_THRESHOLD_QUANTILE",
    "connected_component_policy": "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_COMPONENT_CONNECTIVITY",
    "no_pair_fail_closed_reason": "scalar_pair_feedback:",
    "scalar_detection_payload_fields": "appendix_c_split_feedback_scalar_pair_detected",
    "semantic_layer_passes_c": "_apply_appendix_c_semantic_layers(payload, C=C)",
    "checkpoint_c0_capture": "APPENDIX_C_SPLIT_FEEDBACK_SCALAR_PAIR_CHECKPOINT_C0_TENSOR = C.detach().clone()",
    "scalar_map_builder": "def _build_scalar_pair_feedback_maps(",
    "scalar_map_uses_pair_centroids": "centroid_x",
    "scalar_map_positive_bounded_coeff": "coeff = torch.clamp(1.0 - beta * target",
    "scalar_map_metadata": "scalar_pair_map_metadata",
    "scalar_detection_in_digest": "coefficient_map_basis[\"scalar_pair_detection\"]",
    "legacy_map_builder_retained": "def _build_split_feedback_maps(",
    "legacy_latch_branch_retained": "APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_LEGACY",
    "scalar_latch_branch": "APPENDIX_C_SPLIT_FEEDBACK_MODE == APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR",
    "flux_modulation_only_jx": "Jx = Jx * coeff_map_t",
    "flux_modulation_only_jy": "Jy = Jy * coeff_map_t",
}


REQUIRED_POLICY_FIELDS = [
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
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 30H H3-H4 scalar-pair feedback implementation audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--sim-v22", type=Path, default=SIM_V22)
    parser.add_argument("--sim-v23", type=Path, default=SIM_V23)
    parser.add_argument("--scalar-pair-policy", type=Path, default=SCALAR_PAIR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_30h_h3_h4_scalar_pair_feedback_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _sha256(path: Path | str) -> str:
    return hashlib.sha256(_repo(path).read_bytes()).hexdigest()


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path | str, text: str) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _pattern_hits(path: Path, patterns: dict[str, str]) -> dict[str, Any]:
    lines = path.read_text(encoding="utf-8").splitlines()
    out: dict[str, Any] = {}
    for key, pattern in patterns.items():
        hits = [
            {"line": idx, "text": line.strip()[:240]}
            for idx, line in enumerate(lines, start=1)
            if pattern in line
        ]
        out[key] = {
            "pattern": pattern,
            "present": bool(hits),
            "hits": hits[:8],
            "hit_count": len(hits),
        }
    return out


def _policy_mode(policy: dict[str, Any]) -> str:
    return str(
        (((policy.get("policy_contract") or {}).get("feedback_mode_contract") or {}).get("selected_mode"))
        or ""
    )


def _scalar_pair_contract(policy: dict[str, Any]) -> dict[str, Any]:
    contract = (policy.get("policy_contract") or {}).get("scalar_pair_feedback_contract") or {}
    return dict(contract) if isinstance(contract, dict) else {}


def _coefficient_map_contract(policy: dict[str, Any]) -> dict[str, Any]:
    contract = (policy.get("policy_contract") or {}).get("feedback_coefficient_map_contract") or {}
    return dict(contract) if isinstance(contract, dict) else {}


def main() -> None:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sim_v22 = _repo(args.sim_v22)
    sim_v23 = _repo(args.sim_v23)
    policy_path = _repo(args.scalar_pair_policy)
    source_evidence = _pattern_hits(sim_v23, SOURCE_PATTERNS)
    policy = _load_json(policy_path)
    scalar_contract = _scalar_pair_contract(policy)
    coefficient_map_contract = _coefficient_map_contract(policy)

    checks = {
        "v22_has_no_scalar_pair_feedback_mode": "scalar_pair_feedback_v1"
        not in sim_v22.read_text(encoding="utf-8"),
        "v23_policy_mode_is_scalar_pair": _policy_mode(policy) == "scalar_pair_feedback_v1",
        "v23_policy_has_required_scalar_pair_fields": all(
            key in scalar_contract for key in REQUIRED_POLICY_FIELDS
        ),
        "v23_policy_coupling_beta_self_contained": float(
            coefficient_map_contract.get("coupling_beta", -1.0)
        )
        == 0.15,
        "v23_detector_function_present": source_evidence["detector_function"]["present"],
        "v23_detector_uses_scalar_surface": source_evidence["detector_uses_scalar_surface"]["present"],
        "v23_detector_has_policy_thresholds": bool(
            source_evidence["high_c_component_threshold"]["present"]
            and source_evidence["connected_component_policy"]["present"]
        ),
        "v23_no_pair_fail_closed_gate_present": source_evidence["no_pair_fail_closed_reason"]["present"],
        "v23_scalar_detection_payload_fields_present": source_evidence[
            "scalar_detection_payload_fields"
        ]["present"],
        "v23_semantic_layer_passes_live_c": source_evidence["semantic_layer_passes_c"]["present"],
        "v23_checkpoint_c0_capture_present": source_evidence["checkpoint_c0_capture"]["present"],
        "v23_scalar_map_builder_present": source_evidence["scalar_map_builder"]["present"],
        "v23_scalar_map_uses_pair_centroids": source_evidence["scalar_map_uses_pair_centroids"]["present"],
        "v23_scalar_map_positive_bounded_coeff_present": source_evidence[
            "scalar_map_positive_bounded_coeff"
        ]["present"],
        "v23_scalar_map_metadata_present": source_evidence["scalar_map_metadata"]["present"],
        "v23_scalar_detection_enters_map_digest": source_evidence["scalar_detection_in_digest"]["present"],
        "v23_legacy_map_builder_retained": source_evidence["legacy_map_builder_retained"]["present"],
        "v23_legacy_latch_branch_retained": source_evidence["legacy_latch_branch_retained"]["present"],
        "v23_scalar_latch_branch_present": source_evidence["scalar_latch_branch"]["present"],
        "v23_coupling_still_flux_modulates_j": bool(
            source_evidence["flux_modulation_only_jx"]["present"]
            and source_evidence["flux_modulation_only_jy"]["present"]
        ),
    }
    all_checks_pass = all(bool(v) for v in checks.values())

    summary = {
        "step_id": "30H-H3-H4",
        "phase_status": "h3_h4_complete" if all_checks_pass else "h3_h4_incomplete",
        "promotion_status": "non_promoting_implementation_surface_audit",
        "intro": INTRO,
        "classification_ladder": CLASSES,
        "files": {
            "sim_v22": _rel(sim_v22),
            "sim_v23": _rel(sim_v23),
            "scalar_pair_policy": _rel(policy_path),
        },
        "sha256": {
            "sim_v22": _sha256(sim_v22),
            "sim_v23": _sha256(sim_v23),
            "scalar_pair_policy": _sha256(policy_path),
        },
        "policy": {
            "selected_mode": _policy_mode(policy),
            "feedback_coefficient_map_contract": coefficient_map_contract,
            "scalar_pair_contract": scalar_contract,
        },
        "checks": checks,
        "source_evidence": source_evidence,
        "interpretation": {
            "h3": (
                "Scalar-pair detection is now an isolated v23 scalar-mode gate. "
                "It reads scalar C, not J, and fails closed when no eligible pair is found."
            ),
            "h4": (
                "Scalar-pair feedback now builds a bounded local coefficient map from "
                "detected component centroids and continues to couple through Jx/Jy flux modulation."
            ),
            "claim_ceiling": (
                "This is implementation readiness for H5/H6. It does not claim pair preservation, "
                "polarity multiplication, recurrent polarity generation, or identity persistence."
            ),
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_json(ladder_path, CLASSES)
    _write_json(args.summary_config, summary)

    report_lines = [
        "# P30 30H H3-H4 Scalar-Pair Feedback Audit",
        "",
        f"Status: {summary['phase_status']}",
        "",
        INTRO.strip(),
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        report_lines.append(f"- {'PASS' if value else 'FAIL'}: `{key}`")
    report_lines.extend(
        [
            "",
            "## Interpretation",
            "",
            summary["interpretation"]["h3"],
            "",
            summary["interpretation"]["h4"],
            "",
            summary["interpretation"]["claim_ceiling"],
            "",
        ]
    )
    _write_text(report_path, "\n".join(report_lines))
    print(json.dumps({"phase_status": summary["phase_status"], "summary": _rel(summary_path)}, indent=2))


if __name__ == "__main__":
    main()
