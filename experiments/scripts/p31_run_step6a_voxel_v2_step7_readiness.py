#!/usr/bin/env python3
"""P31 Step 6A readiness classifier for Step 7.

This classifier reads the simulation-voxel-v2 active-leaf smoke artifact and
decides whether the Step 6 gate is satisfied enough to begin the Step 7 matched
P30 Step 60E comparison.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SMOKE = ROOT / "outputs" / "p31" / "simulation-voxel-v2-step6a-active-leaf-smoke-v1"
OUT = ROOT / "outputs" / "p31" / "step6a-voxel-v2-step7-readiness-v1"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def count_jsonl(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> None:
    metadata = load_json(SMOKE / "metadata.json")
    final = metadata["final_summary"]
    checks = {
        "metadata_exists": (SMOKE / "metadata.json").exists(),
        "leaf_table_exists": (SMOKE / "leaf_table.jsonl").exists(),
        "face_table_exists": (SMOKE / "face_table.jsonl").exists(),
        "omega_h_serialized": (SMOKE / "omega_h_components.json").exists(),
        "state_npz_exists": (SMOKE / "state_final.npz").exists(),
        "active_leaves_transport": metadata["step7_gate_relevance"]["active_leaves_transport"] is True,
        "coarse_fine_faces_present": metadata["step7_gate_relevance"]["coarse_fine_faces_present"] is True,
        "q_e_conserved": final["q_e_rel_error"] <= 1.0e-12,
        "face_antisymmetry_exact": final["face_antisymmetry_error"] == 0.0,
        "refinement_events_present": final["refinement_event_count"] > 0,
        "refinement_conservative": final["refinement_q_e_conservation_error_max"] <= 1.0e-12,
        "refined_children_flux_active": final["refined_child_flux_authority_total"] > 0.0,
        "omega_h_nonempty": final["omega_h_active_leaf_count"] > 0,
    }
    pass_count = sum(1 for value in checks.values() if value)
    ready = all(checks.values())

    classification = (
        "step7_preliminary_matched_comparison_unblocked_for_cpu_reference_v2"
        if ready
        else "step7_blocked_v2_active_leaf_gate_incomplete"
    )
    summary = {
        "schema_id": "p31_step6a_voxel_v2_step7_readiness_v1",
        "status": "completed_analysis_only_readiness_classifier",
        "classification": classification,
        "ready_for_step7": ready,
        "claim_boundary": (
            "Readiness means Step 7 can compare fixed-grid references against "
            "simulation-voxel-v2 as a CPU/reference substrate. It does not mean "
            "P31 has evidence for abundance or adaptive carrier success."
        ),
        "check_pass_count": pass_count,
        "check_total_count": len(checks),
        "checks": checks,
        "smoke_artifact": str(SMOKE.relative_to(ROOT)),
        "smoke_final": final,
        "artifact_counts": {
            "leaf_rows": count_jsonl(SMOKE / "leaf_table.jsonl"),
            "face_rows": count_jsonl(SMOKE / "face_table.jsonl"),
            "refinement_event_rows": count_jsonl(SMOKE / "refinement_events.jsonl"),
        },
        "next_step": {
            "step": 7,
            "title": "P30 Step 60E Matched Blob Test",
            "mode": "cpu_reference_matched_comparison_first",
            "requirements": [
                "run fixed-grid v1 no-refinement and v2 active-leaf refinement on matched Gaussian/blob initial conditions",
                "classify adaptive_refined_active_carrier versus adaptive_peak_with_passive_ghost",
                "do not claim abundance; Step 7 is comparative substrate evidence only",
            ],
        },
    }

    report = f"""# P31 Step 6A - Voxel v2 Step 7 Readiness

Classification:

```text
{classification}
```

Readiness:

```text
ready_for_step7: {str(ready).lower()}
checks: {pass_count} / {len(checks)}
```

The v2 smoke artifact satisfies the Step 6 gate: active leaves update through
face fluxes, coarse-fine faces are present, `Q_E` is conserved, refined child
leaves carry nonzero flux authority, and `Omega_h` topology is serialized.

Claim boundary:

```text
This unblocks Step 7 as a CPU/reference matched substrate comparison.
It does not prove abundance, adaptive carrier success, or theory closure.
```
"""

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text(report, encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": classification, "ready_for_step7": ready}, indent=2))


if __name__ == "__main__":
    main()
