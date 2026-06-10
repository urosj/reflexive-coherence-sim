# Paper 20B - Phenomenology of Basins User Guide (Explore-Only, v19-Sealed)

Date: 2026-03-05

Companion to:
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

## Purpose

Operator guide for running and interpreting Paper-20 outputs on top of sealed `v19` claim surfaces.

Use this guide to:
- inspect canonical Paper-20 results,
- rerun analysis stages safely in explore-only mode,
- interpret status fields without overclaiming.

## Closure State (Current)

Paper-20 is closed under explore-only; only AC-22 remains deferred due to no-switch regime.

Canonical closeout root:
- `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/`

## Non-Negotiable Boundaries

1. Paper-20 is explore-only. Do not modify claim policies/defaults/bundles.
2. Use native telemetry artifacts only; do not synthesize claim-like recomputes.
3. Use fresh immutable output roots (`outputs/v20-*`) for every rerun.
4. For perturb execution, run on CUDA outside sandbox with explicit device pinning.
5. Keep threshold policy linkage explicit (`v20_thresholds_v20b_v5` for canonical outputs).

## Canonical Evidence Roots

Use these first when answering "what is the current Paper-20 state?":

1. Final closeout:
   - `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_final_snapshot_summary_v1.json`
   - `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_closure_report_v1.json`
2. Acceptance matrix snapshot:
   - `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_ac_matrix_snapshot_v1.json`
3. Enabled synthesis:
   - `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json`
4. Directionality/spark/tension/history package:
   - `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json`
5. SCI enabled:
   - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json`
6. Noise-floor enabled ledger:
   - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`

## What Status Values Mean

Interpret status fields exactly:

- `computed`: prerequisites satisfied and value emitted.
- `insufficient`: required assets/policy support missing; non-promoting.
- `blocked`: intentionally gated by prerequisite status.
- `complete_no_switch_events`: machinery executed and observed zero switch events.
- `deferred` (AC matrix): not failed; currently unevaluable under observed regime.

Important distinction:
- `AC-17=PASS` means spark/tension artifacts are emitted correctly.
- `AC-22=DEFERRED` means no evaluable switch-edge baseline rows exist (no-switch regime).

## Minimal Verification (Read-Only)

Run these checks to confirm the closeout state:

```bash
./venv/bin/python - <<'PY'
import json
from pathlib import Path
root = Path("outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports")
s = json.loads((root / "section10b_final_snapshot_summary_v1.json").read_text())
print({
    "final_acceptance_10b_pass": s["final_acceptance_10b_pass"],
    "pending": s["pending_acceptance_criteria_count"],
    "deferred": s["deferred_acceptance_criteria_count"],
})
PY
```

```bash
./venv/bin/python -m pytest -q \
  tests/test_v20_section8a_sci_skeleton.py \
  tests/test_v20_section9a_synthesis.py \
  tests/test_v20_section9b_predictive_loo.py \
  tests/test_v20_section10b_final_closeout.py
```

## Common Operator Tasks

### 1) Rebuild Section-10B Closeout

Use:
- `experiments/scripts/v20_section10b_final_closeout.py build-final`
- then `experiments/scripts/v20_output_hygiene.py write-manifest`

Always pass canonical enabled inputs (`7B r3`, `8B r2`, `9A r13`, `9B r3`, threshold bundle `v20_thresholds_v20b_v5`).

### 2) Rebuild 7B Populated Package

Use:
- `experiments/scripts/v20_section7b_populated.py build-populated`

Required inputs include:
- feature manifest + assignments,
- threshold bundle,
- guardrail-A compliance,
- anchors,
- perturb results/return metrics/switch payloads,
- replay evidence.

### 3) Rebuild 8B SCI Package

Use:
- `experiments/scripts/v20_section8a_sci_skeleton.py build-enabled`

SCI is computed only where stability gain + cost side are both available; other rows stay `insufficient`.

## Exploration Workflows

Use one of these two workflows depending on intent.

### A) Parameter Exploration Workflow (Perturb Envelope Search)

Use this when you want to explore perturb-space controls (`epsilon`, `seed`, horizon, non-terminal `t*`) and produce new perturb evidence.

1. Preconditions:
   - anchors and replay evidence exist (Section-6A/6B),
   - target `landscape_id/gic_id` is high support,
   - threshold bundle is pinned (`v20_thresholds_v20b_v5` unless intentionally bumped).
2. Print run envelope before launch (required for traceability):
   - device ids, threshold policy id, target ids, eps labels, seeds, horizon, `t*`.
3. Run perturb tranche (`delta_random` + `delta_proxy_aligned` are handled by standard tranche runner):

```bash
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json \
  --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json \
  --landscape-id <LANDSCAPE_ID> \
  --gic-id <GIC_ID> \
  --epsilon-label eps_small \
  --epsilon-label eps_mid \
  --epsilon-label eps_large \
  --variant-seed 11 \
  --variant-seed 17 \
  --variant-seed 23 \
  --variant-seed 29 \
  --cuda-devices 0,1,2,3 \
  --target-override-tstar-step 650 \
  --forward-horizon-steps 80 \
  --expected-threshold-policy-id v20_thresholds_v20b_v5 \
  --out-dir outputs/v20-perturb-section6b-standard-<DATE>-r<NEW>
```

4. Write manifest for the new perturb root:
   - `experiments/scripts/v20_output_hygiene.py write-manifest`
5. Optional threshold bump after new tranche (only when objective requires it):
   - `v20_section2b_thresholds.py bump-boundary-sensitivity`
   - `v20_section2b_thresholds.py bump-directionality-materiality`
   - `v20_section2b_thresholds.py bump-noise-floor-classification`
   - `v20_section2b_thresholds.py bump-stability-gain`
6. Interpret outcomes:
   - no switch events => valid no-event regime (`complete_no_switch_events`),
   - directionality may compute if dual-delta support + calibrated family are present,
   - keep non-calibrated families fail-closed (`insufficient`).

Parameter exploration artifacts to read first:
- `perturb_results_v1.json`
- `perturb_return_metrics_v1.json`
- `switch_event_payload_v1.json`
- `directionality_delta_payload_v1.json`
- `divergence_sensitivity_report_v1.json`
- `section6c_perturb_tranche_summary_v1.json`

### B) Phenomenology Exploration Workflow (Mechanism Surfaces)

Use this when you want to recompute/inspect basin mechanism surfaces from existing perturb evidence (not to search perturb parameters).

Recommended stage order:
1. Rebuild 7B populated (directionality/spark/tension/history):
   - `experiments/scripts/v20_section7b_populated.py build-populated`
2. Rebuild 5B enabled basin cards:
   - `experiments/scripts/v20_section5a_basin_cards.py build-enabled`
3. Rebuild 8B SCI:
   - `experiments/scripts/v20_section8a_sci_skeleton.py build-enabled`
4. Rebuild 9A synthesis:
   - `experiments/scripts/v20_section9a_synthesis.py build-skeleton`
5. Optional 9B diagnostics refresh:
   - `experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts`

Minimal 7B rerun template:

```bash
./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated \
  --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json \
  --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json \
  --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json \
  --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json \
  --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json \
  --perturb-results outputs/v20-perturb-section6b-standard-<DATE>-r<NEW>/reports/perturb_results_v1.json \
  --perturb-return-metrics outputs/v20-perturb-section6b-standard-<DATE>-r<NEW>/reports/perturb_return_metrics_v1.json \
  --switch-event-payload outputs/v20-perturb-section6b-standard-<DATE>-r<NEW>/reports/switch_event_payload_v1.json \
  --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json \
  --expected-threshold-policy-id v20_thresholds_v20b_v5 \
  --out-dir outputs/v20-gic-section7b-populated-<DATE>-r<NEW>
```

Phenomenology surfaces and interpretation:
1. Directionality tables:
   - conditional directional evidence, never a global monotone RB claim.
2. Spark flow + pre-switch tension:
   - `edge_count=0` is valid no-switch evidence for current envelope.
3. History stratification:
   - only computed when support/degeneracy gates pass.
4. Basin cards:
   - per-`Landscape x GIC` mechanism summaries with explicit `computed|insufficient`.
5. SCI:
   - coupling lens, not optimization target.
6. Synthesis:
   - cross-landscape conditional table and blocker summary.

### C) dt-Collapse Sidecar Workflow (Stiffness / Collapse-Candidate Lens)

Use this when you want timestep-collapse evidence from an existing run without launching new simulations.

Authoritative source policy:
- prefer hook stream (`[TELEMETRY] hook_stream=...`) and stage `post_core_pre_closure.dt`,
- use `telemetry.jsonl` only as fallback and mark it non-authoritative for dt-collapse claims.
- dt-collapse evidence is authoritative only when sourced from hook_stream; `telemetry.jsonl` dt may be constant or stage-incompatible.

Command template:

```bash
./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range \
  --run-log outputs/<RUN_ROOT>/run.log \
  --s0 <STEP_START> \
  --s1 <STEP_END> \
  --w-pre 20 \
  --w-post 10 \
  --k-dt 2.0 \
  --k-geom 2.0 \
  --k-metric 2.0 \
  --out-dir outputs/v20-gic-<CASE>-dt-collapse-<DATE>-r<NEW>
```

Artifacts:
- `dt_collapse_rows_v1.json`:
  - per-step `dt`, `log_dt`, `dt_drop_vs_pre_median`, `geom_churn`, metric spike witnesses, `candidate_class`.
- `dt_collapse_summary_v1.json`:
  - `dt_baseline_median_global`, `dt_min`, `dt_collapse_ratio_baseline_over_min`,
  - `first_dip_step`, `duration_below_threshold_steps`, `recovery_step`,
  - overlap counts with geometry/metric spikes.

Interpretation contract:
1. `dt` dip only => stiffness candidate.
2. `dt` dip + geometry spike => spark-adjacent stiffness candidate.
3. `dt` dip + geometry spike + metric spike => strong candidate.
4. This lens is diagnostic-only; spark/tension claims still require switch-edge support.

### Workflow Choice Rule

Choose Parameter Exploration when the question is "which perturb envelope reveals new behavior?"  
Choose Phenomenology Exploration when the question is "what do current artifacts say about mechanism structure?"

## Worked Example (S72): Cell-4 Long Run, Nonlocal+Adaptive

Use this as a concrete template for a full Paper-20 packet on one landscape.

Run envelope used:
- `landscape=cell-4-nx512`
- `steps=2000`, `nx=512`, `ny=512`
- `domain_mode=adaptive`
- `nonlocal_mode=on`
- `cuda_devices=0,1,2,3`
- `seed=1` (controls), perturb seeds `11,17,23,29`
- threshold policy: `v20_thresholds_v20b_v5`

Primary output roots from this example:
- controls: `outputs/v20-gic-cell4-controls-2026-03-05-r1/`
- section1: `outputs/v20-gic-cell4-section1-2026-03-05-r1/reports/`
- section2: `outputs/v20-gic-cell4-section2-2026-03-05-r1/reports/`
- section4b: `outputs/v20-gic-cell4-section4b-2026-03-05-r1/reports/`
- perturb 6B standard: `outputs/v20-perturb-cell4-section6b-standard-2026-03-05-r1/reports/`
- section7b: `outputs/v20-gic-cell4-section7b-2026-03-05-r1/reports/`
- section5b: `outputs/v20-basin-cards-cell4-section5b-2026-03-05-r1/reports/`
- section8b: `outputs/v20-gic-cell4-section8b-2026-03-05-r1/reports/`
- section9a (fixed-anchor baseline): `outputs/v20-gic-cell4-section9a-2026-03-05-r1/reports/`
- section9a (window-informed canonical contrast, fail-closed repaired): `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/`
- section9b diagnostics: `outputs/v20-gic-cell4-section9b-2026-03-05-r1/reports/`

Observed outcomes in this example:
1. Section-6B perturb tranche completed with full dual-delta coverage:
   - `run_count=48` (`2 delta x 3 eps x 2 lanes x 4 seeds`).
2. Section-7B directionality computed:
   - `directionality_verdict=true` for `cell-4-nx512/gic_0`.
3. Spark branch closed as no-event:
   - `spark_flow_status=complete_no_switch_events`, `edge_count=0`.
4. Tension and history-interaction remained non-promoting:
   - tension blocked by no-switch regime and uncalibrated family,
   - history interaction insufficient due support/degeneracy gates.
5. Noise-floor redistribution computed:
   - `redistribution_above_noise=true`, `leakage_classification=drift`.
6. SCI remained insufficient in this packet (missing stability/cost linkage in SCI input set for this run).
7. 9A synthesis was partial and honest:
   - blockers remained model-generalization, tension calibration, and history-bin support.

Updated caveat status (S75 repair):
- window-informed `section9a` rerun is now fail-closed clean:
  - `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json`
  - `conditional_rb_fail_closed_hard_check_pass=true`.
- keep `section9a-2026-03-05-r1` as historical baseline only.

Failure/reversal example captured in S72:
- Section-2 initially failed on one-row sensitivity (`n=1` edge); clustering logic was patched so sweep uses `k=1` when `n_rows<=1`, then rerun passed.

## Interpretation Guardrails

1. Directionality:
   - `directionality_verdict=true` is valid only when dual-delta evidence exists and directionality family is calibrated.
2. Spark/Tension:
   - no switch events means honest `complete_no_switch_events` / blocked tension, not pipeline failure.
3. SCI:
   - treat `cost_noise_qualification=below_noise` rows as flagged/low-confidence coupling readings.
4. Model diagnostics:
   - predictive/LOO artifacts can be present while `model_generalization_ok=insufficient` remains non-promoting.
5. Global claims:
   - keep `global_monotone_rb_claim_suppressed=true`; only conditional statements are allowed.

## Documentation Discipline

For any material rerun:
1. update `20D` with commands, outcomes, failed attempts/reversals, and artifact paths,
2. update `20A` checklist/AC evidence pointers if authoritative roots change,
3. keep Section-11/12 checks referenced in session log entries.
