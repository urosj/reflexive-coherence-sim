#!/usr/bin/env python3
"""P30 Step 60F: theory/code concentration synthesis."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60f-theory-code-concentration-synthesis-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60f_theory_code_concentration_synthesis_summary_v1.json"

THEORY_SOURCES = [
    ROOT / "papers/2025-11-RC-IdentityChoiceAbundance.md",
    ROOT / "papers/2025-11-ReflexiveCoherence.md",
    ROOT / "papers/2025-11-Coherence.md",
    ROOT / "papers/2025-11-FractalReflexiveCoherence.md",
]
CODE_SOURCES = [
    ROOT / "simulations/active/simulation-v22-cuda.py",
    ROOT / "simulations/active/simulation-v23-cuda.py",
]
SOURCE_60B = (
    ROOT
    / "outputs/p30/step60b-concentration-ghost-fingerprint-audit-v1"
    / "p30_step60b_concentration_ghost_fingerprint_audit_summary.json"
)
SOURCE_60E = (
    ROOT
    / "outputs/p30/step60e-long-gaussian-relaxation-turning-point-v1"
    / "p30_step60e_long_gaussian_relaxation_turning_point_summary.json"
)


INTRO = """\
Step 60F answers the question raised after the long Gaussian/blob validation:
does the theory and implementation imply that spread-area coherence/mass is
concentration-prone?

The synthesis is analysis-only. It does not try to promote a basin, identity,
or durable object. It asks whether the Step 60E result should be treated as an
accident of one run family or as the expected behavior of the RC PDE
implementation under the current v22/v23 substrate.

The answer is source-mode aware but direct: broad smooth support is not, by
itself, a durable RC object. The papers predict that non-uniform coherence
redistributes through C-weighted flux, gradient/curvature feedback, and
self-reinforcing attractor wells. The code implements that expectation through
C-weighted transport, metric feedback from C/gradC/J, nonnegative projection
back through existing C support, and separate metric/readback traces that can
outlive the concentrated C peak as a body or ghost.
"""


THEORY_ANCHORS = [
    ("rc_flux_definition", "J_C = C"),
    ("rc_tensor_definition", "K_{\\mu\\nu}"),
    ("rc_continuity", "\\partial_t C"),
    ("gradient_amplification", "Whenever the field exhibits any non-zero gradient"),
    ("self_reinforcing_attractor", "An attractor is therefore **self-reinforcing**"),
    ("uniformity_not_attractor", "uniformity cannot be an attractor"),
    ("one_field_not_fractal_reproduction", "one-field"),
    ("non_uniform_branching", "Non-uniformity follows"),
    ("coherence_toy_seed_accumulation", "coherence flows **toward the maximum"),
]

CODE_ANCHORS = [
    ("potential", "def Vprime_base"),
    ("chemical_potential", "def delta_P_over_delta_C"),
    ("chemical_potential_phi", "phi = -kappa_grad * laplace_B + dV"),
    ("flux", "def compute_flux"),
    ("c_weighted_flux", "Jx = C *"),
    ("metric_update", "def update_metric_from_K"),
    ("c_grad_flux_metric_feedback", "K_xx = lam_pot*C*g_xx"),
    ("mass_projection", "def project_to_invariant"),
    ("c_weighted_projection", "weight = torch.where(C > 0.0"),
    ("rk2_clamp_projection_loop", "def rk2_step"),
    ("adaptive_domain", "def step_domain"),
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthesize theory, code, and Step 60 evidence for concentration pressure.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-60b", type=Path, default=SOURCE_60B)
    parser.add_argument("--source-60e", type=Path, default=SOURCE_60E)
    parser.add_argument("--artifact-stem", default="p30_step60f_theory_code_concentration_synthesis")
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


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _find_anchors(paths: list[Path], anchors: list[tuple[str, str]]) -> dict[str, list[dict[str, Any]]]:
    found: dict[str, list[dict[str, Any]]] = {name: [] for name, _pattern in anchors}
    for path in paths:
        lines = path.read_text(encoding="utf-8").splitlines()
        for name, pattern in anchors:
            for idx, line in enumerate(lines, start=1):
                if pattern in line:
                    found[name].append(
                        {
                            "source": _rel(path),
                            "line": idx,
                            "pattern": pattern,
                            "context": line.strip()[:240],
                        }
                    )
                    break
    return found


def _anchor_count(anchor_map: dict[str, list[dict[str, Any]]]) -> int:
    return sum(1 for hits in anchor_map.values() if hits)


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _markdown_report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 60F - Theory/Code Concentration Synthesis",
        "",
        INTRO.rstrip(),
        "",
        "## Verdict",
        "",
        f"`{summary['verdict']}`",
        "",
        "## Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Synthesis",
        "",
        post["central_synthesis"],
        "",
        "## Why Broad Mass Is Not a Durable Object",
        "",
    ]
    for item in post["mechanistic_chain"]:
        lines.extend([f"- `{item['id']}`: {item['statement']}"])
    lines.extend(
        [
            "",
            "## Evidence Join",
            "",
            f"- Step 60B class: `{post['evidence_join']['step60b_class']}`",
            f"- Step 60E class: `{post['evidence_join']['step60e_class']}`",
            f"- Controlled Gaussian first-sample concentration rows: {post['evidence_join']['step60e_controlled_gaussian_first_sample_concentration_rows']}",
            f"- Legacy blob delayed turning-point rows: {post['evidence_join']['step60e_legacy_blob_delayed_turning_rows']}",
            "",
            "## Claim Boundary",
            "",
        ]
    )
    for item in post["not_claimed"]:
        lines.append(f"- {item}")
    lines.extend(
        [
            "",
            "## Next Diagnostic",
            "",
            f"`{post['next_step']['step_id']}` - {post['next_step']['title']}",
            "",
            post["next_step"]["purpose"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    theory_sources = [p for p in THEORY_SOURCES if p.exists()]
    code_sources = [p for p in CODE_SOURCES if p.exists()]
    theory_anchor_lines = _find_anchors(theory_sources, THEORY_ANCHORS)
    code_anchor_lines = _find_anchors(code_sources, CODE_ANCHORS)

    s60b = _load_json(args.source_60b)
    s60e = _load_json(args.source_60e)
    p60b = _post(s60b)
    p60e = _post(s60e)
    group_summary = p60e.get("group_summary") or {}
    controlled_first_sample_rows = 0
    for key, group in group_summary.items():
        if key.startswith("controlled_"):
            controlled_first_sample_rows += int(
                (group.get("class_counts") or {}).get("already_concentrated_at_first_observed_sample", 0)
            )
    legacy_delayed_rows = int(
        ((group_summary.get("legacy_blob_config") or {}).get("class_counts") or {}).get(
            "delayed_concentration_turning_point_observed", 0
        )
    )

    mechanistic_chain = [
        {
            "id": "TC1_conservation_implies_redistribution_not_disappearance",
            "statement": (
                "The theory conserves total coherence, so a broad field does not simply dissipate away. "
                "Local decreases must be balanced by increases elsewhere, making concentration a natural "
                "redistribution mode when gradients exist."
            ),
            "theory_basis": ["rc_continuity", "uniformity_not_attractor"],
            "code_basis": ["mass_projection", "c_weighted_projection"],
        },
        {
            "id": "TC2_c_weighted_flux_gives_peaks_transport_authority",
            "statement": (
                "Flux is C-weighted in theory and implementation. Once a region becomes higher-C, it has more "
                "transport authority than the broad low-amplitude body, so support can feed the peak rather than "
                "remain evenly distributed."
            ),
            "theory_basis": ["rc_flux_definition", "gradient_amplification"],
            "code_basis": ["flux", "c_weighted_flux"],
        },
        {
            "id": "TC3_gradient_and_flux_write_geometry",
            "statement": (
                "C, gradC, and J enter the coherence tensor/metric feedback. This makes interfaces and flux paths "
                "geometry-producing surfaces, not passive byproducts."
            ),
            "theory_basis": ["rc_tensor_definition", "self_reinforcing_attractor"],
            "code_basis": ["metric_update", "c_grad_flux_metric_feedback"],
        },
        {
            "id": "TC4_metric_readback_can_outlive_c_body",
            "statement": (
                "Because metric/readback support is updated as a separate geometry field, the simulator can leave a "
                "broad footprint after C authority has concentrated. This is the peak/body/ghost split seen in "
                "Step 60B and 60E."
            ),
            "theory_basis": ["rc_tensor_definition"],
            "code_basis": ["metric_update"],
        },
        {
            "id": "TC5_uniform_spread_mass_is_not_a_native_stability_condition",
            "statement": (
                "The theory explicitly rejects uniform flattening as a stable attractor, and the code has no "
                "special preservation rule for smooth Gaussian support. A durable object must therefore be an "
                "active transport-coupled relation, not a wide initialized mass shape."
            ),
            "theory_basis": ["uniformity_not_attractor", "coherence_toy_seed_accumulation"],
            "code_basis": ["rk2_clamp_projection_loop", "adaptive_domain"],
        },
        {
            "id": "TC6_one_field_rc_does_not_guarantee_recurrent_multiplication",
            "statement": (
                "The theory permits differentiation and branching pressure, but one-field RC does not by itself "
                "guarantee reusable identity multiplication. Recurrent durability needs additional active support "
                "conditions, not only concentration."
            ),
            "theory_basis": ["one_field_not_fractal_reproduction", "non_uniform_branching"],
            "code_basis": ["adaptive_domain", "metric_update"],
        },
    ]

    overall_class = "spread_coherence_concentration_is_theory_code_consistent_fixed_substrate_projection"
    verdict = "step60f_theory_code_concentration_synthesis_completed_non_promoting"
    checks = {
        "analysis_only": True,
        "theory_sources_found": len(theory_sources) == len(THEORY_SOURCES),
        "code_sources_found": len(code_sources) == len(CODE_SOURCES),
        "theory_anchors_sufficient": _anchor_count(theory_anchor_lines) >= 7,
        "code_anchors_sufficient": _anchor_count(code_anchor_lines) >= 9,
        "source_60b_loaded": p60b.get("overall_class")
        == "accessible_field_dumps_support_concentration_body_ghost_fingerprint",
        "source_60e_loaded": p60e.get("overall_class")
        == "long_step47_envelope_gaussian_relaxation_shows_delayed_concentration_turning_point",
        "claim_boundary_recorded": True,
    }
    summary = {
        "schema_name": "P30Step60FTheoryCodeConcentrationSynthesisSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_theory_code_concentration_synthesis",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "central_synthesis": (
                "Spread-area coherence/mass is expected to be concentration-prone in the current RC PDE "
                "implementation. The theory predicts conserved coherence redistribution, gradient amplification, "
                "and self-reinforcing attractor wells; v22/v23 implement C-weighted flux, C/gradC/J metric feedback, "
                "and C-proportional mass projection. Step 60E then shows that smooth Gaussian support under the "
                "Step 47 E4 envelope either begins the observed window already concentration-prone or reaches a "
                "delayed concentration turning point, while Step 60B shows broad metric ghost support around "
                "concentrated C peaks in accessible P30 dumps."
            ),
            "mechanistic_chain": mechanistic_chain,
            "theory_anchor_lines": theory_anchor_lines,
            "code_anchor_lines": code_anchor_lines,
            "evidence_join": {
                "step60b_class": p60b.get("overall_class"),
                "step60b_concentration_fraction": p60b.get("concentration_fraction"),
                "step60b_ghost_fraction": p60b.get("ghost_fraction"),
                "step60e_class": p60e.get("overall_class"),
                "step60e_class_counts": p60e.get("class_counts"),
                "step60e_controlled_gaussian_first_sample_concentration_rows": controlled_first_sample_rows,
                "step60e_legacy_blob_delayed_turning_rows": legacy_delayed_rows,
            },
            "durability_implication": (
                "A durable/replicable pattern over bifurcations should not be sought as spread mass that resists "
                "concentration. It should be sought as a regime relation that keeps the body C-active, "
                "transport-authoritative, source/phase-coupled, and able to regenerate support after concentration "
                "pressure or domain/event bifurcation."
            ),
            "diagnostic_translation": {
                "wrong_object": "broad_area_mass_or_shape_as_durability",
                "candidate_object": "active_body_coupled_transport_relation_with_turning_point_margin",
                "necessary_distinction": "active_body_vs_metric_readback_ghost",
                "replicability_requirement": (
                    "The relation must have margin against concentration turning points and hardware/event "
                    "bifurcation sensitivity, not merely pass at one selected endpoint."
                ),
            },
            "not_claimed": [
                "formal proof of RC theory",
                "semantic basin identity",
                "native naturalization",
                "abundance",
                "recurrent polarity generation",
                "universal rapid Gaussian collapse",
                "that concentration alone is a desirable endpoint",
            ],
            "next_step": {
                "step_id": "60G",
                "title": "Active Body Coupling and Turning-Point Margin Diagnostic",
                "mode": "analysis_first",
                "purpose": (
                    "Measure whether broad body support remains C-active and flux/phase-coupled before and after "
                    "the concentration turning point, or whether it becomes passive metric/readback ghost around "
                    "a peak."
                ),
            },
        },
        "checks": checks,
        "check_pass_count": sum(1 for v in checks.values() if v is True),
        "check_total_count": len(checks),
        "diagnostics": {
            "theory_anchor_count": _anchor_count(theory_anchor_lines),
            "code_anchor_count": _anchor_count(code_anchor_lines),
        },
        "source_artifacts": {
            "theory_sources": [_rel(p) for p in theory_sources],
            "code_sources": [_rel(p) for p in code_sources],
            "source_60b": _rel(args.source_60b),
            "source_60e": _rel(args.source_60e),
        },
    }

    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_text(out_root / f"{args.artifact_stem}_report.md", _markdown_report(summary))
    _write_json(_repo(args.summary_config), summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
