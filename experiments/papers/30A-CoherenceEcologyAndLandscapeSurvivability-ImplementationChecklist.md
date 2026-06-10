# Paper 30A - Coherence Ecology and Landscape Survivability Implementation Checklist

Date: 2026-05-18

Companion to:

- `experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md`
- `experiments/papers/30B-CrossPaperRCPropertyAudit.md`
- `experiments/papers/30C-P24P30TransitionSidecar.md`
- `experiments/papers/30D-AbundanceChamberProbeSketch.md`
- `experiments/papers/30E-RCTheoryToV22ProofProgram.md`
- `experiments/papers/30F-P30ExtensionIntegrationNote.md`
- `experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md`
- `experiments/papers/30H-BackwardCompatibleScalarPairFeedbackExtensionPlan.md`
- `experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md`
- `experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md`
- `experiments/papers/29A-LearningAsGeometricAftereffect-ImplementationChecklist.md`
- `experiments/papers/29E-LearningAftereffectHandoff.md`
- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`

## Execution Order

The checklist is numbered by contract surface, not by file-edit order.

Implementation should proceed in this order:

1. Step 1 - define scope and claim boundary.
2. Step 1B - define background-coherence baseline experiment.
3. Step 1C - define background/foreground ratio sweep.
4. Step 1D - estimate selected-shape coherence operating range.
5. Step 1E - test resolution and total-mass dependence.
6. Step 1F - test constant-total-mass cross-resolution behavior.
7. Step 1G - build selected-shape operating-map method for stability search.
8. Step 1H - validate selected-shape prior across seeds and envelopes.
9. Step 2 - inventory existing PDE artifacts for coherence-ecology analysis.
10. Step 2B - inventory PyGRC-informed geometry motifs as design priors.
11. Step 3 - lock support-regime taxonomy.
12. Step 4 - define report contract before analyzer code.
13. Step 5 - implement baseline C-distribution analyzer.
14. Step 6 - run background-coherence baseline comparison.
15. Step 7 - run P29 pressure-branch retrospective ecology audit.
16. Step 8 - run unperturbed landscape survivability audit.
17. Step 9 - run target/null support-regime comparability audit.
18. Step 10 - compare envelope sensitivity.
19. Step 11 - build landscape survivability scorecard.
20. Step 12 - synthesize design rules and handoff.
21. Step 13 - design reservoir/shoulder refinement probe.
22. Step 13B - test weak/separated reservoir and shoulder refinements.
23. Step 13C - test non-destructive refinements on baseline-spill rows.
24. Step 14 - audit condition-specific rescue mechanism.
25. Step 15 - run P29/P30 background-history bridge comparison.
26. Step 16 - run full P29-replay background-control bridge.
27. Step 17 - synthesize background-bridge result and structured-substrate direction.
28. Step 18 - run structured support substrate probe.
29. Step 19 - replicate/audit shifted-pocket-pair support.
30. Step 20 - run matched pulse-profile disentanglement.
31. Step 21 - audit carrier and stimulus compatibility.
32. Step 22 - validate carrier-compatible stimulation.
33. Step 23 - audit carrier specificity across placements and null controls.
34. Step 24 - reclassify existing evidence by envelope regime.
35. Step 25 - run E4 slow-adaptive operating-map refinement.
36. Step 26 - test E4 carrier-compatible stimulation on the selected E4 substrate.
37. Step 27 - run E4 pulse-dose ablation.
38. Step 28 - audit E4 replay evolution and surviving structure.
39. Step 29 - run object-level survivability gate.

Dependency note:

```text
Step 1 -> Step 1B -> Step 1C -> Step 1D -> Step 1E -> Step 1F -> Step 1G -> Step 1H -> Step 2 -> Step 2B -> Step 3 -> Step 4 -> Step 5 -> Step 6 -> Step 7 -> Step 8 -> Step 9 -> Step 10 -> Step 11 -> Step 12 -> Step 13 -> Step 13B -> Step 13C -> Step 14 -> Step 15 -> Step 16 -> Step 17 -> Step 18 -> Step 19 -> Step 20 -> Step 21 -> Step 22 -> Step 23 -> Step 24 -> Step 25 -> Step 26 -> Step 27 -> Step 28 -> Step 29
```

No new simulation campaign should run until Steps 1B, 1C, 1D, 1E, 1F, 1G, 1H, 2, 2B, 3, and 4 are locked.

## Step 1 - Define Scope and Claim Boundary

- [x] Add Paper 30:
  - `experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md`.
- [x] Define Paper 30 as a coherence-ecology and landscape-design paper.
- [x] Tie the motivation to the Paper-29 Step-32 closeout:
  - pressure-scaffold delayed branch was active-null-positive but local-null-blocked.
- [x] State that Paper 30 is diagnostic/design-rules only:
  - no learning claim,
  - no memory claim,
  - no candidate geometric learning claim,
  - no agency claim,
  - no semantic learning claim,
  - no spark/collapse claim,
  - no subjective experience claim.
- [x] Define the central diagnostic target:
  - how `C` distributes,
  - how support is retained or depleted,
  - where support migrates,
  - whether target/null comparisons are support-regime comparable,
  - which landscapes can support later Paper-29-style experiments.

Acceptance:

- Paper 30 must not change runtime semantics, solver behavior, detector thresholds, or claim gates.
- Paper 30 must begin with existing artifacts and design-prior inventory before proposing new simulation changes.
- Paper 30 must not use PyGRC results as PDE evidence.

Current result:

```text
paper_defined
```

## Step 1B - Define Background-Coherence Baseline Experiment

- [x] Define the background-coherence hypothesis:
  - previous PDE-RC runs often start with a localized coherent foreground on an empty or near-empty grid,
  - support depletion, migration, and local-null failure may depend on that empty-background regime,
  - the same foreground shape must be tested under different background coherence levels.
- [x] Define fixed foreground-shape rule:
  - same mask,
  - same shape,
  - same foreground added mass,
  - same runtime envelope,
  - background coherence is the only intentional variable.
- [x] Define initial background regimes:
  - `B0_empty_background`,
  - `B1_matched_background`,
  - `B2_high_background`.
- [x] Define ratio policy:
  - `foreground_to_background_mass_ratio`,
  - `foreground_to_local_background_ratio`,
  - `foreground_contrast_over_background`.
- [x] Select first foreground shape:
  - `shape_id`: `east_organelle_pressure_baffle`,
  - `shape_source`: `source_defined_region_mask`,
  - `source_landscape_primary`: `configs/landscapes/cell-4-stable-withtransit.json`,
  - `source_landscape_clean_comparator`: `configs/landscapes/cell-4-stable.json`,
  - `anchor_mode`: `source_defined_geometry`,
  - `first_pass_profile`: `uniform_region_load`,
  - `foreground_added_mass_policy`: fixed across `B0`, `B1`, and `B2`.
- [x] Check `cell-1*` and `cell-4*` variants in `configs/landscapes`:
  - `cell-4-stable-withtransit` contains the selected baffle and preserves P29 continuity,
  - `cell-4-stable` contains the same baffle primitive and is the clean comparator,
  - `cell-1*` variants do not contain the selected baffle and are simpler control landscapes only,
  - generic `cell-4` and cell-4 S5/S6 bridge variants use different mitochondrion/routing primitives and are not same-shape equivalents.
- [x] Keep secondary foreground candidates deferred:
  - `east_organelle_moderate_membrane`,
  - `evolved_pocket`,
  - `reservoir_buffered_basin`,
  - `widened_corridor_with_side_shoulders`.
- [x] Define blocked interpretations:
  - no learning claim,
  - no aftereffect claim,
  - no claim that high background is better until ecology metrics pass,
  - no comparison across different foreground shapes in the first pass.

Acceptance:

- Step 1B must establish that background coherence is a first-class experimental variable.
- The first Paper-30 run plan must compare the same foreground shape across background regimes before complex new geometry is promoted.

Suggested artifacts:

- `experiments/configs/p30_background_coherence_baseline_policy_v1.json`
- `outputs/p30/step1b-background-coherence-policy-v1/p30_step1b_background_coherence_policy.md`

Current selection:

```text
foreground_shape_selected:
  east_organelle_pressure_baffle

primary_source_landscape:
  configs/landscapes/cell-4-stable-withtransit.json

clean_comparator_landscape:
  configs/landscapes/cell-4-stable.json

selection_reason:
  most audited Paper-29 pressure-scaffold target;
  reconstructable as a source-defined region mask;
  directly tests whether the pressure-scaffold aftereffect failures were partly
  empty-background coherence-ecology effects.

variant_check_result:
  cell-4-stable and cell-4-stable-withtransit share the same selected baffle
  primitive; cell-1 variants do not contain this foreground shape.

deferred_reason:
  evolved pockets are field-derived and background-dependent;
  PyGRC-inspired motifs require translation before they can serve as fixed PDE
  foreground masks.
```

Initial execution note:

```text
step1b_parallel_panel_completed:
  outputs/p30/step1b-background-coherence-baseline-v1/p30_step1b_background_coherence_baseline.md

execution_scope:
  single seed;
  E1 envelope only;
  downsampled field-dump summary;
  ecology observation only.

initial_observation:
  B0 empty background lost selected-foreground support/contrast;
  B1 matched and B2 high background retained or amplified selected-foreground
  contrast in the first pass.

120_step_screening_note:
  outputs/p30/step1b-background-coherence-baseline-v1-120steps/p30_step1b_120step_comparison.md

120_step_observation:
  120 steps detect the early background-regime split, but do not reproduce the
  full 600-step amplification pattern; use 120 steps for screening and longer
  windows for final survivability interpretation.

claim_boundary:
  not a design rule;
  not aftereffect evidence;
  not learning evidence;
  not a P29 G-rung result.
```

## Step 1C - Define Background/Foreground Ratio Sweep

- [x] Define the working design hypothesis:
  - PDE-RC landscapes may need to be shaped modulations inside a coherent field,
  - not isolated coherent foreground objects in empty space.
- [x] Define the sweep axes:
  - background level,
  - foreground/background mass ratio,
  - foreground contrast over local background,
  - foreground added mass,
  - window length.
- [x] Define first ratio grid:
  - background values: `0.00`, `0.025`, `0.05`, `0.10`, `0.25`,
  - foreground deltas: `0.025`, `0.05`, `0.10`,
  - windows: `120` and `600` steps.
- [x] Keep fixed:
  - `shape_id`: `east_organelle_pressure_baffle`,
  - `source_landscape_primary`: `configs/landscapes/cell-4-stable-withtransit.json`,
  - `seed`: `2701` for the first ratio screen,
  - `envelope`: `E1_p21e_dt_drop_adaptive_homeostat_i3`,
  - `first_pass_profile`: `uniform_region_load`.
- [x] Define ranking metrics:
  - foreground contrast retention,
  - target retention ratio,
  - target/background separability,
  - background retention ratio,
  - local-null comparability if null masks are available.
- [x] Define result classes:
  - `empty_island_depletion`,
  - `weak_background_neutral`,
  - `matched_background_supportive`,
  - `strong_background_supportive`,
  - `background_suppresses_foreground`,
  - `ratio_window_sensitive`.
- [x] Define blocked interpretations:
  - no final design rule from one seed,
  - no claim that high background is generally better,
  - no aftereffect or learning claim,
  - no P29 G-rung claim.

Acceptance:

- Step 1C must convert the Step-1B observation into a bounded ratio-sweep policy.
- Step 1C must explicitly separate screening windows from final survivability windows.
- Step 1C must preserve fixed foreground shape while varying only background and foreground contrast parameters.

Suggested artifacts:

- `experiments/configs/p30_background_foreground_ratio_sweep_policy_v1.json`
- `outputs/p30/step1c-background-foreground-ratio-sweep-v1/p30_step1c_ratio_sweep_policy.md`

Current rationale:

```text
Step 1B showed that background coherence is not neutral.

120 steps are sufficient for a fast screen, but 600 steps revealed delayed
amplification that the 120-step panel missed, especially for matched
background.

Step 1C therefore tests foreground/background ratios before Paper 30 promotes
new landscape motifs or Paper 29 reuses empty-grid starts.
```

Initial execution note:

```text
step1c_ratio_sweep_completed:
  outputs/p30/step1c-background-foreground-ratio-sweep-v1/p30_step1c_ratio_sweep_summary.md

120_step_screen:
  15 rows;
  5 background levels by 3 foreground deltas.

600_step_followup:
  top 4 rows from the 120-step screen.

current_best_candidate:
  background_value: 0.25
  foreground_delta: 0.025
  local_foreground_over_background_ratio: 0.10

current_interpretation:
  small shaped foreground modulation on a stronger coherent substrate is the
  best current Paper-30 design hypothesis.

claim_boundary:
  single seed;
  E1 only;
  not a final design rule;
  not aftereffect evidence;
  not learning evidence.
```

## Step 1D - Estimate Selected-Shape Coherence Operating Range

- [x] Define the operating-range question:
  - what absolute background and foreground levels allow the selected shape to retain or amplify contrast,
  - where the same relative contrast fails because the absolute coherence scale is too low or too high.
- [x] Treat ratio as insufficient:
  - `fg/bg` is recorded,
  - but `bg`, `bg+fg`, total mass, and saturation headroom are independent explanatory variables.
- [x] Use the selected fixed shape:
  - `east_organelle_pressure_baffle`,
  - `configs/landscapes/cell-4-stable-withtransit.json`,
  - `uniform_region_load`.
- [x] Define first operating-range grid:
  - background values: `0.15`, `0.20`, `0.25`, `0.30`, `0.35`, `0.40`, `0.45`, `0.50`,
  - local ratios: `0.05`, `0.10`, `0.20`, `0.40`,
  - foreground delta: `background * local_ratio`,
  - window: `600` steps for candidates near the transition,
  - optional `120` step pre-screen only for cost reduction.
- [x] Define operating classes:
  - `underfilled_depletion`,
  - `viable_contrast_support`,
  - `late_amplification`,
  - `overfilled_suppression`,
  - `contrast_reversal`,
  - `saturation_or_clipping_invalid`.
- [x] Define ranking metrics:
  - 600-step foreground contrast retention,
  - 600-step target retention,
  - final target-minus-background contrast,
  - background mean drift,
  - clipping/headroom status.
- [x] Define blocked interpretations:
  - no global operating range for all landscapes,
  - no claim that one ratio is universally optimal,
  - no aftereffect or learning claim,
  - no P29 G-rung claim.

Acceptance:

- Step 1D must identify a bounded candidate operating band for the selected shape or record that the band remains unresolved.
- Step 1D must explicitly report failures caused by absolute scale even when relative ratio is held constant.
- Step 1D must not promote the result beyond `selected_shape_operating_range_candidate`.

Suggested artifacts:

- `outputs/p30/step1d-selected-shape-operating-range-v1/p30_step1d_operating_range_summary.md`
- `outputs/p30/step1d-selected-shape-operating-range-v1/p30_step1d_operating_range_summary.json`

Current rationale:

```text
Step 1C showed that bg=0.25, fg/bg=0.10 supports strong late contrast, while
bg=0.50, fg/bg=0.10 suppresses or reverses contrast.

Therefore relative ratio is not enough. The selected shape has an absolute
coherence-scale operating range that must be estimated before Paper 30 can
produce landscape design rules.
```

Initial execution note:

```text
step1d_operating_range_completed:
  outputs/p30/step1d-selected-shape-operating-range-v1/p30_step1d_operating_range_summary.md

grid:
  8 background values by 4 local ratios;
  32 rows;
  600 steps.

selected_shape_operating_range_candidate:
  viable background band: approximately 0.15-0.30;
  transition/failure near 0.35;
  contrast reversal at 0.40-0.50.

same_ratio_result:
  at local ratio 0.10, backgrounds 0.15-0.30 amplify, while 0.40-0.50 reverse
  contrast.

current_interpretation:
  ratio is insufficient;
  absolute coherence scale controls whether the selected foreground shape is
  supported or swallowed.

claim_boundary:
  selected shape only;
  single seed;
  E1 only;
  not a global design rule.
```

## Step 1E - Test Resolution and Total-Mass Dependence

- [x] Define the resolution/total-mass question:
  - does the selected-shape operating range depend on grid resolution and total coherence mass,
  - or only on per-cell background and foreground/background ratio.
- [x] Hold fixed:
  - `shape_id`: `east_organelle_pressure_baffle`,
  - `local_ratio`: `0.10`,
  - `seed`: `2701`,
  - `envelope`: `E1_p21e_dt_drop_adaptive_homeostat_i3`,
  - `window`: `600` steps.
- [x] Vary:
  - resolution: `128x128`, `256x256`, `512x512`,
  - background values: `0.25`, `0.30`, `0.35`, `0.40`.
- [x] Record:
  - total background mass,
  - mask cell count,
  - foreground added mass,
  - target retention,
  - contrast retention,
  - final foreground/background contrast,
  - artifact/run status.
- [x] Define blocked interpretations:
  - no final scaling law,
  - no global resolution rule,
  - no claim that lower resolution is better,
  - no aftereffect or learning claim.

Acceptance:

- Step 1E must determine whether the selected-shape operating band is stable across resolution or shifts with total coherence mass.
- Rows with successful field dumps but failed post-run animation/export must be marked analyzable but artifact-failed.

Suggested artifacts:

- `outputs/p30/step1e-resolution-total-mass-probe-v1/p30_step1e_resolution_total_mass_summary.md`
- `outputs/p30/step1e-resolution-total-mass-probe-v1/p30_step1e_resolution_total_mass_summary.json`

Initial execution note:

```text
step1e_resolution_total_mass_probe_completed:
  outputs/p30/step1e-resolution-total-mass-probe-v1/p30_step1e_resolution_total_mass_summary.md

current_observation:
  at the same local ratio 0.10, 512x512 fails or reverses contrast around
  bg=0.35-0.40, while 128x128 and 256x256 still retain positive contrast at
  those backgrounds.

current_interpretation:
  operating range depends on resolution/total coherence mass, not just local
  ratio or per-cell background.

claim_boundary:
  selected shape only;
  single seed;
  E1 only;
  no final scaling law.
```

## Step 1F - Test Constant-Total-Mass Cross-Resolution Behavior

- [x] Define the constant-total-mass question:
  - what happens when total background mass and target-added foreground mass are held approximately constant across resolutions,
  - whether this collapses the selected-shape behavior better than matching per-cell background values.
- [x] Hold fixed:
  - `shape_id`: `east_organelle_pressure_baffle`,
  - `local_ratio`: `0.10`,
  - `target total_background_mass`: approximately `13107.2`,
  - `target foreground_added_C_mass`: approximately `5.6-5.7`,
  - `seed`: `2701`,
  - `envelope`: `E1_p21e_dt_drop_adaptive_homeostat_i3`,
  - `window`: `600` steps.
- [x] Vary resolution while scaling per-cell background and foreground delta:
  - `128x128`: `bg=0.80`, `fg=0.080`,
  - `256x256`: `bg=0.20`, `fg=0.020`,
  - `512x512`: `bg=0.05`, `fg=0.005`.
- [x] Record:
  - total background mass,
  - foreground added mass,
  - mask support size,
  - saturation/headroom,
  - target retention,
  - contrast retention,
  - final foreground/background contrast.
- [x] Define blocked interpretations:
  - no final scaling law,
  - no global resolution rule,
  - no claim that constant total mass is sufficient,
  - no aftereffect or learning claim.

Acceptance:

- Step 1F must determine whether matching total mass makes cross-resolution behavior comparable.
- If matching total mass forces a low-resolution row into saturation or overfilled background, that must be treated as part of the result, not discarded.
- Step 1F must distinguish total-mass matching from per-cell operating range.

Suggested artifacts:

- `outputs/p30/step1f-constant-total-mass-resolution-probe-v1/p30_step1f_constant_total_mass_resolution_summary.md`
- `outputs/p30/step1f-constant-total-mass-resolution-probe-v1/p30_step1f_constant_total_mass_resolution_summary.json`

Initial execution note:

```text
step1f_constant_total_mass_resolution_probe_completed:
  outputs/p30/step1f-constant-total-mass-resolution-probe-v1/p30_step1f_constant_total_mass_resolution_summary.md

current_observation:
  holding total background mass and target-added foreground mass approximately
  constant does not make 128x128, 256x256, and 512x512 behave equivalently.

row_summary:
  128x128 required bg=0.80 and ended with negative final contrast;
  256x256 used bg=0.20 and produced the strongest positive final contrast;
  512x512 used bg=0.05 and retained only weak positive final contrast.

current_interpretation:
  total mass alone is insufficient. Operating range must combine total mass,
  per-cell background, foreground delta, local ratio, mask support, resolution,
  and saturation/headroom.

claim_boundary:
  selected shape only;
  single seed;
  E1 only;
  no final scaling law.
```

## Step 1G - Build Selected-Shape Operating-Map Method For Stability Search

- [x] Define why Steps 1B-1F are methodological:
  - later stability depends on the background/foreground/resolution regime,
  - individual high-scoring rows are not directly comparable unless their ecology coordinates are comparable,
  - stability search must use an operating map, not isolated row selection.
- [x] Define operating-map coordinates:
  - `shape_id`,
  - `resolution`,
  - `mask_support_size`,
  - `per_cell_background`,
  - `foreground_delta`,
  - `local_foreground_background_ratio`,
  - `total_background_mass`,
  - `foreground_added_mass`,
  - `saturation_headroom`,
  - `runtime_envelope`,
  - `window_length`,
  - `sampled_window_policy`.
- [x] Define outcome labels:
  - `underfilled_depletion`,
  - `viable_support`,
  - `late_amplification`,
  - `transition_band`,
  - `overfilled_suppression`,
  - `contrast_reversal`,
  - `clipping_invalid`,
  - `resolution_shifted_regime`,
  - `total_mass_matched_but_local_regime_changed`.
- [x] Define stability-search candidate classes:
  - `stable_candidate_core`: consistently positive retention and contrast inside a viable band,
  - `transition_candidate`: near the boundary and useful for failure-mode analysis,
  - `suppression_candidate`: overfilled or contrast-reversed, useful as a negative control,
  - `incomparable_candidate`: high score but different ecological coordinates from the intended comparison.
- [x] Define required outputs:
  - table of all Step 1B-1F rows in the same coordinate schema,
  - grouped slices by local ratio, total mass, and resolution,
  - selected candidate bands for future survivability/stability search,
  - explicit non-comparable row warnings.
- [x] Define lane-audit requirement:
  - aggregate retention/contrast statistics are insufficient for stability search,
  - every selected viable, transition, spill, or suppression row needs qualitative lane inspection,
  - lane inspection must use sampled field snapshots and masks, not only summary metrics.
- [x] Define lane classes:
  - `inflow_lane`: coherence enters or accumulates near the authored structure,
  - `target_lane`: coherence remains distributed across the authored mask,
  - `spill_lane`: coherence exits the target into background or competing channels,
  - `basin_bottom_lane`: coherence collapses into a narrow pocket while broader authored support depletes,
  - `null_comparator_lane`: local/active nulls occupy the same or different support lane.
- [x] Define lane-audit questions:
  - why does a row spill,
  - why does a row suppress foreground contrast,
  - why does a middle-band row support the foreground,
  - whether the apparent stable area is authored-mask-wide or only a smaller evolved pocket,
  - whether nulls are comparable lanes or different support regimes.
- [x] Define blocked interpretations:
  - no final design rule,
  - no global scaling law,
  - no claim that one resolution or mass normalization is generally best,
  - no aftereffect or learning claim.

Acceptance:

- Step 1G must convert Step 1B-1F from exploratory probes into a reusable operating-map method.
- Future stability searches must select candidates by ecological regime class, not only by largest target-retention or contrast-retention value.
- Step 1G must require lane-level inspection before calling any band stable, spilling, suppressing, or "good middle."
- Step 1G must preserve the distinction between selected-shape evidence and general landscape-design rules.

Suggested artifacts:

- `outputs/p30/step1g-selected-shape-operating-map-v1/p30_step1g_operating_map.md`
- `outputs/p30/step1g-selected-shape-operating-map-v1/p30_step1g_operating_map.json`

Initial execution note:

```text
step1g_operating_map_completed:
  outputs/p30/step1g-selected-shape-operating-map-v1/p30_step1g_operating_map.md

rows_analyzed:
  80 existing Step 1B-1F field-dump rows.

lane_class_counts:
  viable_target_lane: 11
  weak_positive_or_transition: 6
  target_depletion: 32
  spill_or_background_lane_competition: 15
  suppression_or_contrast_reversal: 14
  basin_bottom_concentration: 2

stability_search_class_counts:
  stable_candidate_core: 11
  transition_candidate: 38
  suppression_candidate: 29
  pocket_candidate_requires_separate_tracking: 2

current_good_middle:
  mostly 512x512 bg=0.25-0.30 rows, plus 256x256 bg=0.30.

current_spill_signature:
  positive target contrast but near-ring coherence becomes too competitive with
  the target.

current_suppression_signature:
  high-background rows around bg=0.45-0.50 and matched-total-mass 128x128
  bg=0.80 lose or reverse foreground contrast.

current_pocket_signature:
  bg=0.30 with higher ratios retains positive contrast but concentrates into a
  smaller substructure and requires separate pocket tracking.

claim_boundary:
  coarse lane audit only;
  selected shape only;
  single seed;
  E1 only;
  no final design rule.
```

Step 1* series closeout:

```text
step1_series_current_result:
  coherence stability is an operating-regime problem, not a single-ratio,
  total-mass, or aggregate-statistics problem.

selected_shape_search_prior:
  primary: 512x512 bg=0.25-0.30
  secondary: 256x256 bg=0.30

prediction_boundary:
  this is not a universal setup for all landscapes.
  It is a selected-shape prior and a workflow for reducing the search space.

required_use_for_new_landscapes:
  extract shape/mask-support descriptors;
  start near comparable operating-regime priors;
  run a compact calibration panel;
  audit target, near-ring, far-background, spill, and pocket lanes;
  classify stability only after lane evidence is checked.

blocked_shortcut:
  do not choose future landscape settings by largest target-retention or
  contrast-retention score alone.
```

Step 1* and Step 1H closeout:

```text
remaining_boundaries_after_step1h:
  cross-landscape prediction is not validated;
  final landscape design rules are not established;
  full qualitative/visual lane review is still needed for any promoted
  stability candidate.

validated_scope:
  multi-seed robustness is established only for the selected
  east_organelle_pressure_baffle prior;
  E0/E1/E2/E3/E4 envelope portability is established only as an initial
  selected-shape screen;
  no cross-landscape or cross-shape generalization is licensed.

resolved_by_step1_series_before_step1h:
  selected-shape operating-regime method;
  initial good-middle prior;
  suppression/spill/pocket failure-mode taxonomy;
  requirement that future stability search use operating-map plus lane audit.

resolved_by_step1h:
  initial seed/envelope robustness screen for the selected baffle;
  evidence that bg=0.25 ratio=0.10 remains positive across tested
  seeds/envelopes;
  evidence that bg=0.45 ratio=0.10 is not a universal suppression comparator
  and can become viable under fixed or slow-adaptive envelopes.
```

## Step 1H - Validate Selected-Shape Prior Across Seeds and Envelopes

- [x] Define the robustness question:
  - does the selected-shape good-middle prior survive across seeds,
  - does it survive across E0/E1/E2/E3/E4 envelope changes,
  - does the suppression comparator remain a failure comparator across the same conditions.
- [x] Define compact validation panel:
  - `shape_id`: `east_organelle_pressure_baffle`,
  - resolution: `512x512`,
  - window: `600` steps,
  - seeds: `2701`, `2702`, `2703`,
  - envelopes: `E0_p26g_fixed_baseline`, `E1_p21e_dt_drop_adaptive_homeostat_i3`, `E2_adaptive_i3_homeostat_off`, `E3_fixed_domain_homeostat_on`, `E4_p21e_adaptive_homeostat_i50_counterexample`.
- [x] Define compared settings:
  - `good_middle_bg0p25_ratio0p10`: `bg=0.25`, `fg=0.025`,
  - `suppression_bg0p45_ratio0p10`: `bg=0.45`, `fg=0.045`.
- [x] Record:
  - per-row target retention,
  - final target/background contrast,
  - near-ring/target ratio,
  - lane class,
  - seed consistency,
  - envelope consistency.
- [x] Define pass/hold rules:
  - good-middle is robust only if most seed/envelope rows retain positive contrast and avoid spill/suppression classes,
  - suppression comparator is robust only if most rows remain suppressed, contrast-reversed, or target-depleted,
  - mixed envelope outcomes must be reported as envelope-sensitive, not failed.
- [x] Define blocked interpretations:
  - no universal setup,
  - no cross-landscape prediction,
  - no final design rule,
  - no aftereffect or learning claim.

Acceptance:

- Step 1H must resolve whether the selected-shape prior has initial multi-seed and envelope portability support.
- Step 1H must not promote the prior beyond `selected_shape_robustness_candidate`.
- If envelopes differ materially, Step 1H must report envelope-specific operating regimes.

Suggested artifacts:

- `outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.md`
- `outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.json`

Execution note:

```text
step1h_execution_status:
  completed_gpu_only_rerun.

execution_boundary:
  initial sandbox launch was interrupted before completion because GPU compute
  visibility was not confirmed; the partial artifacts were not used.

validated_rerun:
  rerun outside sandbox with confirmed CUDA process visibility;
  30/30 rows completed;
  summary generated from field dumps.

evidence_artifacts:
  outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.md
  outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.json

result:
  good_middle_bg0p25_ratio0p10:
    n: 15
    positive_final_contrast: 15/15
    viable_target_lane: 8/15
    suppression_or_reversal: 0/15
    mean_final_contrast: 0.18513
    mean_target_retention: 3.347

  suppression_bg0p45_ratio0p10:
    n: 15
    positive_final_contrast: 9/15
    viable_target_lane: 6/15
    suppression_or_reversal: 6/15
    mean_final_contrast: 0.29522
    mean_target_retention: 2.281

interpretation:
  bg=0.25 ratio=0.10 is a selected-baffle robustness candidate across the
  tested seeds/envelopes because it remains positive in all rows and never
  becomes suppression/reversal.

  bg=0.45 ratio=0.10 is not a universal suppression comparator. It suppresses
  under E1/E2 adaptive-i3 rows, but can become viable under E0/E3 fixed-domain
  and E4 adaptive-i50 conditions.

claim_boundary:
  selected baffle only;
  no cross-landscape prediction;
  no final design rule;
  no aftereffect claim;
  no learning claim.
```

## Step 2 - Inventory Existing PDE Artifacts

- [x] Inventory Paper-30 Step-1 operating-regime artifacts:
  - Step 1B background-coherence baseline artifacts,
  - Step 1C/1D/1E ratio and operating-range artifacts,
  - Step 1F constant-total-mass cross-resolution artifacts,
  - Step 1G operating-map artifacts,
  - Step 1H seed/envelope robustness artifacts.
- [x] Inventory P29 pressure-branch artifacts:
  - Step 26 delayed-window probe artifacts,
  - Step 27 structure-tracking gate artifacts,
  - Step 28 tracked delayed replay artifacts,
  - Step 29 local-null audit artifacts,
  - Step 31 structured candidate rerun artifacts.
- [x] Inventory P26H/P28 ecology-relevant artifacts:
  - `cell_4_stable_withtransit`,
  - E0/E1/E2/E3/E4 envelope examples where field dumps exist,
  - stable controls with usable `C` snapshots,
  - any field dumps containing masks or region references.
- [x] Record artifact fields:
  - `artifact_id`,
  - path,
  - source family,
  - seed,
  - envelope,
  - step count,
  - available `C` snapshots,
  - available masks,
  - available null masks,
  - available flux/readback,
  - native or downsampled status,
  - resolution,
  - cadence,
  - limitations.
- [x] Record operating-regime fields where available:
  - `per_cell_background`,
  - `foreground_delta`,
  - `local_foreground_background_ratio`,
  - `total_background_mass`,
  - `foreground_added_mass`,
  - `mask_support_size`,
  - `lane_class`,
  - `stability_search_class`,
  - `runtime_envelope`.
- [x] Mark artifacts that can support:
  - D0 whole-field accounting,
  - D1 regional retention,
  - D2 support migration,
  - D3 basin-bottom concentration,
  - D4 null comparability.

Acceptance:

- Step 2 emits a machine-readable inventory of existing PDE artifacts.
- Missing field dumps or masks are recorded as `unavailable`, not failed.
- No new simulations are requested by Step 2.
- Step 2 must mark Step-1H rows as selected-shape evidence only, not
  cross-landscape design rules.

Suggested artifacts:

- `experiments/configs/p30_existing_artifact_inventory_v1.json`
- `outputs/p30/step2-existing-artifact-inventory-v1/p30_step2_existing_artifact_inventory.md`

Current result:

```text
step2_status:
  existing_artifact_inventory_complete_no_new_simulations

artifacts_indexed:
  total: 20
  p30_step1_operating_regime_artifacts: 8
  p29_pressure_branch_artifacts: 5
  p28_ecology_relevant_artifacts: 4
  p26h_envelope_config_summaries: 3

p30_operating_rows_indexed:
  163

lane_class_counts:
  basin_bottom_concentration: 2
  spill_or_background_lane_competition: 25
  suppression_or_contrast_reversal: 20
  target_depletion: 32
  viable_target_lane: 25
  weak_positive_or_transition: 6

stability_search_class_counts:
  incomparable_candidate: 6
  pocket_candidate_requires_separate_tracking: 2
  stable_candidate_core: 19
  suppression_candidate: 45
  transition_candidate: 38

evidence_artifacts:
  experiments/configs/p30_existing_artifact_inventory_v1.json
  outputs/p30/step2-existing-artifact-inventory-v1/p30_step2_existing_artifact_inventory.json
  outputs/p30/step2-existing-artifact-inventory-v1/p30_step2_existing_artifact_inventory.md

claim_boundary:
  inventory only;
  no new simulations;
  no learning claim;
  no aftereffect claim;
  no candidate geometric learning claim;
  no cross-landscape design rule from Step-1 selected-baffle rows.
```

## Step 2B - Inventory PyGRC-Informed Geometry Motifs

- [x] Inventory PyGRC N04 large-shock absorber geometry:
  - source: `2026-05-N04-grc9v3-movement-ladders`,
  - motif: `reservoir_buffered_basin`,
  - PDE hypothesis: central source capacity plus side reservoirs may prevent authored-mask depletion.
- [x] Inventory PyGRC N04 absorber-informed widened corridor:
  - motif: `widened_corridor_with_side_shoulders`,
  - PDE hypothesis: broad channels with shoulder buffers may retain support better than thin corridors.
- [x] Inventory PyGRC N03 polarized basin loop / self-rearming packet loop:
  - motif: `closed_loop_source_sink_return`,
  - PDE hypothesis: source-aspect, sink-aspect, and return channel may reduce one-way drainage.
- [x] Inventory PyGRC N04 S3 grid series:
  - motif: `fixed_2d_composed_gate`,
  - PDE hypothesis: branch/gate structures may be useful after simpler retention motifs pass.
- [x] Record the negative PyGRC lesson:
  - N03 conductance-corridor diagnostics did not create role-gated loop evidence,
  - corridor/conductance shape alone must not be treated as sufficient.
- [x] For every motif, record:
  - `motif_id`,
  - source experiment,
  - source artifact path,
  - source claim ceiling,
  - source boundary,
  - PDE translation hypothesis,
  - expected support regime,
  - expected failure mode,
  - candidate priority,
  - blocked interpretations.
- [x] Record required PDE calibration before motif promotion:
  - closest Step-1 operating-regime prior,
  - required bg/fg/resolution calibration panel,
  - required lane audit,
  - required envelope check.

Acceptance:

- PyGRC motifs are recorded as design priors only.
- Step 2B must not emit PDE D-rungs.
- Step 2B must not imply that PyGRC behavior transfers to PDE-RC.
- No PyGRC-informed motif may bypass the Step-1 operating-regime calibration
  requirement.

Suggested artifacts:

- `experiments/configs/p30_pygrc_geometry_motif_inventory_v1.json`
- `outputs/p30/step2b-pygrc-geometry-motifs-v1/p30_step2b_pygrc_geometry_motifs.md`

Current result:

```text
step2b_status:
  pygrc_motif_inventory_complete_design_priors_only

motifs:
  1. reservoir_buffered_basin
     source_ceiling: large_shock_absorber_same_family_recovery_candidate
     PDE use: retained scaffold support with buffered basin capacity

  2. widened_corridor_with_side_shoulders
     source_ceiling: corridor_capacity_requirement_design_prior
     PDE use: broad channel with shoulders or spill-competition test

  3. closed_loop_source_sink_return
     source_ceiling: native_lgrc9v3_packet_loop_branch_reproduced
     PDE use: closed-loop / return-channel support ecology

  4. fixed_2d_composed_gate
     source_ceiling: s3_grid_integrated_2d_composed_gate_candidate
     PDE use: deferred multi-lane gate after simpler motifs pass

negative_lesson:
  corridor/conductance shape alone must not be treated as sufficient.
  N04 high-shock corridor behavior was capacity-limited, and N03
  conductance-corridor diagnostics did not create role-gated loop evidence.

evidence_artifacts:
  experiments/configs/p30_pygrc_geometry_motif_inventory_v1.json
  outputs/p30/step2b-pygrc-geometry-motifs-v1/p30_step2b_pygrc_geometry_motifs.json
  outputs/p30/step2b-pygrc-geometry-motifs-v1/p30_step2b_pygrc_geometry_motifs.md

claim_boundary:
  design priors only;
  no PDE D-rung;
  no aftereffect claim;
  no learning claim;
  no PyGRC-to-PDE evidence transfer.
```

Initial priority:

```text
1. reservoir_buffered_basin
2. widened_corridor_with_side_shoulders
3. closed_loop_source_sink_return
4. fixed_2d_composed_gate
```

## Step 3 - Lock Support-Regime Taxonomy

- [x] Define support-regime labels:
  - `retained_scaffold_support`,
  - `basin_bottom_concentration`,
  - `evaporated_or_depleted_scaffold`,
  - `migrated_support`,
  - `diffuse_background`,
  - `foreground_island_support`,
  - `matched_background_support`,
  - `background_dominated_support`,
  - `support_regime_unresolved`.
- [x] Define target/null relation labels:
  - `same_support_regime`,
  - `different_support_regime`,
  - `support_regime_unresolved`,
  - `local_null_same_regime`,
  - `local_null_different_regime`,
  - `active_null_comparable`,
  - `active_null_not_comparable`.
- [x] Define operating-lane labels:
  - `viable_target_lane`,
  - `spill_or_background_lane_competition`,
  - `suppression_or_contrast_reversal`,
  - `target_depletion`,
  - `basin_bottom_concentration`,
  - `weak_positive_or_transition`,
  - `pocket_candidate_requires_separate_tracking`.
- [x] Define stability-search labels:
  - `stable_candidate_core`,
  - `transition_candidate`,
  - `suppression_candidate`,
  - `pocket_candidate_requires_separate_tracking`,
  - `incomparable_candidate`.
- [x] Define assignment rules for each label.
- [x] Define evidence metrics required for each label:
  - mass fraction,
  - retention ratio,
  - depletion ratio,
  - top-k support fraction,
  - centroid migration,
  - pocket overlap,
  - target/null area ratio,
  - target/null mass ratio.
- [x] Define ambiguity policy:
  - unresolved cases emit `support_regime_unresolved`,
  - ambiguous nulls cannot promote local-specificity claims.
- [x] Define blocked interpretations:
  - no label implies learning,
  - no label implies memory,
  - no label implies functional retuning,
  - no label implies candidate geometric learning.

Acceptance:

- Support-regime labels can be assigned or withheld mechanically from reported metrics.
- Target/null comparisons must include `same_support_regime`, `different_support_regime`, or `support_regime_unresolved`.
- The taxonomy must distinguish support-regime labels from operating-regime
  lane labels. A row can be positive but still spill/background-competitive.

Suggested artifacts:

- `experiments/configs/p30_support_regime_taxonomy_v1.json`

Current result:

```text
step3_status:
  support_regime_taxonomy_locked_no_evidence_emitted

taxonomy_namespaces:
  support_regimes: 9
  operating_lane_classes: 7
  stability_search_classes: 5
  target_null_relations: 7

ambiguity_policy:
  missing required metrics emit unresolved, not failed;
  ambiguous nulls cannot promote local-specificity claims;
  positive target lane does not imply retained scaffold support;
  high target retention does not imply stability without lane audit;
  envelope-conditioned rows must not collapse into universal support/suppression labels.

evidence_artifacts:
  experiments/configs/p30_support_regime_taxonomy_v1.json
  outputs/p30/step3-support-regime-taxonomy-v1/p30_step3_support_regime_taxonomy.json
  outputs/p30/step3-support-regime-taxonomy-v1/p30_step3_support_regime_taxonomy.md

claim_boundary:
  taxonomy only;
  no new simulations;
  no D-rung emitted;
  no aftereffect claim;
  no learning claim.
```

## Step 4 - Define Report Contract

- [x] Add a versioned report schema:
  - suggested path: `experiments/schemas/p30_coherence_ecology_report_schema_v1.json`.
- [x] Define top-level fields:
  - `schema_id`,
  - `schema_version`,
  - `paper_id`,
  - `report_id`,
  - `generated_at_utc`,
  - `artifact_inventory_ref`,
  - `source_family`,
  - `seed`,
  - `envelope`,
  - `resolution`,
  - `cadence`,
  - `operating_regime_inputs`,
  - `lane_class`,
  - `stability_search_class`,
  - `diagnostic_ladder_status`,
  - `blocked_claims`.
- [x] Define D-rung sections:
  - `D0_whole_field_C_accounting`,
  - `D1_regional_retention`,
  - `D2_support_migration`,
  - `D3_basin_bottom_concentration`,
  - `D4_null_comparability`,
  - `D5_landscape_survivability`,
  - `D6_envelope_sensitivity`,
  - `D7_design_rule_inputs`.
- [x] Define operating-regime inputs:
  - `per_cell_background`,
  - `foreground_delta`,
  - `local_foreground_background_ratio`,
  - `total_background_mass`,
  - `foreground_added_mass`,
  - `mask_support_size`,
  - `runtime_envelope`,
  - `window_length`.
- [x] Define status vocabulary:
  - `emitted`,
  - `unavailable`,
  - `blocked`,
  - `failed`,
  - `diagnostic_only`.
- [x] Require blocked claims in every report:
  - learning,
  - memory,
  - candidate geometric learning,
  - agency,
  - spark/collapse,
  - subjective experience,
  - global landscape quality ranking.
- [x] Add schema fixture and validator test.

Acceptance:

- The report schema must represent unavailable/blocked evidence as first-class output.
- A report must be valid when only D0/D1 are available.
- A report must be invalid if it omits blocked claims.
- A report must not infer stability from target retention or contrast alone;
  lane class and operating-regime inputs must be represented when available.

Suggested artifacts:

- `experiments/schemas/p30_coherence_ecology_report_schema_v1.json`
- `experiments/fixtures/p30_coherence_ecology_report_fixture_v1.json`
- `tests/test_p30_coherence_ecology_report_schema.py`

Current result:

```text
step4_status:
  p30_report_contract_locked

contract_artifacts:
  schema: experiments/schemas/p30_coherence_ecology_report_schema_v1.json
  fixture: experiments/fixtures/p30_coherence_ecology_report_fixture_v1.json
  validator: experiments/scripts/p30_coherence_ecology_report_contract.py
  tests: tests/test_p30_coherence_ecology_report_schema.py
  summary_json: outputs/p30/step4-report-contract-v1/p30_step4_report_contract_summary.json
  summary_md: outputs/p30/step4-report-contract-v1/p30_step4_report_contract_summary.md
  summary_config: experiments/configs/p30_step4_report_contract_summary_v1.json

validated:
  D0/D1-only partial reports are valid;
  unavailable and blocked evidence are first-class;
  all D0-D7 rungs must be represented;
  emitted rungs require evidence references;
  unavailable/blocked/failed rungs require reason codes or missing requirements;
  D4 cannot emit while target/null relation is unresolved;
  D5 cannot emit from retention or contrast alone;
  mandatory blocked claims cannot be omitted;
  claim ceiling remains diagnostic_coherence_ecology_only.

blocked_by_contract:
  learning;
  memory;
  candidate_geometric_learning;
  agency;
  spark_or_collapse;
  subjective_experience;
  global_landscape_quality_ranking.
```

## Step 5 - Implement Baseline C-Distribution Analyzer

- [x] Add a read-only analyzer for existing `C` snapshots and masks.
- [x] Compute whole-field metrics:
  - `whole_field_C_mass`,
  - `whole_field_C_mean`,
  - `whole_field_C_max`,
  - `whole_field_C_entropy`,
  - `whole_field_C_gini_or_concentration`,
  - `finite_C_fraction`.
- [x] Compute regional metrics:
  - `region_C_mass`,
  - `region_C_mass_fraction`,
  - `region_C_mean`,
  - `region_C_max`,
  - `region_retention_ratio`,
  - `region_depletion_ratio`,
  - `region_top_k_C_fraction`,
  - `region_centroid_of_C`,
  - `region_support_area_above_threshold`.
- [x] Compute pocket/migration metrics:
  - `top_k_pocket_centroid`,
  - `top_k_pocket_area`,
  - `top_k_pocket_overlap_with_authored_mask`,
  - `best_match_pocket_overlap`,
  - `best_match_pocket_signature_distance`,
  - `support_migration_distance`.
- [x] Compute background-regime metrics:
  - `background_C_mass`,
  - `foreground_added_C_mass`,
  - `foreground_to_background_mass_ratio`,
  - `foreground_to_local_background_ratio`,
  - `background_uniformity_or_gradient`,
  - `foreground_contrast_over_background`,
  - `background_retention_ratio`,
  - `foreground_contrast_retention_ratio`.
- [x] Compute lane-audit helper metrics:
  - `near_ring_to_target_final_ratio`,
  - `target_centroid_shift`,
  - `target_top_k_over_mean`,
  - `far_background_final_mean`,
  - `lane_class`,
  - `stability_search_class`.
- [x] Label native/downsampled status for every input.
- [x] Treat missing snapshots/masks as unavailable.

Acceptance:

- Analyzer can emit D0-D3 for at least one existing P29 artifact.
- Analyzer does not modify simulator code.
- Analyzer does not emit learning or aftereffect language.
- Analyzer must preserve the Step-1G/1H boundary: lane classes are diagnostic
  search labels, not final design rules.

Suggested artifacts:

- `experiments/scripts/p30_compute_coherence_ecology.py`
- `outputs/p30/step5-baseline-c-distribution-v1/`

Current result:

```text
step5_status:
  baseline_C_distribution_analyzer_emits_D0_D3_diagnostics_only

analyzer_artifacts:
  analyzer: experiments/scripts/p30_analyze_step5_c_distribution.py
  tests: tests/test_p30_step5_c_distribution_analyzer.py
  report_dir: outputs/p30/step5-baseline-c-distribution-v1/reports/
  summary_json: outputs/p30/step5-baseline-c-distribution-v1/p30_step5_baseline_c_distribution_summary.json
  summary_md: outputs/p30/step5-baseline-c-distribution-v1/p30_step5_baseline_c_distribution_summary.md
  summary_config: experiments/configs/p30_step5_baseline_c_distribution_summary_v1.json

reports_emitted:
  110

skipped_inputs:
  3 dry-run manifests without field dumps

lane_class_counts:
  basin_bottom_concentration: 2
  spill_or_background_lane_competition: 25
  suppression_or_contrast_reversal: 20
  target_depletion: 32
  viable_target_lane: 25
  weak_positive_or_transition: 6

stability_search_class_counts:
  incomparable_candidate: 6
  pocket_candidate_requires_separate_tracking: 2
  stable_candidate_core: 19
  suppression_candidate: 45
  transition_candidate: 38

boundary:
  D0-D3 emitted as baseline C-distribution diagnostics only;
  D4-D7 remain unavailable;
  D0-D3 reports are not survivability claims;
  no learning, aftereffect, or global landscape-quality claim emitted.
```

## Step 6 - Run Background-Coherence Baseline Comparison

- [x] Consume the completed Step-1B through Step-1H evidence before running
  any additional baseline simulation.
- [x] Analyze the selected foreground under:
  - `B0_empty_background`,
  - `B1_matched_background`,
  - `B2_high_background`.
- [x] Keep foreground mass, shape, envelope, cadence, and duration fixed.
- [x] Compute D-rung status for each background regime:
  - D0-D3 emitted from Step-5 report metrics,
  - D4 null comparability remains unavailable,
  - D5 survivability remains unavailable.
- [x] Include Step-1H seed/envelope robustness rows as scoped evidence:
  - `good_middle_bg0p25_ratio0p10`,
  - `suppression_bg0p45_ratio0p10`.
- [x] Classify result:
  - `background_empty_only`,
  - `background_matched_supportive`,
  - `background_high_supportive`,
  - `background_high_suppresses_foreground`,
  - `background_regime_sensitive`,
  - `background_regime_invariant`.
- [x] Record the Step-1H correction:
  - `bg=0.25 ratio=0.10` is a selected-baffle robustness candidate,
  - `bg=0.45 ratio=0.10` is envelope-conditioned and not a universal
    suppression comparator.
- [x] Decide whether future Paper-30 and Paper-29 tests should avoid empty-grid starts.

Acceptance:

- Step 6 must determine whether background coherence materially changes support retention, migration, concentration, or null comparability.
- Step 6 emits no aftereffect or learning claim.
- Step 6 must not reclassify high-background rows as generally suppressive
  without envelope-specific evidence.

Suggested artifacts:

- `outputs/p30/step6-background-coherence-baseline-v1/p30_step6_background_coherence_baseline.md`
- `outputs/p30/step6-background-coherence-baseline-v1/p30_step6_background_coherence_baseline.json`

Current result:

```text
step6_status:
  background_regime_sensitive_support_ecology

artifacts:
  analyzer: experiments/scripts/p30_build_step6_background_coherence_baseline.py
  tests: tests/test_p30_step6_background_baseline.py
  summary_json: outputs/p30/step6-background-coherence-baseline-v1/p30_step6_background_coherence_baseline.json
  summary_md: outputs/p30/step6-background-coherence-baseline-v1/p30_step6_background_coherence_baseline.md
  summary_config: experiments/configs/p30_step6_background_coherence_baseline_v1.json

baseline_B0_B1_B2:
  B0_empty_background:
    lane: target_depletion
    target_retention: 0.3857
    final_contrast: 0.0006
  B1_matched_background:
    lane: weak_positive_or_transition
    target_retention: 1.8121
    final_contrast: 0.0061
  B2_high_background:
    lane: spill_or_background_lane_competition
    target_retention: 2.5648
    final_contrast: 0.1443

classification:
  background_empty_only_not_supported;
  background_matched_supportive;
  background_high_supportive;
  background_high_spill_competition;
  background_regime_sensitive.

step1h_correction:
  bg=0.25 ratio=0.10 is a selected-baffle robustness candidate;
  bg=0.45 ratio=0.10 is envelope-conditioned and not a universal
  suppression comparator.

boundary:
  D4 null comparability remains unavailable;
  D5 survivability remains unavailable;
  empty-grid starts should not be the default substrate for future
  Paper-29-style tests;
  no aftereffect, learning, survivability, or global landscape-quality claim.
```

## Step 7 - Run P29 Pressure-Branch Retrospective Ecology Audit

- [x] Run the Step-5 analyzer discipline on P29 pressure-branch artifacts.
- [x] Compare authored target masks against evolved pockets.
- [x] Compare target masks against shifted/local nulls.
- [x] Compare target masks against active nulls where artifacts allow.
- [x] Determine whether shifted/local nulls were sampling:
  - same support regime,
  - stronger support pocket,
  - different support regime,
  - unresolved regime.
- [x] Reinterpret the Step-31 local-null failure through C-support metrics.

Acceptance:

- Step 7 explains whether the P29 pressure branch was local-null-blocked because of support-regime comparability, support migration, or unresolved artifact limits.
- Step 7 must not revise P29 into a learning claim.

Suggested artifacts:

- `outputs/p30/step7-p29-pressure-ecology-audit-v1/p30_step7_p29_pressure_ecology_audit.md`
- `outputs/p30/step7-p29-pressure-ecology-audit-v1/p30_step7_p29_pressure_ecology_audit.json`

Current result:

```text
step7_status:
  p29_pressure_branch_support_ecology_audit_active_positive_local_null_blocked

artifacts:
  builder: experiments/scripts/p30_build_step7_p29_pressure_ecology_audit.py
  tests: tests/test_p30_step7_p29_pressure_audit.py
  summary_json: outputs/p30/step7-p29-pressure-ecology-audit-v1/p30_step7_p29_pressure_ecology_audit.json
  summary_md: outputs/p30/step7-p29-pressure-ecology-audit-v1/p30_step7_p29_pressure_ecology_audit.md
  summary_config: experiments/configs/p30_step7_p29_pressure_ecology_audit_v1.json

source_evidence:
  P29 Step 21 evolved-pocket G5/G6 synthesis;
  P29 Step 23 same-area / active-pocket control;
  P29 Step 24/25 fingerprint-compatible scaffold susceptibility;
  P29 Step 29 shifted/local-null audit;
  P29 Step 31 structured candidate rerun.

key_result:
  evolved pockets and fingerprint-compatible authored-scaffold subregions
  remain useful positive localizations;
  same-area authored controls can emit G4, blocking unique evolved-pocket
  superiority;
  active-null pockets fail G4, so the signal is not arbitrary active-pocket
  response;
  delayed/tracked structured rerun is active-null-positive but local-null
  blocked.

local_null_audit:
  shifted/local audit rows: 6
  confounded shifted/local nulls: 0
  valid but margin-insufficient rows: 6
  target-minus-shifted mean: -0.0543

structured_rerun:
  active-null margin pass: 3/3
  target-minus-active min: +0.1271
  target-minus-shifted min: -1.2432

boundary:
  D4 null-comparability evidence is diagnostic and partial;
  D5 survivability remains unavailable;
  no P30 learning, aftereffect, survivability, or unique evolved-pocket
  superiority claim emitted.
```

## Step 8 - Run Unperturbed Landscape Survivability Audit

- [x] Select candidate landscapes from Step 2 and Step 2B.
- [x] Use Step-1H as the selected-baffle calibration anchor:
  - start from `512x512 bg=0.25 fg=0.025` for same-shape survivability checks,
  - treat `512x512 bg=0.45 fg=0.045` as an envelope-conditioned comparator,
    not a default suppression control.
- [x] Prefer passive/unperturbed runs or existing unperturbed artifacts first.
- [x] Track authored masks and evolved pockets from existing metrics.
- [x] Keep local/active null comparability deferred to Step 9.
- [x] Emit unperturbed survivability status:
  - survivable,
  - depleted,
  - migrating,
  - concentrating,
  - unresolved.
- [x] Keep perturbations disabled in this step.

Acceptance:

- No future P29-style exposure protocol may use a landscape until its unperturbed survivability status is known or explicitly marked unresolved.
- Step 8 emits no aftereffect language.
- Step 8 must report whether a candidate landscape sits in a calibrated
  operating regime, a spill/competition regime, or an unresolved regime.

Suggested artifacts:

- `outputs/p30/step8-unperturbed-survivability-v1/`

Current result:

```text
step8_status:
  selected_baffle_unperturbed_survivability_scored_design_priors_unresolved

artifacts:
  builder: experiments/scripts/p30_build_step8_unperturbed_survivability.py
  tests: tests/test_p30_step8_unperturbed_survivability.py
  summary_json: outputs/p30/step8-unperturbed-survivability-v1/p30_step8_unperturbed_survivability.json
  summary_md: outputs/p30/step8-unperturbed-survivability-v1/p30_step8_unperturbed_survivability.md
  summary_config: experiments/configs/p30_step8_unperturbed_survivability_v1.json

selected_shape:
  east_organelle_pressure_baffle

available_600_step_rows:
  86

survivability_status_counts:
  survivable: 25
  migrating: 25
  depleted: 32
  concentrating: 2
  unresolved: 2

selected_baffle_bg0p25_ratio0p10:
  rows: 17
  survivable: 10
  migrating: 7
  mean_target_retention: 3.3552
  mean_final_contrast: 0.1862
  mean_near_ring_to_target_final_ratio: 0.7041
  interpretation: usable same-shape survivability anchor, but not
  P29-ready without Step-9 null comparability.

high_background_bg0p45_ratio0p10:
  rows: 16
  survivable: 6
  migrating: 3
  depleted: 7
  interpretation: envelope-conditioned comparator, not a universal
  suppression control.

pygrc_motifs:
  reservoir_buffered_basin: unresolved_requires_pde_run
  widened_corridor_with_side_shoulders: unresolved_requires_pde_run
  closed_loop_source_sink_return: unresolved_requires_pde_run
  fixed_2d_composed_gate: unresolved_requires_pde_run

boundary:
  unperturbed support-survivability status only;
  no aftereffect claim;
  no learning claim;
  no P29-readiness claim before Step 9;
  no global landscape-quality claim.
```

## Step 9 - Run Target/Null Support-Regime Comparability Audit

- [x] Compare target vs shifted/local null.
- [x] Compare target vs active null.
- [x] Compare authored target vs evolved pocket.
- [x] Compare evolved pocket vs active-null pocket.
- [x] Emit:
  - `support_regime_relation`,
  - `area_ratio`,
  - `mass_ratio`,
  - `support_centroid_distance`,
  - `top_k_overlap_or_distance`,
  - `local_null_stronger_than_target`,
  - `active_null_comparable`,
  - `interpretation_ceiling`.
- [x] Include lane-class compatibility:
  - target and null both viable target/support lanes,
  - target viable but null spill/background-competitive,
  - target pocket-like but null broad-support,
  - null samples a stronger support lane than the target.

Acceptance:

- Every target/null comparison receives one of:
  - `same_support_regime`,
  - `different_support_regime`,
  - `support_regime_unresolved`.
- Local-specificity claims remain blocked when local nulls are same-regime and stronger.
- Local/null comparability must account for operating regime and lane class,
  not only mass ratio or distance.

Suggested artifacts:

- `outputs/p30/step9-null-comparability-audit-v1/`

Current result:

```text
step9_status:
  target_null_comparability_audit_local_specificity_blocked_active_null_context_preserved

artifacts:
  builder: experiments/scripts/p30_build_step9_null_comparability_audit.py
  tests: tests/test_p30_step9_null_comparability.py
  summary_json: outputs/p30/step9-null-comparability-audit-v1/p30_step9_null_comparability_audit.json
  summary_md: outputs/p30/step9-null-comparability-audit-v1/p30_step9_null_comparability_audit.md
  summary_config: experiments/configs/p30_step9_null_comparability_audit_v1.json

comparison_type_counts:
  target_vs_shifted_local_null: 9
  target_vs_active_null: 12
  authored_target_vs_evolved_pocket: 4
  authored_target_vs_same_area_authored_subregion: 8
  evolved_pocket_vs_active_null_pocket: 8

support_regime_relation_counts:
  same_support_regime: 12
  different_support_regime: 26
  support_regime_unresolved: 3

local_null_stronger_than_target_count:
  8

active_null_comparable_count:
  12

decision:
  local_specificity_claim: blocked_for_current_pressure_branch;
  active-null-positive response is preserved as context;
  active-null-positive margins cannot override shifted/local-null blockers.

boundary:
  no P30 learning claim;
  no P30 aftereffect promotion;
  no P29-readiness claim;
  no survivability upgrade.
```

## Step 10 - Run Envelope-Sensitivity Ecology Comparison

- [x] Compare coherence ecology across available envelopes:
  - E0 fixed baseline,
  - E1 adaptive/homeostatic i3,
  - E2 adaptive i3 homeostat off,
  - E3 fixed domain with homeostasis,
  - E4 adaptive i50.
- [x] Separate source-geometry effects from envelope effects.
- [x] Report whether support retention, depletion, migration, or concentration is envelope-dependent.
- [x] Use Step-1H as direct evidence that the same selected shape and ratio can
  change lane class across envelopes.
- [x] Treat high-background behavior as envelope-conditioned unless proven
  invariant by matched controls.

Acceptance:

- Cross-envelope claims must use matched source/mask controls where possible.
- Missing envelopes are unavailable, not failed.
- Step 10 must not collapse E1/E2 adaptive-i3 behavior and E0/E3/E4
  fixed/slow-adaptive behavior into a single background-regime verdict.

Suggested artifacts:

- `outputs/p30/step10-envelope-ecology-comparison-v1/`

Current result:

```text
step10_status:
  envelope_conditioned_support_ecology_confirmed

artifacts:
  builder: experiments/scripts/p30_build_step10_envelope_ecology_comparison.py
  tests: tests/test_p30_step10_envelope_ecology.py
  summary_json: outputs/p30/step10-envelope-ecology-comparison-v1/p30_step10_envelope_ecology_comparison.json
  summary_md: outputs/p30/step10-envelope-ecology-comparison-v1/p30_step10_envelope_ecology_comparison.md
  summary_config: experiments/configs/p30_step10_envelope_ecology_comparison_v1.json

matched_source:
  Step 1H selected-baffle matrix;
  seeds 2701-2703;
  envelopes E0/E1/E2/E3/E4;
  same selected shape and ratio within each setting.

good_middle_bg0p25_ratio0p10:
  n: 15
  final_contrast: positive across 15/15 rows
  interpretation:
    first-choice same-shape robustness prior remains usable;
    support lane still alternates between survivable and migrating.
  reason_codes:
    lane_class_changes_across_envelopes;
    survivability_status_changes_across_envelopes;
    selected_anchor_positive_across_envelopes_but_lane_varies.

suppression_bg0p45_ratio0p10:
  n: 15
  interpretation:
    not a universal suppression comparator;
    E1/E2 adaptive-i3 conditions deplete/suppress;
    E0/E3/E4 fixed or slow-adaptive envelopes can remain survivable or migrating.
  reason_codes:
    lane_class_changes_across_envelopes;
    survivability_status_changes_across_envelopes;
    high_background_suppression_is_adaptive_i3_specific.

decision:
  future P29-style tests must declare envelope-specific support ecology before
  using a target/null pair.

boundary:
  no P30 learning claim;
  no P30 aftereffect claim;
  no global background rule;
  no cross-landscape prediction;
  no P29-readiness claim.
```

## Step 11 - Build Landscape Survivability Scorecard

- [x] Define scorecard dimensions:
  - support retention,
  - support localization,
  - migration stability,
  - null comparability,
  - envelope stability,
  - mask authority,
  - artifact resolution,
  - cadence sufficiency,
  - operating-regime calibration,
  - lane-class stability,
  - envelope-conditioned viability.
- [x] Score candidate landscapes by dimension, not as a single global rank.
- [x] Mark design candidates as:
  - suitable,
  - unsuitable,
  - unresolved,
  - requires new telemetry,
  - requires new landscape design.

Acceptance:

- The scorecard must not emit a global landscape-quality scalar.
- The scorecard must say which landscapes are suitable for which future experiment type and under which envelope.
- The scorecard must distinguish:
  - selected-shape robustness candidate,
  - envelope-conditioned candidate,
  - calibration-required candidate,
  - unsuitable/overfilled/underfilled candidate.

Suggested artifacts:

- `outputs/p30/step11-landscape-survivability-scorecard-v1/`

Current result:

```text
step11_status:
  landscape_survivability_scorecard_emitted_no_global_rank

artifacts:
  builder: experiments/scripts/p30_build_step11_landscape_survivability_scorecard.py
  tests: tests/test_p30_step11_landscape_scorecard.py
  summary_json: outputs/p30/step11-landscape-survivability-scorecard-v1/p30_step11_landscape_survivability_scorecard.json
  summary_md: outputs/p30/step11-landscape-survivability-scorecard-v1/p30_step11_landscape_survivability_scorecard.md
  summary_config: experiments/configs/p30_step11_landscape_survivability_scorecard_v1.json

scorecard_policy:
  no global landscape-quality scalar emitted;
  candidates scored by categorical dimensions and scoped suitability;
  all candidates carry support retention, localization, migration stability,
  null comparability, envelope stability, mask authority, resolution, cadence,
  operating-regime calibration, lane-class stability, and envelope-conditioned
  viability fields.

candidate_decisions:
  selected_baffle_bg0p25_ratio0p10:
    status: suitable
    scope: current same-shape support-survivability calibration anchor only
    blocked: P29 aftereffect/local-specificity use without new null-comparable
    controls.

  high_background_bg0p45_ratio0p10:
    status: suitable
    scope: envelope-conditioned comparator only
    blocked: universal suppression or global high-background rule.

  current_p29_pressure_branch:
    status: unsuitable
    scope: diagnostic warning case
    reason: active-null-positive but local-null-blocked.

  pygrc_motifs:
    status: requires_new_landscape_design
    best_new_design_prior: reservoir_buffered_basin
    boundary: design priors only until PDE operating-regime calibration,
    lane audit, null comparability, and envelope checks exist.

decision:
  best_current_calibration_anchor: selected_baffle_bg0p25_ratio0p10;
  best_current_comparator: high_background_bg0p45_ratio0p10_under_declared_envelope_only;
  current_pressure_branch: not_p29_ready_local_specificity_blocked;
  best_new_design_prior: reservoir_buffered_basin.

boundary:
  no P30 learning claim;
  no P30 aftereffect claim;
  no P29-readiness claim;
  no global landscape-quality scalar;
  PyGRC motifs remain design priors only.
```

## Step 12 - Synthesize Design Rules and Handoff

- [x] Derive retention rules.
- [x] Derive basin-depth / basin-bottom concentration rules.
- [x] Derive mask-definition rules.
- [x] Derive null-selection rules.
- [x] Derive envelope-selection rules.
- [x] Derive cadence/resolution rules.
- [x] Derive P29-readiness rules.
- [x] Derive operating-regime calibration rules:
  - never choose by local foreground/background ratio alone,
  - never choose by total mass alone,
  - never choose by target retention or contrast alone,
  - require lane audit and envelope check before promotion.
- [x] Record the current selected-baffle prior:
  - `512x512 bg=0.25 fg=0.025` as first-choice same-shape robustness
    candidate,
  - `512x512 bg=0.45 fg=0.045` as envelope-conditioned comparator.
- [x] Include PyGRC-informed motif guidance:
  - absorber/reservoir first,
  - widened corridor second,
  - closed loop third,
  - branching grid later.
- [x] Decide whether existing artifacts are sufficient only for interim design
  rules, not for P29-readiness.
- [x] Decide whether new unperturbed runs are required.
- [x] Decide whether new `C` support telemetry is required.
- [x] Decide whether new landscape design is required.
- [x] Produce a current-boundary handoff to one of:
  - future P29 branch,
  - new landscape-design paper,
  - simulator telemetry implementation checklist,
  - continued Paper-30 design loop.

Possible outcomes:

```text
existing_artifacts_sufficient_for_design_rules
new_unperturbed_runs_required
new_C_support_telemetry_required
new_landscape_design_required
handoff_to_P29_next_branch
handoff_to_new_landscape_design_paper
continue_P30_design_loop
```

Acceptance:

- Design rules must be specific enough to select or build the next P29-style experimental substrate.
- Rules must preserve the distinction between PDE evidence and PyGRC design priors.
- Step 12 must not imply that P30 is complete unless a P29-ready substrate is
  actually identified.
- Step 12 must produce a concrete current-boundary handoff.
- If no landscape is suitable, that must be recorded as a useful boundary result.
- If a landscape is suitable, the handoff must state which P29-style gates it can support and which remain blocked.
- Handoff must state whether the next candidate has passed operating-regime,
  lane, seed, and envelope checks, or whether it remains calibration-required.
- If the only suitable item is a calibration anchor, Step 12 must keep P30 open
  and hand off to a new design/calibration loop.

Suggested artifacts:

- `experiments/papers/30-Handoff.md`
- `outputs/p30/step12-design-rules-and-handoff-v1/`

Current result:

```text
step12_status:
  current_boundary_handoff_continue_P30_design_loop

artifacts:
  builder: experiments/scripts/p30_build_step12_design_rules_handoff.py
  tests: tests/test_p30_step12_design_rules_handoff.py
  summary_json: outputs/p30/step12-design-rules-and-handoff-v1/p30_step12_design_rules_and_handoff.json
  summary_md: outputs/p30/step12-design-rules-and-handoff-v1/p30_step12_design_rules_and_handoff.md
  summary_config: experiments/configs/p30_step12_design_rules_and_handoff_v1.json
  handoff: experiments/papers/30-Handoff.md

current_boundary:
  existing_artifacts_sufficient_for_interim_design_rules: true
  existing_artifacts_sufficient_for_p29_readiness: false
  same_mask_positive_reinforcement_found: false
  p30_complete: false

main_boundary_sentence:
  No tested configuration has shown same-mask retained scaffold support,
  local/null specificity, and positive reinforcement/aftereffect readiness
  together.

candidate_disposition:
  selected_baffle_bg0p25_ratio0p10:
    allowed_use: calibration_anchor_only
    blocked_use: same_mask_positive_reinforcement_or_p29_readiness

  high_background_bg0p45_ratio0p10:
    allowed_use: envelope_conditioned_comparator_only
    blocked_use: universal_suppression_or_global_background_rule

  current_p29_pressure_branch:
    allowed_use: diagnostic_warning_case
    blocked_use: p29_ready_substrate

  reservoir_buffered_basin:
    allowed_use: leading_next_design_prior
    blocked_use: pde_evidence_until_constructed_and_calibrated

next_design_loop:
  outcome: continue_P30_design_loop
  next_primary_target: reservoir_buffered_basin_pde_translation

required_next_checks:
  construct PDE reservoir/buffered-basin landscape or mask family;
  run operating-regime calibration around the selected-baffle prior adjusted
  for mask support size;
  audit target, reservoir, spill, pocket, shifted/local null, and active-null
  lanes;
  run E0/E1/E2/E3/E4 envelope screen before P29 use;
  only then decide whether a P29 aftereffect branch is allowed.

boundary:
  no learning claim;
  no aftereffect claim;
  no P29-readiness claim;
  no Paper-30 closeout;
  no global landscape-quality scalar;
  PyGRC motifs remain design priors only.
```

## Step 13 - Design Reservoir/Shoulder Refinement Probe

- [x] Define the Step-13 purpose:
  - convert selected-baffle migrating/spill lanes into retained same-mask
    scaffold support.
- [x] Define the failure mode being targeted:
  - `selected_baffle_bg0p25_ratio0p10` has positive contrast in 15/15 rows,
    but only 8/15 rows are survivable target lanes and 7/15 are
    migrating/spill-background competition lanes.
- [x] Define refinement variants:
  - source-defined baffle plus soft shoulder buffer,
  - baffle plus side reservoir pockets,
  - baffle plus basin lip / containment ring,
  - baffle plus widened local support shoulder.
- [x] Keep the authored target mask fixed for same-mask scoring.
- [x] Track auxiliary buffer/reservoir masks separately from the authored
  target mask.
- [ ] Define first operating-map panel:
  - backgrounds: `0.20`, `0.25`, `0.30`,
  - local ratios: `0.05`, `0.10`, `0.15`,
  - envelope: E1 first,
  - seeds: at least `2701`, then expand only for survivors.
- [ ] Promote to multi-envelope only if E1 reduces spill/migration:
  - E0 fixed baseline,
  - E1 adaptive/homeostatic i3,
  - E2 adaptive i3 homeostat off,
  - E3 fixed domain with homeostasis,
  - E4 adaptive i50.
- [ ] Define Step-13 score targets:
  - same-mask survivable target lane count should improve from 8/15 toward
    approximately 12/15 or better in the matched robustness panel,
  - migrating/spill lane count should drop clearly,
  - local null must not become stronger than the target,
  - buffer/reservoir support must not silently replace authored-mask support,
  - basin-bottom pocket collapse remains a blocker unless redefined as a new
    target and re-null-tested.

Acceptance:

- Step 13 is a design-probe plan, not a P29 aftereffect test.
- Step 13 must distinguish:
  - authored target mask,
  - reservoir/buffer masks,
  - shifted/local nulls,
  - active nulls,
  - evolved pockets.
- Step 13 must not promote a geometry from target retention alone.
- Step 13 must not count buffer support as same-mask support.
- Step 13 must emit no learning, aftereffect, or P29-readiness claim.

Suggested artifacts:

- `experiments/configs/p30_step13_reservoir_shoulder_refinement_policy_v1.json`
- `outputs/p30/step13-reservoir-shoulder-refinement-v1/`

Current initial probe result:

```text
step13_status:
  initial_reservoir_shoulder_probe_emitted_non_promoting

artifacts:
  runner: experiments/scripts/p30_run_step13_reservoir_shoulder_refinement.py
  tests: tests/test_p30_step13_reservoir_shoulder_refinement.py
  summary_json: outputs/p30/step13-reservoir-shoulder-refinement-v1/p30_step13_reservoir_shoulder_refinement_summary.json
  summary_md: outputs/p30/step13-reservoir-shoulder-refinement-v1/p30_step13_reservoir_shoulder_refinement_summary.md
  summary_config: experiments/configs/p30_step13_reservoir_shoulder_refinement_summary_v1.json

execution_scope:
  initial 4-row E1 seed-2701 design probe;
  bg=0.25;
  local_ratio=0.10;
  600 steps;
  4 CUDA devices.

rows:
  baseline_target_only:
    lane: viable_target_lane
    target_retention: 3.4203
    final_contrast: 0.1935
    near_ring_to_target: 0.7277
    same_mask_survivable: true

  containment_ring:
    lane: spill_or_background_lane_competition
    target_retention: 2.9521
    final_contrast: 0.1611
    near_ring_to_target: 0.7611
    same_mask_survivable: false

  side_reservoir_pockets:
    lane: spill_or_background_lane_competition
    target_retention: 2.9794
    final_contrast: 0.1449
    near_ring_to_target: 0.7952
    buffer_to_target: 0.9104
    same_mask_survivable: false

  soft_shoulder_buffer:
    lane: spill_or_background_lane_competition
    target_retention: 2.0015
    final_contrast: 0.0870
    near_ring_to_target: 1.0374
    buffer_to_target: 1.1698
    same_mask_survivable: false

interpretation:
  naive reservoir/shoulder additions did not improve same-mask survival in the
  initial E1 probe. They made adjacent support more competitive and pushed the
  row into spill/background competition. The baseline remains the best row in
  this initial panel.

boundary:
  no P29-readiness claim;
  no aftereffect claim;
  no learning claim;
  reservoir/buffer support is not counted as same-mask support.
```

## Step 13B - Weak/Separated Reservoir and Shoulder Refinement

```text
step13b_status:
  weak_separated_reservoir_probe_non_promoting

artifacts:
  summary_json: outputs/p30/step13b-weak-separated-reservoir-refinement-v1/p30_step13_reservoir_shoulder_refinement_summary.json
  summary_md: outputs/p30/step13b-weak-separated-reservoir-refinement-v1/p30_step13_reservoir_shoulder_refinement_summary.md
  summary_config: experiments/configs/p30_step13b_weak_separated_reservoir_refinement_summary_v1.json

execution_scope:
  initial 6-row E1 seed-2701 design probe;
  bg=0.25;
  local_ratio=0.10;
  600 steps;
  4 CUDA devices.

rows:
  baseline_target_only:
    lane: viable_target_lane
    target_retention: 3.4203
    final_contrast: 0.1935
    near_ring_to_target: 0.7277

  downstream_drain_buffer_0p15x:
    lane: viable_target_lane
    target_retention: 3.4204
    final_contrast: 0.1935
    near_ring_to_target: 0.7279
    buffer_to_target: 0.2339

  gap_separated_reservoir_0p25x:
    lane: viable_target_lane
    target_retention: 3.4203
    final_contrast: 0.1935
    near_ring_to_target: 0.7276
    reservoir_to_target: 0.2688

  weak_soft_shoulder_0p15x:
    lane: viable_target_lane
    target_retention: 3.4190
    final_contrast: 0.1939
    near_ring_to_target: 0.7279
    buffer_to_target: 0.8455

  far_side_reservoir_0p25x:
    lane: spill_or_background_lane_competition
    target_retention: 2.9073
    final_contrast: 0.1565
    near_ring_to_target: 0.7658

  weak_containment_ring_0p15x:
    lane: spill_or_background_lane_competition
    target_retention: 2.7928
    final_contrast: 0.1494
    near_ring_to_target: 0.7677
```

Interpretation:

```text
Weak or gap-separated support can avoid takeover, so the Step-13 failure is
not simply "any support is bad." However, none of the Step-13B variants
materially improves the baseline same-mask lane. The strongest additions are
neutral relative to baseline, while weak containment and far reservoirs still
fall into spill/background competition.

Step 13B is non-promoting.
It emits no P29-readiness, aftereffect, or learning claim.
```

## Step 13C - Rescue-on-Failure Refinement Probe

```text
step13c_status:
  rescue_on_failure_refinement_partial_signal_non_promoting

artifacts:
  summary_json: outputs/p30/step13c-rescue-on-failure-refinement-v1/p30_step13_reservoir_shoulder_refinement_summary.json
  summary_md: outputs/p30/step13c-rescue-on-failure-refinement-v1/p30_step13_reservoir_shoulder_refinement_summary.md
  summary_config: experiments/configs/p30_step13c_rescue_on_failure_refinement_summary_v1.json

execution_scope:
  40-row seed/envelope rescue panel;
  seeds: 2701, 2702;
  envelopes: E0, E1, E2, E3, E4;
  bg=0.25;
  local_ratio=0.10;
  variants:
    baseline_target_only;
    gap_separated_reservoir_0p25x;
    downstream_drain_buffer_0p15x;
    weak_soft_shoulder_0p15x.
```

Aggregate result:

```text
baseline_target_only:
  viable rows: 2/10

gap_separated_reservoir_0p25x:
  viable rows: 2/10
  rescues: seed2701/E2, seed2702/E1
  losses: seed2701/E1, seed2702/E2
  mean target-retention delta vs baseline: +0.1112
  mean near/target delta vs baseline: -0.0178

downstream_drain_buffer_0p15x:
  viable rows: 1/10
  rescues: none
  losses: seed2702/E2
  mean target-retention delta vs baseline: -0.0198

weak_soft_shoulder_0p15x:
  viable rows: 1/10
  rescues: seed2701/E2
  losses: seed2701/E1, seed2702/E2
  mean target-retention delta vs baseline: -0.0300
```

Interpretation:

```text
Step 13C finds a real but condition-specific rescue signal.
The gap-separated reservoir is the only variant with a positive mean
target-retention shift and two baseline-spill-to-viable flips, but it also
turns two baseline-viable rows into spill rows. Therefore it is not a general
stabilizer.

The downstream drain is mostly inert/neutral and does not rescue failures.
The weak soft shoulder can rescue one row but is less clean because it also
adds buffer competition and loses baseline-viable rows.

No Step-13C variant is P29-ready.
```

Boundary:

```text
no P29-readiness claim;
no aftereffect claim;
no learning claim;
no global landscape-quality scalar;
auxiliary support remains separate from authored-mask support.
```

## Step 14 - Condition-Specific Rescue Mechanism Audit

```text
step14_status:
  gap_reservoir_rescue_is_condition_specific_non_promoting

artifacts:
  analyzer: experiments/scripts/p30_build_step14_rescue_mechanism_audit.py
  tests: tests/test_p30_step14_rescue_mechanism_audit.py
  summary_json: outputs/p30/step14-condition-specific-rescue-mechanism-audit-v1/p30_step14_rescue_mechanism_audit_summary.json
  summary_md: outputs/p30/step14-condition-specific-rescue-mechanism-audit-v1/p30_step14_rescue_mechanism_audit_summary.md
  summary_config: experiments/configs/p30_step14_condition_specific_rescue_mechanism_audit_v1.json
```

Aggregate result:

```text
pair_count: 10

case_class_counts:
  rescued: 2
  lost: 2
  both_spill_or_competing: 6

rescued_mean_target_delta: +0.0383
rescued_mean_reservoir_delta: +0.0079
rescued_mean_near_ratio_delta: -0.1247

lost_mean_target_delta: -0.0291
lost_mean_reservoir_delta: +0.0222
lost_mean_near_ratio_delta: +0.0619
```

Mechanism interpretation:

```text
The gap reservoir helps when the target gains coherence and near-ring
competition drops without reservoir takeover. It hurts when reservoir coherence
rises while target coherence falls. Therefore the reservoir is not a fixed
stabilizer; it is a context-sensitive support structure whose sign depends on
whether it couples back to the authored target or becomes a competing basin.
```

Boundary:

```text
no P29-readiness claim;
no aftereffect claim;
no learning claim;
no global landscape-quality scalar;
mechanism language remains diagnostic, not causal proof.
```

## Step 15 - P29/P30 Background-History Bridge Comparison

Purpose:

```text
Determine whether the P29 pocket-concentration behavior versus P30
redistributive-spreading behavior is primarily caused by background coherence,
protocol history/replay, or their interaction.
```

Rationale:

```text
P29 positive branches localize into evolved pockets or scaffold-internal
susceptibility regions.

P30 Step 14 does not contract into a pocket. Its best rescue row broadens or
redistributes support while improving target-vs-near-ring balance.

The most visible protocol difference is that P30 starts from substantial
background coherence, while P29 uses history/replay-derived states and
pocket/scaffold perturbations.
```

Bridge directions:

```text
Step 15A - P30-background applied to P29 pocket/scaffold comparison
  Apply the P30 background operating-map idea to P29-style evolved-pocket and
  authored-scaffold masks. Ask whether pockets still concentrate when the grid
  starts with substantial background coherence.

Step 15B - P29 replay protocol with controlled background levels
  Run the P29 replay/aftereffect protocol while varying background coherence.
  Ask whether replay history still produces pocket/susceptibility behavior when
  the starting grid contains background coherence.
```

Primary measurements:

```text
support area over time;
high-C pocket fraction;
target/pocket retention;
near-ring competition;
local-null and active-null margins;
contraction-vs-spreading class.
```

Classification:

```text
pocket_contraction:
  high-C support becomes more localized and pocket fraction rises.

redistributive_lane_rescue:
  target support rises and near-ring competition drops, but support area
  broadens or remains broad.

broad_mask_growth_without_contraction:
  mask mean rises under coherent background, but top-support fraction does not
  concentrate.

pocket_depletion_or_spill:
  pocket support falls or loses top-support fraction while surrounding support
  becomes more competitive.

reservoir_or_background_takeover:
  auxiliary/background support rises while target/pocket support falls.

neutral_or_inert:
  no meaningful shift in support geometry.
```

Acceptance:

```text
Step 15 may explain mechanism differences between P29 and P30.
It must not promote P29 learning claims or P30 landscape readiness.
It must report results separately by protocol direction and background level.
```

Initial Step-15 bridge result:

```text
step15_status:
  background_history_bridge_emitted_non_promoting

artifacts:
  runner: experiments/scripts/p30_run_step15_background_history_bridge.py
  tests: tests/test_p30_step15_background_history_bridge.py
  summary_json: outputs/p30/step15-background-history-bridge-v1/p30_step15_background_history_bridge_summary.json
  summary_md: outputs/p30/step15-background-history-bridge-v1/p30_step15_background_history_bridge_summary.md
  summary_config: experiments/configs/p30_step15_background_history_bridge_summary_v1.json
```

Rows:

```text
15A_p30_bg0p25_authored_mask:
  class: redistributive_lane_rescue
  mask_delta: +0.154952
  near_ratio_delta: -0.056130
  top1pct_delta: -0.030488

15A_p30_bg0p25_evolved_pocket:
  class: broad_mask_growth_without_contraction
  mask_delta: +0.248600
  near_ratio_delta: -0.011633
  top1pct_delta: 0.000000

15B_p29_history_raw_evolved_pocket:
  class: pocket_depletion_or_spill
  mask_delta: -0.000032
  near_ratio_delta: +1.271964
  top1pct_delta: -0.030488

15B_p29_history_bg0p25_floor_evolved_pocket:
  class: neutral_or_inert
  mask_delta: -0.013773
  near_ratio_delta: +0.000004
  top1pct_delta: 0.000000
```

Interpretation:

```text
The bridge does not reproduce P29 pocket contraction under P30-style background.
On coherent background, the authored mask behaves as redistributive lane rescue
and the evolved pocket grows broadly without increased top-support
concentration. Raw P29-history continuation depletes/spills the pocket, while
adding a bg=0.25 floor flattens the pocket into near-neutral uniform behavior.

This supports the hypothesis that background coherence materially changes the
mode from pocket localization toward redistribution/broad growth, but it does
not isolate background from full P29 replay history yet.
```

## Step 16 - Full P29-Replay Background-Control Bridge

- [x] Run the actual P29 replay/perturbation harness under controlled initial
  background floors, preserving `C_initialized_replay_only` authority.
- [x] Preserve the Step-20 evolved-pocket pulse semantics:
  - seed: `2703`,
  - envelope: `E1_p21e_dt_drop_adaptive_homeostat_i3`,
  - target: `east_organelle_pressure_baffle`,
  - mask: Step-20 evolved-pocket dynamic top-10 mask,
  - pulse profile: `curvature_strength_weighted_load`,
  - fixed pulse mass: `38.64005737304688`.
- [x] Compare full P29 replay rows:
  - `raw`,
  - `bg=0.10` floor,
  - `bg=0.25` floor,
  - `bg=0.45` floor.
- [x] Emit P30 mechanism-bridge diagnostics only; do not emit P29 G-rung
  evidence, candidate learning, or P30 landscape-readiness claims.

Result:

```text
full_p29_replay_background_control_bridge_emitted_non_promoting

artifacts:
  runner: experiments/scripts/p30_run_step16_full_p29_replay_background_bridge.py
  tests: tests/test_p30_step16_full_p29_replay_background_bridge.py
  summary_json: outputs/p30/step16-full-p29-replay-background-control-v1/p30_step16_full_p29_replay_background_bridge_summary.json
  summary_md: outputs/p30/step16-full-p29-replay-background-control-v1/p30_step16_full_p29_replay_background_bridge_summary.md
  summary_config: experiments/configs/p30_step16_full_p29_replay_background_bridge_summary_v1.json
```

Rows:

```text
raw:
  class: full_replay_neutral_or_inert
  P@S1 - P@S0 mask_final: +0.000418
  P@S1 - P@S0 near_ratio_final: -0.175359
  P@S1 - P@S0 top1pct_final: 0.000000

bg=0.10 floor:
  class: full_replay_pocket_depletion_or_spill
  P@S1 - P@S0 mask_final: -0.016886
  P@S1 - P@S0 near_ratio_final: +0.261441
  P@S1 - P@S0 top1pct_final: +0.024390

bg=0.25 floor:
  class: full_replay_background_or_auxiliary_takeover
  P@S1 - P@S0 mask_final: -0.120421
  P@S1 - P@S0 near_ratio_final: +0.069514
  P@S1 - P@S0 top1pct_final: +0.030488

bg=0.45 floor:
  class: full_replay_neutral_or_inert
  P@S1 - P@S0 mask_final: -0.083807
  P@S1 - P@S0 near_ratio_final: -0.403303
  P@S1 - P@S0 top1pct_final: 0.000000
```

Interpretation:

```text
Uniform coherent background floors do not recover clean P29-style pocket
contraction in the full replay harness. The raw full replay is neutral/inert
under this bridge metric, bg=0.10 moves toward depletion/spill, bg=0.25 shows
the strongest auxiliary/background takeover signature, and bg=0.45 suppresses
local pocket contrast rather than producing reinforcement.

The result supports the current P30 boundary: background coherence materially
changes replay behavior, but uniform background floors are too blunt to create
a P29-ready local aftereffect substrate. P29 pocket-like behavior appears tied
to sparse/history-shaped coherence organization, not simply to adding global
background support.
```

Blocked:

```text
candidate geometric learning;
P29 G-rung emission from Step 16;
P30 landscape-readiness claim;
claim that uniform background restores pocket contraction;
claim that raw P29 replay is robustly reinforced under this bridge metric.
```

## Step 17 - Background-Bridge Synthesis and Structured-Substrate Direction

- [x] Consume Step-15 and Step-16 bridge summaries.
- [x] Determine whether uniform background floors recovered clean pocket
  contraction in the mechanism bridge or full P29 replay bridge.
- [x] Freeze whether the next P30 branch should continue uniform background
  floors or switch to structured non-target support.
- [x] Preserve all P29/P30 claim boundaries.

Result:

```text
uniform_background_not_sufficient_structured_substrate_required

artifacts:
  analyzer: experiments/scripts/p30_build_step17_background_bridge_synthesis.py
  tests: tests/test_p30_step17_background_bridge_synthesis.py
  summary_json: outputs/p30/step17-background-bridge-synthesis-v1/p30_step17_background_bridge_synthesis_summary.json
  summary_md: outputs/p30/step17-background-bridge-synthesis-v1/p30_step17_background_bridge_synthesis_summary.md
  summary_config: experiments/configs/p30_step17_background_bridge_synthesis_v1.json
```

Evidence:

```text
Step 15 clean pocket contraction present: false
Step 16 clean pocket contraction present: false
Step 16 positive background floor recovered contraction: false
```

Frozen findings:

```text
uniform_background_floors_are_not_primary_path: true
background_coherence_materially_changes_support_ecology: true
global_floor_can_create_spill_takeover_or_suppression: true
p29_like_pocket_behavior_requires_more_than_uniform_support: true
structured_support_is_next_search_direction: true
```

Interpretation:

```text
Uniform coherent background is not the right primary mechanism for recovering
P29-style local pocket aftereffect. It is still an important variable because
it changes support ecology, but uniform floors produce spill, takeover,
suppression, broad redistribution, or neutral behavior rather than clean
pocket contraction in the tested bridge.
```

## Current Next Step

```text
Step 18 - Structured Support Substrate Probe
```

Purpose:

```text
Test shaped, spatially compatible non-target support instead of uniform
background floors.
```

Candidate substrates:

```text
gap_separated_reservoir;
scaffold_compatible_shoulder;
evolved_pocket_pair;
active_null_pocket_with_comparable_support;
channel_aligned_low_amplitude_background.
```

## Step 18 - Structured Support Substrate Probe

- [x] Run a bounded full P29 replay panel using structured non-target support
  instead of uniform background floors.
- [x] Keep the evolved pocket as the perturbation and analysis target.
- [x] Test non-target support substrates:
  - `near_shoulder_0p10`,
  - `gap_ring_0p25`,
  - `authored_scaffold_shoulder_0p25`,
  - `shifted_pocket_pair_0p25`.
- [x] Report support/pocket deltas separately and preserve `C_initialized_replay_only`
  replay authority.

Result:

```text
structured_support_candidate_found_non_promoting

artifacts:
  runner: experiments/scripts/p30_run_step18_structured_support_substrate_probe.py
  tests: tests/test_p30_step18_structured_support_substrate_probe.py
  summary_json: outputs/p30/step18-structured-support-substrate-probe-v1/p30_step18_structured_support_substrate_probe_summary.json
  summary_md: outputs/p30/step18-structured-support-substrate-probe-v1/p30_step18_structured_support_substrate_probe_summary.md
  summary_config: experiments/configs/p30_step18_structured_support_substrate_probe_v1.json
```

Rows:

```text
near_shoulder_0p10:
  structured class: structured_support_non_promoting
  replay class: full_replay_neutral_or_inert
  pocket final delta: -0.002034
  support final delta: -0.001317

gap_ring_0p25:
  structured class: structured_support_non_promoting
  replay class: full_replay_neutral_or_inert
  pocket final delta: -0.002904
  support final delta: -0.005332

authored_scaffold_shoulder_0p25:
  structured class: structured_support_non_promoting
  replay class: full_replay_pocket_depletion_or_spill
  pocket final delta: -0.000936
  support final delta: -0.007610

shifted_pocket_pair_0p25:
  structured class: structured_support_candidate_target_preserving
  replay class: full_replay_neutral_or_inert
  pocket final delta: +0.000239
  support final delta: -0.000920
```

Interpretation:

```text
Most structured support substrates remain non-promoting. Immediate shoulder,
gap ring, and authored scaffold shoulder do not preserve the evolved pocket in
the full replay comparison. The shifted-pocket pair is the only narrow positive
candidate: it weakly preserves the target pocket while the support pocket
declines. This is not pocket contraction and not aftereffect evidence, but it
suggests that paired/discrete pocket support is more promising than continuous
shoulders or rings.
```

Blocked:

```text
P29 G-rung emission;
candidate geometric learning;
P30 landscape-readiness;
claim that structured support generally solves the pocket problem;
claim that shifted-pocket support is robust before replication/null audit.
```

## Current Next Step

```text
Step 19 - Shifted-Pocket Pair Replication and Null Audit
```

Purpose:

```text
Test whether the shifted-pocket-pair target-preserving hint survives seed,
area, and active-null/paired-null variation, or whether it is a single-row
artifact.
```

## Step 19 - Shifted-Pocket Pair Replication and Null Audit

- [x] Run the full P29 replay harness on shifted-pocket-pair support across:
  - two available evolved-pocket source manifests,
  - four same-shape placements: east, west, north, south.
- [x] Preserve `C_initialized_replay_only` authority.
- [x] Record pocket and support deltas separately.
- [x] Audit whether the positive Step-18 hint is placement-robust, seed-robust,
  or source/protocol-dependent.

Result:

```text
shifted_pocket_pair_source_protocol_dependent_mixed_non_promoting

artifacts:
  runner: experiments/scripts/p30_run_step19_shifted_pocket_pair_replication.py
  tests: tests/test_p30_step19_shifted_pocket_pair_replication.py
  summary_json: outputs/p30/step19-shifted-pocket-pair-replication-v1/p30_step19_shifted_pocket_pair_replication_summary.json
  summary_md: outputs/p30/step19-shifted-pocket-pair-replication-v1/p30_step19_shifted_pocket_pair_replication_summary.md
  summary_config: experiments/configs/p30_step19_shifted_pocket_pair_replication_v1.json
```

Rows:

```text
seed2702 / uniform_region_load:
  east  pocket final delta -0.000351
  north pocket final delta -0.000354
  south pocket final delta -0.000547
  west  pocket final delta -0.000595

seed2703 / curvature_strength_weighted_load:
  east  pocket final delta +0.000256
  north pocket final delta +0.000233
  south pocket final delta +0.000080
  west  pocket final delta +0.000019
```

Interpretation:

```text
Step 19 does not replicate the shifted-pocket-pair hint as a general seed-robust
effect. All placements are negative for the seed-2702 uniform-load source and
all placements are weakly positive for the seed-2703 curvature-weighted source.
Placement therefore does not explain the split; the result is source/protocol
dependent.
```

Important limitation:

```text
pure_seed_replication: false
seed2702 pulse profile: uniform_region_load
seed2703 pulse profile: curvature_strength_weighted_load
```

Blocked:

```text
P29 G-rung emission;
candidate geometric learning;
P30 landscape-readiness;
claim that shifted-pocket support is seed-robust;
claim that placement alone explains the positive hint.
```

## Current Next Step

```text
Step 20 - Matched Pulse-Profile Disentanglement
```

Purpose:

```text
Determine whether the Step-19 split is caused primarily by seed/source state,
by pulse profile, or by their interaction.
```

Minimum comparison:

```text
Run seed2703 with uniform_region_load, or run seed2702 with
curvature_strength_weighted_load if the source artifacts allow it.
Use the same shifted-pocket-pair placements and full P29 replay harness.
```

Boundary:

```text
Step 20 is still a mechanism-disentanglement probe, not a P29 aftereffect or
landscape-readiness test.
```

## Step 20 - Matched Pulse-Profile Disentanglement

- [x] Run crossover controls against the Step-19 split:
  - seed2702 source state with `curvature_strength_weighted_load`,
  - seed2703 source state with `uniform_region_load`.
- [x] Preserve the same shifted-pocket-pair placements:
  - east,
  - west,
  - north,
  - south.
- [x] Compare crossover rows against Step-19 originals.
- [x] Preserve `C_initialized_replay_only` authority and no P29 G-rung claims.

Result:

```text
pulse_profile_dominant_curvature_weighted_candidate_non_promoting

artifacts:
  runner: experiments/scripts/p30_run_step20_matched_pulse_profile_disentanglement.py
  tests: tests/test_p30_step20_matched_pulse_profile_disentanglement.py
  summary_json: outputs/p30/step20-matched-pulse-profile-disentanglement-v1/p30_step20_matched_pulse_profile_disentanglement_summary.json
  summary_md: outputs/p30/step20-matched-pulse-profile-disentanglement-v1/p30_step20_matched_pulse_profile_disentanglement_summary.md
  summary_config: experiments/configs/p30_step20_matched_pulse_profile_disentanglement_v1.json
```

Step-19 reference:

```text
uniform_region_load positives: 0 / 4
curvature_strength_weighted_load positives: 4 / 4
```

Step-20 crossover:

```text
seed2702 source + curvature_strength_weighted_load:
  east  replicated_target_preserving_candidate, pocket final delta +0.000421
  north replicated_target_preserving_candidate, pocket final delta +0.000402
  south weak_target_preserving_candidate_near_not_improved, pocket final delta +0.000126
  west  weak_target_preserving_candidate_near_not_improved, pocket final delta +0.000040

seed2703 source + uniform_region_load:
  east  paired_support_non_promoting, pocket final delta -0.000250
  north paired_support_non_promoting, pocket final delta -0.000250
  south paired_support_non_promoting, pocket final delta -0.000420
  west  paired_support_non_promoting, pocket final delta -0.000475
```

Interpretation:

```text
The Step-19 split is better explained by pulse profile than by placement and
is not solely a seed/source-state accident. Curvature-strength-weighted loading
recovers target-preserving behavior on seed2702, while uniform loading removes
the target-preserving behavior from seed2703.
```

Boundary:

```text
The result remains non-promoting because it is not a full active-null audit,
does not emit P29 G3/G4, and does not prove landscape readiness. It only says
that shape-compatible stimulus profile is now a first-class variable for
structured-support design.
```

## Step 21 - Carrier and Stimulus-Compatibility Audit

Why this step exists:

```text
P29/P30 repeatedly produced partial signals that failed when mask, null, or
background assumptions changed. Step 20 showed that changing the stimulus
profile alone flips the shifted-pocket-pair result, so Step 21 audits carrier
identity and stimulus compatibility before more runs.
```

Missing-variable hypothesis:

```text
The useful object is not simply the authored mask or added mass. It is the
coherence carrier selected by the PDE under the current substrate, and the
stimulus must be compatible with that carrier.
```

- [x] Consume Step-15 through Step-20 summaries.
- [x] Audit pulse-profile outcome differences.
- [x] Compute target/support carrier deltas for Step-19 and Step-20 rows.
- [x] Compute pulse concentration and curvature-enrichment diagnostics from
  emitted pulse-profile files.
- [x] Preserve all non-promoting boundaries.

Result:

```text
carrier_compatible_stimulus_profile_is_primary_current_pattern

artifacts:
  analyzer: experiments/scripts/p30_build_step21_carrier_stimulus_compatibility_audit.py
  tests: tests/test_p30_step21_carrier_stimulus_compatibility_audit.py
  summary_json: outputs/p30/step21-carrier-stimulus-compatibility-audit-v1/p30_step21_carrier_stimulus_compatibility_audit_summary.json
  summary_md: outputs/p30/step21-carrier-stimulus-compatibility-audit-v1/p30_step21_carrier_stimulus_compatibility_audit_summary.md
  summary_config: experiments/configs/p30_step21_carrier_stimulus_compatibility_audit_v1.json
```

Profile summary:

```text
curvature_strength_weighted_load:
  rows: 8
  target preserved: 8
  strict preserved: 6
  mean target delta: +0.000197
  mean support delta: -0.002746
  mean weighted curvature enrichment: 1.481202

uniform_region_load:
  rows: 8
  target preserved: 0
  strict preserved: 0
  mean target delta: -0.000405
  mean support delta: -0.002516
  mean weighted curvature enrichment: 1.000000
```

Interpretation:

```text
Useful reinforcement is not generic mass addition. It is carrier-compatible
stimulation under the current coherence substrate. Curvature-strength-weighted
loading is the first tested profile that reliably preserves the target pocket
in the shifted-pocket-pair bridge.
```

Boundary:

```text
Step 21 is retrospective.
It emits no P29 G-rung evidence.
It emits no candidate geometric learning claim.
It emits no P30 landscape-readiness claim.
```

## Step 22 - Carrier-Compatible Stimulation Validation

```text
carrier_compatible_stimulation_supported_non_promoting
```

Purpose:

```text
Test the Step-21 carrier-compatible stimulation hypothesis directly with fixed
east placement, fixed support/mass, and profile ablations.
```

- [x] Run east-placement rows for seed2702 and seed2703.
- [x] Preserve fixed support floor and fixed pulse mass.
- [x] Compare:
  - `uniform_region_load`,
  - `curvature_strength_weighted_load`,
  - `inverse_curvature_submask_uniform_load`,
  - `shuffled_curvature_submask_uniform_load`.
- [x] Treat inverse and shuffled controls as equal-area submask approximations,
  not native weighted profiles.
- [x] Preserve `C_initialized_replay_only` authority and no P29 G-rung claims.

Result:

```text
artifacts:
  runner: experiments/scripts/p30_run_step22_carrier_compatible_stimulation_validation.py
  tests: tests/test_p30_step22_carrier_compatible_stimulation_validation.py
  summary_json: outputs/p30/step22-carrier-compatible-stimulation-validation-v1/p30_step22_carrier_compatible_stimulation_validation_summary.json
  summary_md: outputs/p30/step22-carrier-compatible-stimulation-validation-v1/p30_step22_carrier_compatible_stimulation_validation_summary.md
  summary_config: experiments/configs/p30_step22_carrier_compatible_stimulation_validation_v1.json
```

Profile summary:

```text
curvature_strength_weighted_load:
  rows: 2
  target preserved: 2
  strict preserved: 2
  mean target delta: +0.000338
  mean support delta: -0.000980

uniform_region_load:
  rows: 2
  target preserved: 0
  strict preserved: 0
  mean target delta: -0.000300

inverse_curvature_submask_uniform_load:
  rows: 2
  target preserved: 0
  strict preserved: 0
  mean target delta: -0.000120

shuffled_curvature_submask_uniform_load:
  rows: 2
  target preserved: 0
  strict preserved: 0
  mean target delta: -0.000187
```

Interpretation:

```text
The carrier-compatible stimulus hypothesis is supported in the bounded
east-placement panel. The positive result is specific to curvature-strength
weighted loading; generic uniform loading and equal-area inverse/shuffled
submask controls do not preserve the target.
```

Boundary:

```text
Step 22 is hypothesis-validation evidence only.
It is east-placement only.
It is not a full active-null audit.
It emits no P29 G-rung evidence.
It emits no candidate geometric learning claim.
It emits no P30 landscape-readiness claim.
```

## Current Next Step

```text
Step 23 - Carrier-Specificity and Placement/Null Audit
```

Purpose:

```text
Test whether the curvature-strength-weighted carrier-compatible signal survives
broader placements and stronger same-area/active carrier-null competition.
```

## Step 24 - Envelope-Regime Reclassification

```text
envelope_regime_reclassification_required_and_applied
```

Purpose:

```text
Reclassify existing P30 evidence by runtime envelope regime instead of mixing
fixed, fast-adaptive, and slow-adaptive rows into one landscape verdict.
```

Regime policy:

```text
adaptive_slow_design:
  envelope: E4 adaptive i50
  role: primary design/search regime

adaptive_fast_stress:
  envelopes: E1 adaptive/homeostatic i3, E2 adaptive i3/homeostat off
  role: stress test of stability

fixed_control:
  envelopes: E0 fixed baseline, E3 fixed domain with homeostasis
  role: interpretive/control dynamics, not adaptive-equivalent use
```

- [x] Consume existing Step-10 envelope ecology comparison.
- [x] Consume existing Step-14 rescue mechanism audit.
- [x] Reclassify Step-22 and partial Step-23 carrier-compatible results as
  `adaptive_fast_stress` evidence because they are E1-only.
- [x] Preserve no-P29-readiness and no-cross-regime-promotion boundaries.

Result:

```text
artifacts:
  builder: experiments/scripts/p30_build_step24_envelope_regime_reclassification.py
  tests: tests/test_p30_step24_envelope_regime_reclassification.py
  summary_json: outputs/p30/step24-envelope-regime-reclassification-v1/p30_step24_envelope_regime_reclassification_summary.json
  summary_md: outputs/p30/step24-envelope-regime-reclassification-v1/p30_step24_envelope_regime_reclassification_summary.md
  summary_config: experiments/configs/p30_step24_envelope_regime_reclassification_v1.json
```

Primary calibration-anchor reclassification:

```text
bg=0.25 ratio=0.10:
  adaptive_fast_stress:
    survivable 4/6, migrating 2/6, mean target retention 3.219135

  adaptive_slow_design:
    survivable 1/3, migrating 2/3, mean target retention 3.441386

  fixed_control:
    survivable 3/6, migrating 3/6, mean target retention 3.426520
```

Interpretation:

```text
bg=0.25 ratio=0.10 remains the primary selected-baffle calibration anchor. It
stays positive across the tested regimes, but lane class remains mixed, so it
is not yet same-mask landscape-ready.
```

Comparator reclassification:

```text
bg=0.45 ratio=0.10:
  adaptive_fast_stress:
    depleted 6/6, mean target retention 0.616210

  adaptive_slow_design:
    survivable 2/3, migrating 1/3, mean target retention 3.574033

  fixed_control:
    survivable 4/6, migrating 2/6, mean target retention 3.300027
```

Interpretation:

```text
bg=0.45 ratio=0.10 is an envelope-sensitive comparator, not a universal
suppression setting. It suppresses under fast-adaptive i3 stress but can be
viable or migrating under slow-adaptive and fixed/control regimes.
```

Carrier-compatible evidence:

```text
Step 22:
  E1-only complete stress-regime evidence.

Step 23:
  E1-only partial seed2702 stress-regime evidence.
```

Boundary:

```text
No cross-regime landscape-quality score.
No P29 readiness claim.
No landscape-readiness claim from E1-only carrier evidence.
E1-only results are stress-regime results unless repeated under E4 or another
declared design envelope.
```

## Current Next Step

```text
Step 25 - E4 Slow-Adaptive Operating Map
```

## Step 25 - E4 Slow-Adaptive Operating Map

```text
e4_slow_adaptive_operating_map_emitted_non_promoting
```

Purpose:

```text
Search the E4 adaptive-i50 slow-adaptive design regime directly, rather than
continuing to infer design-readiness from E1/E2 fast-adaptive stress rows.
```

Rationale:

```text
Step 24 showed that the same background/foreground setting can switch role by
envelope. In particular, bg=0.45 ratio=0.10 is suppressive under fast-adaptive
i3 stress, but can be viable under E4 slow-adaptive dynamics. Therefore E4
needs its own operating map before carrier-compatible stimulation is tested.
```

- [x] Restrict the operating-map refinement to the declared E4 slow-adaptive
  design regime.
- [x] Use the selected baffle foreground shape:
  `east_organelle_pressure_baffle`.
- [x] Keep the local ratio fixed at `0.10`.
- [x] Sweep E4 background values around the viable range:
  `0.20`, `0.25`, `0.30`, `0.35`, `0.45`.
- [x] Run three seeds:
  `2701`, `2702`, `2703`.
- [x] Preserve the boundary:
  design-regime ecology only,
  no P29 readiness claim,
  no aftereffect claim,
  no learning claim,
  no same-mask landscape-readiness claim.

Result:

```text
artifacts:
  runner: experiments/scripts/p30_run_step25_e4_slow_adaptive_operating_map.py
  tests: tests/test_p30_step25_e4_slow_adaptive_operating_map.py
  summary_md: outputs/p30/step25-e4-slow-adaptive-operating-map-v1/p30_step25_e4_slow_adaptive_operating_map_summary.md
  summary_json: outputs/p30/step25-e4-slow-adaptive-operating-map-v1/p30_step25_e4_slow_adaptive_operating_map_summary.json
  summary_config: experiments/configs/p30_step25_e4_slow_adaptive_operating_map_v1.json
```

Setting summary:

```text
e4_bg0p25_ratio0p1:
  viable lanes: 2/3
  positive contrast: 3/3
  migrating: 1/3
  mean target retention: 3.436989
  mean contrast: 0.191335
  mean near/target: 0.717000

e4_bg0p20_ratio0p1:
  viable lanes: 2/3
  positive contrast: 3/3
  migrating: 1/3
  mean target retention: 3.430442
  mean contrast: 0.124995
  mean near/target: 0.719501

e4_bg0p30_ratio0p1:
  viable lanes: 1/3
  positive contrast: 3/3
  migrating: 2/3
  mean target retention: 3.469755
  mean contrast: 0.263718
  mean near/target: 0.743232

e4_bg0p35_ratio0p1:
  viable lanes: 3/3
  positive contrast: 3/3
  migrating: 0/3
  mean target retention: 3.684346
  mean contrast: 0.344733
  mean near/target: 0.655691

e4_bg0p45_ratio0p1:
  viable lanes: 3/3
  positive contrast: 3/3
  migrating: 0/3
  mean target retention: 4.108273
  mean contrast: 0.611974
  mean near/target: 0.587150
```

Interpretation:

```text
E4 slow-adaptive dynamics shift the selected-baffle operating range upward.
The bg=0.45 ratio=0.10 setting, which is a fast-adaptive stress suppressor in
Step 24, becomes the strongest tested E4 design-regime substrate in Step 25.

This does not make bg=0.45 globally good. It means E4 slow-adaptive dynamics
can support a higher-background selected-baffle lane than E1/E2 fast-adaptive
i3 dynamics. The correct interpretation is envelope-specific operating range,
not a cross-envelope landscape-quality score.
```

Recommended Step 26 setting:

```text
e4_bg0p45_ratio0p1
```

Boundary:

```text
Step 25 emits E4 design-regime ecology evidence only.
It does not show reinforcement.
It does not show P29 G-rung readiness.
It does not show aftereffect or learning.
It does not show that the authored mask is stable under perturbation.
```

## Current Next Step

```text
Step 26 - E4 Carrier-Compatible Stimulus Check
```

## Step 26 - E4 Carrier-Compatible Stimulus Check

```text
e4_carrier_compatible_stimulation_not_supported
```

Purpose:

```text
Test whether the Step-22 carrier-compatible stimulus result from E1 stress rows
also holds inside the best Step-25 E4 slow-adaptive design substrate.
```

Rationale:

```text
Step 22 supported curvature-strength-weighted stimulation in a small E1
stress-regime panel. Step 25 then identified bg=0.45 ratio=0.10 as the strongest
tested E4 design-regime substrate. Step 26 asks whether shaped stimulation
reinforces that already-viable E4 substrate, or whether the added pulse disrupts
it.
```

- [x] Use the E4 selected substrate:
  `e4_bg0p45_ratio0p1`.
- [x] Use target:
  `east_organelle_pressure_baffle`.
- [x] Run three seeds:
  `2701`, `2702`, `2703`.
- [x] Compare four stimulus profiles:
  `uniform_region_load`,
  `curvature_strength_weighted_load`,
  `inverse_curvature_submask_uniform_load`,
  `shuffled_curvature_submask_uniform_load`.
- [x] Keep fixed pulse mass across profiles:
  `13.971372985839844`.
- [x] Preserve authority:
  `C_initialized_replay_only`.
- [x] Preserve the boundary:
  E4 design-regime carrier-stimulus probe only,
  no P29 G-rung evidence,
  no candidate learning claim,
  no landscape-readiness claim.

Result:

```text
artifacts:
  runner: experiments/scripts/p30_run_step26_e4_carrier_compatible_stimulus_check.py
  tests: tests/test_p30_step26_e4_carrier_compatible_stimulus_check.py
  summary_md: outputs/p30/step26-e4-carrier-compatible-stimulus-check-v1/p30_step26_e4_carrier_compatible_stimulus_check_summary.md
  summary_json: outputs/p30/step26-e4-carrier-compatible-stimulus-check-v1/p30_step26_e4_carrier_compatible_stimulus_check_summary.json
```

Profile summary:

```text
curvature_strength_weighted_load:
  rows: 3
  target preserved: 0/3
  near improved: 1/3
  mean target delta: -0.503731
  min target delta: -0.556023
  mean near delta: +0.041229

inverse_curvature_submask_uniform_load:
  rows: 3
  target preserved: 0/3
  near improved: 0/3
  mean target delta: -0.498067
  min target delta: -0.655514
  mean near delta: +0.069693

shuffled_curvature_submask_uniform_load:
  rows: 3
  target preserved: 0/3
  near improved: 1/3
  mean target delta: -0.494387
  min target delta: -0.628643
  mean near delta: +0.062121

uniform_region_load:
  rows: 3
  target preserved: 0/3
  near improved: 1/3
  mean target delta: -0.581800
  min target delta: -0.749402
  mean near delta: +0.035276
```

Interpretation:

```text
The Step-26 result is negative for reinforcement. The best E4 slow-adaptive
substrate from Step 25 is viable without the added pulse, but the fixed-mass
stimulus reduces target retention for every tested profile and seed.

Curvature-strength-weighted loading is less damaging than uniform loading on
mean target delta, but it is still negative and does not preserve the target.
The inverse and shuffled controls are similarly negative. Therefore the result
does not support a simple transfer of the Step-22 E1 carrier-compatible
stimulation pattern into the E4 design regime.
```

Detailed interpretation:

```text
Step 25 and Step 26 separate two different questions:

1. Can the selected baffle survive as an authored lane under E4 slow-adaptive
   background ecology?
   Yes, especially at bg=0.45 ratio=0.10 in the tested panel.

2. Does adding a fixed-mass shaped pulse reinforce that lane?
   No. Under the tested pulse mass, all profiles reduce target retention.

This suggests that the E4 bg=0.45 substrate may already be near a viable
operating lane, and the fixed 2.5 percent pulse mass is too disruptive for that
lane. The failure is not evidence that carrier compatibility is meaningless; it
is evidence that dose, timing, and substrate state must be treated as part of
carrier compatibility.
```

Consequences for method:

```text
Do not promote "carrier-compatible stimulation" as a generic rule.
Do not treat Step-22 E1 stress evidence as E4 design evidence.
Do not use fixed pulse mass without a dose/sensitivity check.

Next probes should test smaller pulse fractions, no-pulse controls, or
time-window/dose sensitivity inside E4 before attempting stronger shaped
reinforcement or P29-style aftereffect interpretation.
```

Boundary:

```text
Step 26 is E4 design-regime evidence only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not invalidate Step 25's operating substrate result.
It only blocks the tested fixed-mass carrier-stimulus reinforcement claim.
```

## Current Next Step

```text
Step 27 - E4 Pulse Dose Ablation
```

## Step 27 - E4 Pulse Dose Ablation

```text
e4_positive_pulse_disruptive_across_tested_doses
```

Purpose:

```text
Test whether Step 26 failed because the fixed 2.5 percent pulse was too strong,
by comparing zero pulse and smaller positive pulse fractions under the same E4
bg=0.45 ratio=0.10 substrate.
```

Rationale:

```text
Step 26 showed that all tested fixed-mass profiles reduced target retention on
the strongest Step-25 E4 substrate. Step 27 separates pulse-dose failure from
replay/protocol failure by adding a zero-dose baseline and lower positive pulse
fractions.
```

- [x] Use the E4 selected substrate:
  `e4_bg0p45_ratio0p1`.
- [x] Use target:
  `east_organelle_pressure_baffle`.
- [x] Run three seeds:
  `2701`, `2702`, `2703`.
- [x] Compare pulse fractions:
  `0.0`, `0.0025`, `0.005`, `0.01`, `0.015`, `0.025`.
- [x] Compare profiles:
  `uniform_region_load`,
  `curvature_strength_weighted_load`.
- [x] Treat zero-dose rows as infrastructure controls:
  `fixed_pulse_mass=0.0`,
  `C_initialized_replay_only`.
- [x] Preserve the boundary:
  dose-ablation only,
  no P29 G-rung evidence,
  no candidate learning claim,
  no landscape-readiness claim.

Result:

```text
artifacts:
  runner: experiments/scripts/p30_run_step27_e4_pulse_dose_ablation.py
  tests: tests/test_p30_step27_e4_pulse_dose_ablation.py
  summary_md: outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_summary.md
  summary_json: outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_summary.json
  summary_config: experiments/configs/p30_step27_e4_pulse_dose_ablation_v1.json
```

Pulse summary:

```text
pulse 0.0000:
  rows: 6
  target preserved: 0/6
  mean target delta: -0.652612
  min target delta: -0.948496
  mean near delta: +0.083071

pulse 0.0025:
  rows: 6
  target preserved: 0/6
  mean target delta: -0.487648
  min target delta: -0.771713
  mean near delta: +0.089436

pulse 0.0050:
  rows: 6
  target preserved: 0/6
  mean target delta: -0.506555
  min target delta: -0.679329
  mean near delta: +0.048349

pulse 0.0100:
  rows: 6
  target preserved: 0/6
  mean target delta: -0.424418
  min target delta: -0.507489
  mean near delta: +0.092392

pulse 0.0150:
  rows: 6
  target preserved: 0/6
  mean target delta: -0.535953
  min target delta: -0.766320
  mean near delta: +0.054050

pulse 0.0250:
  rows: 6
  target preserved: 0/6
  mean target delta: -0.506007
  min target delta: -0.928470
  mean near delta: +0.037952
```

Profile summary:

```text
curvature_strength_weighted_load:
  rows: 18
  target preserved: 0/18
  mean target delta: -0.497256
  min target delta: -0.948496
  mean near delta: +0.071317

uniform_region_load:
  rows: 18
  target preserved: 0/18
  mean target delta: -0.540474
  min target delta: -0.948496
  mean near delta: +0.063766
```

Interpretation:

```text
Step 27 blocks the simple "pulse too strong" explanation. The authored target
depletes under P@S0 -> S1 -> P@S1 even when fixed_pulse_mass=0.0. Therefore the
E4 bg=0.45 authored baffle is viable as a Step-25 operating-map lane, but it is
not replay-invariant under the P29 replay protocol.
```

Detailed interpretation:

```text
Positive pulse dose modulates depletion nonlinearly but does not preserve the
authored mask. The least negative tested mean is pulse=0.01, not the smallest
positive dose, so the response is not a simple linear function of added mass.

Curvature-strength-weighted loading is slightly less damaging than uniform
loading on average, but the difference is not enough to preserve the target.
This keeps carrier compatibility as a possible modulation mechanism, not as a
reinforcement rule.
```

Consequences for method:

```text
Stop treating same authored-mask retention as the only success criterion.
The next analysis must ask what survives, where support migrates, whether a
smaller pocket or halo persists, and whether shape/signature similarity is
preserved outside the original authored mask.
```

Boundary:

```text
Step 27 is E4 replay/dose-sensitivity evidence only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not invalidate Step 25's operating substrate result.
It blocks only the tested same-authored-mask pulse-preservation claim.
```

## Current Next Step

```text
Step 28 - E4 Replay Evolution and Surviving-Structure Audit
```

Purpose:

```text
Analyze the Step-27 field dumps to identify where coherence moves or reforms
under replay, instead of judging only same authored-mask mean delta.
```

## Step 28 - E4 Replay Evolution and Surviving-Structure Audit

```text
e4_replay_depletes_authored_mask_but_surviving_structure_detected
```

Purpose:

```text
Consume the completed Step-27 field dumps and determine whether replay destroys
the selected baffle structure outright, or whether the authored mask depletes
while a smaller/shifted high-C structure persists.
```

Rationale:

```text
Step 27 showed that same authored-mask mean retention is negative even at
zero pulse. Therefore the next diagnostic cannot ask only whether the original
mask survives. It must ask where coherence goes, whether top-C support remains
near or inside the authored structure, and whether P@S0/P@S1 high-C pockets are
similar.
```

- [x] Consume Step-27 artifacts only.
- [x] Run no new simulation.
- [x] Compare P@S0 and P@S1 final C fields.
- [x] Compute authored-mask mean delta.
- [x] Compute top-1-percent and top-5-percent overlap between P@S0 and P@S1.
- [x] Compute overlap of P@S1 top-1-percent support with:
  authored mask,
  near halo.
- [x] Compute high-C centroid shift.
- [x] Classify surviving-structure mode.
- [x] Preserve the boundary:
  replay-evolution audit only,
  no P29 G-rung evidence,
  no candidate learning claim,
  no landscape-readiness claim.

Result:

```text
artifacts:
  analyzer: experiments/scripts/p30_build_step28_e4_replay_evolution_audit.py
  tests: tests/test_p30_step28_e4_replay_evolution_audit.py
  summary_md: outputs/p30/step28-e4-replay-evolution-audit-v1/p30_step28_e4_replay_evolution_audit_summary.md
  summary_json: outputs/p30/step28-e4-replay-evolution-audit-v1/p30_step28_e4_replay_evolution_audit_summary.json
  summary_config: experiments/configs/p30_step28_e4_replay_evolution_audit_v1.json
```

Class counts:

```text
authored_subpocket_survives: 32/36
near_halo_or_edge_survives: 2/36
migrated_but_shape_overlap_persists: 1/36
authored_mask_depleted_structure_relocates: 1/36
```

Pulse summary:

```text
pulse 0.0000:
  rows: 6
  class: authored_subpocket_survives 6/6
  mean authored delta: -0.652612
  mean top1 P@S0/P@S1 Jaccard: 0.844432
  mean P@S1 top1 authored overlap: 0.443089
  mean P@S1 top1 near overlap: 0.335366
  mean top1 centroid shift: 0.883372

pulse 0.0025:
  rows: 6
  classes: authored_subpocket_survives 4/6, near_halo_or_edge_survives 2/6
  mean authored delta: -0.487648
  mean top1 Jaccard: 0.560109
  mean P@S1 top1 authored overlap: 0.291667
  mean top1 centroid shift: 2.959040

pulse 0.0100:
  rows: 6
  classes: authored_subpocket_survives 5/6, migrated_but_shape_overlap_persists 1/6
  mean authored delta: -0.424418
  mean top1 Jaccard: 0.635998
  mean P@S1 top1 authored overlap: 0.287602
  mean top1 centroid shift: 3.133933

pulse 0.0250:
  rows: 6
  class: authored_subpocket_survives 6/6
  mean authored delta: -0.506007
  mean top1 Jaccard: 0.674946
  mean P@S1 top1 authored overlap: 0.382114
  mean top1 centroid shift: 2.538144
```

Profile summary:

```text
curvature_strength_weighted_load:
  rows: 18
  authored_subpocket_survives: 16/18
  near_halo_or_edge_survives: 1/18
  authored_mask_depleted_structure_relocates: 1/18
  mean authored delta: -0.497256
  mean top1 Jaccard: 0.648592
  mean P@S1 top1 authored overlap: 0.344512

uniform_region_load:
  rows: 18
  authored_subpocket_survives: 16/18
  near_halo_or_edge_survives: 1/18
  migrated_but_shape_overlap_persists: 1/18
  mean authored delta: -0.540474
  mean top1 Jaccard: 0.721593
  mean P@S1 top1 authored overlap: 0.383469
```

Interpretation:

```text
Step 28 confirms, in the P30/E4 replay-dose setting, the object distinction
already established in Paper 29: the full authored mask can lose mean coherence
while a smaller high-C pocket or adjacent edge/halo structure remains
behaviorally relevant. In most Step-28 rows, a high-C subpocket remains inside
the authored region; in a few rows support moves to the near halo or persists
as a migrated but overlapping structure.
```

Detailed interpretation:

```text
Zero-dose rows are especially informative. They show strong P@S0/P@S1 top-1
percent overlap and very small centroid shift, even while the authored mask mean
depletes. This means replay changes the distribution across the authored mask:
coherence concentrates into a smaller substructure rather than preserving the
whole source-defined region.

Positive pulses do not rescue same-mask retention, but they do alter the
surviving-structure geometry: lower top-pocket Jaccard, larger centroid shifts,
and more halo/edge cases appear at some doses. This supports the view that
P30 should classify condition-specific survivability modes rather than search
for universal same-mask preservation.
```

Consequences for method:

```text
The authored target and the evolved surviving pocket must continue to be
treated as different objects. This is not a new taxonomy invented by Step 28;
it is the P29 authored-target/evolved-pocket distinction reappearing under the
P30 E4 slow-adaptive substrate and pulse-dose audit.

For Paper-29 readiness, future comparisons should not require whole authored
mask preservation by default. They should declare whether the object under test
is:

authored_target:
  source-defined region mask.

evolved_subpocket:
  high-C persistent substructure inside or near the authored region.

near_halo_or_edge_structure:
  high-C support that remains adjacent to the authored target but no longer
  occupies the full mask.
```

Boundary:

```text
Step 28 is replay-evolution evidence only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not rescue same-authored-mask preservation.
It confirms that the existing P29 object taxonomy is required for P30
survivability and aftereffect-readiness tests.
```

## Current Next Step

```text
Step 29 - Object-Level Survivability Gate
```

## Step 29 - Object-Level Survivability Gate

```text
e4_object_level_survivability_gate_evolved_subpocket_tracking_candidate
```

Purpose:

```text
Convert Step-28 replay-evolution evidence into an explicit object-level gate:
which object, if any, can carry future P29-style tests under this E4/bg0.45
setting?
```

Rationale:

```text
P29 already established that authored targets and evolved high-C pockets can be
different behaviorally relevant objects. Step 28 showed the same distinction
inside the P30 E4 replay/dose panel. Step 29 freezes the consequence: do not
continue with full authored-mask claims if the evolved subpocket is the object
that survives.
```

- [x] Consume Step-28 summary only.
- [x] Run no new simulation.
- [x] Gate four object candidates:
  - authored target,
  - evolved subpocket,
  - near-halo/edge structure,
  - tracked best-match object.
- [x] Fail the authored target if same-mask preservation is absent.
- [x] Pass the evolved subpocket only as a tracking candidate, not a same-mask
  or landscape-readiness claim.
- [x] Preserve the boundary:
  object-level survivability gate only,
  no P29 G-rung evidence,
  no candidate learning claim,
  no landscape-readiness claim.

Result:

```text
artifacts:
  analyzer: experiments/scripts/p30_build_step29_object_level_survivability_gate.py
  tests: tests/test_p30_step29_object_level_survivability_gate.py
  summary_md: outputs/p30/step29-object-level-survivability-gate-v1/p30_step29_object_level_survivability_gate_summary.md
  summary_json: outputs/p30/step29-object-level-survivability-gate-v1/p30_step29_object_level_survivability_gate_summary.json
  summary_config: experiments/configs/p30_step29_object_level_survivability_gate_v1.json
```

Gate decisions:

```text
authored_target:
  status: failed
  decision: reject_same_authored_mask_as_primary_p29_carrier

evolved_subpocket:
  status: tracking_candidate_pass
  decision: candidate_object_for_tracking_not_same_mask_claim

near_halo_or_edge_structure:
  status: exploratory_partial
  decision: exploratory_context_not_primary_carrier

tracked_best_match:
  status: required_for_future_p29_style_tests
  decision: future_claims_must_use_tracked_or_subpocket_object_not_full_authored_mask
```

Metrics:

```text
rows: 36

class counts:
  authored_subpocket_survives: 32
  near_halo_or_edge_survives: 2
  migrated_but_shape_overlap_persists: 1
  authored_mask_depleted_structure_relocates: 1

authored_target:
  preserved: 0 / 36
  mean authored delta: -0.518865
  min authored delta: -0.948496

evolved_subpocket:
  subpocket rows: 32 / 36
  subpocket fraction: 0.888889
  mean top1 Jaccard: 0.685092
  mean top5 Jaccard: 0.782117
  mean P@S1 top1 authored overlap: 0.363991
  mean top1 centroid shift px: 2.359869
```

Interpretation:

```text
The full authored mask fails as the primary carrier for future P29-style tests
in this E4/bg0.45 replay setting. The evolved high-C subpocket passes as a
tracking candidate, but only under tracked/subpocket object semantics.

This does not promote a candidate-learning or landscape-readiness claim. It
selects the correct object level for the next experiment.
```

Boundary:

```text
Step 29 emits an object-level survivability gate only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not promote the authored mask as replay-stable.
```

## Step 30 - Evolved-Subpocket Evidence and Comparator Gate

```text
evolved_subpocket_evidence_insufficient
```

Purpose:

```text
Test whether the Step-28/29 evolved-subpocket candidate is strong enough to
be carried forward as a future P29-style experimental object by comparing it
against same-run active-null pockets.
```

Detailed rationale:

```text
Step 28 showed that the full authored mask depletes while a smaller high-C
substructure often survives. Step 29 converted that into an object-level
survivability gate and rejected the full authored mask as the primary future
carrier. However, Step 29 did not prove that the target evolved pocket is
specific or stronger than active pockets elsewhere in the same run.

Step 30 therefore adds the missing comparator discipline. It asks whether the
east_organelle_pressure_baffle evolved pocket is both:

1. internally trackable from P@S0 to P@S1; and
2. better than active-null pockets in comparable west/south organelle baffle
   regions from the same run.

Presence of a high-C pocket is not enough. If active-null pockets are more
continuous than the target pocket, then the target cannot yet be promoted as
the correct future P29 object, even though the authored/evolved-object
distinction remains valid.
```

Method:

```text
Consume Step-27 replay-dose field dumps only.
Run no new CUDA simulation.
For each row, compute region-scoped top-10% C pockets at P@S0 and P@S1 for:
  target:
    east_organelle_pressure_baffle
  active-null comparators:
    west_organelle_pressure_baffle
    south_organelle_pressure_baffle

For each region, compute:
  top-10 P@S0/P@S1 Jaccard;
  top-10 centroid shift;
  P@S1 top-10 mass fraction;
  region mean delta;
  continuity score.

Gate:
  target tracking candidate requires:
    Jaccard >= 0.45
    P@S1 top-10 mass fraction >= 0.25
    centroid shift <= 8 px

  target active-null win requires:
    target continuity score - max eligible active-null continuity score >= 0.05
```

- [x] Add analyzer:
  `experiments/scripts/p30_build_step30_evolved_subpocket_evidence_gate.py`
- [x] Add test:
  `tests/test_p30_step30_evolved_subpocket_evidence_gate.py`
- [x] Consume Step-27 outputs only.
- [x] Compare target evolved pocket against same-run active-null pockets.
- [x] Preserve boundary:
  no P29 G-rung evidence,
  no candidate geometric learning claim,
  no landscape-readiness claim,
  no same-authored-mask persistence claim.

Result:

```text
artifacts:
  analyzer: experiments/scripts/p30_build_step30_evolved_subpocket_evidence_gate.py
  tests: tests/test_p30_step30_evolved_subpocket_evidence_gate.py
  summary_md: outputs/p30/step30-evolved-subpocket-evidence-gate-v1/p30_step30_evolved_subpocket_evidence_gate_summary.md
  summary_json: outputs/p30/step30-evolved-subpocket-evidence-gate-v1/p30_step30_evolved_subpocket_evidence_gate_summary.json
  summary_config: experiments/configs/p30_step30_evolved_subpocket_evidence_gate_v1.json
```

Gate summary:

```text
rows: 36
target tracking candidates: 0 / 36
active-null wins: 3 / 36
tracking + active-null wins: 0 / 36
mean target-minus-max-active-null continuity score: -0.306543
```

Pulse summary:

```text
pulse 0.0000:
  rows: 6
  target tracking candidates: 0
  active-null wins: 2
  mean target-null score: -0.269344
  mean target score: 0.358557

pulse 0.0025:
  rows: 6
  target tracking candidates: 0
  active-null wins: 1
  mean target-null score: -0.240081
  mean target score: 0.300748

pulse 0.0050:
  rows: 6
  target tracking candidates: 0
  active-null wins: 0
  mean target-null score: -0.399847
  mean target score: 0.238399

pulse 0.0100:
  rows: 6
  target tracking candidates: 0
  active-null wins: 0
  mean target-null score: -0.308833
  mean target score: 0.323191

pulse 0.0150:
  rows: 6
  target tracking candidates: 0
  active-null wins: 0
  mean target-null score: -0.346738
  mean target score: 0.317113

pulse 0.0250:
  rows: 6
  target tracking candidates: 0
  active-null wins: 0
  mean target-null score: -0.274416
  mean target score: 0.312674
```

Interpretation:

```text
Step 30 blocks a stronger evolved-subpocket handoff for the current
E4/bg0.45 selected-baffle branch. Under region-scoped top-pocket tracking,
the east target pocket is not internally stable enough to pass the declared
tracking gate, and it usually loses to the max same-run active-null pocket.

This does not invalidate the authored-target/evolved-pocket distinction.
It means the current east-organelle evolved subpocket is not yet the right
validated carrier for future P29-style aftereffect tests. Active pockets in
west/south baffle regions can be more continuous than the target pocket under
the same replay-dose conditions.
```

Method consequence:

```text
Do not retry P29 by simply replacing the authored mask with this target
evolved pocket. First search for an evolved object that is:

1. trackable within its own region;
2. better than same-run active-null pockets;
3. stable enough under the selected envelope/background regime;
4. explicitly declared as authored target, evolved subpocket, near-halo/edge,
   or tracked best-match object.
```

Boundary:

```text
Step 30 emits an evidence/comparator gate only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not recover same-authored-mask persistence.
It does not authorize the current evolved subpocket as a future P29 carrier.
```

## Current Next Step

```text
Step 31 - Coherence Carrier Census and Lineage Tracking
```

## Step 31 - Coherence Carrier Census and Lineage Tracking

```text
sharp_target_peak_broad_background_carrier_split
```

Purpose:

```text
Stop assuming the authored region or the Step-30 region-scoped pocket is the
correct object. Detect endogenous high-C coherence carriers across the full
grid and track their lineages from P@S0 to P@S1.
```

Rationale:

```text
Step 30 blocked a direct handoff of the current east evolved pocket because it
was not internally trackable under the region-scoped top-10 gate and lost to
same-run active-null pockets. The correct next question is not "which pulse
rescues the target?" but "what object does the PDE actually preserve?"

Step 31 therefore performs a full-grid carrier census. It does not start from
the authored mask. It detects connected high-C components at two thresholds:

  top 1%:
    sharp carrier peaks.

  top 5%:
    broader carrier body/support.

It then tracks P@S0 components to P@S1 by overlap, centroid shift, and mass
ratio, and labels each carrier by overlap with the authored target, active-null
regions, or background/unmapped support.
```

- [x] Add analyzer:
  `experiments/scripts/p30_build_step31_coherence_carrier_census.py`
- [x] Add test:
  `tests/test_p30_step31_coherence_carrier_census.py`
- [x] Consume Step-27 field dumps only.
- [x] Run no new simulation.
- [x] Detect full-grid high-C connected components.
- [x] Track component lineages from P@S0 to P@S1.
- [x] Compare target-labeled, active-null-labeled, and background/unmapped
  carriers.
- [x] Preserve boundary:
  no P29 G-rung evidence,
  no candidate geometric learning claim,
  no landscape-readiness claim,
  no same-authored-mask persistence claim.

Result:

```text
artifacts:
  analyzer: experiments/scripts/p30_build_step31_coherence_carrier_census.py
  tests: tests/test_p30_step31_coherence_carrier_census.py
  summary_md: outputs/p30/step31-coherence-carrier-census-v1/p30_step31_coherence_carrier_census_summary.md
  summary_json: outputs/p30/step31-coherence-carrier-census-v1/p30_step31_coherence_carrier_census_summary.json
  summary_config: experiments/configs/p30_step31_coherence_carrier_census_v1.json
```

Gate summary:

```text
analyzed row entries: 72
top lineage target count: 34
top lineage active-null count: 0
top lineage background/unmapped count: 38
top lineage target fraction: 0.472222
top lineage active-null fraction: 0.000000
top lineage background/unmapped fraction: 0.527778
top-1 target fraction: 0.916667
top-5 background/unmapped fraction: 0.972222
```

Threshold summary:

```text
top 1%:
  rows: 36
  mean P0 components: 1.194444
  mean P1 components: 1.083333
  mean stable lineages: 0.944444
  target top lineages: 33
  active-null top lineages: 0
  background/unmapped top lineages: 3
  mean top lineage score: 0.577036

top 5%:
  rows: 36
  mean P0 components: 1.194444
  mean P1 components: 1.055556
  mean stable lineages: 0.861111
  target top lineages: 1
  active-null top lineages: 0
  background/unmapped top lineages: 35
  mean top lineage score: 0.613953
```

Interpretation:

```text
Step 31 shows that the selected E4/bg0.45 baffle branch is not simply wrong,
but the object we were comparing was under-specified.

At the sharpest carrier scale, the target region usually contains the dominant
top-1% high-C carrier peak. At the broader carrier scale, the dominant top-5%
support is almost always background/unmapped rather than target-labeled.

This means the current structure is better described as:

  target peak on a broader carrier substrate

not:

  self-contained authored target carrier

and not:

  active-null carrier dominance

This resolves part of the Step-30 tension. Region-scoped top-10 tracking failed
because the broader object is not identical to the target region. Full-grid
top-1 tracking shows a target-associated sharp carrier peak, while top-5 shows
that its support/body extends beyond the authored target classification.
```

Method consequence:

```text
The next experiment should not pulse only the authored mask, and it should not
promote the target peak alone as the whole carrier. It should explicitly test
peak-body carrier structure:

  carrier peak:
    top-1% target-associated high-C component.

  carrier body:
    top-5% broader background/unmapped component supporting the peak.

  comparison object:
    active-null or background carrier body without the same target peak.

Future P29-style attempts should perturb or track the peak-body pair, not only
the authored mask or only the region-scoped pocket.
```

Boundary:

```text
Step 31 emits a carrier-ecology census only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not recover same-authored-mask persistence.
It does not authorize immediate P29 retry.
```

## Current Next Step

```text
Step 32 - Peak-Body Carrier Relation Probe
```

## Step 32 - Peak-Body Carrier Relation Probe

```text
peak_body_carrier_relation_confirmed_non_promoting
```

Purpose:

```text
Test whether the Step-31 split object is a real coupled carrier relation:
a target-associated sharp top-1% peak embedded in a broader top-5%
background/unmapped carrier body.
```

Rationale:

```text
Step 31 found that the target region usually contains the sharp top-1% carrier
peak, while the broader top-5% carrier body is usually background/unmapped.
That could have been a threshold artifact. Step 32 directly tests the relation:

  peak:
    dominant top-1% high-C component.

  body:
    top-5% component containing the peak.

The relevant question is whether the peak and body are coupled and stable from
P@S0 to P@S1. If yes, future perturbations should target the peak-body carrier
relation rather than the full authored mask or the peak alone.
```

- [x] Add analyzer:
  `experiments/scripts/p30_build_step32_peak_body_carrier_relation_probe.py`
- [x] Add test:
  `tests/test_p30_step32_peak_body_carrier_relation_probe.py`
- [x] Consume Step-27 field dumps only.
- [x] Run no new simulation.
- [x] Identify dominant top-1% peak and containing top-5% body.
- [x] Track peak and body from P@S0 to P@S1.
- [x] Classify peak/body relation.
- [x] Preserve boundary:
  no P29 G-rung evidence,
  no candidate geometric learning claim,
  no landscape-readiness claim,
  no same-authored-mask persistence claim.

Result:

```text
artifacts:
  analyzer: experiments/scripts/p30_build_step32_peak_body_carrier_relation_probe.py
  tests: tests/test_p30_step32_peak_body_carrier_relation_probe.py
  summary_md: outputs/p30/step32-peak-body-carrier-relation-probe-v1/p30_step32_peak_body_carrier_relation_probe_summary.md
  summary_json: outputs/p30/step32-peak-body-carrier-relation-probe-v1/p30_step32_peak_body_carrier_relation_probe_summary.json
  summary_config: experiments/configs/p30_step32_peak_body_carrier_relation_probe_v1.json
```

Gate summary:

```text
rows: 36
relation class counts:
  persistent_target_peak_on_background_body: 31
  target_peak_on_background_body_stage_changed: 2
  non_target_peak_on_background_body: 2
  target_peak_on_target_body: 1

persistent target-peak/background-body rows: 31 / 36
peak-body coupled rows: 35 / 36
peak stable rows: 35 / 36
body stable rows: 36 / 36
mean peak lineage score: 0.567681
mean body lineage score: 0.613953
mean P0 peak mass fraction of body: 0.400549
mean P1 peak mass fraction of body: 0.473456
```

Pulse summary:

```text
pulse 0.0000:
  persistent split: 6 / 6
  coupled: 6 / 6
  peak stable: 6 / 6
  body stable: 6 / 6

pulse 0.0025:
  persistent split: 4 / 6
  coupled: 6 / 6
  peak stable: 6 / 6
  body stable: 6 / 6

pulse 0.0050:
  persistent split: 5 / 6
  coupled: 5 / 6
  peak stable: 5 / 6
  body stable: 6 / 6

pulse 0.0100:
  persistent split: 5 / 6
  coupled: 6 / 6
  peak stable: 6 / 6
  body stable: 6 / 6

pulse 0.0150:
  persistent split: 6 / 6
  coupled: 6 / 6
  peak stable: 6 / 6
  body stable: 6 / 6

pulse 0.0250:
  persistent split: 5 / 6
  coupled: 6 / 6
  peak stable: 6 / 6
  body stable: 6 / 6
```

Interpretation:

```text
Step 32 confirms that the Step-31 split is not just a threshold artifact.
The selected E4/bg0.45 branch usually forms a stable carrier relation:

  a sharp target-associated coherence peak
  embedded in a broader background/unmapped carrier body.

This explains why earlier same-mask and region-scoped pocket tests were
misleading. The authored target catches the peak, but not the whole carrier
body. The region-scoped top-pocket gate can fail because it is sampling the
wrong object boundary. The active-null pockets can look more continuous because
they may sample body-like support rather than the target peak-body relation.
```

Detailed object-tracking interpretation:

```text
Step 32 gives the first usable object-tracking primitive for this PDE setting:

  object identity is not the authored mask;
  object identity is not the max-C peak alone;
  object identity is not the broad support body alone;
  object identity is the persistent relation between a peak and its carrier
  body.

The current best interpretation is:

  initial nonzero coherence pool
    -> dynamics concentrate coherence into a sharp target-associated peak
    -> a broader lower-density carrier body remains as a geometric footprint
    -> peak and body stay coupled from P@S0 to P@S1.

This can be described informally as a "geometry ghost" only if that phrase means:

  a persistent lower-density carrier footprint left by the broader coherence
  pool and still detectable as top-5% support.

It should not mean:

  an empty region with zero coherence.

The body still carries coherence, but it carries it at lower density than the
sharp peak. It is therefore visible as broad carrier support rather than as the
top-1% concentration.
```

Why this matters:

```text
Earlier P29/P30 attempts implicitly treated masks as objects. That was the
wrong ontology for this field. A mask is an Eulerian sampling window. The
coherence object can shrink, concentrate, drift, and leave a lower-density
footprint while preserving relational identity.

Step 32 suggests the correct object-tracking unit is:

  peak-body carrier relation

rather than:

  authored region
  fixed mask
  peak-only pocket
  same-area local null

This reframes future aftereffect tests. A history-dependent response should be
tested against the relation:

  did prior engagement change the peak,
  the body,
  or the peak-body coupling?

not merely:

  did the original authored mask retain more mean C?
```

Candidate object-tracking primitive:

```text
peak:
  top-1% high-C carrier component;
  usually target-associated in this branch.

body:
  top-5% carrier component containing the peak;
  usually background/unmapped by authored geometry.

coupling:
  peak remains embedded in the body at P@S0 and P@S1.

lineage:
  peak and body are separately tracked by overlap, centroid shift, and mass
  ratio.

identity:
  an object persists if the relation persists, even if the authored mask mean
  depletes.
```

Evidence supporting the primitive:

```text
rows: 36
persistent target-peak/background-body rows: 31 / 36
peak-body coupled rows: 35 / 36
peak stable rows: 35 / 36
body stable rows: 36 / 36
mean peak lineage score: 0.567681
mean body lineage score: 0.613953

This is stronger than the previous same-mask interpretation because same-mask
retention failed, while relational carrier tracking remained highly consistent.
```

Current limits:

```text
The primitive is established only for the selected E4/bg0.45 Step-27 branch.
It is not yet a general object theory for all envelopes or landscapes.
It does not prove P29 aftereffect, learning, persistence, or functional
retuning.
It does not prove that perturbing the peak-body relation will be stabilizing.
It does not identify whether the body is causal support, residual footprint, or
both.

Those require explicit perturbation/control steps.
```

Method consequence:

```text
Future P29-style work should not perturb:

  authored mask alone;
  evolved peak alone;
  broad background body alone.

It should define a carrier object with two coupled parts:

  peak region:
    sharp high-C target-associated carrier peak.

  body region:
    broader top-5% support containing the peak, even if classified as
    background/unmapped by authored geometry.

Controls should include:
  active-null bodies without target peak;
  target peaks without comparable body, if found;
  body-matched perturbation controls.
```

Boundary:

```text
Step 32 emits a peak-body carrier relation only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not recover same-authored-mask persistence.
It does not authorize immediate P29 retry without a peak-body perturbation
and control protocol.
```

## Current Next Step

```text
Step 33 - Peak-Body Perturbation Probe
```

## Step 33 - Peak-Body Perturbation Probe

```text
peak_body_perturbation_probe_mixed_non_promoting
```

Purpose:

```text
Test whether perturbing the peak-body relation identified in Step 32 preserves
the carrier relation better than perturbing the authored mask, the peak alone,
the body alone, or an active-null body.
```

Rationale:

```text
Step 32 established a strong observational object-tracking primitive:

  sharp target-associated peak
  embedded in broader background/unmapped body.

Step 33 asks whether this object model is also the right intervention model.
If the peak-body relation is the true carrier object, then perturbing the
relation might preserve peak/body lineage better than perturbing the authored
mask or a competing active-null body.
```

Implementation:

```text
seed: 2701
envelope: E4_p21e_adaptive_homeostat_i50_counterexample
background: 0.45
ratio: 0.10
pulse fraction: 0.01
steps: 600
authority: C_initialized_replay_only

profiles:
  authored_mask_load
  peak_only_load
  body_only_load
  peak_body_union_load
  active_null_body_load
```

Technical note:

```text
Carrier masks were derived from Step-27 downsampled field dumps and then
nearest-neighbor upsampled back to native 512x512 before being passed to the
P29 replay harness. An initial dry-run exposed the shape mismatch; the runner
was corrected before the accepted Step-33 execution.
```

- [x] Add runner:
  `experiments/scripts/p30_run_step33_peak_body_perturbation_probe.py`
- [x] Add test:
  `tests/test_p30_step33_peak_body_perturbation_probe.py`
- [x] Run five single-seed profiles on CUDA.
- [x] Analyze peak/body relation after replay.
- [x] Preserve boundary:
  no P29 G-rung evidence,
  no candidate geometric learning claim,
  no landscape-readiness claim,
  no same-authored-mask persistence claim.

Result:

```text
artifacts:
  runner: experiments/scripts/p30_run_step33_peak_body_perturbation_probe.py
  tests: tests/test_p30_step33_peak_body_perturbation_probe.py
  manifest: outputs/p30/step33-peak-body-perturbation-probe-v1/p30_step33_peak_body_perturbation_probe_manifest.json
  summary_md: outputs/p30/step33-peak-body-perturbation-probe-v1/p30_step33_peak_body_perturbation_probe_summary.md
  summary_json: outputs/p30/step33-peak-body-perturbation-probe-v1/p30_step33_peak_body_perturbation_probe_summary.json
  summary_config: experiments/configs/p30_step33_peak_body_perturbation_probe_v1.json
```

Profile summary:

```text
active_null_body_load:
  coupled: 1 / 1
  persistent split: 1 / 1
  peak stable: 1 / 1
  body stable: 1 / 1
  peak lineage score: 0.615575
  body lineage score: 0.505890

authored_mask_load:
  coupled: 1 / 1
  persistent split: 1 / 1
  peak stable: 1 / 1
  body stable: 1 / 1
  peak lineage score: 0.686794
  body lineage score: 0.624080

body_only_load:
  coupled: 1 / 1
  persistent split: 1 / 1
  peak stable: 1 / 1
  body stable: 1 / 1
  peak lineage score: 0.431866
  body lineage score: 0.569160

peak_body_union_load:
  coupled: 1 / 1
  persistent split: 0 / 1
  relation class: target_peak_on_target_body
  peak stable: 1 / 1
  body stable: 1 / 1
  peak lineage score: 0.604929
  body lineage score: 0.614644

peak_only_load:
  coupled: 1 / 1
  persistent split: 0 / 1
  relation class: target_peak_on_target_body
  peak stable: 1 / 1
  body stable: 1 / 1
  peak lineage score: 0.564899
  body lineage score: 0.616671
```

Interpretation:

```text
Step 33 confirms that the peak-body relation is robust under several
interventions, but it does not show that peak-body loading outperforms the
authored-mask control.

All five profiles preserve peak/body coupling and peak/body stability in this
single-seed probe. The authored-mask load has the strongest combined peak and
body lineage scores. Peak-only and peak-body-union loads keep coupling but
change the relation class from:

  persistent_target_peak_on_background_body

to:

  target_peak_on_target_body

This suggests that loading the peak or peak+body can pull the broader body into
the target-labeled support, rather than simply preserving the original
target-peak/background-body split.
```

What we learned:

```text
The peak-body relation is not fragile. It survives authored, peak, body, union,
and active-null-body perturbation in the tested row.

However, "perturb the relation" is not automatically better than perturbing
the authored mask. The old authored-mask intervention may still couple well
because it overlaps the target-associated peak and part of the carrier body.

The relevant next distinction is therefore not:

  authored mask vs peak-body object

but:

  which perturbation changes the peak/body relation class, mass partition,
  and carrier-body extent in a controlled way?
```

Boundary:

```text
Step 33 is a single-seed P30 intervention probe only.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not prove peak-body loading is superior.
It does not establish multi-seed robustness.
```

## Current Next Step

```text
Step 34 - Peak-Body Relation Change Audit

Analyze Step-33 fields in more detail to determine how each intervention
changes:

  peak/body mass partition,
  body extent,
  relation class,
  target-vs-background overlap,
  and whether target_peak_on_target_body is a stabilization, overloading, or
  labeling artifact.

Do this analysis before launching more Step-33 seeds.
```

## Step 34 - Peak-Body Relation Change Audit

```text
relation_change_audit_authored_mask_best_single_seed_non_promoting
```

Purpose:

```text
Audit the Step-33 peak/body intervention results without running new
simulations, focusing on what changed in relation class, mass partition,
target-vs-background body labeling, and peak/body lineage.
```

Rationale:

```text
Step 33 showed that every tested perturbation preserved peak/body coupling,
but it also showed that peak-only and peak-body-union perturbations changed
the relation class. Before running more seeds, Step 34 checks whether that
change looks like stabilization, overloading, or a threshold/label transition.
```

Implementation:

```text
analysis-only input:
  outputs/p30/step33-peak-body-perturbation-probe-v1/p30_step33_peak_body_perturbation_probe_summary.json

outputs:
  script: experiments/scripts/p30_build_step34_peak_body_relation_change_audit.py
  test: tests/test_p30_step34_peak_body_relation_change_audit.py
  summary_json: outputs/p30/step34-peak-body-relation-change-audit-v1/p30_step34_peak_body_relation_change_audit_summary.json
  summary_md: outputs/p30/step34-peak-body-relation-change-audit-v1/p30_step34_peak_body_relation_change_audit_summary.md
  config_copy: experiments/configs/p30_step34_peak_body_relation_change_audit_v1.json
```

- [x] Add relation-change audit builder.
- [x] Add focused unit tests for endpoint transition classification.
- [x] Build Step-34 summary from Step-33 JSON.
- [x] Preserve boundary:
  no P29 G-rung evidence,
  no candidate geometric learning claim,
  no landscape-readiness claim,
  no peak-body intervention promotion.

Profile audit:

```text
active_null_body_load:
  combined peak/body lineage score: 0.560733
  endpoint transition: background_body_split_preserved
  body target-overlap delta: -0.001424
  peak mass-fraction delta: +0.135853

authored_mask_load:
  combined peak/body lineage score: 0.655437
  endpoint transition: background_body_split_preserved
  body target-overlap delta: +0.000000
  peak mass-fraction delta: +0.088326

body_only_load:
  combined peak/body lineage score: 0.500513
  endpoint transition: background_body_split_preserved
  body target-overlap delta: +0.000000
  peak mass-fraction delta: +0.073962

peak_body_union_load:
  combined peak/body lineage score: 0.609786
  endpoint transition: target_body_at_p0_relaxes_to_background_body_at_p1
  body target-overlap delta: -0.006031
  peak mass-fraction delta: +0.056292

peak_only_load:
  combined peak/body lineage score: 0.590785
  endpoint transition: target_body_at_p0_relaxes_to_background_body_at_p1
  body target-overlap delta: -0.006827
  peak mass-fraction delta: +0.060160
```

Interpretation:

```text
All Step-33 profiles preserve peak/body coupling and stable peak/body lineage
in this single-seed audit. The peak-body relation is therefore robust, but the
audit does not promote peak/body loading as a better intervention.

The authored-mask load is the strongest profile by combined peak/body lineage
score. This matters because it means the original authored target is not
automatically obsolete as an intervention mask. In this specific row, it still
couples well to the peak/body carrier relation.

Peak-only and peak-body-union loads are the relation-changing cases, but the
change is not straightforward evidence of stabilization. Their P@S0 endpoint
has a target-labeled body, while the P@S1 endpoint relaxes back to a
background/unmapped body label. This makes them relation-change probes, not
promotion candidates.

The body-only load is weakest for the peak. That supports the current model
that the broad body alone is not enough; the sharp target-associated peak
remains a necessary part of the carrier relation.

The active-null-body load is non-disruptive but not strongest. That suggests
the target peak/body relation is robust to an unrelated active-body load, but
it does not establish target-specific reinforcement or P29 readiness.
```

Correction to Step-33 shorthand:

```text
The Step-33 statement that peak-only and peak-body-union "change the relation
class to target_peak_on_target_body" was too coarse.

Step 34 shows the more precise transition:

  P@S0 endpoint:
    target-labeled body

  P@S1 endpoint:
    background/unmapped body

So the target-body cases should be treated as endpoint-specific relation
changes, not as persistent conversion of the carrier body into the authored
target.
```

Boundary:

```text
Step 34 is a single-seed analysis-only audit.
It emits no P29 G-rung.
It emits no candidate geometric learning claim.
It emits no landscape-readiness claim.
It does not prove peak-body loading is superior.
It does not establish multi-seed robustness.
```

## Current Next Step

```text
Step 35 - Peak-Body Intervention Replication or Profile Redesign
```

Decision point:

```text
Do not blindly repeat all Step-33 profiles.

Step 34 suggests two viable paths:

1. Replication path:
   rerun the strongest/comparison profiles across more seeds:
     authored_mask_load
     peak_body_union_load
     peak_only_load
     active_null_body_load

   Purpose:
     test whether authored-mask-best and endpoint-specific target-body
     relaxation survive beyond seed 2701.

2. Profile-redesign path:
   design a ratio-preserving peak/body load instead of uniform loading over
   the peak or body.

   Purpose:
     test whether preserving the native peak/body mass partition stabilizes
     the carrier relation better than uniform mask loading.

The safer immediate next step is replication if the goal is confidence.
The more informative next step is profile redesign if the goal is mechanism.
```

## Method Addendum - Regime-Scoped Structure Contract

```text
rc_sim_regime_scoped_structure_method_added
```

Purpose:

```text
Convert the Paper-30 methodological synthesis into an operational contract for
future P30/P29 steps.
```

Rationale:

```text
Steps 1-34 show that RC-sim experiments become misleading when they search for
universal landscape quality, assume authored masks are the object, or compare
non-equivalent interventions by one scalar score.

The next steps must therefore begin from declared regime, declared substrate
ecology, declared intended property, and declared carrier expectation before
running or interpreting effects.
```

This addendum implements the main-paper method:

```text
Declare conditions and scope before searching for effects.
```

### Required Pre-Run Declarations

Every future P30 or P29-return experiment must declare:

```text
runtime_regime:
  envelope id;
  envelope class:
    adaptive_slow_design,
    adaptive_fast_stress,
    fixed_control,
    or explicitly new;
  domain/homeostasis behavior;
  cadence;
  resolution;
  readback/downsample policy;
  operator telemetry authority if used.

substrate_ecology:
  background level;
  foreground delta;
  local foreground/background ratio;
  total C mass;
  mask support size;
  support/reservoir/pocket structures;
  coherence operating-range rationale.

intended_property:
  the structural behavior being tested.
  Examples:
    same-mask retention;
    carrier-compatible stimulation;
    peak-body coupling;
    selective permeability;
    bounded-probe response;
    local/null-specific aftereffect;
    active-null-replicated aftereffect;
    tensor-shape contrast;
    flux-curvature alignment.

authored_proposal:
  source-defined mask, landscape region, scaffold, reservoir, perturbation
  mask, or pulse profile.
  This is not automatically the observed carrier.

expected_carrier:
  the object expected to survive or mediate the property.
  Examples:
    authored target;
    evolved pocket;
    carrier peak;
    carrier body;
    peak-body relation;
    shifted-pocket pair;
    reservoir-supported basin.

comparison_policy:
  shifted/local nulls;
  active nulls;
  body-matched controls;
  authored-mask controls;
  peak-only/body-only ablations;
  same-support-regime requirement or explicit mismatch label.

claim_ceiling:
  maximum possible claim if the row passes.
  Must be stated before execution.
```

### Required Post-Run Classifications

Every result must classify:

```text
observed_carrier:
  what the PDE actually preserved or formed.

carrier_relation:
  whether the object is:
    authored-mask-like,
    evolved-pocket-like,
    peak-only,
    body-only,
    peak-body relation,
    reservoir-supported,
    null/body-dominated,
    or unresolved.

support_regime:
  same_support_regime,
  different_support_regime,
  support_regime_unresolved.

intervention_object:
  what was actually perturbed.

metric_scope:
  what the reported number measures.
  Example:
    peak/body lineage continuity,
    target mean-C retention,
    local-null margin,
    active-null margin,
    tensor-shape contrast,
    flux-Hessian direction alignment.

claim_status:
  emitted,
  unavailable,
  blocked,
  failed,
  or diagnostic_only.
```

### Intervention-Object Ladder

Future runs must not collapse intervention objects into one scalar ranking.
The object perturbed determines the question being asked.

```text
authored_mask_load:
  Perturbs the designed/source-defined region.
  It asks whether the authored proposal still couples to the PDE-formed
  carrier.

evolved_pocket_load:
  Perturbs a field-derived high-C substructure.
  It asks whether the evolved concentration pocket is the behaviorally
  relevant object.

peak_only_load:
  Perturbs the sharp high-C carrier peak.
  It asks whether the peak alone is sufficient to preserve or move the carrier
  relation.

body_only_load:
  Perturbs the broader carrier body without the peak.
  It asks whether lower-density support is sufficient without the peak.

peak_body_union_load:
  Perturbs the detected peak-body object.
  It asks whether the coupled carrier relation behaves as the correct
  intervention object.

active_null_body_load:
  Perturbs a non-target active body.
  It asks whether the target effect is specific against active competing
  support in the same environment.

local_or_shifted_null_load:
  Perturbs a nearby or shifted comparator.
  It asks whether the target beats local support, or whether the supposed null
  is actually sampling the same or stronger support regime.

reservoir_or_shoulder_load:
  Perturbs structured support near or separated from the target.
  It asks whether support improves carrier survival without becoming a
  takeover substrate or invalidating comparability.
```

Operational rule:

```text
A shared metric may audit these interventions, but it may not rank them as
scientifically equivalent unless the intended property is also the same.
```

Example from Step 34:

```text
authored_mask_load had the highest single-seed combined peak/body lineage
continuity score.

That means only:
  under that continuity metric, in that row, authored_mask_load preserved the
  measured peak/body lineage best.

It does not mean:
  authored_mask_load is the correct reinforcement protocol;
  peak_body_union_load failed;
  peak_only_load is globally worse;
  all profiles are equivalent interventions.
```

### LoB / RC Property-Language Rule

Language of Becoming terms may be used to define intended properties, not to
promote evidence.

Allowed as property language:

```text
bounded probe;
selective permeability;
basin deepening;
carrier-compatible stimulation;
compression/stress;
abundance/capacity;
resonance/compatibility;
repair vs reinforcement.
```

Blocked as unsupported evidence language:

```text
this run proves experience;
this scaffold learned;
this basin understands;
this perturbation is semantically meaningful;
this is agency, spark, collapse, or cognitive learning.
```

Required translation:

```text
LoB/RC term
  -> measurable structural property
  -> authored proposal
  -> declared regime
  -> observed carrier
  -> comparator result
  -> bounded claim.
```

### Regime-Scoped Abstraction Rule

Future design rules must be abstracted only after scoped replication.

Valid order:

```text
1. Declare regime and property.
2. Discover observed carrier.
3. Test carrier against same-regime comparators.
4. Repeat across seeds and nearby variants.
5. Abstract a design rule.
6. Treat cross-regime transfer as a separate experiment.
```

Invalid order:

```text
1. Find one strong-looking row.
2. Promote it to landscape quality.
3. Transfer it across envelopes.
4. Treat failures as noise.
```

### Consequence For Step 35

Step 35 must choose its purpose before execution.

If Step 35 is replication:

```text
purpose:
  confidence check.

minimum profiles:
  authored_mask_load;
  peak_body_union_load;
  peak_only_load;
  active_null_body_load.

required question:
  do the Step-34 endpoint transitions and lineage-continuity patterns survive
  beyond seed 2701?

claim ceiling:
  multi-seed intervention-object audit only;
  no P29 G-rung;
  no landscape readiness.
```

If Step 35 is profile redesign:

```text
purpose:
  mechanism check.

minimum profile:
  ratio-preserving or carrier-density-preserving peak/body load.

required question:
  does preserving the native peak/body mass partition behave differently from
  uniform peak/body loading?

claim ceiling:
  redesigned intervention candidate only;
  no P29 G-rung;
  no landscape readiness until replicated against local and active carrier
  comparators.
```

### Method Boundary

This addendum is a method lock, not an empirical promotion.

Allowed:

```text
Future P30/P29 experiments must be regime-scoped, carrier-aware, comparator-
explicit, and claim-ceiling-limited.
```

Blocked:

```text
general RC object theory;
universal landscape quality;
cross-envelope success without replication;
candidate learning from carrier discovery alone;
experience, agency, semantic transfer, formal spark, or collapse.
```

## Step 35 - Regime-Scoped Peak-Body Preservation Test

Status:

```text
complete
```

Purpose:

```text
Test whether the Regime-Scoped Structure Method can preserve a detected
peak-body carrier under a declared E4 slow-adaptive substrate, without
promoting P29 learning evidence.
```

This step combines the two Step-35 branches that the method addendum allowed:

```text
35A replication lane:
  Repeat the Step-33 intervention-object ladder across seeds 2701, 2702,
  and 2703.

35B profile-redesign lane:
  Add a density-preserving peak-body profile that respects the carrier's
  evolved C-density distribution instead of loading the detected body
  uniformly.
```

Declared scope:

```text
paper:
  P30 only

regime:
  E4_p21e_adaptive_homeostat_i50_counterexample

regime class:
  adaptive_slow_design

substrate:
  selected baffle prior, bg=0.45, ratio=0.10

target:
  east_organelle_pressure_baffle

carrier:
  target-associated top-1% peak embedded in broader top-5% body

steps:
  600

seeds:
  2701, 2702, 2703

pulse fraction:
  0.01 of authored target initial mass

authority:
  C_initialized_replay_only
```

Profiles:

```text
35A authored_mask_load:
  Baseline/control. Perturbs the source-defined designed region.

35A peak_only_load:
  Perturbs only the sharp high-C carrier peak.

35A peak_body_union_load:
  Perturbs the full detected peak-body carrier object uniformly.

35A active_null_body_load:
  Perturbs an active non-target body comparator.

35B density_preserving_peak_body_load:
  Perturbs the detected body using external native-grid weights derived from
  the Step-27 zero-pulse P@S0 carrier density.
```

The 35B profile required a narrow harness extension:

```text
external_weighted_load:
  opt-in P29 replay-harness profile;
  uses caller-supplied native-grid nonnegative weights;
  masks weights by the declared perturbation mask;
  normalizes weights before applying fixed pulse mass;
  reuses the exact S0-derived profile for P@S1.
```

Default-path boundary:

```text
No simulation-v22 solver code changed.
No default P29/P30 runner path changes behavior.
external_weighted_load is used only when explicitly requested.
```

Acceptance gate:

```text
minimum candidate:
  at least 2/3 seeds pass peak/body coupling and lineage thresholds;
  endpoint transition is background_body_split_preserved;
  target profile beats same-seed active_null_body_load by >= 0.05 continuity
  margin in at least 2/3 seeds.

stronger candidate:
  minimum candidate gate passes;
  profile also matches or exceeds authored_mask_load without endpoint artifact.
```

Thresholds:

```text
peak_lineage_score >= 0.55
body_lineage_score >= 0.60
active_null_margin >= 0.05
```

Interpretation rule:

```text
authored_mask_load is not a profile that must be beaten for every claim.
It is a baseline/control asking whether the designed region still couples to
the evolved carrier.

density_preserving_peak_body_load asks a different question:
whether respecting the carrier's evolved density partition preserves the
peak-body relation better than uniform carrier loading.
```

Outputs:

```text
runner:
  experiments/scripts/p30_run_step35_peak_body_preservation_test.py

summary:
  outputs/p30/step35-peak-body-preservation-test-v1/
  p30_step35_peak_body_preservation_test_summary.json

config mirror:
  experiments/configs/p30_step35_peak_body_preservation_test_v1.json
```

Claim ceiling:

```text
multi-seed regime-scoped intervention-object audit;
possible peak-body preservation candidate;
no P29 G-rung evidence;
no candidate geometric learning claim;
no landscape-readiness claim;
no universal parameter or cross-regime claim.
```

Result:

```text
verdict:
  density_preserving_peak_body_preservation_candidate_non_promoting

rows:
  15 / 15 passed

candidate profiles under declared gate:
  authored_mask_load
  density_preserving_peak_body_load
```

Profile summary:

```text
active_null_body_load:
  pass 0 / 3
  combined mean 0.368060
  endpoint transitions:
    background_body_split_preserved: 2
    other_body_label_transition: 1

authored_mask_load:
  pass 2 / 3
  combined mean 0.626862
  active-null margin pass 3 / 3
  mean target-active margin +0.258802
  endpoint transitions:
    background_body_split_preserved: 3

density_preserving_peak_body_load:
  pass 2 / 3
  combined mean 0.619586
  active-null margin pass 3 / 3
  mean target-active margin +0.251526
  endpoint transitions:
    background_body_split_preserved: 2
    target_body_persistent: 1

peak_body_union_load:
  pass 1 / 3
  combined mean 0.585858
  active-null margin pass 2 / 3
  mean target-active margin +0.217798
  endpoint transitions:
    background_body_split_preserved: 2
    target_body_at_p0_relaxes_to_background_body_at_p1: 1

peak_only_load:
  pass 1 / 3
  combined mean 0.594685
  active-null margin pass 2 / 3
  mean target-active margin +0.226625
  endpoint transitions:
    background_body_split_preserved: 2
    target_body_at_p0_relaxes_to_background_body_at_p1: 1
```

Per-seed interpretation:

```text
authored_mask_load:
  seed2701 pass
  seed2702 pass
  seed2703 blocked by body_lineage_below_threshold

density_preserving_peak_body_load:
  seed2701 pass
  seed2702 pass
  seed2703 blocked only by endpoint transition:
    target_body_persistent

peak_body_union_load:
  seed2701 blocked by endpoint artifact;
  seed2702 blocked by weak peak lineage;
  seed2703 pass.

peak_only_load:
  seed2701 blocked by endpoint artifact;
  seed2702 pass;
  seed2703 blocked by weak body lineage.
```

Critical interpretation:

```text
Step 35 validates the regime-scoped method as useful, but not in a simple
"redesigned profile beats authored profile" sense.

authored_mask_load remains a strong baseline. It passed the same seed-count
gate as density_preserving_peak_body_load and had the highest mean combined
score.

density_preserving_peak_body_load is still a real candidate because it passed
2/3 seed preservation and beat active-null support in 3/3 seeds. Its seed2703
failure is not weak lineage; it is a stricter endpoint-class failure
(target_body_persistent), which may indicate stronger attachment to the
authored target rather than collapse.

uniform peak/body and peak-only profiles remain informative but weaker under
the declared preservation gate.
```

Current boundary:

```text
P30 has now shown that a declared regime + observed carrier + declared
intervention-object ladder can produce scoped preservation candidates.

It has not shown:
  P29 learning;
  G-rung aftereffect evidence;
  landscape readiness;
  universal reinforcement;
  cross-envelope transfer.
```

## Step 36 - Property-Driven Geometry Search Contract

Status:

```text
complete_contract_only_no_cuda
```

Purpose:

```text
Turn the Step-35 preservation result into a disciplined geometry-search
contract before generating new landscape variants.
```

This step is documentation/configuration only. It should not run CUDA
simulations.

Reason:

```text
Step 35 showed that peak-body preservation can be measured as a
regime-scoped property, but it did not yet search for better geometries.

Before geometry search begins, P30 must lock:
  the property being optimized;
  the regime where the property is meaningful;
  the geometry parameters allowed to vary;
  the comparator policy;
  and the claim ceiling.
```

Contract fields:

```text
property_id:
  peak_body_preservation

regime_id:
  E4_p21e_adaptive_homeostat_i50_counterexample

regime_class:
  adaptive_slow_design

substrate_operating_range:
  bg=0.45
  ratio=0.10
  pulse_fraction=0.01

locked_seed_for_screen:
  2701

stability_audit_seeds:
  2701
  2702
  2703

target_region:
  east_organelle_pressure_baffle

observed_carrier:
  target-associated top-1% peak inside broader top-5% body

allowed_profiles:
  authored_mask_load
  density_preserving_peak_body_load
  active_null_body_load

diagnostic_profiles_optional:
  peak_body_union_load
  peak_only_load
```

Geometry parameter space:

```text
baseline_selected_baffle:
  unchanged Step-35 source geometry.

wider_basin_lip:
  expand the authored basin/body footprint to better match the PDE-selected
  top-5% body.

narrower_basin_lip:
  contract basin support to test whether tighter footprint improves lineage
  or causes spill.

soft_shoulder_added:
  add graded support around the carrier body to absorb perturbation without
  creating active-null-like takeover.

outer_saddle_drain:
  add or shift nearby saddles to drain excess perturbation mass away from the
  carrier core without draining the peak/body relation.

body_footprint_matched_expansion:
  explicitly align authored support with the observed Step-35 carrier body.
```

Success gates:

```text
minimum preservation candidate:
  peak_lineage_score >= 0.55
  body_lineage_score >= 0.60
  peak_body_coupled = true
  endpoint transition = background_body_split_preserved
  target-active margin >= 0.05

screen candidate:
  passes minimum gate on seed2701.

stability candidate:
  passes minimum gate on at least 2/3 seeds.

strong stability candidate:
  stability candidate;
  active-null margin passes in 3/3 seeds;
  no endpoint artifact;
  no local-null takeover if local-null audit is run.
```

Claim ceiling:

```text
property-driven geometry-search contract only;
no new evidence;
no P29 G-rung;
no learning claim;
no landscape-readiness claim.
```

Output:

```text
experiments/configs/p30_step36_property_driven_geometry_search_contract_v1.json
```

Completion result:

```text
Step 36 locks the Step-37 geometry-search surface:
  property = peak_body_preservation
  regime = E4 adaptive slow design
  substrate = bg=0.45, ratio=0.10, pulse_fraction=0.01
  screen seed = 2701
  stability seeds = 2701, 2702, 2703
  first pilot = 3 geometries x 3 profiles x 1 seed = 9 perturbation rows
  no-pulse baselines = 3 geometries x 1 no-pulse row = 3 rows
  first pilot total = 12 rows

No CUDA simulations were run.
No evidence was emitted.
No claim ceiling was upgraded.
```

## Step 37 - Peak-Body Preservation Geometry Sweep

Status:

```text
planned_after_step36
```

Purpose:

```text
Search for geometry variants that preserve the Step-35 peak-body carrier
property under the locked E4/bg=0.45/ratio=0.10 regime.
```

Step 37 is split into pilot, optional expansion, and stability audit.

### Step 37A-Pilot - Single-Seed Geometry Screen

Status:

```text
complete
```

Purpose:

```text
Check whether geometry variation produces meaningful separation before
spending a full multi-seed panel.
```

Locked screen seed:

```text
2701
```

Recommended first pilot:

```text
geometries:
  3

profiles:
  authored_mask_load
  density_preserving_peak_body_load
  active_null_body_load

baseline control:
  baseline_no_pulse, one row per geometry

seeds:
  2701

rows:
  perturbation:
    3 geometries x 3 profiles x 1 seed = 9 rows

  no-pulse geometry baseline:
    3 geometries x 1 baseline_no_pulse x 1 seed = 3 rows

  total:
    12 rows
```

Pilot geometry set:

```text
baseline_selected_baffle
soft_shoulder_added
body_footprint_matched_expansion
```

Rationale:

```text
baseline_selected_baffle:
  preserves Step-35 comparability.

soft_shoulder_added:
  tests whether elastic support absorbs perturbation without relabeling.

body_footprint_matched_expansion:
  tests the Step-30/35 hypothesis that authored geometry must match the
  PDE-selected carrier body, not only the designed mask.
```

Pilot pass condition:

```text
At least one non-baseline geometry must either:
  improve active-null margin;
  improve endpoint stability;
  or preserve lineage with fewer artifact reasons than baseline.
```

If the pilot shows no separation:

```text
stop Step 37 expansion;
write geometry sweep blocked under current parameterization;
return to geometry parameter design rather than adding seeds.
```

Execution:

```text
runner:
  experiments/scripts/p30_run_step37a_peak_body_geometry_pilot.py

summary:
  outputs/p30/step37a-peak-body-geometry-pilot-v1/
  p30_step37a_peak_body_geometry_pilot_summary.json

config mirror:
  experiments/configs/p30_step37a_peak_body_geometry_pilot_v1.json

rows:
  12 / 12 passed

execution order:
  3 no-pulse geometry baselines;
  per-geometry carrier derivation;
  9 perturbation rows.
```

Frozen verdict:

```text
geometry_pilot_baseline_only_candidate_non_promoting
```

Result table:

```text
baseline_selected_baffle:
  baseline_no_pulse:
    combined lineage 0.606834
    endpoint background_body_split_preserved
    not a candidate because no-pulse is a baseline row

  authored_mask_load:
    combined lineage 0.655437
    peak lineage 0.686794
    body lineage 0.624080
    endpoint background_body_split_preserved
    active-null margin +0.580274
    Step-37A pass

  density_preserving_peak_body_load:
    combined lineage 0.601250
    peak lineage 0.599378
    body lineage 0.603122
    endpoint background_body_split_preserved
    active-null margin +0.526087
    Step-37A pass

  active_null_body_load:
    combined lineage 0.075163
    endpoint other_body_label_transition
    Step-37A fail

soft_shoulder_added:
  baseline_no_pulse:
    combined lineage 0.634598
    endpoint target_body_persistent

  authored_mask_load:
    combined lineage 0.622666
    endpoint target_body_persistent
    active-null margin +0.061733
    Step-37A fail under declared endpoint gate

  density_preserving_peak_body_load:
    combined lineage 0.651996
    endpoint target_body_persistent
    active-null margin +0.091063
    Step-37A fail under declared endpoint gate

  active_null_body_load:
    combined lineage 0.560933
    endpoint target_body_persistent

body_footprint_matched_expansion:
  baseline_no_pulse:
    combined lineage 0.568379
    endpoint target_body_persistent

  authored_mask_load:
    combined lineage 0.678718
    endpoint target_body_persistent
    active-null margin +0.101558
    Step-37A fail under declared endpoint gate

  density_preserving_peak_body_load:
    combined lineage 0.658605
    endpoint target_body_persistent
    active-null margin +0.081445
    Step-37A fail under declared endpoint gate

  active_null_body_load:
    combined lineage 0.577160
    endpoint other_body_label_transition
```

Interpretation:

```text
The pilot did not find a non-baseline geometry candidate.

The two widened geometry variants produced respectable lineage scores and
positive active-null margins, but their endpoint class became
target_body_persistent rather than background_body_split_preserved.

Under the Step-36/37A gate, that is not a preservation improvement. It means
the geometry edit changed the labeled relation being evaluated instead of
preserving the same peak-on-background-body carrier relation.
```

Consequence:

```text
Step 37A-L local-null audit is not triggered, because no non-baseline geometry
passed the Step-37A gate.

Step 37B multi-seed stability audit is not justified for the non-baseline
variants from this pilot.

The current fallback for Step 38 remains the Step-35/37A baseline selected
baffle, unless a new geometry parameterization is defined first.
```

No-pulse interpretation:

```text
baseline_no_pulse asks:
  Does this geometry preserve the carrier under replay/evolution without a
  perturbation pulse?

It separates:
  geometry-driven depletion
from:
  pulse-driven disruption.

If no-pulse depletion matches or exceeds pulse-row depletion, pulse-specific
interpretation must be downgraded.

baseline_no_pulse does not by itself emit a preservation candidate.
```

Step-37A no-pulse finding:

```text
The no-pulse rows are informative because they show the widened variants
already change endpoint class without a perturbation pulse:

baseline_selected_baffle:
  background_body_split_preserved

soft_shoulder_added:
  target_body_persistent

body_footprint_matched_expansion:
  target_body_persistent

Therefore the non-baseline result is geometry-driven, not only pulse-driven.
```

### Step 37C - Topology-Preserving Micro-Edit Pilot

Status:

```text
complete
```

Purpose:

```text
Test whether small radius edits around the baseline can improve or modulate
preservation while staying inside the same endpoint class:

background_body_split_preserved
```

Reason:

```text
Step 37A showed that larger footprint edits did not merely alter score; they
changed endpoint semantics to target_body_persistent.

Step 37C therefore asks a narrower question:

How small is the neighborhood around the baseline where the declared
background-body-split preservation property remains valid?
```

Pilot geometry set:

```text
baffle_radius_minus_05pct
baffle_radius_plus_05pct
baffle_radius_minus_10pct
baffle_radius_plus_10pct
```

Profiles:

```text
baseline_no_pulse
authored_mask_load
density_preserving_peak_body_load
active_null_body_load
```

Rows:

```text
4 micro-edit geometries x 4 rows = 16 rows
```

Baseline comparator:

```text
Reuse Step-37A baseline_selected_baffle rows as comparator.
Do not rerun baseline unless the runner/provenance contract changes.
```

Execution command:

```bash
./venv/bin/python experiments/scripts/p30_run_step37a_peak_body_geometry_pilot.py \
  --out-root outputs/p30/step37c-topology-preserving-micro-edit-pilot-v1 \
  --row-prefix 37c \
  --artifact-stem p30_step37c_topology_preserving_micro_edit_pilot \
  --summary-config experiments/configs/p30_step37c_topology_preserving_micro_edit_pilot_v1.json \
  --summary-title "P30 Step 37C - Topology-Preserving Micro-Edit Pilot" \
  --summary-schema-name P30Step37CTopologyPreservingMicroEditPilot \
  --manifest-schema-name P30Step37CTopologyPreservingMicroEditPilotManifest \
  --geometries baffle_radius_minus_05pct baffle_radius_plus_05pct baffle_radius_minus_10pct baffle_radius_plus_10pct \
  --cuda-devices 0 1 2 3 \
  --max-workers 4 \
  --allow-overwrite
```

Gate:

```text
A micro-edit candidate must satisfy:
  endpoint transition == background_body_split_preserved;
  peak lineage >= 0.55;
  body lineage >= 0.60;
  active-null margin >= 0.05;
  no-pulse endpoint remains background_body_split_preserved.
```

Interpretation:

```text
If micro-edits pass:
  there is a usable design gradient around the baseline.

If all micro-edits flip endpoint class or fail lineage:
  the baseline split-preservation property is locally rigid under this
  parameterization.

If micro-edits preserve endpoint but do not improve score:
  endpoint class and preservation quality are separable, and the search should
  become a quality optimization around a fixed topology.
```

Boundary:

```text
Step 37C is still a P30 single-seed topology-neighborhood screen.
It emits no P29 G-rung evidence and no candidate learning claim.
```

Execution:

```text
runner:
  experiments/scripts/p30_run_step37a_peak_body_geometry_pilot.py

summary:
  outputs/p30/step37c-topology-preserving-micro-edit-pilot-v1/
  p30_step37c_topology_preserving_micro_edit_pilot_summary.json

config mirror:
  experiments/configs/p30_step37c_topology_preserving_micro_edit_pilot_v1.json

rows:
  16 / 16 passed
```

Frozen verdict:

```text
geometry_pilot_nonbaseline_candidate_found_non_promoting
```

Step-37C result:

```text
baffle_radius_minus_05pct:
  baseline_no_pulse:
    combined lineage 0.673423
    endpoint background_body_split_preserved

  authored_mask_load:
    combined lineage 0.610093
    peak lineage 0.619365
    body lineage 0.600821
    endpoint background_body_split_preserved
    active-null margin +0.073229
    Step-37C pass

  density_preserving_peak_body_load:
    combined lineage 0.628337
    peak lineage 0.693985
    body lineage 0.562689
    endpoint background_body_split_preserved
    active-null margin +0.091474
    Step-37C fail only because body lineage is below 0.60

baffle_radius_minus_10pct:
  baseline_no_pulse:
    endpoint background_body_split_preserved
    combined lineage 0.395230

  authored_mask_load:
    endpoint target_body_at_p0_relaxes_to_background_body_at_p1
    combined lineage 0.498896
    active-null margin +0.026571
    Step-37C fail

  density_preserving_peak_body_load:
    endpoint background_body_split_preserved
    combined lineage 0.550606
    active-null margin +0.078281
    Step-37C fail because lineage thresholds are not met

baffle_radius_plus_05pct:
  baseline_no_pulse:
    endpoint target_body_persistent

  authored_mask_load:
    endpoint target_body_persistent
    combined lineage 0.474568
    active-null margin +0.052883
    Step-37C fail

  density_preserving_peak_body_load:
    endpoint target_body_persistent
    combined lineage 0.519054
    active-null margin +0.097369
    Step-37C fail

baffle_radius_plus_10pct:
  baseline_no_pulse:
    endpoint target_body_persistent

  authored_mask_load:
    endpoint target_body_persistent
    combined lineage 0.322021
    active-null margin -0.247760
    Step-37C fail

  density_preserving_peak_body_load:
    endpoint target_body_persistent
    combined lineage 0.656314
    active-null margin +0.086533
    Step-37C fail under endpoint gate
```

Interpretation update:

```text
Step 37C shows that the baseline preservation topology is not completely
rigid. A small negative radius edit (-5%) remains in the declared
background_body_split_preserved endpoint class and passes the single-seed gate
for authored_mask_load.

The neighborhood is asymmetric:
  +5% and +10% expansion already flip no-pulse rows to target_body_persistent;
  -10% contraction keeps no-pulse split but weakens the carrier enough that
  pulse rows do not pass;
  -5% contraction is the current narrow viable micro-edit candidate.
```

Consequence:

```text
Step 37C triggers a local-null audit for:
  baffle_radius_minus_05pct authored_mask_load

Do not jump directly to Step 37B multi-seed stability. First test whether the
-5% candidate remains target-specific under local-null comparison.
```

### Step 37D - Local-Null Audit for Step-37C Candidate

Status:

```text
complete
```

Purpose:

```text
Test whether the Step-37C -5% micro-edit candidate remains target-specific
against same-shape shifted local-null pulses before any Step-37B multi-seed
stability audit.
```

Candidate under audit:

```text
geometry:
  baffle_radius_minus_05pct

profile:
  authored_mask_load

seed:
  2701

regime:
  E4 adaptive slow design
  bg=0.45
  ratio=0.10
  pulse_fraction=0.01
```

Control construction:

```text
target row:
  perturb original authored target mask

local-null rows:
  perturb the same mask shifted east/west/north/south
  remove overlap with original target mask
  keep same C0 substrate
  keep same fixed pulse mass
  evaluate original target peak/body relation
```

Execution command:

```bash
./venv/bin/python experiments/scripts/p30_run_step37d_local_null_audit.py \
  --cuda-devices 0 1 2 3 \
  --max-workers 4 \
  --allow-overwrite
```

Execution artifacts:

```text
runner:
  experiments/scripts/p30_run_step37d_local_null_audit.py

summary:
  outputs/p30/step37d-local-null-audit-v1/
  p30_step37d_local_null_audit_summary.json

config mirror:
  experiments/configs/p30_step37d_local_null_audit_v1.json

rows:
  5 / 5 harness pass
```

Frozen verdict:

```text
local_null_audit_fails_null_competitive_non_promoting
```

Target-specificity gate:

```text
target score:                 0.610093
max local-null score:          0.612356
target-minus-max-local-null:  -0.002263
required margin:              +0.050000
margin pass:                   false
```

Row results:

```text
target:
  combined lineage 0.610093
  peak lineage 0.619365
  body lineage 0.600821
  endpoint background_body_split_preserved
  gate pass true

east local null:
  combined lineage 0.612356
  peak lineage 0.611455
  body lineage 0.613257
  endpoint background_body_split_preserved
  gate pass true

south local null:
  combined lineage 0.584218
  peak lineage 0.550408
  body lineage 0.618027
  endpoint background_body_split_preserved
  gate pass true

west local null:
  combined lineage 0.518353
  endpoint background_body_split_preserved
  gate pass false

north local null:
  combined lineage 0.338456
  endpoint background_body_split_preserved
  gate pass false
```

Interpretation:

```text
The Step-37C target candidate still passes the preservation gate, but the east
same-shape local null is slightly stronger. The candidate therefore fails
target-specificity under the declared local-null margin policy.

The blocker is specificity, not preservation. The local support regime around
the candidate can preserve the background-body-split relation in nearby
placements.
```

Consequence:

```text
Do not run Step 37B multi-seed stability for baffle_radius_minus_05pct
authored_mask_load as a promoted finalist.

Step 37C/37D should be treated as evidence for a locally null-competitive
topology-preserving neighborhood, not a target-specific geometry candidate.
```

### Step 37A-L - Conditional Local-Null Audit

Run before Step 37B if any non-baseline geometry passes the Step 37A-pilot
gate.

Step-37A status:

```text
not_triggered
```

Step-37C/37D status:

```text
triggered_and_failed_for_baffle_radius_minus_05pct_authored_mask_load
```

Reason:

```text
No non-baseline Step-37A geometry passed the declared preservation gate.
The widened variants had positive active-null margins but failed the endpoint
class requirement.
```

Purpose:

```text
Catch local-null comparability failures before spending a multi-seed stability
panel.
```

Especially required for:

```text
body_footprint_matched_expansion
body_footprint_matched_expansion_plus_soft_shoulder
```

Reason:

```text
A geometry can improve target lineage by expanding the carrier body while also
making nearby support more comparable. If local nulls become equally strong,
the result is not target-specific enough for Step 37B promotion.
```

Gate:

```text
No non-baseline finalist proceeds to Step 37B unless local-null audit is either:
  passed;
  unavailable with explicit reason;
  or deliberately deferred with a downgraded Step-37B claim ceiling.
```

### Step 37A-Expanded - Optional Single-Seed Geometry Screen

Run only if Step 37A-pilot shows meaningful separation.

Expanded screen:

```text
geometries:
  5 to 8

profiles:
  authored_mask_load
  density_preserving_peak_body_load
  active_null_body_load

seed:
  2701

rows:
  15 to 24 rows
```

Candidate geometry additions:

```text
wider_basin_lip
narrower_basin_lip
outer_saddle_drain
soft_shoulder_plus_saddle_drain
body_footprint_matched_expansion_plus_soft_shoulder
```

Selection rule for Step 37B:

```text
Choose top 2 or 3 geometries by:
  preservation gate pass;
  active-null margin;
  endpoint transition quality;
  absence of local/active takeover;
  interpretability of carrier relation.
```

Do not select purely by mean combined score if endpoint class or active-null
specificity is worse.

### Step 37B - Multi-Seed Stability Audit

Run only on Step 37A finalists that survive the local-null audit gate, or with
an explicit downgrade if the audit is unavailable.

Recommended panel:

```text
geometries:
  2 to 3 finalists

profiles:
  authored_mask_load
  density_preserving_peak_body_load
  active_null_body_load

seeds:
  2701
  2702
  2703

rows:
  18 rows for 2 finalists
  27 rows for 3 finalists
```

Interpretation:

```text
Step 37A asks:
  Which geometry variants are viable under one locked RC realization?

Step 37B asks:
  Which viable variants survive nearby seed-conditioned stochastic variation?
```

Seed boundary:

```text
Seeds are not treated as strict independent replicates.
They are controlled runtime-condition variations, mainly affecting stochastic
identity/closure realization under the same authored substrate.
```

Success:

```text
stability candidate:
  at least 2/3 seeds pass the preservation gate.

strong stability candidate:
  at least 2/3 seeds pass preservation gate;
  active-null margin passes 3/3;
  no endpoint artifact in passing seeds;
  no local-null takeover if audited.
```

Claim ceiling:

```text
P30 regime-scoped geometry preservation candidate;
no P29 learning;
no G-rung aftereffect evidence;
no universal geometry rule;
no cross-envelope transfer.
```

## Step 38 - Carrier-Directed Flow Geometry Probe

Status:

```text
step38A_started_partial_incomplete
```

Purpose:

```text
Test whether a geometry that preserves a peak-body carrier also directs
coherence flux toward or along that carrier under the same declared regime.
```

Reason for ordering:

```text
Directed flow should not be tested as an abstract global property first.
It should be tested on geometries whose carrier relation is already
interpretable under Step 35/37 preservation gates.
```

Primary question:

```text
Does the authored geometry create a carrier-compatible flow path, rather than
merely preserving coherence mass?
```

Required pre-run declaration:

```text
intended_flow_path:
  source_support:
    outer shoulder, near-ring support, or declared upstream support.

  route_or_corridor:
    saddle/lip corridor or declared geometry path.

  sink_carrier:
    detected peak-body carrier.

  path_mask_or_geometry_reference:
    explicit mask, primitive ids, or generated path artifact.

  active_flow_null:
    comparable active support not expected to route into the carrier.

  success_metric:
    declared before running, not selected after inspection.
```

Reason:

```text
channel_retention cannot be evaluated after the fact. The intended corridor or
shoulder must be declared before Step 38 so directed-flow evidence is not
post-hoc path selection.
```

Inputs:

```text
preferred:
  Step 37 stability candidate geometry.

fallback:
  Step 35 baseline selected baffle if Step 37 fails to improve geometry.
```

Metrics:

```text
P28-derived, P30-scoped:
  L0 flux-gradient alignment
  L1d structure-tensor direction proxy
  L1r true Hessian-direction alignment where geometry-qualified
  L4rb readback-term direction signal where tensor telemetry exists

P30 carrier metrics:
  peak/body lineage
  target-body endpoint transition
  active-null carrier contrast
  local/null carrier contrast if available
```

Candidate flow properties:

```text
carrier_directed_inflow:
  flux enters or aligns with the detected carrier body/peak direction.

channel_retention:
  flux remains aligned through the intended corridor or shoulder rather than
  spilling into background lanes.

active_null_flow_separation:
  target carrier shows stronger directed-flow metrics than active support
  comparators.
```

Blocked:

```text
experience or agency language;
P28-style phenomenological claim;
P29 learning/aftereffect claim;
global L4 induced-geometry claim;
universal routing property.
```

Claim ceiling:

```text
P30 carrier-directed-flow candidate under a declared regime.
```

### Step 38A - Baseline Carrier-Directed Flow Probe

Status:

```text
partial_incomplete
```

Runner:

```text
experiments/scripts/p30_run_step38a_carrier_directed_flow_probe.py
```

Output root:

```text
outputs/p30/step38a-carrier-directed-flow-probe-v1/
```

Current manifest state:

```text
phase_status: probe_pending
summary exists: false
completed rows: 5 / 7
```

Completed rows:

```text
baseline_no_pulse_target_authored_mask
density_preserving_load_target_peak_body
uniform_region_load_target_authored_mask
uniform_region_load_east_shifted_local_null
uniform_region_load_active_null_body
```

Missing rows:

```text
density_preserving_load_east_shifted_local_null
density_preserving_load_active_null_body
```

Partial diagnostic read:

```text
uniform target authored-mask pulse:
  peak_to_saddle_ring_descent flow:       0.341
  saddle_to_background_relaxation flow:   0.810
  body_to_peak_reflux flow:               0.273

density target peak-body pulse:
  peak_to_saddle_ring_descent flow:       0.301
  saddle_to_background_relaxation flow:   0.341
  body_to_peak_reflux flow:               0.344

uniform east local null:
  best declared path:                     0.409

uniform active-null body:
  best declared path:                     0.520
```

Partial interpretation:

```text
The completed rows suggest one strong outward saddle-to-background relaxation
path under uniform authored-mask loading, but not a multi-path carrier-directed
flow scaffold. L4rb/reflexive-binding evidence is not supported in the partial
target rows.
```

Boundary:

```text
Do not emit a Step-38A verdict from the partial manifest.
Do not treat Step 38 as complete.
```

Resume:

```text
Preferred:
  add/use resume support for the two missing density-control rows, then run
  --analyze-only.

Fallback:
  rerun full Step 38A with --allow-overwrite.
```

## Step 39 - P30 Cross-Paper RC Property Audit Integration

Status:

```text
integrated_as_p30_extension
```

Artifacts:

```text
experiments/papers/30B-CrossPaperRCPropertyAudit.md
experiments/papers/30C-P24P30TransitionSidecar.md
experiments/papers/30C1-P24P30TransitionSidecarPlan.md
experiments/papers/30D-AbundanceChamberProbeSketch.md
experiments/papers/30E-RCTheoryToV22ProofProgram.md
experiments/papers/30F-P30ExtensionIntegrationNote.md
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
```

Purpose:

```text
Reframe the cross-paper audit as a P30 extension rather than an external
meta-decision archive.
```

Accepted extension proposition:

```text
PDE-RC basin stability is regime-scoped carrier-lineage survivability, not
authored-shape persistence or mass-added reinforcement.
```

Claim ceiling:

```text
P30 empirical/methodological only.
No P29 learning claim.
No formal identity, collapse, spark, agency, or subjective-phenomenology claim.
No exact replay or full native restore claim.
```

Current result:

```text
step39_extension_docs_integrated
```

## Step Pre-40 - Claim-to-Observable Trace Matrix

Status:

```text
completed
```

Artifact:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
```

Purpose:

```text
Force each P30 extension property through the chain:
theory claim -> v22 observable -> comparator/null -> pass gate -> failure
interpretation -> allowed wording.
```

Covered properties:

```text
identity-lineage
persistence / returnability
reinforcement-like geometric aftereffect
abundance capacity
commitment proxy
```

Hard rule:

```text
The Step 40 chamber contract must cite this matrix for every promoted row
family and every blocked claim.
```

Current result:

```text
pre40_review_completed
```

## Step 40 - Identity-Lineage, Abundance-Capacity, and Commitment-Proxy Chamber Contract

Status:

```text
complete_contract_only_no_cuda
```

Contract basis:

```text
experiments/papers/30E-RCTheoryToV22ProofProgram.md
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
experiments/configs/p30_step40_identity_abundance_commitment_chamber_contract_v1.json
```

Purpose:

```text
Convert the P30 extension proof program into an implementable chamber design
contract before writing any runner.
```

Required declarations:

```text
1. chamber source geometry.
2. E4/bg/ratio/envelope regime.
3. scarcity and shared-body-takeover controls.
4. no-pulse carrier discovery pass.
5. carrier-lineage activity-history sidecar.
6. local-null and active-null veto rules.
7. identity-lineage persistence gates.
8. abundance-capacity gates.
9. commitment-proxy gates.
10. blocked-claim language.
```

Initial gate sketch:

```text
no-pulse:
  at least three field-derived active carriers in at least two of three seeds;
  no single body absorbs more than 70 percent of structured carrier mass;
  at least two carriers have peak_lineage >= 0.55 and body_lineage >= 0.60.

identity-lineage:
  target minus max local-null score >= 0.05 for target-specific claims;
  target minus max active-null score >= 0.05 for target-specific claims.

abundance:
  at least two identity-lineage candidates;
  neighbor perturbation changes another carrier by >= 0.05 versus no-pulse;
  at least one interaction path has flow_alignment_ratio >= 0.70.

commitment proxy:
  pre-window ambiguity with at least two live carriers for >= 100 steps;
  no candidate share > 0.60 during ambiguity;
  post-window selected continuation share > 0.70 for >= 100 steps.
```

Acceptance:

```text
Do not dispatch simulations from Step 40.
Do not write a runner until the chamber contract fixes source geometry,
controls, output schema, trace-matrix gates, and blocked claim language.
```

Current next step:

```text
write_step41_chamber_discovery_runner
```

Current result:

```text
step40_design_contract_complete_no_cuda
```

## Step 41 - Chamber No-Pulse Discovery Runner

Status:

```text
completed_non_promoting
```

Contract basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
experiments/configs/p30_step40_identity_abundance_commitment_chamber_contract_v1.json
```

Purpose:

```text
Implement the first executable cut of the Step 40 chamber contract.
```

Runner:

```text
experiments/scripts/p30_run_step41_chamber_no_pulse_discovery.py
```

Output root:

```text
outputs/p30/step41-identity-abundance-commitment-chamber-v1/
```

Artifacts:

```text
outputs/p30/step41-identity-abundance-commitment-chamber-v1/p30_step41_chamber_no_pulse_discovery_manifest.json
outputs/p30/step41-identity-abundance-commitment-chamber-v1/p30_step41_chamber_no_pulse_discovery_summary.json
outputs/p30/step41-identity-abundance-commitment-chamber-v1/p30_step41_chamber_no_pulse_discovery_summary.md
outputs/p30/step41-identity-abundance-commitment-chamber-v1/carrier_discovery_report.json
outputs/p30/step41-identity-abundance-commitment-chamber-v1/carrier_lineage_events.jsonl
experiments/configs/p30_step41_chamber_no_pulse_discovery_summary_v1.json
```

Allowed first scope:

```text
Step 41A:
  build chamber C0 fields and source sidecar.

Step 41B:
  run no-pulse base/scarcity/takeover chamber rows.

Step 41C:
  emit carrier discovery report and carrier-lineage sidecar.
```

Explicitly deferred:

```text
identity perturbation ladder;
reinforcement-like delayed second-probe rows;
abundance neighbor perturbation rows;
commitment-proxy ambiguity/selection rows;
Appendix-C execution.
```

Acceptance:

```text
Step 41 passes if the chamber forms enough field-derived carrier lineages to
justify perturbation families, or fails cleanly with a classified no-pulse
ecology result.
```

Execution result:

```text
All 10 no-pulse simulator rows completed on CUDA:
  base bg0.45 seeds 2701/2702/2703
  scarcity bg0.25 seeds 2701/2702/2703
  takeover bg0.65 seeds 2701/2702/2703
  fixed-envelope bg0.45 seed 2701

Strict JSON validation passed for manifest, summary, carrier report, and
summary config.
```

Gate result:

```text
verdict:
  step41_no_pulse_discovery_fails_base_gate_non_promoting

base gate:
  required passing base seeds: 2 / 3
  observed passing base seeds: 0 / 3

base family means:
  active carriers:       3.666667
  stable carriers:       0.000000
  max body mass share:   0.762766

control family means:
  scarcity active carriers:       1.333333
  scarcity stable carriers:       1.000000
  scarcity max body share:        0.682823
  takeover active carriers:       12.333333
  takeover stable carriers:       0.000000
  takeover max body share:        0.948273
  fixed-envelope active carriers: 5.000000
  fixed-envelope stable carriers: 1.000000
  fixed-envelope max body share:  0.530082
```

Interpretation:

```text
The chamber can generate field-derived carrier objects, but the declared base
E4/bg0.45/ratio0.10 no-pulse ecology does not yet produce stable enough
peak/body carrier lineages.

The failure mode is not lack of activity. It is body-lineage instability and
partial body takeover/merging. Scarcity suppresses active carrier count;
takeover increases active peaks but collapses body share into a dominant body;
fixed envelope keeps a better body split but still does not produce two stable
carrier relations in the single control row.
```

Claim consequence:

```text
Do not proceed from this Step 41 chamber to identity perturbation,
abundance-neighbor perturbation, commitment-proxy, delayed aftereffect, or
Appendix-C execution rows.

The result is a no-pulse ecology classification, not an identity,
abundance, commitment, learning, spark, collapse, or agency result.
```

Next branch:

```text
Step 42 should tune chamber source geometry/envelope before perturbation:
  reduce shared-body/corridor merging;
  test wider source-site separation or weaker shared body;
  keep no-pulse carrier discovery as the gate;
  promote only if at least 2/3 base seeds pass the same carrier-lineage gate.
```

Step 42 proposal:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
```

Current Step 42 status:

```text
completed_one_no_pulse_candidate_non_promoting

Runner:
  experiments/scripts/p30_run_step42_chamber_ecology_tuning.py

Output root:
  outputs/p30/step42-chamber-ecology-tuning-v1/

Source-only audit:
  outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_source_geometry_audit.md
  outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_source_geometry_audit.json

GPU no-pulse summary:
  outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_chamber_ecology_tuning_summary.md
  outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_chamber_ecology_tuning_summary.json
  outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_carrier_failure_taxonomy.json
  outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_carrier_lineage_events.jsonl
  experiments/configs/p30_step42_chamber_ecology_tuning_summary_v1.json

Execution:
  all 18 Step 42B no-pulse simulator rows completed on CUDA;
  every row produced one hook stream, one field dump, and one native-C
  checkpoint;
  strict JSON validation passed.

Verdict:
  step42_chamber_ecology_tuning_one_no_pulse_candidate_non_promoting

Selected variants:
  combined_boundary_candidate
  local_bodies_tightened
  corridors_weakened
  site_separation_expanded

No-pulse base gate:
  combined_boundary_candidate passed 2 / 3 base seeds;
  all other tested variants passed 0 / 3 base seeds.

combined_boundary_candidate base rows:
  seed2701: pass, active carriers 3, stable carriers 2, max body share 0.354319
  seed2702: fail under_active, active carriers 2, stable carriers 2,
            max body share 0.820537
  seed2703: pass, active carriers 3, stable carriers 2, max body share 0.392685

combined_boundary_candidate controls:
  fixed-envelope seed2701: peak_only_stable
  scarcity seed2701:       under_active
  takeover seed2701:       over_merged

Still blocked:
  identity perturbation;
  abundance neighbor perturbation;
  commitment-proxy rows;
  delayed aftereffect rows;
  Appendix-C execution.
```

Interpretation:

```text
Step 42 confirms that the Step 41 failure was not simply "no viable chamber."
Weakening the shared body/corridors/E reserve and mildly separating sites can
produce a base-regime no-pulse carrier-lineage candidate.

However, the candidate is base-regime only. It does not survive the first
scarcity/takeover/fixed-envelope control read as a broad support-regime claim.
Therefore it is a non-promoting no-pulse candidate, not identity, abundance,
commitment, aftereffect, or Appendix-C evidence.
```

Next branch:

```text
Step 43 should be a design contract for combined_boundary_candidate only:
  local-null and active-null specificity audit;
  minimal carrier-lineage perturbation ladder;
  no abundance or commitment rows until specificity passes;
  no Appendix-C execution.
```

## Step 43 - Combined-Boundary Specificity Audit

Status:

```text
completed_specificity_failed_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step42-chamber-ecology-tuning-v1/p30_step42_chamber_ecology_tuning_summary.md
```

Runner:

```text
experiments/scripts/p30_run_step43_combined_boundary_specificity_audit.py
```

Output root:

```text
outputs/p30/step43-combined-boundary-specificity-v1/
```

Artifacts:

```text
outputs/p30/step43-combined-boundary-specificity-v1/p30_step43_combined_boundary_specificity_manifest.json
outputs/p30/step43-combined-boundary-specificity-v1/p30_step43_combined_boundary_specificity_summary.json
outputs/p30/step43-combined-boundary-specificity-v1/p30_step43_combined_boundary_specificity_summary.md
outputs/p30/step43-combined-boundary-specificity-v1/p30_step43_specificity_events.jsonl
experiments/configs/p30_step43_combined_boundary_specificity_summary_v1.json
```

Execution:

```text
all 21 Step 43 rows completed on CUDA;
every row produced one hook stream, one field dump, and one native-C
checkpoint;
strict JSON validation passed.
```

Verdict:

```text
step43_combined_boundary_specificity_fails_non_promoting
```

Gate:

```text
required:
  at least 2 / 3 seeds pass per target site.

A:
  seed pass count: 0 / 3

D:
  seed pass count: 0 / 3
```

Critical scores:

```text
target rows:
  no-pulse row-gate pass count: 0 / 6
  max loaded-region score:      0.713953

local-null rows:
  no-pulse row-gate pass count: 2 / 6
  max loaded-region score:      0.788581

active-null rows:
  no-pulse row-gate pass count: 0 / 6
  max loaded-region score:      0.000000
```

Interpretation:

```text
combined_boundary_candidate is blocked by local-null specificity, not
active-null support. Local null loads are stronger than target A/D loads under
the load-site score, and target body loads do not preserve the no-pulse carrier
gate.
```

Claim consequence:

```text
Do not promote combined_boundary_candidate to identity, abundance,
commitment, delayed aftereffect, learning, collapse, agency, or Appendix-C
evidence.
```

Next branch:

```text
Step 43A should classify what Step 43 actually observed before Step 44 is
designed. Do not add a broader perturbation ladder to the current candidate.
```

## Step 43A - Observation-First Classification Audit

Status:

```text
completed_audit_no_cuda_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step43-combined-boundary-specificity-v1/p30_step43_combined_boundary_specificity_summary.json
```

Output root:

```text
outputs/p30/step43a-observation-classification-audit-v1/
```

Artifacts:

```text
outputs/p30/step43a-observation-classification-audit-v1/p30_step43a_observation_classification_audit_summary.json
outputs/p30/step43a-observation-classification-audit-v1/p30_step43a_observation_classification_audit_summary.md
outputs/p30/step43a-observation-classification-audit-v1/p30_step43a_classification_ladder.json
```

Verdict:

```text
step43a_observation_first_classification_audit_complete_non_promoting
```

Method correction:

```text
Do not ask first whether the observation fit the prediction.
Ask first what happened, where it fits in the current classification ladder,
and whether the observation requires a new class.

Prediction enters only after classification, when designing a test for whether
the observation can step from its current ladder class to a neighboring higher
class.
```

Composite Step 43 classification:

```text
local_null_superior_support_regime_expression
target_load_gate_break
active_null_silent
support_regime_classification_non_promoting
```

New bounded ladder objects:

```text
local_null_superior_support_regime_expression:
  same-regime local null expresses stronger loaded-region carrier lineage than
  the authored target.

target_load_gate_break:
  target perturbation breaks the no-pulse carrier gate.

active_null_silent:
  active null comparators do not express the measured loaded-region carrier
  class.
```

Next branch:

```text
Step 44 should become an Observation-First Carrier Classification Ladder:
  classify Step 41/42/43 rows;
  register unclassified events;
  add bounded classes only when needed;
  run minimal separation tests only after classification.
```

## Step 44 - Observation-First Carrier Classification Ladder

Status:

```text
completed_retrospective_classification_no_cuda_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
```

Runner:

```text
experiments/scripts/p30_run_step44_observation_classification_ladder.py
```

Output root:

```text
outputs/p30/step44-observation-classification-ladder-v1/
```

Artifacts:

```text
outputs/p30/step44-observation-classification-ladder-v1/p30_step44_observation_classification_ladder_summary.json
outputs/p30/step44-observation-classification-ladder-v1/p30_step44_observation_classification_ladder_summary.md
outputs/p30/step44-observation-classification-ladder-v1/p30_step44_row_classifications.jsonl
outputs/p30/step44-observation-classification-ladder-v1/p30_step44_classification_ladder_v2.json
outputs/p30/step44-observation-classification-ladder-v1/p30_step44_unclassified_event_register.json
```

Execution:

```text
no CUDA dispatched;
reused existing 49 simulator rows:
  Step 41: 10
  Step 42: 18
  Step 43: 21
```

Method:

```text
Not:
  is what we see class X?

Use:
  what we observe is X; what class C is this property?
```

Verdict:

```text
step44_observation_classification_confirms_non_promoting_boundaries
```

Promotion-class rows:

```text
identity_lineage_candidate:   0
abundance_capacity_candidate: 0
commitment_proxy_candidate:   0
```

Key observed classes:

```text
no_pulse_carrier_ecology_candidate rows:        6
local_null_superior_support_regime_expression:  4
target_load_gate_break rows:                    6
active_null_silent rows:                        6
```

Interpretation:

```text
Step 44 gives the same non-promoting scientific boundary as Step 43, but the
classification-first method records more of what happened. The current branch
should not be target rescue. Prediction is reserved for a future
rung-transition test after the observed class is chosen.
```

## Step 45 - Support-Regime Transition Audit

Status:

```text
completed_retrospective_transition_audit_no_cuda_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step43-combined-boundary-specificity-v1/p30_step43_combined_boundary_specificity_summary.json
```

Runner:

```text
experiments/scripts/p30_run_step45_support_regime_transition_audit.py
```

Output root:

```text
outputs/p30/step45-support-regime-transition-v1/
```

Artifacts:

```text
outputs/p30/step45-support-regime-transition-v1/p30_step45_support_regime_transition_summary.json
outputs/p30/step45-support-regime-transition-v1/p30_step45_support_regime_transition_summary.md
outputs/p30/step45-support-regime-transition-v1/p30_step45_classification_ladder_v3.json
```

Execution:

```text
no CUDA dispatched;
retrospective transition audit over existing Step 43 rows.
```

Transition tested:

```text
local_null_superior_support_regime_expression
  -> support_regime_family
```

Verdict:

```text
step45_support_regime_loaded_expression_family_passes_strong_gated_family_fails_non_promoting
```

Assigned classes:

```text
support_regime_family_loaded_expression
support_regime_family
asymmetric_support_regime_family
```

Critical read:

```text
loaded-expression family:
  pass; both local_null_east_B_load and local_null_west_A_load express loaded
  region carrier lineage in 3 / 3 seeds.

strong gated family:
  fail; only local_null_west_A_load is strong and gate-preserving.

local-null max beats target max:
  3 / 3 seeds.

active-null max:
  0.000000 in all seeds.
```

Interpretation:

```text
This is the first positive rung transition in the observation-first ladder:
local-null rows expose an asymmetric support-regime family at the
loaded-expression level. The result remains non-promoting for identity,
abundance, commitment, collapse, learning, or Appendix-C claims.
```

## Step 46 - Support-Regime Asymmetry Audit

Status:

```text
completed_retrospective_asymmetry_audit_no_cuda_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step45-support-regime-transition-v1/p30_step45_support_regime_transition_summary.json
```

Runner:

```text
experiments/scripts/p30_run_step46_support_regime_asymmetry_audit.py
```

Output root:

```text
outputs/p30/step46-support-regime-asymmetry-v1/
```

Artifacts:

```text
outputs/p30/step46-support-regime-asymmetry-v1/p30_step46_support_regime_asymmetry_summary.json
outputs/p30/step46-support-regime-asymmetry-v1/p30_step46_support_regime_asymmetry_summary.md
outputs/p30/step46-support-regime-asymmetry-v1/p30_step46_classification_ladder_v4.json
```

Execution:

```text
no CUDA dispatched;
retrospective asymmetry audit over Step 43 source masks/init fields and row
summaries.
```

Verdict:

```text
step46_asymmetry_classified_as_source_exposure_and_peak_body_decoupling_non_promoting
```

Assigned classes:

```text
source_exposure_asymmetric_support_family
one_sided_strong_gated_support_family
active_null_overlap_contaminated_support
shared_body_exposure_asymmetric_support
peak_body_decoupled_support_member
```

Critical read:

```text
Equal support/dose:
  west_A area:        8149
  east_B area:        8149
  west_A delta C sum: 50.345760
  east_B delta C sum: 50.345741

Source exposure:
  west_A active-null overlap: 0.043318
  east_B active-null overlap: 0.705731
  west_A shared-body overlap: 0.194134
  east_B shared-body overlap: 0.374647

Peak/body decoupling:
  west_A peak lineage mean: 0.843163
  east_B peak lineage mean: 0.841355
  west_A body lineage mean: 0.706197
  east_B body lineage mean: 0.470501

Gate:
  west_A pass count: 2 / 3
  east_B pass count: 0 / 3
```

Interpretation:

```text
The asymmetry is not dose. east_B is loaded-expression capable but
active-null/shared-body exposed and peak/body decoupled. west_A is the
strong/gated support member. The next rung should choose east_B
decontamination, directional-family classification, or support-family
returnability, not authored-target rescue.
```

## Step 47 - east_B Decontamination Rung Test

Status:

```text
completed_cuda_decontamination_rung_test_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step46-support-regime-asymmetry-v1/p30_step46_support_regime_asymmetry_summary.json
```

Runner:

```text
experiments/scripts/p30_run_step47_east_b_decontamination_rung.py
```

Output root:

```text
outputs/p30/step47-east-b-decontamination-rung-v1/
```

Artifacts:

```text
outputs/p30/step47-east-b-decontamination-rung-v1/p30_step47_east_b_decontamination_rung_summary.json
outputs/p30/step47-east-b-decontamination-rung-v1/p30_step47_east_b_decontamination_rung_summary.md
outputs/p30/step47-east-b-decontamination-rung-v1/p30_step47_classification_ladder_v5.json
outputs/p30/step47-east-b-decontamination-rung-v1/p30_step47_decontamination_events.jsonl
```

Execution:

```text
CUDA dispatched;
18 / 18 rows passed.
```

Verdict:

```text
step47_decontamination_yields_gate_or_score_only_without_body_recoupling_non_promoting
```

Critical read:

```text
No strong-gated candidate was found:
  strong_gated_candidates: []
  moves_toward_west_A: []
  same_area_moves_toward_west_A: []

47B_east_B_same_area_proposal_preserving:
  score mean:   0.612010
  peak mean:    0.841584
  body mean:    0.382436
  gate pass:    1 / 3
  strong score: 2 / 3

47B_east_B_same_area_west_exposure_matched:
  score mean:   0.595670
  peak mean:    0.819107
  body mean:    0.372233
  gate pass:    1 / 3
  strong score: 1 / 3

Reference:
  west_A body mean: 0.706197
  east_B body mean: 0.470501
```

Interpretation:

```text
Decontamination recovers partial gate/score behavior, but does not recouple
body lineage. Same-area exposure matching reduces active-null/shared exposure
without making east_B approach the west_A body-lineage member.

Next correction should vary body-coupling geometry under same-area exposure
matching, not simply remove more overlap.
```

## Step 47C - Body-Coupling Geometry Correction

Status:

```text
completed_cuda_body_coupling_geometry_correction_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step47-east-b-decontamination-rung-v1/p30_step47_east_b_decontamination_rung_summary.json
```

Runner:

```text
experiments/scripts/p30_run_step47c_body_coupling_geometry_correction.py
```

Output root:

```text
outputs/p30/step47c-body-coupling-geometry-correction-v1/
```

Artifacts:

```text
outputs/p30/step47c-body-coupling-geometry-correction-v1/p30_step47c_body_coupling_geometry_correction_summary.json
outputs/p30/step47c-body-coupling-geometry-correction-v1/p30_step47c_body_coupling_geometry_correction_summary.md
outputs/p30/step47c-body-coupling-geometry-correction-v1/p30_step47c_classification_ladder_v6.json
```

Execution:

```text
CUDA dispatched;
12 / 12 rows passed.
```

Verdict:

```text
step47c_body_coupling_remains_gate_score_only_non_promoting
```

Critical read:

```text
No body-lineage restoration candidate:
  body_coupled_strong_gated_candidates: []
  body_lineage_restored_candidates: []

Best row:
  47C_body_coupled_high_proposal
    active overlap:     0.048775
    shared overlap:     0.337623
    proposal_B overlap: 0.434191
    proposal_B peak:    0.148039
    score mean:         0.655699
    peak mean:          0.844720
    body mean:          0.466677
    gate pass:          2 / 3
    strong score:       2 / 3

Reference:
  original east_B body mean: 0.470501
  west_A body mean:          0.706197
```

Interpretation:

```text
High proposal-body/peak overlap plus low active-null exposure can restore
gate/score behavior, but the body lineage remains capped near the original
east_B value and does not approach west_A.

Next rung should classify directional/body-lineage asymmetry or replicate the
high-proposal 47C gate/score carrier class under local-null pressure.
```

## Step 47D - Gate/Score Competent Support Validation

Status:

```text
completed_cuda_gate_score_competent_support_validation_non_promoting
```

Basis:

```text
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
outputs/p30/step47c-body-coupling-geometry-correction-v1/p30_step47c_body_coupling_geometry_correction_summary.json
```

Runner:

```text
experiments/scripts/p30_run_step47d_gate_score_competent_support_validation.py
```

Output root:

```text
outputs/p30/step47d-gate-score-competent-support-v1/
```

Artifacts:

```text
outputs/p30/step47d-gate-score-competent-support-v1/p30_step47d_gate_score_competent_support_validation_summary.json
outputs/p30/step47d-gate-score-competent-support-v1/p30_step47d_gate_score_competent_support_validation_summary.md
outputs/p30/step47d-gate-score-competent-support-v1/p30_step47d_classification_ladder_v7.json
```

Execution:

```text
CUDA dispatched;
15 / 15 rows passed.
```

Implementation correction:

```text
The first Step 47D analysis used gate_score_* loaded-mask keys and produced
zero loaded-region scores because the shared Step 41/43 scorer only records
proposal_, active_null, and local_null source overlaps.

The runner was corrected to local_null_east_B_47d_* loaded-mask keys and the
CUDA rows were rerun. The artifacts above are from the corrected run.
```

Verdict:

```text
step47d_score_competent_body_coupled_but_gate_absent_with_local_shift_competition_non_promoting
```

Critical read:

```text
Declared property:
  gate_score_competent_body_coupled_support

Candidate:
  47D_candidate_high_proposal
    score mean:          0.680880
    peak mean:           0.854960
    loaded overlap mean: 0.656551
    body mean:           0.506801
    gate pass:           0 / 3
    strong score:        3 / 3

Key control:
  47D_nearby_shift_north
    score mean:          0.667785
    peak mean:           0.851940
    loaded overlap mean: 0.136877
    body mean:           0.483629
    gate pass:           2 / 3
    strong score:        2 / 3
```

Observed classes:

```text
score_competent_body_coupled_support_without_gate
gate_score_competent_low_overlap_neighbor_support
local_shift_score_competitive_without_declared_property
```

Interpretation:

```text
The high-proposal east_B support is replicated as a score-competent,
body-coupled loaded-support pocket, but not as a gate-competent pocket.
Nearby shifted support can be score-competitive and gate-positive while failing
the declared loaded-overlap coupling gate.

Next branch should separate gate competence from loaded-support coupling,
likely as a support-regime phase relation or focused 48A gate-vs-overlap map.
```

## Step 47E - Gate-Competence Interpolation

Status:

```text
completed_cuda_gate_competence_interpolation_non_promoting
```

Runner:

```text
experiments/scripts/p30_run_step47e_gate_competence_interpolation.py
```

Output root:

```text
outputs/p30/step47e-gate-competence-interpolation-v1/
```

Artifacts:

```text
outputs/p30/step47e-gate-competence-interpolation-v1/p30_step47e_gate_competence_interpolation_summary.json
outputs/p30/step47e-gate-competence-interpolation-v1/p30_step47e_gate_competence_interpolation_summary.md
outputs/p30/step47e-gate-competence-interpolation-v1/p30_step47e_classification_ladder_v8.json
```

Execution:

```text
CUDA dispatched;
21 / 21 rows passed.
```

Verdict:

```text
step47e_gate_overlap_tradeoff_phase_non_promoting
```

Critical read:

```text
47E_interp_y0320:
  score mean:          0.655507
  peak mean:           0.848398
  loaded overlap mean: 0.511837
  body mean:           0.462617
  gate pass:           0 / 3
  strong score:        3 / 3

47E_interp_y0310:
  score mean:          0.614197
  peak mean:           0.828292
  loaded overlap mean: 0.411125
  body mean:           0.400101
  gate pass:           2 / 3
  strong score:        2 / 3
```

Interpretation:

```text
Same-shape northward interpolation improves gate competence only after loaded
overlap drops below the declared 0.50 coupling threshold.
```

## Step 47F - Gate/Overlap Boundary Refinement

Status:

```text
completed_cuda_gate_overlap_boundary_refinement_non_promoting
```

Runner:

```text
experiments/scripts/p30_run_step47f_gate_overlap_boundary_refinement.py
```

Output root:

```text
outputs/p30/step47f-gate-overlap-boundary-refinement-v1/
```

Artifacts:

```text
outputs/p30/step47f-gate-overlap-boundary-refinement-v1/p30_step47f_gate_overlap_boundary_refinement_summary.json
outputs/p30/step47f-gate-overlap-boundary-refinement-v1/p30_step47f_gate_overlap_boundary_refinement_summary.md
outputs/p30/step47f-gate-overlap-boundary-refinement-v1/p30_step47f_classification_ladder_v9.json
```

Execution:

```text
CUDA dispatched;
21 / 21 rows passed.
```

Verdict:

```text
step47f_partial_gate_improvement_loaded_coupled_boundary_non_promoting
```

Critical read:

```text
Partial gate-improved loaded-coupled rows:

47F_boundary_y3180:
  score mean:          0.626053
  peak mean:           0.860935
  loaded overlap mean: 0.616594
  body mean:           0.391171
  gate pass:           1 / 3
  strong score:        3 / 3

47F_boundary_y3190:
  score mean:          0.669680
  peak mean:           0.853027
  loaded overlap mean: 0.551101
  body mean:           0.486334
  gate pass:           1 / 3
  strong score:        3 / 3

Full gate-loaded-overlap candidates:
  []
```

Interpretation:

```text
Step 47F found a boundary improvement: y=0.318-0.319 preserves loaded coupling
and raises gate count from 0 / 3 to 1 / 3. It does not reach the 2 / 3 gate
threshold. The next 47 substep should vary shape/shoulder around y=0.318-0.319
rather than continuing same-ellipse translation.
```

Heavy-validation note:

```text
Step 47D-G are lightweight P30 carrier-classification rows. Before promotion
beyond P30 diagnostic status, compare a small selected Step 47 panel against
P29 Step 11-like normal-form witness, v-guard, Appendix-C event/action/split
instrumentation, and denser readback if needed.
```

## Step 47G - Gate-Lift Shape Refinement

Status:

```text
completed_cuda_gate_lift_shape_refinement_bounded_candidate_non_promoting
```

Runner:

```text
experiments/scripts/p30_run_step47g_gate_lift_shape_refinement.py
```

Output root:

```text
outputs/p30/step47g-gate-lift-shape-refinement-v1/
```

Artifacts:

```text
outputs/p30/step47g-gate-lift-shape-refinement-v1/p30_step47g_gate_lift_shape_refinement_summary.json
outputs/p30/step47g-gate-lift-shape-refinement-v1/p30_step47g_gate_lift_shape_refinement_summary.md
outputs/p30/step47g-gate-lift-shape-refinement-v1/p30_step47g_classification_ladder_v10.json
```

Execution:

```text
CUDA dispatched;
24 / 24 rows passed.
```

Verdict:

```text
step47g_shape_refined_gate_lift_loaded_coupled_candidate_non_promoting
```

Critical read:

```text
47G_y3180_northcap40:
  score mean:          0.619769
  peak mean:           0.856640
  loaded overlap mean: 0.613496
  body mean:           0.382897
  gate pass:           2 / 3
  strong score:        2 / 3

47G_y3190_northcap60:
  score mean:          0.603257
  peak mean:           0.832372
  loaded overlap mean: 0.526432
  body mean:           0.374142
  gate pass:           2 / 3
  strong score:        2 / 3
```

Interpretation:

```text
Step 47G found the first lightweight P30 gate/loaded-overlap candidates in the
Step 47 branch. The successful object is an area-preserving north-cap/south-trim
shape morph, not another same-ellipse translation.

This remains non-promoting until replicated or compared with P29 Step 11-like
heavy witness / Appendix-C settings.
```

## Step 47H - Selected Gate-Lift Heavy Observation Validation

Status:

```text
completed_cuda_selected_gate_lift_heavy_observation_non_promoting
```

Runner:

```text
experiments/scripts/p30_run_step47h_selected_gate_lift_validation.py
```

Output root:

```text
outputs/p30/step47h-selected-gate-lift-validation-v1/
```

Execution:

```text
15 / 15 CUDA rows passed.
```

Verdict:

```text
step47h_heavy_observation_splits_gate_loaded_coupling_and_reveals_appendix_c_prepare_surface_non_promoting
```

Key result:

```text
The two 47G lightweight candidates did not survive as full gate/loaded-overlap
candidates under heavy observation.

47F_boundary_y3100 is gate competent but low-overlap.
47F_boundary_y3180 and y3190 are loaded-coupled but only partial-gate.
47G_y3180_northcap40 remains loaded-coupled but drops to 1 / 3 gate.
47G_y3190_northcap60 loses gate and loaded-overlap threshold status.

Four loads emit policy-gated Appendix-C prepare eligibility, but no split is
executed and no basin object is defined.
```

Next:

```text
Classify the Appendix-C prepare-eligible support surface before deciding
whether the optional 47D high-score/no-gate comparator is useful.
```

## Step 47I - Appendix-C Prepare-Surface Classification

Status:

```text
completed_audit_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step47i_appendix_c_prepare_surface_classification.py
```

Output root:

```text
outputs/p30/step47i-appendix-c-prepare-surface-classification-v1/
```

Verdict:

```text
step47i_prepare_surface_classified_seedable_subset_not_gate_or_loaded_specific_non_promoting
```

Key classification:

```text
semantic_event_report_only samples: 277
seedable prepare samples:            49
executed split samples:               0

Prepare eligibility is the seedable subset of a broader report-only surface.
It crosses gate and loaded-coupling boundaries.
```

Next:

```text
Use the report-only -> seedable prepare -> executed split absent ladder as the
next design object. Run a 47J comparator only if needed to separate seedable
prepare from high-score/no-gate support.
```

## Step 48 - Appendix-C Prepare-To-Split Ladder

Status:

```text
active_branch_defined_after_step47i
```

Reason for new step number:

```text
Step 47 remains the gate/loaded-overlap support-geometry ladder.
Step 48 is a different ladder: Appendix-C report-only -> seedable prepare ->
stable/recurrent seedable prepare -> execute-split candidate -> executed split
-> post-split persistence/basin-object audit.

Shape remains an axis, but the top-level object is now Appendix-C activity.
```

## Step 48A - Prepare-To-Split Ladder Bridge

Status:

```text
completed_audit_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step48a_prepare_to_split_ladder_bridge.py
```

Output root:

```text
outputs/p30/step48a-prepare-to-split-ladder-bridge-v1/
```

Verdict:

```text
step48a_prepare_to_split_ladder_bridge_defined_non_promoting
```

Key bridge:

```text
47G_y3180_northcap40 becomes the late-recurrent prepare anchor:
  report-only samples 91
  prepare samples 14
  prepare seeds 3 / 3
  windows early 3, mid 7, late 4

47F_boundary_y3100 remains the gate-low-overlap prepare comparator:
  report-only samples 44
  prepare samples 12
  prepare seeds 3 / 3
  windows early 3, mid 9
```

## Step 48B - Stable/Recurrent Prepare Search

Status:

```text
completed_cuda_search
```

Runner:

```text
experiments/scripts/p30_run_step48b_stable_prepare_search.py
```

Output root:

```text
outputs/p30/step48b-stable-prepare-search-v1/
```

Verdict:

```text
step48b_late_recurrent_prepare_improved_candidate_non_promoting
```

Execution:

```text
9 / 9 CUDA rows passed.
Appendix-C remained prepare-only; execute_split was not requested.
```

Key result:

```text
48B_y3180_northcap30:
  score mean 0.623750
  loaded overlap mean 0.653931
  gate pass 1 / 3
  prepare seeds 3 / 3
  prepare samples 33
  late prepare 11
  windows early 5, mid 17, late 11

48B_y3170_northcap40:
  score mean 0.626711
  loaded overlap mean 0.552041
  gate pass 2 / 3
  prepare seeds 3 / 3
  prepare samples 21
  late prepare 2

48B_y3180_northcap50:
  score mean 0.607833
  loaded overlap mean 0.581766
  gate pass 0 / 3
  prepare seeds 3 / 3
  prepare samples 9
  late prepare 0
```

Next:

```text
Classify the 48B result before any execute-split branch. The immediate object
is stable/recurrent seedable prepare, not basin formation.
```

## Step 48C - Stable/Late Prepare Classifier

Status:

```text
completed_audit_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step48c_stable_late_prepare_classifier.py
```

Output root:

```text
outputs/p30/step48c-stable-late-prepare-classifier-v1/
```

Verdict:

```text
step48c_loaded_late_and_gate_adjacent_axes_split_no_singleton_execute_anchor_non_promoting
```

Key classification:

```text
48B_y3180_northcap30:
  class loaded_late_prepare_anchor
  overlap 0.653931
  gate 1 / 3
  prepare 33
  late 11

48B_y3170_northcap40:
  class gate_adjacent_prepare_comparator
  overlap 0.552041
  gate 2 / 3
  prepare 21
  late 2

48B_y3180_northcap50:
  class overcap_late_suppressed_prepare_member
  overlap 0.581766
  gate 0 / 3
  prepare 9
  late 0
```

Decision:

```text
No singleton execute-split anchor exists. The loaded/late prepare axis and the
gate axis remain split. Preserve a paired-anchor design for the next branch:
  48B_y3180_northcap30 as loaded/late prepare anchor
  48B_y3170_northcap40 as gate-adjacent comparator
```

## Step 48D - Paired-Anchor Execute-Eligibility Probe

Status:

```text
completed_cuda_execution_probe
```

Runner:

```text
experiments/scripts/p30_run_step48d_paired_anchor_execute_eligibility_probe.py
```

Output root:

```text
outputs/p30/step48d-paired-anchor-execute-eligibility-v1/
```

Verdict:

```text
step48d_prepared_hash_execute_reached_for_pair_non_promoting
```

Execution:

```text
6 / 6 CUDA rows passed.
Step 48B policy ids and prepare hashes were reused to satisfy the two-phase
execute_split contract.
Split feedback disabled.
```

Key result:

```text
48B_y3180_northcap30:
  role loaded_late_prepare_anchor
  executed seeds 3 / 3
  executed steps [430, 250, 210]

48B_y3170_northcap40:
  role gate_adjacent_prepare_comparator
  executed seeds 3 / 3
  executed steps [120, 420, 110]
```

Boundary:

```text
Both axes execute under their own expected prepare hashes. This opens a
split-execution telemetry rung, but does not choose between loaded/late prepare
and gate competence. No post-split persistence/object audit was run.
```

## Step 48E - Paired Post-Split Object Audit

Status:

```text
completed_audit_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step48e_paired_post_split_object_audit.py
```

Output root:

```text
outputs/p30/step48e-paired-post-split-object-audit-v1/
```

Verdict:

```text
step48e_execute_split_ephemeral_no_post_split_object_non_promoting
```

Execution:

```text
Compared each Step 48D execute row to its matching Step 48B prepare-only row.
No CUDA dispatched.
```

Key result:

```text
48B_y3180_northcap30:
  post-split object candidates 0 / 3
  field-delta rows 0 / 3
  telemetry-persistent rows 0 / 3
  max post-split field delta 0.000000

48B_y3170_northcap40:
  post-split object candidates 0 / 3
  field-delta rows 0 / 3
  telemetry-persistent rows 0 / 3
  max post-split field delta 0.000000
```

Boundary:

```text
Step 48D reached execute_split telemetry, but Step 48E finds no post-split
persistence or basin-object evidence under the no-feedback runtime.
```

## Step 48F - Split Feedback Intervention

Status:

```text
completed_cuda_intervention_probe
```

Runner:

```text
experiments/scripts/p30_run_step48f_split_feedback_intervention.py
```

Output root:

```text
outputs/p30/step48f-split-feedback-intervention-v1/
```

Verdict:

```text
step48f_split_feedback_couples_into_geometry_non_promoting
```

Code precheck:

```text
simulation-v22-cuda.py already contains the split-feedback path. The run did
not require simulator code changes; it required enabling split feedback and
using a P30 Step 48F wrapper policy aligned to the Step 48B/48D policy ids and
packet ids.
```

Execution:

```text
6 / 6 CUDA rows passed.
Rows reused the Step 48D paired execute surface with split feedback enabled.
Each feedback row was compared against its matching Step 48D no-feedback
execute row.
```

Key result:

```text
48B_y3170_northcap40:
  execute seeds 3 / 3
  feedback core seeds 3 / 3
  field-delta seeds 3 / 3
  feedback core steps 1150
  max post-activation delta 0.038211

48B_y3180_northcap30:
  execute seeds 3 / 3
  feedback core seeds 3 / 3
  field-delta seeds 3 / 3
  feedback core steps 910
  max post-activation delta 0.004461
```

Boundary:

```text
Step 48F shows post-split geometric coupling under an explicit split-feedback
intervention. This is not post-split basin objecthood and does not promote
identity, abundance, commitment, learning, collapse, or persistence claims.
```

## Step 48G - Feedback Geometry Classifier

Status:

```text
completed_audit_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step48g_feedback_geometry_classifier.py
```

Output root:

```text
outputs/p30/step48g-feedback-geometry-classifier-v1/
```

Verdict:

```text
step48g_feedback_geometry_classified_as_latched_split_neighborhood_scar_non_promoting
```

Execution:

```text
6 / 6 Step 48F rows classified.
No CUDA dispatched.
Compared feedback rows to matched Step 48D no-feedback execute rows.
```

Key result:

```text
48B_y3170_northcap40:
  coupled 3 / 3
  bounded split-neighborhood scar 3 / 3
  readback-silent 3 / 3
  daughter identity persistent 0 / 3
  dominant field J_mag 3 / 3
  max dominant delta 0.038211
  median final/peak ratio 0.122158

48B_y3180_northcap30:
  coupled 3 / 3
  bounded split-neighborhood scar 3 / 3
  readback-silent 3 / 3
  daughter identity persistent 0 / 3
  dominant field J_mag 2 / 3, C 1 / 3
  max dominant delta 0.004461
  median final/peak ratio 0.968576
```

Classification:

```text
48G classifies the 48F consequence as a latched split-neighborhood field scar:
flux/J-first, C-residue-bearing, readback-silent, and not a persistent
daughter-object or basin.
```

## Step 49 - Polarity Transform Branch

Status:

```text
defined_not_started
```

Reason for new step number:

```text
Step 48 completed the geometry-changing split ladder. It proved that
execute_split becomes actual PDE geometry only when split feedback is enabled,
and Step 48G classified the result as a latched split-neighborhood field scar.

Step 49 is a new branch. It asks whether post-split difference can become
interpretable post-split geometry, especially polarity transformation.
```

Intro:

```text
The target is not copied-cell identity or unchanged daughter persistence. If a
split causes no change, that is the weak result. The useful Step 48 result is
that split feedback creates difference.

Step 49 ladder:
  execute_split event
  -> post-split difference
  -> localized post-split geometry
  -> meaningful polarity transform
  -> polarity multiplication
  -> recurrent polarity-generating regime

Desired polarity pattern:
  pre-split geometry:
    one bipolar object / two-pole tension
  split action:
    applied at the neck or between-pole region
  post-split geometry:
    poles separate or redistribute
    each side expresses a new local bipolar relation
```

First proposed action:

```text
Step 49A should audit existing Step 48F fields for polarity structure using
Jx/Jy, not only J_mag. Classify whether the observed scar is unresolved,
single-axis, two-lobed, or emerging bipolar substructure before changing the
geometry.
```

## Step 49A - Polarity Transform Audit

Status:

```text
completed_audit_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49a_polarity_transform_audit.py
```

Output root:

```text
outputs/p30/step49a-polarity-transform-audit-v1/
```

Verdict:

```text
step49a_polarity_present_but_unresolved_no_transform_non_promoting
```

Execution:

```text
6 / 6 Step 48F rows classified.
No CUDA dispatched.
Compared Step 48F feedback fields to matched Step 48D no-feedback execute
fields using Jx/Jy and delta-J divergence.
```

Key result:

```text
48B_y3170_northcap40:
  projection polarity 3 / 3
  source/sink polarity 3 / 3
  unresolved polarity scars 3 / 3
  bipolar transform candidates 0 / 3
  polarity multiplication candidates 0 / 3
  peak delta magnitude max 0.043005

48B_y3180_northcap30:
  projection polarity 3 / 3
  source/sink polarity 3 / 3
  unresolved polarity scars 3 / 3
  bipolar transform candidates 0 / 3
  polarity multiplication candidates 0 / 3
  peak delta magnitude max 0.012090
```

Classification:

```text
49A reaches polarity-bearing difference. The split-feedback scar has signed
delta-J polarity and source/sink structure, but it is unresolved at the
current field resolution and does not yet qualify as meaningful polarity
transform or polarity multiplication.
```

## Step 49B - Resolvable Polarity Probe

Status:

```text
completed_native_resolution_cuda_and_classification
```

Runners:

```text
experiments/scripts/p30_run_step48d_paired_anchor_execute_eligibility_probe.py
experiments/scripts/p30_run_step48f_split_feedback_intervention.py
experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py
```

Output root:

```text
outputs/p30/step49b-resolvable-polarity-probe-v1/
```

Verdict:

```text
step49b_native_resolution_polarity_multiplication_candidate_requires_replication_non_promoting
```

Execution:

```text
native no-feedback execute:
  6 / 6 CUDA rows passed

native feedback execute:
  6 / 6 CUDA rows passed

classification:
  6 / 6 paired native-resolution rows classified

field_downsample = 1
field_interval = 50
```

Key result:

```text
48B_y3170_northcap40:
  polarity present 3 / 3
  bipolar transform candidates 2 / 3
  polarity multiplication candidates 0 / 3
  unresolved despite native resolution 1 / 3
  peak delta magnitude max 0.121234

48B_y3180_northcap30:
  polarity present 3 / 3
  bipolar transform candidates 2 / 3
  polarity multiplication candidates 2 / 3
  unresolved despite native resolution 1 / 3
  peak delta magnitude max 0.012302
```

Classification:

```text
49B lifts the Step 49A sub-pixel readback limitation. At native field
resolution, the same split-feedback surface yields resolved bipolar transform
candidates in 4 / 6 rows and polarity multiplication candidates in 2 / 6 rows.

This is a post-split geometry class, not a basin, identity, abundance,
learning, collapse, or recurrent polarity-generation claim.
```

Next:

```text
Step 49C should replicate and classify the 49B candidate class, especially
the northcap30 polarity multiplication candidates, before changing geometry.
If replication is weak, move to wider pole spacing, stronger pre-existing
poles, or explicit split-at-neck geometry.
```

## Step 49C - Polarity Multiplication Classifier

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py
```

Output root:

```text
outputs/p30/step49c-polarity-multiplication-classifier-v1/
```

Verdict:

```text
step49c_northcap30_component_pair_family_with_resolved_multiplication_subclass_non_promoting
```

Execution:

```text
6 / 6 Step 49B native-resolution rows classified.
No CUDA dispatched.
```

Key result:

```text
48B_y3170_northcap40:
  component local-pair multiplicity 1 / 3
  resolved local-pair multiplicity 0 / 3
  resolved single-bipolar / long-axis scar 2 / 3
  peak delta magnitude max 0.121234

48B_y3180_northcap30:
  component local-pair multiplicity 3 / 3
  resolved local-pair multiplicity 2 / 3
  component-pair texture without resolved transform 1 / 3
  peak delta magnitude max 0.012302
```

Classification:

```text
49C classifies northcap30 as a local polarity-pair family candidate with a
resolved multiplication subclass. This is a clearer internal taxonomy of the
49B candidate, not a recurrent polarity-generation result.

Northcap40 mostly remains a resolved single-bipolar or long-axis scar, with
one weaker component-pair texture row.
```

Next:

```text
Step 49D should replicate the northcap30 local polarity-pair family with fresh
seeds or altered split placements while preserving matched no-feedback
controls.
```

## Step 49D - Northcap30 Polarity-Pair Family Replication

Status:

```text
completed_fresh_seed_replication
```

Runner sequence:

```text
experiments/scripts/p30_run_step48b_stable_prepare_search.py
experiments/scripts/p30_run_step48d_paired_anchor_execute_eligibility_probe.py
experiments/scripts/p30_run_step48f_split_feedback_intervention.py
experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py
experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py
experiments/scripts/p30_run_step49d_replication_summary.py
```

Output root:

```text
outputs/p30/step49d-polarity-pair-family-replication-v1/
```

Verdict:

```text
step49d_pair_multiplicity_not_reproduced_bipolar_scar_reproduced_non_promoting
```

Execution:

```text
fresh northcap30 seeds: 2711, 2712, 2713
prepare rows passed: 3 / 3
matched no-feedback execute rows passed: 3 / 3
matched split-feedback execute rows passed: 3 / 3
field_downsample: 1
field_interval: 50
```

Key result:

```text
prepare_seed_count: 3
prepare_step_count: 14
late_prepare_count: 0

bipolar_transform_candidate_rows: 2 / 3
polarity_multiplication_candidate_rows: 0 / 3
local_pair_multiplicity_rows: 0 / 3
resolved_local_pair_multiplicity_rows: 0 / 3
resolved_single_bipolar_rows: 2 / 3
unresolved_scar_rows: 1 / 3
peak_delta_magnitude_max: 0.040793
```

Classification:

```text
49D does not reproduce the 49C northcap30 local polarity-pair multiplicity
class under fresh seeds. It does reproduce the split-feedback path and a
native-resolution single-bipolar / long-axis scar class.

The pair-multiplicity object remains a localized 49C candidate, not a
reproducible family. The absence of late prepare in 49D is a plausible axis for
the difference, but this is not proven by the replication alone.
```

Next:

```text
Do not promote northcap30 pair multiplicity.
Next useful tests are late-prepare-specific replication or explicit
split-at-neck / bipolar-neck geometry.
```

## Step 49E - Prepare-Timing Axis

Status:

```text
completed_prepare_timing_axis_test
```

Runner sequence:

```text
experiments/scripts/p30_run_step48d_paired_anchor_execute_eligibility_probe.py
experiments/scripts/p30_run_step48f_split_feedback_intervention.py
experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py
experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py
experiments/scripts/p30_run_step49e_prepare_timing_axis_summary.py
```

Output root:

```text
outputs/p30/step49e-prepare-timing-axis-v1/
```

Verdict:

```text
step49e_prepare_timing_sensitive_pair_multiplicity_first_prepare_single_bipolar_scar_non_promoting
```

Execution:

```text
prepare_hash_strategy: first
native field readback: field_downsample = 1, field_interval = 50
no-feedback execute rows passed: 6 / 6
split-feedback execute rows passed: 6 / 6
classification completed through 49B/49C-style probes
```

Key result:

```text
latest prepare source, northcap30:
  selected prepare steps [430, 250, 210]
  local pair multiplicity 3 / 3
  resolved local pair multiplicity 2 / 3
  peak delta max 0.012302

first prepare 49E, northcap30:
  selected prepare steps [70, 100, 70]
  bipolar transform candidates 3 / 3
  local pair multiplicity 0 / 3
  resolved single-bipolar rows 3 / 3
  peak delta max 9.336735

first prepare 49E, northcap40:
  selected prepare steps [10, 10, 10]
  bipolar transform candidates 0 / 3
  unresolved scars 3 / 3
  peak delta max 8.753056
```

Classification:

```text
49E classifies the northcap30 pair-multiplicity object as prepare-state /
split-placement sensitive. Earlier split placement creates a much stronger
field delta, but it organizes as single-bipolar / long-axis scar rather than
local polarity-pair multiplicity.

The next object is meaningful split placement or explicit bipolar-neck
geometry, not more amplitude.
```

## Step 49F - Post-Split Transformation Atlas

Status:

```text
completed_observation_atlas
```

Runner sequence:

```text
experiments/scripts/p30_run_step48d_paired_anchor_execute_eligibility_probe.py
experiments/scripts/p30_run_step48f_split_feedback_intervention.py
experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py
experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py
experiments/scripts/p30_run_step49f_post_split_transformation_atlas.py
```

Output root:

```text
outputs/p30/step49f-post-split-transformation-atlas-v1/
```

Verdict:

```text
step49f_observation_atlas_reveals_prepare_timing_transformation_family_non_promoting
```

Execution:

```text
first timing reused Step 49E
middle timing ran new native-resolution no-feedback + feedback rows
latest timing reused Step 49B/49C
middle no-feedback execute passed 6 / 6
middle split-feedback execute passed 6 / 6
```

Atlas:

```text
48B_y3180_northcap30:
  first: single_bipolar_scar, resemblance 0.000000, peak 9.336735
  middle: local_pair_multiplicity_like, resemblance 0.633333, peak 0.012408
  latest: resolved_pair_multiplicity_like, resemblance 0.816667, peak 0.012302

48B_y3170_northcap40:
  first: unresolved_polarity_scar, resemblance 0.000000, peak 8.753056
  middle: local_pair_multiplicity_like, resemblance 0.516667, peak 7.489534
  latest: single_bipolar_scar, resemblance 0.156667, peak 0.121234
```

Classification:

```text
49F restores the observation-first method. Multiplication is no longer the
target class; it is a resemblance/readiness rung. The observed object is a
prepare-timing transformation family. Northcap30 becomes more pair-like from
first to middle to latest prepare, while northcap40 follows a different mixed
timing surface.

The next object is phase/placement selection in the evolving PDE state.
```

## Step 49G - Phase/Placement Selector

Status:

```text
completed_classification_only_no_cuda
```

Intro:

```text
The next object is phase/placement selection in the evolving PDE state.

This means:
  at what state of the evolving PDE field do we apply the split?
  where, relative to the active polarity/neck/body structure, does that split
  land?

Same geometry, same seeds, and same split-feedback machinery produced different
post-split classes depending on prepare timing. Northcap30 moved from
single_bipolar_scar at first prepare, to local_pair_multiplicity_like at middle
prepare, to resolved_pair_multiplicity_like at latest prepare.

So 49G should classify the field-state / split-placement condition that
selects the post-split transformation family. It should not predict
multiplication as the demanded target.
```

Planned scope:

```text
Use existing first/middle/latest native-resolution rows first.

Classify pre-split field features around the split:
  polarity/neck/body relation,
  split midpoint relation to local polarity axis,
  source/sink or divergence structure,
  carrier concentration around the split,
  daughter axis relation to local field geometry.

Map those features to observed post-split class:
  unresolved_polarity_scar
  single_bipolar_scar
  local_pair_multiplicity_like
  resolved_pair_multiplicity_like
```

Runner:

```text
experiments/scripts/p30_run_step49g_phase_placement_selector.py
```

Output root:

```text
outputs/p30/step49g-phase-placement-selector-v1/
```

Verdict:

```text
step49g_extended_pre_split_polarity_selects_pair_like_unreadable_selects_unresolved_compact_ambiguous_non_promoting
```

Execution:

```text
classification only
no CUDA dispatched
18 first/middle/latest rows classified
```

Selector aggregate:

```text
extended_pre_split_polarity_neck:
  rows 5
  pair-like rows 5
  resolved pair-like rows 3
  single-bipolar rows 0
  unresolved rows 0

initial_unreadable_split:
  rows 3
  pair-like rows 0
  unresolved rows 3

compact_balanced_pre_split_body:
  rows 10
  pair-like rows 4
  resolved pair-like rows 1
  single-bipolar rows 6
  unresolved rows 0
```

Classification:

```text
49G finds a partial selector, not a complete rule. Extended pre-split
polarity/source-sink separation near the split maps cleanly to pair-like
post-split geometry in this atlas. Initial unreadable split rows map to
unresolved scars. Compact balanced pre-split body states remain ambiguous.
```

## Step 49H - Compact Selector Enrichment

Status: completed, classification-only, no CUDA.

Naming note:

```text
This is Step 49H, not 49H-A. The next explicit split-neck observation condition
should be Step 49I, not 49H-B.
```

Runner:

```text
experiments/scripts/p30_run_step49h_compact_selector_enrichment.py
```

Output:

```text
outputs/p30/step49h-compact-selector-enrichment-v1/
```

Verdict:

```text
step49h_late_low_delta_compact_pair_surface_with_early_high_delta_exception_non_promoting
```

Compact subclass read:

```text
compact_late_low_delta_pair_like_surface:
  rows 3
  pair-like rows 3
  precision 1.000000
  recall 0.750000

compact_early_high_delta_load_phase_exception:
  rows 1
  pair-like rows 1

compact_single_bipolar_body_scar_subfamily:
  rows 6
  pair-like rows 0
  single-bipolar rows 6
```

Classification:

```text
49H enriches the compact selector but does not complete it. Late split plus
low delta cleanly selects 3/4 compact pair-like rows in the current atlas, but
one early high-delta compact row is also pair-like while other early high-delta
rows are single-bipolar. Compact behavior therefore still depends on load/phase
placement, not a single scalar field feature.
```

Next:

```text
Step 49I should run an explicit split-neck observation condition: place or
select split events relative to a measured neck/polarity relation and classify
the resulting post-split geometry.
```

## Step 49I - Explicit Split-Neck Observation Boundary

Status: completed, implementation-backed audit, no CUDA.

Runner:

```text
experiments/scripts/p30_run_step49i_explicit_split_neck_observation.py
```

Output:

```text
outputs/p30/step49i-explicit-split-neck-observation-v1/
```

Verdict:

```text
step49i_direct_feedback_neck_placement_not_expressible_selector_only_boundary_non_promoting
```

Implementation result:

```text
v22 can:
  expose coordinate-aware event/action target telemetry
  include primary_daughter_targets in the prepare hash
  select a prepared state by expected prepare hash

v22 cannot, unchanged:
  directly place the split-feedback coefficient neck at those target/neck
  coordinates
```

Classification:

```text
49I records an implementation boundary. Unchanged v22 supports selector-only
split-neck work: select prepare hashes whose observed event/action target lies
near a measured polarity neck, then classify the result. Direct feedback-neck
placement would require an explicit simulator/policy branch and is not a P30
v22 proof-run control.
```

## Step 49J - Selector-Only Split-Neck Cohort

Status: completed, CUDA selector-only split-neck cohort.

Intro:

```text
49I says unchanged v22 gives us two usable controls:

  prepare-hash selection
  event/action daughter target coordinates

but not:

  direct feedback-neck placement

So 49J selects existing prepare states where the Appendix-C action target is
closest to a measured polarity neck in the field, then runs normal execute_split
plus the existing split-feedback layer and classifies what happens.

The declared property is not "multiplication happens." It is:

  selector_only_split_neck_condition

The question is:

  When v22's own event/action target lands near an observed polarity neck,
  what class of post-split geometry does the existing feedback layer produce?

This keeps the Step 49 ladder observation-first. 49J does not impose a neck
placement. It selects from what the PDE state and current Appendix-C machinery
already produce, executes matched no-feedback and feedback rows, then classifies
the post-split geometry.
```

Runner:

```text
experiments/scripts/p30_run_step49j_selector_only_split_neck_cohort.py
```

Output:

```text
outputs/p30/step49j-selector-only-split-neck-cohort-v1/
```

Verdict:

```text
step49j_selector_only_neck_proximity_not_discriminative_pair_like_controls_competitive_non_promoting
```

Execution:

```text
selected prepare hashes:
  9

matched no-feedback execute rows:
  9 / 9 pass

matched feedback execute rows:
  9 / 9 pass

feedback core rows:
  9 / 9

field-delta rows:
  9 / 9
```

Selector outcome:

```text
neck_proximal_candidate:
  rows 6
  pair-like rows 2
  single-bipolar rows 4

neck_distant_control:
  rows 2
  pair-like rows 2
  single-bipolar rows 0

unreadable_control:
  rows 1
  pair-like rows 0
  single-bipolar rows 1
```

Classification:

```text
49J confirms that selector-only split-neck work is executable in unchanged v22,
and that the existing split-feedback layer couples into geometry for every
selected row.

However, measured neck proximity is not discriminative for pair-like geometry
in this cohort. The readable neck-distant controls are pair-like in 2 / 2 rows,
while the neck-proximal candidates are pair-like in 2 / 6 rows. The result
therefore redirects the selector question back toward phase/load/low-delta
timing rather than raw target-to-neck distance.
```

Boundary:

```text
49J is non-promoting. It is selector-only, not direct feedback-neck placement.
No recurrent polarity-generation, identity, abundance, basin, learning, or
collapse claim is promoted.
```

## Step 49K - Phase/Load/Low-Delta Selector Classifier

Status: completed, classification-only, no CUDA.

Intro:

```text
49K should be a classification step, not a new CUDA search yet.

Purpose:

  Given 49J showed that raw target-to-neck distance is not discriminative,
  classify which observed features actually separate pair-like post-split
  geometry from single-bipolar scar geometry.

Main question:

  When pair-like geometry appears, what class of selector produced it?

  Is it:
    late/low-delta timing,
    load-family phase,
    compact-body subclass,
    feedback delta amplitude,
    pre-split polarity structure,
    or some interaction among these?

Inputs:

  49G phase/placement selector rows
  49H compact selector enrichment
  49J selector-only split-neck outcome rows
  49B/49C-style polarity and component-pair classifications

No CUDA at first. 49K should be a classifier over existing rows.

The key methodological shift:

  49J asked whether neck proximity selects pair-like geometry.
  It does not.

  49K asks what did select pair-like geometry across the observed rows.

If 49K finds a clean class, then 49L becomes the CUDA validation step: select
rows by that observed class, not by neck proximity.
```

Runner:

```text
experiments/scripts/p30_run_step49k_phase_load_low_delta_selector_classifier.py
```

Output:

```text
outputs/p30/step49k-phase-load-low-delta-selector-classifier-v1/
```

Verdict:

```text
step49k_mature_low_delta_selector_candidate_neck_proximity_rejected_non_promoting
```

Candidate rule read:

```text
mature_phase_and_low_delta:
  selected rows 12
  pair-like rows 12
  precision 1.000000
  recall 0.923077

pre_mature_low_delta:
  selected rows 4
  pair-like rows 0
  single-bipolar rows 4
  precision 0.000000

step49j_neck_proximal:
  selected rows 6
  pair-like rows 2
  single-bipolar rows 4
  precision 0.333333

step49j_neck_distant_control:
  selected rows 2
  pair-like rows 2
  precision 1.000000
```

Classification:

```text
49K identifies mature phase plus low feedback delta as the cleanest current
selector: 12 / 12 observation rows are pair-like. Low delta alone is not enough,
because pre-mature low-delta rows are 0 / 4 pair-like and 4 / 4 single-bipolar.

This explains the 49J result: the neck-distant controls were not magic controls;
they were mature/low-delta rows. The neck-proximal rows mixed mature and
pre-mature/non-low-delta cases, so raw target-to-neck distance failed.
```

Next:

```text
Step 49L should validate mature-phase/low-delta selection with fresh CUDA rows,
not continue target-to-neck-distance selection. Preserve matched controls:
  low-delta but pre-mature
  mature but non-low-delta
  direct neck-proximal without mature low-delta
```

Boundary:

```text
49K is non-promoting. It is classification-only over existing observation rows,
not independent replication. No recurrent polarity generation, identity,
abundance, basin, learning, or collapse claim is promoted.
```

## Step 49L - Mature Low-Delta Selector Validation

Status: completed CUDA validation.

Intro:

```text
Step 49L validates the 49K selector candidate with fresh CUDA rows.

49K did not promote a property. It classified existing Step 49 observation rows
and found a cleaner selector than target-to-neck distance:

  mature phase + low feedback delta

The important negative control was also clear:

  low delta before the mature phase does not select pair-like geometry.

So 49L should not continue target-to-neck-distance selection. It should run a
fresh matched no-feedback/feedback panel over prepare hashes not used by the
49G/49J observation rows, then classify the actual post-split geometry.

The declared validation question is:

  Do fresh mature-phase selected rows fall into the low-delta/pair-like class
  more reliably than pre-mature or neck-proximal-without-mature controls?

The controls are part of the validation object:

  low-delta-but-pre-mature challenge rows
  direct neck-proximal rows without mature phase
  a northcap50 external shape member.

This remains P30 diagnostic work. A pass would validate a selector candidate
for the next rung, not recurrent polarity generation, identity, abundance, or
basin objecthood.
```

Runner:

```text
experiments/scripts/p30_run_step49l_mature_low_delta_selector_validation.py
```

Output:

```text
outputs/p30/step49l-mature-low-delta-selector-validation-v1/
```

Planned CUDA rows:

```text
10 no-feedback execute rows
10 feedback execute rows
```

Execution:

```text
10 / 10 no-feedback execute rows passed.
10 / 10 feedback execute rows passed.
simulation-v22-cuda.py unchanged.
```

Verdict:

```text
step49l_fresh_mature_phase_selector_partial_non_promoting
```

Role aggregate:

```text
mature_phase_candidate:
  rows 5
  pair-like rows 4
  low-delta rows 5
  classes:
    resolved local pair multiplicity-like 4
    resolved single-bipolar scar 1

external_shape_mature_control:
  rows 1
  pair-like rows 1
  low-delta rows 1
  class:
    local pair multiplicity-like 1

pre_mature_control:
  rows 2
  pair-like rows 0
  class:
    resolved single-bipolar scar 2

neck_proximal_pre_mature_control:
  rows 2
  pair-like rows 1
  classes:
    local pair multiplicity-like 1
    resolved single-bipolar scar 1
```

Classification:

```text
49L partially validates the 49K selector. Mature phase plus low delta is a
better selector than raw neck proximity and ordinary pre-mature controls, but
it is not sufficient: one mature/low-delta row remains single-bipolar, and one
high-delta neck-proximal pre-mature row is pair-like.

The next classification object is the remaining selector axis inside the
partial class, not a promotion to recurrent polarity generation.
```

Boundary:

```text
49L is non-promoting. It validates an improved selector candidate with fresh
CUDA rows, but does not establish recurrent polarity generation, identity,
abundance, basin, learning, or collapse.
```

## Step 49M - Selector Axis Exception Classifier

Status: completed classification-only, no CUDA.

Runner:

```text
experiments/scripts/p30_run_step49m_selector_axis_exception_classifier.py
```

Output:

```text
outputs/p30/step49m-selector-axis-exception-classifier-v1/
```

Verdict:

```text
step49m_non_resolved_neck_axis_completes_49l_selector_candidate_non_promoting
```

Rule read:

```text
49L broad numeric mature/low-delta candidate:
  rows 5
  pair-like rows 4
  single-bipolar rows 1

mature_or_external_low_delta_non_resolved_neck:
  rows 5
  pair-like rows 5
  single-bipolar rows 0

resolved_neck_proximal_extended_polarity:
  rows 2
  pair-like rows 0
  single-bipolar rows 2

pre_mature_high_mass_neck_distant:
  rows 2
  pair-like rows 0
  single-bipolar rows 2

pre_mature_high_delta_compact_exception:
  rows 1
  pair-like rows 1
```

Classification:

```text
49M completes the 49L selector candidate inside the current rows by adding a
pre-split neck axis.

Mature or external-mature low-delta rows that are not resolved neck-proximal
extended-polarity cases are 5 / 5 pair-like. The excluded resolved
neck-proximal extended-polarity axis is 2 / 2 resolved single-bipolar scar.

This means the 49L single-bipolar mature/low-delta exception is not random. It
belongs to a scar-producing pre-split placement class. Numeric maturity alone
is not geometric maturity.
```

Boundary:

```text
49M is non-promoting and classification-only. It defines a selector-axis
candidate and a scar axis, but does not establish recurrent polarity
generation, identity, abundance, basin, learning, or collapse.
```

## Step 49N - Selector Axis Validation

Status: completed CUDA validation.

Runner:

```text
experiments/scripts/p30_run_step49n_selector_axis_validation.py
```

Output:

```text
outputs/p30/step49n-selector-axis-validation-v1/
```

Execution:

```text
9 / 9 no-feedback execute rows passed.
9 / 9 feedback execute rows passed.
simulation-v22-cuda.py unchanged.
```

Verdict:

```text
step49n_selector_axis_validated_non_promoting
```

Role aggregate:

```text
non_resolved_neck_selector_candidate:
  rows 5
  pair-like rows 5
  low-delta rows 5
  single-bipolar rows 0

resolved_neck_extended_scar_control:
  rows 1
  pair-like rows 0
  single-bipolar rows 1
  low-delta rows 1

pre_mature_high_mass_neck_distant_control:
  rows 3
  pair-like rows 1
  single-bipolar rows 1
  fragmented texture rows 1
  low-delta rows 0
```

Classification:

```text
49N validates the 49M selector axis with fresh rows. The non-resolved-neck
mature selector candidates are 5 / 5 pair-like and 5 / 5 low-delta. The fresh
resolved-neck extended-polarity scar control is 1 / 1 resolved single-bipolar
scar.

The pre-mature high-mass neck-distant controls are not a clean scar class, so
they remain an unresolved control family rather than a validated selector
boundary.
```

Boundary:

```text
49N is non-promoting. It validates a selector axis with fresh CUDA rows, but
does not establish recurrent polarity generation, identity, abundance, basin,
learning, or collapse.
```

## Step 49O - Selector Stability Availability Classifier

Status: completed classification-only, no CUDA.

Runner:

```text
experiments/scripts/p30_run_step49o_selector_stability_availability_classifier.py
```

Output:

```text
outputs/p30/step49o-selector-stability-availability-classifier-v1/
```

Verdict:

```text
step49o_stability_pool_adjacent_only_requires_new_prepare_search_non_promoting
```

Selector pool:

```text
remaining selector candidate rows: 17
selector candidate sources: 3
selector candidate seeds: 2
selector candidate loads: 2
same-source adjacent selector rows: 13
cross-source/non-adjacent selector rows: 4 across 2 sources
fresh resolved-neck scar controls remaining: 0
```

Classification:

```text
49O says the current remaining Step48B pool is not a clean stability pool for
49P. It contains selector rows, but most are adjacent same-source prepare
hashes, and no fresh resolved-neck scar controls remain.

Running 49P from this pool would overstate independence and lose scar
specificity. A meaningful 49P should be prepare-search-backed: generate fresh
selector candidates and fresh scar controls, then run CUDA stability
validation.
```

Boundary:

```text
49O is non-promoting and classification-only. It is an availability read, not a
stability result and not recurrent polarity generation, identity, abundance,
basin, learning, or collapse.
```

## Step 49P - Prepare-Backed Selector Stability Validation

Status: completed CUDA partial, non-promoting.

Runner:

```text
experiments/scripts/p30_run_step49p_prepare_backed_selector_stability.py
```

Output:

```text
outputs/p30/step49p-prepare-backed-selector-stability-v1/
```

Verdict:

```text
step49p_selector_stability_partial_scar_controls_missing_non_promoting
```

Reason:

```text
49O says 49P should not reuse the remaining Step48B pool:
  13 / 17 selector rows are adjacent same-source prepare hashes
  only 4 selector rows are cross-source or non-adjacent
  fresh resolved-neck scar controls are exhausted
```

Purpose:

```text
Test whether the validated 49M/49N selector is reusable beyond the already
mined local pocket.
```

Execution:

```text
fresh prepare-search rows:
  12 / 12 passed

no-feedback execute rows:
  5 / 5 passed

feedback execute rows:
  5 / 5 passed

simulation-v22-cuda.py modified:
  false
```

Fresh prepare-pool classification:

```text
candidate rows:
  54

source runs:
  11

non_resolved_neck_selector_pool:
  14

pre_mature_unresolved_control_pool:
  36

unreadable_or_zero_score_prepare_row:
  4

resolved-neck scar-control pool:
  0
```

Selected panel:

```text
selected rows:
  5

selected source runs:
  5

selected seeds:
  4

selected loads:
  3

non_resolved_neck_selector_candidate:
  2

pre_mature_unresolved_control:
  3

resolved_neck_extended_scar_control:
  0
```

Post-split classification:

```text
non_resolved_neck_selector_candidate:
  rows 2
  pair-like rows 2
  low-delta rows 2
  classes:
    local_pair_multiplicity_like 1
    resolved_local_pair_multiplicity_like 1

pre_mature_unresolved_control:
  rows 3
  pair-like rows 1
  single-bipolar rows 2
  low-delta rows 2
  classes:
    local_pair_multiplicity_like 1
    resolved_single_bipolar_scar 2
```

Interpretation:

```text
49P partially reproduces the selector axis on a fresh prepare-backed panel:
2 / 2 selected non-resolved-neck mature selector candidates are pair-like and
low-delta.

The result is partial because the fresh prepare search did not regenerate
resolved-neck scar controls, so scar specificity could not be tested. It is
also not a broad stability result because the selected selector candidates came
from the northcap50 load family only.

The pre-mature control family remains leaky: 1 / 3 pre-mature controls became
local_pair_multiplicity_like by a high-delta route. Therefore pre-mature is not
a clean non-selector boundary.
```

Boundary:

```text
49P is stability validation only. It partially reproduces the selector in a
small fresh pool but does not promote recurrent polarity generation, identity,
abundance, basin, learning, or collapse.
```

Next:

```text
Run a classification step before another CUDA search. The next object is not
"try harder at 49P"; it is to separate selector stability, selector
availability, scar-control availability, and pre-mature leakage into distinct
observed properties.
```

## Step 49Q - Selector Availability and Leakage Classifier

Status: completed classification-only, no CUDA.

Runner:

```text
experiments/scripts/p30_run_step49q_selector_availability_leakage_classifier.py
```

Output:

```text
outputs/p30/step49q-selector-availability-leakage-classifier-v1/
```

Verdict:

```text
step49q_selector_reproduction_separated_from_availability_and_leakage_non_promoting
```

Purpose:

```text
Classify what 49P revealed after the result-bearing run, instead of treating
49P as one pass/fail stability verdict.
```

Result classes:

```text
selector_reproduction:
  selector_axis_reproduced_in_small_fresh_pool
  2 / 2 selected selector rows pair-like
  2 / 2 selected selector rows low-delta
  selected selector loads: 1
  selected selector sources: 2
  broad stability observed: false

selector_availability:
  selector_pool_present_but_independent_selection_sparse
  selector pool rows: 14
  selector pool sources: 2
  selector pool loads: 1

scar_control_availability:
  scar_control_unavailable_in_fresh_prepare_search
  scar pool rows: 0

premature_boundary:
  pre_mature_high_delta_leakage_not_clean_boundary
  pre-mature rows: 3
  pre-mature pair-like rows: 1
  high-delta pair-like leakage rows: 1
```

Practical interpretation:

```text
The separated properties prevent the next design from optimizing against the
wrong object.

Before 49Q, 49P could be compressed to partial pass / non-promoting. After 49Q,
the actionable structure is:

  selector reproduction works in a small selected pool
  selector availability is sparse
  scar-control availability is absent
  pre-mature boundary is leaky through a high-delta route

Each property implies a different next move:

  selector reproduction:
    the mature non-resolved-neck selector is not imaginary. When found, it can
    still produce low-delta pair-like geometry.

  selector availability:
    the blocker is finding enough independent examples, so the next search
    should broaden availability rather than rerun selected rows.

  scar-control availability:
    the old resolved-neck scar comparator is not naturally regenerated in this
    prepare regime, so we need either a new comparator class or a search design
    that intentionally regenerates it.

  pre-mature leakage:
    pre-mature is not a clean negative control. It can produce pair-like
    geometry by a high-delta route, so future classifiers must separate
    low-delta mature-selector pair-like geometry from high-delta pre-mature
    leakage pair-like geometry.

The practical gain is that we no longer ask why 49P did not promote. We ask
which property to improve or classify next.
```

Method update:

```text
49Q should be separate only because 49P had already completed.

Future substantial P30 runners should emit an automatic post-result
classification layer after result metrics are written:

  run step N
  observe result classes
  classify what changed or was revealed
  then define step N+1
```

Boundary:

```text
49Q is classification-only. It does not promote recurrent polarity generation,
identity, abundance, basin, learning, or collapse.
```

## Step 49R - Reproduction-Relevant Selector Availability Expansion

Status: completed CUDA run with integrated post-result classification.

Runner:

```text
experiments/scripts/p30_run_step49r_reproduction_selector_availability_expansion.py
```

Output:

```text
outputs/p30/step49r-reproduction-selector-availability-expansion-v1/
```

Verdict:

```text
step49r_selector_availability_expanded_and_validation_executed_non_promoting
```

Purpose:

```text
49Q showed that the next reproduction-relevant property was selector
availability, not another direct selector-reproduction check.

The question for 49R was:

  can the regime make mature non-resolved-neck selector states common enough
  across seeds and load/geometry families that they become a usable parent-state
  pool?

The runner used the new contract:

  run the expanded surface
  classify what appeared
  validate selected rows only if availability passed
  emit post-result classification in the same step
```

Prepare panel:

```text
loads:
  49R_y3180_northcap46
  49R_y3180_northcap50
  49R_y3180_northcap54
  49R_y3175_northcap50
  49R_y3185_northcap50

seeds:
  2731 / 2732 / 2733 / 2734

prepare runs:
  20 / 20 passed

classified prepare candidates:
  111
```

Availability:

```text
selector pool:
  rows 41
  sources 10
  load families 5

required:
  rows >= 8
  sources >= 3
  load families >= 2

gate:
  passed
```

Prepare classes:

```text
non_resolved_neck_selector_pool:
  41 rows

pre_mature_unresolved_control_pool:
  58 rows

unreadable_or_zero_score_prepare_row:
  12 rows

resolved-neck scar-control pool:
  0 rows
```

Validation:

```text
selected rows:
  11

selected selector rows:
  8

selected pre-mature control rows:
  3

no-feedback execute:
  11 / 11 passed

feedback execute:
  11 / 11 passed
```

Post-result classes:

```text
selector_availability:
  selector_availability_expanded_for_reproduction_relevant_parent_states

selector_validation:
  expanded_selector_rows_remain_low_delta_pair_like

scar_control_availability:
  scar_control_unavailable

premature_boundary:
  pre_mature_high_delta_leakage_not_observed_in_selected_rows

automatic_classification_layer:
  post_result_classification_integrated_in_runner
```

Outcome:

```text
selected selector rows:
  8 / 8 low-delta
  6 / 8 pair-like
  0 / 8 high-delta
  2 / 8 resolved single-bipolar scar

selected pre-mature rows:
  2 / 3 low-delta
  1 / 3 pair-like
  1 / 3 high-delta
  0 / 3 high-delta pair-like leakage
```

Interpretation:

```text
49R establishes that selector availability can be expanded. The mature
non-resolved-neck selector is no longer only a small selected-pool effect from
49P; it appears across 41 rows, 10 sources, and all 5 tested load families.

This is useful progress for the reproduction ladder because it gives us a
larger parent-state pool. It is not yet recurrent polarity generation or
abundance. It says that eligible parent-like states are available enough for
the next rung to test transform quality, comparator specificity, or recurrence.

Availability and transform quality are separated. y3180 northcap54 was the
cleanest selected low-delta pair-like subfamily in this run. y3185 northcap50
had many selector-pool rows but did not produce selected pair-like outcomes,
so a large selector pool is not automatically a good transform surface.

The resolved-neck scar-control gap remains. The pre-mature high-delta leakage
seen in 49P was not reproduced in selected 49R rows, but pre-mature still
cannot be treated as a clean null because one selected pre-mature row was
pair-like by a low-delta route.
```

Boundary:

```text
49R is non-promoting. It expands and validates selector availability, but does
not promote recurrent polarity generation, identity, abundance, basin,
learning, or collapse.
```

Next:

```text
Use the 49R pool as the next instrument. The likely next rung is recurrent
selector availability:

  does a selector-rich regime keep producing new eligible split-transform
  states after feedback/continuation,
  or did 49R only find a larger one-generation parent pool?

Alternative useful branches are transform-quality selection and deliberate
scar-control regeneration.
```

## Step 49S - Recurrent Selector Availability Audit

Status: completed classification-only, no CUDA.

Runner:

```text
experiments/scripts/p30_run_step49s_recurrent_selector_availability_audit.py
```

Output:

```text
outputs/p30/step49s-recurrent-selector-availability-audit-v1/
```

Verdict:

```text
step49s_recurrent_selector_availability_candidate_policy_hash_blocked_non_promoting
```

Purpose:

```text
Use the existing 49R feedback telemetry to classify whether selector-rich rows
continue producing eligible parent-like states after the first split-feedback
event.

49S does not require or expect a second executed split. In unchanged v22, the
49R execution policy is selected-hash gated. A later seedable state with a new
prepare hash should be blocked. The observed object is therefore:

  post-split seedable recurrence
  plus policy/hash-blocked non-execution
```

Result:

```text
rows audited:
  11

selected selector rows:
  8

selected selector rows with post-split seedable recurrence:
  7 / 8

pair-like selected selector rows with post-split seedable recurrence:
  6

selector recurrence load families:
  5 / 5

selector recurrence seeds:
  4 / 4

distinct new post-split prepare hashes:
  21 total
  17 from selected selector rows

policy/hash-blocked rows:
  8

post-split recurrent execute rows:
  0

pre-mature rows with post-split seedable recurrence:
  1 / 3
```

Gate:

```text
required recurrent selector rows:
  4

observed recurrent selector rows:
  7

required recurrent selector load families:
  2

observed recurrent selector load families:
  5

required pair-like recurrent selector rows:
  4

observed pair-like recurrent selector rows:
  6

gate:
  passed
```

Classes:

```text
recurrent_selector_availability_candidate_observed_policy_blocked
post_split_seedable_states_policy_hash_blocked_no_recurrent_execute
premature_post_split_seedable_leakage_present
recurrent_availability_not_recurrent_polarity_generation
```

Interpretation:

```text
49S rejects the strict one-generation-parent-pool reading for 49R. The selected
selector rows usually continue producing seedable states after the first
split-feedback event.

This is a useful reproduction-ladder step, but it remains below recurrent
generation. The later seedable states carry new prepare hashes, so unchanged
v22 blocks them under the selected-hash execution policy. The result is
recurrent selector availability, not policy-enabled recurrent execute and not
recurrent polarity generation.

The pre-mature boundary remains leaky: one pre-mature row also produced
post-split seedable recurrence.
```

Boundary:

```text
49S is non-promoting and classification-only. It does not promote recurrent
polarity generation, identity, abundance, basin, learning, or collapse.
```

Next:

```text
Choose which recurrence rung to test next:

  policy-enabled recurrent execute
  daughter-local transform quality
  comparator/null recurrence

The direct next experimental rung is probably policy-enabled recurrent execute,
but only after defining exactly which new post-split prepare hashes are allowed
and what would count as a meaningful second-generation transform.
```

## Step 49T - Sequential Prepare-Hash Feasibility Audit

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49t_sequential_prepare_hash_feasibility_audit.py
```

Output:

```text
outputs/p30/step49t-sequential-prepare-hash-feasibility-audit-v1/
```

Purpose:

```text
Audit whether unchanged v22 can use the new post-split seedable prepare hashes
from 49S as second-generation execute targets in the same trajectory.
```

Verdict:

```text
step49t_second_hash_panel_available_but_unchanged_v22_sequence_blocked_non_promoting
```

Observed candidate panel:

```text
candidate hash records:
  21

selected selector candidate hash records:
  17

selected low-delta pair-like candidate hash records:
  14

premature leakage candidate hash records:
  4

source feedback rows with candidates:
  8

load families:
  5

seeds:
  4
```

Implementation boundary:

```text
unchanged v22:
  has one run-level expected prepare hash
  checks expected_hash == current_prepare_hash for execute_split
  has no detected ordered expected-hash sequence interface
  requires prepare hash match for split feedback

consequence:
  setting expected_hash to a post-split hash would block the first parent split
  that creates the post-split state
```

Classes:

```text
single_expected_hash_boundary_confirmed
post_split_second_hash_panel_available
unchanged_v22_cannot_sequence_parent_and_post_split_hash
policy_layer_required_for_recurrent_execute
sequential_execute_boundary_not_recurrent_polarity_generation
```

Interpretation:

```text
49T validates the new post-split hashes as second-generation candidates, but
closes the unchanged-v22 path for sequential execution. The missing object is
not another geometry tweak. It is a minimal policy-gated sequential hash layer
with generation lineage and bounded per-generation execution semantics.
```

Next:

```text
Define Step 49U as a minimal policy-enabled recurrent execute design/probe.
Do not run a single-hash post-split rerun as recurrent execute evidence.
```

## Step 49U - Staged C-Initialized Recurrent Split Chain

Status:

```text
completed_cuda_with_integrated_post_result_classification
```

Runner:

```text
experiments/scripts/p30_run_step49u_staged_c_initialized_recurrent_split_chain.py
```

Output:

```text
outputs/p30/step49u-staged-c-initialized-recurrent-split-chain-v1/
```

Purpose:

```text
Test whether the split-chain can advance through staged C_initialized_replay_only
runs without modifying v22: start generation 2 from generation-1 post-split C
checkpoints, discover fresh generation-local hashes, and only then attempt
matched execute/feedback if mature selector rows appear.
```

Verdict:

```text
step49u_staged_c_chain_prepare_only_or_partial_non_promoting
```

Observed result:

```text
generation-2 prepare runs:
  5 / 5 completed

generation-2 prepare candidates:
  8

candidate sources:
  1

candidate load:
  49U_g2_from_49R_y3185_northcap50

candidate seed:
  2731

candidate role:
  pre_mature_unresolved_control_pool: 8

selector class:
  selector_neck_proximal_compact_or_unresolved: 8

mature non-resolved-neck selector pool:
  0

selected panel:
  1 boundary-control row
  0 mature selector rows

matched execute/feedback rows:
  0

generation-3 prepare rows:
  0
```

Classes:

```text
generation2_post_split_c_prepare_surface_no_selector_pool
generation2_pre_mature_unresolved_control_surface_observed
generation2_selected_hashes_partial_or_no_execute
generation2_split_feedback_geometry_not_observed
generation2_selector_pair_like_transform_not_observed
generation3_prepare_surface_selector_not_observed_or_not_run
staged_c_initialized_chain_not_recurrent_polarity_generation
```

Interpretation:

```text
49U confirms that staged C-only restart is operational, but the final
post-split C checkpoints do not carry the mature selector surface forward under
the current classifier. The only generation-2 prepare surface observed was a
pre-mature compact/unresolved control surface from one source.

This does not close staged C chains in general. It classifies a generation
boundary: final post-split C staging loses the mature selector object that
49S/49T saw as time-local post-split seedable hashes.
```

Boundary:

```text
P30 diagnostic only.
v22 unchanged.
C_initialized_replay_only; no operator/domain/random/identity/latch restore.
No continuous in-run recurrence, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Compare final post-split C staging with candidate-time C staging. Candidate-time
staging should rerun selected generation-1 feedback rows while exporting native
C checkpoints at the 49S/49T second-candidate steps, then start generation-2
prepare from those candidate-time C states.
```

## Step 49V - Candidate-Time C Staging Audit

Status:

```text
completed_cuda_with_integrated_post_result_classification
```

Runner:

```text
experiments/scripts/p30_run_step49v_candidate_time_c_staging_audit.py
```

Output:

```text
outputs/p30/step49v-candidate-time-c-staging-audit-v1/
```

Purpose:

```text
Compare final post-split C staging against candidate-time C staging. Rerun
selected 49R feedback rows, export C at 49T second-candidate steps, then start
generation-2 prepare from those candidate-time C states.
```

Instrumentation correction:

```text
The first pass was unreadable because generation-2 candidates appeared at
steps 1/10/20 and the default field interval started readback too late.

The final recorded run uses:
  generation2_steps = 120
  generation2_field_interval = 1
```

Verdict:

```text
step49v_candidate_time_staging_no_selector_restoration_non_promoting
```

Observed result:

```text
generation-1 candidate-time exports:
  5 / 5 passed

generation-2 prepare rows:
  5 / 5 passed

generation-2 candidate count:
  4

source runs with generation-2 candidates:
  3

mature selector rows:
  0

pre-mature unresolved control rows:
  4

scar-control rows:
  0

unreadable / zero-score rows:
  0

selector classes:
  selector_polarity_present_neck_distant: 3
  selector_neck_proximal_compact_or_unresolved: 1
```

Classes:

```text
candidate_time_c_export_complete
candidate_time_c_prepare_surface_no_selector_restoration
candidate_time_matches_final_no_selector_surface
candidate_time_c_staging_not_second_generation_execute
generation_local_premature_polarity_after_c_restart
lineage_age_boundary_exposed
```

Interpretation:

```text
Candidate-time C staging does not restore the mature non-resolved-neck selector
pool. But it also does not produce an empty surface: it produces immediate
readable generation-2 polarity rows that are classified as pre-mature because
generation-local runtime step has reset.

This exposes a maturity/lineage boundary. C-only staging carries C geometry,
but it does not carry the maturity semantics used by the absolute-step selector
classifier. The mature selector class currently depends on generation-local
prepare_step >= mature_step_threshold. A candidate-time C checkpoint loaded
into a fresh run starts at generation-2 step 0, so inherited mature structure is
classified as early unless the classifier includes lineage age.
```

Boundary:

```text
P30 diagnostic only.
v22 unchanged.
C_initialized_replay_only.
No second-generation execute claim.
No continuous in-run recurrence, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Classify generation-local maturity versus inherited lineage maturity before
adding a sequential policy layer or executing second-generation hashes.
```

## Step 49W - Lineage Maturity Classifier

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49w_lineage_maturity_classifier.py
```

Output:

```text
outputs/p30/step49w-lineage-maturity-classifier-v1/
```

Purpose:

```text
Reclassify the same 49V candidate-time C rows under two maturity clocks:

  generation-local maturity:
    prepare_step in the restarted generation-2 run.

  inherited-lineage maturity:
    source generation-1 candidate step plus generation-2 local step.
```

Verdict:

```text
step49w_inherited_lineage_maturity_reclassifies_partial_selector_pool_non_promoting
```

Result:

```text
candidate rows:
  4

generation-local classifier:
  non_resolved_neck_selector_pool: 0
  pre_mature_unresolved_control_pool: 4

inherited-lineage classifier:
  non_resolved_neck_selector_pool: 2
  pre_mature_unresolved_control_pool: 2

mature source-lineage checkpoints:
  4

mature source-lineage checkpoints with generation-2 candidate rows:
  2 / 4

premature source-lineage checkpoints with generation-2 candidate rows:
  1 / 1

mature source-lineage dropout:
  2 rows
```

Classes:

```text
generation_local_maturity_blocks_selector_restoration
inherited_lineage_maturity_partially_restores_selector_pool
mature_source_lineage_dropout_present
premature_lineage_remains_premature_control_with_candidate_rows
lineage_maturity_classifier_not_execution_or_reproduction
```

Interpretation:

```text
49W shows that 49V's candidate-time C rows are not simply selector-absent.
Under the current generation-local clock, all rows are pre-mature. Under an
inherited-lineage clock, two rows reclassify into the non-resolved-neck selector
pool.

This is a classifier result, not execution evidence. Current v22 has not
executed second-generation hashes under lineage-aware maturity semantics.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
No second-generation execute, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Choose whether the next object is:

  lineage-aware second-generation execute candidate
  or early-polarity transform class after C-only restart

Do not treat lineage-aware reclassification as v22 execution evidence.
```

## Step 49X - Early Polarity C-Restart Classifier

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49x_early_polarity_c_restart_classifier.py
```

Output:

```text
outputs/p30/step49x-early-polarity-c-restart-classifier-v1/
```

Purpose:

```text
Classify the 49V/49W early candidate-time C restart rows as observed
early-polarity objects before deciding whether lineage-aware execution is a
justified next rung.
```

Verdict:

```text
step49x_early_c_restart_polarity_split_into_inherited_selector_like_and_premature_control_classes_non_promoting
```

Result:

```text
candidate rows:
  4

readable early polarity rows:
  4 / 4

generation-local classifier:
  pre_mature_unresolved_control_pool: 4

inherited-lineage classifier:
  non_resolved_neck_selector_pool: 2
  pre_mature_unresolved_control_pool: 2

early C-restart classes:
  inherited_selector_like_early_polarity_seed: 2
  premature_lineage_neck_distant_early_polarity_control: 1
  premature_lineage_compact_early_polarity_control: 1

mature source-lineage dropout:
  2
```

Classes:

```text
early_c_restart_polarity_observed
inherited_selector_like_early_polarity_observed
premature_lineage_early_polarity_control_observed
mature_source_dropout_boundary_retained
early_polarity_is_not_single_class
early_polarity_classifier_not_execution_or_reproduction
```

Interpretation:

```text
49X shows that 49V/49W did not find an empty or failed object. It found early
C-restart polarity. All four candidate rows carry readable polarity after the
candidate-time C restart.

The object splits:

  inherited-selector-like early polarity:
    generation-local pre-mature, but inherited from mature low-delta pair-like
    source lineages and selector-like under inherited age.

  premature-lineage early polarity controls:
    polarity-bearing after restart, but inherited from a pre-mature source and
    still pre-mature under both clocks.

This keeps the observation-first contract: classify what appeared before
deciding whether to execute it.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
No second-generation execute, lineage-aware execution, recurrent polarity
generation, identity, abundance, basin, learning, collapse, or reproduction
claim is promoted.
```

Next:

```text
If continuing toward execution, define 49Y as a bounded lineage-aware
second-generation execute validation over the two inherited-selector-like
early-polarity rows, with premature-lineage early-polarity controls.

If staying within generation-local semantics, keep the rows as an
early-polarity transform class after C-only restart.
```

## Step 49Y - Lineage-Aware Second-Generation Execute Validation

Status:

```text
completed_cuda_lineage_aware_second_generation_execute_validation
```

Runner:

```text
experiments/scripts/p30_run_step49y_lineage_aware_second_generation_execute_validation.py
```

Output:

```text
outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1/
```

Purpose:

```text
Execute the 49X inherited-selector-like early-polarity rows as ordinary v22
expected-hash rows, with matched premature-lineage early-polarity controls, to
test whether the lineage-aware classifier has post-split geometric consequence.
```

Execution contract:

```text
lineage awareness:
  external row selection only

v22 semantics:
  unchanged

selected rows:
  inherited-selector-like early-polarity rows: 2
  premature-lineage early-polarity controls: 2

panels:
  no-feedback execute rows: 4
  split-feedback execute rows: 4

field capture:
  field_interval=10
  field_downsample=1
```

Verdict:

```text
step49y_lineage_aware_execute_geometry_observed_no_pair_like_discrimination_non_promoting
```

Result:

```text
execute reached:
  4 / 4

feedback geometry observed:
  feedback core rows: 4 / 4
  field delta rows: 4 / 4

lineage-aware inherited-selector-like branch:
  rows: 2
  pair-like rows: 0
  low-delta rows: 2
  observed class:
    resolved_single_bipolar_scar: 2

premature-lineage control branch:
  rows: 2
  pair-like rows: 0
  low-delta rows: 2
  observed class:
    unresolved_polarity_scar: 2
```

Classes:

```text
lineage_selected_rows_execute_reached
split_feedback_geometry_observed
inherited_selector_like_execution_no_pair_like_observed
premature_lineage_controls_not_pair_like
lineage_aware_selection_not_discriminative_or_controls_competitive
lineage_aware_execute_validation_not_native_recurrence
```

Interpretation:

```text
49Y shows that the staged C-boundary rows can be executed with their original
prepare hashes and that split feedback produces real PDE geometry. It does not
show recurrent polarity generation.

The inherited-selector-like rows did not reproduce the mature source rows'
pair-like geometry. They became low-delta resolved single-bipolar scars. The
premature-lineage controls became low-delta unresolved polarity scars. This is
a real post-split classification split, but not the desired pair-like
multiplication split.
```

Boundary:

```text
P30 diagnostic only.
CUDA executed.
v22 unchanged.
Lineage awareness is row selection, not native runtime policy.
No native recurrent execution, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Classify the scar-class split before adding policy semantics:

  inherited-selector-like early polarity -> resolved single-bipolar scar
  premature-lineage early polarity -> unresolved polarity scar

Only after that classification should we decide whether to compare against
matched non-staged/native 49R/49N execution or to continue toward a new
lineage-aware policy object.
```

## Step 49Z - Scar-Class Split Classifier

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49z_scar_class_split_classifier.py
```

Output:

```text
outputs/p30/step49z-scar-class-split-classifier-v1/
```

Purpose:

```text
Classify the scar-class split produced by 49Y before adding any new policy or
recurrence layer.
```

Verdict:

```text
step49z_scar_class_split_classified_as_lineage_linked_resolution_not_multiplication_non_promoting
```

Result:

```text
row count:
  4

branch separates scar resolution:
  true

source pair-like rows:
  2

source pair-like rows preserving pair-like geometry after staged execute:
  0

pair-like rows after staged execute:
  0 / 4

lineage-aware inherited-selector-like branch:
  rows: 2
  observed class:
    resolved_single_bipolar_scar: 2
  bipolar transform candidate rows:
    2

premature-lineage control branch:
  rows: 2
  observed class:
    unresolved_polarity_scar: 2
  bipolar transform candidate rows:
    0

delta:
  low-delta shared across all rows
```

Classes:

```text
lineage_linked_scar_resolution_split_observed
source_pairlike_contracts_to_nonpair_scar
pair_multiplication_not_observed
low_delta_shared_not_discriminative
bipolar_resolution_separates_inherited_branch_from_controls
scar_class_split_not_recurrent_polarity_generation
```

Interpretation:

```text
49Z shows that 49Y did produce a real branch-linked distinction, but not the
one needed for recurrent polarity generation.

The inherited-selector-like branch carries mature source structure only far
enough to resolve into one bipolar scar. The source rows were pair-like, but
the staged execute rows were not pair-like. This is pair-like-to-single-bipolar
contraction, not pair multiplication.

The premature controls remain unresolved polarity scars. Low delta is shared
across both branches and is therefore not the discriminator.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
No native recurrent execution, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Classify where the source pair-like relation is lost:

  candidate-time C restart,
  second-generation execute,
  split-feedback geometry readback.

Use matched 49R/49N/49X/49Y artifacts before adding lineage-aware policy
semantics.
```

## Step 49ZA - Pair Relation Loss Boundary Classifier

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49za_pair_relation_loss_boundary_classifier.py
```

Output:

```text
outputs/p30/step49za-pair-relation-loss-boundary-classifier-v1/
```

Purpose:

```text
Locate where the 49Z source pair-like relation is first lost across the matched
49R -> 49X -> 49Y/49Z staged chain.
```

Verdict:

```text
step49za_pair_relation_earliest_observed_loss_at_staged_c_restart_readback_non_promoting
```

Result:

```text
source pair-like rows:
  2

candidate-time C restart pair-readable rows:
  0 / 2

no-feedback execute reached:
  2 / 2

no-feedback endpoint geometry classified:
  0 / 2

split-feedback pair-like recovery:
  0 / 2

split-feedback single-bipolar scar:
  2 / 2
```

Classes:

```text
source_pair_relation_observed
pair_relation_not_readable_at_c_restart
execute_event_reached_geometry_unclassified
split_feedback_does_not_recover_pair_relation
earliest_observed_loss_at_staged_c_restart_readback
checkpoint_local_pair_audit_needed_for_stronger_boundary
```

Interpretation:

```text
49ZA locates the earliest observed loss under current recorded metrics at the
candidate-time C restart/readback boundary. The source rows were pair-like,
but the first readable staged rows after C-only restart carried early polarity
without a pair-readable relation.

This is not a claim that the exported checkpoint contains no pair relation. A
direct checkpoint-local pair audit or a no-feedback endpoint geometry audit is
needed for that stronger boundary.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
No native recurrent execution, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Either:

  run a checkpoint-local/no-feedback endpoint pair audit for a stronger
  mechanistic boundary,

or:

  accept current metric boundary and redesign the staged object around
  preserving or regenerating pair structure after C-only restart.
```

## Step 49ZB - Checkpoint/No-Feedback Pair Audit

Status:

```text
completed_classification_only_no_cuda
```

Runner:

```text
experiments/scripts/p30_run_step49zb_checkpoint_no_feedback_pair_audit.py
```

Output:

```text
outputs/p30/step49zb-checkpoint-no-feedback-pair-audit-v1/
```

Purpose:

```text
Strengthen the 49ZA boundary by checking whether pair proxies exist in the
exported candidate-time C checkpoint and in the matched no-feedback endpoint.
```

Verdict:

```text
step49zb_checkpoint_local_pair_proxy_present_boundary_shifted_after_checkpoint_checkpoint_scalar_proxy_source_specific_but_vector_proxies_control_competitive_non_promoting
```

Result:

```text
source pair rows:
  2

checkpoint scalar C pair proxy:
  source rows: 2 / 2
  controls: 0 / 2

checkpoint grad(C0) pair proxy:
  source rows: 1 / 2
  controls: 2 / 2

no-feedback endpoint raw-J pair proxy:
  source rows: 2 / 2
  controls: 2 / 2

no-feedback endpoint scalar C pair proxy:
  source rows: 1 / 2
  controls: 0 / 2

split-feedback pair recovery:
  source rows: 0 / 2

split-feedback single-bipolar scar:
  source rows: 2 / 2
```

Classes:

```text
checkpoint_local_pair_proxy_present
no_feedback_endpoint_pair_proxy_present
split_feedback_pair_relation_not_recovered
checkpoint_local_pair_proxy_present_boundary_shifted_after_checkpoint
checkpoint_scalar_proxy_source_specific_but_vector_proxies_control_competitive
checkpoint_and_endpoint_proxies_not_source_delta_j_identity
```

Interpretation:

```text
49ZB shifts the stronger boundary after the exported checkpoint. The checkpoint
is not empty of pair-like structure under the scalar C proxy: source rows pass
and controls do not.

But vector pair proxies are broad. grad(C0) and endpoint raw-J proxies are
control-competitive, so they cannot be used as source-specific pair identity.

The split-feedback readback still fails to recover pair-like geometry and
resolves the source-pair rows as single-bipolar scars.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
Checkpoint C proxies are not source delta-J identity.
Vector proxies are control-competitive.
No native recurrent execution, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Choose between:

  C-restart readback audit:
    why checkpoint scalar pair structure becomes early polarity without a
    pair-readable relation at generation-2 restart.

  split-feedback coupling audit:
    why no-feedback endpoint pair proxies become single-bipolar scars under
    feedback readback.
```

## Step 49ZC - Dual Boundary Complementarity Classifier

Status: completed classification-only, no CUDA.

Step 49ZC keeps the two questions left by 49ZB in the same analysis. The
C-restart/readback boundary and the split-feedback boundary are complementary
operator surfaces, not alternatives.

Runner:

```text
experiments/scripts/p30_run_step49zc_dual_boundary_complementarity_classifier.py
```

Output:

```text
outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1/
```

Verdict:

```text
step49zc_complementary_dual_boundary_reinterpretation_observed_checkpoint_scalar_pair_proxy_reinterpreted_at_c_restart_readback_and_no_feedback_pair_proxy_reinterpreted_by_split_feedback_as_single_bipolar_scar_scalar_checkpoint_and_scar_resolution_source_specific_vector_proxies_control_competitive_non_promoting
```

Result:

```text
source pair rows:
  2

C-restart/readback:
  checkpoint scalar C pair proxy source rows: 2 / 2
  checkpoint scalar C pair proxy controls: 0 / 2
  C-restart early-polarity source rows: 2 / 2
  C-restart pair-readable source rows: 0 / 2

split-feedback:
  no-feedback endpoint pair proxy source rows: 2 / 2
  no-feedback endpoint pair proxy controls: 2 / 2
  split-feedback pair recovery source rows: 0 / 2
  split-feedback single-bipolar scar source rows: 2 / 2
  split-feedback single-bipolar scar controls: 0 / 2
```

Classes:

```text
complementary_dual_boundary_reinterpretation_observed
checkpoint_scalar_pair_proxy_reinterpreted_at_c_restart_readback
no_feedback_pair_proxy_reinterpreted_by_split_feedback_as_single_bipolar_scar
scalar_checkpoint_and_scar_resolution_source_specific_vector_proxies_control_competitive
dual_boundary_reinterpretation_not_recurrent_polarity_generation
```

Interpretation:

```text
49ZC says the exported checkpoint is not empty of pair-like scalar structure,
but staged C-restart/readback does not preserve that structure as an operational
pair relation. The source rows become early-polarity readback objects without a
pair-readable relation.

It also says the no-feedback endpoint pair proxies are not enough to define
pair preservation. Broad vector proxies are control-competitive. Under
split-feedback readback, source rows resolve as single-bipolar scars and
controls remain unresolved scars.

Therefore the current object is a dual-boundary reinterpretation: pair-like
proxies matter, but they are reinterpreted at readback and feedback boundaries
instead of becoming pair-preserving or pair-multiplying recurrence.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
Checkpoint C proxies are not source delta-J identity.
Vector proxies are control-competitive.
No native recurrent execution, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Keep readback and feedback coupled in the next design instrument. Pair
preservation requires attention to the C-restart readback channel; meaningful
split consequence requires attention to split-feedback coupling. They should be
treated as paired operator surfaces rather than competing explanations.
```

## Step 49ZD - Paired Operator-Surface Mechanism Audit

Status: completed classification-only, no CUDA.

Step 49ZD audits why the two 49ZC observations are compatible in the actual
v22 implementation.

Runner:

```text
experiments/scripts/p30_run_step49zd_paired_operator_surface_mechanism_audit.py
```

Output:

```text
outputs/p30/step49zd-paired-operator-surface-mechanism-audit-v1/
```

Verdict:

```text
step49zd_operator_surface_mismatch_explains_dual_boundary_reinterpretation_c_initialized_scalar_only_restart_recomputes_operator_state_and_global_hashed_flux_coefficient_feedback_not_scalar_pair_targeted_non_promoting
```

Result:

```text
C-restart channel:
  c_initialized_scalar_only_restart_recomputes_operator_state

split-feedback channel:
  global_hashed_flux_coefficient_feedback_not_scalar_pair_targeted

paired operator surface:
  operator_surface_mismatch_explains_dual_boundary_reinterpretation

C-restart command audit:
  init-mode field rows: 4 / 4
  init-field-key C0 rows: 4 / 4
  init-flux-hints off rows: 4 / 4

feedback hook digest audit:
  unique coefficient-map digests: 1
  unique owner-mask digests: 4
  unique daughter-footprint digests: 4
```

Interpretation:

```text
The staged C-restart channel restores scalar C0 only. v22 then recomputes the
metric/operator path from that scalar field. Therefore a checkpoint can contain
a scalar pair proxy without restoring the source delta-J pair relation.

The split-feedback channel multiplies Jx/Jy by a bounded coefficient map. In
the current implementation this is a global hashed flux-coefficient coupling,
not a scalar-pair-targeted coupling. The shared coefficient-map digest across
rows and varying owner/footprint digests support that boundary.

So 49ZC's dual-boundary result is not contradictory. It is an operator-surface
mismatch: scalar C pair structure survives storage, is re-read as early
polarity, and then receives a feedback coupling that is not aimed at preserving
that scalar pair object.
```

Boundary:

```text
P30 diagnostic only.
Classification-only.
No CUDA.
v22 unchanged.
No native recurrent execution, recurrent polarity generation, identity,
abundance, basin, learning, collapse, or reproduction claim is promoted.
```

Next:

```text
Inside unchanged v22, vary existing feedback/readback knobs and classify scar
sensitivity. This can test robustness of the reinterpretation, but it cannot
make feedback target the scalar pair object. Scalar-pair-preserving feedback is
a new explicit coupling layer, not a current v22 parameter setting.
```

## Step 49ZE / 30H-H6 - First v23 Scalar-Pair Feedback Probe

Status: completed CUDA, non-promoting.

Step 49ZE is the first bounded CUDA probe of the v23
`scalar_pair_feedback_v1` branch. It follows the Step 49ZD implementation
boundary:

```text
49ZD:
  v22 split feedback is not scalar-pair targeted.

49ZE:
  test the new opt-in v23 scalar-pair feedback branch without changing v22.
```

Runner:

```text
experiments/scripts/p30_run_step49ze_scalar_pair_feedback_probe.py
```

Output:

```text
outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1/
```

Verdict:

```text
h6_complete_scalar_pair_probe_non_promoting
```

Panel:

```text
source row:
  49v_g2_prepare_49v_src02_49R_y3180_northcap46_seed2731_cand280_ba5ca695_g2fromstep280::step1::a4854183f1ae
  checkpoint_scalar_pair_proxy = true

control row:
  49v_g2_prepare_49v_src05_49R_y3185_northcap50_seed2731_cand90_97fd7e8c_g2fromstep90::step10::8c3c7c10e375
  checkpoint_scalar_pair_proxy = false

modes:
  no_feedback
  old_masked_flux_feedback
  scalar_pair_feedback
```

Result:

```text
runs:
  6 / 6 passed

checks:
  10 / 10 passed

old masked-flux mode:
  no scalar-pair telemetry emitted
  old feedback path remained runnable in v23

scalar_pair_feedback_v1:
  source row detected target at step 1 and core-coupled
  control row detected target at step 10 and core-coupled
```

Endpoint/consequence classes:

```text
source scalar-pair feedback row:
  resolved_single_bipolar_transform_without_pair_multiplication
  max post-activation delta: 0.002547

control scalar-pair feedback row:
  polarity_bearing_scar
  max post-activation delta: 0.009301

specificity:
  step49ze_scalar_pair_feedback_control_competitive_detection

endpoint:
  scalar_pair_feedback_endpoint_scalar_pair_proxy_present_non_promoting

baseline:
  no_feedback_control_baseline_did_not_execute_split_boundary
```

Interpretation:

```text
49ZE verifies that the v23 scalar_pair_feedback_v1 branch is executable,
emits mode-specific telemetry, detects scalar C pair objects, builds a bounded
local coefficient map, and couples into the PDE substrate.

It does not establish source specificity. The detector selected a
premature-lineage control with no checkpoint-local scalar pair proxy in 49ZC.

It does not establish pair multiplication or recurrent polarity generation.
The source row resolved as a single-bipolar transform without pair
multiplication.
```

Boundary:

```text
P30 diagnostic only.
v22 unchanged.
v23 scalar-pair branch exercised, not reinterpreted as proof of recurrence.
No recurrent polarity generation, reproduction, identity, abundance, basin
objecthood, learning, collapse, or agency claim is promoted.
```

## Step 49ZF - v23 Lineage-Aware Scalar-Pair Search

Status: completed CUDA, non-promoting.

Step 49ZF is not another v23 implementation change. It repeats the existing
Step 49Y search surface with fixed v23:

```text
same four 49Y lineage-aware selected staged C-initialized rows
same candidate-time C checkpoints
same packet ids, prepare hashes, and policies
matched v23 no-feedback rows
matched v23 scalar_pair_feedback_v1 rows
post-run classification of what the search actually produced
```

Runner:

```text
experiments/scripts/p30_run_step49zf_v23_lineage_aware_scalar_pair_search.py
```

Output:

```text
outputs/p30/step49zf-v23-lineage-aware-scalar-pair-search-v1/
```

Verdict:

```text
step49zf_v23_repeat_search_geometry_observed_no_pairlike_discrimination_non_promoting
```

Result:

```text
runs:
  8 / 8 passed

checks:
  9 / 9 passed

no-feedback execute:
  4 / 4 rows reached execute_split

scalar_pair_feedback_v1 runtime detection:
  source rows: 2 / 2 detected and coupled
  control rows: 2 / 2 detected and coupled

endpoint scalar-pair proxy:
  no-feedback source rows: 2 / 2
  no-feedback control rows: 2 / 2
  scalar-feedback source rows: 2 / 2
  scalar-feedback control rows: 2 / 2
```

Delta geometry:

```text
source scalar-pair feedback rows:
  resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2
  local pair-multiplication rows: 0 / 2
  max post-activation field delta: 0.001474

control scalar-pair feedback rows:
  resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2
  local pair-multiplication rows: 0 / 2
  max post-activation field delta: 0.000994
```

Classes:

```text
specificity:
  step49zf_v23_scalar_pair_feedback_control_competitive_detection

consequence:
  step49zf_v23_source_resolved_single_bipolar_transform_no_pair_multiplication

search verdict:
  step49zf_v23_repeat_search_geometry_observed_no_pairlike_discrimination_non_promoting
```

Comparison to v22 49Y:

```text
v22 / 49Y:
  source rows:
    resolved_single_bipolar_scar: 2 / 2
  premature controls:
    unresolved_polarity_scar: 2 / 2

v23 / 49ZF:
  source rows:
    resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2
  premature controls:
    resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2
```

Interpretation:

```text
49ZF shows that repeating the Step 49Y search with fixed v23 scalar-pair
feedback changes the operator/consequence surface, but not into pair
preservation or pair multiplication.

The v23 scalar-pair branch detected and coupled in all four scalar-feedback
rows, including both controls that had no checkpoint-local scalar pair proxy in
49ZC. The result is therefore not source-specific.

Relative to v22 49Y, where controls remained unresolved scars, v23
scalar-pair feedback broadens the resolving effect to controls. The observed
v23 property under this search surface is broad polarity/scar resolution, not
source-specific pair preservation, pair multiplication, or recurrent polarity
generation.
```

Boundary:

```text
P30 diagnostic only.
Fixed v23 was used; simulation-v23-cuda.py was not modified by this step.
simulation-v22-cuda.py remained unchanged.
Staged C-initialized repeat search, not continuous native recurrence.
No recurrent polarity generation, reproduction, identity, abundance, basin
objecthood, learning, collapse, or agency claim is promoted.
```

Next:

```text
Before another CUDA search, classify or constrain the detector/support surfaces
exposed by 49ZE/49ZF. The first detector is too broad. The next step should not
be a sweep; it should explain or change why scalar_pair_feedback_v1 selects the
premature-lineage control.

  full-field live_C high-C component-pair detector
  checkpoint-local scalar pair proxy
  no-feedback endpoint scalar-pair proxy
  source-local / neck-local / packet-local support alternatives

If that classification identifies a source-specific support surface, the next
small v23 CUDA panel should constrain scalar-pair feedback to that support. The
first validation criterion is not pair multiplication; it is that the detector
stops selecting the premature-lineage control while retaining the source row.

If no source-specific support surface appears, classify scalar_pair_feedback_v1
in this regime as a broad polarity-resolution/scar-resolution tool rather than
a pair-preserving or pair-multiplying tool.
```

## Step 49ZG - Scalar-Pair Detector Support Classifier

Status: completed classification-only, non-promoting.

Step 49ZG completes the detector/support-surface classification requested after
49ZF. It does not run CUDA and does not change v22 or v23.

Runner:

```text
experiments/scripts/p30_run_step49zg_scalar_pair_detector_support_classifier.py
```

Output:

```text
outputs/p30/step49zg-scalar-pair-detector-support-classifier-v1/
```

Verdict:

```text
step49zg_checkpoint_local_scalar_pair_proxy_source_specific_but_live_full_field_and_endpoint_scalar_pair_surfaces_control_competitive_constrain_detector_before_next_cuda_non_promoting
```

Result:

```text
evidence rows:
  checkpoint rows from 49ZC: 4
  v23 rows from 49ZE/49ZF: 14
  scalar-feedback rows classified: 6

checkpoint-local scalar C pair proxy:
  source candidates: 2 / 2
  premature controls: 0 / 2
  class: source_specific_candidate

v23 no-feedback endpoint scalar C pair proxy:
  source candidates: 2 / 2
  premature controls: 2 / 2
  class: control_competitive

v23 live full-field scalar_pair_feedback_v1 detector:
  source candidates: 2 / 2
  premature controls: 2 / 2
  class: control_competitive

pair-multiplication-like delta:
  source candidates: 0 / 2
  premature controls: 0 / 2
  class: not_detected_on_either_role
```

Mechanistic observation:

```text
The controls are not empty false positives. They are high-component/crowded
scalar surfaces:

  live detector component count median:
    source: 18
    control: 1156

  endpoint scalar component count median:
    source: 4
    control: 12

  endpoint eligible-pair count median:
    source: 6
    control: 65

The current full-field detector is selecting available polarity/scalar-pair
structure in the live field, not the checkpoint-local source object.
```

Interpretation:

```text
49ZG turns the 49ZF failure mode into a detector-surface classification.

The only existing source-specific support surface is the checkpoint-local
scalar C pair proxy from 49ZC. Endpoint scalar-pair proxies and the live
full-field scalar_pair_feedback_v1 detector are control-competitive.

Therefore the next v23 CUDA step should not ask for pair multiplication yet.
The first gate is source/control specificity:

  retain source detection;
  reject premature-lineage controls;
  then classify the post-split geometry.
```

Next:

```text
If continuing with v23, validate a constrained scalar-pair detector support
surface first.

Candidate constraints:
  checkpoint-local scalar pair support
  packet-local or source-local live_C support
  diagnostic crowding/sparse-component rejection

The first validation criterion is:
  source_detected_control_rejected_before_pair_multiplication

Pair multiplication, recurrent polarity generation, identity, reproduction,
and abundance remain later rungs.
```

## Step 49ZH - Checkpoint-C0 Constrained Detector Validation

Status: completed CUDA, non-promoting.

Step 49ZH validated the first constrained detector surface suggested by 49ZG:
use existing v23 policy controls only, with no v23 code change, and set:

```text
source_surface = checkpoint_C0
anchor_surface = checkpoint_C0
```

Runner:

```text
experiments/scripts/p30_run_step49zh_checkpoint_c0_constrained_detector_validation.py
```

Output:

```text
outputs/p30/step49zh-checkpoint-c0-constrained-detector-validation-v1/
```

Verdict:

```text
step49zh_checkpoint_c0_detector_still_control_competitive_non_promoting
```

Result:

```text
runs:
  8 / 8 passed

checks:
  11 / 11 passed

policy:
  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  simulation-v23-cuda.py unchanged
  simulation-v22-cuda.py unchanged

detector gate:
  source_detected_control_rejected_before_pair_multiplication
  passed: false

source scalar-feedback rows:
  detections: 2 / 2
  fail-closed rows: 0 / 2
  field-delta rows: 2 / 2
  pair-delta rows: 0 / 2
  geometry: resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2

premature-control scalar-feedback rows:
  detections: 2 / 2
  fail-closed rows: 0 / 2
  field-delta rows: 2 / 2
  pair-delta rows: 0 / 2
  geometry: resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2
```

Detector metrics:

```text
source checkpoint_C0 detector:
  a485: component_count 19, eligible 5, separation 144.926, balance 0.494
  3828: component_count 49, eligible 5, separation 142.400, balance 0.921

control checkpoint_C0 detector:
  8c3: component_count 1123, eligible 16, separation 132.134, balance 0.903
  743: component_count 1123, eligible 16, separation 132.134, balance 0.903
```

Interpretation:

```text
49ZH shows that checkpoint_C0 as a surface constraint is not enough.

This is important because 49ZG classified the checkpoint-local scalar C pair
proxy from 49ZC as source-specific. 49ZH shows that the v23 runtime detector
is not the same object as that proxy. The v23 detector is still a full-field
high-C component-pair predicate. On the control checkpoint_C0 surface, that
predicate finds a crowded scalar component ecology and selects an eligible
pair.

The missing object is now sharper:

  not just which scalar surface is used,
  but which detector predicate/support ROI is allowed to define the pair.
```

Next:

```text
Do not run a broad CUDA sweep.

The next step should classify/constrain the detector predicate itself:
  49ZC checkpoint-local scalar proxy
  v23 full-field high-C component-pair detector
  possible source-local / packet-local / neck-local ROI detector
  possible crowding rejection

First gate remains:
  source_detected_control_rejected_before_pair_multiplication

Pair multiplication stays a later geometry rung.
```

## Step 49ZI - Detector Predicate / Support ROI Classifier

Status: completed classification-only, non-promoting.

Step 49ZI follows from 49ZH and does not run CUDA. It classifies detector
predicate and support-ROI candidates over the existing 49ZH `checkpoint_C0`
fields.

Runner:

```text
experiments/scripts/p30_run_step49zi_detector_predicate_roi_classifier.py
```

Output:

```text
outputs/p30/step49zi-detector-predicate-roi-classifier-v1/
```

Verdict:

```text
step49zi_detector_predicate_classifier_finds_min_component_pixels_policy_candidate_current_full_field_detector_control_competitive_non_promoting
```

Current detector:

```text
current checkpoint_C0 full-field detector:
  source detections: 2 / 2
  control detections: 2 / 2
  class: control_competitive
```

Offline predicate replay:

```text
existing policy candidates found:
  4

selected next validation candidate:
  existing_knob_min_component_pixels_512

policy:
  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  threshold_quantile = 0.985
  min_component_pixels = 512
  min_centroid_separation_px = 4.0
  max_centroid_separation_px = 180.0
  max_components_considered = 16

offline classification:
  source detections: 2 / 2
  control detections: 0 / 2
  class: source_specific_candidate
```

Observed detector-metric gap:

```text
component_count:
  source max: 49
  control min: 1123

eligible_component_count under current policy:
  source max: 5
  control min: 16

largest high-C component pixels:
  source min: 1220
  control max: 553

second-largest high-C component pixels:
  source min: 948
  control max: 510

This explains why min_component_pixels=512 is a plausible policy-only
candidate: it keeps at least two source components while leaving controls with
fewer than two eligible components.
```

Negative predicate findings:

```text
max_components_considered alone:
  remains control-competitive for tested values 2..16

min_centroid_separation alone:
  remains control-competitive or loses source rows

surface switch alone:
  already failed in 49ZH
```

Interpretation:

```text
49ZI turns the 49ZH boundary into a concrete next candidate. The issue is not
only full-field versus checkpoint_C0. It is the detector predicate over the
checkpoint_C0 field.

The source rows express fewer, larger coherent high-C components. The premature
controls express many crowded smaller components. A stricter
min_component_pixels predicate is therefore a candidate support filter.

This is not promoted. It is an offline, small-N, post-49ZH classifier result.
It must be validated by a bounded v23 CUDA panel before geometry consequences
are interpreted.
```

Next:

```text
Run a small v23 policy-only validation:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512

Gate:
  source_detected_control_rejected_before_pair_multiplication

Only if that gate passes should the post-split geometry be classified.
```

## Step 49ZJ - Min-Component-Pixels Detector Validation

Status: completed v23 CUDA policy-only validation, non-promoting.

Step 49ZJ validates the Step 49ZI detector-predicate candidate in v23. It
does not modify v22 or v23. The only change from 49ZH is the policy-level
scalar-pair detector predicate:

```text
source_surface = checkpoint_C0
anchor_surface = checkpoint_C0
threshold_quantile = 0.985
min_component_pixels = 512
min_centroid_separation_px = 4.0
max_centroid_separation_px = 180.0
max_components_considered = 16
```

Runner:

```text
experiments/scripts/p30_run_step49zj_min_component_pixels_validation.py
```

Output:

```text
outputs/p30/step49zj-min-component-pixels-validation-v1/
```

Verdict:

```text
step49zj_min_component_pixels_detector_gate_passed_geometry_classified_non_promoting
```

Runs/checks:

```text
CUDA rows: 8 / 8 passed
checks: 13 / 13 passed
```

Detector gate:

```text
gate:
  source_detected_control_rejected_before_pair_multiplication

result:
  passed = true

source scalar-pair feedback rows:
  detected: 2 / 2
  fail-closed: 0 / 2

premature-control scalar-pair feedback rows:
  detected: 0 / 2
  fail-closed: 2 / 2
```

Geometry consequence:

```text
source scalar-pair feedback rows:
  field-delta rows: 2 / 2
  delta geometry:
    resolved_single_bipolar_transform_without_pair_multiplication: 2
  pair-delta rows: 0 / 2
  max_abs_delta_post_activation_all_keys: 0.0014735847944393754

premature-control scalar-pair feedback rows:
  field-delta rows: 0 / 2
  runtime class:
    step49zj_scalar_pair_feedback_no_target_detected_fail_closed: 2
```

Important nuance:

```text
Endpoint scalar-pair proxies remain present in both source and control rows.
That does not contradict the detector gate. The gate is about the runtime
checkpoint_C0 detector under the min_component_pixels=512 predicate. Under
that predicate the controls fail closed before pair multiplication.
```

Interpretation:

```text
49ZJ advances the detector rung.

The 49ZI offline predicate candidate survives CUDA validation on the selected
small panel: the detector can be made source-specific using an existing v23
policy knob, with no runtime code change.

49ZJ does not advance the multiplication rung. The source rows couple and
change geometry, but the observed consequence is a resolved single-bipolar
transform without pair multiplication.

So the new object is not "reproduction achieved." It is:

  source-specific scalar-pair feedback consequence

The consequence needs its own classification before the next intervention is
chosen.
```

Next:

```text
Step 49ZK should be classification-only over the 49ZJ field/delta artifacts.

Question:
  What kind of geometry does source-specific scalar-pair feedback actually
  produce?

Classify:
  delta location relative to the detected pair
  whether one pole dominates
  whether the neck is strengthened or suppressed
  whether the pair axis is preserved, collapsed, or reweighted
  why the consequence is single-bipolar rather than pair-multiplying

Do not start with another broad CUDA search.
```

## Step 49ZK - Post-Gate Geometry Consequence Classifier

Status: completed classification-only, non-promoting.

Step 49ZK classifies the geometry consequence of the Step 49ZJ
source-specific detector gate. It runs no CUDA and changes neither v22 nor
v23.

Runner:

```text
experiments/scripts/p30_run_step49zk_post_gate_geometry_consequence_classifier.py
```

Output:

```text
outputs/p30/step49zk-post-gate-geometry-consequence-classifier-v1/
```

Verdict:

```text
step49zk_source_specific_axis_reweighting_classified_without_pair_multiplication_non_promoting
```

Checks:

```text
11 / 11 passed
```

Overall class:

```text
source_specific_heterogeneous_pair_axis_reweighting_without_multiplication
```

Aggregate:

```text
source rows:
  pair-axis reweighting: 2 / 2
  pole-anchored axis reweighting: 1 / 2
  neck-proximal axis reweighting: 1 / 2
  local pair multiplication: 0 / 2

premature-control rows:
  fail-closed with no induced field delta: 2 / 2

median detected scalar-pair separation:
  143.6627947907594 px

median carrier-pair / split-daughter separation ratio:
  71.83139739534377

max peak J-delta magnitude:
  0.0024972812016571186
```

Row-level classification:

```text
49zj src02 / northcap46:
  source_pole_anchored_axis_reweighting_without_multiplication
  detected scalar-pair separation: 144.92580461360745 px
  peak delta step: 10
  normalized pair-axis position: -0.7953722529980076
  perpendicular pair-axis fraction: 0.023030345907151393
  carrier/daughter ratio: 72.46290230676748

49zj src04 / northcap50:
  source_neck_proximal_axis_reweighting_without_multiplication
  detected scalar-pair separation: 142.39978496791136 px
  peak delta step: 10
  normalized pair-axis position: 0.18159810055757025
  perpendicular pair-axis fraction: 0.02122206543211856
  carrier/daughter ratio: 71.19989248392008
```

Interpretation:

```text
49ZK shows that 49ZJ did not merely "fail multiplication." It expressed a
different property:

  source-specific pair-axis reweighting

The effect is source-specific because controls fail closed under the runtime
detector. It is not pair multiplication because the local-pair multiplication
classifier remains negative in both source rows.

The source consequence is heterogeneous within the same higher class:
one row reweights near a detected pole, while the other reweights near the
pair neck. In both cases the delta remains aligned with the carrier-scale
detected pair axis.

The large carrier-pair / daughter-separation ratio is important. The detector
selects a carrier-scale scalar pair around 142-145 px apart, while the split
daughter separation is only 2 px. The current feedback therefore acts more
like carrier-axis reweighting/scarring than like a daughter-pair generator.
```

Next:

```text
Step 49ZL should be an intervention-design choice, not a blind search.

Two coherent directions:

  1. target the neck-to-two-pole transform explicitly
  2. alter the coefficient map so source-specific feedback creates two local
     pair centers instead of a single carrier-axis reweighting

Keep 49ZK's distinction alive:
  detector specificity is solved for this small selected panel;
  multiplication geometry is not solved.
```

## Step 49ZL - Neck-To-Two-Pole Intervention Design

Status: completed design/feasibility classification, non-promoting.

Step 49ZL binds two layers that should be done together but kept analytically
separate.

They are not competitive. They are different levels:

```text
target the neck-to-two-pole transform explicitly
```

is the declared property/class:

```text
desired observed class:
  split-local neck transforms into two local pair centers / two-pole geometry
```

while:

```text
alter the coefficient map so feedback creates two local pair centers
```

is the mechanism/intervention candidate:

```text
implementation lever:
  change feedback footprint from carrier-axis reweighting
  to split-local two-center coupling
```

Runner:

```text
experiments/scripts/p30_run_step49zl_neck_to_two_pole_intervention_design.py
```

Output:

```text
outputs/p30/step49zl-neck-to-two-pole-intervention-design-v1/
```

Verdict:

```text
step49zl_neck_to_two_pole_design_requires_new_v23_opt_in_map_non_promoting
```

Checks:

```text
13 / 13 passed
```

Declared property layer:

```text
property_id:
  neck_to_two_pole_transform

definition:
  After a source-specific split-feedback detector gate, the split-local neck
  should transform into two local pair centers / two-pole geometry.
```

Candidate mechanism layer:

```text
mechanism_id:
  split_local_two_center_feedback_map

inherits from 49ZJ:
  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  threshold_quantile = 0.985
  min_component_pixels = 512
  max_components_considered = 16
  detector_gate = source_detected_control_rejected_before_pair_multiplication

must change from 49ZJ:
  current_target_action = pair_local_flux_coefficient_map
  current_map_class = carrier_scale_pair_local_flux_coefficient_map
  new_target_action_candidate = split_local_two_center_flux_coefficient_map
  new_map_class = split_local_two_center_feedback_map
```

Feasibility boundary:

```text
policy_only_supported_now:
  false

v23_runtime_extension_required:
  true

reason:
  Current v23 accepts scalar_pair_feedback_v1, but H4 restricts target_action
  to pair_local_flux_coefficient_map and no split_local_two_center target is
  present. A neck-to-two-pole mechanism therefore needs a new backward-
  compatible opt-in coefficient-map option before CUDA validation.
```

Interpretation:

```text
49ZL stops treating "more scalar-pair feedback" as the target.

The target is now declared as a geometry property:
  neck_to_two_pole_transform

The implementation candidate is now declared as a mechanism:
  split_local_two_center_feedback_map

The current detector gate should be preserved from 49ZJ. The thing that must
change is the feedback footprint: from carrier-axis reweighting to split-local
two-center coupling.

This cannot be validated with policy-only v23 as it exists today. Current v23
only accepts target_action=pair_local_flux_coefficient_map in scalar_pair mode.
```

Next:

```text
Define 49ZM as a backward-compatible v23 opt-in implementation of:

  split_local_two_center_feedback_map

Then run the same 49ZJ selected source/control panel with gates:

  1. controls fail closed
  2. source rows detect
  3. source geometry expresses split-local two-center structure
     rather than carrier-axis reweighting

Claim ceiling remains P30 intervention consequence only.
```

## Step 49ZM / 30H-H7 - V23 Split-Local Two-Center Map Implementation

Step 49ZM/H7 implements the 49ZL mechanism boundary in v23 only. This is not a
new simulator generation and it does not modify v22. It makes the proposed
neck-to-two-pole mechanism runnable as an explicit opt-in policy target, while
leaving the existing scalar-pair map as the default.

Runner:

```text
experiments/scripts/p30_run_30h_h7_v23_two_center_extension_audit.py
```

Output:

```text
outputs/p30/30h-h7-v23-two-center-extension-audit-v1/
```

Verdict:

```text
h7_v23_split_local_two_center_extension_static_checks_passed
```

Implementation:

```text
simulations/active/simulation-v23-cuda.py now accepts:

  target_action = split_local_two_center_flux_coefficient_map

inside scalar_pair_feedback_v1.

Default remains:

  target_action = pair_local_flux_coefficient_map
```

Checks:

```text
12 / 12 static checks passed

py_compile simulation-v23-cuda.py passed
v22 does not define the new target action
v23 default remains pair_local_flux_coefficient_map
base v23 scalar-pair policy remains pair_local_flux_coefficient_map
new two-center keys are accepted only as policy fields for v23 scalar-pair mode
split-local path fails closed if action primary daughter targets are invalid
split-local coefficient-map digest includes the new geometry-defining inputs
```

Boundary:

```text
49ZM/H7 is implementation availability only.
No CUDA geometry validation has run for the new target action yet.
No pair multiplication, recurrent polarity generation, identity, reproduction,
abundance, basin objecthood, learning, or collapse claim is promoted.
```

Next:

```text
Run a 49ZN CUDA validation on the same selected 49ZJ/49ZK source/control panel:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512
  target_action = split_local_two_center_flux_coefficient_map

Gates:
  controls fail closed
  source rows detect
  source rows show split-local two-center geometry rather than carrier-axis
  reweighting alone
```

## Step 49ZN - Split-Local Two-Center Feedback Validation

Step 49ZN ran the v23 opt-in map added by 30H/H7 on the same selected 49ZJ/49ZK
source/control panel. It preserved the detector gate and changed only the
feedback target action.

Runner:

```text
experiments/scripts/p30_run_step49zn_split_local_two_center_feedback_validation.py
```

Output:

```text
outputs/p30/step49zn-split-local-two-center-feedback-validation-v1/
```

Verdict:

```text
step49zn_split_local_two_center_map_bounded_bipolar_difference_non_promoting
```

Policy surface:

```text
source_surface = checkpoint_C0
anchor_surface = checkpoint_C0
min_component_pixels = 512
target_action = split_local_two_center_flux_coefficient_map
two_center_sigma_px = 3.0
two_center_half_separation_px = 8.0
```

Result:

```text
runs:
  8 / 8 passed

checks:
  14 / 14 passed

detector gate:
  passed
  source detections = 2 / 2
  control detections = 0 / 2
  control fail-closed rows = 2 / 2

map gate:
  passed
  source split-local two-center map rows = 2 / 2
  control split-local two-center map rows = 0 / 2

geometry:
  source field-delta rows = 2 / 2
  source local-pair delta rows = 0 / 2
  source resolved-single-bipolar rows = 2 / 2
```

Observed class:

```text
source_specific_split_local_two_center_map_bounded_bipolar_difference_without_two_center_resolution
```

Interpretation:

```text
49ZN is real progress on the implementation ladder:

  detector gate preserved
  new map target scheduled
  controls fail closed
  bounded PDE difference observed

But it is not progress to pair multiplication. The split-local two-center
coefficient footprint still resolves as a single-bipolar difference. This
means two local multiplicative attenuation centers are not enough to produce
two resolved local poles in this regime.
```

Next:

```text
49ZN already ran the classification step as part of the CUDA runner:

  observed class =
    source_specific_split_local_two_center_map_bounded_bipolar_difference_without_two_center_resolution

The next step should use this classification to define a mechanism-axis
refinement, and that next runner should again include post-result
classification rather than deferring it.

Candidate missing axes:
  signed/differential coupling versus multiplicative attenuation
  map spacing/sigma relative to split-local scale
  local pre-existing phase/polarity seed near the split
  scalar-pair-axis orientation versus local split phase
```

### Step 49ZO - Comparative Mechanism-Axis Refinement

Step 49ZO followed the 49ZN observed class without narrowing prematurely to one
axis. It added the missing v23-only opt-in machinery needed for a bounded
comparison:

```text
new target_action:
  split_local_differential_two_center_flux_coefficient_map

new two_center_axis_source values:
  split_primary_axis
  split_primary_axis_perpendicular

unchanged default:
  pair_local_flux_coefficient_map

v22:
  unchanged
```

Runner:

```text
experiments/scripts/p30_run_step49zo_mechanism_axis_refinement.py
```

Output:

```text
outputs/p30/step49zo-mechanism-axis-refinement-v1/
```

Verdict:

```text
step49zo_comparative_axis_panel_no_two_center_resolution_non_promoting
```

Result:

```text
runs:
  20 / 20 passed

checks:
  18 / 18 passed

overall class:
  comparative_axis_panel_preserves_bounded_bipolar_difference_without_two_center_resolution
```

Axes compared:

```text
baseline_49zn:
  symmetric split-local two-center attenuation, scalar-pair axis

spacing_sigma:
  compact/sharp and wide/sharp split-local two-center maps

coupling_mode:
  signed differential two-center coefficient map

orientation_phase:
  split-primary axis and split-primary perpendicular axis

pre_existing_seed:
  inherited selector-like source rows versus premature-lineage controls
```

Observed geometry:

```text
classified variants:
  6

local-pair delta variants:
  0 / 6

bounded single-bipolar variants:
  6 / 6
```

Pre-existing seed axis:

```text
lineage_aware_inherited_selector_like_candidate:
  rows = 12
  detected rows = 12
  map rows = 12
  field-delta rows = 12
  local-pair rows = 0
  bipolar rows = 9

premature_lineage_early_polarity_control:
  rows = 12
  detected rows = 0
  map rows = 0
  local-pair rows = 0
```

Interpretation:

```text
The 49ZN class is robust across the tested axes. Changing spacing/sigma,
signed differential coefficient mode, and split-primary orientation changes the
mechanism surface, but none of these tested variants creates local two-center
or local-pair geometry. The source rows still express a source-specific
bounded single-bipolar difference.

The pre-existing seed axis remains discriminative for detection and scheduling:
source rows receive the map, premature controls do not. But that discriminative
seed surface is still not sufficient for pair multiplication.
```

Boundary:

```text
49ZO is a P30 diagnostic mechanism-axis comparison. It promotes no recurrent
polarity generation, reproduction, identity, abundance, basin objecthood,
learning, collapse, or agency claim.
```

### Step 49ZP / 30H H9 - Local C/Polarity Probe Validation

Status: completed; non-promoting probe-only substrate-expressivity result.

Step 49ZP is the first CUDA validation of the H8 probe-only local C/polarity
coupling machinery. It remains part of the Step 49 lineage because it follows
directly from the 49ZN/49ZO observed class:

```text
source-specific split-local J coefficient feedback
-> bounded single-bipolar difference
-> no local two-center resolution under tested J coefficient axes
```

The new step changes the coupling surface, not the claim ceiling:

```text
from:
  Jx/Jy coefficient scaling

to:
  bounded local C/polarity probe delta
```

Required gates:

```text
H9 implementation validation:
  local_c_polarity_probe_v1 accepted by v23 policy
  p30_probe_only_intervention authority emitted
  non_admissible_for_native_rc_claims emitted
  native_rc_evidence = false emitted
  support digest emitted
  bounded delta emitted
  probe applies only after execute_split

P30 observation classification:
  compare against reused no-feedback rows
  retain 49ZN J coefficient comparator in the summary
  classify post-probe geometry inside the runner
  mark any control-competitive probe response explicitly
```

Claim boundary:

```text
probe_only
substrate_expressivity_probe_only
not native RC evidence
not recurrent polarity generation
not identity
not reproduction
not abundance
not basin objecthood
not learning
not collapse
not agency
```

Runner:

```text
experiments/scripts/p30_run_step49zp_local_c_polarity_probe_validation.py
```

Output:

```text
outputs/p30/step49zp-local-c-polarity-probe-validation-v1/
```

Verdict:

```text
step49zp_probe_only_local_pair_candidate_observed_non_promoting
```

Result:

```text
runs:
  4 / 4 passed

checks:
  16 / 16 passed

observed geometry class:
  probe_only_local_pair_like_transform_candidate_control_competitive

probe runtime validation:
  passed
```

Row-class summary:

```text
source rows:
  probe applied = 2 / 2
  local-pair delta rows = 2 / 2
  single-bipolar rows = 0 / 2

premature-control rows:
  probe applied = 1 / 2
  local-pair delta rows = 0 / 2
  single-bipolar rows = 2 / 2
```

Interpretation:

```text
49ZP validates that the H8 local C/polarity probe is runnable and correctly
labeled as non-native probe machinery. It also shows that direct local
C/polarity coupling can expose local-pair-like post-split geometry on the
selected source rows, unlike the tested J-coefficient surfaces.

The result is not promotable. It is explicitly probe-only and
control-competitive. The next object is mechanism readback and probe
withdrawal/naturalization, not a native RC claim.
```

### Step 49ZQ - Probe Mechanism Readback Classifier

Status: completed; non-promoting classification-only.

Runner:

```text
experiments/scripts/p30_run_step49zq_probe_mechanism_readback_classifier.py
```

Output:

```text
outputs/p30/step49zq-probe-mechanism-readback-classifier-v1/
```

Checks:

```text
12 / 12 passed
```

Verdict:

```text
step49zq_source_state_susceptibility_classifier_supports_withdrawal_ladder
```

Mechanism class:

```text
probe_exposes_checkpoint_pair_susceptibility_with_control_scar_response
```

Result:

```text
source local-pair rows:
  2 / 2

control local-pair rows:
  0 / 2

applied control local-pair rows:
  0 / 1

source checkpoint-proxy rows:
  2 / 2

controls single-bipolar rows:
  2 / 2
```

Interpretation:

```text
49ZQ classifies the 49ZP result as source-state susceptibility rather than
mere support-template application. One control received probe support and
still resolved as single-bipolar scar, so support placement alone is
insufficient.
```

### Step 49ZR - Probe Withdrawal Ladder

Status: completed; non-promoting probe-only amplitude-withdrawal test.

Runner:

```text
experiments/scripts/p30_run_step49zr_probe_withdrawal_ladder.py
```

Output:

```text
outputs/p30/step49zr-probe-withdrawal-ladder-v1/
```

CUDA:

```text
16 / 16 rows passed
```

Checks:

```text
12 / 12 passed
```

Verdict:

```text
step49zr_source_pair_class_amplitude_threshold_observed_non_promoting
```

Overall class:

```text
source_pair_class_has_probe_amplitude_threshold
```

Variant result:

```text
delta_005_full_support:
  source pair = 2 / 2
  control pair = 0 / 2
  survives

delta_0025_full_support:
  source pair = 0 / 2
  control pair = 0 / 2
  collapses

delta_001_full_support:
  source pair = 0 / 2
  control pair = 0 / 2
  collapses

delta_0005_full_support:
  source pair = 0 / 2
  control pair = 0 / 2
  collapses
```

Interpretation:

```text
The local-pair-like response survives one amplitude withdrawal from
max_delta_C = 0.01 to 0.005, then collapses by 0.0025. This is an
amplitude-threshold class, not naturalization.
```

Next:

```text
Bracket the amplitude threshold between 0.005 and 0.0025, then test support
withdrawal at the weakest surviving amplitude. Do not promote native RC
claims.
```

### Step 49ZS - Amplitude Threshold Ablation

Status: completed; non-promoting probe-only threshold ablation.

Reasoning:

```text
The weakest surviving value is the closest observed point to removing probe
authority while keeping the source local-pair-like class alive.

Before support withdrawal, bracket the amplitude threshold:
  0.005 survives in 49ZR
  0.0025 collapses in 49ZR
```

Runner:

```text
experiments/scripts/p30_run_step49zs_amplitude_threshold_ablation.py
```

Output:

```text
outputs/p30/step49zs-amplitude-threshold-ablation-v1/
```

CUDA:

```text
16 / 16 rows passed
```

Checks:

```text
13 / 13 passed
```

Verdict:

```text
step49zs_source_pair_class_amplitude_threshold_observed_non_promoting
```

Overall class:

```text
source_pair_class_has_probe_amplitude_threshold
```

Variant result:

```text
delta_0045_full_support:
  source pair = 2 / 2
  control pair = 0 / 2
  full survival

delta_0040_full_support:
  source pair = 2 / 2
  control pair = 0 / 2
  full survival

delta_0035_full_support:
  source pair = 1 / 2
  control pair = 0 / 2
  partial survival

delta_0030_full_support:
  source pair = 1 / 2
  control pair = 0 / 2
  partial survival
```

Interpretation:

```text
The full source-panel survival threshold is now localized to 0.0040. The
partial-survival tail at 0.0035 and 0.0030 shows source fragility rather than
complete collapse.
```

Next:

```text
Use max_delta_C = 0.0040 as the support-withdrawal pivot. Keep 0.0035 as an
optional fragile-source comparator. Do not promote native RC claims.
```

### Step 49ZT - Support Withdrawal at Threshold Amplitude

Status: completed; non-promoting probe-only support-withdrawal test.

Reasoning:

```text
Use the 49ZS weakest full-survival amplitude:
  max_delta_C = 0.0040

Withdraw spatial support only:
  support_radius_px
  sigma_px
```

Runner:

```text
experiments/scripts/p30_run_step49zt_support_withdrawal_at_threshold.py
```

Output:

```text
outputs/p30/step49zt-support-withdrawal-at-threshold-v1/
```

CUDA:

```text
16 / 16 rows passed
```

Checks:

```text
14 / 14 passed
```

Verdict:

```text
step49zt_source_pair_class_support_threshold_observed_non_promoting
```

Overall class:

```text
source_pair_class_has_support_threshold
```

Variant result:

```text
support_r8_sigma2p4:
  source pair = 2 / 2
  control pair = 0 / 2
  survives

support_r6_sigma1p8:
  source pair = 0 / 2
  control pair = 0 / 2
  collapses

support_r4_sigma1p2:
  source pair = 0 / 2
  control pair = 0 / 2
  collapses

support_r3_sigma0p9:
  source pair = 0 / 2
  control pair = 0 / 2
  collapses
```

Interpretation:

```text
The local-pair-like class survives mild support withdrawal but collapses by
support_radius_px = 6.0 / sigma_px = 1.8. This is a support-threshold class,
not support-independent naturalization.
```

Next:

```text
Bracket support between radius 8 and radius 6, or use radius 8 / sigma 2.4 as
the trace-probe pivot. Do not promote native RC claims.
```

### Step 49ZU - Trace Probe at Radius 8

Status: completed; non-promoting probe-only trace-amplitude test.

Reasoning:

```text
Use the weakest surviving 49ZT support footprint:
  support_radius_px = 8.0
  sigma_px = 2.4

Then weaken only max_delta_C below the 49ZS/49ZT 0.0040 anchor.
```

Runner:

```text
experiments/scripts/p30_run_step49zu_trace_probe_at_radius8.py
```

Output:

```text
outputs/p30/step49zu-trace-probe-at-radius8-v1/
```

CUDA:

```text
16 / 16 rows passed
```

Checks:

```text
16 / 16 passed
```

Verdict:

```text
step49zu_source_pair_class_survives_trace_probe_non_promoting
```

Overall class:

```text
source_pair_class_survives_all_tested_trace_probe
```

Variant result:

```text
trace_delta_00375_r8:
  source pair = 2 / 2
  control pair = 0 / 2
  survives

trace_delta_0035_r8:
  source pair = 2 / 2
  control pair = 0 / 2
  survives

trace_delta_00325_r8:
  source pair = 2 / 2
  control pair = 0 / 2
  survives

trace_delta_0030_r8:
  source pair = 2 / 2
  control pair = 0 / 2
  survives
```

Interpretation:

```text
The probe class survives all tested lower trace amplitudes at the radius-8
support footprint. This shows the earlier 0.0040 amplitude threshold was
support-conditioned, not a universal scalar threshold. Amplitude and support
must be treated as coupled axes.
```

Next:

```text
Superseded by Step 49ZV closure. Use max_delta_C = 0.0030 at radius 8 /
sigma 2.4 as evidence for support-coupled trace-probe survivability, not as a
requirement for another numeric pivot.
```

### Step 49ZV - Probe Ladder Closure and Evidence Sufficiency Classifier

Status: completed; non-promoting classification-only closure.

Reasoning:

```text
49ZP-ZU already establish the current probe-exposed property class.
Further numeric amplitude/support pivots would calibrate the edge, not change
the classification.
```

Runner:

```text
experiments/scripts/p30_run_step49zv_probe_ladder_closure_evidence_sufficiency_classifier.py
```

Output:

```text
outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1/
```

Checks:

```text
14 / 14 passed
```

Verdict:

```text
step49zv_probe_ladder_sufficient_for_current_p30_property_non_promoting
```

Overall class:

```text
support_coupled_source_susceptibility_trace_probe_survivability
```

Evidence sufficiency:

```text
sufficient_for_probe_exposed_property_closure
```

Closure decision:

```text
close_49zp_to_49zu_numeric_probe_pivot_ladder
```

Interpretation:

```text
The 49ZP-ZU sequence is sufficient for a probe-exposed property class:
support-coupled source susceptibility with trace-probe survivability. It is not
sufficient for native recurrent polarity generation, no-probe naturalization,
reproduction, identity, abundance, basin objecthood, learning, collapse, or
agency.
```

Next:

```text
Stop numeric pivoting on this probe ladder. The next step, if any, should be a
qualitative higher-rung branch: detector-only expression, one-shot probe, or
natural geometry/regime design without explicit local C/polarity probe support.
```

### Step 49ZW - Natural Geometry/Regime Design Without Probe Support

Status: completed; non-promoting design-only branch definition.

Reasoning:

```text
The next understanding-bearing step is not more probe calibration. It is to
design a no-explicit-probe regime that may naturally cultivate the susceptibility
class exposed by 49ZP-ZU.
```

Runner:

```text
experiments/scripts/p30_run_step49zw_natural_geometry_regime_design_without_probe_support.py
```

Output:

```text
outputs/p30/step49zw-natural-geometry-regime-design-without-probe-support-v1/
```

Checks:

```text
8 / 8 passed
```

Verdict:

```text
step49zw_natural_geometry_regime_design_branch_defined_non_promoting
```

Branch decision:

```text
start_natural_geometry_regime_design_branch
```

No-probe ladder:

```text
N0 no_probe_precondition_absent
N1 no_probe_precondition_present
N2 no_probe_post_split_difference
N3 no_probe_pair_like_expression
N4 no_probe_null_competitive_specificity
N5 no_probe_seed_or_regime_reproducibility
N6 natural_recurrent_polarity_candidate
```

First CUDA candidate:

```text
49ZX - No-Probe Natural Susceptibility Geometry Pilot
```

Boundary:

```text
Do not use local_c_polarity_probe_v1, post-split explicit C delta, or
probe-only telemetry as naturalization evidence. Authored pre-split geometry
and ordinary PDE evolution are allowed.
```

### Step 49ZX - No-Probe Natural Susceptibility Geometry Pilot

Status: completed; non-promoting no-probe CUDA pilot.

Runner:

```text
experiments/scripts/p30_run_step49zx_no_probe_natural_susceptibility_geometry_pilot.py
```

Output:

```text
outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1/
```

Checks:

```text
11 / 11 passed
```

Verdict:

```text
step49zx_no_probe_precondition_without_post_split_difference_non_promoting
```

Overall class:

```text
no_probe_precondition_present_event_telemetry_without_post_split_difference
```

Highest no-probe rung:

```text
N1
```

Observed counts:

```text
prepare rows: 10 / 10
execute rows: 4 / 4
prepare selector precondition rows: 13
prepare endpoint scalar-pair rows: 10 / 10
execute reached rows: 4 / 4
field-delta comparison available rows: 4 / 4
no-probe post-split field-delta rows: 0 / 4
execute endpoint scalar-pair rows: 4 / 4
```

Interpretation:

```text
49ZX reaches the no-probe precondition rung. Mature selector candidates exist
without explicit probe support, and no-feedback execute_split events are
reachable.

The run does not reach the post-split geometry rung. All four matched
prepare/execute C-field comparisons have max_abs_delta_C = 0.0, l1_delta_C =
0.0, and rms_delta_C = 0.0. Therefore the execute event is telemetry unless a
coupling layer acts on the PDE substrate.

Endpoint scalar-pair proxies in execute rows cannot be interpreted as
post-split consequences because the matched C fields are identical to prepare.
```

Next:

```text
Do not repeat no-feedback execute as if it can create natural geometry. The
next natural branch must target a PDE-coupled regime or geometry mechanism
that can produce a no-probe post-split C-field difference without invoking the
probe-only local C/polarity layer as evidence.
```

### Step 49ZY - Non-Probe PDE-Coupled Consequence Test

Status: completed; non-promoting intervention consequence test.

Purpose:

```text
Use the same 49ZX selected rows and test whether existing non-probe
split-feedback coupling can cross the post-split C-field consequence boundary.
```

Runner:

```text
experiments/scripts/p30_run_step49zy_non_probe_pde_coupled_consequence_test.py
```

Output:

```text
outputs/p30/step49zy-non-probe-pde-coupled-consequence-test-v1/
```

Checks:

```text
9 / 9 passed
```

Verdict:

```text
step49zy_non_probe_coupled_field_difference_observed_non_promoting
```

Overall class:

```text
non_probe_pde_coupled_field_difference_geometry_unclassified
```

Highest relation to no-probe ladder:

```text
N2_coupled
```

Observed counts:

```text
runs: 4 / 4
feedback core rows: 4 / 4
field-delta rows: 4 / 4
source field-delta rows: 2 / 2
control field-delta rows: 2 / 2
specificity class: control_competitive_coupled_difference
max post-activation C delta: 0.003755509853363037
```

Interpretation:

```text
49ZY shows that the missing object after 49ZX is indeed a coupling boundary.
No-feedback execute_split telemetry does not alter C. Existing non-probe
split-feedback coupling does alter C.

However, this is not natural no-feedback geometry. It is explicit
split-feedback intervention. It is also control-competitive: the two
pre-mature controls show C-field deltas, and their max C delta is larger than
the mature selector rows.

Therefore the observation is:

  non-probe PDE-coupled post-split consequence exists
  source specificity is not established
  geometry of the C-delta remains unclassified
```

Next:

```text
Do not promote 49ZY as naturalization. If continuing, classify the shape of the
coupled C-field difference across source and control rows. The next question is
not "does feedback make a delta?" but "what class of geometry does the
feedback-induced delta have, and does source/control shape differ?"
```

### Step 49ZZ - Coupled C-Delta Geometry Classifier

Status: completed; analysis-only; non-promoting.

Purpose:

```text
Classify the shape of the 49ZY feedback-induced scalar C deltas using existing
field dumps only.
```

Runner:

```text
experiments/scripts/p30_run_step49zz_coupled_c_delta_geometry_classifier.py
```

Output:

```text
outputs/p30/step49zz-coupled-c-delta-geometry-classifier-v1/
```

Checks:

```text
7 / 7 passed
```

Verdict:

```text
step49zz_coupled_c_delta_geometry_control_competitive_non_promoting
```

Overall class:

```text
control_competitive_coupled_C_delta_geometry
```

Specificity:

```text
shape specificity:
  source_control_overlapping_shape_family

amplitude specificity:
  control_amplitude_competitive_or_stronger
```

Observed geometry:

```text
source:
  max C delta 0.0022062063217163086
  body_scale_coupled_C_delta 1 / 2
  distributed_coupled_C_delta 1 / 2
  signed_balanced_coupled_C_delta 2 / 2
  split-radius L1 fraction 0.0886 - 0.1012
  peak distance from split midpoint 106.2 - 122.0 px

controls:
  max C delta 0.003755509853363037
  body_scale_coupled_C_delta 2 / 2
  signed_balanced_coupled_C_delta 2 / 2
  split-radius L1 fraction 0.1119 - 0.1273
  peak distance from split midpoint 85.6 - 124.4 px
```

Interpretation:

```text
49ZZ answers the 49ZY follow-up: the coupled C delta is not a split-local
polarity geometry. It is a broader signed body/distributed C-delta response.

Controls are not rejected. They are amplitude-competitive or stronger and
share the same broad signed geometry family. Therefore the existing non-probe
split-feedback layer crosses the PDE consequence boundary but does not provide
source-specific shape, multiplication, or natural recurrent polarity evidence.
```

Next:

```text
The next useful question is not whether old split feedback creates a C delta;
49ZY/49ZZ answer yes, generically. The next design question is whether a
natural regime or a more constrained non-probe coupling can make the consequence
split-local and source-specific without falling back to probe-only local
C/polarity support.
```

## Step 50 - Naturalization of Probed Capacity

Status: Step 50A completed; Step 50B next.

Reference:

```text
experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md
```

Core question:

```text
When does a probed capacity become native to the PDE-RC system?
```

P30 concrete question:

```text
Can the regime form an endogenous coupling surface, so that split/event-like
configurations become locally consequential without explicit probe support?
```

Reason for starting Step 50:

```text
Step 49 closed the interrogation phase.

49ZX:
  natural prepare eligibility and no-feedback execute_split telemetry are
  reachable, but matched C-field delta is exactly zero.

49ZY:
  existing non-probe split-feedback coupling creates post-activation C-field
  deltas, but the result is control-competitive.

49ZZ:
  the coupled C-delta geometry is broad signed body/distributed texture with
  source/control overlap, not split-local source-specific polarity geometry.

Therefore the next question is not whether an external probe or old feedback
can create consequence. It can. The next question is what function the
probe/coupling supplied, and whether the PDE regime can generate that function
for itself.
```

Step 50 ladder:

```text
50A Probe Function Decomposition
  analysis-only; classify what explicit probes/couplings supplied.

50B Endogenous Coupling Surface Candidate Search
  no-probe or reduced-probe CUDA search for regimes that naturally form the
  missing event-to-consequence precondition.

50C Local Source-Specific Focusing Boundary Classifier
  classify whether reduced-support event-to-C consequence also has local
  source-specific focusing.

50D Pre-Event Focusing-Surface Proxy Inventory
  inventory whether natural pre-event field proxies separate source from
  controls before coupling.

50E Field-Level Pre-Event Focusing Analyzer
  measure whether existing fields contain split-local C, gradient, flux, or
  carrier/body concentration that the coarse 50D proxy missed.

50F Naturalization Gap Classifier
  classify what function is partially native and what function is still
  missing after the field-level focusing audit.

50G Selector-Field Alignment Axis Classifier
  classify whether selector competence and field focus co-occur or split
  across load/time/role phases.

50H Focus Retention/Regeneration Pilot Design
  define the next no-probe prepare-first cultivation branch.

50I No-Probe Focus Retention/Regeneration Prepare Pilot
  next CUDA step; first gate is pre-event selector-field alignment before
  coupling.
```

### Step 50A - Probe Function Decomposition

Status: completed; analysis-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50a_probe_function_decomposition.py
```

Output:

```text
outputs/p30/step50a-probe-function-decomposition-v1/
```

Checks:

```text
10 / 10 passed
```

Verdict:

```text
step50a_probe_function_decomposition_completed_non_promoting
```

Classification:

```text
overall class:
  probe_function_decomposition_identifies_missing_endogenous_coupling_surface

naturalization ladder class:
  N1_probe_weakened_expression_without_native_consequence

no-probe boundary:
  C1_no_probe_event_telemetry_only

coupled consequence boundary:
  C2_coupled_consequence_control_competitive
```

Result interpretation:

```text
The probe line and the non-probe feedback line supplied different functions.

The local C/polarity probe supplied localization, signed polarity, amplitude
windowing, support footprint, and control rejection. This established a
probe-exposed source susceptibility, not native expression.

The existing split-feedback layer supplied event-to-C consequence, but it did
so broadly and control-competitively. It did not supply source-specific
split-local polarity.

The no-probe branch supplied mature split eligibility and execute telemetry,
but not C-field consequence.

Therefore Step 50B should not tune the probe. It should search for an
endogenous coupling surface: a natural or reduced-support regime condition
that supplies event-to-C consequence and local source specificity without using
local_c_polarity_probe_v1 as proof evidence.
```

Step 50B gate:

```text
no-probe or reduced-support precondition present;
matched post-event C delta nonzero;
delta more split-local/source-specific than 49ZZ;
controls rejected or clearly weaker.
```

### Step 50B - Endogenous Coupling Surface Candidate Search

Status: completed; CUDA; non-promoting.

Updated purpose:

```text
Use the natural 49ZX prepare/precondition pool and test selected
source/control surfaces under matched no-feedback and fixed existing non-probe
split-feedback conditions.

The fixed split-feedback layer is not treated as native expression. It holds
the event-to-C coupling function constant so the search can ask whether the
pre-event surface itself selects a more localized and source-specific
consequence than the 49ZZ baseline.
```

Blocked:

```text
local_c_polarity_probe_v1 as proof evidence;
post-split explicit C-delta injection;
probe-only telemetry;
changing v22 behavior;
relabeling v23 probe machinery as natural expression.
```

First-run baseline:

```text
49ZZ broad signed body/distributed split-feedback consequence:
  source/control overlapping shape family
  controls amplitude-competitive or stronger
  source split-radius L1 fraction roughly 0.089 - 0.101
  control split-radius L1 fraction roughly 0.112 - 0.127
```

Promotion candidate gate:

```text
precondition present;
matched feedback/no-feedback C delta nonzero;
source rows more split-local than 49ZZ baseline;
controls rejected or clearly weaker;
no local C/polarity probe counted.
```

Runner:

```text
experiments/scripts/p30_run_step50b_endogenous_coupling_surface_candidate_search.py
```

Output:

```text
outputs/p30/step50b-endogenous-coupling-surface-candidate-search-v1/
```

Checks and runs:

```text
checks:
  10 / 10 passed

CUDA rows:
  no-feedback baselines: 6 / 6 passed
  fixed split-feedback rows: 6 / 6 passed
```

Verdict:

```text
step50b_candidate_surface_broad_coupling_non_promoting
```

Overall class:

```text
candidate_surface_coupled_consequence_without_split_localization
```

Observed counts:

```text
source:
  field-delta rows: 3 / 3
  split-local rows: 0 / 3
  max C delta: 0.0017230808734893799

controls:
  field-delta rows: 3 / 3
  split-local rows: 0 / 3
  max C delta: 1.0639395713806152

shape classes:
  body_scale_coupled_C_delta 1
  distributed_coupled_C_delta 5
```

Interpretation:

```text
50B did not find an endogenous coupling surface candidate. The fixed existing
split-feedback layer produced matched C-field deltas in all selected source
and control rows, but none improved split-localization over the 49ZZ threshold.

Controls were not rejected. One control produced a much stronger broad C delta
than every selected source row.

The result says the missing function is not merely event-to-C coupling. Fixed
feedback already supplies that. The missing function is source-specific local
focusing: a surface that constrains consequence spatially and rejects controls
before coupling is counted.
```

Next implication:

```text
Do not tune split-feedback strength next. Step 50C should not be a post-event
audit of promoted 50B candidates, because 50B promoted none. The next useful
50C object should classify or design for local source-specific focusing under
natural/reduced-support conditions.
```

### Step 50C - Local Source-Specific Focusing Boundary Classifier

Status: completed; analysis-only; non-promoting.

Purpose:

```text
Classify what it would mean for the system to generate the missing boundary for
itself, rather than having the observer supply the boundary through a probe.
```

Method distinction:

```text
Step 49:
  the probe supplied locality, support, amplitude, source/control contrast, and
  event-to-C consequence.

Step 50:
  ask whether the field naturally forms a precondition that performs the same
  function before support is supplied.

Older search:
  tune toward a final class.

Step 50C:
  decompose the missing function and classify whether an observed precondition
  performs that function.
```

Runner:

```text
experiments/scripts/p30_run_step50c_local_source_specific_focusing_boundary_classifier.py
```

Output:

```text
outputs/p30/step50c-local-source-specific-focusing-boundary-classifier-v1/
```

Result:

```text
checks:
  9 / 9 passed

verdict:
  step50c_local_source_specific_focusing_boundary_absent_non_promoting

overall class:
  event_to_C_coupling_without_local_source_specific_focusing

native boundary status:
  not_observed

highest internal focusing rung:
  F2_event_to_C_consequence_without_focusing

highest external probe rung:
  F3_externally_supplied_local_focusing
```

Interpretation:

```text
The internal Step 50 state has event-to-C consequence only when fixed existing
split feedback supplies the coupling function. That consequence is not locally
focused and not source-specific.

The external Step 49 probe state reached a higher focusing rung because the
probe supplied locality/support/amplitude/contrast. That is interrogation, not
naturalization.

The next object is therefore a pre-event focusing proxy: a natural field
feature that is source-specific before coupling and predicts local consequence
after coupling.
```

Next:

```text
Step 50D should be a pre-event focusing-surface proxy inventory or design step.
Do not tune split-feedback strength until such a focusing proxy exists.
```

Claim boundary:

```text
Step 50 promotes no identity, abundance, basin objecthood, semantic learning,
agency, experience, collapse, spark formation, reproduction, or recurrent
polarity generation claim.

The strongest near-term candidate language is:
  endogenous_coupling_surface_candidate
```

### Step 50D - Pre-Event Focusing-Surface Proxy Inventory

Status: completed; analysis-only; non-promoting.

50D follows directly from the 50C boundary. Since fixed split feedback already
creates event-to-C consequence but does not focus it locally, the next step was
not to tune feedback strength. The next step was to inventory whether the
natural pre-event field already contains a source-specific proxy for the
missing focusing boundary.

Runner:

```text
experiments/scripts/p30_run_step50d_pre_event_focusing_surface_proxy_inventory.py
```

Output:

```text
outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1/
```

Result:

```text
checks:
  7 / 7 passed

verdict:
  step50d_source_specific_proxy_present_but_not_focusing_sufficient_non_promoting

overall class:
  source_specific_bounded_amplitude_proxy_without_local_focusing

highest proxy rung:
  FP2_source_specific_pre_event_proxy

source joint proxy rows:
  4

control joint proxy rows:
  0

tested source joint proxy split-local rows:
  0 / 3
```

Interpretation:

```text
50D finds a source-specific pre-event proxy: a bounded low-amplitude mature
selector surface with local polarity/neck structure. Controls do not satisfy
the joint proxy under the derived thresholds.

However, the source proxy rows tested in 50B did not produce split-local
consequence. This means the proxy separates source from control before
coupling, but it is not sufficient to focus consequence after coupling.
```

Next:

```text
Step 50E should be a field-level pre-event focusing analyzer over existing
49ZX/50B field dumps.

Measure split-radius versus body-radius C, gradient, and flux concentration;
carrier/body contrast or containment; and source/control separation before any
new CUDA search.
```

Boundary:

```text
50D is analysis-only. It promotes no native RC, reproduction, identity,
abundance, basin, learning, collapse, or agency claim.
```

### Step 50E - Field-Level Pre-Event Focusing Analyzer

Status: completed; analysis-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50e_field_level_pre_event_focusing_analyzer.py
```

Output:

```text
outputs/p30/step50e-field-level-pre-event-focusing-analyzer-v1/
```

Result:

```text
checks:
  6 / 6 passed

verdict:
  step50e_field_concentration_generic_or_control_overlapping_non_promoting

overall class:
  coarse_selector_specificity_without_field_concentration_specificity

highest field focusing rung:
  EF1_generic_or_control_overlapping_field_concentration

source-specific field metrics:
  0

control-specific field metrics:
  0
```

Interpretation:

```text
50E finds field-level split-neighborhood concentration signals, but they are
generic or control-overlapping. The source-specific selector proxy from 50D is
therefore not backed by source-specific C/M/gradC/J/readback concentration.
```

### Step 50F - Naturalization Gap Classifier

Status: completed; analysis-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50f_naturalization_gap_classifier.py
```

Output:

```text
outputs/p30/step50f-naturalization-gap-classifier-v1/
```

Result:

```text
checks:
  6 / 6 passed

verdict:
  step50f_selector_field_decoupled_gap_classified_non_promoting

overall class:
  selector_field_decoupled_naturalization_gap

highest naturalization rung:
  N2_source_specific_precondition_proxy

cultivation object:
  selector_field_alignment_before_coupling
```

### Step 50G - Selector-Field Alignment Axis Classifier

Status: completed; analysis-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50g_selector_field_alignment_axis_classifier.py
```

Output:

```text
outputs/p30/step50g-selector-field-alignment-axis-classifier-v1/
```

Result:

```text
checks:
  5 / 5 passed

verdict:
  step50g_selector_field_phase_split_classified_non_promoting

overall class:
  selector_field_phase_split_gap

selector-competent rows:
  4

high-field-focus rows:
  12

aligned candidate rows:
  0

field-rich selector-weak rows:
  12

selector-rich field-weakened rows:
  4
```

Interpretation:

```text
The system already expresses both field concentration and selector competence,
but not as the same object at the same phase. Field concentration is mostly
earlier and selector-weak; selector competence is later and field-weakened.
```

### Step 50H - Focus Retention/Regeneration Pilot Design

Status: completed; design-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50h_focus_retention_regeneration_pilot_design.py
```

Output:

```text
outputs/p30/step50h-focus-retention-regeneration-pilot-design-v1/
```

Result:

```text
checks:
  4 / 4 passed

verdict:
  step50h_focus_retention_regeneration_pilot_defined_non_promoting

overall class:
  focus_retention_or_regeneration_pilot_defined

next step:
  50I

first required gate:
  G1_prepare_alignment
```

Next:

```text
Step 50I should be a no-probe prepare-first pilot. Its first success criterion
is pre-event selector-field alignment before coupling, not post-event
consequence.
```

### Step 50I - No-Probe Focus Retention/Regeneration Prepare Pilot

Status: completed; CUDA prepare-first; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot.py
```

Output:

```text
outputs/p30/step50i-no-probe-focus-retention-regeneration-prepare-pilot-v1/
```

Panel:

```text
variants:
  50I_y3180_northcap54_focus_anchor
  50I_y3182_northcap54_phase_bridge
  50I_y3185_northcap54_retention

seeds:
  2741
  2742

prepare rows:
  6 / 6 passed
```

Result:

```text
checks:
  9 / 9 passed

verdict:
  step50i_field_focus_retention_without_selector_competence_non_promoting

overall class:
  field_focus_retention_without_selector_competence

first gate:
  G1_prepare_alignment_failed_no_selector_competence

selector-competent rows:
  0

high-field-focus rows:
  5

aligned candidate rows:
  0
```

### Step 50J - Prepare-Gate Failure Axis Classifier

Status: completed; analysis-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50j_prepare_gate_failure_axis_classifier.py
```

Output:

```text
outputs/p30/step50j-prepare-gate-failure-axis-classifier-v1/
```

Result:

```text
checks:
  4 / 4 passed

verdict:
  step50j_weak_selector_high_focus_near_miss_classified_non_promoting

overall class:
  weak_selector_high_focus_near_miss

selector-pool rows:
  8

joint-selector rows:
  0

high-field-focus rows:
  5

weak selector / high-focus rows:
  1

next axis:
  lift_selector_strength_inside_bridge_focus_family
```

Next:

```text
Step 50K should be a narrow no-probe prepare panel around the bridge family.
Move the 50I phase bridge back toward the y3185 selector family while keeping
enough cap/support to retain field focus.

First gate remains pre-event selector-field alignment before coupling.
```

### Step 50K - Narrow Bridge Selector-Lift Prepare Panel

Status: completed; CUDA prepare-first; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50k_bridge_selector_lift_prepare_panel.py
```

Output:

```text
outputs/p30/step50k-bridge-selector-lift-prepare-panel-v1/
```

Result:

```text
prepare rows:
  8 / 8 passed

checks:
  9 / 9 passed

verdict:
  step50k_field_focus_without_selector_lift_non_promoting

overall class:
  field_focus_without_selector_lift

first gate:
  G1_prepare_alignment_failed_no_joint_selector

selector-pool rows:
  33

joint-selector rows:
  0

high-field-focus rows:
  11

weak selector / high-focus rows:
  5
```

### Step 50L - Joint Gate Component Failure Classifier

Status: completed; analysis-only; non-promoting.

Runner:

```text
experiments/scripts/p30_run_step50l_joint_gate_component_failure_classifier.py
```

Output:

```text
outputs/p30/step50l-joint-gate-component-failure-classifier-v1/
```

Result:

```text
checks:
  5 / 5 passed

verdict:
  step50l_neck_distance_and_selector_score_gate_block_non_promoting

overall class:
  neck_distance_and_selector_score_gate_block

selector-pool rows:
  33

weak selector / high-focus rows:
  5

strict joint-selector rows:
  0

best selector score / threshold:
  0.5087467009404457

next axis:
  lift_neck_proximity_and_selector_score_inside_focus_rows
```

Next:

```text
Do not run feedback validation yet.

The next panel, if run, should target neck-proximity and selector-score lift
inside rows that already retain field focus.
```

### Step 50M-P - No-Probe Composition Lift Sequence

Status: completed; non-promoting; coupling validation deferred.

Step 50M ran a no-probe neck-proximity / selector-score lift panel:

```text
runner:
  experiments/scripts/p30_run_step50m_neck_proximity_selector_score_lift_prepare_panel.py

output:
  outputs/p30/step50m-neck-proximity-selector-score-lift-prepare-panel-v1/

prepare rows:
  10 / 10 passed

verdict:
  step50m_field_focus_without_selector_lift_non_promoting

selector-pool rows:
  3

high-field-focus rows:
  8

weak selector / high-focus rows:
  1
```

Step 50N classified this as:

```text
partial_neck_score_lift_with_selector_pool_loss

best selector score / threshold:
  0.7808025270517541

next axis:
  compose_compact_selector_score_with_source_high_focus
```

Step 50O then ran the no-probe composition panel:

```text
runner:
  experiments/scripts/p30_run_step50o_compact_selector_high_focus_composition_panel.py

output:
  outputs/p30/step50o-compact-selector-high-focus-composition-prepare-panel-v1/

prepare rows:
  12 / 12 passed

verdict:
  step50o_field_focus_without_selector_lift_non_promoting

selector-pool rows:
  5

high-field-focus rows:
  14

weak selector / high-focus rows:
  4

strict joint-selector rows:
  0
```

Step 50P classified the composition outcome:

```text
runner:
  experiments/scripts/p30_run_step50p_composition_outcome_classifier.py

output:
  outputs/p30/step50p-composition-outcome-classifier-v1/

verdict:
  step50p_co_localized_compact_source_high_focus_near_gate_non_promoting

overall class:
  co_localized_compact_source_high_focus_near_gate

best composed score / threshold:
  0.7498055729383873

best composed lobe / threshold:
  0.9054397082839782
```

Checklist:

```text
[x] no local C/polarity probe support
[x] no split feedback
[x] no post-split explicit C delta
[x] strict pre-event selector-field gate remains unmet
[x] coupling validation deferred
[x] new observed class recorded: co_localized_compact_source_high_focus_near_gate
```

Next:

```text
Step 50Q should target amplitude attenuation and a small lobe-separation lift
around the 50O y318405/cap51 composed row, while preserving source high-field
focus and compact neck-proximal selector score.
```

### Step 50Q-Y - Naturalization Boundary Closure

Status: completed; non-promoting; coupling validation deferred.

Step 50Q:

```text
runner:
  experiments/scripts/p30_run_step50q_amplitude_lobe_repair_prepare_panel.py

output:
  outputs/p30/step50q-amplitude-lobe-repair-prepare-panel-v1/

verdict:
  step50q_field_focus_without_selector_lift_non_promoting
```

Step 50R:

```text
runner:
  experiments/scripts/p30_run_step50r_amplitude_lobe_repair_outcome_classifier.py

output:
  outputs/p30/step50r-amplitude-lobe-repair-outcome-classifier-v1/

class:
  repair_components_available_but_decoupled
```

Step 50S/50T:

```text
runner:
  experiments/scripts/p30_run_step50s_load_dose_attenuation_prepare_panel.py
  experiments/scripts/p30_run_step50t_load_dose_attenuation_outcome_classifier.py

output:
  outputs/p30/step50s-load-dose-attenuation-prepare-panel-v1/
  outputs/p30/step50t-load-dose-attenuation-outcome-classifier-v1/

class:
  dose_attenuation_recovers_strict_joint_selector_but_separates_field_focus

joint-selector rows:
  1

strict high-field-focus rows:
  0
```

Step 50U/50V:

```text
runner:
  experiments/scripts/p30_run_step50u_dose050_field_focus_restoration_prepare_panel.py
  experiments/scripts/p30_run_step50v_field_focus_restoration_outcome_classifier.py

output:
  outputs/p30/step50u-dose050-field-focus-restoration-prepare-panel-v1/
  outputs/p30/step50v-field-focus-restoration-outcome-classifier-v1/

class:
  dose_phase_tradeoff_decouples_selector_and_field_focus

joint-selector rows:
  3

source high-field-focus rows:
  10

aligned rows:
  0
```

Step 50W/50X:

```text
runner:
  experiments/scripts/p30_run_step50w_phase_bridge_prepare_panel.py
  experiments/scripts/p30_run_step50x_phase_bridge_outcome_classifier.py

output:
  outputs/p30/step50w-phase-bridge-prepare-panel-v1/
  outputs/p30/step50x-phase-bridge-outcome-classifier-v1/

class:
  intermediate_bridge_collapses_selector_score_without_losing_field_focus

joint-selector rows:
  0

source high-field-focus rows:
  3
```

Step 50Y:

```text
runner:
  experiments/scripts/p30_run_step50y_native_precondition_boundary_arc_classifier.py

output:
  outputs/p30/step50y-native-precondition-boundary-arc-classifier-v1/

class:
  native_components_available_without_native_composition

naturalization class:
  partial_naturalization_component_level_only
```

Checklist:

```text
[x] no local C/polarity probe support in 50Q/50S/50U/50W
[x] no split feedback in 50Q/50S/50U/50W
[x] no post-split explicit C delta
[x] strict selector component became available without probe
[x] high-field-focus component became available without probe
[x] source high-field-focus component became available without probe
[x] strict selector-field aligned prepare object not found
[x] smooth dose/cap/y interpolation rejected by 50W/50X
[x] coupling validation remains deferred
```

Next:

```text
Do not continue broad parameter or scalar interpolation search.

The next P30I object should be endogenous timing/scaffold naturalization:
what native structure could slow field drain, keep the neck local, or make a
field-rich row become selector-competent without explicit probe support?
```

### Step 50Z-50AD - Endogenous Scaffold Boundary

Step 50Z:

```text
runner:
  experiments/scripts/p30_run_step50z_endogenous_timing_scaffold_design_classifier.py

output:
  outputs/p30/step50z-endogenous-timing-scaffold-design-classifier-v1/

class:
  core_shoulder_scaffold_prepare_panel_defined
```

Step 50AA/50AB:

```text
runner:
  experiments/scripts/p30_run_step50aa_core_shoulder_scaffold_prepare_panel.py
  experiments/scripts/p30_run_step50ab_core_shoulder_scaffold_outcome_classifier.py

output:
  outputs/p30/step50aa-core-shoulder-scaffold-prepare-panel-v1/
  outputs/p30/step50ab-core-shoulder-scaffold-outcome-classifier-v1/

50AA prepare rows:
  10 / 10 passed

50AA prepare catalog rows:
  0

50AB class:
  point_spike_shoulder_not_broad_scaffold

50AB naturalization class:
  scaffold_specification_boundary_not_native_negative
```

Step 50AB found that the 50AA shoulder was only one or two cells and reached a
shoulder/core per-cell load ratio of 2538.36. 50AA is therefore classified as a
malformed scaffold boundary, not as a fair negative for endogenous support.

Step 50AC/50AD:

```text
runner:
  experiments/scripts/p30_run_step50ac_area_preserving_shoulder_scaffold_prepare_panel.py
  experiments/scripts/p30_run_step50ad_area_scaffold_phase_split_classifier.py

output:
  outputs/p30/step50ac-area-preserving-shoulder-scaffold-prepare-panel-v1/
  outputs/p30/step50ad-area-scaffold-phase-split-classifier-v1/

50AC prepare rows:
  12 / 12 passed

50AC prepare catalog rows:
  18

selector-pool rows:
  1

joint-selector rows:
  0

high-field-focus rows:
  3

50AD class:
  area_scaffold_recreates_selector_field_phase_split
```

Checklist:

```text
[x] 50Z defined scaffold branch after scalar interpolation closed
[x] 50AA ran the first core/shoulder scaffold panel
[x] 50AB classified 50AA as point-spike shoulder, not broad support
[x] 50AC repaired the scaffold into area-preserving shoulder support
[x] 50AC restored prepare catalog availability
[x] 50AC restored field-focus rows
[x] 50AC did not restore strict selector-field alignment
[x] 50AD classified the corrected result as a phase split
[x] no local C/polarity probe support in 50AA/50AC
[x] no split feedback in 50AA/50AC
[x] no post-split explicit C delta in 50AA/50AC
```

Current boundary:

```text
support_area_necessary_not_sufficient
area_scaffold_recreates_selector_field_phase_split
```

Next:

```text
Step 50AE should stay inside the observed ring6/s004 local bridge:
  core045 ring6/s004 produced the only late selector-pool row
  core050 ring6/s004 produced one of the early high-field-focus rows

Question:
  Can late selector expression and field focus be made to overlap inside this
  family without probes or feedback?
```

### Step 50AE-50AJ - Ring6 Microfamily Native Component Boundary

Step 50AE/50AF:

```text
runner:
  experiments/scripts/p30_run_step50ae_ring6_s004_local_bridge_prepare_panel.py
  experiments/scripts/p30_run_step50af_ring6_bridge_near_gate_classifier.py

output:
  outputs/p30/step50ae-ring6-s004-local-bridge-prepare-panel-v1/
  outputs/p30/step50af-ring6-bridge-near-gate-classifier-v1/

50AE prepare rows:
  12 / 12 passed

prepare catalog rows:
  31

selector-pool rows:
  2

high-field-focus rows:
  7

50AF class:
  pre_mature_score_focus_near_gate_bridge_candidate
```

Step 50AG/50AH:

```text
runner:
  experiments/scripts/p30_run_step50ag_near_gate_phase_hold_micro_panel.py
  experiments/scripts/p30_run_step50ah_mature_weak_selector_focus_classifier.py

output:
  outputs/p30/step50ag-near-gate-phase-hold-micro-panel-v1/
  outputs/p30/step50ah-mature-weak-selector-focus-classifier-v1/

50AG prepare rows:
  9 / 9 passed

selector-pool rows:
  3

high-field-focus rows:
  4

weak selector / high-focus rows:
  3

50AH class:
  mature_source_field_focus_with_weak_selector_pool
```

Step 50AI/50AJ:

```text
runner:
  experiments/scripts/p30_run_step50ai_mature_focus_selector_lift_micro_panel.py
  experiments/scripts/p30_run_step50aj_selector_focus_decoupling_classifier.py

output:
  outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1/
  outputs/p30/step50aj-selector-focus-decoupling-classifier-v1/

50AI prepare rows:
  9 / 9 passed

prepare catalog rows:
  51

selector-pool rows:
  24

joint-selector rows:
  6

high-field-focus rows:
  9

aligned rows:
  0

50AJ class:
  strict_selector_and_high_focus_components_native_but_decoupled
```

Checklist:

```text
[x] 50AE stayed inside the observed ring6/s004 bridge
[x] 50AF identified a pre-mature numeric near-gate row
[x] 50AG moved field focus into mature selector-pool rows
[x] 50AH classified mature weak-selector/high-focus rows
[x] 50AI produced strict joint-selector rows without probe
[x] 50AI preserved high-field-focus rows without probe
[x] 50AI expanded the selector pool to 24 rows
[x] 50AJ classified strict selector and high focus as native but decoupled
[x] no local C/polarity probe support in 50AE/50AG/50AI
[x] no split feedback in 50AE/50AG/50AI
[x] no post-split explicit C delta in 50AE/50AG/50AI
[x] coupling validation remains deferred
```

Current boundary:

```text
strict_selector_and_high_focus_components_native_but_decoupled
```

Next:

```text
Step 50AK should be a narrow temporal-overlap microline between:
  50AI_core0482_ring6_s00475
  50AI_core0484_ring6_s00475

Reason:
  core0482/s00475 produced late strict selector rows with weak field focus.
  core0484/s00475 produced mature high-field-focus rows with weak selector.
  core0482/s00475 step 190 is numeric near-alignment:
    selector fraction 1.056841
    focus fraction 0.865468

Do not run coupling until a strict aligned row appears.
```

### Step 50AK-50AQ - Temporal-Overlap and Exact-C0 Repeatability Boundary

Step 50AK/50AL:

```text
runner:
  experiments/scripts/p30_run_step50ak_temporal_overlap_microline_prepare_panel.py
  experiments/scripts/p30_run_step50al_temporal_overlap_subgate_classifier.py

output:
  outputs/p30/step50ak-temporal-overlap-microline-prepare-panel-v1/
  outputs/p30/step50al-temporal-overlap-subgate-classifier-v1/

50AK prepare rows:
  6 / 6 passed

50AK class:
  temporal_overlap_near_alignment_without_strict_class

50AL class:
  selector_strength_and_neck_available_but_amplitude_lobe_balance_blocked
```

Step 50AM/50AN:

```text
runner:
  experiments/scripts/p30_run_step50am_lower_anchor_shoulder_topology_repair_panel.py
  experiments/scripts/p30_run_step50an_topology_repair_outcome_classifier.py

output:
  outputs/p30/step50am-lower-anchor-shoulder-topology-repair-panel-v1/
  outputs/p30/step50an-lower-anchor-topology-repair-outcome-classifier-v1/

50AM prepare rows:
  8 / 8 passed

50AN class:
  topology_rigid_lower_anchor_near_surface
```

Step 50AO-50AQ:

```text
runner:
  experiments/scripts/p30_run_step50ao_lower_anchor_placement_phase_microline.py
  experiments/scripts/p30_run_step50ap_exact_c0_repeatability_audit.py
  experiments/scripts/p30_run_step50aq_exact_c0_device_stratified_classifier.py

output:
  outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1/
  outputs/p30/step50ap-exact-c0-repeatability-audit-v1/
  outputs/p30/step50aq-exact-c0-device-stratified-classifier-v1/

50AO prepare rows:
  7 / 7 passed

50AP prepare rows:
  4 / 4 passed

50AQ class:
  device_stratified_exact_c0_near_surface
```

Checklist:

```text
[x] 50AK reproduced the numeric near-overlap row
[x] 50AL classified the subgate blocker
[x] 50AM tested shoulder topology without probe or feedback
[x] 50AN classified the near surface as topology-rigid
[x] 50AO exposed an exact-C0 reproduction mismatch
[x] 50AP ran exact-C0 duplicate rows with one init-field hash
[x] 50AQ classified the repeatability split by GPU/device stratum
[x] no local C/polarity probe support in 50AK/50AM/50AO/50AP
[x] no split feedback in 50AK/50AM/50AO/50AP
[x] no post-split explicit C delta in 50AK/50AM/50AO/50AP
[x] coupling validation remains deferred
```

Current boundary:

```text
device_stratified_exact_c0_near_surface
```

Observed strata:

```text
RTX 5060 Ti:
  near selector branch reproduced
  selector-pool rows = 20
  strict-selector rows = 10
  numeric-near rows = 2

RTX 3060:
  near selector branch absent
  selector-pool rows = 0
  strict-selector rows = 0
  numeric-near rows = 0
```

Next defined step, not yet run:

```text
Step 50AR - Device-Stratified Exact-C0 Repeatability Audit

Purpose:
  pin the same exact C0 and seed to each physical GPU/device stratum with
  multiple repeats.

Question:
  Does the near selector branch follow GPU model, physical device, process
  ordering, or an unresolved runtime condition?

Rules:
  no geometry change
  no probe
  no split feedback
  no coupling
  record GPU model/device identity in the manifest
```

### Step 50AR-50AW - Runtime-Stratum and Backend-Control Matrix

Step 50AR:

```text
runner:
  experiments/scripts/p30_run_step50ar_device_stratified_exact_c0_repeatability_audit.py

output:
  outputs/p30/step50ar-device-stratified-exact-c0-repeatability-audit-v1/

prepare rows:
  8 / 8 passed

checks:
  12 / 12 passed

class:
  gpu_model_stratified_fixed_c0_near_surface
```

Step 50AS:

```text
runner:
  experiments/scripts/p30_run_step50as_runtime_stratum_policy_classifier.py

output:
  outputs/p30/step50as-runtime-stratum-policy-classifier-v1/

class:
  implementation_stratum_sensitive_near_critical_precondition

permitted:
  device_pinned_probe_surface_only

blocked:
  native_precondition_or_naturalization_evidence
```

Step 50AT/50AU:

```text
runtime wrapper:
  experiments/scripts/p30_torch_tf32_off_simulation_v22_wrapper.py

output:
  outputs/p30/step50at-tf32-off-device-stratified-repeatability-audit-v1/
  outputs/p30/step50au-tf32-control-classifier-v1/

control:
  matmul TF32 off
  cuDNN TF32 off

class:
  tf32_off_does_not_resolve_runtime_stratum
```

Step 50AV/50AW:

```text
runtime wrapper:
  experiments/scripts/p30_torch_deterministic_jit_off_simulation_v22_wrapper.py

output:
  outputs/p30/step50av-deterministic-jit-off-device-stratified-audit-v1/
  outputs/p30/step50aw-backend-control-matrix-classifier-v1/

control:
  torch.use_deterministic_algorithms(True)
  cudnn.benchmark = False
  JIT profiling executor off
  JIT profiling mode off

class:
  backend_controls_do_not_resolve_gpu_model_stratum
```

Checklist:

```text
[x] 50AR pinned one copied C0 anchor file
[x] 50AR pinned one seed
[x] 50AR pinned one fixed Appendix-C packet id
[x] 50AR repeated each physical CUDA device
[x] 50AR recorded GPU model/UUID/bus id
[x] 50AR preserved no-probe/no-feedback/no-coupling boundary
[x] 50AS classified policy consequence before further CUDA
[x] 50AT tested TF32-off wrapper without modifying v22
[x] 50AU classified TF32 as not sufficient to explain split
[x] 50AV tested deterministic/JIT-off wrapper without modifying v22
[x] 50AW classified backend-control matrix
[x] coupling validation remains deferred
[x] naturalization claim remains blocked
```

Current boundary:

```text
implementation_stratum_sensitive_near_critical_precondition
backend_controls_do_not_resolve_gpu_model_stratum
```

Observed stable branch map:

```text
RTX 5060 Ti:
  near selector branch reproduced

RTX 3060:
  near selector branch absent
```

This branch map persisted across:

```text
default backend
TF32-off backend
deterministic/JIT-off backend
```

Interpretation note:

```text
The hardware-sensitive row is evidence about RC sensitivity, not only a runtime
problem. It shows that a near-critical PDE surface can amplify slight execution
model differences into different observed classes. This makes the row useful as
a diagnostic boundary, but blocks it from promotion.
```

Next defined step, not run:

```text
Step 50AX - Robust-Margin Precondition Design

Purpose:
  stop treating the lower-anchor near row as a candidate native precondition
  and redesign for selector/focus composition with enough margin to survive
  declared runtime strata.

Rules:
  no coupling
  no split feedback
  no local C/polarity probe
  no naturalization claim from the device-pinned near surface
```

### Step 50AX-50BA - Robust-Margin Redesign and Selector-Window Boundary

Step 50AX:

```text
runner:
  experiments/scripts/p30_run_step50ax_robust_margin_precondition_design.py

output:
  outputs/p30/step50ax-robust-margin-precondition-design-v1/

prepare rows:
  20 / 20 passed

checks:
  11 / 11 passed

class:
  robust_margin_panel_still_runtime_stratified
```

Step 50AY:

```text
runner:
  experiments/scripts/p30_run_step50ay_robust_margin_design_boundary_classifier.py

output:
  outputs/p30/step50ay-robust-margin-design-boundary-classifier-v1/

class:
  focus_cap_amplifies_runtime_stratum_without_selector_floor
```

Step 50AZ:

```text
runner:
  experiments/scripts/p30_run_step50az_cross_stratum_selector_floor_design.py

output:
  outputs/p30/step50az-cross-stratum-selector-floor-design-v1/

prepare rows:
  20 / 20 passed

checks:
  10 / 10 passed

class:
  selector_floor_still_runtime_stratified
```

Step 50BA:

```text
runner:
  experiments/scripts/p30_run_step50ba_selector_floor_loss_classifier.py

output:
  outputs/p30/step50ba-selector-floor-loss-classifier-v1/

class:
  runtime_stratum_phase_shifted_selector_floor_windows
```

Checklist:

```text
[x] 50AX tested robust-margin focus-cap redesign across CUDA 0/1/2/3
[x] 50AX preserved no-probe/no-feedback/no-coupling boundary
[x] 50AY classified focus-cap axis before further CUDA
[x] 50AZ removed focus cap and tested selector-floor availability
[x] 50AZ preserved no-probe/no-feedback/no-coupling boundary
[x] 50BA classified selector-floor loss as phase-shifted runtime windows
[x] naturalization claim remains blocked
[x] coupling validation remains deferred
```

Current boundary:

```text
runtime_stratum_phase_shifted_selector_floor_windows
```

Next defined step, not run:

```text
Step 50BB - Dual-Shoulder Selector-Window Bridge

Purpose:
  create a no-probe shoulder surface whose selector window is broad or
  composite enough to cover both runtime strata.

Rules:
  no focus cap
  no coupling
  no split feedback
  no local C/polarity probe
```

### Step 50BB-50BC - Dual-Shoulder Bridge and Method Correction

Step 50BB:

```text
runner:
  experiments/scripts/p30_run_step50bb_dual_shoulder_selector_window_bridge.py

output:
  outputs/p30/step50bb-dual-shoulder-selector-window-bridge-v1/

prepare rows:
  20 / 20 passed

checks:
  10 / 10 passed

class:
  selector_floor_still_runtime_stratified
```

Step 50BC:

```text
runner:
  experiments/scripts/p30_run_step50bc_dual_shoulder_window_failure_classifier.py

output:
  outputs/p30/step50bc-dual-shoulder-window-failure-classifier-v1/

checks:
  4 / 4 passed

class:
  dual_shoulder_additive_bridge_fails_but_leaves_asymmetric_near_selector
```

Aborted Step 50BD:

```text
output:
  outputs/p30/step50bd-mass-normalized-broad-support-isolation-v1/

status:
  aborted_by_methodology_review

evidence status:
  not usable
```

Checklist:

```text
[x] 50BB tested the dual-shoulder selector-window bridge
[x] 50BB preserved no-probe/no-feedback/no-coupling boundary
[x] 50BB failed to produce cross-stratum selector-floor availability
[x] 50BC classified the failure before accepting another CUDA design
[x] 50BC identified additive bridge failure with asymmetric near-selector residue
[x] 50BD was stopped after method review
[x] 50BD output marked as aborted and not evidence
[x] naturalization claim remains blocked
```

Method correction:

```text
Do not run another full 5 x 4 CUDA panel unless a smaller discriminating step
has first shown that the candidate class exists.
```

Preferred next structure:

```text
CPU classify existing rows
select one observed boundary object
run one 5060 Ti row and one 3060 row
stop if the class is absent
replicate on sibling devices only if the class appears
```

### Step 50 Closure - Methodological Boundary

Step 50 is now closed.

Closure class:

```text
step_50_closed_non_promoting_methodological_evidence
```

Reusable closure artifact:

```text
outputs/p30/step50-closure-methodological-evidence-v1/step50_closure_reusable_evidence.md
```

Final reusable class:

```text
probe_exposed_capacity_without_native_generator
```

Method warning:

```text
classification_drift_into_local_process_optimization
```

Checklist:

```text
[x] Step 50 classified probe-exposed capacity as not yet native
[x] Step 50 identified no endogenous generator for the probed function
[x] Step 50 recorded near-critical runtime amplification as reusable evidence
[x] Step 50 recorded support translation as insufficient for naturalization
[x] Step 50 recorded classification drift as a methodological risk
[x] Step 50 closed without further CUDA
[x] future Step 50 proxy-optimization CUDA continuation blocked
```

Do not do next:

```text
do not resume 50BD
do not continue selector-window shoulder optimization
do not launch another 5 x 4 Step 50 panel
do not treat local Step 50 observation tags as durable becoming classes
```

Reusable evidence for the "of becoming" papers:

```text
observation tags are not the same as becoming classes
classification can drift into local process optimization
naturalization is not support translation
a probed capacity requires an endogenous generator before it can be called native
```

Additional method guard:

```text
proxy_localization_trap
```

Rule:

```text
Do not cultivate the proxy.
Cultivate the function.
```

Checklist for future naturalization arcs:

```text
[ ] original probe function is named
[ ] endogenous function sought is named
[ ] proxy metrics are marked provisional
[ ] local optimization target is not confused with native expression
[ ] after each step, ask whether native expression improved or only proxy passability improved
[ ] freeze/reclassify if proxy passability improves without withdrawal, source specificity, recurrence, broader regime validity, or native expression
```

### Step 51A-51ZL - Endogenous Support Generator Reset

Step 51A:

```text
runner:
  experiments/scripts/p30_run_step51a_step49_50_foundational_gap_review.py

output:
  outputs/p30/step51a-step49-50-foundational-gap-review-v1/

checks:
  5 / 5 passed

class:
  endogenous_support_generator_gap_after_probe_and_proxy_review
```

Step 51B:

```text
runner:
  experiments/scripts/p30_run_step51b_endogenous_support_generator_taxonomy.py

output:
  outputs/p30/step51b-endogenous-support-generator-taxonomy-v1/

checks:
  5 / 5 passed

class:
  endogenous_support_generator_taxonomy_defined

preferred class:
  carrier_ecology_support_generator
```

Step 51C:

```text
runner:
  experiments/scripts/p30_run_step51c_carrier_ecology_support_function_inventory.py

output:
  outputs/p30/step51c-carrier-ecology-support-function-inventory-v1/

checks:
  5 / 5 passed

class:
  carrier_ecology_support_function_inventory_defined

preferred support function:
  abundance_support
```

Step 51D:

```text
runner:
  experiments/scripts/p30_run_step51d_existing_evidence_carrier_support_pool_audit.py

output:
  outputs/p30/step51d-existing-evidence-carrier-support-pool-audit-v1/

checks:
  5 / 5 passed

class:
  support_pool_evidence_suggested_but_not_audited_as_native_abundance

candidate pool sources:
  P29
  P30
```

Step 51E:

```text
runner:
  experiments/scripts/p30_run_step51e_support_pool_audit_design.py

output:
  outputs/p30/step51e-support-pool-audit-design-v1/

checks:
  5 / 5 passed

class:
  support_pool_audit_design_defined_cuda_blocked

first auditable rung:
  A2 local_support_pool_candidate
```

Step 51F:

```text
runner:
  experiments/scripts/p30_run_step51f_existing_artifact_support_pool_surface_inventory.py

output:
  outputs/p30/step51f-existing-artifact-support-pool-surface-inventory-v1/

checks:
  5 / 5 passed

class:
  existing_artifacts_do_not_reach_a2_support_pool_surface
```

Step 51G:

```text
runner:
  experiments/scripts/p30_run_step51g_support_object_extractor_requirements.py

output:
  outputs/p30/step51g-support-object-extractor-requirements-v1/

checks:
  5 / 5 passed

class:
  support_object_extractor_requirements_defined
```

Step 51H:

```text
runner:
  experiments/scripts/p30_run_step51h_support_object_extractor_dry_run_feasibility.py

output:
  outputs/p30/step51h-support-object-extractor-dry-run-feasibility-v1/

checks:
  5 / 5 passed

class:
  existing_dump_object_extractor_dry_run_feasible

field NPZ count:
  88
```

Step 51I:

```text
runner:
  experiments/scripts/p30_run_step51i_locked_support_object_extractor_dry_run.py

output:
  outputs/p30/step51i-locked-support-object-extractor-dry-run-v1/

checks:
  5 / 5 passed

class:
  dry_run_a2_candidates_found_non_promoting

A2 dry-run rows:
  4
```

Step 51J:

```text
runner:
  experiments/scripts/p30_run_step51j_a2_dry_run_quality_classifier.py

output:
  outputs/p30/step51j-a2-dry-run-quality-classifier-v1/

checks:
  5 / 5 passed

class:
  top_c_a2_detector_operational_but_semantically_generic
```

Step 51K:

```text
runner:
  experiments/scripts/p30_run_step51k_contextual_carrier_support_object_extractor_design.py

output:
  outputs/p30/step51k-contextual-carrier-support-object-extractor-design-v1/

checks:
  5 / 5 passed

class:
  contextual_carrier_support_object_extractor_design_defined
```

Step 51L:

```text
runner:
  experiments/scripts/p30_run_step51l_context_metadata_availability_audit.py

output:
  outputs/p30/step51l-context-metadata-availability-audit-v1/

checks:
  5 / 5 passed

class:
  context_metadata_partially_available_not_normalized_for_contextual_extractor
```

Step 51M:

```text
runner:
  experiments/scripts/p30_run_step51m_context_sidecar_reconstruction_design.py

output:
  outputs/p30/step51m-context-sidecar-reconstruction-design-v1/

checks:
  5 / 5 passed

class:
  context_sidecar_reconstruction_design_defined
```

Step 51N:

```text
runner:
  experiments/scripts/p30_run_step51n_context_sidecar_reconstruction_dry_run.py

output:
  outputs/p30/step51n-context-sidecar-reconstruction-dry-run-v1/

checks:
  5 / 5 passed

class:
  context_sidecar_reconstruction_partial_future_capture_required

sidecars:
  built 4
  complete 0
```

Step 51O:

```text
runner:
  experiments/scripts/p30_run_step51o_minimal_context_capture_contract.py

output:
  outputs/p30/step51o-minimal-context-capture-contract-v1/

checks:
  5 / 5 passed

class:
  minimal_context_capture_contract_defined
```

Step 51P:

```text
runner:
  experiments/scripts/p30_run_step51p_sidecar_capture_implementation_feasibility.py

output:
  outputs/p30/step51p-sidecar-capture-implementation-feasibility-v1/

checks:
  5 / 5 passed

class:
  sidecar_capture_feasible_without_pde_logic_change
```

Step 51Q:

```text
runner:
  experiments/scripts/p30_run_step51q_reusable_context_sidecar_writer_skeleton.py

helper:
  experiments/scripts/p30_context_sidecar_writer.py

output:
  outputs/p30/step51q-reusable-context-sidecar-writer-skeleton-v1/

checks:
  5 / 5 passed

class:
  reusable_context_sidecar_writer_skeleton_validated
```

Step 51R:

```text
runner:
  experiments/scripts/p30_run_step51r_anchor_semantics_correction_classifier.py

output:
  outputs/p30/step51r-anchor-semantics-correction-classifier-v1/

checks:
  5 / 5 passed

class:
  authored_target_anchor_overconstraint_detected_corrected_to_declared_anchor_model
```

Step 51S:

```text
runner:
  experiments/scripts/p30_run_step51s_sidecar_schema_v11_anchor_role_update.py

output:
  outputs/p30/step51s-sidecar-schema-v11-anchor-role-update-v1/

checks:
  5 / 5 passed

contextual extractor admissible:
  2 / 4 sidecars

quality comparator admissible:
  0 / 4 sidecars
```

Step 51T:

```text
runner:
  experiments/scripts/p30_run_step51t_contextual_local_null_support_extractor_dry_run.py

output:
  outputs/p30/step51t-contextual-local-null-support-extractor-dry-run-v1/

checks:
  5 / 5 passed

extracted rows:
  2

support objects:
  2

A2 rows:
  0
```

Step 51U:

```text
runner:
  experiments/scripts/p30_run_step51u_contextual_a2_quality_boundary_classifier.py

output:
  outputs/p30/step51u-contextual-a2-quality-boundary-classifier-v1/

checks:
  5 / 5 passed

class:
  contextual_local_null_singleton_support_object_recurrent_in_sample

A-rung:
  A1_singleton_support_object
```

Step 51V:

```text
runner:
  experiments/scripts/p30_run_step51v_existing_dump_local_null_singleton_recurrence_audit.py

output:
  outputs/p30/step51v-existing-dump-local-null-singleton-recurrence-audit-v1/

checks:
  5 / 5 passed

completed rows:
  9

singleton rows:
  9

A2 rows:
  0
```

Step 51W:

```text
runner:
  experiments/scripts/p30_run_step51w_a1_singleton_support_class_integration.py

output:
  outputs/p30/step51w-a1-singleton-support-class-integration-v1/

checks:
  5 / 5 passed

class:
  recurrent_contextual_local_null_singleton_support

A-rung:
  A1r_recurrent_singleton_support
```

Step 51X:

```text
runner:
  experiments/scripts/p30_run_step51x_recurrent_singleton_quality_comparator_design.py

output:
  outputs/p30/step51x-recurrent-singleton-quality-comparator-design-v1/

checks:
  6 / 6 passed

class:
  recurrent_singleton_quality_comparator_design_defined
```

Step 51Y:

```text
runner:
  experiments/scripts/p30_run_step51y_a1_singleton_comparator_anchor_availability_audit.py

output:
  outputs/p30/step51y-a1-singleton-comparator-anchor-availability-audit-v1/

checks:
  6 / 6 passed

runs audited:
  9

rows with enough comparator roles:
  9
```

Step 51Z:

```text
runner:
  experiments/scripts/p30_run_step51z_a1_singleton_quality_comparator_offline_extraction.py

output:
  outputs/p30/step51z-a1-singleton-quality-comparator-offline-extraction-v1/

checks:
  6 / 6 passed

dominant quality class:
  comparator_dominant_singleton_family

row count:
  9 / 9
```

Step 51ZA:

```text
runner:
  experiments/scripts/p30_run_step51za_comparator_dominant_singleton_class_integration.py

output:
  outputs/p30/step51za-comparator-dominant-singleton-class-integration-v1/

checks:
  5 / 5 passed

class:
  proposal_peak_dominant_over_recurrent_local_null_singleton_support
```

Step 51ZB:

```text
runner:
  experiments/scripts/p30_run_step51zb_role_resolved_support_hierarchy_classifier.py

output:
  outputs/p30/step51zb-role-resolved-support-hierarchy-classifier-v1/

checks:
  6 / 6 passed

class:
  proposal_peak_corridor_dominant_support_hierarchy_with_secondary_local_null_singleton
```

Step 51ZC:

```text
runner:
  experiments/scripts/p30_run_step51zc_dominant_support_hierarchy_generator_reframe.py

output:
  outputs/p30/step51zc-dominant-support-hierarchy-generator-reframe-v1/

checks:
  5 / 5 passed

reframed generator object:
  role_resolved_support_hierarchy_generator_candidate

current rung:
  H2_comparator_dominant_support_hierarchy
```

Checklist:

```text
[x] Step 51A reviewed Step 49/50 through the value gate
[x] Step 51A classified the gap as endogenous support generator missing
[x] Step 51B defined generator classes rather than proxy metrics
[x] Step 51B rejected direct probe support translation as generator class
[x] Step 51C inventoried carrier ecology support functions
[x] Step 51C selected abundance_support as next audit function
[x] Step 51D audited P24-P30 for existing support-pool evidence
[x] Step 51D found candidate pool sources but no native abundance audit
[x] Step 51E defined the A0-A7 support-pool audit ladder
[x] Step 51F confirmed existing artifacts do not reach A2 object-level support-pool evidence
[x] Step 51G defined locked support-object extractor requirements
[x] Step 51H found existing dumps sufficient for an offline dry run
[x] Step 51I produced A2 dry-run candidates using a locked top-C island detector
[x] Step 51J demoted top-C islands as semantically generic
[x] Step 51K defined the contextual carrier support-object extractor design
[x] Step 51L found context metadata partially available but not normalized
[x] Step 51M defined the context sidecar reconstruction design
[x] Step 51N reconstructed partial sidecars and separated admissible context from future capture
[x] Step 51O defined the minimal context capture contract
[x] Step 51P confirmed sidecar capture is feasible without PDE logic changes
[x] Step 51Q validated the reusable sidecar writer skeleton
[x] Step 51R corrected authored-target anchor overconstraint
[x] Step 51S validated v1.1 declared-primary-anchor sidecars
[x] Step 51T extracted contextual local-null support objects from admissible rows
[x] Step 51U classified the observed boundary as A1 singleton support
[x] Step 51V found recurrent local-null singleton support across 9 / 9 existing 50AI rows
[x] Step 51W integrated recurrent contextual local-null singleton support as A1r
[x] Step 51X defined the A1 singleton quality comparator design
[x] Step 51Y found source-mask comparator anchors available for 9 / 9 rows
[x] Step 51Z classified the recurrent local-null singleton as comparator-dominant in 9 / 9 rows
[x] Step 51ZA integrated proposal-peak dominance over recurrent local-null singleton support
[x] Step 51ZB classified the role-resolved proposal-peak/corridor/local-null hierarchy
[x] Step 51ZC reframed the generator object as a role-resolved support hierarchy candidate
[x] CUDA remains method-gated, not prohibited
```

Step 51ZD:

```text
runner:
  experiments/scripts/p30_run_step51zd_existing_role_hierarchy_recurrence_audit.py

output:
  outputs/p30/step51zd-existing-role-hierarchy-recurrence-audit-v1/

checks:
  6 / 6 passed

class:
  role_resolved_support_hierarchy_recurrent_beyond_50ai

recurrent families:
  50AI
  50AO
  50AP
```

Step 51ZE:

```text
runner:
  experiments/scripts/p30_run_step51ze_role_hierarchy_function_relevance_classifier.py

output:
  outputs/p30/step51ze-role-hierarchy-function-relevance-classifier-v1/

checks:
  5 / 5 passed

class:
  recurring_support_hierarchy_is_substrate_not_sufficient_function_solution
```

Step 51ZF:

```text
runner:
  experiments/scripts/p30_run_step51zf_conditioned_support_hierarchy_taxonomy.py

output:
  outputs/p30/step51zf-conditioned-support-hierarchy-taxonomy-v1/

checks:
  5 / 5 passed

class:
  conditioned_support_hierarchy_taxonomy_defined

axes:
  H_mode
  G_topology
  T_phase
  S_exact_state
  L_load_family
  F_function
```

Step 51ZG:

```text
runner:
  experiments/scripts/p30_run_step51zg_existing_conditioning_axis_evidence_matrix.py

output:
  outputs/p30/step51zg-existing-conditioning-axis-evidence-matrix-v1/

checks:
  5 / 5 passed

class:
  multi_axis_conditioned_support_hierarchy_required

primary discriminant axes:
  G_topology
  T_phase
```

Step 51ZH:

```text
runner:
  experiments/scripts/p30_run_step51zh_minimal_conditioned_hierarchy_discriminant_design.py

output:
  outputs/p30/step51zh-minimal-conditioned-hierarchy-discriminant-design-v1/

checks:
  6 / 6 passed

class:
  minimal_phase_topology_conditioned_hierarchy_discriminant_defined
```

Step 51ZI:

```text
runner:
  experiments/scripts/p30_run_step51zi_existing_phase_topology_discriminant_classifier.py

output:
  outputs/p30/step51zi-existing-phase-topology-discriminant-classifier-v1/

checks:
  6 / 6 passed

class:
  topology_first_phase_second_conditioned_hierarchy_boundary

family classes:
  50AI: conditioned_hierarchy_components_available_but_phase_decoupled
  50AO: conditioned_hierarchy_weak_component_surface
  50AP: conditioned_hierarchy_near_or_selector_component_without_alignment
```

Step 51ZJ:

```text
runner:
  experiments/scripts/p30_run_step51zj_two_stage_conditioned_hierarchy_class_integration.py

output:
  outputs/p30/step51zj-two-stage-conditioned-hierarchy-class-integration-v1/

checks:
  6 / 6 passed

class:
  two_stage_conditioned_support_hierarchy_boundary
```

Step 51ZK:

```text
runner:
  experiments/scripts/p30_run_step51zk_fixed_two_stage_validation_question_design.py

output:
  outputs/p30/step51zk-fixed-two-stage-validation-question-design-v1/

checks:
  7 / 7 passed

class:
  fixed_two_stage_conditioned_hierarchy_validation_question_defined

maximum future capture if needed:
  2 fixed topology anchors x 3 fixed phase windows = 6 rows
```

Step 51ZL:

```text
runner:
  experiments/scripts/p30_run_step51zl_step51_arc_retrospective_and_method_update.py

output:
  outputs/p30/step51zl-step51-arc-retrospective-and-method-update-v1/

checks:
  5 / 5 passed

class:
  classification_to_conditioned_support_generator_method_update
```

Step 51ZM:

```text
runner:
  experiments/scripts/p30_run_step51zm_method_paper_integration_audit.py

output:
  outputs/p30/step51zm-method-paper-integration-audit-v1/

checks:
  9 / 9 passed

class:
  step51_conditioned_support_method_integration_recorded
```

Step 51ZN:

```text
runner:
  experiments/scripts/p30_run_step51zn_fixed_validation_decision.py

output:
  outputs/p30/step51zn-fixed-validation-decision-v1/

checks:
  7 / 7 passed

class:
  fixed_two_stage_conditioned_validation_approved_as_bounded_method_test

decision:
  run_fixed_validation_next_but_do_not_expand_panel
```

Step 51ZO:

```text
runner:
  experiments/scripts/p30_run_step51zo_fixed_two_stage_existing_row_validation.py

output:
  outputs/p30/step51zo-fixed-two-stage-existing-row-validation-v1/

checks:
  7 / 7 passed

class:
  existing_rows_validate_topology_gate_and_phase_split_without_alignment

topology A:
  topology_components_available_but_phase_decoupled

topology B:
  topology_weak_or_field_component_without_selector_phase
```

Step 51ZP:

```text
runner:
  experiments/scripts/p30_run_step51zp_step51_closure_fixed_capture_need_classifier.py

output:
  outputs/p30/step51zp-step51-closure-fixed-capture-need-classifier-v1/

checks:
  6 / 6 passed

class:
  step51_closes_as_conditioned_support_boundary_not_generator

fixed capture decision:
  do_not_rerun_same_fixed_surface_now
```

Extended checklist:

```text
[x] Step 51ZD found the role-resolved hierarchy recurrent beyond 50AI
[x] Step 51ZD kept the result non-promoting and recurrence-only
[x] Step 51ZE classified the recurring hierarchy as substrate, not sufficient function solution
[x] Step 51ZF defined conditioned hierarchy axes before any validation run
[x] Step 51ZG identified topology and phase as the strongest current conditioning axes
[x] Step 51ZH fixed a minimal 2 x 3 discriminant design
[x] Step 51ZI classified existing rows as topology-first, phase-second boundary evidence
[x] Step 51ZJ integrated the current object as a two-stage conditioned support hierarchy boundary
[x] Step 51ZK bounded any future CUDA validation to six fixed rows
[x] Step 51ZL recorded the method update: classification must create reusable evidence objects
[x] Step 51ZM recorded the conditioned support result across the P30 method docs
[x] Step 51ZN approved the fixed validation as method-bearing, not search
[x] Step 51ZO reused existing rows first and validated the topology gate / phase split boundary
[x] Step 51ZP closed Step 51 as a conditioned support boundary, not a generator
```

Current Step 51 interpretation:

```text
Reclassification was useful here because it changed the evidence object.

It did not stop at:
  local-null singleton support

It moved through:
  quality comparison
  role-resolved hierarchy
  recurrence beyond one family
  function relevance check
  topology/phase conditioning
  fixed validation design

The closed Step 51 discovery object is:
  two_stage_conditioned_support_hierarchy_boundary

This is not yet a support solution or naturalization. It is a reusable
conditioned substrate class. Re-running the same fixed surface is not expected
to add understanding; the next object is a generator design that tries to make
the separated components co-available.
```

Next defined step:

```text
Step 52A - Component-Availability Generator Design

mode:
  analysis_only_design

question:
  What topology or regime function could naturally make field, near-overlap,
  and selector components co-available before any validation run?

cuda gate:
  No CUDA until the generator function and reusable object are defined.
```

### Step 52A-52H - Component-Availability Generator Boundary

Step 52 begins after Step 51 closed as a conditioned support hierarchy
boundary. The new object is not the local-null singleton, the role hierarchy,
or another fixed topology/phase validation. The new object is the generator
function that could make separated components co-available.

Step 52A:

```text
runner:
  experiments/scripts/p30_run_step52a_component_availability_generator_design.py

output:
  outputs/p30/step52a-component-availability-generator-design-v1/

checks:
  6 / 6 passed

class:
  component_availability_generator_design_defined

ladder:
  CA0 separated components
  CA1 two-component coavailability
  CA2 three-component coavailability
  CA3 aligned component candidate
  CA4 recurrent component availability
  CA5 native component availability pool
```

CA1 / CA2 interpretation before Step 52I:

```text
CA1:
  a bridge state.
  Two relevant components are coavailable, but selector competence is not yet
  complete.

CA2:
  a stronger component-availability state.
  Field/near support, bridge context, and selector competence are coavailable
  enough to ask about alignment or consequence.
```

Step 52 components:

```text
field / near-field support
near-overlap or bridge support
selector competence
```

Step 52B reused existing rows before CUDA:

```text
runner:
  experiments/scripts/p30_run_step52b_existing_component_retention_acceleration_audit.py

output:
  outputs/p30/step52b-existing-component-retention-acceleration-audit-v1/

checks:
  6 / 6 passed

class:
  two_component_coavailability_precursor_present

highest rung:
  CA1_two_component_coavailability

best CA1 cell:
  50AI_core0482_ring6_s00475
  step 190
  field_focus_fraction 0.865467546
  selector_fraction 1.05684101
  selector_competent false
```

Step 52C-52D defined and feasibility-checked one fixed contrast:

```text
52C class:
  phase_retention_fixed_generator_contrast_defined

52D class:
  fixed_phase_retention_contrast_feasible_without_pde_change

claim boundary:
  no v22 PDE logic change
  no local C/polarity probe
  no split feedback
  no post-split explicit C delta
  max two prepare rows
  fixed phase cells 160 / 190 / 280
```

Step 52E ran the fixed CUDA contrast:

```text
runner:
  experiments/scripts/p30_run_step52e_fixed_phase_retention_contrast.py

launcher:
  experiments/scripts/p30_run_step50_cuda_launcher.py 52e

output:
  outputs/p30/step52e-fixed-phase-retention-contrast-v1/

checks:
  6 / 6 passed

class:
  component_availability_collapsed

baseline:
  CA1 bridge reproduced at step 190
  field_focus_fraction 0.865467546
  selector_fraction 1.05684101

retention contrast:
  CA1 cells 0
  CA2 cells 0
  fixed phase cells missing from classified prepare surface
```

Step 52F classified what changed:

```text
runner:
  experiments/scripts/p30_run_step52f_fixed_contrast_outcome_classifier.py

output:
  outputs/p30/step52f-fixed-contrast-outcome-classifier-v1/

checks:
  6 / 6 passed

class:
  retention_support_ejects_surface_to_early_field_rich_selector_weak_state
```

This is the important result: the retention support did not almost work. It
changed the prepare ecology. The classified surface moved into very early
field-rich, selector-weak rows at steps 1 and 10, while the mature CA1/selector
surface was absent.

Step 52G added the guardrail:

```text
runner:
  experiments/scripts/p30_run_step52g_surface_preserving_generator_criterion.py

output:
  outputs/p30/step52g-surface-preserving-generator-criterion-v1/

checks:
  6 / 6 passed

class:
  surface_preserving_generator_criterion_defined_current_retention_rejected

current generator class:
  SP0_surface_ejecting_support
```

Step 52H reframed the next generator function:

```text
runner:
  experiments/scripts/p30_run_step52h_ca1_preserving_generator_reframing.py

output:
  outputs/p30/step52h-ca1-preserving-generator-reframing-v1/

checks:
  6 / 6 passed

class:
  ca1_preserving_selector_resolution_generator_reframed

preferred next function:
  surface_preserving_selector_resolution_advance
```

Baseline phase curve:

```text
step 160:
  field present, selector weak

step 190:
  CA1 bridge present
  selector score coavailable
  selector not yet competent

step 280:
  selector competent
  field support weakened
```

Current implication:

```text
The next CUDA step should not be a broad field-retention or body-support dose
panel. A generator must first preserve the CA1 bridge. The next bounded object
is a surface-preserving selector-resolution contrast: can selector competence
arrive while the CA1 bridge is still present?
```

Method checkpoint before Step 52I:

```text
Step 50:
  exposed the proxy-localization trap.

Step 51:
  recovered a reusable conditioned support boundary.

Step 52:
  used that boundary to define component availability and reject a generator
  that destroyed the very surface it was meant to lift.
```

Guard for 52I and beyond:

```text
Do not improve a proxy by destroying the surface.
Preserve CA1 first.
Only then ask whether a component can be lifted.
```

### Step 52I-52R - Dynamic Surface and Protected RC-Cadence Boundary

Step 52I decomposed the CA1 bridge before allowing another run. The locked
baseline CA1 row at step 190 had field support and selector score coavailable,
but it was not selector-competent:

```text
field_focus_fraction:
  0.865467546

selector_fraction:
  1.056841010

missing selector axes:
  bounded_amplitude
  lobe_separation
  signed_balance
```

52I therefore allowed exactly one surface-preserving contrast:

```text
52J_existing_shoulder_selector_resolution_shift

same exact-C0 / ring6 / cap30 surface
no retention ring
same total dose
small core-to-existing-shoulder reweighting
```

52J ran that single CUDA row and classified the result:

```text
runner:
  experiments/scripts/p30_run_step52j_surface_preserving_selector_resolution_contrast.py

output:
  outputs/p30/step52j-surface-preserving-selector-resolution-contrast-v1/

checks:
  6 / 6 passed

class:
  surface_not_preserved_or_component_collapsed

prepare candidate count:
  0

bridge CA1 rows:
  0

bridge CA2 rows:
  0
```

52K made the methodological point explicit:

```text
class:
  static_surface_preservation_without_dynamic_ca1_preservation
```

Preserving the mask/support footprint is not enough. CA1 is a dynamic surface:
support footprint, internal mass distribution, temporal-field state, and
seedable prepare eligibility must survive together.

52L decomposed the invariants:

```text
I0 static support footprint
I1 mass distribution within surface
I2 no broad body support
I3 temporal maturation phase
I4 seedable prepare surface
```

This rejects both earlier generator classes:

```text
broad body retention:
  rejected as retention_support_ejects_surface_to_early_field_rich_selector_weak_state

core-to-existing-shoulder reweighting:
  rejected as static_surface_preservation_without_dynamic_ca1_preservation
```

52M then audited the native baseline path:

```text
class:
  native_ca1_to_selector_temporal_mismatch

CA1 bridge steps:
  190

selector competent steps:
  280, 290, 300, 310, 320
```

The system already expresses both parts, but not in overlap. Field/near support
is available before and around CA1; selector competence appears only later
after field support has weakened. This changed the next object from support
addition to phase/timescale composition.

52N and 52O initially considered v22 timescale controls and selected
`domain_adapt_interval` as a clean-looking candidate. 52P corrected that
before CUDA:

```text
class:
  domain_cadence_contrast_rejected_by_rc_regime_boundary

verdict:
  step52p_domain_cadence_contrast_rejected_before_cuda_non_promoting
```

Reason:

```text
Domain adaptation cadence is not a neutral clock.
It is part of how v22 responds to pressure, bifurcation-like surfaces,
sparks, splits, and identity-related event handling.
Slowing it would make the run less RC-like and more dissipative.
```

52Q recorded the protected-cadence boundary:

```text
class:
  rc_cadence_protected_timescale_boundary
```

Therefore Step 52 does not proceed by slowing the domain cadence. The correct
same-regime object is the event-phase relation under the protected cadence.

52R audited that relation in the locked baseline:

```text
runner:
  experiments/scripts/p30_run_step52r_same_cadence_event_phase_audit.py

output:
  outputs/p30/step52r-same-cadence-event-phase-audit-v1/

checks:
  6 / 6 passed

class:
  same_cadence_two_band_event_phase_split
```

Observed split-eligible bands:

```text
step 70:
  isolated early eligibility

steps 150-190:
  pre-update CA1 seedable band
  includes CA1 at step 190
  selector competence absent

steps 200-250:
  post-update seedability gap
  split reason: seedable_not_positive

steps 260-320:
  late selector seedable band
  selector competence from 280 onward
  field support weakened
```

Current Step 52 interpretation:

```text
The problem is not missing support mass.
It is not solved by slowing the RC cadence.
The locked regime contains two useful event bands separated by a seedability
gap. The next generator question is same-cadence event-band coupling.
```

Next defined step:

```text
Step 52S - Same-Cadence Event-Band Coupling Generator Design

mode:
  analysis_only_design

question:
  How could a generator couple the pre-update CA1 seedable band with the late
  selector seedable band without changing protected cadence, support mass, or
  v22 PDE logic?
```

52S refined the coupling question:

```text
runner:
  experiments/scripts/p30_run_step52s_same_cadence_event_band_coupling_design.py

output:
  outputs/p30/step52s-same-cadence-event-band-coupling-design-v1/

checks:
  6 / 6 passed

class:
  same_cadence_post_update_ca1_reformation_generator_defined
```

Rejected generator routes:

```text
old_ca1_carry_forward:
  rejected because it repeats retention/carrying logic

early_selector_maturation_inside_150_190_band:
  secondary because it risks selector-score optimization

late_band_field_lift_by_support_mass:
  rejected because it repeats the support-mass trap
```

Preferred generator:

```text
same_cadence_post_update_ca1_reformation
```

Meaning:

```text
Do not carry the old CA1 across the gap.
Ask whether a CA1-like bridge can reform inside the late selector band where
selector competence is already native.
```

52T audited that late band:

```text
runner:
  experiments/scripts/p30_run_step52t_late_band_ca1_reformation_precursor_audit.py

output:
  outputs/p30/step52t-late-band-ca1-reformation-precursor-audit-v1/

checks:
  6 / 6 passed

class:
  late_selector_band_subthreshold_field_bridge_residual

late band:
  steps 260-320

selector competent:
  steps 280-320

field_focus_fraction range:
  0.541716355 - 0.565983451
```

52T interpretation:

```text
The late selector band is not field-empty.
It carries a stable subthreshold field residual while selector competence is
native.

The missing object is late-band field/near bridge re-concentration, not
selector lift.
```

Next defined step:

```text
Step 52U - Late-Band Field Re-Concentration Generator Design

mode:
  analysis_only_design

question:
  How can a generator move from the observed subthreshold late-band field
  residual to a CA1-like bridge without support mass, cadence slowing, or
  selector-score tuning?
```

52U-52Z continued the pattern-learning branch without CUDA.

52U defined a re-concentration ladder:

```text
R0 late_residual_only
R1 localized_residual_carrier
R2 transport_aligned_residual
R3 event_band_reconcentration_precursor
R4 late_band_ca1_reformation_candidate
```

52V audited existing C/J/gradC fields:

```text
runner:
  experiments/scripts/p30_run_step52v_late_band_residual_localization_transport_audit.py

output:
  outputs/p30/step52v-late-band-residual-localization-transport-audit-v1/

checks:
  6 / 6 passed

class:
  localized_expanding_residual_carrier_not_reconcentrating

support fraction delta 260 -> 320:
  -0.108662564

near-ring fraction delta 260 -> 320:
  +0.106050248
```

Interpretation:

```text
The residual remains local to the support neighborhood, but it is expanding
rather than re-concentrating. The support peak grows, so this is not empty
dissipation; it is an expanding local carrier residual.
```

52W classified the mechanism:

```text
runner:
  experiments/scripts/p30_run_step52w_late_band_residual_mechanism_classifier.py

output:
  outputs/p30/step52w-late-band-residual-mechanism-classifier-v1/

checks:
  6 / 6 passed

class:
  late_band_carrier_expansion_requires_containment_boundary
```

This rejects three readings:

```text
almost_ca1_by_peak_growth:
  rejected because support fraction falls while near-ring mass rises

diffuse_background_decay:
  rejected because the residual remains local

selector_lift_problem:
  rejected because selector competence is already native
```

52X audited edge/boundary fields:

```text
runner:
  experiments/scripts/p30_run_step52x_late_band_containment_boundary_precursor_audit.py

output:
  outputs/p30/step52x-late-band-containment-boundary-precursor-audit-v1/

checks:
  6 / 6 passed

class:
  weak_edge_boundary_precursor_without_containment
```

Interpretation:

```text
The carrier edge has a weak native boundary signature: edge gradients and
K-trace are elevated. But the boundary does not contain the residual; outside
edge gradient contrast declines while the carrier expands into the near ring.
```

52Y rejected the unsafe generator routes:

```text
support_mass_boundary_lift:
  rejected

selector_score_tuning:
  rejected

domain_cadence_slowing:
  rejected

static_edge_geometry_edit:
  deferred high risk
```

Preferred feasibility object:

```text
late_band_c_initialized_same_regime_continuation
```

52Z prepared that feasibility artifact:

```text
runner:
  experiments/scripts/p30_run_step52z_late_band_c_initialized_continuation_feasibility.py

output:
  outputs/p30/step52z-late-band-c-initialized-continuation-feasibility-v1/

checks:
  6 / 6 passed

class:
  late_band_c_initialized_continuation_feasible_not_run

exported C0 candidates:
  step 280
  step 300

CUDA:
  not executed
```

Claim boundary:

```text
replay_authority:
  C_initialized_replay_only

not:
  native snapshot restore
  operator runtime restore
  domain/homeostat dynamic restore
  random-state restore
  identity tensor restore
  deterministic exact replay
```

Current Step 52 pattern:

```text
Do not preserve the old object by force.
Do not lift a scalar.
Observe whether a native event-band residual carries enough structure to
continue and regenerate a containment/bridge function under the same regime.
```

Next bounded optional step:

```text
Step 52ZA - Two-Row Late-Band C-Initialized Continuation Validation

mode:
  bounded_cuda_optional

rows:
  step280 C0
  step300 C0

classification target:
  containment
  CA1-like reformation
  further carrier expansion

claim ceiling:
  C-initialized continuation only
```

52ZA-52ZH closed the C-initialized continuation branch.

52ZA ran the two bounded CUDA rows:

```text
runner:
  experiments/scripts/p30_run_step52za_late_band_c_initialized_continuation_validation.py

launcher:
  experiments/scripts/p30_run_step50_cuda_launcher.py 52za

output:
  outputs/p30/step52za-late-band-c-initialized-continuation-validation-v1/

rows:
  52Z step280 C0
  52Z step300 C0

checks:
  6 / 6 passed

class:
  cinit_high_surface_reset_below_background_floor
```

Corrected 52ZA metrics:

```text
step280 source peak:
  0.666111708

step280 first continuation dump peak:
  0.259842962

step280 source high pixels above 0.45:
  590

step280 first dump high pixels above 0.45:
  0

step300 source peak:
  0.698698282

step300 first continuation dump peak:
  0.274045765

step300 source high pixels above 0.45:
  687

step300 first dump high pixels above 0.45:
  0
```

52ZB classified the outcome:

```text
runner:
  experiments/scripts/p30_run_step52zb_c_initialized_continuation_outcome_classifier.py

output:
  outputs/p30/step52zb-c-initialized-continuation-outcome-classifier-v1/

class:
  c_only_replay_loses_late_surface_context
```

52ZC compared source runtime context against the first continuation dump:

```text
runner:
  experiments/scripts/p30_run_step52zc_runtime_context_dependency_contrast.py

output:
  outputs/p30/step52zc-runtime-context-dependency-contrast-v1/

class:
  late_surface_c_scalar_and_runtime_context_dependent

mean C peak ratio:
  0.391156248

mean C mass ratio:
  0.384615551

mean support J ratio:
  16.929453686

mean support grad ratio:
  0.452336817

mean support K-trace ratio:
  0.256629113

mean support readback-trace ratio:
  368.524581558
```

52ZD reframed the naturalization object:

```text
runner:
  experiments/scripts/p30_run_step52zd_coupled_context_naturalization_reframing.py

output:
  outputs/p30/step52zd-coupled-context-naturalization-reframing-v1/

class:
  naturalization_object_is_live_coupled_context_generation
```

52ZE rejected static coupled-context matching:

```text
runner:
  experiments/scripts/p30_run_step52ze_native_coupled_context_recurrence_audit.py

output:
  outputs/p30/step52ze-native-coupled-context-recurrence-audit-v1/

class:
  coupled_context_signature_too_broad_not_recurrence_discriminant
```

52ZF selected the transition-discriminant correction:

```text
runner:
  experiments/scripts/p30_run_step52zf_context_generation_branch_decision.py

output:
  outputs/p30/step52zf-context-generation-branch-decision-v1/

class:
  static_context_matching_rejected_transition_discriminant_required
```

52ZG then rejected first-difference transition matching as still too broad:

```text
runner:
  experiments/scripts/p30_run_step52zg_coupled_context_transition_discriminant_audit.py

output:
  outputs/p30/step52zg-coupled-context-transition-discriminant-audit-v1/

class:
  transition_signature_still_too_broad

transition match fraction:
  0.774647887
```

52ZH closed Step 52:

```text
runner:
  experiments/scripts/p30_run_step52zh_step52_closure_and_method_update.py

output:
  outputs/p30/step52zh-step52-closure-and-method-update-v1/

class:
  step52_closed_selective_event_local_generator_missing
```

Step 52 closure:

```text
closed:
  scalar C snapshot continuation
  static coupled-context signature
  first-difference transition signature

retained missing object:
  selective_event_local_coupled_context_generator
```

Method boundary:

```text
Do not cultivate the proxy.
Cultivate the function.

For this property, the function is not C preservation.
It is native event-local generation of the coupled C/flux/operator/readback
context that makes the late-band surface meaningful.
```

## Step 53 - Selective Event-Local Generator Search

Step 53 starts from the Step 52 closure:

```text
missing object:
  selective_event_local_coupled_context_generator

entry rule:
  analysis first
  no CUDA until an event-local generator class exists
```

53A inventoried endogenous event surfaces in the existing 52E native run:

```text
runner:
  experiments/scripts/p30_run_step53a_event_local_generator_surface_inventory.py

output:
  outputs/p30/step53a-event-local-generator-surface-inventory-v1/

checks:
  6 / 6

class:
  event_local_generator_surface_candidates_found

candidate surfaces:
  domain_homeostat_update
  split_eligibility_onset
```

53A surface notes:

```text
domain_homeostat_update:
  steps 50, 100, 150, 200, 250, 300, 350
  max context-change norm 0.532190367
  CA1 overlap 150
  late overlap 300

split_eligibility_onset:
  steps 70, 150, 260
  max context-change norm 0.175828306
  CA1 overlap 150
  late overlap 260
```

53B tested the candidates against neighboring non-event controls:

```text
runner:
  experiments/scripts/p30_run_step53b_event_local_coupled_context_discriminant.py

output:
  outputs/p30/step53b-event-local-coupled-context-discriminant-v1/

checks:
  6 / 6

class:
  event_local_discriminant_candidate_found
```

53B results:

```text
domain_homeostat_update:
  row class:
    periodic_event_surface_discriminant_candidate_needs_composition

  event/control context-change ratio:
    2.112309044

split_eligibility_onset:
  row class:
    event_surface_discriminant_candidate

  event/control context-change ratio:
    1.635678803
```

Interpretation:

```text
Domain update is strong but periodic.
Split-eligibility onset is the first single event-local discriminant.
Neither should become a proxy target.
```

53C reframed the object as a composite role model:

```text
runner:
  experiments/scripts/p30_run_step53c_composite_event_local_generator_reframing.py

output:
  outputs/p30/step53c-composite-event-local-generator-reframing-v1/

class:
  split_onset_discriminant_with_domain_cadence_context
```

53D role-resolved the split-onset windows:

```text
runner:
  experiments/scripts/p30_run_step53d_role_resolved_split_onset_window_audit.py

output:
  outputs/p30/step53d-role-resolved-split-onset-window-audit-v1/

class:
  role_resolved_split_onset_composite_generator_candidates
```

53D roles:

```text
step 70:
  isolated_early_split_onset_context_discriminant_not_generator

step 150:
  domain_aligned_ca1_band_entry_candidate

step 260:
  late_postgap_split_onset_to_closure_recoupling_candidate
```

Key 53D observations:

```text
step 70:
  eligible group length 1
  no closure birth within +70
  rejected as isolated early discriminant

step 150:
  domain update at onset
  eligible group 150-190
  closure birth at 198
  classified as CA1-band entry candidate

step 260:
  eligible group 260-320
  closure births at 276 and 324
  classified as late post-gap recoupling candidate
```

53E defined the minimal validation contract:

```text
runner:
  experiments/scripts/p30_run_step53e_composite_generator_minimal_test_design.py

output:
  outputs/p30/step53e-composite-generator-minimal-test-design-v1/

class:
  minimal_role_taxonomy_validation_contract_defined
```

53F ran the gated CUDA replication:

```text
Step 53F - Fixed Role-Taxonomy Replication

mode:
  bounded_cuda_gated

object:
  role_resolved_composite_event_local_generator

not object:
  maximize split eligibility
  maximize domain update effect
  maximize context-change norm
  continue C snapshots
  tune support mass

output:
  outputs/p30/step53f-fixed-role-taxonomy-replication-v1/

class:
  fixed_role_taxonomy_reproduced_singleton
```

53F result:

```text
seed 2741:
  full 70/150/260 role taxonomy reproduced

seed 2742:
  split-onset surface absent

seed 2743:
  early/unresolved split-onset surface only
```

53G classified this as:

```text
exact_seed_singleton_taxonomy_with_cross_seed_role_loss
```

53H located two role-loss boundaries:

```text
seed 2742:
  split_onset_availability_loss

seed 2743:
  post_early_domain_late_composition_loss
```

53I then reclassified the useful part of the result:

```text
class:
  split_marker_demoted_context_role_sequence_candidate

interpretation:
  split eligibility is a marker, not the whole generator.
  seed 2742 loses the split marker but retains domain/late context-role
  markers.
```

53J ran that gated CUDA extension:

```text
Step 53J - Fixed Context-Role Availability Gate

mode:
  bounded_cuda_gated

purpose:
  run a small fixed-seed extension of the same baseline regime and classify
  context-role availability directly, with split eligibility recorded only as
  a marker.

output:
  outputs/p30/step53j-fixed-context-role-availability-gate-v1/

class:
  fixed_context_role_not_available_in_extension_rows
```

53K classified the five-row context-role ecology:

```text
class:
  partial_late_context_ecology_domain_composition_bottleneck

counts:
  full sequence rows: 2 / 5
  domain role rows: 2 / 5
  late role rows: 3 / 5
```

53L located the current composition boundary:

```text
class:
  domain_step_support_to_near_transport_selects_full_context_sequence

full-sequence domain near-delta mean:
  0.057114682

non-full domain near-delta mean:
  0.002625082

full-sequence domain support-delta mean:
  -0.052359968

non-full domain support-delta mean:
  0.024679937
```

Current next design step:

```text
Step 53M - Domain-Transport Native Generator Design

mode:
  analysis_design_before_cuda

purpose:
  define a bounded way to ask whether the regime can generate the domain-step
  support-to-near transport precondition natively, without turning it into
  another local proxy optimization.
```

53M-53V completed that bounded continuation:

```text
53M:
  domain_transport_native_generator_design_defined

53N:
  pre_domain_selector_candidate_found_small_n
  top feature: step140__near_fraction_of_high_structured_mass

53O:
  pre_domain_near_carrier_selector_coherent_small_n

53P:
  pre_domain_selector_available_but_not_sufficient

53Q:
  pre_domain_selector_available_but_release_bottlenecked

53R:
  native_generator_object_reframed_to_selector_plus_domain_release

53S:
  pre_domain_support_reservoir_selects_domain_release_small_n
  top feature: step120__support_fraction_of_high_structured_mass

53T:
  selector_reservoir_composition_selects_release_small_n

53U:
  selector_reservoir_composition_specific_but_rare

53V:
  step53_closed_rare_selector_reservoir_composition_diagnostic
```

Final Step 53 object:

```text
near-carrier presence
plus pre-domain support reservoir
selects domain-step support release
```

Availability boundary:

```text
release rows:
  2 / 8

status:
  specific diagnostic, not native generator
  non-promoting
```

Next arc:

```text
Step 54A - Selector-Reservoir Co-Availability Generator Design

mode:
  analysis_first

purpose:
  ask what regime structure generates near-carrier presence and support
  reservoir together, rather than searching seeds or optimizing either
  component alone.
```

54A-54T completed the co-availability continuation:

```text
54A:
  selector_reservoir_coavailability_generator_design_defined

54B:
  early_c3_coavailability_by_step120_selects_release_small_n

54E:
  early_support_near_route_conjunction_selects_release_small_n

54F:
  early_route_not_available_in_extension_rows

54G:
  early_route_timing_shifted_c3_release_singleton

54H:
  flexible_route_window_selects_c3_release_small_n

54I:
  flexible_route_specific_but_low_abundance_boundary

54K:
  reservoir_origin_resolved_near_route_origin_unresolved

54L:
  near_route_window_lift_selects_flexible_route_small_n

54M:
  support_bias_accompanies_near_lift_not_selective_driver

54P:
  inner_near_capture_magnitude_selects_route_support_bias_not_selector

54R:
  inner_near_capture_specific_low_availability_cuda_gate_justified

54S:
  inner_near_capture_not_recurrent_in_gate

54T:
  inner_near_capture_specific_but_not_available_in_fresh_gate
```

Step 54 retained object:

```text
endogenous_inner_near_capture_under_support_biased_substrate
```

Fresh fixed gate:

```text
seeds:
  2752 / 2753 / 2754

ladder counts:
  N0_support_bias_only: 1
  N1_weak_or_subthreshold_inner_near_lift: 2
```

Step 54 status:

```text
diagnostic ladder successful
naturalization not shown
fixed baseline availability failed
non-promoting
```

Next arc:

```text
Step 55A - Natural Inner-Near Capture Regime Design

mode:
  analysis_only_first

purpose:
  ask what regime or geometry could make inner-near capture endogenous,
  without explicit probe support and without turning capture magnitude into a
  threshold-tuning target.
```

55A has been created:

```text
output:
  outputs/p30/step55a-natural-inner-near-capture-regime-design-v1/

class:
  natural_inner_near_capture_regime_design_defined
```

Candidate axes:

```text
interface_capture_geometry
pre_domain_phase_alignment
local_gradient_or_flux_orientation
support_body_release_shape
```

Next:

```text
Step 55B - Capture-Function Axis Selection

mode:
  analysis_only

purpose:
  choose one reusable capture-generating function to test and define the
  smallest classification gate before any CUDA run.
```

Step 55B-56L completed the capture-function continuation.

Main results:

```text
55B:
  local_gradient_flux_orientation_axis_selected

55F:
  orientation_turn_demoted_to_maturation_axis_not_generator_gate

55H:
  oriented_material_coupling_wider_margin_capture_boundary_candidate

55M:
  outward_j_turn_not_sufficient_material_coupling_required

55N:
  turn_material_coformation_boundary_supported_generator_unresolved

55Q:
  lip_induces_turn_by_depleting_material_floor

55R:
  material_retaining_turn_formation_constraints_defined

56C:
  lip_family_demoted_static_geometry_not_material_retaining_turn_generator

56E:
  global_event_phase_telemetry_demoted_local_field_phase_needed

56J:
  post90_material_recovery_reusable_local_phase_classifier

56L:
  post90_recovery_reusable_classifier_without_pre90_generator_handle
```

Reusable classifier found:

```text
post90_material_recovery:
  step90 inner-near material floor is present
  and local J_outward recovers from step90 to step95
```

Backtest:

```text
surface:
  full 17-row 55M surface

selected rows:
  3

false positives:
  0

false negatives:
  0
```

Important demotions:

```text
orientation gain alone:
  false-positive on fresh gate

static inner-lip family:
  shoulder-funded lip creates turn by spending material
  core-funded lip loses the route

global event telemetry:
  not discriminative for the local coformation boundary

positive local turn integral:
  TM1 material-only control has enough positive pulse mass but not net
  post90 recovery
```

Current status:

```text
specific reusable local phase classifier found
pre90 / at90 scalar precursor not found
generator handle unresolved
naturalization not shown
non-promoting
```

Method update:

```text
Step 47-56 exposed a second methodological failure mode.

Prediction-first tuning was replaced by observation-first classification, but
forward classification can still become thin:

  observe -> classify -> derive the next object -> keep moving forward

without asking whether the new classifier reorganizes older evidence.

The correction is a bounded integration gate, not endless retrospective.
Only reuse-grade classifiers trigger historical backcast.
```

Reuse-grade criteria:

```text
1. separates more than one row or class;
2. has explicit controls or near misses;
3. is not only an endpoint scalar;
4. changes the interpretation of old failures;
5. suggests a generator question.
```

Step 56J reaches reuse grade:

```text
post90_material_recovery:
  full 17-row 55M backtest passes
  selected rows: 3
  false positives: 0
  false negatives: 0
```

Revised next:

```text
Step 57A - Post90 Recovery Evidence Integration Plan

mode:
  analysis_first

purpose:
  define the bounded historical slice where post90 material recovery can be
  applied to older P30/P29-relevant rows.
```

Required by 57A:

```text
required telemetry:
  field dumps with C and J around steps 90 and 95;
  known endpoint / ladder class;
  regime metadata sufficient to avoid mixing incompatible envelopes.

sample classes:
  likely positives;
  near misses;
  active/local/control rows;
  limited regime contrasts.

stopping rules:
  stop if telemetry is absent;
  stop if the classifier fails outside its source surface;
  stop if it defines a generator question;
  stop after the fixed evidence slice.
```

57A should decide whether 57B is:

```text
targeted historical backcast
```

or:

```text
bounded step90 boundary interrogation from the TM1 material-only row.
```

Step 57A-I completed the bounded integration arc.

Artifacts:

```text
57A:
  experiments/scripts/p30_run_step57a_post90_recovery_evidence_integration_plan.py
  outputs/p30/step57a-post90-recovery-evidence-integration-plan-v1/

57B:
  experiments/scripts/p30_run_step57b_targeted_historical_backcast.py
  outputs/p30/step57b-targeted-historical-backcast-v1/

57C:
  experiments/scripts/p30_run_step57c_historical_candidate_integration_classifier.py
  outputs/p30/step57c-historical-candidate-integration-classifier-v1/

57D:
  experiments/scripts/p30_run_step57d_recovery_axis_decomposition.py
  outputs/p30/step57d-recovery-axis-decomposition-v1/

57E:
  experiments/scripts/p30_run_step57e_pre_step90_recovery_handle_backcast.py
  outputs/p30/step57e-pre-step90-recovery-handle-backcast-v1/

57F:
  experiments/scripts/p30_run_step57f_local_handle_general_precursor_reconciliation.py
  outputs/p30/step57f-local-handle-general-precursor-reconciliation-v1/

57G:
  experiments/scripts/p30_run_step57g_bounded_composite_handle_audit.py
  outputs/p30/step57g-bounded-composite-handle-audit-v1/

57H:
  experiments/scripts/p30_run_step57h_composite_robustness_guard.py
  outputs/p30/step57h-composite-robustness-guard-v1/

57I:
  experiments/scripts/p30_run_step57i_bounded_integration_arc_closure.py
  outputs/p30/step57i-bounded-integration-arc-closure-v1/
```

Step 57 results:

```text
57A:
  bounded_historical_backcast_slice_available
  eligible historical rows: 3

57B:
  historical_slice_contains_post90_material_recovery_candidates
  selected historical rows: 2 / 3

57C:
  step52_history_reclassified_as_recovery_axis_with_selector_shift_loss

57D:
  material_floor_plus_post90_turning_separates_recovery_axis_not_area

57E:
  small_slice_pre90_material_growth_handle_for_historical_recovery_axis

57F:
  pre90_material_growth_is_local_handle_but_general_non_specific

57G:
  at90_approach_material_turning_composite_selects_post90_recovery_existing_surface

57H:
  composite_handle_is_positive_envelope_boundary_not_robust
  leave-one-positive-out pass count: 1 / 3
  zero-margin positive rows: 2

57I:
  bounded_integration_recovers_historical_axis_and_blocks_proxy_design
```

Interpretation:

```text
Step 52 already contained post90 material-recovery positives, but the earlier
taxonomy read those rows through CA1/CA2 component availability and treated
the arc as component-collapse/non-promoting.

The bounded integration gate reclassifies Step 52 as containing a recovery
axis:
  step90 material floor
  plus post90 J_outward turning/recovery.

The same-seed Step 52J selector-resolution shift loses that recovery axis
despite matching the baseline support area.
```

Important demotion:

```text
pre90 material growth:
  real local Step 52 handle
  high-signal on broader 55M surface
  not specific enough; leaks on non-recovery rows

at90 material-plus-turning composite:
  perfect on existing 55M labels
  but positive-envelope / boundary-hugging
  not robust under leave-one-positive-out
```

Current retained object:

```text
reusable classifier:
  post90_material_recovery

historical axis:
  step52_recovery_axis

permissive context:
  pre90_material_growth

blocked proxy:
  at90_positive_envelope_material_turning_composite

missing generator:
  robust_context_coupling_that_turns_material_growth_into_post90_recovery
```

Next arc:

```text
Step 58A - Robust Context-Coupling Question

mode:
  analysis_first

purpose:
  start from the retained missing generator rather than from the brittle 57G
  composite: what context couples pre90 material growth to post90 turning
  without requiring a positive-envelope threshold?
```

Step 58A-E completed the first robustness-emergence conditions arc.

Artifacts:

```text
58A:
  experiments/scripts/p30_run_step58a_robustness_emergence_conditions_classifier.py
  outputs/p30/step58a-robustness-emergence-conditions-classifier-v1/

58B:
  experiments/scripts/p30_run_step58b_emergence_condition_margin_audit.py
  outputs/p30/step58b-emergence-condition-margin-audit-v1/

58C:
  experiments/scripts/p30_run_step58c_surplus_context_source_audit.py
  outputs/p30/step58c-surplus-context-source-audit-v1/

58D:
  experiments/scripts/p30_run_step58d_condition_synchronization_trajectory_audit.py
  outputs/p30/step58d-condition-synchronization-trajectory-audit-v1/

58E:
  experiments/scripts/p30_run_step58e_emergence_conditions_arc_closure.py
  outputs/p30/step58e-emergence-conditions-arc-closure-v1/
```

Step 58 results:

```text
58A:
  emergence_condition_triad_selects_recovery_but_components_leak

58B:
  emergence_conditions_present_but_positive_set_margin_sparse
  surplus positives: 1
  edge positives: 2

58C:
  surplus_condition_is_row_specific_not_context_family_robust

58D:
  robustness_condition_is_synchronized_coarrival_with_sparse_surplus

58E:
  robustness_reframed_as_synchronized_condition_coarrival
```

Retained condition triad:

```text
approach material availability:
  step85 mass above observed recovery envelope

step90 material floor:
  step90 mass above observed recovery envelope

turning approach non-collapse:
  delta_85_90 J_outward above observed recovery envelope
```

Interpretation:

```text
The components leak separately:
  material can appear without turning;
  turning can appear without material.

The full triad selects the existing recovery rows, but it is not yet robust:
  one surplus synchronized row;
  two boundary-edge synchronized rows;
  no reliable surplus context family.

Therefore robustness is better framed as synchronized condition co-arrival,
not as a stable structure, a single function, or a scalar threshold.
```

Current retained object:

```text
robustness_condition:
  synchronized_condition_coarrival

blocked interpretations:
  material amount alone
  turning amount alone
  stable source family
  positive-envelope scalar composite

evidence limit:
  sparse_surplus_non_promoting
```

Step 58F-K completed the spatial/subregion continuation.

Artifacts:

```text
58F:
  experiments/scripts/p30_run_step58f_synchronized_coarrival_minimal_test_design.py
  outputs/p30/step58f-synchronized-coarrival-minimal-test-design-v1/

58G:
  experiments/scripts/p30_run_step58g_spatial_synchronized_coarrival_audit.py
  outputs/p30/step58g-spatial-synchronized-coarrival-audit-v1/

58H:
  experiments/scripts/p30_run_step58h_region_level_coarrival_reclassification.py
  outputs/p30/step58h-region-level-coarrival-reclassification-v1/

58I:
  experiments/scripts/p30_run_step58i_complementary_subregion_context_audit.py
  outputs/p30/step58i-complementary-subregion-context-audit-v1/

58J:
  experiments/scripts/p30_run_step58j_subregion_balance_route_classifier.py
  outputs/p30/step58j-subregion-balance-route-classifier-v1/

58K:
  experiments/scripts/p30_run_step58k_balance_margin_generator_question.py
  outputs/p30/step58k-balance-margin-generator-question-v1/
```

Step 58F-K results:

```text
58F:
  minimal_spatial_coarrival_test_ready

58G:
  spatial_coarrival_separates_surplus_reference_only

58H:
  region_level_coarrival_without_cellwise_colocalization

58I:
  complementary_subregion_context_unresolved

58J:
  coarrival_is_subregion_balance_with_route_plurality

58K:
  balance_margin_generator_question_defined
```

Interpretation:

```text
The synchronized co-arrival condition is not a cellwise material/J overlap
rule.

The positive rows show route plurality:

  edge positives:
    material-led against ambient drag

  surplus positive:
    ambient-led against material drag

The reusable object is therefore subregion balance:
  sparse material cells in the local support band,
  plus a net vector-context balance across material and ambient subregions.

Material without balance fails.
Balance without material fails.
```

Updated retained pattern:

```text
robustness_condition:
  sparse_material_subregion_balance

observed positive routes:
  material_led_against_ambient_drag
  ambient_led_against_material_drag

blocked simplifications:
  cellwise material/J co-location
  ambient support alone
  material support alone
  single-route geometry
  threshold optimization
```

Geometry interpretation:

```text
Step 58 shifts design from:
  choose / tweak the right support region

to:
  create conditions where a support region expresses the right balance
  relation.
```

The region remains important, but it is no longer the whole property. The
property is the internal relation among subregions:

```text
sparse material cells
ambient/vector-context cells
net balance above collapse
```

Because both material-led and ambient-led positive routes were observed, the
next design should preserve route plurality as evidence that the balance
property is being studied, not one narrow geometry.

Next:

```text
Step 59A - Bounded Balance-Margin Naturalization Test Design

mode:
  analysis_first_then_small_cuda_if_warranted

purpose:
  design a small declared condition-family test for whether sparse material /
  subregion balance margin can be made more common while preserving route
  plurality and controls.
```

Step 59A-I completed the first bounded balance-margin naturalization arc.

Step 59A defined the contract:

```text
bounded_balance_margin_naturalization_contract_defined
```

The test was not allowed to collapse into a single-route or scalar-margin
optimization. The declared property was whether sparse material and subregion
balance can be made more common together, while retaining material-only,
balance-only, material-led, and ambient-led controls.

Step 59B audited the existing route families:

```text
route_plurality_cross_family_not_family_native
```

The current evidence contains positive route plurality only across families,
not inside one native condition family. Material-led positives appeared in
the 53F baseline-exact-C0 family, while the ambient-led positive appeared in
the 54F early-route-availability family. Other families supplied useful
negative controls.

Step 59C decomposed the failure modes:

```text
balance_margin_requires_coupled_material_and_balance

material_plus_balance_positive: 3
material_without_balance: 2
balance_without_material: 6
neither_material_nor_balance: 6
```

The useful condition is not material alone and not balance alone. Both must
coexist.

Step 59D blocked the wrong CUDA move:

```text
cuda_not_ready_condition_family_must_coform_capture_and_balance
```

The next CUDA test could not be another repeat of 53F, 54F, or a threshold
tune. A valid run had to test a condition-family that could co-form material
capture and balance context.

Step 59E defined one bounded candidate:

```text
single_withdrawn_lip_coformation_cuda_candidate_defined
```

The candidate reused the 55J interface-lip idea, but weakened the transfer
from 0.20 to 0.10. This was a single candidate, not a lip-dose sweep. The
intent was to ask whether a withdrawn lip could retain balance context without
draining material supply.

Step 59F ran the CUDA test:

```text
script:
  experiments/scripts/p30_run_step59f_withdrawn_interface_lip_coformation_cuda_test.py

output:
  outputs/p30/step59f-withdrawn-interface-lip-coformation-cuda-test-v1/

rows:
  seed 2752
  seed 2753
  seed 2754

wrapper class:
  withdrawn_interface_lip_cuda_completed_pending_balance_classifier
```

The delegated 55J-style output showed oriented-material variation, but Step
59 required the balance-property classifier before interpretation.

Step 59G classified the CUDA result:

```text
withdrawn_lip_remains_balance_without_material

balance_without_material: 3 / 3
recovery_count: 0
route_class_counts:
  material_led_against_ambient_drag: 3
```

The 0.10 withdrawn lip did not restore the material floor. It still supplied
balance context without material recovery.

Step 59H reclassified the interface-lip family:

```text
interface_lip_is_balance_control_not_coformation_generator
```

This is the important methodological result. The failed candidate did not
authorize a lip-transfer sweep. It converted the lip family into a reusable
balance-only control and moved the missing object to material supply.

Step 59I defined the next design boundary:

```text
material_supply_preserving_balance_design_defined_not_run
```

Next allowed design shape:

```text
material supply preserved
plus balance context introduced or retained
without draining the material floor
```

Blocked next design shapes:

```text
lip transfer dose sweep
support mass increase presented as naturalization
single-route optimization
threshold/margin tuning
repeat 53F or 54F alone
```

Next:

```text
Step 59J - Material-Preserving Balance Context Candidate

mode:
  implementation_design_before_cuda

purpose:
  specify one concrete mass-neutral material-preserving balance-context
  candidate, or close Step 59 if that cannot be defined without becoming a
  proxy sweep.
```

Step 59J completed as analysis-only candidate design.

Artifact:

```text
script:
  experiments/scripts/p30_run_step59j_material_preserving_balance_context_candidate.py

output:
  outputs/p30/step59j-material-preserving-balance-context-candidate-v1/
```

Class:

```text
material_preserving_balance_context_candidate_defined_not_run
```

Candidate:

```text
59J_external_funded_context_lip_on_material_anchor
```

Design:

```text
preserve:
  53F/53P material anchor

add:
  same small lip-context mass scale used by 59F
  0.10 * baseline shoulder component mass

fund from:
  far ambient reservoir annulus
  dilate(union, 60) & ~dilate(union, 40)

do not fund from:
  core material mask
  shoulder material mask
  union material-supply mask
  inner near-carrier band
```

Bounded seed set for next CUDA:

```text
2746: material-without-balance anchor
2747: subthreshold sentinel
2748: material-without-balance anchor
```

Method reason:

```text
59J changes the funding source, not the balance-context dose.
It tests material preservation rather than lip-dose optimization.
```

Next:

```text
Step 59K - External-Funded Context Lip CUDA Gate

mode:
  bounded_cuda_single_candidate

purpose:
  implement and run the single 59J candidate, then classify it against the
  Step 59 material/balance ladder. Do not expand to a parameter sweep unless
  the class appears.
```

Step 59K-L completed.

Artifacts:

```text
59K:
  experiments/scripts/p30_run_step59k_external_funded_context_lip_cuda_gate.py
  outputs/p30/step59k-external-funded-context-lip-cuda-gate-v1/

59L:
  experiments/scripts/p30_run_step59l_external_funded_context_lip_verdict.py
  outputs/p30/step59l-external-funded-context-lip-verdict-v1/
```

Step 59K CUDA result:

```text
rows:
  seed2746 pass
  seed2747 pass
  seed2748 pass

class:
  external_funded_context_lip_remains_balance_without_material

component counts:
  balance_without_material: 3 / 3

route counts:
  ambient_led_against_material_drag: 3 / 3

material_balance_count:
  0 / 3

recovery_count:
  0 / 3
```

Step 59L comparison against 53P:

```text
class:
  external_funded_lip_converts_material_anchor_to_ambient_led_balance_only

material_preserved_count:
  0 / 3

balance_improved_count:
  3 / 3

route_changed_count:
  3 / 3
```

Seed-level comparison:

```text
seed2746:
  53P mass85 7.540139 -> 59K mass85 2.781112
  balance margin -0.001374558 -> 0.001914859

seed2747:
  53P mass85 5.958134 -> 59K mass85 1.738845
  balance margin -0.000384061 -> 0.000848222

seed2748:
  53P mass85 6.721659 -> 59K mass85 2.632769
  balance margin -0.000099558 -> 0.001115618
```

Interpretation:

```text
External funding preserved the material anchor only in the initial C0 design.
During PDE evolution, the local material floor still collapsed while balance
improved and the route moved to ambient-led compensation.
```

The missing object is now sharper:

```text
dynamic material retention coupled to balance context
```

Not:

```text
different lip funding source
lip dose
support mass increase
threshold tuning
```

Next:

```text
Step 59M - Dynamic Material-Retention Boundary

mode:
  analysis_first

purpose:
  identify observed rows or existing trajectories where material remains
  available while balance context improves, without adding another lip/funding
  sweep.
```

Update after composability retrospective:

```text
Step 59M was reassigned to the historical property-composability audit before
the dynamic material-retention boundary is pursued.

Reason:
  the planned material/balance continuation itself risked repeating the
  additive assumption:

    material anchor + balance context = material/balance coformation

Step 59M artifact:
  experiments/scripts/p30_run_step59m_property_composability_retrospective.py
  outputs/p30/step59m-property-composability-retrospective-v1/

Step 59M verdict:
  step59m_non_additive_property_composability_validated_with_relational_exceptions_non_promoting

Step 59M class:
  non_additive_property_composability_with_relational_exceptions

checks:
  6 / 6
```

The retained next object becomes:

```text
Step 59N - Dynamic Material-Retention Boundary, Composability-Aware

mode:
  analysis_first

purpose:
  resume the material/balance question only as a dynamic compatibility
  problem. Do not treat material anchor and balance context as additive
  ingredients.
```

Step 59N-O completed.

Artifacts:

```text
59N:
  experiments/scripts/p30_run_step59n_composition_mechanics_audit.py
  outputs/p30/step59n-composition-mechanics-audit-v1/

59O:
  experiments/scripts/p30_run_step59o_material_balance_compatibility_slice.py
  outputs/p30/step59o-material-balance-compatibility-slice-v1/
```

59N result:

```text
step59n_composition_mechanics_classified_non_promoting

class:
  composition_as_dynamic_role_compatibility

checks:
  7 / 7
```

59N introduced the CM ladder:

```text
CM0 named ingredients
CM1 archive coavailability
CM2 row/region co-presence
CM3 dynamic co-retention
CM4 role compatibility
CM5 route-coupled composite expression
CM6 abundant or recurrent composition
```

59O result:

```text
step59o_material_balance_compatibility_slice_classified_non_promoting

class:
  material_balance_composition_exists_as_route_plural_compatible_edge

checks:
  7 / 7
```

59O counts:

```text
compatible CM4 edges: 3
material-only controls: 2
balance-only controls: 6
59K route-conversion rows: 3
compatible routes:
  ambient_led_against_material_drag
  material_led_against_ambient_drag
```

Next:

```text
Step 59P - Compatibility-Preserving Generator Question

mode:
  analysis_first

purpose:
  define a bounded test around the compatible-edge relation itself: what
  preserves CM4 material/balance compatibility through evolution, and can it
  be made more available without converting to material-only or balance-only
  classes?
```

Step 59P-U completed.

Artifacts:

```text
59P:
  experiments/scripts/p30_run_step59p_compatibility_preserving_generator_question.py
  outputs/p30/step59p-compatibility-preserving-generator-question-v1/

59Q:
  experiments/scripts/p30_run_step59q_counterbalanced_edge_near_miss_boundary.py
  outputs/p30/step59q-counterbalanced-edge-near-miss-boundary-v1/

59R:
  experiments/scripts/p30_run_step59r_cm4_edge_trajectory_timing_audit.py
  outputs/p30/step59r-cm4-edge-trajectory-timing-audit-v1/

59S:
  experiments/scripts/p30_run_step59s_on_time_relation_gate_classifier.py
  outputs/p30/step59s-on-time-relation-gate-classifier-v1/

59T:
  experiments/scripts/p30_run_step59t_on_time_edge_generator_boundary.py
  outputs/p30/step59t-on-time-edge-generator-boundary-v1/

59U:
  experiments/scripts/p30_run_step59u_cm4_edge_preservation_test_design.py
  outputs/p30/step59u-cm4-edge-preservation-test-design-v1/
```

Result ladder:

```text
59P:
  counterbalanced_high_mass_edge_selects_cm4_material_balance_compatibility

59Q:
  near_miss_surfaces_define_edge_preservation_before_repair

59R:
  cm4_edge_trajectory_timing_unresolved
  because near misses can reach the full relation later

59S:
  cm4_composition_requires_on_time_counterbalanced_relation

59T:
  on_time_edge_generator_boundary_prefers_preservation_before_repair

59U:
  cm4_on_time_edge_preservation_cuda_gate_defined
```

Important method update:

```text
Composition is not eventual relation availability.
Composition is phase-correct relation availability.
```

Next:

```text
Step 59V - CM4 On-Time Edge Reproduction CUDA Gate

mode:
  bounded_cuda_then_immediate_classifier

purpose:
  rerun the declared baseline row families with no additive repair and classify
  whether the on-time relation survives.
```

Step 59V completed.

Artifact:

```text
experiments/scripts/p30_run_step59v_cm4_on_time_edge_reproduction_gate.py
outputs/p30/step59v-cm4-on-time-edge-reproduction-gate-v1/
```

Result:

```text
verdict:
  step59v_cm4_on_time_edge_reproduced_with_controls_off_time_non_promoting

class:
  cm4_on_time_edge_reproduced_with_controls_off_time

checks:
  7 / 7
```

Counts:

```text
CM4 reference rows reproduced on-time at step85: 3 / 3
controls on-time at step85: 0 / 4
controls off-time or absent at step85: 4 / 4
```

Implementation note:

```text
legacy component return codes are advisory for 59V
59V completion is row-artifact based:
  row status pass
  field dump present
  relation gate classifiable
```

Next:

```text
Step 59W - On-Time Edge Precursor Audit

mode:
  analysis_only

purpose:
  classify which pre-step85 features separate reproducible on-time CM4 rows
  from late-relation controls before attempting any generator or repair step.
```

Step 59W completed.

Artifact:

```text
experiments/scripts/p30_run_step59w_on_time_edge_precursor_audit.py
outputs/p30/step59w-on-time-edge-precursor-audit-v1/
```

Result:

```text
verdict:
  step59w_cm4_on_time_edge_appears_as_just_in_time_gate_coformation_non_promoting

class:
  cm4_on_time_edge_appears_as_just_in_time_gate_coformation

checks:
  7 / 7
```

Key finding:

```text
No CM4 reference row has the full relation before step85.
The relation forms at the gate.
Controls remain incomplete at the gate.
```

Next:

```text
Step 59X - Gate-Transition Synchrony Classifier

mode:
  analysis_only

purpose:
  classify the 80->85 transition itself, because the candidate generator is
  synchronized closure into the gate rather than an earlier static precursor.
```

Step 59X completed.

Artifact:

```text
experiments/scripts/p30_run_step59x_gate_transition_synchrony_classifier.py
outputs/p30/step59x-gate-transition-synchrony-classifier-v1/
```

Result:

```text
verdict:
  step59x_gate_transition_synchrony_selects_on_time_cm4_edge_non_promoting

class:
  gate_transition_synchrony_selects_on_time_cm4_edge

checks:
  6 / 6
```

Selector:

```text
mass_floor_crossing_with_margin_retention_and_gate_opposition
```

Counts:

```text
CM4 selected: 3 / 3
controls selected: 0 / 4
```

Next:

```text
Step 59Y - Historical Gate-Transition Selector Search

mode:
  analysis_only

purpose:
  test whether the 59X transition selector is reusable in older eligible rows
  before treating it as a generator candidate.
```

Step 59Y completed.

Artifact:

```text
experiments/scripts/p30_run_step59y_historical_gate_transition_selector_search.py
outputs/p30/step59y-historical-gate-transition-selector-search-v1/
```

Result:

```text
verdict:
  step59y_historical_gate_transition_selector_recovers_e3_rows_non_promoting

class:
  historical_gate_transition_selector_recovers_e3_rows

checks:
  6 / 6
```

Counts:

```text
historical rows searched: 17
E3 recovery rows selected: 3 / 3
non-E3 controls selected: 0 / 14
```

Next:

```text
Step 59Z - Gate-Transition Native Availability Boundary

mode:
  analysis_then_minimal_cuda_design

purpose:
  define what would count as increasing native availability of the transition
  selector without forcing mass, margin, or opposition as direct repairs.
```

Step 59Z completed.

Artifact:

```text
experiments/scripts/p30_run_step59z_gate_transition_native_availability_boundary.py
outputs/p30/step59z-gate-transition-native-availability-boundary-v1/
```

Result:

```text
verdict:
  step59z_native_availability_boundary_defined_non_promoting

class:
  native_availability_requires_fresh_selector_frequency_not_feature_repair

checks:
  6 / 6
```

Next:

```text
Step 59ZA - Fresh-Seed Gate-Transition Availability Panel

mode:
  bounded_cuda_then_immediate_classifier

families:
  53F_baseline_exact_c0_ring6_cap30
  54F_baseline_early_route_availability

allowed:
  fresh seeds
  fixed 59X selector
  immediate classifier

forbidden:
  direct mass repair
  direct edge-margin repair
  direct opposition forcing
  threshold tuning
```

Step 59ZA completed and Step 59ZB classified the result.

Artifacts:

```text
59ZA:
  experiments/scripts/p30_run_step59za_fresh_seed_gate_transition_availability_panel.py
  outputs/p30/step59za-fresh-seed-gate-transition-availability-panel-v1/

59ZB:
  experiments/scripts/p30_run_step59zb_fresh_seed_availability_result_classifier.py
  outputs/p30/step59zb-fresh-seed-availability-result-classifier-v1/
```

Results:

```text
59ZA:
  step59za_fresh_seed_gate_transition_selector_not_available_in_small_panel_non_promoting

59ZB:
  step59zb_fresh_seed_availability_absent_due_to_mass_floor_shortfall_non_promoting
```

Class:

```text
fresh_seed_availability_absent_due_to_mass_floor_shortfall_with_secondary_relation_losses
```

Counts:

```text
selector passes: 0 / 6
missing mass-floor crossing: 6 / 6
missing margin retention: 5 / 6
missing gate opposition: 3 / 6
gate85 mass range: 2.4563 to 4.3738
mass threshold: 6.0
```

Stop point:

```text
A2 fresh-seed availability failed in the tested small panel.
Do not continue by directly repairing mass, margin, or opposition.
```

Next:

```text
Step 59ZC - Fresh-Seed Selector Failure Boundary Audit

mode:
  analysis_only

purpose:
  determine why the natural fresh-seed panel failed to pass any selector
  before any new CUDA run.
```

Required classification:

```text
field_difference:
  fresh rows are far from historical selector-positive rows.

selector_too_narrow:
  fresh rows are similar to selector-positive rows but miss a strict clause.

near_selector_created:
  fresh rows express two-of-three or phase-adjacent selector roles.

different_valid_class:
  fresh rows express another coherent transition class.
```

Inputs:

```text
59Y historical selected rows
59ZA fresh rows
59ZB failure classifier
```

Do not run CUDA first.

Step 59ZC completed.

Artifact:

```text
experiments/scripts/p30_run_step59zc_fresh_seed_selector_failure_boundary_audit.py
outputs/p30/step59zc-fresh-seed-selector-failure-boundary-audit-v1/
```

Result:

```text
verdict:
  step59zc_fresh_seed_failure_field_difference_not_selector_narrowness_non_promoting

class:
  fresh_seed_failure_is_field_difference_not_selector_narrowness

checks:
  7 / 7
```

Primary comparison:

```text
historical selected gate85 mass:
  min 6.056343
  mean 7.025641
  max 7.709581

fresh gate85 mass:
  min 2.456315
  mean 3.592053
  max 4.373789

fresh max below historical selected minimum:
  1.682554
```

Boundary classes:

```text
field_difference_sparse_or_wrong_phase: 4
partial_gate_state_created_but_transition_far: 1
partial_selector_created_but_mass_field_far: 1
near_selector_created: 0
```

Conclusion:

```text
The fresh rows did not approach the historical selector-positive field regime.
The failure is not primarily selector narrowness.
```

Step 59ZD completed.

Artifact:

```text
experiments/scripts/p30_run_step59zd_gate_time_mass_arrival_generator_backchain.py
outputs/p30/step59zd-gate-time-mass-arrival-generator-backchain-v1/
```

Result:

```text
verdict:
  step59zd_backchain_condition_refined_by_fresh_near_drain_row_non_promoting

class:
  backchain_condition_refined_by_fresh_near_drain_row

checks:
  7 / 7
```

Backchain condition:

```text
preloaded_band_with_sufficient_gate_arrival_retained_margin_and_gate_opposition
```

Counts:

```text
historical positives passing backchain: 3 / 3
fresh rows passing backchain: 0 / 6
fresh near-backchain rows: 1 / 6
```

Refinement:

```text
One fresh row had preloaded band, retained margin, and gate opposition, but
drained from step80 to step85.

Therefore the missing object is sufficient gate-time material arrival, not
only the scaffold around it.
```

Step 59ZE completed.

Artifact:

```text
experiments/scripts/p30_run_step59ze_legacy_backchain_applicability_audit.py
outputs/p30/step59ze-legacy-backchain-applicability-audit-v1/
```

Result:

```text
verdict:
  step59ze_legacy_backchain_reproduces_known_positive_surface_with_near_component_families_non_promoting

class:
  legacy_backchain_reproduces_known_positive_surface_with_near_component_families

checks:
  6 / 6
```

Counts:

```text
candidates: 59
audited: 59
failed: 0
legacy_backchain_pass: 7
legacy_near_backchain: 11
new_legacy_pass_surface: 0
```

Near-family decomposition:

```text
missing gate opposition:
  52E phase_retention_body_reflux_support
  53J context role

missing margin retention:
  53P pre-domain near-carrier

missing preload:
  54S inner-near capture
  55P minimal synchrony conversion

missing sufficient arrival:
  59ZA 53F seed2763
```

Step 59ZF completed.

Artifact:

```text
experiments/scripts/p30_run_step59zf_near_family_completion_route_selection.py
outputs/p30/step59zf-near-family-completion-route-selection-v1/
```

Result:

```text
verdict:
  step59zf_completion_route_selection_primary_opposition_secondary_53p_margin_non_promoting

class:
  near_family_reuse_selects_opposition_completion_primary_and_53p_margin_stress_secondary

checks:
  7 / 7
```

Primary route:

```text
preload_arrival_margin_provider_missing_gate_opposition

rows:
  52E phase_retention_body_reflux_support
  53J baseline_context_role_availability
```

Secondary route:

```text
preload_arrival_opposition_provider_missing_margin

rows:
  53P pre_domain_near_carrier_availability
```

Next:

```text
Step 59ZG - Completion Route Boundary Design

mode:
  analysis_only_then_optional_cuda_gate

purpose:
  define a bounded fresh test for the primary opposition-completion route,
  with 53P margin-stress as comparator, without direct feature forcing.
```

Step 59ZG through Step 59ZL completed.

Artifacts:

```text
59ZG:
  experiments/scripts/p30_run_step59zg_completion_route_boundary_design.py
  outputs/p30/step59zg-completion-route-boundary-design-v1/

59ZH:
  experiments/scripts/p30_run_step59zh_fresh_completion_route_availability_gate.py
  outputs/p30/step59zh-fresh-completion-route-availability-gate-v1/

59ZI:
  experiments/scripts/p30_run_step59zi_backchain_endpoint_closure_classifier.py
  outputs/p30/step59zi-backchain-endpoint-closure-classifier-v1/

59ZJ:
  experiments/scripts/p30_run_step59zj_endpoint_closed_backchain_revision.py
  outputs/p30/step59zj-endpoint-closed-backchain-revision-v1/

59ZK:
  experiments/scripts/p30_run_step59zk_endpoint_closure_component_gap_classifier.py
  outputs/p30/step59zk-endpoint-closure-component-gap-classifier-v1/

59ZL:
  experiments/scripts/p30_run_step59zl_known_positive_common_cause_comparator.py
  outputs/p30/step59zl-known-positive-common-cause-comparator-v1/
```

Results:

```text
59ZG:
  step59zg_completion_route_boundary_defined_non_promoting
  completion_route_boundary_defined_primary_opposition_with_53p_margin_stress_comparator

59ZH:
  step59zh_fresh_secondary_53p_margin_stress_route_passes_non_promoting
  fresh_secondary_53p_margin_stress_route_passes

59ZI:
  step59zi_componentwise_backchain_pass_without_endpoint_closure_non_promoting
  componentwise_backchain_pass_without_endpoint_selector_closure

59ZJ:
  step59zj_endpoint_closed_backchain_rejects_componentwise_shortfall_non_promoting
  endpoint_closed_backchain_preserves_known_surface_and_rejects_componentwise_shortfall

59ZK:
  step59zk_endpoint_closure_gap_splits_into_complementary_halves_non_promoting
  endpoint_closure_gap_splits_into_mass_rich_relation_fragile_and_relation_stable_mass_short_halves

59ZL:
  step59zl_common_cause_not_single_scalar_phase_coupling_required_non_promoting
  known_positive_common_cause_not_single_scalar_phase_coupled_coformation_required
```

59ZH CUDA:

```text
rows: 9
full 59ZD backchain pass: 1
near backchain: 2

pass row:
  53p_prepare_53P_baseline_pre_domain_near_carrier_availability_seed2775
```

Critical correction:

```text
The 53P seed2775 row passed the decomposed 59ZD component backchain but did
not close the endpoint selector:

band_mass85: 5.720732
59ZB selector mass floor: 6.0
historical min band_mass85: 6.056343
selector_available: false
split_taxonomy_class: split_onset_surface_absent
```

Endpoint-closed revision:

```text
preloaded_band
sufficient_gate_arrival
retained_margin
gate_opposition
endpoint_gate_mass_floor
```

Endpoint-closed counts:

```text
historical endpoint pass: 3 / 3
legacy endpoint pass: 7 / 59
fresh completion endpoint pass: 0 / 9
component shortfall: 1
```

Method lesson:

```text
Component-provider evidence is not endpoint expression.
The next object is not another route completion search.
The next object is phase-coupled co-formation of endpoint mass and retained
margin/opposition through the gate window.
```

Next:

```text
Step 59ZM - Phase-Coupled Co-Formation Boundary Definition
```

## Step 60 - Simulator Mechanism Review and Anti-Concentration Requirements

Step 59 is paused. Step 60 asks what the v22/v23 simulator itself suggests we
should expect before continuing the generator search.

### Step 60A - Simulation Mechanism Code Review

- [x] Review v22/v23 core update mechanisms.
- [x] Separate concentration/body/ghost code plausibility from unvalidated
      Gaussian-collapse claims.
- [x] Record that gaussian_blob is bypassed for loaded init-field / compiled
      landscape runs.
- [x] Output artifact:
      `outputs/p30/step60a-simulation-mechanism-code-review-v1/`

Result:

```text
step60a_simulation_mechanism_supports_concentration_body_ghost_hypothesis_non_promoting
code_expects_concentration_body_ghost_ecology_unless_distributed_support_is_coformed
```

### Step 60B - Concentration/Ghost Fingerprint Audit

- [x] Audit accessible P30 field dumps through `outputs/p30`.
- [x] Keep the audit lightweight and analysis-only.
- [x] Measure C concentration and metric ghost support.
- [x] Output artifact:
      `outputs/p30/step60b-concentration-ghost-fingerprint-audit-v1/`

Result:

```text
step60b_concentration_body_ghost_fingerprint_supported_non_promoting
accessible_field_dumps_support_concentration_body_ghost_fingerprint

field dumps: 16
sample rows: 64
concentrated rows: 63
metric ghost rows: 64
```

### Step 60C - Legacy Blob-Init Early Relaxation Audit

- [x] Validate the Gaussian-collapse hypothesis before using it.
- [x] Use normal `outputs/p29` evidence paths.
- [x] Confirm source-mode boundary: blob init is not used when compiled fields
      are loaded.
- [x] Output artifact:
      `outputs/p30/step60c-legacy-blob-init-early-relaxation-audit-v1/`

Result:

```text
step60c_blob_init_strong_collapse_not_validated_weak_drift_only_non_promoting
accessible_blob_init_runs_show_only_weak_early_concentration_drift

rows: 6
strong collapse rows: 0
weak drift rows: 5
```

### Step 60D - Anti-Concentration Requirement Definition

- [x] Convert Step 60A-60C into a design requirement.
- [x] Do not treat broad mass or smooth initialization as sufficient.
- [x] Define the active-body versus ghost-body boundary.
- [x] Output artifact:
      `outputs/p30/step60d-anti-concentration-requirement-definition-v1/`

Result:

```text
step60d_anti_concentration_requirements_defined_non_promoting
anti_concentration_requires_distributed_transport_authority_not_broad_mass
```

The provisional active-body diagnostic was refined into a longer Gaussian/blob
turning-point validation before returning to the active-body boundary.

### Step 60E - Long Gaussian/Blob Relaxation Turning-Point Audit

- [x] Run longer validation under the Step 47+ E4 adaptive-slow envelope.
- [x] Separate legacy blob initializer from controlled P30 bg/ratio init-fields.
- [x] Detect concentration turning points from time-series field dumps.
- [x] Keep already-concentrated-at-first-sample separate from delayed turning
      point.
- [x] Output artifact:
      `outputs/p30/step60e-long-gaussian-relaxation-turning-point-v1/`

Runtime:

```text
steps: 600
field interval: 10
field downsample: 4
seeds: 2701, 2702, 2703
source modes: legacy blob, controlled single Gaussian, controlled multi Gaussian
CUDA rows: 9
```

Result:

```text
step60e_delayed_concentration_turning_point_observed_non_promoting
long_step47_envelope_gaussian_relaxation_shows_delayed_concentration_turning_point

already_concentrated_at_first_observed_sample: 6
delayed_concentration_turning_point_observed: 3
```

Source-mode result:

```text
controlled Gaussian init-fields:
  already concentrated at first observed sample in 6 / 6 rows
  first observed step: 10
  later intensification and metric ghost formation present

legacy blob config:
  delayed concentration turning point in 3 / 3 rows
  turning steps: 490, 550, 550
```

### Step 60F - Theory/Code Concentration Synthesis

- [x] Check whether the 2025-11 RC theory papers and v22/v23 implementation
      predict spread-area coherence/mass concentration pressure.
- [x] Join theory/code anchors with Step 60B and Step 60E evidence.
- [x] Preserve claim boundary: no basin, identity, abundance, or native
      naturalization promotion.

Artifacts:

```text
experiments/scripts/p30_run_step60f_theory_code_concentration_synthesis.py
outputs/p30/step60f-theory-code-concentration-synthesis-v1/
```

Verdict:

```text
step60f_theory_code_concentration_synthesis_completed_non_promoting
```

Class:

```text
spread_coherence_concentration_is_theory_code_consistent_fixed_substrate_projection
```

Implementation/theory lesson:

```text
broad smooth support is not itself a durable RC object.
```

The durable candidate must be an active transport-coupled relation with
turning-point margin:

```text
active_body_coupled_transport_relation_with_turning_point_margin
```

Updated current next step:

```text
Step 60G - Active Body Coupling and Turning-Point Margin Diagnostic

purpose:
  distinguish active distributed support from passive metric/readback ghost
  support and measure whether broad support remains C-active before and after
  concentration turning points.
```

### Step 60G - Active Body Coupling and Turning-Point Margin Diagnostic

- [x] Run analysis-only active-body diagnostic over Step 60E field dumps.
- [x] Separate active distributed support from passive metric/readback ghost.
- [x] Keep this as a pre-geometry boundary; do not propose geometry yet.

Artifacts:

```text
experiments/scripts/p30_run_step60g_active_body_coupling_turning_margin.py
outputs/p30/step60g-active-body-coupling-turning-margin-v1/
```

Verdict/class:

```text
step60g_active_body_retention_candidates_found_non_promoting
step60e_contains_active_body_retention_candidates
```

Counts:

```text
rows classified: 9
active retained rows: 3
passive ghost rows: 6
```

Source-mode result:

```text
controlled_multi_gaussian_bg045_ratio010:
  active_to_passive_metric_ghost_transition: 3 / 3

controlled_single_gaussian_bg045_ratio010:
  passive_metric_ghost_dominant_after_turn: 3 / 3

legacy_blob_config:
  active_distributed_body_retained_after_turn: 3 / 3
```

Updated current next step:

```text
Step 60H - Active-Support Condition Definition Before Geometry

purpose:
  define the minimal conditions that make legacy_blob_config retain active
  body support, before proposing a new geometry or CUDA search.
```

### Step 60H - Active-Support Pattern Lesson Before Geometry

- [x] Treat active-body retention as a learning lesson, not a goal in itself.
- [x] Connect Step 59 failure to Step 60 active-support boundary.
- [x] Define a reproducible-pattern contract before geometry or CUDA search.

Artifacts:

```text
experiments/scripts/p30_run_step60h_active_support_pattern_lesson.py
outputs/p30/step60h-active-support-pattern-lesson-v1/
```

Verdict/class:

```text
step60h_active_support_pattern_lesson_recorded_non_promoting
reproducible_rc_pattern_requires_active_carrier_relation_not_endpoint_shape
```

Pattern contract:

```text
P1 pattern is relation, not shape
P2 active C/J authority is required
P3 same-phase co-formation is required
P4 source mode is part of the pattern until proven otherwise
P5 turning-point margin before promotion
P6 historical reclassification before CUDA expansion
P7 design for generator conditions, not endpoint replication
```

Updated current next step:

```text
Step 60I - Legacy Active-Retention Cause Audit

purpose:
  compare legacy active-retention rows against controlled Gaussian ghost rows
  to identify which carrier-relation features distinguish active support.
```

### Step 60I - Minimal Active-Retention Condition

- [x] Define the concrete minimal observed condition implied by Step 60H.
- [x] Test whether the condition separates Step 60G active-retention rows from
      controlled Gaussian ghost/control rows.
- [x] Keep result analysis-only; no geometry proposal and no CUDA.

Artifacts:

```text
experiments/scripts/p30_run_step60i_minimal_active_retention_condition.py
outputs/p30/step60i-minimal-active-retention-condition-v1/
```

Verdict/class:

```text
step60i_minimal_active_retention_condition_defined_non_promoting
minimal_active_retention_condition_is_delayed_turn_body_cj_authority_with_active_geometry_overlap
```

Condition:

```text
M1 delayed turn window
M2 post-turn body C/J authority
M3 active geometry overlap
M4 ghost not dominant
```

Separation:

```text
active-retention rows passing: 3 / 3
ghost/control rows passing: 0 / 6
```

Updated current next step:

```text
Step 60J - Historical Active-Retention Reclassification

purpose:
  apply the 60I minimal condition to accessible historical field dumps before
  new CUDA.
```

### Step 60J - Historical Active-Retention Reclassification

- [x] Apply 60I condition to accessible historical P30 field dumps.
- [x] Keep Step 60E rows as calibration.
- [x] Use source-aware baseline handling.
- [x] Avoid new geometry and CUDA.

Artifacts:

```text
experiments/scripts/p30_run_step60j_historical_active_retention_reclassification.py
outputs/p30/step60j-historical-active-retention-reclassification-v1/
```

Verdict/class:

```text
step60j_historical_active_body_present_delayed_window_absent_non_promoting
historical_active_body_authority_present_but_delayed_turn_window_absent
```

Counts:

```text
field dumps: 61
calibration rows: 9
calibration condition passes: 3
historical rows: 52
historical full-condition passes: 0
historical active_body_without_delayed_turn_window: 50
historical passive_metric_ghost_or_peak_dominant: 2
```

Step 60K closes this arc rather than starting another source-mode audit.

### Step 60K - Fixed-Grid Boundary Closure and P31 Handoff

- [x] Record Step 60 as a fixed-grid P30 boundary result.
- [x] Preserve the delayed-turn active support finding without treating it as
      the next local optimization target.
- [x] Separate fixed-grid concentration evidence from any claim that adaptive
      voxels solve the problem.
- [x] Hand the adaptive spatial-capacity hypothesis to Paper 31.

Artifacts:

```text
experiments/scripts/p30_run_step60k_fixed_grid_boundary_closure.py
outputs/p30/step60k-fixed-grid-boundary-closure-v1/
```

Verdict/class:

```text
closed_non_promoting_with_p31_handoff
fixed_grid_rc_concentration_and_split_redistribution_boundary_identified
```

P30 Step 60 claim boundary:

```text
supported:
  v22/v23 fixed dx RC is concentration-prone;
  broad support is not the durable object;
  active C/J body authority matters more than passive body/ghost footprint;
  split execution or split feedback is not the same as native post-split
  abundance.

not supported:
  raw native abundance;
  recurrent basin multiplication;
  durable split-driven self-redistribution on the fixed mesh.
```

Paper 31 handoff:

purpose:
  test whether adaptive finite-volume / voxel spatial capacity can reinterpret
  concentration as local refinement and carrier-network densification rather
  than single-cell authority collapse on a fixed Cartesian mesh.
```
