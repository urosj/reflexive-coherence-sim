# Paper 20C - Phenomenology of Basins Agentic Guide

Date: 2026-03-05

Companion to:
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`

## Purpose

Execution contract for agents using Paper-20 tooling.

This guide defines:
- which script to run for which request,
- how to wire canonical inputs,
- what output statuses mean,
- when to stop/fail-closed,
- how to report results without narrative overreach.

Paper-20 current state:
- closed under explore-only,
- `AC-22` deferred due no-switch regime.

## 1) Non-Negotiable Rules

1. Keep claim surfaces sealed (no claim policy/default/bundle changes).
2. Use native telemetry artifacts only.
3. Emit only to fresh `outputs/v20-*` roots.
4. Use explicit threshold-policy linkage in every threshold-bearing run.
5. For perturb runs, use CUDA outside sandbox with pinned device ids.
6. Reject mixed-device aggregates unless explicitly allowed by policy.
7. Record every material execution in `20D` (including reversals).
8. Keep Section-11/12 checks in session logs.

## 2) Canonical Roots and Policy Pins

Use these as default authoritative inputs unless user asks to branch:

- Threshold bundle:
  - `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json`
  - `threshold_policy_id=v20_thresholds_v20b_v5`
- Feature contract:
  - `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
- Clustering:
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- Guardrails:
  - `outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json`
  - `outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json`
  - `outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- Noise-floor enabled:
  - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`
- Basin cards enabled:
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json`
- Perturb standard:
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/`
- 7B populated:
  - `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json`
- 8B enabled SCI:
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json`
- 9A synthesis:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json`
- 9B diagnostics:
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/section9b_model_diagnostics_summary_v1.json`
- 10B final closeout:
  - `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_final_snapshot_summary_v1.json`

## 3) Mode Selection (Agent Decision)

Pick exactly one primary mode per request.

### Mode A - Inspect/Explain (No recompute)

Use when user asks:
- "what is current state?"
- "why is X insufficient/deferred?"
- "show evidence paths."

Action:
- read canonical artifacts only,
- do not rerun compute unless user requests.

### Mode B - Reproduce/Refresh Existing Stage

Use when user asks:
- "rerun section N with same inputs/policy."

Action:
- rerun target script with canonical inputs,
- set `--expected-threshold-policy-id v20_thresholds_v20b_v5` when available,
- write new immutable output root,
- emit/update manifest.

### Mode C - Extension Branch (New evidence)

Use when user asks:
- new perturb tranche,
- threshold bump,
- switch-seeking envelope,
- new diagnostics.

Action:
- explicitly declare branch intent in `20D`,
- keep fail-closed semantics for uncalibrated families,
- do not backfill missing assets ad hoc downstream.

## 4) Script Selection Map

Use this map to choose script by requested outcome:

1. Section-1 contracts/features:
   - `experiments/scripts/v20_section1_contracts.py`
   - cmds: `inventory`, `feature-contract`, `feature-smoke`, `feature-manifest`
2. Section-2 clustering:
   - `experiments/scripts/v20_section2_clustering.py`
3. Section-2B thresholds:
   - `experiments/scripts/v20_section2b_thresholds.py`
   - cmds: `calibrate-freeze`, `bump-boundary`, `bump-directionality`, `bump-noise-floor`, `bump-stability-gain`
4. Guardrails A/B/C:
   - `v20_section3a_guardrailA.py directionality-compliance`
   - `v20_section3b_guardrailB.py terminology-compliance`
   - `v20_section3c_guardrailC.py noisefloor-compliance`
5. Section-4:
   - `v20_section4a_noisefloor_skeleton.py build-skeleton|build-enabled`
6. Section-5:
   - `v20_section5a_basin_cards.py build-skeleton|build-enabled`
7. Section-6:
   - `v20_section6a_perturb_scaffold.py build-scaffold`
   - `v20_section6b_replay_evidence.py emit-replay-evidence`
   - `v20_section6c_perturb_tranche.py run-tranche|run-standard-tranche`
8. Section-7:
   - `v20_section7a_skeleton.py build-skeleton`
   - `v20_section7b_populated.py build-populated`
9. Section-8:
   - `v20_section8a_sci_skeleton.py build-skeleton|build-enabled`
10. Section-9:
   - `v20_section9a_synthesis.py build-skeleton`
   - `v20_section9b_predictive_loo.py build-model-artifacts`
11. Section-10:
   - `v20_section10a_interim_closeout.py build-interim`
   - `v20_section10b_final_closeout.py build-final`
12. dt-collapse sidecar:
   - `v20_dt_collapse_lens.py analyze-range`
   - source precedence: `--hook-stream` > `--run-log` (extract hook stream) > `--telemetry-jsonl` fallback.
13. Hygiene/manifest:
   - `v20_output_hygiene.py list|write-manifest`

## 5) Hard Stop Conditions

Stop and resolve before continuing if any apply:

1. Threshold policy mismatch across section inputs for the same run.
2. Claim-surface drift detected by guardrail snapshot checks.
3. Mixed-device aggregates in CUDA-target perturb analysis.
4. Attempt to promote verdicts from families with `calibration_status=insufficient`.
5. Missing required artifacts for a requested stage (must emit `insufficient`, not fabricate).
6. Non-immutable output reuse (writing into an old run root).

## 6) Status Interpretation Contract

Agents must preserve semantics exactly:

- `computed`: all gates passed for that row/cell.
- `insufficient`: missing assets, low support, or uncalibrated family.
- `blocked`: stage intentionally gated by upstream status.
- `complete_no_switch_events`: explicit no-event result under executed machinery.

Do not reinterpret:
- `insufficient` as boolean `false`,
- `complete_no_switch_events` as execution failure.

## 7) How to Interpret Key Artifacts

1. Directionality (`directionality_tables_v1.json`):
   - valid directional evidence requires dual-delta support and calibrated directionality family.
2. Spark/tension:
   - `spark_flow_v1.json` with zero edges + `pre_switch_tension_v1.json` blocked is acceptable no-switch closure.
3. History interaction:
   - compute only where bin support and non-degenerate history axis pass.
4. SCI (`sci_v1.json`):
   - computed rows require both stability-gain and cost-side availability.
   - rows with `cost_noise_qualification=below_noise` remain flagged.
5. Synthesis (`section9a_conditional_rb_effect_table_v0.json`):
   - computed cells can coexist with insufficient cells; never force global monotone claim.
6. Final closeout (`section10b_final_snapshot_summary_v1.json`):
   - authoritative closure bit: `final_acceptance_10b_pass`.
7. dt-collapse (`dt_collapse_summary_v1.json`):
   - treat hook-stream `post_core_pre_closure.dt` as authoritative timestep surface,
   - dt-collapse evidence is authoritative only when sourced from hook_stream; `telemetry.jsonl` dt may be constant or stage-incompatible,
   - classify `stiffness_only | spark_adjacent | strong` as diagnostic sidecar only,
   - never promote dt-collapse candidates into spark/tension claims without switch-edge support.

## 8) Mandatory Agent Output Template

Return in this order:

1. run identity:
   - mode, output root, threshold policy id, device envelope.
2. stage completion summary:
   - computed/insufficient/blocked/no-event counts.
3. key outcomes:
   - one-line interpretation per requested surface.
4. evidence paths:
   - concrete artifact paths used/generated.
5. reversals/failures:
   - explicit note if plan changed.
6. next minimal step:
   - only if a natural next action exists.

## 8A) End-to-End Agent Example (S72, Cell-4 Nonlocal+Adaptive)

Use this as the reference execution pattern when a user asks for a full long-run Paper-20 packet.

Execution profile:
- objective: full Section-1..9 packet for one landscape
- target: `cell-4-nx512`
- envelope: `steps=2000`, `nonlocal=on`, `domain=adaptive`, CUDA outside sandbox pinned to `0,1,2,3`
- threshold policy: `v20_thresholds_v20b_v5`

Stage order used:
1. controls matrix run (RB_on/off + controls) with explicit CUDA envelope.
2. Section-1 manifest/contracts.
3. Section-2 clustering.
4. Section-3A/3B/3C guardrail compliance artifacts.
5. Section-4B enabled redistribution/noise-floor ledger.
6. Section-6A scaffold + 6B replay evidence.
7. Section-6B standard perturb tranche (`delta_random`, `delta_proxy_aligned`; `eps_small/mid/large`; seeds `11,17,23,29`; non-terminal `t*=650`).
8. Section-7B populated package.
9. Section-5B enabled basin cards.
10. Section-8B enabled SCI.
11. Section-9B predictive/LOO diagnostics.
12. Section-9A synthesis refresh.

Expected artifacts from this pattern:
- controls summary:
  - `outputs/v20-gic-cell4-controls-2026-03-05-r1/s42_readback_persistence_summary_v1.json`
- perturb tranche summary:
  - `outputs/v20-perturb-cell4-section6b-standard-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- populated mechanism package:
  - `outputs/v20-gic-cell4-section7b-2026-03-05-r1/reports/section7b_populated_summary_v1.json`
- basin cards enabled:
  - `outputs/v20-basin-cards-cell4-section5b-2026-03-05-r1/reports/basin_cards_v1.json`
- synthesis summary:
  - `outputs/v20-gic-cell4-section9a-2026-03-05-r1/reports/section9a_synthesis_summary_v0.json` (fixed-anchor baseline)
  - `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json` (window-informed canonical contrast, S75 repaired)

S72 interpretation outcomes to mirror:
1. directionality can be computed while spark remains no-event (`complete_no_switch_events`).
2. tension/history can remain blocked/insufficient without indicating pipeline failure.
3. redistribution can be above-noise while leakage remains `drift` if structural co-markers are absent.
4. global monotone RB claims remain suppressed.

S72 troubleshooting examples:
1. Section-2 one-row edge case:
   - symptom: sensitivity path tries `k=2` with `n=1`.
   - resolution: enforce `sweep_ks=[1]` when `n_rows<=1`.
2. Synthesis quality gate:
   - if `conditional_rb_fail_closed_hard_check_pass=false`, do not present packet as canonical closeout; report it as partial/informative and keep blockers explicit.
   - repaired example (S75): `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/...` is fail-closed clean and can be used as canonical contrast evidence.

## 9) Prompt Templates for Future Agents

### Template A - Inspect Current State

```text
Use experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md.
Mode: inspect.
Read canonical Paper-20 roots and report current closure state, active threshold policy id, and remaining deferred criteria.
Do not rerun compute unless required for consistency checks.
Return concrete artifact paths and concise interpretation.
```

### Template B - Refresh Stage with Canonical Inputs

```text
Use experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md.
Mode: reproduce.
Rerun Section-<N> with canonical inputs and --expected-threshold-policy-id v20_thresholds_v20b_v5.
Emit outputs to a new immutable outputs/v20-* root and write manifest.
Update 20D with commands, outcomes, reversals, and Section-11/12 checks.
```

### Template C - Open Extension Branch

```text
Use experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md.
Mode: extension.
Open a new explore-only branch run for <objective>.
Keep claim surfaces sealed, fail-closed on uncalibrated families, and use CUDA pinning for perturb runs.
Report which thresholds/assets were calibrated vs left insufficient, with policy-id trace and evidence paths.
```
