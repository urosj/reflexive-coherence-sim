#!/usr/bin/env python3
"""Record the Step 60 fixed-grid boundary closure.

This is an analysis/bookkeeping step, not a CUDA run. It closes the P30 Step 60
mechanism review by naming the current fixed-grid PDE boundary and handing the
adaptive voxel hypothesis to Paper 31.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p30" / "step60k-fixed-grid-boundary-closure-v1"


SUMMARY = {
    "step": "60K",
    "name": "Fixed-Grid Boundary Closure and P31 Adaptive-Voxel Handoff",
    "status": "closed_non_promoting_with_p31_handoff",
    "classification": "fixed_grid_rc_concentration_and_split_redistribution_boundary_identified",
    "claim_boundary": {
        "p30": (
            "P30 can report that the v22/v23 fixed Cartesian substrate is "
            "concentration-prone and that split events do not become durable "
            "post-split abundance without an explicit redistribution/coupling "
            "authority."
        ),
        "not_claimed": (
            "P30 does not prove raw native RC abundance, recurrent basin "
            "multiplication, or split-driven self-redistribution on the fixed "
            "mesh."
        ),
        "p31_handoff": (
            "Paper 31 should test whether adaptive finite-volume/voxel spatial "
            "capacity lets concentration become local network densification "
            "rather than single-pixel authority collapse."
        ),
    },
    "evidence_boundary": [
        "Step 60A/F code-theory synthesis: C-weighted flux, metric/readback feedback, and projection are consistent with concentration pressure on a fixed substrate.",
        "Step 60B/E: accessible field dumps and long Gaussian/blob validation show concentration/body/ghost ecology, with source-mode-dependent timing.",
        "Step 60G/I/J: active body authority is common, but delayed-turn active retention is rare in accessible history.",
        "Step 48/49 and v23 evidence: split telemetry and split-feedback can produce PDE differences, but durable split geometry needs an explicit coupling layer.",
    ],
    "p31_hypothesis": {
        "short_name": "adaptive_voxel_rc_substrate",
        "central_question": (
            "Is apparent fixed-grid collapse partly a representational "
            "bottleneck, and can concentration be reinterpreted as local "
            "adaptive spatial refinement?"
        ),
        "implementation_family": "adaptive finite-volume / adaptive voxel PDE-RC",
        "first_test": (
            "Run matched fixed-grid versus adaptive-voxel blob/active-retention "
            "scenarios and ask whether peak/body/ghost collapse becomes a "
            "multi-cell active carrier object."
        ),
    },
}


CLOSURE_MD = """# Step 60K - Fixed-Grid Boundary Closure and P31 Handoff

Step 60 is closed as a P30 boundary result, not as a promoted fixed-grid
solution.

The evidence now says that the v22/v23 fixed Cartesian PDE substrate is
concentration-prone. Broad mass or smooth support tends to become peak/body/
ghost ecology unless active C/J authority remains distributed through the
concentration turn. Splits add a separate boundary: split execution and
split-feedback can produce real PDE differences, but without an explicit
redistribution or coupling authority they do not become durable post-split
abundance in the raw loop.

This is not a failure of P30. It identifies the implementation boundary:

```text
fixed dx substrate:
  concentration becomes higher authority in fewer cells

adaptive spatial-capacity substrate:
  concentration may become local refinement / denser carrier network
```

Therefore the next hypothesis belongs to Paper 31:

```text
Does RC abundance require adaptive spatial capacity?
```

Paper 31 should explore an adaptive finite-volume / adaptive voxel PDE-RC
implementation family where concentration triggers local representational
capacity rather than only single-cell authority. That branch must be treated as
a new implementation family, not a direct continuation of v22/v23 evidence.
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(SUMMARY, indent=2) + "\n", encoding="utf-8")
    (OUT / "closure.md").write_text(CLOSURE_MD, encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": SUMMARY["classification"]}, indent=2))


if __name__ == "__main__":
    main()
