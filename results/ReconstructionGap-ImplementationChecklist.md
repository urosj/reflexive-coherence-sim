# Reconstruction Gap Implementation Checklist

Purpose:

- track the live implementation status of the reconstruction-gap closure work,
- keep concrete deliverables, references, and validation notes in one place,
- act as the operational companion to [ReconstructionGap-ImplementationPlan.md](./ReconstructionGap-ImplementationPlan.md).

Status legend:

- `open`
- `in_progress`
- `done`
- `blocked`

## 1. Shared Reconstruction Infrastructure

Status:

- `in_progress`

Deliverables:

- `experiments/scripts/_reconstruction_common.sh`
- reconstruction state manifest format
- shared stage logging / immutable-root helpers

Checklist:

- [x] define wrapper helper surface:
  - repo-root resolution
  - python-bin resolution
  - immutable-root assertion
  - explicit source-root recording
  - stage banner logging
  - stage success/failure recording
- [x] define reconstruction state manifest schema
- [x] define reconstruction summary format
- [ ] document helper usage conventions for all future reconstruction wrappers

Implementation notes:

- keep helper scope narrow; do not build a generic framework beyond the current `P20/P21/P22` need.

Source references:

- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)
- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)

Validation notes:

- implemented `experiments/scripts/_reconstruction_common.sh` with immutable-root guards, stage event logging, stage-completion checks, and state-summary writer.
- non-CUDA wrapper smoke confirmed state log + summary emission:
  - `outputs/p21e/S99-smoke-wrapper-e001-only-2026-03-13-r1/reconstruction_state.jsonl`
  - `outputs/p21e/S99-smoke-wrapper-e001-only-2026-03-13-r1/reconstruction_summary.json`

## 2. Paper 19 Normalization

Status:

- `in_progress`

Deliverables:

- `experiments/scripts/run_p19_s40_lever_sweeps.sh`
- `experiments/scripts/run_p19_s41_long_horizon_confirm.sh`
- optional `experiments/scripts/run_p19_reconstruction_core.sh`

Checklist:

- [ ] normalize `S40` lever isolation into one canonical runner
- [ ] normalize `S41` long-horizon confirmation into one canonical runner
- [ ] document how `S40`, `S41`, and `S42` jointly define paper-grade reconstruction scope
- [ ] update reconstruction docs so `P19` status is no longer overstated

Implementation notes:

- `S42` already has a usable canonical runner and should remain the causal-control anchor.

Source references:

- [19D-ScaleFreeVariables-ExperimentationLog.md](../experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md)
- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)

Validation notes:

- pending

## 3. Paper 20 From-Zero Wrapper

Status:

- `open`

Deliverables:

- `experiments/scripts/run_p20_reconstruction_from_scratch.sh`
- optional `experiments/scripts/run_p20_stage_checks.sh`

Checklist:

- [x] define wrapper CLI:
  - `--python-bin`
  - `--cuda-devices`
  - `--run-id`
  - `--out-root`
  - `--from-stage`
  - `--to-stage`
  - `--resume-manifest`
  - `--cell1-summary`
  - `--cell4-summary`
- [ ] implement `P19` input stage:
  - accept explicit summaries
  - or generate semantically equivalent fresh summaries
- [ ] implement Section 1 orchestration
- [ ] implement Section 2 / 2B orchestration
- [ ] implement guardrail / noisefloor / perturbation stages
- [ ] implement Section 7 / 8 stages
- [ ] implement Section 5B basin-card stage
- [ ] implement Section 9 synthesis stage
- [ ] implement Section 10B final closeout stage
- [ ] record generated roots and manifests into reconstruction state
- [ ] enforce explicit source roots for all downstream stage calls
- [ ] update documentation once wrapper is authoritative

Implementation notes:

- this wrapper should hide dependency-DAG complexity, not rewrite the existing `v20_*` builder layer.

Source references:

- [20D-Phenomenology-Basins-ExperimentationLog.md](../experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md)
- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)
- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)

Validation notes:

- pending

## 4. Paper 21 Bootstrap Scripts

Status:

- `done`

Deliverables:

- `experiments/scripts/p21e_i0_contract_lock_builder.py`
- `experiments/scripts/p21e_i1_baseline_envelope_runner.py`
- `experiments/scripts/p21e_i1_determinism_audit_runner.py`
- `experiments/scripts/p21e_stagea_grid_runner.py`
- `experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py`

Checklist:

- [x] implement `p21e_i0_contract_lock_builder.py`
- [x] implement `p21e_i1_baseline_envelope_runner.py`
- [x] implement `p21e_i1_determinism_audit_runner.py`
- [x] implement `p21e_stagea_grid_runner.py`
- [x] implement `p21e_i10_routeb_interface_addendum_builder.py`
- [x] align policy ids / schema ids with `21F`
- [x] emit root manifests under `outputs/p21e/...`
- [x] preserve explore-only wording and fail-closed checks

Implementation notes:

- this is the highest-value missing surface in the repository because later `P21e` stages already exist.

Source references:

- [21E-PehnomenonolgyExperiments.md](../experiments/papers/21E-PehnomenonolgyExperiments.md)
- [21F-PhenomenologyExperiments-Log.md](../experiments/papers/21F-PhenomenologyExperiments-Log.md)
- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)

Validation notes:

- `py_compile` + `--help` smoke passed for all five scripts.
- report-only functional smokes passed:
  - `outputs/p21e/S99-smoke-i0-contract-2026-03-13-r1`
  - `outputs/p21e/S99-smoke-i1-determinism-2026-03-13-r1`
  - `outputs/p21e/S99-smoke-i10-addendum-2026-03-13-r1`
- CUDA runtime validation passed via reconstruction wrapper run:
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-baseline-r1`
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-baseline-r2`
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-determinism` (`pair_count=12`, `all_pass=true`)
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e002-cell1-grid` (`row_count=9`, `all_pass=true`)
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e003-cell4-grid` (`row_count=9`, `all_pass=true`)

## 5. Paper 21 From-Zero Wrapper

Status:

- `in_progress`

Deliverable:

- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh`

Checklist:

- [x] define wrapper CLI:
  - `--python-bin`
  - `--cuda-devices`
  - `--run-id`
  - `--out-root`
  - `--from-stage`
  - `--to-stage`
  - `--resume-manifest`
- [x] implement `e001-contract`
- [x] implement `e001-baseline`
- [x] implement `e001-determinism`
- [x] implement `e002`
- [x] implement `e003`
- [x] implement `e004`
- [x] implement `e005`
- [x] implement `e006`
- [x] implement `e007`
- [x] implement `e008`
- [x] implement `e009`
- [x] implement `e010`
- [x] implement `s84`
- [x] implement `e012`
- [x] implement `e013`
- [x] implement `e014-phasea`
- [x] implement `e014-phaseb`
- [x] implement `e015`
- [x] implement `e016`
- [x] implement `e017`
- [x] implement `e018`
- [x] enforce explicit source-root arguments for all later-stage builders
- [x] record authoritative regenerated roots and non-authoritative failed attempts separately
- [ ] update documentation once wrapper is authoritative

Implementation notes:

- the wrapper should be thin orchestration over the bootstrap scripts plus the existing `i4-i11` stage builders.

Source references:

- [21E-PehnomenonolgyExperiments.md](../experiments/papers/21E-PehnomenonolgyExperiments.md)
- [21F-PhenomenologyExperiments-Log.md](../experiments/papers/21F-PhenomenologyExperiments-Log.md)
- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)

Validation notes:

- implemented `experiments/scripts/run_p21e_reconstruction_from_scratch.sh` with explicit stage wiring (`E-001` through `E-018` + `S84`), immutable roots, and JSONL reconstruction state tracking.
- wrapper non-CUDA smoke passed (`e001-contract` only):
  - `experiments/scripts/run_p21e_reconstruction_from_scratch.sh --from-stage e001-contract --to-stage e001-contract --out-root outputs/p21e/S99-smoke-wrapper-e001-only-2026-03-13-r1`
- wrapper CUDA validation run passed for the bootstrap path (`e001-contract` -> `e003`):
  - `experiments/scripts/run_p21e_reconstruction_from_scratch.sh --cuda-devices 0,1,2,3 --from-stage e001-contract --to-stage e003 --out-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1`
  - stage summary: `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_summary.json`
- wrapper stage-wiring smoke passed for new report-only stages (`e016` -> `e018`):
  - `experiments/scripts/run_p21e_reconstruction_from_scratch.sh --from-stage e016 --to-stage e018 --out-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1`
- full-chain wrapper runtime remains pending from the first unresolved CUDA stage break onward (`e007` and downstream).

## 5B. Paper 22 Staged Reconstruction Wrapper

Status:

- `closed (authoritative default-path validation complete)`

Deliverable:

- `experiments/scripts/run_p22_reconstruction_from_scratch.sh`

Checklist:

- [x] define wrapper CLI:
  - `--python-bin`
  - `--cuda-devices`
  - `--run-id`
  - `--out-root`
  - `--from-stage`
  - `--to-stage`
  - `--resume-manifest`
- [x] define minimum authoritative stage graph:
  - `f` (Appendix F-A policy+preview+invariance),
  - `g` (Appendix G-A seedable closure),
  - `h` (Appendix H-A instrumentation closure),
  - `i` (Appendix I-A long-horizon execution),
  - `j` (Appendix J-E long-horizon feedback closure + identity addendum)
- [x] wire explicit root passing for dependency-bound stages (`g5`, `h5`, addendum analyzers)
- [x] enforce immutable root semantics for every stage
- [x] emit reconstruction state + summary artifacts:
  - `reconstruction_state.jsonl`
  - `reconstruction_summary.json`
- [x] preserve authoritative vs probe/non-authoritative accounting separation in wrapper-level summaries
- [x] update reconstruction docs once wrapper is authoritative

Implementation notes:

- decisive scripts already exist (`p22_i7_*`, `p22_j7_*`, addenda); gap is orchestration and dependency wiring, not missing core simulation runners.

Source references:

- [22-NormalFormSparkWitness-GapAndPlan.md](../experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md)
- [22A-NormalFormSparkWitness-ImplementationChecklist.md](../experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md)
- [22D-NormalFormWitness-ExperimentationLog.md](../experiments/papers/22D-NormalFormWitness-ExperimentationLog.md)
- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)

Validation notes:

- implemented `experiments/scripts/run_p22_reconstruction_from_scratch.sh` with staged `e/f/g/h/i/j` orchestration, immutable-root checks, resume-state tracking, and reconstruction summary emission.
- interface checks passed:
  - `bash -n experiments/scripts/run_p22_reconstruction_from_scratch.sh`
  - `experiments/scripts/run_p22_reconstruction_from_scratch.sh --help`
- legacy audit replay validated on a previously recorded immutable root (audit-only; non-canonical for new-machine reconstruction):
  - `outputs/p22/reconstruction-20260324-132956-auth-gpu`
  - reconstructed state summary:
    - `outputs/p22/reconstruction-20260324-132956-auth-gpu/reconstruction_summary.json`
  - repaired/replayed decisive summaries all green (`checks.all_pass=true`):
    - `g/g2-runtime-wiring/reports/p22_g1_runtime_wiring_validation_summary_v1.json`
    - `g/g3-strict-seedable-gate/reports/p22_g2_strict_seedable_gate_validation_summary_v1.json`
    - `g/g4-observer-dual-track/reports/p22_g3_observer_dual_track_validation_summary_v1.json`
    - `i/i2-runtime-wiring/reports/p22_i2_runtime_wiring_validation_summary_v1.json`
    - `j/j5-bounded-feedback/reports/p22_j5_bounded_feedback_execution_runner_summary_v1.json`
    - `j/j6-post-feedback/reports/p22_j6_post_feedback_divergence_validation_summary_v1.json`
    - `j/j7-conservation-observer/reports/p22_j7_conservation_observer_closure_summary_v1.json`
    - `j/j8-identity-impact/reports/p22_j_identity_impact_summary_v1.json`
- remaining caveat is stage `e` dependency sourcing (`--phasec-root`, `--i18-root`) when running `e->j` from scratch.

## 5C. Paper 23 Main Reconstruction Wrapper

Status:

- `closed (wrapper implemented and full-stack replay root recorded)`

Deliverable:

- `experiments/scripts/run_p23_reconstruction_from_scratch.sh`

Checklist:

- [x] define wrapper CLI:
  - `--python-bin`
  - `--run-id`
  - `--out-root`
  - `--from-stage`
  - `--to-stage`
  - `--resume-manifest`
  - `--p22-source-root`
  - `--p22-cuda-devices`
  - `--p22-headless-steps`
  - `--adapt3-p22-root`
  - `--adapt50-p22-root`
  - `--evidence-tier` (`core|closure|extended`)
  - optional identity sidecar args for `P7/P8`
- [x] define minimum main stage graph:
  - `p22-sources` (optional integrated P22 J7 source-root generation),
  - `prelock` (`P1` pre-lock closure),
  - `adapt3` (`P0..P6` + `P1e-v3` + `P1viz-a/b` + `P1f-a/b`),
  - `adapt50` (same stack on interval-50 source root),
  - `cross` (`P1` checkpoint comparison across envelopes)
- [x] encode paper-facing evidence tiers:
  - `core`: `P0..P5`,
  - `closure`: `core + P6` (+ optional `P7/P8`),
  - `extended`: `closure + P1e-v3 + P1viz + P1f + cross`.
- [x] generate per-envelope import plans from provided/generated P22 roots (no hardcoded historical source-root dependency)
- [x] enforce immutable stage roots
- [x] emit reconstruction state + summary artifacts:
  - `reconstruction_state.jsonl`
  - `reconstruction_summary.json`
- [x] keep optional `P7/P8` sidecars explicitly opt-in via identity summary inputs
- [x] update reconstruction instructions with canonical P23 wrapper entrypoint

Implementation notes:

- the wrapper consumes regenerated P22 roots and replays the main Paper-23 stack without requiring historical `S202/S213` root names.
- `P7/P8` remain optional because identity sidecar roots are often produced in separate replay packets.

Validation notes:

- implemented `experiments/scripts/run_p23_reconstruction_from_scratch.sh` with staged orchestration (`prelock/adapt3/adapt50/cross`), generated import plans, immutable-root checks, and reconstruction state tracking.
- interface checks passed:
  - `bash -n experiments/scripts/run_p23_reconstruction_from_scratch.sh`
  - `experiments/scripts/run_p23_reconstruction_from_scratch.sh --help`
- non-GPU smoke passed (`prelock` only):
  - `experiments/scripts/run_p23_reconstruction_from_scratch.sh --from-stage prelock --to-stage prelock --out-root outputs/p23/S999-smoke-p23-reconstruction-prelock-only-2026-03-30-r1`
- full-stack main replay passed (`prelock + adapt3 + adapt50 + cross`):
  - `experiments/scripts/run_p23_reconstruction_from_scratch.sh --out-root outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2`
- `outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/reconstruction_summary.json`

## 5D. Paper 24 From-Zero Reconstruction Wrapper + P25-Ready Packet

Status:

- `open`

Primary deliverable:

- `experiments/scripts/run_p24_reconstruction_from_scratch.sh`

Secondary deliverables:

- `experiments/scripts/p24_build_startup_packet_from_roots.py`
- path-parameterized updates for:
  - `experiments/scripts/p24f_b1_build_integrated_gate_read.py`
  - `experiments/scripts/p24f_b1_build_18_18_internal_dynamics_synthesis.py`
  - `experiments/scripts/p24f_d_build_d0_tuple_ledger.py`
  - `experiments/scripts/p24f_d_build_readback_influence_atlas.py`

Checklist:

- [ ] define wrapper CLI:
  - `--python-bin`
  - `--cuda-devices`
  - `--run-id`
  - `--out-root`
  - `--from-stage`
  - `--to-stage`
  - `--resume-manifest`
  - `--p22-adapt3-root`
  - `--p22-adapt50-root`
  - `--p23-root`
- [x] implement startup-packet generation from supplied roots + computed summary hashes
- [x] implement startup parity checks (`p24_startup_replay_helper.py`) in wrapper flow
- [x] implement smoke-only preflight flow (no full experiment launches):
  - envelope/root consistency validation (`adapt3` vs `adapt50`),
  - command wiring checks (`--help`/syntax) for governed campaign + `24F/24G` scripts,
  - explicit command-plan emission for later full replay.
- [ ] normalize startup-tier root-substring contract for fresh-root reconstruction:
  - current `p24_startup_replay_helper.py` / `run_p24_governed_campaign.py` tier checks require literal root substring `S22` from `experiments/policies/p24/p24_campaign_contract_v1.json`,
  - this fails on valid fresh roots like `S202`/`S213` and currently requires smoke-time tolerance,
  - required fix: replace/relax legacy literal substring rule with reconstruction-safe lineage checks (path+hash/envelope checks) so full preflight passes without tolerance.
- [ ] implement governed campaign replay path for `adapt3` and `adapt50` in campaign mode
- [ ] implement post-run quality checks:
  - `p24_verdict_rederivation_check.py`
  - `p24_log_lint.py`
  - `p24_last_mile_audit.py`
- [ ] implement minimum `24F` replay path on fresh roots:
  - `A2` prepare sweep,
  - `C` prepare+execute sweep,
  - rebuild `B1/C/D` synthesis artifacts from explicit input roots
- [ ] materialize required `24D` anchor-session reconstruction set for `P25*` compatibility:
  - `S185` (`iii1` island/anchor-localized context),
  - `S192` (`cell1` robust comparator lock),
  - `S193` (`iii1` expansion-sensitive slices),
  - `S195` (`s6` sentinel-holdout role),
  - `S198` (`24F-C` selective policy map),
  - `S200` and `S201` (`24F-D` readback-influence atlas + comparator-tightening lock)
  - requirement: reconstructed artifacts must support the same bounded evidence surfaces used by `25H/25I/25J/25K/25L/25O`
- [ ] implement minimum `24G` replay path from explicit input paths:
  - feature datasets,
  - P1/P2 training artifacts (policy-gated)
- [ ] remove historical-root defaults from B1/D synthesis builders or add explicit required input args
- [ ] emit reconstruction state + summary artifacts:
  - `reconstruction_state.jsonl`
  - `reconstruction_summary.json`
- [ ] update reconstruction docs once wrapper is authoritative

Implementation notes:

- non-negotiable: no dependence on preexisting historical `outputs/*` roots in canonical wrapper path.
- this section exists to make `P25*` interpretation reproducible from regenerated `P24` evidence, not to widen claim scope.
- current smoke wrapper tolerates only one known legacy startup parity mismatch:
  - `TIER_REQUIREMENT_FAILED:tier_root_contains:S22`
  - this tolerance is temporary and does not satisfy full reconstruction closeout.

Source references:

- [24A-CoherenceLoops-ImplementationChecklist.md](../experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md)
- [24D-CoherenceLoops-ExperimentationLog.md](../experiments/papers/24D-CoherenceLoops-ExperimentationLog.md)
- [24F-CoherenceLoops-RCSystemPropertiesExploration.md](../experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md)
- [24G-CoherenceLoops-Predictors.md](../experiments/papers/24G-CoherenceLoops-Predictors.md)
- [25P-ConservedIdentity-UsageGuide.md](../experiments/papers/25P-ConservedIdentity-UsageGuide.md)
- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)

Validation notes:

- smoke validation completed (no full campaigns launched):
  - `bash -n experiments/scripts/run_p24_reconstruction_from_scratch.sh`
  - `./venv/bin/python -m py_compile experiments/scripts/p24_build_startup_packet_from_roots.py`
  - `bash experiments/scripts/run_p24_reconstruction_from_scratch.sh --python-bin ./venv/bin/python --out-root outputs/p24/S999-smoke-p24-reconstruction-wrapper-2026-04-16-r2 --p22-adapt3-root outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1 --p22-adapt50-root outputs/p22/S213-e088-i17-appendixje-j7-fielddump-novideo-1000steps-adapt50-2026-03-30-r1 --p23-root outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2`
  - emitted:
    - `outputs/p24/S999-smoke-p24-reconstruction-wrapper-2026-04-16-r2/reconstruction_state.jsonl`
    - `outputs/p24/S999-smoke-p24-reconstruction-wrapper-2026-04-16-r2/reconstruction_summary.json`
    - `outputs/p24/S999-smoke-p24-reconstruction-wrapper-2026-04-16-r2/reports/p24_reconstruction_command_plan_v1.json`
- known blocker recorded:
  - startup parity reports show `all_pass=false` only due to legacy tier rule `TIER_REQUIREMENT_FAILED:tier_root_contains:S22`;
  - envelope/hash/path integrity checks pass;
  - full governed replay should remain blocked on this item until the campaign-contract tier rule is normalized.

## 6. Paper 16 Normalization

Status:

- `open`

Deliverable:

- `experiments/scripts/run_p16_prior_imploder_closure.sh`

Checklist:

- [ ] recover the prior-imploder probe sequence from `16D`
- [ ] normalize inputs / outputs / root contract
- [ ] emit canonical summary artifact and manifest path
- [ ] update reconstruction docs once authoritative

Implementation notes:

- important, but not on the critical path for `P20/P21/P22` closure.

Source references:

- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)

Validation notes:

- pending

## 7. Paper 18 Normalization

Status:

- `open`

Deliverable:

- `experiments/scripts/run_p18_reconstruction_from_scratch.sh`

Checklist:

- [ ] normalize manifest creation
- [ ] normalize explore execution
- [ ] normalize report collection
- [ ] document minimum paper-grade route for reconstruction
- [ ] update reconstruction docs once authoritative

Implementation notes:

- important, but not on the critical path for `P20/P21/P22` closure.

Source references:

- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)
- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)

Validation notes:

- pending

## 8. Documentation Closure

Status:

- `open`

Deliverables:

- updated [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)
- aligned [21E-PehnomenonolgyExperiments.md](../experiments/papers/21E-PehnomenonolgyExperiments.md)
- any additional paper/doc references needed once wrappers are authoritative

Checklist:

- [ ] replace manual stage lists with wrapper entrypoints for `P20`
- [ ] replace manual stage lists with wrapper entrypoints for `P21`
- [ ] add canonical from-zero wrapper entrypoint for `P24`
- [ ] update reconstruction-status labels where gaps are closed
- [ ] keep `21E` evidence-status labels aligned with actual implementation state
- [ ] align `24D/24F/24G` references to the new P24 reconstruction wrapper once implemented
- [ ] add validation / usage notes for new wrappers

Implementation notes:

- documentation should be updated immediately after wrapper completion, not deferred indefinitely.

Source references:

- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)

Validation notes:

- pending

## 9. Absolute-Path Portability Script Updates

Status:

- `open`

Deliverables:

- explicit patch set for path emitters listed below,
- shared path-serialization helper contract for reconstruction-facing scripts,
- validation checks for path portability and hash integrity.

Checklist:

- `high` risk (`Scenario 2A/2B`, path contributes to identity/hash semantics or changes artifact bytes that are later hashed):
- [ ] update `experiments/scripts/run_v17_iteration5_matrix.py`
- [ ] update `experiments/scripts/run_v18_iteration4_matrix.py`
- [ ] update `experiments/scripts/run_p18_campaign.py`
- [ ] update `experiments/scripts/run_p18_nightly_smoke.py`
- [ ] update `experiments/scripts/p21e_i10_interface_sheet_builder.py`
- [ ] update `experiments/scripts/p21e_i11_phasea_definition_builder.py`
- [ ] update `experiments/scripts/p21e_i11_e015_interpretation_builder.py`
- `medium` risk (`Scenario 1`, path references in emitted artifacts; downstream compatibility sensitive):
- [ ] update `simulations/active/simulation-v17-cuda.py`
- [ ] update `simulations/active/simulation-v18-cuda.py`
- [ ] update `simulations/active/simulation-v19-cuda.py`
- [ ] update `simulations/active/simulation-v21-cuda.py`
- [ ] update `experiments/scripts/run_readback_tierB.py`
- [ ] update `experiments/scripts/run_v19_calibration_sweep.py`
- [ ] update `experiments/scripts/build_v19_calibration_bundle.py`
- [ ] update `experiments/scripts/reconcile_v19_twoaxis_calibration.py`
- [ ] update `experiments/scripts/analyze_v19_section4_bundle.py`
- [ ] update `experiments/scripts/run_v19_readback_persistence_controls.py`
- [ ] update `experiments/scripts/run_v18_iter2_value_sweep.py`
- [ ] update `experiments/scripts/run_v18_iter2_candidate_generalization.py`
- [ ] update `experiments/scripts/run_v18_phase_core1_sweep.py`
- [ ] update `experiments/scripts/run_v17_iteration5_p13_p14_compare.py`
- [ ] update `experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py`
- [ ] update `experiments/scripts/p21e_i6_replay_determinism_runner.py`
- [ ] update `experiments/scripts/p21e_i7_stagec_sweep2_runner.py`
- [ ] update `experiments/scripts/p21e_i8_stagec_sweep3_runner.py`
- [ ] update `experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py`
- [ ] update `experiments/scripts/p21e_i10_video_examples_runner.py`
- [ ] add compatibility readers for absolute+relative path fields where needed
- regression checks:
- [ ] fail on new absolute user-local paths in canonical reconstruction outputs
- [ ] fail if canonical reconstruction JSON/MD/CSV artifacts contain user-local absolute roots
- [ ] verify hash/digest stability rules for the `high` risk scripts
- [ ] require repo-relative manifest path keys before finalizing artifact-hash maps

Implementation notes:

- apply path canonicalization in script outputs first, then update hash/projection logic only where required by `Scenario 2A`.
- treat `Scenario 2B` as equally high risk when absolute path text changes the bytes of artifacts that are later hashed by manifests.
- avoid touching historical artifacts; scope is current scripts and future emissions.

Source references:

- [ReconstructionGap-ImplementationPlan.md](ReconstructionGap-ImplementationPlan.md)
- [Experiment-Milestones-ReconstructionIntrsuctions.md](Experiment-Milestones-ReconstructionIntrsuctions.md)

Validation notes:

- pending

## 10. Working Notes

Use this section to record implementation reversals, decisions, or blockers as work proceeds.

- none yet
