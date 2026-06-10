#!/usr/bin/env python3
"""P30 Step 60A: simulation mechanism code review."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60a-simulation-mechanism-code-review-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60a_simulation_mechanism_code_review_summary_v1.json"
V22 = ROOT / "simulations/active/simulation-v22-cuda.py"
V23 = ROOT / "simulations/active/simulation-v23-cuda.py"


INTRO = """\
Step 60A pauses the Step 59 route search and reviews the simulator mechanism
itself.

The working hypothesis is that many P30 outcomes are not failures to find a
better geometry, but symptoms of the v22/v23 RC implementation: coherence can
concentrate into small moving pockets while broader support, metric, gradient,
or readback structure remains as a body/ghost. Step 60A asks what the code says
we should expect before launching another search.
"""


ANCHORS = [
    ("potential", "def Vprime_base"),
    ("spark_identity_potential_tilt", "def Vprime_with_sparks_and_identity"),
    ("spark_detector", "def compute_intrinsic_spark_fields"),
    ("chemical_potential", "def delta_P_over_delta_C"),
    ("flux", "def compute_flux"),
    ("divergence", "def covariant_divergence"),
    ("metric_update", "def update_metric_from_K"),
    ("rhs", "def rhs_C"),
    ("projection", "def project_to_invariant"),
    ("rk2", "def rk2_step"),
    ("domain", "def step_domain"),
    ("closure", "def step_closure"),
    ("simulation_update", "def update(frame)"),
    ("gaussian_blob_init", "def gaussian_blob"),
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Record P30 Step 60A simulator mechanism review.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--v22", type=Path, default=V22)
    parser.add_argument("--v23", type=Path, default=V23)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60a_simulation_mechanism_code_review")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def _find_anchor_lines(lines: list[str]) -> dict[str, int | None]:
    found: dict[str, int | None] = {}
    for name, pattern in ANCHORS:
        line_no = None
        for idx, line in enumerate(lines, start=1):
            if pattern in line:
                line_no = idx
                break
        found[name] = line_no
    return found


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    v22 = _repo(args.v22)
    v23 = _repo(args.v23)
    v22_lines = _read_lines(v22)
    v23_lines = _read_lines(v23)
    v22_anchors = _find_anchor_lines(v22_lines)
    v23_anchors = _find_anchor_lines(v23_lines)
    mechanisms = [
        {
            "id": "M1_mass_projected_nonnegative_transport",
            "code_basis": [
                "rk2_step clamps C_tilde and C_new to C_min before projection",
                "project_to_invariant restores target mass after core update and after metric update",
                "projection weight is proportional to existing C with only a tiny floor",
            ],
            "expectation": (
                "If transport or clipping drains a broad low-amplitude body, the mass restoration is not neutral. "
                "It preferentially reinforces places where C is already present, which can amplify concentration "
                "instead of rebuilding empty support."
            ),
        },
        {
            "id": "M2_degenerate_C_weighted_flux",
            "code_basis": [
                "compute_flux sets Jx = C * metric-weighted velocity",
                "rhs_C evolves C through covariant_divergence(J)",
            ],
            "expectation": (
                "Transport authority scales with C. High-C pockets move material with more authority than low-C "
                "support regions, while near-empty regions are weak participants. This is compatible with peak "
                "formation and body depletion."
            ),
        },
        {
            "id": "M3_curvature_and_potential_drive",
            "code_basis": [
                "phi = -kappa_grad * metric_laplacian(C) + lam_pot * (C - C*C)",
                "velocity is -mobility * grad(phi)",
                "spark and identity terms lower the potential locally",
            ],
            "expectation": (
                "The core is not simple diffusion. It is a potential-gradient transport system. Curvature, "
                "interfaces, sparks, and identity fields can create local attractive/repulsive routing surfaces."
            ),
        },
        {
            "id": "M4_geometry_memory_and_readback_body",
            "code_basis": [
                "metric update K includes lam*C*g, xi*gradC outer products, identity-weighted gradC, and zeta*J outer products",
                "g is blended toward the K-derived metric with metric_blend, then regularized",
                "readback and gradient tensor fields are emitted separately from C",
            ],
            "expectation": (
                "Metric/readback structure can remain broader than the current peak. The simulator can therefore "
                "produce a sharp C carrier peak plus a wider geometry/readback body or ghost footprint."
            ),
        },
        {
            "id": "M5_adaptive_domain_remap_changes_event_ecology",
            "code_basis": [
                "adaptive domain pressure depends on structured_density and grad_rms",
                "domain remaps C, metric, and identity fields and then reprojects mass",
                "cadence is controlled by domain_adapt_interval",
            ],
            "expectation": (
                "Changing domain adaptation cadence is not just numerical convenience. It changes the event ecology "
                "for sparks, splits, and identity-related surfaces."
            ),
        },
        {
            "id": "M6_split_telemetry_vs_core_consequence",
            "code_basis": [
                "Appendix-C split prepare/execution telemetry is policy-gated",
                "PDE consequence only occurs through explicit feedback/coupling layers that modify flux coefficients",
            ],
            "expectation": (
                "A split event is not a native substrate change unless a coupling layer reaches the core. This "
                "matches the Step 48 result and keeps split telemetry separate from geometry consequence."
            ),
        },
        {
            "id": "M7_smooth_blob_preservation_not_guaranteed_validation_required",
            "code_basis": [
                "legacy blob initialization creates smooth Gaussian C support with gaussian_blob",
                "compiled-field initialization and blob initialization both enter the same rk2_step / clamp / projection loop",
                "there is no special preservation rule for smooth Gaussian support after initialization",
            ],
            "expectation": (
                "The code does not justify assuming that a smooth Gaussian blob remains a broad coherent object. "
                "However, rapid collapse into peak/body/ghost behavior is an empirical hypothesis, not established "
                "by the initializer alone, and must be validated against blob-init runs."
            ),
            "validation_boundary": (
                "This mechanism applies only when the simulator actually takes the legacy blob path. When an "
                "init-field, checkpoint, or compiled landscape is supplied, gaussian_blob is bypassed and cannot "
                "be used as evidence for the loaded landscape's early behavior."
            ),
        },
    ]
    review_class = "code_expects_concentration_body_ghost_ecology_unless_distributed_support_is_coformed"
    verdict = "step60a_simulation_mechanism_supports_concentration_body_ghost_hypothesis_non_promoting"
    checks = {
        "analysis_only": True,
        "v22_present": v22.exists(),
        "v23_present": v23.exists(),
        "v22_core_anchors_found": all(v22_anchors.values()),
        "v23_core_anchors_found": all(v23_anchors.values()),
        "mechanism_review_complete": len(mechanisms) == 7,
    }
    result = {
        "schema_name": "P30Step60ASimulationMechanismCodeReviewSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_simulation_mechanism_code_review",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": review_class,
            "mechanisms": mechanisms,
            "code_anchor_lines": {
                "v22": v22_anchors,
                "v23": v23_anchors,
            },
            "hypothesis_assessment": {
                "concentration_plus_ghost_is_code_plausible": True,
                "hypothesis_status": "code_supported_needs_field_fingerprint_audit",
                "smooth_gaussian_blob_collapse_status": "unvalidated_pending_blob_init_early_relaxation_audit",
                "important_correction": (
                    "The likely object is not only concentration. It is concentration under a mass-projected, "
                    "C-weighted transport system while metric/readback/gradient support has slower or separate "
                    "body dynamics."
                ),
            },
            "anti_concentration_implication": (
                "A counter-design should not merely add mass or widen a region. It should ask what geometry lets "
                "distributed support retain transport authority while endpoint mass and relation co-form in the "
                "same phase."
            ),
            "next_step": {
                "step_id": "60B",
                "title": "Concentration Body Ghost Fingerprint Audit",
                "mode": "analysis_only_existing_field_dumps",
                "purpose": (
                    "Measure whether accessible P30 field dumps show the predicted peak concentration plus "
                    "broader body/ghost footprint pattern."
                ),
            },
            "not_claimed": [
                "proof of RC theory",
                "naturalization",
                "abundance",
                "identity persistence",
                "new generator",
                "endpoint selector promotion",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "v22": _rel(v22),
            "v22_sha256": _sha256(v22),
            "v23": _rel(v23),
            "v23_sha256": _sha256(v23),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 60A - Simulation Mechanism Code Review",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                review_class,
                "",
                "## Mechanism Summary",
                "",
                "- Mass-projected nonnegative transport can reinforce existing C support.",
                "- Flux is C-weighted, so high-C pockets have more transport authority.",
                "- The core is potential-gradient transport, not simple diffusion.",
                "- Metric/readback/gradient fields can leave broader body or ghost footprints.",
                "- Adaptive domain cadence changes event ecology.",
                "- Split telemetry only becomes PDE consequence through explicit coupling.",
                "- Smooth Gaussian blob support has no preservation privilege once it enters the RC update loop, but any rapid-collapse claim requires blob-init validation.",
                "",
                f"Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; static code review.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": review_class,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "60B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
