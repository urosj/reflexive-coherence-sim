#!/usr/bin/env python3
"""P31 Step 6: General voxel simulator design review.

This is an analysis/design artifact. It does not run CUDA and does not promote
voxel evidence. It reviews whether simulation-voxel-v1 is sufficient for P31
claim-bearing comparisons, and defines the next implementation boundary.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step6-general-voxel-simulator-design-review-v1"


SUMMARY = {
    "schema_id": "p31_step6_general_voxel_simulator_design_review_v1",
    "step": 6,
    "title": "General Voxel Simulator Design Review",
    "status": "completed_analysis_only_design_review",
    "classification": "v1_transition_overlay_insufficient_for_claim_evidence_v2_active_leaf_quadtree_required",
    "review_question": "Is simulation-voxel-v1 sufficiently voxel-native for P31 evidence comparisons?",
    "answer": "No. v1 is correct as a transition prototype, but too fixed-grid-like for P31 Step 7 evidence.",
    "v1_strengths": [
        "Q_E is conserved as implementation mass.",
        "C is derived from Q_E / area.",
        "Face flux is explicit and antisymmetric on uniform faces.",
        "Metric lag ordering is explicit.",
        "Refinement triggers are computed from pre-refinement state.",
        "Refinement events conserve parent Q_E and serialize lineage.",
    ],
    "v1_limitations": [
        "The active transport grid remains uniform after refinement.",
        "Refined children are serialized records, not active transport leaves.",
        "compute_face_fluxes still uses global dx/dy and uniform array faces.",
        "derive_geometry still uses np.gradient over fixed Cartesian arrays.",
        "No unequal-size face-neighbor topology exists.",
        "No face graph exists as a serialized first-class state object.",
        "No child-level metric/readback or flux authority can emerge.",
        "Omega_h(t) is only an array mask, not a topology of active leaves/faces.",
    ],
    "decision": {
        "freeze_v1_scope": "simulation-voxel-v1.py remains the CPU/reference transition prototype.",
        "next_implementation": "simulation-voxel-v2.py",
        "next_substrate": "2D active-leaf quadtree finite-volume solver",
        "do_not_jump_to": [
            "3D voxel CUDA",
            "arbitrary unstructured cell complex",
            "P30 Step 60E matched evidence run",
        ],
        "reason": (
            "P31 needs child leaves to participate in transport before it can "
            "test whether concentration becomes active carrier refinement."
        ),
    },
    "v2_required_state_model": {
        "leaf_table": [
            "leaf_id",
            "parent_id",
            "level",
            "center_x",
            "center_y",
            "dx",
            "dy",
            "area",
            "q_e",
            "c",
            "metric_mobility",
            "metric_volume",
            "active/support state as derived classifier",
        ],
        "face_table": [
            "face_id",
            "left_leaf_id",
            "right_leaf_id or boundary",
            "normal_axis",
            "face_length",
            "center_distance",
            "boundary_type",
            "face_flux",
        ],
        "topology": [
            "parent-child lineage",
            "active leaf ids",
            "coarse-fine face segmentation",
            "boundary faces",
            "Omega_h connected components after each saved step",
        ],
    },
    "v2_required_update_order": [
        "derive C_i from Q_E / area for active leaves",
        "reconstruct gradients from face-neighbor differences using local distance",
        "derive K/g/mobility per leaf",
        "build or update face graph for active leaves",
        "compute one F_ij per face using face length and center distance",
        "apply F_ij antisymmetrically to adjacent leaf Q_E",
        "check global Q_E conservation",
        "evaluate refinement triggers from pre-refinement state",
        "replace selected parent leaves with conservative children",
        "serialize topology, faces, leaves, refinement events, and telemetry",
    ],
    "step7_gate": {
        "can_run_step7_now": False,
        "reason": "Step 7 requires adaptive leaves to carry transport authority. v1 overlay cannot test adaptive carrier behavior.",
        "minimum_pre_step7_gate": [
            "v2 active leaves update Q_E through face fluxes",
            "coarse-fine faces conserve flux",
            "Q_E conservation passes uniform and refined smoke tests",
            "refined child leaves can acquire or lose flux authority after refinement",
            "Omega_h topology is serializable",
        ],
    },
}


REPORT = """# P31 Step 6 - General Voxel Simulator Design Review

Step 6 asks whether the transition prototype is still too fixed-grid-like for
P31 evidence.

Verdict:

```text
v1_transition_overlay_insufficient_for_claim_evidence_v2_active_leaf_quadtree_required
```

`simulation-voxel-v1.py` did the right first job. It established conserved
`Q_E`, derived density, explicit uniform face fluxes, metric lag ordering, and
clean conservative refinement lineage. But the refinement is still an overlay:
the children are serialized records, not active transport leaves. The PDE loop
still runs on a uniform array with global `dx/dy`.

So v1 is not sufficient for Step 7 matched P30 Step 60E evidence. It cannot yet
answer whether concentration becomes active carrier refinement, because the
refined children cannot participate in transport.

Decision:

```text
freeze simulation-voxel-v1.py as transition prototype
implement simulation-voxel-v2.py as active-leaf 2D quadtree solver
do not jump to 3D or CUDA yet
do not run Step 7 evidence yet
```

The next implementation must use a real leaf table and face table:

```text
leaf:
  leaf_id, parent_id, level, center, size, area, Q_E, C, metric summaries

face:
  face_id, left/right leaf ids, axis/normal, face length, center distance,
  boundary type, F_ij
```

The minimum v2 gate before Step 7:

```text
active leaves update Q_E through face fluxes
coarse-fine faces conserve flux
global Q_E conservation passes
refined children can gain/lose flux authority after refinement
Omega_h topology is serializable
```
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(SUMMARY, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text(REPORT, encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": SUMMARY["classification"]}, indent=2))


if __name__ == "__main__":
    main()
