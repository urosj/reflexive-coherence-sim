# Paper 28A - Experience as Flux-Curvature Alignment Implementation Checklist

Date: 2026-05-10

Companion to:

- `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`
- `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- `experiments/papers/27B-RCExplorersFieldManual.md`
- `experiments/papers/27C-RCAgentOperationsCompanion.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md`

## **Execution Order**

The checklist is numbered by contract surface, not by implementation dependency.

Implementation must proceed in this order:

1. Step 3 - inventory existing artifacts and record maximum supported metric layer per target.
2. Step 3B - lock flux reconstruction and sign-convention policy.
3. Step 4 - lock region masks and mask-comparability policy.
4. Step 6 - lock report contract before writing analyzer code.
5. Step 5 - implement analyzer scaffold.
6. Step 2B implementation items - add metric layers in order:
   - `L0` first,
   - `L1/L2` only after Hessian stability and C/energy convention checks,
   - `L3` only when cadence supports curvature update,
   - `L4` only when operator/geometry provenance supports induced-geometry alignment.
7. Step 7 - run first retrospective comparison by available layer.
8. Step 7B - run envelope-stratified localized reanalysis before mechanism interpretation.
9. Step 7C - decompose envelope mechanism before final interpretation.
10. Step 7D - freeze L0 diagnostic boundary and envelope synthesis.
11. Step 8 - write interpretation using Paper-27C evidence/inference labels.
12. Step 9 - README/guide refresh, deferred until next public docs refresh.
13. Step 10 - P28 L0 current-state closeout and higher-layer continuation plan.
14. Step 11 - Hessian stability and curvature-layer feasibility probe.

Dependency note:

```text
Step 3 -> Step 3B -> Step 4 -> Step 6 -> Step 5 -> Step 2B implementation -> Step 7 -> Step 7B -> Step 7C -> Step 7D -> Step 8 -> Step 10 -> Step 11
```

Deferred public-documentation path:

```text
Step 9 README/guide refresh after Step 10 defines the continuation plan.
```

Analyzer coding must not begin until Steps 3, 3B, 4, and 6 are sufficiently resolved.

## **Step 1 - Define Scope and Claim Boundary**

- [x] Add Paper 28:
  - `experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md`.
- [x] Define the first PDE-RC experience proxy as diagnostic flux-curvature alignment.
- [x] State that Paper 28 is diagnostic-only:
  - no subjective experience claim,
  - no agency claim,
  - no semantic transfer claim,
  - no formal collapse claim,
  - no formal spark claim,
  - no PyGRC-equivalent event claim.
- [x] Tie the paper to the 2025-11 theory:
  - experience as a flux-curvature invariant,
  - not as a symbolic label or separate memory substrate.

Acceptance:
- Paper 28 must start from existing 26G/26H artifacts before proposing new simulations.
- Paper 28 must not change runtime semantics, solver behavior, detector thresholds, or claim gates.

## **Step 2 - Define Minimum Diagnostic Proxies**

- [x] Clarify naming:
  - the first computable metric is flux-gradient alignment,
  - it is treated as the first practical flux-curvature proxy,
  - direct Hessian/metric/landscape-curvature alignment is excluded from L0 and handled by the curvature-aware ladder when artifacts support it.
- [x] Define pointwise alignment:
  - `alignment(x,t) = (J_C · grad C) / (|J_C| |grad C| + eps)`.
- [x] Define regional use:
  - `E_use(region,t) = integral_region |J_C| |grad C| dx`.
- [x] Define regional resonance:
  - `E_align(region,t) = flux-weighted mean_region alignment(x,t)`.
- [x] Define regional tension:
  - `E_tension(region,t) = fraction_region where alignment(x,t) < 0`.
- [x] Define temporal persistence:
  - `E_persist(region) = fraction of sampled steps where E_align remains above threshold and E_tension remains below threshold`.
- [x] Define occupancy sanity companion:
  - `E_occupancy(region,t) = integral_region C dx`.

Acceptance:
- All thresholds must be declared before claim-bearing comparisons.
- Proxy outputs must remain diagnostic unless later evidence gates are explicitly added.
- Alignment interpretation must be paired with occupancy/support context.

## **Step 2B - Curvature-Aware Metric Ladder**

- [x] Declare the metric ladder:
  - `L0`: flux-gradient alignment,
  - `L1`: flux-principal-curvature alignment,
  - `L2`: flux through curvature classes,
  - `L3`: flux-curvature update,
  - `L4`: flux-induced-geometry alignment.
- [x] State implementation availability rules:
  - `L0` may run on all valid artifacts with flux and `C`,
  - `L1/L2` require stable Hessian reconstruction,
  - `L3` requires sufficient snapshot cadence,
  - `L4` requires explicit operator or geometry provenance,
  - missing higher layers downgrade to unavailable, not failed.
- [x] Implement Hessian reconstruction for `C` snapshots.
- [x] Implement principal-curvature-direction alignment:
  - flux vs dominant Hessian eigenvector,
  - flux vs secondary Hessian eigenvector where meaningful.
- [x] Implement curvature-class regional use:
  - neutral `hessian_shape_class` values:
    - `positive_definite`,
    - `negative_definite`,
    - `indefinite`,
    - `flat_or_weak`,
  - interpreted geometry classes only after C/energy convention calibration:
    - `basin_like`,
    - `ridge_like`,
    - `saddle_like`,
    - `valley_like`,
    - `boundary_like`.
- [x] Add C/energy convention calibration guard:
  - reports must emit neutral Hessian class and interpreted geometry class separately,
  - interpreted classes require `interpretation_basis=calibrated_C_convention`.
- [x] Add Hessian stability check:
  - compare Hessian class/eigenvector stability under at least two finite-difference stencils or smoothing settings,
  - if class assignment or dominant eigenvector direction is unstable above tolerance, mark `L1/L2` unavailable or exploratory,
  - record `hessian_stability_status`.
- [x] Gate optional curvature-update metric as unavailable for the initial implementation:
  - Hessian norm,
  - trace,
  - determinant,
  - max absolute eigenvalue,
  - regional correlation between use and later curvature change.
- [x] Gate optional induced-geometry metric as unavailable until full tensor/operator provenance is defined.

Acceptance:
- `L0` is the minimum reportable layer.
- A Paper-28 report must state which layers were emitted and which were unavailable.
- `L1/L2` must not run if Hessian estimates are unstable or unsupported by cadence/grid provenance.
- `L1/L2` must not emit interpreted geometry classes unless `C`/energy convention is calibrated.
- `L3` must not run on single-snapshot artifacts.
- `L4` must not run from guessed coefficients.

Implementation details:
- Analyzer support:
  - `experiments/scripts/p28_compute_flux_curvature_experience.py` now computes Hessian components from stored `C` snapshots using periodic central differences;
  - it compares raw central-difference Hessian classes/eigenvectors against a smoothed-3x3 central-difference variant as a stability check;
  - `L1/L2` are emitted only when Hessian class agreement and dominant eigenvector agreement pass thresholds;
  - if the gate fails, `L1/L2` remain unavailable and no curvature values are emitted.
- L1:
  - computes flux alignment with the dominant Hessian eigenvector using squared directional alignment.
- L2:
  - computes neutral `hessian_shape_class_use` and `curvature_class_use` over `positive_definite`, `negative_definite`, `indefinite`, and `flat_or_weak`;
  - interpreted geometry classes remain empty because `C`/energy convention has not been promoted to semantic interpretation.
- L3/L4:
  - remain explicitly unavailable in reports;
  - L3 is deferred until cadence and curvature-update policy are locked;
  - L4 is deferred because existing scalar `K`/`g` traces are not enough for honest tensor-direction alignment.
- 30AC smoke result:
  - Hessian stability status was `exploratory`, not `pass`;
  - weighted class agreement `0.5795965809696842`;
  - weighted dominant-eigenvector agreement `0.7671606891135444`;
  - therefore the persisted smoke report correctly emits only `L0`.
- Test coverage:
  - synthetic smooth periodic field verifies that the Hessian stability gate can pass and returns L1/L2-ready arrays;
  - full analyzer/report tests still pass.
- Gap closure before Step 7:
  - `E_persist` is now implemented as `persistence_fraction` in the schema, validator, fixture, analyzer, and smoke report;
  - default persistence thresholds are recorded in report provenance:
    - `persistence_alignment_min=0.5`,
    - `persistence_tension_max=0.1`;
  - the 30AC smoke report has whole-field `persistence_fraction=0.9833333333333333`.

## **Step 3 - Define Retrospective Target Set**

- [x] Inventory available artifacts for:
  - `cell-1-stable` / `30AC`,
  - `cell-3-stable-withtransit` / `B17`,
  - `cell-4-stable-withtransit` / `B21`,
  - A10 positive family,
  - A9 or other pre-A10 positive family if artifacts are available,
  - rejected/leaky retained-control candidates from the 30* search.
- [x] Record which artifacts contain enough data for flux/gradient reconstruction:
  - field snapshots,
  - telemetry,
  - landscape/source geometry,
  - masks or reconstructable region definitions.
- [x] Record `flux_source` for every candidate:
  - `stored`,
  - `reconstructed_operator`,
  - `unavailable`.
- [x] Mark missing targets as unavailable rather than fabricating proxy values.

Acceptance:
- Step 3 produces an inventory record before any analyzer implementation.
- Missing artifacts must be explicit and non-failing.
- Analyzer coding must not begin until flux-source availability is recorded.

Implementation details:
- Inventory record:
  - `experiments/configs/p28_flux_curvature_artifact_inventory_v1.json`.
- Main finding:
  - existing `simulation-v22-cuda.py` telemetry already stores `Jx`, `Jy`, `|J|`, `gradC_dx`, `gradC_dy`, `C`, `M`, spark masks, `K` trace proxies, and `G_frob`;
  - no core runtime change is required before L0 retrospective analysis.
- Initial target set:
  - Step-30 full A10/30AC/holdout panel: 27 stored-field runs at cadence 10;
  - 30AC retained-control screen: 9 stored-field runs at cadence 10;
  - A9 positive screen: 9 stored-field runs at cadence 10;
  - leaky/rejected control candidates 30W and 30P: 9 stored-field runs each at cadence 10;
  - B17 and B21 transport probes: 1 stored-field run each at cadence 10;
  - P26H Stage A envelope matrix: 30 stored-field runs at cadence 50;
  - P26H Stage B envelope replicate panel: 36 stored-field runs at cadence 50.
- Resolution caveat:
  - authored source fields are `512x512`, while stored runtime telemetry fields are `128x128`;
  - this is a readback/telemetry persistence choice, not a PDE evolution change;
  - `simulation-v22-cuda.py` reads `RC_READBACK_FIELD_DOWNSAMPLE`, and P26G/P26H runners set it to `4`, so `512x512` runtime fields are persisted as `128x128` telemetry fields through `arr[::4, ::4]`;
  - Step 4 must define mask projection/downsampling before regional comparisons.
- Evidence-boundary consequence:
  - retrospective 28* analysis may support broad-region diagnostics such as whole-field, nucleus/membrane/support, corridor/non-corridor, stable/leaky, and transit/non-transit;
  - it must not overclaim fine component-level mechanisms for thin valleys, membrane layers, separatrices, or small reserve shoulders unless those masks remain well resolved at `128x128`;
  - higher-resolution field dumps should be considered only after the existing retrospective analysis shows a specific unresolved question that depends on fine geometry.
- Layer consequence:
  - `L0` is feasible retrospectively from stored flux and gradient fields;
  - `L1/L2` are candidate-supported from stored `C` snapshots, but remain blocked until Hessian stability and C/energy convention checks are defined;
  - `L3` is plausible for cadence-10 campaigns and exploratory for cadence-50 campaigns;
  - `L4` is only candidate-supported for trace-level induced-geometry proxies until the report contract defines allowed operator provenance.

## **Step 3B - Flux Reconstruction and Sign Convention Policy**

- [x] Define flux reconstruction policy:
  - preferred: use stored `J_C` components if present,
  - fallback: reconstruct `J_C` from consecutive `C` snapshots using known runtime/operator provenance,
  - blocked: do not infer `J_C` from visual displacement heuristics without recording reconstruction mode.
- [x] Add required report field:
  - `flux_source = stored | reconstructed_operator | unavailable`.
- [x] Add sign-convention calibration:
  - choose one known stable retained-control or stable-cell run,
  - inspect whether expected support-preserving flow maps to positive or negative alignment,
  - lock `compatible_alignment_sign` in report metadata.
- [x] Forbid signed cross-run comparison unless `compatible_alignment_sign` and `flux_source` are compatible.

Acceptance:
- If `J_C` cannot be stored or reconstructed from operator-provenance-safe artifacts, the run is unavailable for Paper-28 alignment scoring.
- `E_tension` must use calibrated sign semantics, not raw `< 0` unless that convention is verified.

Implementation details:
- Policy record:
  - `experiments/configs/p28_flux_reconstruction_sign_policy_v1.json`.
- Flux-source rule:
  - initial Paper-28 analysis must use stored `post_J_postclamp__Jx_field` and `post_J_postclamp__Jy_field` when available;
  - reconstructed-operator flux is deferred and may only be used after validation against a stored-J run from the same runtime family;
  - visual displacement, video motion, or apparent region movement must not be used as flux.
- Step-alignment rule:
  - use only the intersection of stored `J`, `gradC`, and `C` step ids;
  - do not interpolate between telemetry steps for the initial retrospective comparison.
- Duplicate `J` step rule:
  - `post_J_postclamp` is emitted twice per sampled step in existing v22 telemetry;
  - Step-3B sign calibration used the first occurrence per step;
  - the analyzer must use the same first-occurrence convention until a future policy explicitly versions another phase.
- Sign calibration:
  - calibration anchor: 30AC stable retained-control screen;
  - raw formula: `A_raw = (J_C dot grad C) / (|J_C| |grad C| + eps)`;
  - all 9 30AC retained-control corners showed negative weighted raw alignment:
    - mean `-0.991098`,
    - min `-0.992901`,
    - max `-0.988249`;
  - therefore `compatible_alignment_sign = -1` for stored `simulation-v22-cuda` post-clamp flux with stored `gradC`;
  - reports must use `A_compatible = -A_raw` before computing tension.
- Calibration warning:
  - global sign is a convention check, not a discriminator;
  - leaky controls also show globally negative raw alignment, so Paper-28 discrimination must come from regional masks, occupancy, localized tension, persistence, null masks, and lane comparisons.

## **Step 4 - Region Mask Strategy**

- [x] Define region extraction order:
  - explicit masks if present,
  - descriptor/landscape primitive masks if reconstructable,
  - named geometry regions from source config,
  - whole-field fallback.
- [x] Define minimum region classes:
  - nucleus/identity anchor,
  - membrane/boundary,
  - cytoplasm/support,
  - valley/corridor,
  - reserve shoulder/buffer,
  - whole-field.
- [x] Record mask provenance in every report.
- [x] Record `mask_comparability_class` in every regional report:
  - `explicit_same_class`,
  - `reconstructed_same_method`,
  - `mixed_exploratory`,
  - `whole_field_only`.
- [x] Add comparable-region rule:
  - cross-run regional comparison requires same mask class and same extraction method,
  - mixed explicit/reconstructed comparisons are exploratory only,
  - whole-field-only analysis blocks regional claims.

Acceptance:
- Every regional metric must state `mask_source`.
- If only whole-field analysis is possible, regional claims are blocked.
- Regional comparisons must state whether masks are comparable or exploratory.

Implementation details:
- Policy record:
  - `experiments/configs/p28_region_mask_policy_v1.json`.
- Projection rule:
  - masks must be evaluated or projected on the stored telemetry grid, not compared at authored source resolution;
  - existing P26G/P26H telemetry is `128x128`, while authored fields are `512x512`;
  - preferred initial policy is to reconstruct masks from LandscapeSpec primitives directly on the telemetry grid, with fractional/supersampled masks if implemented.
- Region classes:
  - minimum classes are `whole_field`, `carrier_support`, `nucleus_identity_anchor`, `membrane_boundary`, `cytoplasm_support`, `valley_corridor`, `reserve_shoulder_buffer`, `daughter_support`, `organelle_baffle`, and `routing_hub`.
- Resolution policy:
  - telemetry pixel size is approximately `1/128 = 0.0078125` domain units;
  - regions with width below 2 telemetry pixels are `under_resolved`;
  - regions from 2 to 4 telemetry pixels are `marginal`;
  - fine component-level claims require at least `well_resolved` masks and null-mask checks.
- Initial resolution assessment:
  - 30AC broad nucleus/membrane/cytoplasm regions are mostly well resolved;
  - A10 daughter supports and central separatrix are usable for broad regional analysis, while relief bands/reserve shoulders are marginal;
  - B17/B21 subthreshold transport channels are under-resolved at `128x128`, so existing telemetry may support broad corridor-neighborhood diagnostics but not branch-level route claims;
  - P26H Stage A/B are initially broad-region envelope comparisons because they combine `128x128` field dumps with coarser cadence.
- Null-mask policy:
  - region-specific interpretation requires at least one declared null such as shifted mask, rotated mask, shuffled labels, or same-area parent-region subsample;
  - if no null is run, the result must be labeled non-specific or exploratory.

## **Step 5 - Analyzer Prototype**

- [x] Add analyzer script:
  - `experiments/scripts/p28_compute_flux_curvature_experience.py`.
- [x] Inputs:
  - source run or snapshot directory,
  - landscape config,
  - optional mask config,
  - output report path.
- [x] Outputs:
  - JSON diagnostic report,
  - concise markdown or text summary.
- [x] Implement fail-closed behavior for malformed inputs:
  - missing snapshots,
  - missing `C` field,
  - missing or unreconstructable flux,
  - inconsistent grid shape.
- [x] Implement analysis provenance capture:
  - analyzer version,
  - input artifact hashes,
  - snapshot cadence,
  - sampled step IDs,
  - gradient method,
  - Hessian method,
  - Hessian stability status,
  - flux source,
  - compatible alignment sign,
  - duplicate `J` step policy,
  - boundary condition,
  - curvature thresholds,
  - emitted/unavailable metric layers,
  - `eps`,
  - thresholds.

Acceptance:
- Analyzer must not mutate source artifacts.
- Analyzer must not rerun simulation.
- Analyzer must emit `claim_ceiling=diagnostic`.
- Analyzer must not emit signed tension semantics until sign convention is calibrated.

Implementation details:
- Analyzer:
  - `experiments/scripts/p28_compute_flux_curvature_experience.py`.
- Test coverage:
  - `tests/test_p28_compute_flux_curvature_experience.py`.
- Current implemented layers:
  - `L0` flux-gradient compatible alignment,
  - `L1/L2` Hessian layers behind the stability gate.
- Explicitly unavailable layers in the 30AC smoke report:
  - `L1` principal-curvature alignment,
  - `L2` curvature classes,
  - `L3` curvature update,
  - `L4` induced-geometry alignment.
- Mask behavior:
  - emits `whole_field` plus LandscapeSpec primitive masks reconstructed directly on the telemetry grid;
  - marks region resolution and claim ceiling per Step 4.
- Null-mask behavior:
  - emits a deterministic `shifted_mask_same_area` null for reconstructed primitive regions;
  - emits `not_applicable` for whole-field regions;
  - report contract requires at least one null-mask result per region.
- Telemetry nuance found during implementation:
  - existing v22 field dumps record duplicate `post_J_postclamp` entries per sampled step;
  - analyzer uses the first occurrence per step to match Step-3B sign calibration;
  - report provenance records `duplicate_J_step_policy=first_post_J_postclamp_occurrence_per_step`.
- Smoke output:
  - `outputs/p28/step5-smoke-30ac/p28_l0_30ac_seed2701_report.json`,
  - `outputs/p28/step5-smoke-30ac/p28_l0_30ac_seed2701_summary.md`.
- Smoke result:
  - 30AC `plus000-control-seed-2701`,
  - whole-field compatible alignment mean `0.992037`,
  - whole-field tension fraction `0.001667`,
  - whole-field persistence fraction `0.983333`,
  - Hessian stability status `exploratory`, so `L1/L2` are not emitted for this run,
  - `9` emitted regions,
  - `0` under-resolved regions for this 30AC control landscape.
- Verification:
  - `./venv/bin/python -m pytest -q tests/test_p28_compute_flux_curvature_experience.py tests/test_p28_flux_curvature_experience_report_contract.py`
  - result: `15 passed`.

## **Step 6 - Report Contract**

- [x] Add report schema or schema-shaped contract:
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`.
- [x] Add validator and fixture:
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`,
  - `experiments/configs/p28_flux_curvature_experience_report_minimum_v1.json`.
- [x] Add dedicated contract tests:
  - `tests/test_p28_flux_curvature_experience_report_contract.py`.
- [x] Required fields:
  - `schema_id`,
  - `paper_id`,
  - `source_run`,
  - `source_landscape`,
  - `runtime_envelope`,
  - `detector_scope`,
  - `metric_layers`,
  - `analysis_provenance`,
  - `regions`,
  - `claim_ceiling`,
  - `blocked_claims`.
- [x] Required region fields:
  - `mask_source`,
  - `mask_comparability_class`,
  - `alignment_mean`,
  - `alignment_std`,
  - `tension_fraction`,
  - `use_integral`,
  - `occupancy_integral`,
  - `principal_curvature_alignment_mean`,
  - `curvature_class_use`,
  - `hessian_shape_class_use`,
  - `interpreted_geometry_class_use`,
  - `curvature_update_correlation`,
  - `induced_geometry_alignment_mean`,
  - `sampled_steps`,
  - `interpretation`.
- [x] Required `analysis_provenance` fields:
  - `analyzer_version`,
  - `input_artifact_hashes`,
  - `snapshot_cadence`,
  - `sampled_step_ids`,
  - `gradient_method`,
  - `hessian_method`,
  - `hessian_stability_status`,
  - `flux_source`,
  - `compatible_alignment_sign`,
  - `boundary_condition`,
  - `curvature_thresholds`,
  - `unavailable_layers`,
  - `eps`,
  - `thresholds`.

Acceptance:
- If a schema is added, add a validator and tests.
- If no schema is added, explicitly record why documentation-only is sufficient.

Implementation details:
- Schema:
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`.
- Validator:
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`.
- Minimum fixture:
  - `experiments/configs/p28_flux_curvature_experience_report_minimum_v1.json`.
- Contract tests:
  - `tests/test_p28_flux_curvature_experience_report_contract.py`.
- Locked report rules:
  - `claim_ceiling` must be `diagnostic`;
  - `detector_scope.non_promoting` must be `true`;
  - mandatory blocked claims include subjective experience, agency, semantic transfer, formal collapse, and formal spark;
  - `L0` metrics are required when `L0_flux_gradient.status=emitted`;
  - unavailable higher-layer metrics must remain `null` and must be synchronized with `analysis_provenance.unavailable_layers`;
  - `analysis_provenance.duplicate_J_step_policy` must record which repeated `post_J_postclamp` occurrence was used;
  - under-resolved regions must use `resolution_claim_ceiling=resolution_limited`;
  - `flux_source` is closed to `stored`, `reconstructed_operator`, or `unavailable`.
- Verification:
  - `./venv/bin/python -m pytest -q tests/test_p28_flux_curvature_experience_report_contract.py`
  - result: `10 passed`.

## **Step 7 - First Retrospective Comparison**

- [x] Run analyzer on the initial available target set.
- [x] Compare:
  - stable vs leaky retained-control candidates,
  - B17/B21 transit-bearing variants vs B8/B10 stable variants,
  - A10 vs A9 or earlier positive family where artifacts exist,
  - 26H envelope variants where artifacts exist.
- [x] Record whether the proxy separates known outcomes:
  - stable compatible use,
  - unused geometry,
  - engaged-under-tension geometry,
  - non-discriminating proxy.
- [x] Add null/randomized mask controls:
  - shifted masks,
  - rotated masks,
  - shuffled region labels,
  - or documented reason why a null mask is unavailable.
- [x] Add conservation/readback sanity check:
  - interpret alignment alongside mass/support occupancy,
  - do not classify empty regions as meaningful low-alignment evidence.

Acceptance:
- The first comparison may conclude the proxy is not useful.
- Negative results must be preserved as boundary evidence.
- Apparent regional signal must be compared against at least one null-mask or shuffled-label baseline before being treated as region-specific.

Implementation details:
- Step-7 runner:
  - `experiments/scripts/p28_run_retrospective_comparison.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step7_retrospective_comparison_summary_v1.json`.
- Human summary:
  - `outputs/p28/step7-retrospective-comparison-v1/p28_step7_retrospective_comparison_summary.md`.
- Per-run reports:
  - `outputs/p28/step7-retrospective-comparison-v1/reports/`.
- Per-run summaries:
  - `outputs/p28/step7-retrospective-comparison-v1/summaries/`.
- Batch result:
  - 149 existing `simulation-v22-cuda.py` stored-field telemetry runs analyzed;
  - 0 report-generation or contract-validation failures;
  - no simulation rerun and no core runtime change.
- Target coverage:
  - 30AC retained-control screen: 9 runs;
  - 30W and 30P known-leaky control screens: 18 runs;
  - A9 positive screen: 9 runs;
  - Step-30 full A10/control30AC/holdout panel: 27 runs;
  - B8/B10 stable transit baselines: 18 runs;
  - B17/B21 transit probes: 2 runs;
  - P26H Stage A/B envelope runs: 66 runs.
- L0 result:
  - stable 30AC vs known-leaky 30W/30P is non-discriminating at whole-field L0:
    - stable 30AC mean alignment `0.9910982590991494`;
    - leaky 30W/30P mean alignment `0.9923508478803493`;
    - stable 30AC mean tension `0.0019986528584969724`;
    - leaky 30W/30P mean tension `0.001361376603779521`;
    - interpretation: coarse whole-field compatible alignment does not detect leakage.
  - Step-30 A10 positive is discriminated as active/high-tension relative to holdout/control:
    - A10 positive mean alignment `0.42094073515653463`;
    - A10 positive mean tension `0.28465826515368314`;
    - holdout mean alignment `0.992146988723245`;
    - holdout mean tension `0.0013649150351861252`;
    - A10 positive mean region-vs-null alignment delta `0.41363884835907605`;
    - interpretation: the positive lane is not relaxed-compatible geometry; it is engaged-under-tension geometry.
  - A10 vs A9:
    - A10 has stronger region-specific contrast but more whole-field tension than A9;
    - this supports reading A10 as tuned event-support geometry, not as lower-tension dissipative stability.
  - B17/B21 vs B8/B10:
    - whole-field L0 is non-discriminating for transport;
    - B17/B21 remain globally compatible/stable by L0;
    - route-level claims remain blocked by 128x128 readback resolution and under-resolved channel masks.
  - P26H:
    - with-transit families show stronger region-vs-null contrast than stable non-transit families;
    - whole-field persistence does not cleanly improve;
    - interpretation is a diagnostic lead, not a transport claim.
  - P26H envelope effect:
    - runtime envelope is a major flux-curvature alignment driver;
    - `cell_1_stable` fixed-baseline `E0` has mean alignment `0.9701966513861792` and tension `0.006600334640844752`;
    - `cell_1_stable` P21E-style adaptive/homeostatic `E1` has mean alignment `0.7721815742337178` and tension `0.09971942754276962`;
    - `cell_1_stable` adaptive-i3/homeostat-off `E2` has mean alignment `0.8312860062904392` and tension `0.07219551475565755`;
    - interpretation: the same geometry is used differently by the flux under different runtime envelopes, and the P21E-style adaptive envelope substantially increases the tension surface;
    - boundary: this is a runtime-pressure/readback finding, not a new event, experience, spark, or collapse claim.
- Null/readback discipline:
  - every primitive-region report includes a deterministic shifted-mask same-area null result;
  - whole-field regions record `not_applicable` for shifted-mask nulls;
  - every comparison records occupancy and use integrals alongside alignment/tension/persistence.
- Layer result:
  - all 149 real retrospective reports remain L0-only;
  - `hessian_stability_status=exploratory` for all 149;
  - L1/L2 are intentionally unavailable rather than overclaimed from downsampled/noisy Hessian estimates.
- Step-7 verdict:
  - L0 is useful for distinguishing relaxed compatible geometry from active/tensioned event-support geometry;
  - L0 alone is not sufficient for leakage, channel-level transport, or curvature-class claims;
  - the P26H result changes the main interpretation: L0 is not a geometry-only diagnostic, but a geometry-by-runtime-envelope diagnostic;
  - Step 7B must stratify by envelope before Step 8 labels explanatory prose with Paper-27C evidence/inference categories.

Updated Step-7 conclusion:

```text
Whole-field L0 flux-gradient alignment is not a geometry-only discriminator.
It detects an interaction between authored geometry and runtime/domain envelope.

The same source geometry can show different alignment, tension, and persistence under different domain/homeostasis conditions.
```

Consequences:
- Do not attribute cross-envelope differences to source geometry without matched envelope controls.
- Treat P26H `E0/E1/E2/E3/E4` differences as runtime-pressure effects unless same-envelope source comparisons support a source effect.
- Reanalyze leakage and transit through localized masks only within matched envelope/domain strata.
- Read the Paper-28 experience proxy as `field-use-under-envelope`, not as static geometry quality.

## **Step 7B - Envelope-Stratified Localized Reanalysis**

- [x] Add Step-7B runner or mode that emits one row per matched region/envelope/mask stratum:
  - `source_family`,
  - `cell_or_landscape`,
  - `domain_envelope`,
  - `homeostasis_condition`,
  - `mask_class`,
  - `real_mask_alignment`,
  - `null_mask_alignment`,
  - `real_null_delta`,
  - `tension`,
  - `persistence`,
  - `use_integral`,
  - `occupancy_integral`.
- [x] Stratify all localized comparisons by:
  - source family,
  - cell/landscape,
  - domain envelope,
  - homeostasis condition,
  - mask class,
  - null-mask baseline.
- [x] Re-test unresolved Step-7 questions inside matched envelope strata:
  - 30AC vs 30W/30P under boundary/membrane masks within the same envelope;
  - B17/B21 vs B8/B10 under corridor/valley masks within the same envelope;
  - P26H with-transit vs non-transit families within each `E0/E1/E2/E3/E4` envelope;
  - adaptive i3 tension/persistence effects across source families.
- [x] Separate three effect classes:
  - envelope effect: same source, different envelope;
  - source geometry effect: different source, same envelope;
  - regional specificity: same source/envelope, real mask vs shifted/null mask.
- [x] Record `E4` i50 as a possible partial-recovery/counterexample condition rather than a simple adaptive failure.

Acceptance:
- No cross-envelope source claim without matched envelope controls.
- No regional claim without null-mask contrast.
- No leakage or transit conclusion from whole-field L0 alone.
- Envelope effect must be reported separately from source effect.
- Empty or low-occupancy regions must not be interpreted as meaningful low-alignment evidence.
- Step 7B may conclude that existing `128x128` telemetry is insufficient for route-level localization.

Implementation boundary:
- Step 7B uses existing Step-7 reports and existing stored telemetry unless a specific unresolved route-level question requires higher-resolution readback.
- Step 7B does not change `simulation-v22-cuda.py`, detector thresholds, claim gates, or source geometries.
- Step 7B remains diagnostic-only and non-promoting.

Implementation details:
- Step-7B reducer:
  - `experiments/scripts/p28_run_step7b_envelope_stratified_reanalysis.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step7b_envelope_stratified_localized_reanalysis_summary_v1.json`.
- Human summary:
  - `outputs/p28/step7b-envelope-stratified-localized-v1/p28_step7b_envelope_stratified_localized_reanalysis_summary.md`.
- Localized row table:
  - `outputs/p28/step7b-envelope-stratified-localized-v1/p28_step7b_localized_rows.csv`.
- Batch result:
  - 2544 localized region rows emitted from the 149 Step-7 reports;
  - 0 reducer failures;
  - no simulation rerun and no runtime change.
- Findings:
  - `envelope_effect_survives_localized_masks`:
    - confirmed runtime-envelope effect;
    - adaptive E1/E2 envelope differences versus E0 survive localized masks, not only whole-field averaging;
    - top localized alignment drops versus matched E0 are about `-0.86` in cytoplasm-support strata.
  - `stable_vs_leaky_controls_remains_weak_after_mask_stratification`:
    - localized L0 still does not become a clean retained-control leakage detector;
    - largest stable-vs-leaky membrane/boundary tension deltas remain small, around `0.002`.
  - `transit_probe_requires_region_and_resolution_caution`:
    - B17/B21 vs B8/B10 expose candidate route/hub differences;
    - several route/hub strata remain `under_resolved`, so this is exploratory localized readback, not transit proof.
  - `source_effect_must_be_reported_within_envelope`:
    - with-transit vs non-transit source differences appear in some envelope/mask strata;
    - source effects must be stated within matched envelopes because envelope effects are first-order.
  - `e4_i50_behaves_as_partial_recovery_condition`:
    - whole-field localized rows:
      - `E0`: alignment `0.9549390591067446`, tension `0.012376539373341251`, persistence `0.9888888888888889`;
      - `E1`: alignment `0.8569696568790571`, tension `0.06001385636519433`, persistence `0.16666666666666666`;
      - `E2`: alignment `0.8670680395350215`, tension `0.05554108393825736`, persistence `0.16666666666666666`;
      - `E4`: alignment `0.9712135256844971`, tension `0.006027757205145806`, persistence `0.5277777777777778`;
    - interpretation: `E4/i50` recovers high alignment and low tension relative to `E1/E2`, but does not recover baseline persistence;
    - boundary: treat `E4` as a partial-recovery/counterexample runtime condition, not as a generic adaptive-envelope failure.
- Step-7B verdict:
  - the P28 L0 experience proxy should be interpreted as `field-use-under-envelope`;
  - localized analysis confirms that runtime envelope can dominate source-family contrasts;
  - L0 remains insufficient for leakage detection and channel-level transit proof;
  - Step 7C must decompose adaptive interval vs homeostasis before Step 8 labels mechanisms.

Step-7B conclusion:

```text
Envelope-stratified localized analysis confirms that runtime/domain envelope effects survive regional mask stratification.
P28 L0 should be interpreted as a diagnostic of geometry-use under runtime pressure, not as a standalone detector of leakage, transit, or structural success.
```

Additional details:
- The strongest localized L0 shifts occur in cytoplasm/support regions, where adaptive i3 conditions sharply reduce alignment relative to matched E0 fixed-baseline strata.
- Stable-vs-leaky controls remain weakly separated after localization, so L0 should not be treated as a leakage detector.
- Transit-region signals remain exploratory because route/hub evidence is limited by run count and `128x128` mask resolution.
- `E4/i50` behaves as a partial recovery condition: alignment and tension recover relative to `E1/E2`, but persistence remains below `E0`.
- The correct Step-7B outcome is runtime-pressure-sensitive geometry-use diagnostics, not claim promotion.

## **Step 7C - Envelope Mechanism Decomposition**

- [x] Add Step-7C reducer or mode that separates:
  - adaptive interval effect,
  - homeostasis effect,
  - source-family effect,
  - mask-region effect.
- [x] Run required contrasts:
  - `E0` fixed baseline vs `E1` adaptive i3 with homeostasis on;
  - `E0` fixed baseline vs `E2` adaptive i3 with homeostasis off;
  - `E1` adaptive i3 with homeostasis on vs `E2` adaptive i3 with homeostasis off;
  - `E1/E2` adaptive i3 vs `E4` adaptive i50;
  - all contrasts stratified by source family and mask class.
- [x] Test the Step-7C hypothesis:
  - adaptive i3 cadence is the main pressure source;
  - homeostasis modulates but does not fully explain it;
  - i50 behaves as partial recovery.
- [x] Emit explicit effect summaries:
  - `adaptive_interval_effect`,
  - `homeostasis_effect`,
  - `source_family_effect_within_envelope`,
  - `mask_region_effect_within_source_envelope`.

Acceptance:
- Do not collapse adaptive interval and homeostasis into one envelope label.
- Report cadence/adaptive-interval effect separately from homeostasis effect.
- Report source-family effect only within matched envelope and mask strata.
- No event, leakage, transit, experience, agency, spark, or collapse claim is promoted.

Implementation boundary:
- Step 7C consumes Step-7B localized rows and existing P26H/Step-7 reports.
- Step 7C does not rerun simulation unless the decomposition exposes a specific missing contrast.
- Step 7C remains diagnostic-only and non-promoting.

Implementation details:
- Step-7C reducer:
  - `experiments/scripts/p28_run_step7c_envelope_mechanism_decomposition.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step7c_envelope_mechanism_decomposition_summary_v1.json`.
- Human summary:
  - `outputs/p28/step7c-envelope-mechanism-decomposition-v1/p28_step7c_envelope_mechanism_decomposition_summary.md`.
- Input:
  - `outputs/p28/step7b-envelope-stratified-localized-v1/p28_step7b_localized_rows.csv`.
- Batch result:
  - 1299 P26H localized rows consumed;
  - no simulation rerun;
  - no runtime, detector, source, or claim-gate change.
- Whole-field envelope means:
  - `E0`: alignment `0.9549390591067446`, tension `0.012376539373341251`, persistence `0.9888888888888889`;
  - `E1`: alignment `0.8569696568790571`, tension `0.06001385636519433`, persistence `0.16666666666666666`;
  - `E2`: alignment `0.8670680395350215`, tension `0.05554108393825736`, persistence `0.16666666666666666`;
  - `E3`: alignment `0.9522646579268571`, tension `0.013859038561707462`, persistence `0.9861111111111112`;
  - `E4`: alignment `0.9712135256844971`, tension `0.006027757205145806`, persistence `0.5277777777777778`.
- Whole-field effect deltas:
  - `E1 - E0`: alignment `-0.09796940222768746`, tension `0.04763731699185308`, persistence `-0.8222222222222223`;
  - `E2 - E0`: alignment `-0.08787101957172305`, tension `0.043164544564916106`, persistence `-0.8222222222222223`;
  - `E1 - E2`: alignment `-0.01009838265596441`, tension `0.004472772426936972`, persistence `0.0`;
  - `E3 - E0`: alignment `-0.0026744011798874867`, tension `0.0014824991883662115`, persistence `-0.002777777777777768`;
  - `E4 - E1`: alignment `0.11424386880544002`, tension `-0.053986099160048526`, persistence `0.36111111111111116`;
  - `E4 - E0`: alignment `0.016274466577752555`, tension `-0.006348782168195445`, persistence `-0.46111111111111114`.
- Matched localized effect magnitudes:
  - `adaptive_i3_with_homeostasis_vs_fixed`:
    - mean absolute alignment delta `0.23640132410364942`;
    - mean absolute tension delta `0.11363939675970262`;
    - mean absolute persistence delta `0.7205284552845529`.
  - `adaptive_i3_without_homeostasis_vs_fixed`:
    - mean absolute alignment delta `0.22572503349111492`;
    - mean absolute tension delta `0.10210078681084463`;
    - mean absolute persistence delta `0.7156165311653117`.
  - `homeostasis_at_adaptive_i3`:
    - mean absolute alignment delta `0.057749412171544126`;
    - mean absolute tension delta `0.04142696689509157`;
    - mean absolute persistence delta `0.018800813008130083`.
  - `homeostasis_at_fixed_domain`:
    - mean absolute alignment delta `0.003049785516878979`;
    - mean absolute tension delta `0.0014488318866875641`;
    - mean absolute persistence delta `0.020494579945799462`.
  - `i50_recovery_vs_i3_homeostasis`:
    - mean absolute alignment delta `0.23252294702435058`;
    - mean absolute tension delta `0.11024990495863565`;
    - mean absolute persistence delta `0.5340447154471545`.
  - `i50_residual_vs_fixed`:
    - mean absolute alignment delta `0.03366734460412731`;
    - mean absolute tension delta `0.017258499305924973`;
    - mean absolute persistence delta `0.22611788617886178`.
- Mask-region decomposition:
  - for `E2 - E0`, membrane-boundary and cytoplasm-support masks carry the largest mean absolute alignment deltas:
    - membrane-boundary mean absolute delta `0.4175814907170269`;
    - cytoplasm-support mean absolute delta `0.32890409212247407`;
  - source-family spread is also strongest under adaptive i3 membrane-boundary strata, so source-family effects must remain within-envelope statements.
- Step-7C verdict:
  - `supported_by_existing_l0_p26h_readback`;
  - adaptive i3/domain cadence is the dominant L0 pressure source;
  - homeostasis modulates the surface but does not explain the main disruption alone;
  - fixed-domain homeostasis has negligible L0 effect relative to adaptive i3;
  - `E4/i50` restores alignment and tension but does not restore E0-like persistence;
  - boundary: this is diagnostic L0 decomposition, not causal proof and not claim promotion.

Step-7C conclusion:

```text
The dominant runtime-pressure effect in P26H is adaptive i3/domain cadence, not homeostasis alone.
E2 keeps homeostasis off but remains close to E1 and far from fixed-domain E0, including the same persistence collapse.
Homeostasis mildly modulates alignment and tension at adaptive i3 but does not explain the main effect.
```

Channel-separation result:
- `E4/i50` behaves as a partial recovery condition:
  - alignment and tension recover relative to i3 and reach fixed-like values;
  - persistence remains substantially below E0.
- L0 persistence should be treated as a separate temporal-continuity channel, not merely a byproduct of mean alignment/tension.
- P28 L0 channels separate under envelope changes:
  - alignment tracks compatible directionality,
  - tension tracks conflicted engagement,
  - persistence tracks temporal continuity of compatible use.
- Do not describe `E4` as fixed-like without qualification; describe it as alignment/tension recovered and persistence not recovered.

## **Step 7D - L0 Diagnostic Boundary and Envelope Synthesis**

- [x] Add a synthesis-only boundary record that freezes Step-7/7B/7C findings before Step 8.
- [x] Record the final L0 diagnostic boundary:
  - whole-field L0 does not detect leaky controls;
  - localized L0 still does not make leakage separable;
  - A10 is active/tensioned, not cleanly relaxed;
  - transit remains exploratory and region/resolution-dependent;
  - runtime envelope is a major L0 driver;
  - adaptive i3 cadence is the dominant envelope disruption;
  - homeostasis modulates but does not dominate;
  - i50 partially recovers alignment/tension but not persistence;
  - L1/L2 remain unavailable on real retrospective artifacts.
- [x] Add the candidate Paper-28 synthesis sentence:
  - `P28 L0 flux-gradient alignment is a runtime-pressure-sensitive geometry-use diagnostic whose alignment, tension, and persistence channels can separate under domain-envelope changes.`
- [x] Confirm no additional analysis is required before Step 8 evidence labeling.

Acceptance:
- Step 7D is synthesis-only.
- Step 7D must not run new simulations or change artifact producers.
- Step 7D must preserve diagnostic-only/non-promoting boundaries.
- Step 7D must explicitly block experience, agency, leakage, transit, spark, collapse, and PyGRC-equivalent event claims.

Implementation details:
- Step-7D builder:
  - `experiments/scripts/p28_build_step7d_l0_boundary_synthesis.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json`.
- Human summary:
  - `outputs/p28/step7d-l0-boundary-synthesis-v1/p28_step7d_l0_diagnostic_boundary_synthesis.md`.
- Source summaries consumed:
  - `experiments/configs/p28_step7_retrospective_comparison_summary_v1.json`;
  - `experiments/configs/p28_step7b_envelope_stratified_localized_reanalysis_summary_v1.json`;
  - `experiments/configs/p28_step7c_envelope_mechanism_decomposition_summary_v1.json`.
- Frozen findings:
  - `whole_field_l0_does_not_detect_leaky_controls`;
  - `localized_l0_does_not_make_leakage_separable`;
  - `a10_positive_is_active_tensioned_not_relaxed`;
  - `transit_remains_exploratory`;
  - `runtime_envelope_is_major_l0_driver`;
  - `adaptive_i3_cadence_dominates_homeostasis`;
  - `i50_partial_recovery_not_fixed_like`;
  - `l0_channels_separate_under_envelope_change`;
  - `l1_l2_unavailable_on_real_retrospective_artifacts`;
  - `l0_is_not_general_geometry_quality_score`.
- Blocked claims:
  - subjective experience;
  - agency;
  - semantic transfer;
  - formal collapse;
  - formal spark;
  - PyGRC-equivalent event semantics;
  - leakage detection from L0;
  - transit proof from L0;
  - curvature-class claim from unstable Hessian;
  - fixed-like E4 without persistence qualification;
  - general geometry-quality ranking from L0.
- Paper-27C labeling plan emitted for Step 8:
  - `measured_outcome`: reported L0 values, shifted-mask null deltas, Step-7B effect deltas;
  - `inferred_mechanism`: adaptive i3 cadence as main pressure source, homeostasis as modulator, i50 as partial recovery;
  - `recorded_design_intent`: A10 event-support intent, B17/B21 transit-bearing design intent, P26H/P21E envelope definitions;
  - `unsupported_speculation`: subjective experience, agency, spark/collapse, semantic transfer, leakage or transit proof from L0 alone.
- `step8_ready=true`.

## **Step 8 - Evidence and Inference Discipline**

- [x] Apply Paper-27C labels in every interpretation:
  - `measured_outcome`,
  - `recorded_design_intent`,
  - `inferred_mechanism`,
  - `unsupported_speculation`.
- [x] For any statement that a region absorbs, routes, buffers, confines, or transfers:
  - cite regional flux/alignment evidence,
  - otherwise mark as inferred mechanism.
- [x] Prefer `bounded flux/readback` over `transfer` unless stronger semantic gates are explicitly satisfied.

Acceptance:
- No mechanism explanation may be presented as measurement unless directly computed.
- No line numbers may be cited unless inspected exactly.

Implementation details:
- Step-8 builder:
  - `experiments/scripts/p28_build_step8_evidence_inference_labels.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step8_evidence_inference_labeling_summary_v1.json`.
- Human summary:
  - `outputs/p28/step8-evidence-inference-labels-v1/p28_step8_evidence_inference_labeling_summary.md`.
- Source artifact:
  - `experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json`.
- Result:
  - 10 frozen Step-7D findings labeled;
  - `current_state_only=true`;
  - `not_p28_completion=true`;
  - `step9_ready=true`.
- Current-state boundary:
  - Step 8 records the current L0 evidence discipline;
  - Step 8 does not declare P28 complete;
  - later P28 work may still add higher-resolution telemetry, L1/L2 Hessian-stable runs, L3 curvature-update analysis, L4 induced-geometry alignment, or new envelope tests.
- Labeled findings:
  - `whole_field_l0_does_not_detect_leaky_controls`: `measured_outcome`;
  - `localized_l0_does_not_make_leakage_separable`: `measured_outcome`;
  - `a10_positive_is_active_tensioned_not_relaxed`: `measured_outcome`;
  - `transit_remains_exploratory`: `measured_outcome`;
  - `runtime_envelope_is_major_l0_driver`: `measured_outcome`;
  - `adaptive_i3_cadence_dominates_homeostasis`: `measured_outcome` + `inferred_mechanism`;
  - `i50_partial_recovery_not_fixed_like`: `measured_outcome`;
  - `l0_channels_separate_under_envelope_change`: `measured_outcome`;
  - `l1_l2_unavailable_on_real_retrospective_artifacts`: `measured_outcome`;
  - `l0_is_not_general_geometry_quality_score`: `measured_outcome`.
- Required qualifications:
  - L0 is not a general geometry-quality score;
  - E4/i50 is alignment/tension recovered but persistence not recovered;
  - leakage and transit are not proven by L0;
  - adaptive i3 cadence is an inferred pressure source from matched L0 contrasts, not causal proof;
  - this is the current L0 state, not the end of P28.
- Future P28 open paths:
  - higher-resolution telemetry/readback for route and membrane masks;
  - Hessian-stable L1/L2 runs or alternative second-derivative smoothing gates;
  - L3 curvature-update analysis with sufficient cadence;
  - operator/geometry-provenance-safe L4 induced-geometry alignment;
  - new envelope tests that isolate domain adaptation from time-step, homeostasis, and boundary effects;
  - new source families only after preserving envelope-stratified comparisons.

## **Step 9 - README and Guide Integration**

- [x] Register Paper 28 and 28A in `experiments/README.md`.
- [x] Register Paper 28 in top-level `README.md`.
- [x] Update `FirstPassGuide.md` and `QuickStart.md` with initial Paper-28 diagnostic positioning.
- [ ] Deferred refresh:
  - update README/guide docs with Step-7D/8 current-state conclusion;
  - add future P28 open paths;
  - add Step-10 continuation plan once available.

Acceptance:
- The docs must position Paper 28 as diagnostic and non-promoting.
- The deferred refresh should happen after Step 10, so docs can include both current L0 meaning and the next continuation path.

Implementation details:
- `experiments/README.md` now lists Paper 28 in the paper index and companion docs.
- Top-level `README.md` identifies Paper 28 as the first post-27 diagnostic layer.
- `FirstPassGuide.md` and `QuickStart.md` route new exploration through the Paper-28 caution when experience language is used.
- Step-9 refresh status:
  - `deferred_until_next_public_docs_refresh`;
  - not a technical blocker for Steps 10 or 11.

## **Step 10 - P28 L0 Current-State Closeout and Higher-Layer Continuation Plan**

- [x] Add a Step-10 current-state closeout artifact that consumes:
  - Step 7D L0 diagnostic boundary synthesis;
  - Step 8 evidence/inference labeling summary.
- [x] Ratify the L0 current-state boundary:
  - L0 is valid as a bounded runtime-pressure-sensitive geometry-use diagnostic;
  - L0 is not a general geometry-quality score;
  - L0 does not prove leakage, transit, experience, agency, spark, collapse, or semantic transfer;
  - L0 is current-state evidence, not P28 completion.
- [x] Add a higher-layer readiness table:
  - `L1/L2`: blocked pending Hessian stability;
  - `L3`: blocked pending cadence/curvature-update feasibility;
  - `L4`: blocked pending operator/induced-geometry provenance;
  - higher-resolution telemetry: conditional if L1/L2 fail on current artifacts.
- [x] Choose the next executable P28 step.
- [x] Expected recommendation:
  - proceed to Step 11, Hessian stability and curvature-layer feasibility probe.

Acceptance:
- Step 10 must not rerun analysis or simulations.
- Step 10 must not close P28.
- Step 10 must preserve the Step-8 current-state boundary.
- Step 10 must make the next technical path explicit.

Implementation boundary:
- Step 10 is a decision/closeout artifact for the L0 layer only.
- Step 10 does not modify the analyzer, runtime, or detector thresholds.

Implementation details:
- Step-10 builder:
  - `experiments/scripts/p28_build_step10_l0_current_state_closeout.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step10_l0_current_state_closeout_summary_v1.json`.
- Human summary:
  - `outputs/p28/step10-l0-current-state-closeout-v1/p28_step10_l0_current_state_closeout_summary.md`.
- Source artifacts:
  - `experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json`;
  - `experiments/configs/p28_step8_evidence_inference_labeling_summary_v1.json`.
- Result:
  - L0 current state closed for the current layer only;
  - P28 is not closed;
  - `step11_ready=true`;
  - next executable step is Step 11.
- Higher-layer readiness:
  - `L1_flux_principal_curvature`: `blocked_pending_hessian_stability`;
  - `L2_curvature_classes`: `blocked_pending_hessian_stability_and_C_energy_convention`;
  - `L3_curvature_update`: `blocked_pending_cadence_and_curvature_update_feasibility`;
  - `L4_induced_geometry`: `blocked_pending_operator_or_induced_geometry_provenance`;
  - higher-resolution telemetry: conditional if Step 11 blocks L1/L2 on current artifacts.

## **Step 11 - Hessian Stability and Curvature-Layer Feasibility Probe**

- [x] Probe whether L1/L2 can be emitted on any existing artifact family without unstable Hessian artifacts.
- [x] Compare at least two Hessian reconstruction methods or smoothing settings:
  - current central-difference vs smooth3 stability check;
  - at least one additional smoothing/stencil setting if feasible.
- [x] Test curvature-class label stability:
  - neutral Hessian classes must agree within tolerance;
  - interpreted geometry classes remain blocked unless C/energy convention is calibrated.
- [x] Test dominant eigenvector direction stability:
  - eigenvector alignment must pass a declared tolerance before L1 flux-principal-curvature alignment can be emitted.
- [x] Produce a feasibility verdict:
  - `L1_L2_feasible_on_existing_artifacts`,
  - `L1_L2_blocked_pending_higher_resolution`,
  - or `L1_L2_blocked_pending_hessian_method_revision`.

Acceptance:
- If Hessian labels/eigenvectors are unstable, L1/L2 remain blocked.
- If L1/L2 remain blocked, the next continuation should be higher-resolution telemetry design, not curvature overclaiming.
- No semantic basin/ridge/saddle claim is allowed from neutral Hessian classes unless C/energy convention is separately calibrated.

Implementation boundary:
- Step 11 is a feasibility probe, not a claim-promotion step.
- Step 11 may use existing artifacts first; new telemetry is only proposed if existing artifacts fail feasibility.

Implementation details:
- Step-11 probe:
  - `experiments/scripts/p28_probe_step11_hessian_stability.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step11_hessian_stability_feasibility_summary_v1.json`.
- Human summary:
  - `outputs/p28/step11-hessian-stability-feasibility-v1/p28_step11_hessian_stability_feasibility_summary.md`.
- Source artifacts:
  - all 149 Step-7 report JSONs under `outputs/p28/step7-retrospective-comparison-v1/reports/`.
- Methods tested:
  - `central_raw`;
  - `smooth3_central`;
  - `smooth5_central`.
- Threshold policy:
  - class agreement minimum `0.85`;
  - dominant eigenvector alignment minimum `0.75`;
  - threshold source: 35th percentile of raw max absolute Hessian eigenvalue per run.
- Result:
  - 149 runs probed;
  - 0 conservative all-pair passes;
  - 0 smoothed-pair passes;
  - verdict: `L1_L2_blocked_pending_higher_resolution_or_method_revision`.
- Pair summaries:
  - `central_raw_vs_smooth3_central`:
    - pass count `0`;
    - mean class agreement `0.5529469633778189`;
    - mean dominant eigenvector alignment `0.7430718910103129`.
  - `central_raw_vs_smooth5_central`:
    - pass count `0`;
    - mean class agreement `0.4130130975234644`;
    - mean dominant eigenvector alignment `0.6670648501891013`.
  - `smooth3_central_vs_smooth5_central`:
    - pass count `0`;
    - mean class agreement `0.5348101973763921`;
    - mean dominant eigenvector alignment `0.7208267507542165`.
- Interpretation:
  - no tested method pair passes the declared Hessian stability gate, including smooth3-vs-smooth5;
  - current stored `128x128` retrospective artifacts do not support reportable L1/L2 curvature classes or principal-curvature alignment under this policy;
  - next continuation should be higher-resolution telemetry design or formally revised Hessian method, not curvature overclaiming.
- Claim boundary:
  - no L1/L2 curvature claims are promoted by this feasibility probe;
  - neutral Hessian classes are not semantic basin/ridge/saddle claims;
  - interpreted geometry classes remain blocked pending C/energy convention calibration.

## **Step 12 - 512 Readback Resolution Probe for L1/L2 Feasibility**

- [x] Test whether the Step-11 L1/L2 block is caused by `128x128` readback downsampling rather than by the Hessian method itself.
- [x] Run a bounded 512-readback probe without persistent simulation-code changes:
  - use existing `simulation-v22-cuda.py`;
  - set `RC_READBACK_FIELD_DOWNSAMPLE=1` only through the run environment;
  - set `RC_FIELD_PERSIST_DOWNSAMPLE=1` only through the run environment so scalar readback metadata matches full-resolution field persistence;
  - keep the compiled source field, solver, detector gates, and envelope CLI semantics unchanged.
- [x] Use a minimal envelope panel:
  - alias `cell_1_stable`;
  - seed `2701`;
  - envelopes `E0_p26g_fixed_baseline`, `E1_p21e_dt_drop_adaptive_homeostat_i3`, `E2_adaptive_i3_homeostat_off`, `E4_p21e_adaptive_homeostat_i50_counterexample`;
  - `120` headless steps;
  - four CUDA devices in parallel when available.
- [x] Compare against existing `128x128` P26H Stage-A artifacts:
  - matched early-window steps only for fair 128-vs-512 comparison;
  - dense 512 early-window samples separately labeled as feasibility-only evidence.
- [x] Re-run the Step-11 Hessian stability gate on:
  - `128_matched_window`;
  - `512_matched_steps`;
  - `512_dense_120`.
- [x] Report L0 sanity deltas alongside Hessian stability:
  - compatible alignment;
  - tension fraction;
  - persistence fraction;
  - sampled step count.

Acceptance:
- If `512_matched_steps` or `512_dense_120` passes the Hessian stability gate where `128_matched_window` fails, Step 12 supports a higher-resolution telemetry campaign before revising Hessian math.
- If 512 remains unstable, Step 12 supports method revision and/or alternative curvature estimators before any L1/L2 claim.
- Step 12 does not promote L1/L2 by itself; it only tests feasibility.

Implementation boundary:
- Step 12 is a readback-resolution probe, not a new source-geometry experiment.
- Step 12 does not permanently edit `simulation-v22-cuda.py`.
- Step 12 does not change detector thresholds, solver equations, source geometry, or claim gates.

Implementation details:
- Step-12 runner:
  - `experiments/scripts/p28_run_step12_512_readback_probe.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json`.
- Human summary:
  - `outputs/p28/step12-512-readback-resolution-probe-v1/p28_step12_512_readback_resolution_probe_summary.md`.
- Probe boundary:
  - source alias `cell_1_stable`;
  - seed `2701`;
  - envelopes `E0`, `E1`, `E2`, and `E4`;
  - 120 steps;
  - `simulation-v22-cuda.py` unchanged;
  - `RC_READBACK_FIELD_DOWNSAMPLE=1` and `RC_FIELD_PERSIST_DOWNSAMPLE=1` set only through the run environment.
- Run result:
  - four CUDA runs completed successfully;
  - zero simulation failures;
  - wall time per run approximately `82.569` to `87.309` seconds.
- Mode summary:
  - `128_matched_window`:
    - `n=4`;
    - conservative Hessian pass count `0`;
    - smoothed-pair pass count `0`;
    - mean L0 alignment `0.9559116986634126`;
    - mean L0 tension `0.011333361397700104`;
    - mean L0 persistence `1.0`.
  - `512_matched_steps`:
    - `n=4`;
    - conservative Hessian pass count `0`;
    - smoothed-pair pass count `0`;
    - mean L0 alignment `0.9511905084002951`;
    - mean L0 tension `0.014408402870929577`;
    - mean L0 persistence `1.0`.
  - `512_dense_120`:
    - `n=4`;
    - conservative Hessian pass count `0`;
    - smoothed-pair pass count `0`;
    - mean L0 alignment `0.9661798302267579`;
    - mean L0 tension `0.011639541807798305`;
    - mean L0 persistence `0.875`.
- Interpretation:
  - full-resolution readback does not resolve the Hessian stability gate;
  - E1/E2 512 runs improve raw-vs-smooth class agreement and eigenvector agreement relative to 128 on matched early steps, but not enough to pass the declared L1/L2 gate;
  - E0/E4 dense 512 runs improve raw-vs-smooth class agreement over matched two-step 512, showing cadence/sample-count matters, but smooth3-vs-smooth5 remains below threshold;
  - L1/L2 remain blocked pending method revision, additional smoothing policy, or different telemetry design.
- Claim boundary:
  - Step 12 does not promote L1/L2 curvature claims.

## **Step 13 - Curvature Estimator Revision and L1/L2 Salvage Decision**

- [x] Test whether L1/L2 fail because the current Hessian estimator is too brittle rather than because curvature-direction diagnostics are impossible.
- [x] Add revised Hessian scale-space estimators over existing artifacts:
  - smoothed Hessian with declared smoothing radii;
  - cross-scale neutral Hessian class agreement;
  - cross-scale dominant curvature-direction agreement.
- [x] Add a structure-tensor direction proxy as a fallback:
  - compute dominant orientation from smoothed `gradC` structure tensors;
  - treat it as a direction proxy only, not as Hessian curvature class evidence.
- [x] Re-evaluate both estimator families over:
  - existing Step-7 `128x128` artifacts;
  - Step-12 `512_dense_120` artifacts.
- [x] Produce a salvage verdict:
  - `L1_L2_feasible_with_revised_scale_space_hessian_on_subset`;
  - `L1_L2_partial_hessian_feasibility_requires_policy_review`;
  - `hessian_L1_L2_blocked_structure_tensor_direction_proxy_feasible`;
  - `L1_L2_blocked_after_estimator_revision_probe`.

Acceptance:
- No L1/L2 metric is emitted unless the revised estimator passes a declared stability gate.
- If Hessian classing remains unstable but structure-tensor direction is stable, the result may support only a direction proxy, not L2 curvature classes.
- If only subset-level feasibility passes, scope must remain subset-local and non-promoting.
- No semantic basin/ridge/saddle claim is allowed from neutral Hessian classes without C/energy convention calibration.

Implementation boundary:
- Step 13 is a method probe, not a new simulation campaign.
- Step 13 does not change `simulation-v22-cuda.py`, source geometry, runtime envelopes, or detector gates.
- Step 13 may revise analysis policy, but must record all thresholds and smoothing choices explicitly.

Implementation details:
- Step-13 probe:
  - `experiments/scripts/p28_probe_step13_curvature_estimator_revision.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step13_curvature_estimator_revision_summary_v1.json`.
- Human summary:
  - `outputs/p28/step13-curvature-estimator-revision-v1/p28_step13_curvature_estimator_revision_summary.md`.
- Source artifacts:
  - 149 Step-7 `128x128` reports;
  - four Step-12 `512_dense_120` reports.
- Estimator policy:
  - Hessian scale-space:
    - box smoothing radii `1`, `2`, and `4`;
    - central-difference Hessian after smoothing;
    - per-scale 35th-percentile max absolute Hessian eigenvalue threshold;
    - pass requires class agreement at least `0.85` and dominant direction alignment at least `0.75`.
  - Structure-tensor proxy:
    - box smoothing radii `1`, `2`, and `4` over `gradC` structure tensor components;
    - pass requires dominant direction alignment at least `0.85` and anisotropy confidence mean at least `0.10`;
    - direction proxy only, no Hessian class or semantic basin/ridge/saddle claim.
- Result:
  - rows probed: `153`;
  - failures: `0`;
  - verdict: `hessian_L1_L2_blocked_structure_tensor_direction_proxy_feasible`.
- Hessian scale-space:
  - conservative all-pair pass count: `0`;
  - adjacent-pair pass count: `0`;
  - `box3_vs_box5` mean class agreement `0.5350614271347065`, mean direction alignment `0.7205466258274359`;
  - `box3_vs_box9` mean class agreement `0.4015410667846338`, mean direction alignment `0.656162291578811`;
  - `box5_vs_box9` mean class agreement `0.4345501923161458`, mean direction alignment `0.6732819321514957`.
- Structure-tensor direction proxy:
  - conservative all-pair pass count: `114` of `153`;
  - adjacent-pair pass count: `153` of `153`;
  - Step-12 `512_dense_120` conservative pass count: `4` of `4`;
  - Step-7 `128x128` conservative pass count: `110` of `149`;
  - `tensor3_vs_tensor5` pass count `153`, mean direction alignment `0.965040137467983`, mean anisotropy confidence `0.501190920719071`;
  - `tensor5_vs_tensor9` pass count `153`, mean direction alignment `0.9367252835497561`, mean anisotropy confidence `0.3398436265395294`;
  - `tensor3_vs_tensor9` pass count `114`, mean direction alignment `0.8751674641442346`, mean anisotropy confidence `0.34651083554690354`.
- Interpretation:
  - true Hessian-based L1/L2 remains blocked;
  - stable direction evidence exists through the structure-tensor proxy;
  - the proxy can support a future L1-direction diagnostic, but not L2 curvature-class emission;
  - the 39 conservative tensor failures are mainly borderline long-scale `tensor3_vs_tensor9` failures, so any promotion would require a declared adjacent-scale or scale-local policy rather than silent threshold relaxation.
- Claim boundary:
  - Step 13 does not promote semantic basin/ridge/saddle claims;
  - Step 13 does not promote subjective experience, agency, spark, collapse, or transfer language.

## **Step 14 - L1d Structure-Tensor Direction Diagnostic**

- [x] Define `L1d_structure_tensor_direction_proxy` as a bounded direction-channel diagnostic:
  - `A_tensor_dir = ((J_C dot e_tensor)^2) / (|J_C|^2 + eps)`;
  - `e_tensor` is the dominant orientation of the smoothed `gradC` structure tensor;
  - this is orientation-channel alignment, not Hessian principal-curvature alignment.
- [x] Gate L1d emission by adjacent-scale tensor stability:
  - require stable direction between radii `1` and `2`;
  - require stable direction between radii `2` and `4`;
  - report radius `1` versus `4` as a conservative long-scale warning, not as the default emission gate.
- [x] Gate L1d emission by anisotropy confidence:
  - isotropic/flat regions must not emit direction claims even when directions are numerically stable.
- [x] Preserve Step-7B/7C discipline:
  - report by region and envelope;
  - compare against shifted-mask nulls for non-whole-field regions;
  - compare L1d regional deltas against L0 regional deltas.
- [x] Keep blocked layers explicit:
  - Hessian L1 remains blocked;
  - L2 curvature classes remain blocked;
  - L3/L4 remain unavailable unless separately implemented.

Acceptance:
- L1d may emit only where adjacent-scale tensor direction and anisotropy gates pass.
- L1d must not be described as Hessian curvature, basin/ridge/saddle classing, or semantic event evidence.
- Regional L1d interpretation requires null-mask comparison.
- Step 14 succeeds if it produces a bounded L1d diagnostic summary and a clear added-value comparison against L0.

Implementation boundary:
- Step 14 is an analysis-layer extension over existing artifacts.
- Step 14 does not change `simulation-v22-cuda.py`, source geometry, runtime envelopes, or detector gates.
- Step 14 does not alter the Step-6 report schema; it is a separate continuation artifact unless later promoted into the report contract.

Implementation details:
- Step-14 diagnostic:
  - `experiments/scripts/p28_run_step14_l1d_structure_tensor_diagnostic.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step14_l1d_structure_tensor_diagnostic_summary_v1.json`.
- Human summary:
  - `outputs/p28/step14-l1d-structure-tensor-diagnostic-v1/p28_step14_l1d_structure_tensor_diagnostic_summary.md`.
- Source artifacts:
  - 149 Step-7 `128x128` reports;
  - four Step-12 `512_dense_120` reports.
- Metric definition:
  - `L1d_structure_tensor_direction_proxy`;
  - `A_tensor_dir = ((J_C dot e_tensor)^2) / (|J_C|^2 + eps)`;
  - `e_tensor` from dominant eigenvector of smoothed `gradC` structure tensor at radius `2`;
  - adjacent-scale gate: `min(direction_alignment_r1_r2, direction_alignment_r2_r4) >= 0.85`;
  - anisotropy gate: mean anisotropy confidence `>= 0.10`;
  - non-whole-field regions use shifted same-area null masks.
- Result:
  - verdict: `L1d_structure_tensor_direction_diagnostic_emits_with_region_scope`;
  - failures: `0`;
  - total rows: `2580`;
  - emitted rows: `1232`;
  - regional rows: `2427`;
  - emitted regional rows: `1166`;
  - whole-field emitted rows: `66`;
  - emitted regional cases where L1d adds real/null signal over L0: `287`.
- Emitted metric means:
  - L1d alignment mean `0.7481124025751409`;
  - adjacent-scale stability mean `0.900940578998661`;
  - conservative long-scale stability mean `0.880083291507962`;
  - anisotropy confidence mean `0.4424663706295933`.
- Emitted region classes:
  - membrane boundary `457`;
  - cytoplasm support `236`;
  - reserve shoulder buffer `23`;
  - valley corridor `68`;
  - nucleus identity anchor `145`;
  - organelle baffle `212`;
  - routing hub `25`.
- Interpretation:
  - L1d is usable as a flux-channel orientation diagnostic with regional scope;
  - L1d adds region-specific real/null signal beyond L0 in a bounded subset;
  - Hessian L1, L2 curvature classes, and semantic curvature claims remain blocked.
- Claim boundary:
  - L1d is not Hessian principal curvature;
  - L1d is not basin/ridge/saddle classing;
  - L1d is not evidence for subjective experience, agency, spark, collapse, or transfer.

## **Step 15 - L0/L1d Diagnostic Ladder Synthesis**

- [x] Freeze the current working P28 diagnostic ladder:
  - `L0_flux_gradient`: working bounded diagnostic;
  - `L1d_structure_tensor_direction_proxy`: working bounded direction diagnostic;
  - Hessian L1/L2: blocked;
  - L3/L4: unavailable.
- [x] Evaluate whether L1d revises any Step-7D frozen L0 findings:
  - leakage boundary;
  - transit boundary;
  - envelope-pressure interpretation;
  - A10 active/tensioned interpretation.
- [x] Summarize where L1d adds signal beyond L0:
  - real mask versus shifted null mask;
  - region-class distribution;
  - group-level distribution.
- [x] Preserve claim boundaries:
  - no Hessian principal-curvature claim from L1d;
  - no basin/ridge/saddle class claim from L1d;
  - no leakage/transit proof from L0/L1d alone;
  - no subjective experience, agency, spark, collapse, or transfer claim.
- [x] Recommend the next P28 continuation:
  - promote L1d into the formal report schema;
  - pursue L3/L4 feasibility;
  - or freeze P28 current state.

Acceptance:
- Step 15 must distinguish added diagnostic signal from claim promotion.
- Step 15 must explicitly state whether L1d changes any Step-7D frozen finding.
- Step 15 must keep the result current-state only unless a later schema/report update is implemented.

Implementation boundary:
- Step 15 is a synthesis artifact only.
- Step 15 does not modify analyzer thresholds, simulation code, source geometry, runtime envelopes, or detector gates.

Implementation details:
- Step-15 synthesis builder:
  - `experiments/scripts/p28_build_step15_l0_l1d_ladder_synthesis.py`.
- Machine-readable summary:
  - `experiments/configs/p28_step15_l0_l1d_ladder_synthesis_summary_v1.json`.
- Human summary:
  - `outputs/p28/step15-l0-l1d-ladder-synthesis-v1/p28_step15_l0_l1d_ladder_synthesis_summary.md`.
- Source artifacts:
  - Step 7D L0 boundary synthesis;
  - Step 8 evidence/inference labels;
  - Step 13 estimator revision;
  - Step 14 L1d diagnostic.
- Result:
  - verdict: `L0_L1d_ladder_frozen_current_state`;
  - claim ceiling: `diagnostic`;
  - P28 has two working bounded rungs:
    - `L0_flux_gradient`;
    - `L1d_structure_tensor_direction_proxy`.
- Positive bounded result:
  - L1d adds real/null regional signal beyond L0 in `287` emitted regional cases;
  - L1d emitted regional rows: `1166`;
  - L1d emitted alignment mean: `0.7481124025751409`;
  - adjacent stability mean: `0.900940578998661`;
  - anisotropy confidence mean: `0.4424663706295933`.
- Frozen boundaries preserved:
  - L1d does not rescue Hessian L1/L2;
  - L1d does not revise the leakage boundary;
  - L1d does not promote transit proof;
  - runtime envelope remains interpretation context for both L0 and L1d.
- Region-class readback:
  - membrane boundary has the largest emitted support and largest L1d-over-L0 count;
  - valley corridors and organelle baffles show large positive real/null deltas but remain diagnostic-only;
  - routing hubs emit alignment but do not currently show L1d-over-L0 count under the declared added-value rule.
- Recommended continuation:
  - Step 16 should decide whether to promote L1d into the formal report schema or continue to L3/L4 feasibility.
- Claim boundary:
  - no subjective experience;
  - no agency;
  - no semantic transfer;
  - no formal collapse or spark;
  - no leakage detection from L0/L1d;
  - no transit proof from L0/L1d;
  - no Hessian principal-curvature or basin/ridge/saddle classes from L1d.

## **Step 16 - Promote L1d into the Formal P28 Report Contract**

- [x] Extend the P28 report schema with `L1d_structure_tensor_direction_proxy`:
  - keep the field optional for backward compatibility with L0-only reports;
  - validate L1d if present;
  - distinguish `L1d` from Hessian `L1`.
- [x] Extend region report fields:
  - `l1d_tensor_direction_alignment_mean`;
  - `l1d_adjacent_scale_stability_mean`;
  - `l1d_long_scale_stability_mean`;
  - `l1d_anisotropy_confidence_mean`;
  - `l1d_real_null_delta`;
  - `l1d_added_value_over_l0`;
  - `l1d_emission_status`;
  - `l1d_reason_codes`.
- [x] Extend null-mask results:
  - `l1d_tensor_direction_alignment_mean` for shifted-mask comparisons when available.
- [x] Update the analyzer to emit L1d:
  - compute structure-tensor orientation from stored `gradC`;
  - use radius `2` as the emitted orientation;
  - gate layer emission by adjacent-scale direction stability and anisotropy confidence;
  - keep Hessian L1/L2 blocked unless their own gates pass.
- [x] Update the validator:
  - accept older L0-only reports without L1d;
  - validate emitted L1d paths;
  - reject L1d values when the L1d layer is explicitly unavailable.
- [x] Update fixture and tests:
  - minimum fixture remains diagnostic and L0-only with L1d unavailable;
  - tests cover emitted L1d, unavailable L1d, and analyzer output containing the L1d layer.

Acceptance:
- Existing L0-only reports remain valid because L1d is optional in `metric_layers`.
- New analyzer reports include the L1d layer.
- L1d emits only under declared structure-tensor stability and anisotropy gates.
- L1d remains non-semantic and does not promote Hessian, leakage, transit, experience, spark, collapse, or transfer claims.

Implementation boundary:
- Step 16 changes the report contract and analyzer output only.
- Step 16 does not change simulation code, source geometry, runtime envelopes, detector gates, L0 thresholds, Hessian L1/L2 gates, or claim ceilings.

Implementation details:
- Updated schema:
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`.
- Updated validator:
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`.
- Updated analyzer:
  - `experiments/scripts/p28_compute_flux_curvature_experience.py`.
- Updated fixture:
  - `experiments/configs/p28_flux_curvature_experience_report_minimum_v1.json`.
- Updated tests:
  - `tests/test_p28_flux_curvature_experience_report_contract.py`;
  - `tests/test_p28_compute_flux_curvature_experience.py`.
- Compatibility policy:
  - `L1d_structure_tensor_direction_proxy` is optional in `metric_layers`;
  - if present and `unavailable`, `analysis_provenance.unavailable_layers` must include `L1d`;
  - if present and `emitted`, region-level L1d fields are validated and unavailable regions require reason codes.
- Test result:
  - P28 analyzer/report tests pass: `18 passed`.
- Claim boundary:
  - L1d is structure-tensor orientation alignment;
  - L1d is not Hessian principal curvature;
  - L1d is not basin/ridge/saddle classing;
  - L1d is not leakage detection or transit proof;
  - L1d is not subjective experience, agency, spark, collapse, semantic transfer, or PyGRC-equivalent event semantics.

## **Step 17 - L1d-to-L1 Direction Bridge Feasibility**

- [x] Test whether L1d can serve as a stability gate back toward true Hessian L1 direction.
- [x] Evaluate Hessian direction only inside L1d-certified regional masks:
  - adjacent-scale tensor direction stability must pass;
  - tensor anisotropy confidence must pass;
  - Hessian direction must be gated by curvature strength and Hessian anisotropy.
- [x] Use region-level orientation, not pointwise Hessian labels:
  - compute regional tensor orientation coherence;
  - compute regional Hessian orientation coherence;
  - compare tensor-Hessian regional direction alignment.
- [x] Check flux alignment with both directions:
  - flux-tensor alignment;
  - flux-Hessian alignment.
- [x] Compare real masks against shifted same-area null masks:
  - require real masks to beat null masks before any bridge feasibility claim.
- [x] Produce one of three outcomes:
  - `L1_direction_feasible_in_L1d_gated_regions`;
  - `L1_direction_region_only_exploratory`;
  - `L1_direction_blocked_L1d_remains_proxy`.

Acceptance:
- Step 17 may support only regional direction claims, not pointwise Hessian L1.
- Step 17 must not emit signed curvature, Hessian curvature classes, basin/ridge/saddle classes, leakage proof, transit proof, or event/experience claims.
- If shifted nulls match real masks, the bridge remains exploratory or blocked.

Implementation boundary:
- Step 17 is a feasibility probe over existing artifacts.
- Step 17 does not modify the report schema, analyzer thresholds, simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added feasibility probe:
  - `experiments/scripts/p28_probe_step17_l1d_to_l1_direction_bridge.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step17_l1d_to_l1_direction_bridge_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step17-l1d-to-l1-direction-bridge-v1/p28_step17_l1d_to_l1_direction_bridge_summary.md`.
- Outcome:
  - `L1_direction_region_only_exploratory`.
- Aggregate results:
  - total paired real/null regional masks: `2427`;
  - real pass count: `461`;
  - shifted-null pass count: `633`;
  - real masks beating shifted-null masks: `183`;
  - passed real tensor-Hessian direction alignment mean: `0.8984`;
  - passed real flux-Hessian alignment mean: `0.6292`;
  - passed real eligible-region fraction mean: `0.3853`.
- Interpretation:
  - L1d can identify regions where Hessian direction and flux-Hessian direction are locally coherent;
  - shifted nulls pass more often overall, so the result does not justify formal L1 promotion;
  - the evidence is regional and exploratory, not report-contract ready.
- Region-level notes:
  - `organelle_baffle` is the strongest candidate class under the bridge: `151` real passes vs `85` null passes, with `65` real-over-null wins and positive flux-Hessian delta;
  - `membrane_boundary` is mixed but supported: `103` real passes vs `101` null passes, with `58` real-over-null wins;
  - `valley_corridor` has positive flux-Hessian delta but limited wins, so it remains exploratory;
  - `routing_hub` and `nucleus_identity_anchor` fail null comparison and must not be promoted.
- Claim boundary:
  - Step 17 does not emit signed curvature;
  - Step 17 does not emit Hessian curvature classes;
  - Step 17 does not emit basin/ridge/saddle classes;
  - Step 17 does not revise leakage, transit, experience, agency, spark, collapse, transfer, or PyGRC-equivalent event boundaries.

## **Step 18 - Targeted Bridge Review for Promising Region Classes**

- [x] Review Step-17 bridge signal in the promising region classes:
  - `organelle_baffle`;
  - `valley_corridor`;
  - `membrane_boundary`.
- [x] Identify whether positive bridge deltas are concentrated by:
  - source family;
  - runtime envelope;
  - region id;
  - grid/readback resolution.
- [x] Re-check targeted real/null behavior:
  - real pass count;
  - shifted-null pass count;
  - real-over-null wins;
  - stricter paired delta margins.
- [x] Decide whether any targeted class supports promotion beyond Step 17:
  - `targeted_bridge_review_complete_no_l1_promotion`;
  - `targeted_bridge_review_supports_l1_direction_rerun`;
  - `targeted_bridge_review_blocks_l1_direction_path`.

Acceptance:
- Step 18 may identify targeted candidates for future runs or reanalysis.
- Step 18 must not promote true Hessian L1 unless targeted real masks beat null masks robustly and consistently.
- Step 18 must preserve all Step-17 claim boundaries.

Implementation boundary:
- Step 18 is a review over existing Step-17 paired real/null rows.
- Step 18 does not modify the report schema, analyzer thresholds, simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added review script:
  - `experiments/scripts/p28_build_step18_targeted_bridge_review.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step18_targeted_l1_bridge_review_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step18-targeted-l1-bridge-review-v1/p28_step18_targeted_l1_bridge_review_summary.md`.
- Outcome:
  - `targeted_bridge_review_complete_no_l1_promotion`.
- Target-pair count:
  - `1264`.
- Target class results:
  - `organelle_baffle`: `419` pairs, `151` real passes, `85` null passes, `65` real-over-null wins, flux-Hessian delta mean `+0.2239`;
  - `membrane_boundary`: `631` pairs, `103` real passes, `101` null passes, `58` real-over-null wins, flux-Hessian delta mean `+0.0760`;
  - `valley_corridor`: `214` pairs, `42` real passes, `28` null passes, `13` real-over-null wins, flux-Hessian delta mean `+0.2338`.
- Strict margin results:
  - `organelle_baffle` keeps `55` wins at paired delta margin `0.10`, `33` at `0.15`, and `9` at `0.20`;
  - `membrane_boundary` keeps `48` wins at `0.10`, `27` at `0.15`, and `22` at `0.20`;
  - `valley_corridor` keeps `11` wins at `0.10`, `10` at `0.15`, and `9` at `0.20`.
- Interpretation:
  - `organelle_baffle` is the best targeted bridge candidate;
  - `valley_corridor` has a positive flux-Hessian signal but limited wins;
  - `membrane_boundary` is mixed and close to null competition;
  - average tensor-Hessian alignment deltas remain negative across target classes, so the positive flux-Hessian signal remains mechanism-exploratory rather than promotable.
- Claim boundary:
  - Step 18 explains where the Step-17 partial signal lives;
  - Step 18 does not promote true Hessian L1;
  - Step 18 does not emit Hessian principal-curvature, basin/ridge/saddle, leakage, transit, experience, agency, spark, collapse, transfer, or PyGRC-equivalent claims.

## **Step 19 - Targeted Organelle-Baffle L1 Bridge Probe**

- [x] Reanalyze the strongest Step-18 target with stricter local nulls:
  - primary: `organelle_baffle`;
  - secondary: selected `valley_corridor`;
  - exclude broad `membrane_boundary` promotion for now.
- [x] Generate local null masks inside the same telemetry/source context:
  - nearby no-wrap same-shape offsets;
  - preserve at least `82%` of mask area;
  - avoid overlap with the target mask;
  - minimize overlap with same-class masks and other reconstructed regions.
- [x] Compare real masks against local nulls:
  - real pass count;
  - local-null pass count;
  - real-over-local-null wins;
  - strict paired delta margins.
- [x] Check whether tensor-Hessian delta becomes promotable:
  - require non-negative average tensor-Hessian delta for promotion;
  - otherwise preserve mechanism-exploratory status.
- [x] Produce one of three outcomes:
  - `targeted_organelle_bridge_survives_local_nulls_direction_only`;
  - `targeted_organelle_bridge_mixed_local_nulls_no_l1_promotion`;
  - `targeted_organelle_bridge_blocked_by_local_nulls`.

Acceptance:
- Step 19 may identify a targeted class for future higher-cadence/higher-resolution rerun.
- Step 19 must not promote true Hessian L1 unless the primary target beats local nulls strongly, strict wins survive, and tensor-Hessian alignment delta is non-negative or explicitly resolved.
- Step 19 must preserve all Step-17 and Step-18 claim boundaries.

Implementation boundary:
- Step 19 is a targeted reanalysis over existing artifacts.
- Step 19 does not modify the report schema, analyzer thresholds, simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added local-null probe:
  - `experiments/scripts/p28_probe_step19_targeted_organelle_baffle_l1_bridge.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step19_targeted_organelle_baffle_l1_bridge_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step19-targeted-organelle-baffle-l1-bridge-v1/p28_step19_targeted_organelle_baffle_l1_bridge_summary.md`.
- Outcome:
  - `targeted_organelle_bridge_mixed_local_nulls_no_l1_promotion`.
- Local-null construction:
  - `628` local nulls selected with nearby no-wrap offsets;
  - `5` local nulls could not find a valid candidate and are marked `failed_no_candidate`;
  - selected local nulls have zero target overlap and zero same-class overlap on average;
  - organelle-baffle local nulls still overlap other reconstructed functional regions by mean `0.5030`, so their comparison is strict but not pure empty-substrate nulling.
- Primary result:
  - `organelle_baffle`: `419` pairs, `151` real passes, `99` local-null passes, `41` real-over-local-null wins;
  - mean tensor-Hessian alignment delta: `-0.1411`;
  - mean flux-Hessian delta: `+0.1968`;
  - strict local-null wins: `31` at margin `0.10`, `30` at margin `0.15`, and `30` at margin `0.20`.
- Secondary result:
  - `valley_corridor`: `214` pairs, `42` real passes, `42` local-null passes, `4` real-over-local-null wins;
  - mean tensor-Hessian alignment delta: `-0.3057`;
  - mean flux-Hessian delta: `+0.2567`;
  - strict local-null wins collapse to `0` at margin `0.15`.
- Interpretation:
  - `organelle_baffle` survives local-null reanalysis partially and remains the best future rerun target;
  - `valley_corridor` does not survive local-null reanalysis strongly enough despite positive flux-Hessian delta;
  - true Hessian L1 is still not promotable because tensor-Hessian alignment delta remains negative and local nulls remain competitive.
- Claim boundary:
  - Step 19 remains targeted regional direction-only;
  - Step 19 does not emit signed curvature, Hessian curvature classes, basin/ridge/saddle classes, leakage proof, transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

## **Step 20 - Targeted High-Cadence Organelle-Baffle Readback Probe**

- [x] Run a small targeted high-cadence readback probe:
  - aliases: `cell_4_stable_withtransit`, `cell_3_stable_withtransit`;
  - envelopes: `E0_p26g_fixed_baseline`, `E1_p21e_dt_drop_adaptive_homeostat_i3`;
  - seed: `2701`;
  - steps: `120`;
  - readback interval: `1`;
  - readback grid: `512x512` via environment-only downsample overrides.
- [x] Preserve runtime and claim boundaries:
  - no simulation-code edits;
  - no source geometry edits;
  - no detector-gate edits;
  - no L1/L2 gate edits.
- [x] Recompute the Step-19 local-null bridge over the new field dumps:
  - primary: `organelle_baffle`;
  - secondary: `valley_corridor`.
- [x] Decide whether high-cadence readback changes the true-L1 bridge verdict:
  - `targeted_readback_supports_direction_only_l1_rerun_candidate`;
  - `targeted_readback_mixed_no_l1_promotion`;
  - `targeted_readback_blocks_l1_recovery_path`.

Acceptance:
- Step 20 may support a larger targeted rerun only if `organelle_baffle` real masks beat local nulls and tensor-Hessian alignment delta is non-negative or otherwise resolved.
- Step 20 must not promote true Hessian L1 if strict wins collapse or tensor-Hessian alignment remains negative.
- Step 20 must preserve all Step-17, Step-18, and Step-19 claim boundaries.

Implementation boundary:
- Step 20 is a small targeted CUDA readback probe using existing P26H stable aliases.
- Step 20 does not modify the report schema, analyzer thresholds, simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added CUDA/readback probe:
  - `experiments/scripts/p28_run_step20_targeted_organelle_readback_probe.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step20_targeted_organelle_readback_probe_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step20-targeted-organelle-readback-probe-v1/p28_step20_targeted_organelle_readback_probe_summary.md`.
- Run result:
  - `4` CUDA runs completed successfully;
  - wall times ranged from about `136.7s` to `146.1s`;
  - `run_failure_count=0`;
  - `analysis_failure_count=0`.
- Outcome:
  - `targeted_readback_mixed_no_l1_promotion`.
- Primary result:
  - `organelle_baffle`: `24` pairs, `8` real passes, `3` local-null passes, `2` real-over-local-null wins;
  - mean tensor-Hessian alignment delta: `-0.0599`;
  - mean flux-Hessian delta: `+0.3372`;
  - strict local-null wins: `1` at margin `0.10`, `0` at `0.15`, and `0` at `0.20`.
- Secondary result:
  - `valley_corridor`: `10` pairs, `6` real passes, `0` local-null passes, `0` real-over-local-null wins;
  - mean tensor-Hessian alignment delta: `-0.1660`;
  - mean flux-Hessian delta: `+0.6586`;
  - strict local-null wins: `0` at all margins.
- Interpretation:
  - high-cadence `512x512` readback improves or preserves flux-Hessian alignment in target regions;
  - it does not fix the true-L1 promotion blocker because tensor-Hessian deltas remain negative and strict paired wins collapse;
  - cadence/readback alone is insufficient to promote true Hessian L1 under the current bridge policy.
- Claim boundary:
  - Step 20 remains targeted regional direction-only;
  - Step 20 does not emit signed curvature, Hessian curvature classes, basin/ridge/saddle classes, leakage proof, transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

## **Step 21 - Hessian-Stable Geometry Search for True L1**

- [x] Pivot from flux-first probing to geometry-first target discovery:
  - certify Hessian-stable geometry before testing flux alignment;
  - do not use flux as a Step-21 gate;
  - preserve L0/L1d/L1/L2 claim boundaries.
- [x] Search existing artifacts for geometry-first candidates:
  - Step-7 retrospective `128x128` reports;
  - Step-12 `512x512` dense readback rows;
  - Step-20 `512x512` high-cadence readback rows.
- [x] Apply staged geometry gates:
  - `G0`: artifact has `C`, `gradC`, masks, cadence, and provenance;
  - `G1`: Hessian principal directions stable across smoothing radii `1`, `2`, and `4`;
  - `G2`: Hessian anisotropy and eligible regional support pass thresholds;
  - `G3`: structure-tensor direction agrees with Hessian direction before flux is considered;
  - `G4`: real geometry masks beat nearby local nulls on geometry-only stability.
- [x] Produce one of the declared outcomes:
  - `hessian_stable_targets_found_true_L1_test_ready`;
  - `hessian_stable_targets_partial_requires_targeted_design`;
  - `only_L1d_stable_no_Hessian_targets`;
  - `requires_new_geometry_design`.

Acceptance:
- Step 21 may authorize a later true-L1 flux-alignment test over qualified regions.
- Step 21 must not itself emit true L1 flux alignment.
- Step 21 must not emit L2 curvature classes or semantic event/experience claims.

Implementation boundary:
- Step 21 is a geometry-first retrospective search over existing artifacts.
- Step 21 does not modify the report schema, analyzer thresholds, simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added geometry-first search script:
  - `experiments/scripts/p28_search_step21_hessian_stable_geometry.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step21-hessian-stable-geometry-search-v1/p28_step21_hessian_stable_geometry_search_summary.md`.
- Outcome:
  - `hessian_stable_targets_found_true_L1_test_ready`.
- Search scope:
  - `157` entries;
  - `2519` paired real/local-null regional masks;
  - `failure_count=0`.
- Overall geometry-first result:
  - real geometry pass count: `119`;
  - local-null pass count: `375`;
  - real-over-local-null geometry wins: `99`;
  - mean Hessian-stability delta: `+0.0228`;
  - mean tensor-Hessian delta: `+0.0361`.
- Best region classes:
  - `organelle_baffle`: `443` pairs, `59` real passes, `95` local-null passes, `55` real-over-local-null geometry wins, mean tensor-Hessian delta `+0.1936`;
  - `membrane_boundary`: `655` pairs, `56` real passes, `99` local-null passes, `43` real-over-local-null geometry wins, mean tensor-Hessian delta `+0.0062`;
  - `valley_corridor`: `224` pairs, `4` real passes, `0` local-null passes, `1` real-over-local-null geometry win, mean tensor-Hessian delta `+0.1946`.
- Best region ids:
  - `east_organelle_pressure_baffle`: `73` pairs, `24` real passes, `0` local-null passes, `23` real-over-local-null geometry wins, mean tensor-Hessian delta `+0.1969`, mean Hessian-stability delta `+0.1565`;
  - `east_organelle_internal_damping_pocket`: `73` pairs, `22` real passes, `0` local-null passes, `22` real-over-local-null geometry wins, mean tensor-Hessian delta `+0.1638`, mean Hessian-stability delta `+0.1962`;
  - `east_organelle_moderate_membrane`: `73` pairs, `24` real passes, `2` local-null passes, `22` real-over-local-null geometry wins, mean tensor-Hessian delta approximately neutral but high individual candidate support.
- Best source strata:
  - `p26h_stage_b_envelope_replicate::cell_3_stable_withtransit`: `28` real passes and `28` geometry wins;
  - `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`: `25` real passes and `25` geometry wins;
  - P26H stage-A cell-2/cell-3/cell-4 stable variants contribute smaller but positive candidate sets.
- Interpretation:
  - the broad current artifacts do contain Hessian-stable geometry-first targets;
  - the viable target is not generic `organelle_baffle`, but specific east-organelle pressure/damping/membrane regions;
  - Step 21 authorizes a later true-L1 flux test over this qualified subset;
  - Step 21 does not itself promote true Hessian L1 because flux is intentionally not part of the gate.
- Claim boundary:
  - Step 21 is geometry-first and no-flux;
  - Step 21 does not emit true L1 flux alignment;
  - Step 21 does not emit L2 curvature classes, basin/ridge/saddle classes, leakage proof, transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

## **Step 22 - True-L1 Flux Test on Geometry-Qualified Targets**

- [x] Consume the Step-21 geometry-first result:
  - `experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json`.
- [x] Restrict the primary run to the Step-21 strongest target scope:
  - region ids:
    - `east_organelle_pressure_baffle`;
    - `east_organelle_internal_damping_pocket`;
    - `east_organelle_moderate_membrane`;
  - source strata:
    - `p26h_stage_b_envelope_replicate::cell_3_stable_withtransit`;
    - `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`.
- [x] Carry Step-21 geometry qualification into every Step-22 pair:
  - `step21_region_id`;
  - Hessian-stability pass;
  - tensor-Hessian delta;
  - Hessian-stability delta;
  - local-null geometry status.
- [x] Compute flux-Hessian alignment only after geometry qualification:
  - use squared flux alignment with radius-2 Hessian principal direction;
  - weight by the Step-21 geometry gate and `|J_C|`;
  - preserve local-null comparison.
- [x] Report strict-margin wins:
  - `0.05`;
  - `0.10`;
  - `0.15`;
  - `0.20`.
- [x] Emit one declared verdict:
  - `true_L1_direction_feasible_in_geometry_qualified_regions`;
  - `true_L1_direction_feasible_in_selected_geometry_qualified_regions`;
  - `true_L1_direction_still_exploratory_after_geometry_filter`;
  - `geometry_stability_not_sufficient_for_flux_alignment`;
  - `requires_new_hessian_stable_geometry_design`.

Acceptance:
- Step 22 may support regional true-L1 direction feasibility only inside geometry-qualified targets.
- Step 22 must remain regional and direction-only.
- Step 22 must not emit L2 curvature classes, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

Implementation boundary:
- Step 22 does not modify the report schema, analyzer thresholds, simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.
- Step 22 is an analysis-only continuation over existing artifacts.

Implementation details:
- Added targeted Step-22 analyzer:
  - `experiments/scripts/p28_run_step22_true_l1_flux_on_geometry_qualified_targets.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step22-true-l1-flux-on-geometry-qualified-targets-v1/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary.md`.
- Outcome:
  - `true_L1_direction_feasible_in_geometry_qualified_regions`.
- Primary-scope result:
  - pair count: `72`;
  - geometry-qualified count: `36`;
  - failure count: `0`.
- Qualified overall:
  - wins at `0.05`: `30 / 36`;
  - wins at `0.10`: `30 / 36`;
  - wins at `0.15`: `28 / 36`;
  - wins at `0.20`: `27 / 36`;
  - mean flux-Hessian delta: `+0.5481`;
  - mean real flux-Hessian alignment: `0.7168`;
  - mean local-null flux-Hessian alignment: `0.1687`.
- Region-id results:
  - `east_organelle_pressure_baffle`: `12 / 12` wins at `0.20`, mean flux-Hessian delta `+0.8146`;
  - `east_organelle_moderate_membrane`: `12 / 12` wins at `0.20`, mean flux-Hessian delta `+0.7713`;
  - `east_organelle_internal_damping_pocket`: `6 / 12` wins at `0.05`, `4 / 12` wins at `0.15`, `3 / 12` wins at `0.20`, mean flux-Hessian delta `+0.0583`.
- Source-stratum results:
  - `p26h_stage_b_envelope_replicate::cell_3_stable_withtransit`: `14 / 18` wins at `0.15`, mean flux-Hessian delta `+0.5455`;
  - `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`: `14 / 18` wins at `0.15`, mean flux-Hessian delta `+0.5507`.
- Interpretation:
  - Step 21's geometry-first filter materially changes the true-L1 result;
  - the qualified pressure-baffle and moderate-membrane targets show strong regional true-L1 direction feasibility;
  - the internal damping pocket remains mixed and should not be promoted alone;
  - local nulls for the strongest two targets have no usable flux-Hessian support, so the result is best read as region-qualified directional feasibility, not a global true-L1 report layer.
- Scientific conclusion:
  - Step 22 is the first successful true-L1 result in P28, but only in the bounded sense of selected-region, geometry-qualified, direction-only feasibility;
  - the failure in Steps 17-20 was not evidence that true L1 was impossible, but evidence that broad semantic masks were the wrong target selection surface;
  - the correct ordering is now established as geometry qualification first, flux-Hessian alignment second, local-null comparison third.
- Persistence caveat:
  - mean persistence at margin `0.05` is only `0.1656`;
  - Step 22 therefore supports regional true-L1 direction feasibility, not persistent experience-like flux-curvature use.
- Claim boundary:
  - Step 22 supports bounded regional true-L1 direction feasibility in selected geometry-qualified targets;
  - Step 22 does not emit L2 curvature classes, basin/ridge/saddle semantics, leakage proof, transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

## **Step 23 - Regional True-L1 Direction Feasibility Synthesis**

- [x] Freeze the Step-22 result as:
  - `regional_true_L1_direction_feasibility_supported_in_selected_geometry_qualified_targets`.
- [x] Record the positive claim boundary:
  - selected geometry-qualified regions only;
  - direction-only Hessian alignment;
  - real masks beat local nulls;
  - no L2 curvature-class semantics.
- [x] Record promoted regional candidates:
  - `east_organelle_pressure_baffle`;
  - `east_organelle_moderate_membrane`.
- [x] Record mixed/non-promoted candidate:
  - `east_organelle_internal_damping_pocket`.
- [x] Record the methodological lesson:
  - broad semantic masks failed;
  - geometry-first qualification recovered true-L1 direction feasibility;
  - future true-L1 work must use geometry qualification before flux testing.
- [x] Record the persistence caveat:
  - Step 22 does not establish persistent experience-like flux-curvature use;
  - persistence/L3 follow-up remains open.
- [x] Decide the next continuation branch:
  - run active-null replication before schema formalization.

Acceptance:
- Step 23 must not add new empirical claims beyond Step 22.
- Step 23 must distinguish `true-L1 direction feasibility` from full flux-curvature experience.
- Step 23 must preserve all blocked L2, L3, L4, event, and semantic claims.

Implementation boundary:
- Step 23 is synthesis and decision only.
- Step 23 does not modify simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.
- Step 23 may update Paper 28, handoff, and checklist language.

Implementation details:
- Added synthesis builder:
  - `experiments/scripts/p28_build_step23_true_l1_direction_synthesis.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step23_regional_true_l1_direction_feasibility_synthesis_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step23-regional-true-l1-direction-feasibility-synthesis-v1/p28_step23_regional_true_l1_direction_feasibility_synthesis.md`.
- Verdict:
  - `regional_true_L1_direction_feasibility_supported_in_selected_geometry_qualified_targets`.
- Frozen result:
  - regional true-L1 direction feasibility is supported in selected Step-21 geometry-qualified targets;
  - this is not global true L1;
  - this is not persistent experience-like flux-curvature use.
- Promoted regional candidates:
  - `east_organelle_pressure_baffle`: `12 / 12` wins at `0.20`, mean flux-Hessian delta `+0.8146`;
  - `east_organelle_moderate_membrane`: `12 / 12` wins at `0.20`, mean flux-Hessian delta `+0.7713`.
- Mixed/non-promoted candidate:
  - `east_organelle_internal_damping_pocket`: `3 / 12` wins at `0.20`, mean flux-Hessian delta `+0.0583`.
- Persistence caveat:
  - mean persistence at `0.05` margin remains `0.1656`;
  - Step 23 therefore keeps persistent experience-like flux-curvature use open rather than established.
- Continuation decision:
  - `active_null_replication_before_schema_formalization`;
  - do not add a formal true-L1 report layer yet;
  - replicate the positive selected-target result against active local nulls because the strongest Step-22 wins partly rely on local nulls with no usable flux-Hessian support.

## **Step 24 - Active-Null Replication for Selected True-L1 Direction Targets**

- [x] Build active-null replication for the Step-23 promoted candidates:
  - `east_organelle_pressure_baffle`;
  - `east_organelle_moderate_membrane`.
- [x] Require active nulls to satisfy:
  - same entry/run/source stratum/envelope;
  - nonzero usable flux-Hessian support;
  - failed Step-21 geometry qualification;
  - no target overlap above `0.01`;
  - comparable mask area where possible.
- [x] Select the hardest available active null:
  - maximize active-null flux-Hessian alignment/support among eligible failed-geometry regions.
- [x] Re-test strict-margin wins:
  - `0.05`;
  - `0.10`;
  - `0.15`;
  - `0.20`.
- [x] Emit one declared verdict:
  - `true_L1_direction_survives_active_null_replication`;
  - `true_L1_direction_reduced_but_still_feasible_under_active_nulls`;
  - `true_L1_direction_erased_by_active_nulls`;
  - `active_nulls_unavailable_requires_new_controls`.

Acceptance:
- Step 24 must preserve the Step-22/23 claim boundary.
- Step 24 may strengthen selected-region true-L1 direction feasibility only if active nulls are available and the real targets still beat them.
- Step 24 must not emit global true L1, L2 curvature classes, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

Implementation boundary:
- Step 24 is analysis-only over existing artifacts.
- Step 24 does not modify simulation code, source geometry, runtime envelopes, detector gates, report schema, or claim ceilings.

Implementation details:
- Added active-null analyzer:
  - `experiments/scripts/p28_run_step24_active_null_replication.py`.
- Generated machine-readable summary:
  - `experiments/configs/p28_step24_active_null_replication_summary_v1.json`.
- Generated human-readable summary:
  - `outputs/p28/step24-active-null-replication-v1/p28_step24_active_null_replication_summary.md`.
- Verdict:
  - `true_L1_direction_reduced_but_still_feasible_under_active_nulls`.
- Overall:
  - active nulls available: `24 / 24`;
  - wins at `0.05`: `19 / 24`;
  - wins at `0.10`: `16 / 24`;
  - wins at `0.15`: `14 / 24`;
  - wins at `0.20`: `11 / 24`;
  - mean flux-Hessian delta: `+0.1481`;
  - mean real flux-Hessian alignment: `0.7930`;
  - mean active-null flux-Hessian alignment: `0.6449`.
- Region results:
  - `east_organelle_pressure_baffle`: `11 / 12` wins at `0.05`, `7 / 12` wins at `0.15`, `7 / 12` wins at `0.20`, mean delta `+0.1707`;
  - `east_organelle_moderate_membrane`: `8 / 12` wins at `0.05`, `7 / 12` wins at `0.15`, `4 / 12` wins at `0.20`, mean delta `+0.1254`.
- Active-null quality:
  - mean active-null flux-Hessian alignment: `0.6449`, so the nulls are active rather than empty/inert;
  - mean active-null flux-weight ratio: `0.4771`;
  - mean active-null area ratio: `0.6983`;
  - target overlap: `0.0` for all active nulls.
- Interpretation:
  - active nulls substantially reduce the Step-22 effect;
  - the effect is not erased;
  - selected-region true-L1 direction feasibility survives as reduced-but-still-feasible;
  - this is stronger than Step 22 because the comparison is no longer against flux-empty local nulls.
- Claim boundary:
  - Step 24 supports selected-region true-L1 direction feasibility under active-null replication;
  - Step 24 does not support global true L1, L2 curvature classes, persistent experience-like flux-curvature use, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

## **Step 25 - Selected-Region L1r Report-Layer Decision**

- [x] Decide whether the Step-24 reduced-but-surviving result is sufficient to formalize an optional report layer.
- [x] Add narrow report-layer name:
  - `L1r_true_hessian_direction_geometry_qualified_region`.
- [x] Preserve distinction from global true L1:
  - `L1r` is selected-region only;
  - `L1r` is direction-only;
  - `L1r` requires Step-21 geometry qualification and Step-24 active-null provenance;
  - `L1r` does not emit L2 curvature classes.
- [x] Update report schema and validator:
  - add optional metric layer key;
  - add optional region-level `l1r_*` fields;
  - enforce geometry-qualification and active-null refs when region `L1r` is emitted.
- [x] Update minimum fixture and generated analyzer defaults:
  - mark `L1r` unavailable unless a selected-region L1r postprocess emits it.
- [x] Add contract tests for:
  - accepted emitted `L1r` selected-region layer;
  - rejection when active-null provenance is missing;
  - rejection when `L1r` metric values appear while the layer is not emitted.

Acceptance:
- Step 25 may formalize an optional selected-region `L1r` layer.
- Step 25 must not make `L1r` a global true-L1 report layer.
- Step 25 must preserve all L2, event, and semantic claim blocks.

Implementation boundary:
- Step 25 is schema/report-contract formalization only.
- Step 25 does not modify simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added Step-25 decision artifact:
  - `experiments/scripts/p28_build_step25_l1r_report_layer_decision.py`;
  - `experiments/configs/p28_step25_l1r_report_layer_decision_v1.json`;
  - `outputs/p28/step25-l1r-report-layer-decision-v1/p28_step25_l1r_report_layer_decision.md`.
- Updated schema:
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`.
- Updated validator:
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`.
- Updated minimum fixture:
  - `experiments/configs/p28_flux_curvature_experience_report_minimum_v1.json`.
- Updated analyzer default output:
  - `experiments/scripts/p28_compute_flux_curvature_experience.py` now emits `L1r` as unavailable by default.
- Updated tests:
  - `tests/test_p28_flux_curvature_experience_report_contract.py`.
- Verdict:
  - `L1r_optional_selected_region_report_layer_formalized`.
- Formalized layer:
  - `L1r_true_hessian_direction_geometry_qualified_region`.
- Required emitted-region provenance:
  - `l1r_geometry_qualification_ref`;
  - `l1r_active_null_replication_ref`;
  - `l1r_target_region_id`;
  - `l1r_source_stratum`;
  - `l1r_envelope`;
  - real and active-null flux-Hessian alignment;
  - strict-margin wins;
  - `l1r_claim_scope=selected_region_direction_only`.
- Claim boundary:
  - `L1r` is selected-region, geometry-qualified, active-null-replicated Hessian-direction evidence only;
  - `L1r` does not emit global true L1, L2 curvature classes, basin/ridge/saddle semantics, persistent experience-like use, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.

## Status Before Step 26

Paper 28 and this checklist are drafted.

Steps 1, 2, 2B, 3, 3B, 4, 5, 6, 7, 7B, 7C, 7D, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, and 25 are complete.

Step 9 initial registration is complete, but the public docs refresh is deferred until after the current continuation decision is stable.

Step 7 produced a complete retrospective L0 batch over 149 existing P26G/P26H telemetry runs. The useful outcome is bounded: L0 separates active/tensioned positive geometry from relaxed control/holdout geometry, but it does not by itself detect known control leakage, channel-level transport, or reportable Hessian curvature classes.

The P26H envelope result added a stronger methodological requirement: Step 7B had to stratify localized analysis by runtime/domain envelope before Step 8 writes mechanism interpretation. Step 7B is now complete and confirms that runtime envelope is a first-order driver of the L0 alignment/tension surface.

Step 7C is now complete. It supports the bounded interpretation that adaptive i3/domain cadence is the dominant L0 pressure source, with homeostasis as a modulator and i50 as partial recovery. It also shows that L0 alignment/tension and persistence can separate under envelope changes.

Step 7D is now complete and marks `step8_ready=true`.

Step 8 is now complete. It labels the current L0 evidence state without closing P28.

Step 10 is now complete. It closes the current L0 layer only and recommends Step 11.

Step 11 is now complete. It blocks L1/L2 on existing `128x128` retrospective artifacts because no tested Hessian method pair passes the stability gate.

Step 12 is now complete. It shows that `512x512` readback alone does not resolve Hessian stability under the current L1/L2 gate.

Step 13 is now complete. It keeps Hessian-based L1/L2 blocked but opens a bounded structure-tensor direction proxy path for a possible future L1-direction diagnostic.

Step 14 is now complete. It emits a bounded `L1d_structure_tensor_direction_proxy` with regional scope while keeping Hessian L1/L2 and semantic curvature claims blocked.

Step 15 is now complete. It freezes the current L0/L1d ladder state and confirms that L1d adds bounded regional orientation signal without revising the blocked leakage, transit, Hessian curvature, experience, or event-semantics claims.

Step 16 is now complete. It promotes L1d into the formal P28 report contract while preserving backward compatibility for L0-only reports and preserving all claim boundaries.

Step 17 is now complete. It tests whether L1d can bridge back toward true Hessian L1 direction and returns `L1_direction_region_only_exploratory`. Some real regions pass the tensor-Hessian/flux-Hessian gates, especially `organelle_baffle` and mixed `membrane_boundary` regions, but shifted null masks pass more often overall. Therefore L1d remains the formal report rung, and true Hessian L1 direction remains exploratory rather than promoted.

Step 18 is now complete. It localizes the partial Step-17 bridge signal to targeted region classes and returns `targeted_bridge_review_complete_no_l1_promotion`. `Organelle_baffle` is the strongest candidate for future targeted work, while `valley_corridor` and `membrane_boundary` remain exploratory or mixed. The review explains the partial signal but does not promote true Hessian L1.

Step 19 is now complete. It retests the strongest Step-18 target using stricter local nulls and returns `targeted_organelle_bridge_mixed_local_nulls_no_l1_promotion`. `Organelle_baffle` remains the best future true-L1 rerun target because it keeps local-null wins even at strict margins, but true Hessian L1 remains unpromoted because tensor-Hessian alignment delta is still negative and local nulls remain competitive.

Step 20 is now complete. It runs a small high-cadence `512x512` readback probe on the strongest targeted aliases and returns `targeted_readback_mixed_no_l1_promotion`. Flux-Hessian alignment remains positive, especially for `valley_corridor`, but strict paired wins collapse and tensor-Hessian alignment deltas remain negative. This indicates that cadence/readback alone does not recover true Hessian L1 under the current bridge policy.

Step 21 is now complete. It pivots to geometry-first search and returns `hessian_stable_targets_found_true_L1_test_ready`. Existing artifacts contain qualified Hessian-stable targets, especially `east_organelle_pressure_baffle` and `east_organelle_internal_damping_pocket` regions in P26H cell-3/cell-4 stable-with-transit strata. This does not promote true L1 yet; it authorizes a later flux-alignment test over the qualified subset.

Step 22 is now complete. It tests flux-Hessian alignment only inside the Step-21 geometry-qualified primary target subset and returns `true_L1_direction_feasible_in_geometry_qualified_regions`. The strongest result is in `east_organelle_pressure_baffle` and `east_organelle_moderate_membrane`; `east_organelle_internal_damping_pocket` remains mixed. This is the first bounded true-L1 direction feasibility result in P28, but it remains regional, selected-target-only, and non-semantic.

Step 23 is now complete. It freezes Step 22 as `regional_true_L1_direction_feasibility_supported_in_selected_geometry_qualified_targets`, promotes `east_organelle_pressure_baffle` and `east_organelle_moderate_membrane` as regional candidates, keeps `east_organelle_internal_damping_pocket` mixed/non-promoted, and chooses `active_null_replication_before_schema_formalization` as the next branch.

Step 24 is now complete. It tests the Step-23 promoted candidates against active nulls and returns `true_L1_direction_reduced_but_still_feasible_under_active_nulls`. Active nulls reduce the effect but do not erase it: `19 / 24` wins at `0.05`, `14 / 24` at `0.15`, and `11 / 24` at `0.20`, with mean flux-Hessian delta `+0.1481` against active-null mean alignment `0.6449`.

Step 25 is now complete. It formalizes `L1r_true_hessian_direction_geometry_qualified_region` as an optional selected-region report layer with mandatory Step-21 geometry-qualification and Step-24 active-null provenance. This does not promote global true L1 or L2 curvature classes.

## **Step 26 - L1r Emission Fixture and Optional Report Example**

- [x] Add a Step-26 builder:
  - `experiments/scripts/p28_build_l1r_example_report.py`.
- [x] Generate an emitted L1r example report:
  - `experiments/configs/p28_flux_curvature_experience_report_l1r_example_v1.json`.
- [x] Generate a Step-26 summary:
  - `experiments/configs/p28_step26_l1r_example_report_summary_v1.json`;
  - `outputs/p28/step26-l1r-example-report-v1/p28_step26_l1r_example_report_summary.md`.
- [x] Use the promoted selected-region target:
  - `east_organelle_pressure_baffle`.
- [x] Carry through required L1r provenance:
  - Step-21 geometry qualification;
  - Step-24 active-null replication;
  - selected source stratum and envelope;
  - real and active-null flux-Hessian alignment;
  - strict-margin wins;
  - `l1r_claim_scope=selected_region_direction_only`.
- [x] Keep global true L1 and L2 unavailable:
  - `L1_principal_curvature.status=unavailable`;
  - `L2_curvature_classes.status=unavailable`.
- [x] Add dedicated tests:
  - `tests/test_p28_l1r_example_report.py`.

Acceptance:
- The example report validates under the P28 report contract.
- Exactly one selected region emits L1r.
- The report preserves blocked claims for global true L1, persistent experience-like use, L2 curvature classes, event semantics, and semantic transfer.

Implementation boundary:
- Step 26 is a fixture/example/report-contract exercise only.
- Step 26 does not modify simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Verdict:
  - `l1r_example_report_emitted_and_validated`.
- Emitted region:
  - `east_organelle_pressure_baffle`.
- Source stratum:
  - `p26h_stage_b_envelope_replicate::cell_3_stable_withtransit`.
- Envelope:
  - `E1_p21e_dt_drop_adaptive_homeostat_i3`.
- Readback:
  - real flux-Hessian alignment: `0.7633`;
  - active-null flux-Hessian alignment: `0.5593`;
  - flux-Hessian delta: `+0.2040`.

## **Step 27 - L1r Selected-Region True-Hessian-Direction Closeout**

- [x] Freeze exact L1r scope:
  - selected-region;
  - geometry-qualified;
  - active-null-replicated;
  - Hessian-direction only;
  - diagnostic-only.
- [x] Freeze what L1r is not:
  - not global true L1;
  - not L2 curvature classing;
  - not basin/ridge/saddle semantics;
  - not leakage or transit proof;
  - not subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics.
- [x] Record the L1r emission gates:
  - Step-21 geometry qualification passed;
  - Step-22 local-null true-L1 direction feasibility passed;
  - Step-24 active-null replication passed or reduced-but-still-feasible;
  - region id is selected and qualified;
  - source stratum and envelope are recorded;
  - active-null provenance is recorded;
  - `claim_scope=selected_region_direction_only`.
- [x] Add an allowed/blocked language block for L1r.
- [x] Add an L1r closeout summary artifact.
- [x] Decide whether Step 29 should attempt neutral L2 curvature-class feasibility only inside L1r-qualified regions.

Acceptance:
- L1r is closed as a narrow reportable selected-region direction layer.
- No L2 or semantic class language is backfilled into L1r.
- Any later L2 work must start from neutral Hessian classes, not semantic basin/ridge/saddle names.

Implementation boundary:
- Step 27 is a closeout/claim-lock step.
- Step 27 does not add new metrics, rerun simulations, or modify runtime code.

Implementation details:
- Added Step-27 closeout builder:
  - `experiments/scripts/p28_build_step27_l1r_closeout.py`.
- Added closeout artifacts:
  - `experiments/configs/p28_step27_l1r_closeout_summary_v1.json`;
  - `outputs/p28/step27-l1r-closeout-v1/p28_step27_l1r_closeout.md`.
- Verdict:
  - `L1r_selected_region_true_hessian_direction_closed`.
- Closed layer:
  - `L1r_true_hessian_direction_geometry_qualified_region`.
- Allowed language:
  - selected-region L1r direction readback;
  - geometry-qualified regional true-Hessian-direction feasibility;
  - active-null-replicated regional flux-Hessian alignment.
- Blocked language:
  - global true L1;
  - L2 curvature classing;
  - basin/ridge/saddle semantics;
  - leakage/transit proof;
  - experience, agency, spark, collapse, transfer, or PyGRC-equivalent events.

## **Step 28 - L1r Generalization and Global-L1 Boundary Probe**

- [x] Test whether selected-region L1r generalizes beyond the two promoted region ids.
- [x] Compare local-null support from Step 22 with active-null support from Step 24.
- [x] Evaluate possible region-class promotion:
  - require multiple region ids per class;
  - require multiple source families;
  - require three-seed coverage;
  - require active-null wins at `0.15` margin >= `60%`;
  - require positive mean flux-Hessian delta.
- [x] Preserve global-L1 block unless multiple region classes pass active-null-replicated criteria.
- [x] Generate Step-28 artifacts:
  - `experiments/scripts/p28_build_step28_l1r_generalization_probe.py`;
  - `experiments/configs/p28_step28_l1r_generalization_probe_summary_v1.json`;
  - `outputs/p28/step28-l1r-generalization-probe-v1/p28_step28_l1r_generalization_probe.md`.

Acceptance:
- Step 28 may promote `L1c_region_class_feasible` only if active-null replicated evidence covers multiple region ids in a class.
- Step 28 must keep global true L1 blocked unless evidence generalizes across multiple region classes, source families, seeds, and envelopes.
- Step 28 must not emit L2 curvature classing or semantic basin/ridge/saddle language.

Implementation details:
- Verdict:
  - `L1r_selected_region_only_global_L1_still_blocked`.
- Local-null scope:
  - `36` geometry-qualified rows;
  - `3` region ids;
  - `2` region classes;
  - `28 / 36` wins at `0.15`.
- Active-null scope:
  - `24` rows;
  - `2` region ids;
  - `2` region classes;
  - `2` source families;
  - `3` seeds;
  - `14 / 24` wins at `0.15`;
  - mean flux-Hessian delta `+0.1481`.
- Region-class decision:
  - `organelle_baffle` remains blocked for L1c because only one region id is active-null replicated and the `0.15` pass rate is below the promotion threshold;
  - `membrane_boundary` remains blocked for the same reasons.
- Boundary:
  - L1r remains selected-region only;
  - L1c region-class true-Hessian-direction is not promoted;
  - global true L1 remains blocked.

## **Step 29 - L2 Neutral Curvature-Class Feasibility on L1r Regions**

- [x] Restrict L2 feasibility testing to L1r-qualified regions.
- [x] Start with neutral Hessian-shape labels only:
  - `positive_definite`;
  - `negative_definite`;
  - `indefinite`;
  - `flat_or_weak`;
  - `ill_conditioned`.
- [x] Do not use semantic labels in the first L2 pass:
  - no `basin_like`;
  - no `ridge_like`;
  - no `saddle_like`.
- [x] Test whether neutral Hessian class assignment is stable inside L1r regions.
- [x] Compare neutral class stability against active/local null regions.
- [x] Keep L2 unavailable if neutral classes are unstable or null-competitive.

Acceptance:
- Step 29 may only return neutral L2 feasibility, not semantic curvature classing.
- Any semantic mapping must require a later C/energy convention and sign-interpretation step.
- If neutral L2 fails, P28 remains at `L0 + L1d + L1r`.

Implementation boundary:
- Step 29 is a feasibility probe over existing artifacts unless explicitly expanded later.
- Step 29 does not modify simulation code or source geometry.

Implementation details:
- Added Step-29 feasibility runner:
  - `experiments/scripts/p28_run_step29_l2_neutral_class_feasibility.py`.
- Added Step-29 artifacts:
  - `experiments/configs/p28_step29_l2_neutral_class_feasibility_summary_v1.json`;
  - `outputs/p28/step29-l2-neutral-class-feasibility-v1/p28_step29_l2_neutral_class_feasibility.md`.
- Verdict:
  - `neutral_L2_exploratory_in_L1r_regions`.
- Overall:
  - `24` active-null replicated L1r rows tested;
  - real stable neutral class count: `24 / 24`;
  - active-null stable neutral class count: `20 / 24`;
  - real beats active null count: `4 / 24`;
  - same neutral class as active null: `22 / 24`;
  - mean adjacent class-agreement delta: `-0.0109`.
- Neutral class result:
  - all real L1r targets have dominant neutral class `indefinite`;
  - active nulls are also mostly `indefinite` (`22 / 24`), with `2 / 24` `negative_definite`.
- Boundary:
  - neutral L2 is exploratory only;
  - L2 is not promoted because active nulls are too similar and real targets rarely beat them;
  - semantic basin/ridge/saddle names remain blocked.

## **Step 30 - Indefinite-Class Refinement for L1r Regions**

- [x] Restrict refinement to the shared `indefinite` neutral class found in Step 29.
- [x] Compare real L1r targets against active nulls on within-class features:
  - indefinite-pixel fraction;
  - Hessian direction stability;
  - Hessian anisotropy;
  - eigenvalue balance;
  - curvature strength;
  - flux-Hessian alignment conditioned on indefinite pixels.
- [x] Preserve neutral naming only:
  - no `basin_like`;
  - no `ridge_like`;
  - no `saddle_like`.
- [x] Keep L2 unpromoted unless within-class features consistently separate real targets from active nulls.

Acceptance:
- Step 30 may only refine the `indefinite` class boundary established by Step 29.
- Step 30 may report partial within-class separation, but it must not promote semantic L2 classing.
- If active null competition remains substantial, L2 remains exploratory.

Implementation boundary:
- Step 30 is a postprocess over existing Step-24 and Step-29 artifacts.
- Step 30 does not modify simulation code, source geometry, runtime envelopes, or report-schema claim ceilings.

Implementation details:
- Added Step-30 refinement runner:
  - `experiments/scripts/p28_run_step30_indefinite_class_refinement.py`.
- Added Step-30 artifacts:
  - `experiments/configs/p28_step30_indefinite_class_refinement_summary_v1.json`;
  - `outputs/p28/step30-indefinite-class-refinement-v1/p28_step30_indefinite_class_refinement.md`.
- Verdict:
  - `indefinite_refinement_exploratory_partial_signal`.
- Overall:
  - `24` active-null replicated L1r rows tested;
  - real stable count: `24 / 24`;
  - active-null stable count: `15 / 24`;
  - real beats active null count: `10 / 24`;
  - mean direction-stability delta: `+0.1438`;
  - mean anisotropy delta: `+0.0243`;
  - mean flux-Hessian indefinite delta: `+0.2555`.
- Region split:
  - `east_organelle_pressure_baffle`: `6 / 12` real-over-active-null wins, mean flux-Hessian indefinite delta `+0.3301`;
  - `east_organelle_moderate_membrane`: `4 / 12` real-over-active-null wins, mean flux-Hessian indefinite delta `+0.1809`.
- Boundary:
  - Step 30 improves the explanation of why selected L1r targets work inside the shared `indefinite` regime;
  - it does not promote L2 because the win count remains partial and active nulls still carry substantial within-class structure;
  - semantic basin/ridge/saddle names remain blocked.

## **Step 31 - Flux-Curvature Classification Ladder Closeout**

- [x] Reframe the current P28 result as a measured flux-curvature property classification ladder.
- [x] Freeze the current ladder:
  - `L0`: reportable flux-gradient use;
  - `L1d`: reportable structure-tensor direction proxy;
  - `L1r`: selected-region, geometry-qualified, active-null-replicated true Hessian-direction;
  - `L2-neutral`: stable but non-discriminating; exploratory;
  - `L2-indefinite-refined`: exploratory partial signal, strongest in pressure-baffle;
  - `L2-semantic`: blocked.
- [x] Record that P28 does not classify experience directly.
- [x] Record that P28 classifies measurable relations between flux, gradient, orientation, Hessian direction, and neutral curvature structure.
- [x] Preserve all blocked claims before any L3 continuation.
- [x] Decide whether Step 32 still follows after the classification-ladder closeout.

Acceptance:
- Step 31 must not add a new metric layer.
- Step 31 must not promote L2 semantic classes or experience/event claims.
- Step 31 must explicitly state that the ladder is a classifier for measured flux-curvature properties, not a direct classifier for experience.

Implementation boundary:
- Step 31 is a closeout/framing artifact.
- Step 31 does not modify simulation code, source geometry, runtime envelopes, analyzers, report schema, or claim ceilings.

Implementation details:
- Added Step-31 closeout builder:
  - `experiments/scripts/p28_build_step31_flux_curvature_classification_ladder_closeout.py`.
- Added Step-31 artifacts:
  - `experiments/configs/p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json`;
  - `outputs/p28/step31-flux-curvature-classification-ladder-closeout-v1/p28_step31_flux_curvature_classification_ladder_closeout.md`.
- Verdict:
  - `flux_curvature_classification_ladder_closed_current_state`.
- Frozen finding:
  - P28 is now best framed as a flux-curvature property classification ladder;
  - the ladder does not classify subjective experience directly;
  - `L1r` remains the highest bounded curvature-direction layer currently formalized;
  - `L2-neutral` and `L2-indefinite-refined` remain exploratory;
  - `L2-semantic` remains blocked.
- Next-step decision:
  - Step 32 still follows, but as `L3 Curvature-Update Classification Feasibility`;
  - Step 32 should test whether flux use is followed by curvature reinforcement, erosion, or no-change;
  - Step 32 remains classification-only and non-promoting.

## **Step 32 - L3 Curvature-Update Classification Feasibility**

- [x] Test the temporal L3 question over selected L1r regions and active nulls:
  - does flux use at `t` precede curvature reinforcement, erosion, or no-change by `t+1`?
- [x] Use the Step-31 ladder boundary:
  - classification-only;
  - no direct experience claim;
  - no event claim;
  - no semantic basin/ridge/saddle promotion.
- [x] Compute regional temporal features:
  - regional mean `|J_C|` as flux use;
  - Hessian Frobenius norm as curvature scalar;
  - correlation between flux use and next-window curvature change;
  - high-flux vs low-flux curvature-change contrast.
- [x] Compare selected L1r regions against active nulls.
- [x] Emit L3 only if reinforcement/erosion/no-change classes separate from active nulls.

Acceptance:
- Step 32 may classify temporal curvature-update behavior only.
- If all rows remain mixed, Step 32 must not promote L3 even if correlations are positive.
- Step 32 must preserve all blocked experience, event, and semantic curvature claims.

Implementation boundary:
- Step 32 is a retrospective analyzer over existing selected L1r artifacts.
- Step 32 does not modify simulation code, source geometry, runtime envelopes, report schema, or claim ceilings.

Implementation details:
- Added Step-32 analyzer:
  - `experiments/scripts/p28_run_step32_l3_curvature_update_feasibility.py`.
- Added Step-32 artifacts:
  - `experiments/configs/p28_step32_l3_curvature_update_feasibility_summary_v1.json`;
  - `outputs/p28/step32-l3-curvature-update-feasibility-v1/p28_step32_l3_curvature_update_feasibility.md`.
- Verdict:
  - `L3_mixed_update_positive_correlation_signal_no_class_promotion`.
- Overall:
  - `24` selected L1r rows tested;
  - failures: `0`;
  - real update classes: `mixed = 24`;
  - active-null update classes: `mixed = 24`;
  - real reportable L3 classes: `0`;
  - real beats active null count: `0`;
  - mean real update correlation: `+0.4255`;
  - mean active-null update correlation: `+0.1747`;
  - mean update-correlation delta: `+0.2508`.
- Region split:
  - `east_organelle_pressure_baffle`: mean real update correlation `+0.4786`, mean correlation delta `+0.3026`;
  - `east_organelle_moderate_membrane`: mean real update correlation `+0.3725`, mean correlation delta `+0.1991`.
- Boundary:
  - Step 32 finds a positive temporal correlation signal, strongest in pressure-baffle;
  - Step 32 does not emit L3 reinforcement/erosion/no-change classes because all rows remain `mixed`;
  - L3 remains exploratory/unpromoted.

## **Step 33 - L3a Update-Correlation Replication and Window Sensitivity**

- [x] Split Step-32 L3 into two subquestions:
  - `L3a`: real-vs-active-null update-correlation advantage;
  - `L3b`: reinforcement/erosion/no-change class emission.
- [x] Test whether the Step-32 L3a signal replicates across update windows:
  - `dt=1`;
  - `dt=2`;
  - `dt=3`.
- [x] Test whether the signal replicates across curvature scalars:
  - Hessian Frobenius norm;
  - max absolute Hessian eigenvalue;
  - Hessian anisotropy;
  - direction-stability update.
- [x] Preserve paired real-vs-active-null comparison.
- [x] Report row-level replication, not only mean deltas.
- [x] Keep `L3b` reinforcement/erosion/no-change classes blocked unless a separate class-stable gate passes.

Acceptance:
- `L3a` may become reportable only if real regions beat active nulls across enough paired scalar-window comparisons.
- `L3b` remains blocked unless reinforcement/erosion/no-change classes stop being universally mixed.
- Step 33 must preserve all blocked experience, event, and semantic curvature claims.

Implementation boundary:
- Step 33 is a retrospective analyzer over existing selected L1r artifacts.
- Step 33 does not modify simulation code, source geometry, runtime envelopes, report schema, or claim ceilings.

Implementation details:
- Added Step-33 analyzer:
  - `experiments/scripts/p28_run_step33_l3a_update_correlation_replication.py`.
- Added Step-33 artifacts:
  - `experiments/configs/p28_step33_l3a_update_correlation_replication_summary_v1.json`;
  - `outputs/p28/step33-l3a-update-correlation-replication-v1/p28_step33_l3a_update_correlation_replication.md`.
- Verdict:
  - `L3a_update_correlation_exploratory_partial_replication`.
- Overall:
  - `24` selected L1r rows tested;
  - failures: `0`;
  - scalar-window correlations: `288`;
  - replicated rows: `11 / 24`;
  - correlation wins: `139 / 288`;
  - mean correlation delta: `+0.1356`.
- Region split:
  - `east_organelle_moderate_membrane`: `6 / 12` replicated rows, `68 / 144` correlation wins, mean correlation delta `+0.1419`;
  - `east_organelle_pressure_baffle`: `5 / 12` replicated rows, `71 / 144` correlation wins, mean correlation delta `+0.1294`.
- Source/envelope split:
  - `cell_4_stable_withtransit`: `8 / 12` replicated rows, mean correlation delta `+0.2607`;
  - `cell_3_stable_withtransit`: `3 / 12` replicated rows, mean correlation delta `+0.0106`;
  - `E1_p21e_dt_drop_adaptive_homeostat_i3`: `7 / 12` replicated rows, mean correlation delta `+0.2657`;
  - `E2_adaptive_i3_homeostat_off`: `4 / 12` replicated rows, mean correlation delta `+0.0056`.
- Scalar/window pattern:
  - direction-stability, Hessian Frobenius, and max absolute eigenvalue mostly carry the positive signal;
  - Hessian anisotropy is negative on average and should not be used as a promoting scalar.
- Boundary:
  - Step 33 partially replicates L3a but not enough for report-layer promotion;
  - L3b reinforcement/erosion/no-change remains blocked;
  - the result is useful for targeting future temporal refinement, not for claim promotion.

## **Step 34 - Targeted L3a Stratum Confirmation**

- [x] Restrict to the Step-33 positive stratum:
  - source family: `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`;
  - envelope: `E1_p21e_dt_drop_adaptive_homeostat_i3`.
- [x] Use only the Step-33 promoting scalars:
  - direction-stability update;
  - Hessian Frobenius norm update;
  - max absolute Hessian eigenvalue update.
- [x] Exclude Hessian anisotropy from promotion.
- [x] Preserve update windows:
  - `dt=1`;
  - `dt=2`;
  - `dt=3`.
- [x] Require strict row-level confirmation:
  - at least `7 / 9` accepted scalar-window wins per row;
  - at least `2` positive windows;
  - at least `2` positive scalars;
  - mean correlation delta at least `+0.15`.

Acceptance:
- Step 34 may confirm only a narrow targeted L3a layer for the predeclared cell-4/E1 stratum.
- Step 34 must not promote general L3a, L3b reinforcement/erosion/no-change, semantic curvature classes, experience, or event claims.

Implementation boundary:
- Step 34 is a postprocess over Step-33 artifacts.
- Step 34 does not modify simulation code, source geometry, runtime envelopes, report schema, or claim ceilings.

Implementation details:
- Added Step-34 analyzer:
  - `experiments/scripts/p28_run_step34_targeted_l3a_stratum_confirmation.py`.
- Added Step-34 artifacts:
  - `experiments/configs/p28_step34_targeted_l3a_stratum_confirmation_summary_v1.json`;
  - `outputs/p28/step34-targeted-l3a-stratum-confirmation-v1/p28_step34_targeted_l3a_stratum_confirmation.md`.
- Verdict:
  - `L3a_targeted_update_correlation_cell4_E1_confirmed`.
- Overall:
  - rows tested: `6`;
  - pass count: `6 / 6`;
  - accepted scalar-window correlations: `54`;
  - accepted scalar-window wins: `54 / 54`;
  - mean correlation delta: `+0.6967`;
  - mean real correlation: `+0.4381`;
  - mean active-null correlation: `-0.2586`.
- Region split:
  - `east_organelle_pressure_baffle`: `3 / 3` rows pass, `27 / 27` accepted wins, mean correlation delta `+0.7320`;
  - `east_organelle_moderate_membrane`: `3 / 3` rows pass, `27 / 27` accepted wins, mean correlation delta `+0.6615`.
- Scalar/window result:
  - all accepted scalar-window combinations pass `6 / 6`;
  - strongest mean deltas are direction-stability `dt=2` (`+1.0306`) and `dt=1` (`+0.9400`);
  - Hessian Frobenius and max absolute eigenvalue remain positive across all windows.
- Boundary:
  - Step 34 confirms a narrow targeted L3a update-correlation candidate in the cell-4/E1 stratum;
  - Step 34 does not emit L3b reinforcement/erosion/no-change classes;
  - Step 34 does not promote semantic curvature, experience, agency, spark, collapse, transfer, leakage, transit, or PyGRC-equivalent event claims.

## **Step 35 - Targeted L3a Report-Layer Formalization**

- [x] Formalize the Step-34 result as an optional targeted report layer:
  - `L3a_targeted_update_correlation_cell4_E1`.
- [x] Keep the layer narrow:
  - source family must be `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`;
  - envelope must be `E1_p21e_dt_drop_adaptive_homeostat_i3`;
  - accepted scalars must be direction-stability, Hessian Frobenius norm, and max absolute Hessian eigenvalue;
  - update windows must be `1`, `2`, and `3`.
- [x] Update the P28 report schema, validator, minimum fixture, and analyzer defaults.
- [x] Add contract tests for:
  - accepted emitted targeted L3a;
  - rejection outside cell-4/E1 scope;
  - rejection of L3a values when the layer is not emitted.
- [x] Preserve blocked claims:
  - no general L3a from targeted L3a;
  - no L3b reinforcement/erosion/no-change from L3a;
  - no experience, event, transfer, or semantic curvature claims.

Acceptance:
- Step 35 may formalize only a targeted optional L3a report layer.
- Step 35 must not promote general L3a or L3b.
- Step 35 must leave the layer unavailable by default in ordinary P28 reports.

Implementation boundary:
- Step 35 is schema/report-contract formalization only.
- Step 35 does not modify simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added Step-35 decision artifact:
  - `experiments/scripts/p28_build_step35_l3a_report_layer_decision.py`;
  - `experiments/configs/p28_step35_l3a_report_layer_decision_v1.json`;
  - `outputs/p28/step35-l3a-report-layer-decision-v1/p28_step35_l3a_report_layer_decision.md`.
- Updated report contract:
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`;
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`;
  - `experiments/configs/p28_flux_curvature_experience_report_minimum_v1.json`;
  - `experiments/scripts/p28_compute_flux_curvature_experience.py`.
- Verdict:
  - `L3a_targeted_update_correlation_report_layer_formalized`.
- Formalized layer:
  - `L3a_targeted_update_correlation_cell4_E1`.
- Required region fields:
  - Step-34 confirmation ref;
  - target source family;
  - target envelope;
  - target region id;
  - accepted scalars;
  - update windows;
  - correlation count and win count;
  - mean real, active-null, and delta correlations;
  - `l3a_claim_scope=targeted_update_correlation_cell4_E1_only`.
- Next-step decision:
  - Step 36 should inventory L4 operator/induced-geometry provenance.
  - Higher-cadence L3a/L3b telemetry is deferred as an evidence-quality followup.

## **Step 36 - L4 Operator-Provenance Feasibility Inventory**

- [x] Defer the higher-cadence L3a/L3b telemetry check:
  - preserve it as a later evidence-quality followup;
  - do not use the deferral to weaken the Step-35 L3a boundary.
- [x] Inventory the existing L4-relevant runtime/code surface:
  - `simulations/active/simulation-v22-cuda.py`;
  - `simulations/helpers/readback_hooks.py`;
  - `experiments/configs/p28_flux_curvature_artifact_inventory_v1.json`.
- [x] Record what existing artifacts can support:
  - L0 flux-gradient;
  - L1d structure-tensor direction proxy;
  - L1r selected-region true Hessian direction;
  - targeted L3a update-correlation.
- [x] Record what existing artifacts cannot support for L4:
  - no stored `K_xx/K_xy/K_yy` tensor fields;
  - no stored `g_xx/g_xy/g_yy` or inverse metric component fields;
  - no stored identity tensor/`I_sum` field for reconstructing identity contribution;
  - only trace/Frobenius operator proxies are available.
- [x] Forbid L4 emission from trace-only operator proxies:
  - no `J^T K J` claim from `T_grad_trace`, `T_rb_trace`, or `G_frob` alone;
  - no induced-geometry direction claim from scalar operator summaries;
  - no guessed-coefficient `K_proxy` promotion.
- [x] Emit a Step-36 summary artifact and markdown report.

Acceptance:
- Step 36 must distinguish "L4 empirically negative" from "L4 unavailable due to missing tensor provenance."
- Existing scalar operator traces may be used only as operator-magnitude context.
- Reportable L4 requires tensor component provenance or a separately versioned telemetry contract.

Implementation boundary:
- Step 36 does not change simulation code, source geometry, runtime envelopes, detector gates, report schema, or claim ceilings.
- Step 36 is an inventory/provenance decision only.

Implementation details:
- Added Step-36 inventory artifact:
  - `experiments/scripts/p28_build_step36_l4_operator_provenance_inventory.py`;
  - `experiments/configs/p28_step36_l4_operator_provenance_inventory_v1.json`;
  - `outputs/p28/step36-l4-operator-provenance-inventory-v1/p28_step36_l4_operator_provenance_inventory.md`.
- Verdict:
  - `L4_blocked_current_artifacts_operator_tensor_provenance_missing`.
- Main finding:
  - v22 contains operator equations and scalar operator diagnostics;
  - current field dumps persist `post_K_raw__T_grad_trace_field`, `post_K_raw__T_rb_trace_field`, and `post_g_postblend__G_frob_field`;
  - those fields do not preserve tensor orientation or off-diagonal structure, so they cannot support honest L4 flux-induced-geometry alignment.
- Next-step decision:
  - Step 37 should either define an L4 tensor telemetry contract or close L4 as blocked for current artifacts.

## **Step 37 - L4 Tensor Telemetry Reopen After 28C**

- [x] Consume the Step-36 L4 provenance inventory:
  - preserve the Step-36 result as correct for pre-28C/current historical artifacts;
  - do not retrofit L4 onto trace-only `T_grad_trace`, `T_rb_trace`, or `G_frob` artifacts.
- [x] Consume the 28C operator tensor telemetry closure evidence:
  - `experiments/configs/p28c_closure_summary_v1.json`;
  - `experiments/configs/p28c_operator_tensor_dump_smoke_v1.json`;
  - `experiments/configs/p28c_l4_reopen_criteria_v1.json`.
- [x] Verify that new opt-in telemetry resolves the Step-36 missing-provenance blocker for future/new dumps:
  - required raw-K tensor fields are present:
    - `post_K_raw__K_raw_xx_field`;
    - `post_K_raw__K_raw_xy_field`;
    - `post_K_raw__K_raw_yy_field`;
  - preferred term and postblend metric tensor fields are present;
  - tensor convention is declared as `basis=grid_xy`, `component_order=[xx, xy, yy]`, `tensor_form=[[xx, xy], [xy, yy]]`;
  - `post_K_raw` and `post_g_postblend` remain distinct stages.
- [x] Record the updated L4 decision:
  - historical artifacts remain `L4_unavailable_trace_only_operator_context`;
  - new 28C opt-in tensor telemetry is `L4_analyzer_prototype_provenance_ready`;
  - report-layer L4 remains `L4_unavailable_until_analyzer_validation`.
- [x] Preserve blocked claims:
  - no L4 metric from telemetry presence alone;
  - no experience, agency, spark, collapse, transfer, or semantic event claim;
  - no equivalence between `post_K_raw` and `post_g_postblend`;
  - no retroactive L4 promotion for pre-28C trace-only artifacts.

Acceptance:
- Step 37 must supersede only the missing-provenance blocker for new opt-in tensor telemetry.
- Step 37 must not invalidate the Step-36 conclusion for historical trace-only artifacts.
- Step 37 may reopen P28 L4 only for non-promoting analyzer-prototype work.
- L4 report emission remains unavailable until analyzer validation and report-contract update.

Implementation boundary:
- Step 37 does not change simulation code, source geometry, runtime envelopes, detector gates, report schema, or claim ceilings.
- Step 37 is a provenance re-evaluation using 28C evidence.

Implementation details:
- Added Step-37 reopen artifact:
  - `experiments/scripts/p28_build_step37_l4_tensor_telemetry_reopen.py`;
  - `experiments/configs/p28_step37_l4_tensor_telemetry_reopen_summary_v1.json`;
  - `outputs/p28/step37-l4-tensor-telemetry-reopen-v1/p28_step37_l4_tensor_telemetry_reopen_summary.md`.
- Verdict:
  - `L4_reopened_for_non_promoting_analyzer_prototype`.
- Updated L4 decision:
  - historical artifacts: `L4_unavailable_trace_only_operator_context`;
  - new tensor telemetry: `L4_analyzer_prototype_provenance_ready`;
  - report layer: `L4_unavailable_until_analyzer_validation`.
- Next-step decision:
  - Step 38 should build a non-promoting L4 analyzer prototype from 28C tensor telemetry;
  - report-layer L4 must remain unavailable until analyzer validation passes.

## **Step 38 - Non-Promoting L4 Analyzer Prototype**

- [x] Build a prototype analyzer over the 28C Step-8 tensor dump:
  - consume stored `Jx/Jy`;
  - consume `post_K_raw__K_raw_xx/xy/yy_field`;
  - consume `post_g_postblend__g_xx/xy/yy_field`;
  - consume raw-K contribution tensors (`grad_term`, `rb_term`, `id_term`) as decomposition context.
- [x] Use the declared tensor convention:
  - `basis=grid_xy`;
  - `component_order=[xx, xy, yy]`;
  - `tensor_form=[[xx, xy], [xy, yy]]`;
  - symmetric off-diagonal `xy`.
- [x] Compute non-promoting prototype metrics:
  - normalized quadratic operator alignment:
    - `A_T = (J^T T J) / (|J|^2 ||T||_F + eps)`;
  - deterministic rotated-flux null:
    - `J_rot=(-Jy, Jx)`;
  - real-minus-rotated-null delta;
  - dominant tensor-axis alignment;
  - tensor anisotropy.
- [x] Keep stage semantics distinct:
  - `post_K_raw` is raw operator tensor before regularization/postblend;
  - `post_g_postblend` is postblend metric tensor;
  - these stages are comparable only as separate readbacks, not equivalent tensors.
- [x] Preserve blocked claims:
  - no L4 report-layer emission;
  - no experience or agency claim;
  - no semantic event claim;
  - no retroactive L4 for pre-28C trace-only artifacts.

Acceptance:
- Step 38 may compute a prototype L4 operator-alignment diagnostic from 28C tensor telemetry.
- Step 38 must remain outside the formal P28 report layer.
- Step 38 must include a directional null comparison and stage provenance.
- Step 38 must not promote L4 until validation, regionalization, and report-contract gates exist.

Implementation boundary:
- Step 38 does not change simulation code, source geometry, runtime envelopes, detector gates, report schema, or claim ceilings.
- Step 38 is analyzer-prototype work only.

Implementation details:
- Added Step-38 analyzer prototype:
  - `experiments/scripts/p28_build_step38_l4_analyzer_prototype.py`;
  - `experiments/configs/p28_step38_l4_analyzer_prototype_summary_v1.json`;
  - `outputs/p28/step38-l4-analyzer-prototype-v1/p28_step38_l4_analyzer_prototype_summary.md`.
- Verdict:
  - `L4_operator_alignment_prototype_computed_non_promoting`.
- Main readback:
  - `post_K_raw` whole-field quadratic alignment mean: `0.762264`;
  - `post_K_raw` rotated-null mean: `0.637021`;
  - `post_K_raw` real-minus-null delta: `0.125243`;
  - `post_g_postblend` whole-field quadratic alignment mean: `0.704094`;
  - `post_g_postblend` rotated-null mean: `0.710076`;
  - `post_g_postblend` real-minus-null delta: `-0.005982`.
- Term decomposition:
  - `rb_term` carries the strongest directional contrast in this smoke dump (`real-minus-null delta=0.705745`);
  - this is prototype evidence only and must not be read as a report-layer L4 claim.
- Next-step decision:
  - Step 39 should validate and regionalize the L4 prototype before any report-layer update.

## **Step 39 - L4 Prototype Validation and Regionalization Decision**

- [x] Validate the Step-38 prototype against stronger first-pass controls:
  - rotated flux null;
  - spatially rolled flux null;
  - step-rolled flux null;
  - sign-flip invariance check.
- [x] Add derived regional masks for the 28C smoke dump:
  - whole field;
  - high-flux support;
  - high tensor anisotropy;
  - high tensor norm;
  - quadrants.
- [x] Keep the validation stage-specific:
  - validate `post_K_raw`;
  - validate `post_g_postblend`;
  - validate `post_K_raw::rb_term` as a candidate contribution term.
- [x] Require a first-control pass rule:
  - real alignment must exceed the maximum null alignment by `> 0.02`.
- [x] Preserve blocked claims:
  - no formal L4 report layer;
  - no replicated L4 from a single smoke dump;
  - no authored-region or L1r-region claim from derived masks;
  - no experience, agency, or semantic event claim.

Acceptance:
- Step 39 may validate whether the Step-38 signal survives stronger controls in the available smoke dump.
- Step 39 must treat single-dump evidence as prototype-only.
- Step 39 must not use derived masks as substitutes for authored/L1r regions.
- Step 39 must not update the formal P28 report layer.

Implementation boundary:
- Step 39 does not change simulation code, source geometry, runtime envelopes, detector gates, report schema, or claim ceilings.
- Step 39 is prototype validation/regionalization only.

Implementation details:
- Added Step-39 validation artifact:
  - `experiments/scripts/p28_build_step39_l4_prototype_validation.py`;
  - `experiments/configs/p28_step39_l4_prototype_validation_summary_v1.json`;
  - `outputs/p28/step39-l4-prototype-validation-v1/p28_step39_l4_prototype_validation_summary.md`.
- Verdict:
  - `L4_stage_specific_signal_survives_first_controls_prototype_only`.
- Main findings:
  - `post_K_raw` survives first-pass controls only in selected derived regions (`passing_region_count=1`);
  - whole-field `post_K_raw` real-minus-max-null delta is `0.015178`, below the strict `>0.02` regional pass rule;
  - `post_K_raw::rb_term` survives first-pass controls across all derived regions (`passing_region_count=8`) and remains the strongest candidate contribution;
  - `post_g_postblend` remains weak/null-competitive (`passing_region_count=0`).
- Interpretation:
  - L4 remains stage-specific and prototype-only;
  - the current evidence supports designing replicated tensor dumps with authored masks, not report-layer promotion.
- Next-step decision:
  - Step 40 should either design L4 replication runs with authored/regional masks or return to the deferred L2 refinement path.

## **Step 40 - L4 Tensor Rerun on Strongest L3a Target**

- [x] Rerun the strongest Step-35 L3a target with 28C tensor telemetry enabled:
  - source family: `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`;
  - envelope: `E1_p21e_dt_drop_adaptive_homeostat_i3`;
  - seeds: `2701`, `2702`, `2703`;
  - runtime: `simulations/active/simulation-v22-cuda.py`;
  - tensor flag: `RC_READBACK_OPERATOR_TENSOR_DUMP=1`.
- [x] Preserve the validated Step-35/Step-34 target scope:
  - `east_organelle_pressure_baffle`;
  - `east_organelle_moderate_membrane`.
- [x] Analyze authored-region L4 prototype metrics:
  - `post_K_raw`;
  - `post_K_raw::rb_term`;
  - `post_g_postblend`.
- [x] Apply the Step-39 first-control policy:
  - rotated flux null;
  - spatially rolled flux null;
  - step-rolled flux null;
  - pass rule: real alignment exceeds max null by `> 0.02`.
- [x] Preserve blocked claims:
  - no formal L4 report layer;
  - no experience or agency claim;
  - no semantic event claim;
  - no global L4 from targeted rerun;
  - no equivalence between `post_K_raw` and `post_g_postblend`.

Acceptance:
- Step 40 may upgrade L4 from smoke-derived prototype to targeted authored-region prototype evidence.
- Step 40 must require all three target seeds to complete with tensor fields.
- Step 40 must keep stage-specific verdicts separate.
- Step 40 must not promote formal L4 report emission.

Implementation boundary:
- Step 40 uses existing v22 runtime and 28C opt-in tensor telemetry.
- Step 40 does not change simulation code, source geometry, detector gates, report schema, or claim ceilings.

Implementation details:
- Ran the targeted tensor panel:
  - `outputs/p28/step40-l4-l3a-target-rerun-v1/campaign_manifest.json`;
  - three completed runs for seeds `2701`, `2702`, `2703`.
- Added Step-40 authored-region analysis artifact:
  - `experiments/scripts/p28_build_step40_l4_l3a_target_analysis.py`;
  - `experiments/configs/p28_step40_l4_l3a_target_rerun_summary_v1.json`;
  - `outputs/p28/step40-l4-l3a-target-rerun-v1/p28_step40_l4_l3a_target_rerun_summary.md`.
- Verdict:
  - `L4_targeted_tensor_rerun_authored_region_signal_partial_non_promoting`.
- Main findings:
  - `post_K_raw` passes first controls in both authored target regions across all seeds:
    - `east_organelle_pressure_baffle`: `3/3`, mean real-minus-max-null delta `0.166589`;
    - `east_organelle_moderate_membrane`: `3/3`, mean real-minus-max-null delta `0.206733`.
  - `post_K_raw::rb_term` is the strongest candidate contribution:
    - `east_organelle_pressure_baffle`: `3/3`, mean delta `0.700769`;
    - `east_organelle_moderate_membrane`: `3/3`, mean delta `0.659056`.
  - `post_g_postblend` remains non-promoting/null-competitive:
    - `east_organelle_pressure_baffle`: `0/3`, mean delta `-0.058347`;
    - `east_organelle_moderate_membrane`: `0/3`, mean delta `-0.057082`.
- Interpretation:
  - L4 evidence is now stronger than smoke-level and is tied to authored Step-35 target regions;
  - the signal is stage-specific to `post_K_raw`/`rb_term`;
  - formal L4 report emission still requires a report-contract decision and stronger comparator policy.
- Next-step decision:
  - Step 41 should close whether targeted L4 becomes an optional narrow report layer candidate or remains prototype-only pending broader replication.

## **Step 41 - L4 Comparator Policy and Report-Readiness Gate**

- [x] Consume Step-40 targeted L4 tensor rerun evidence.
- [x] Lock allowed candidate stages:
  - `post_K_raw` as `candidate_targeted_L4r_stage`;
  - `post_K_raw::rb_term` as `candidate_targeted_L4rb_stage`.
- [x] Lock blocked stage:
  - `post_g_postblend` remains `blocked_null_competitive_in_step40`;
  - no final/postblend induced-metric alignment claim is allowed.
- [x] Define current required comparators:
  - rotated flux;
  - spatially rolled flux;
  - step-rolled flux.
- [x] Define max-null authority:
  - real alignment must beat the maximum null, not only a weak null;
  - current targeted pass rule: `real_alignment_mean > max(rotated_flux, spatial_roll_flux, step_roll_flux) + 0.02`.
- [x] Define pre-broadening comparators:
  - active-region null;
  - same-region tensor-axis or tensor-shuffle null;
  - cross-stage negative check against `post_g_postblend`.
- [x] Lock blocked language:
  - no global L4;
  - no final induced-metric alignment claim;
  - no experience or agency claim;
  - no semantic event claim.

Acceptance:
- Step 41 may declare readiness for a narrow optional L4 layer decision only if Step-40 evidence passes all seed-region corners under max-null authority.
- Step 41 must keep `post_g_postblend` blocked.
- Step 41 must not itself modify the report schema or emit a formal L4 layer.

Implementation boundary:
- Step 41 is a policy/readiness decision only.
- Step 41 does not change simulation code, source geometry, runtime envelopes, detector gates, report schema, or claim ceilings.

Implementation details:
- Added Step-41 comparator policy artifact:
  - `experiments/scripts/p28_build_step41_l4_comparator_policy.py`;
  - `experiments/configs/p28_step41_l4_comparator_policy_summary_v1.json`;
  - `outputs/p28/step41-l4-comparator-policy-v1/p28_step41_l4_comparator_policy_summary.md`.
- Verdict:
  - `L4_comparator_policy_ready_for_narrow_optional_layer_decision`.
- Readiness findings:
  - targeted three-seed panel passed;
  - authored target regions used;
  - `post_K_raw` passes all target seed-region corners;
  - `post_K_raw::rb_term` passes all target seed-region corners;
  - `post_g_postblend` remains blocked;
  - `post_K_raw` delta floor is `0.165254`;
  - `rb_term` delta floor is `0.649659`.
- Allowed Step-42 options:
  - formalize `L4r_post_K_raw_operator_direction_selected_region`;
  - formalize `L4rb_readback_term_direction_selected_region`;
  - keep L4 prototype-only if the schema/comparator boundary is judged too narrow.

## **Step 42 - Narrow Optional L4rb Report Layer Decision**

- [x] Consume Step-40 targeted tensor rerun evidence and Step-41 comparator policy.
- [x] Choose the narrowest formalizable L4 path:
  - formalize `L4rb_readback_term_direction_selected_region`;
  - keep `L4r_post_K_raw_operator_direction_selected_region` as supporting context only;
  - keep broad `L4_induced_geometry` unavailable.
- [x] Update the P28 report schema and validator:
  - add optional layer key `L4rb_readback_term_direction_selected_region`;
  - require Step-40 and Step-41 provenance;
  - require source family `p26h_stage_b_envelope_replicate::cell_4_stable_withtransit`;
  - require envelope `E1_p21e_dt_drop_adaptive_homeostat_i3`;
  - require tensor stage `post_K_raw::rb_term`;
  - require current Step-41 comparators `rotated_flux`, `spatial_roll_flux`, and `step_roll_flux`;
  - require selected-region claim scope only.
- [x] Emit and validate an example L4rb report fixture.
- [x] Preserve blocked claims:
  - no global L4;
  - no final/postblend induced-metric alignment;
  - no `post_g_postblend` alignment claim;
  - no experience or agency claim;
  - no semantic event claim.

Acceptance:
- Step 42 may formalize only a selected-region, stage-specific, readback-term direction layer.
- Step 42 must not emit broad `L4_induced_geometry`.
- Step 42 must keep `post_g_postblend` blocked.
- Step 42 must require all selected seed-region corners to pass the Step-41 max-null comparator policy.

Implementation boundary:
- Step 42 changes only the P28 report contract/schema, fixture, summary artifact, and checklist.
- Step 42 does not change simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added Step-42 decision and fixture artifacts:
  - `experiments/scripts/p28_build_step42_l4rb_report_layer_decision.py`;
  - `experiments/configs/p28_step42_l4rb_report_layer_decision_v1.json`;
  - `experiments/configs/p28_flux_curvature_experience_report_l4rb_example_v1.json`;
  - `outputs/p28/step42-l4rb-report-layer-decision-v1/p28_step42_l4rb_report_layer_decision.md`.
- Updated report contract/schema:
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`;
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`.
- Verdict:
  - `L4rb_readback_term_direction_selected_region_formalized`.
- Formalized layer:
  - `L4rb_readback_term_direction_selected_region`;
  - tensor stage: `post_K_raw::rb_term`;
  - scope: `selected_region_readback_term_direction_only`.
- Emitted regions:
  - `east_organelle_pressure_baffle`: `3/3` seed-region corners pass; mean real-minus-max-null delta `0.700769`; delta floor `0.693780`;
  - `east_organelle_moderate_membrane`: `3/3` seed-region corners pass; mean real-minus-max-null delta `0.659056`; delta floor `0.649659`.
- Preserved boundaries:
  - broad `L4_induced_geometry` remains unavailable;
  - `post_K_raw` remains supporting context, not formalized as a separate L4r layer;
  - `post_g_postblend` remains blocked/null-competitive;
  - no global L4, final induced-metric, experience/agency, or semantic event claim is licensed.
- Next-step decision:
  - Step 43 should close the current P28 diagnostic ladder with L4rb before reopening deferred L2 or higher-cadence L3 telemetry.

## **Step 43 - P28 Flux-Curvature Diagnostic Ladder Closeout With L4rb**

- [x] Consume the current ladder closeout sources:
  - Step 31 static/directional classification ladder;
  - Step 35 targeted L3a report-layer decision;
  - Step 42 selected-region L4rb report-layer decision.
- [x] Freeze working diagnostic layers:
  - `L0`: reportable flux-gradient geometry-use diagnostic;
  - `L1d`: reportable structure-tensor direction proxy;
  - `L1r`: optional selected-region true Hessian-direction layer;
  - `L3a`: optional targeted update-correlation layer for `cell_4_stable_withtransit` / E1;
  - `L4rb`: optional selected-region readback-term tensor-direction layer.
- [x] Freeze exploratory or blocked layers:
  - `L2-neutral`: exploratory, stable but non-discriminating;
  - `L2-indefinite-refined`: exploratory partial signal;
  - `L2-semantic`: blocked;
  - `L3b`: blocked;
  - broad `L4_induced_geometry`: blocked;
  - `post_g_postblend` alignment: blocked.
- [x] Preserve deferred followups:
  - L2 narrowing pass;
  - higher-cadence L3a/L3b telemetry;
  - broader L4 validation with stronger comparators.
- [x] Preserve claim boundary:
  - no subjective experience;
  - no agency;
  - no semantic transfer;
  - no formal spark/collapse;
  - no global true L1;
  - no semantic L2 curvature classes;
  - no broad L4 induced-geometry alignment;
  - no PyGRC-equivalent event semantics.

Acceptance:
- Step 43 must be a current-state closeout, not a new analysis expansion.
- Step 43 must preserve all Step-42 L4rb restrictions.
- Step 43 must not reopen L2, L3b, or broad L4 in the same step.

Implementation boundary:
- Step 43 changes only closeout documentation and summary artifacts.
- Step 43 does not change simulation code, analyzer math, report schema, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added Step-43 closeout artifact:
  - `experiments/scripts/p28_build_step43_current_ladder_closeout.py`;
  - `experiments/configs/p28_step43_current_ladder_closeout_with_l4rb_v1.json`;
  - `outputs/p28/step43-current-ladder-closeout-with-l4rb-v1/p28_step43_current_ladder_closeout_with_l4rb.md`.
- Verdict:
  - `P28_current_flux_curvature_diagnostic_ladder_closed_with_L4rb`.
- Frozen synthesis:
  - P28 supports selected-region flux-curvature/operator-direction readback across `L0`, `L1d`, `L1r`, targeted `L3a`, and `L4rb`;
  - broad `L2` semantic curvature classes and full induced-geometry `L4` remain blocked.
- Next-step decision:
  - update the P28 paper narrative/retrospective before selecting any deferred L2, L3, or L4 continuation.

## **Step 44 - L2 Tensor-Refined Candidate Rerun**

- [x] Select a small L2 subset most likely to benefit from 28C tensor telemetry:
  - existing `cell_4_stable_withtransit` / `E1_p21e_dt_drop_adaptive_homeostat_i3` Step-40 tensor panel;
  - new `cell_3_stable_withtransit` / `E2_adaptive_i3_homeostat_off` tensor rerun;
  - target regions: `east_organelle_pressure_baffle`, `east_organelle_moderate_membrane`.
- [x] Rerun the complementary top geometry candidate with 28C tensor telemetry:
  - runtime: `simulations/active/simulation-v22-cuda.py`;
  - tensor flag: `RC_READBACK_OPERATOR_TENSOR_DUMP=1`;
  - seeds: `2701`, `2702`, `2703`;
  - source family: `cell_3_stable_withtransit`;
  - envelope: `E2_adaptive_i3_homeostat_off`.
- [x] Define active nulls using same-component organelle counterparts:
  - pressure-baffle active nulls: west/south pressure baffles;
  - moderate-membrane active nulls: west/south moderate membranes.
- [x] Test tensor-refined neutral L2 features:
  - tensor neutral shape fractions;
  - nonflat fraction;
  - indefinite fraction;
  - anisotropy;
  - tensor strength.
- [x] Keep the primary stage narrow:
  - `post_K_raw::rb_term` may support `L2t`;
  - broad `post_K_raw` remains context only;
  - `post_g_postblend` remains non-promoting.
- [x] Preserve blocked claims:
  - no semantic basin/ridge/saddle classing;
  - no global L2 from selected regions;
  - no experience or agency claim;
  - no spark/collapse claim;
  - no `post_g_postblend` L2 promotion.

Acceptance:
- Step 44 may support a narrow tensor-refined neutral `L2t` candidate only if selected real regions beat active nulls across all seed-region rows under the declared tensor-shape gate.
- Step 44 must not promote semantic L2 classes.
- Step 44 must not promote broad `post_K_raw` or `post_g_postblend` L2.

Implementation boundary:
- Step 44 runs a small CUDA tensor telemetry panel and adds analysis artifacts.
- Step 44 does not change simulation code, source geometry, detector gates, report schema, or claim ceilings.

Implementation details:
- Ran the Step-44 tensor panel:
  - `outputs/p28/step44-l2-tensor-candidate-rerun-v1/campaign_manifest.json`;
  - three completed runs for `cell_3_stable_withtransit` / `E2_adaptive_i3_homeostat_off` / seeds `2701-2703`.
- Added Step-44 analysis artifact:
  - `experiments/scripts/p28_build_step44_l2_tensor_refinement.py`;
  - `experiments/configs/p28_step44_l2_tensor_refinement_summary_v1.json`;
  - `outputs/p28/step44-l2-tensor-candidate-rerun-v1/p28_step44_l2_tensor_refinement_summary.md`.
- Verdict:
  - `L2_tensor_refined_selected_region_candidate`.
- Primary `post_K_raw::rb_term` result:
  - all selected rows pass the tensor-refined L2 gate: `12 / 12`;
  - mean anisotropy delta vs active nulls: `0.033862`;
  - mean nonflat-fraction delta vs active nulls: `0.039016`;
  - mean strength delta vs active nulls: `0.008411`.
- By region:
  - `east_organelle_pressure_baffle`: `6 / 6`, anisotropy delta mean `0.026531`, nonflat delta mean `0.026038`, strength delta mean `0.005834`;
  - `east_organelle_moderate_membrane`: `6 / 6`, anisotropy delta mean `0.041194`, nonflat delta mean `0.051995`, strength delta mean `0.010989`.
- Stage boundary:
  - broad `post_K_raw`: `0 / 12` under the Step-44 tensor-shape gate, context only;
  - `post_g_postblend`: `0 / 12`, remains blocked;
  - only `post_K_raw::rb_term` supports the narrow `L2t` candidate.
- Next-step decision:
  - Step 45 should decide whether to formalize `L2t_tensor_refined_neutral_selected_region` as an optional report layer, while continuing to block semantic `L2`.

## **Step 45 - L2t Readback-Tensor Shape Report Layer Decision**

- [x] Consume Step-44 tensor-refined L2 candidate evidence.
- [x] Formalize the narrow optional layer:
  - layer key: `L2t_readback_tensor_shape_selected_region`;
  - tensor stage: `post_K_raw::rb_term`;
  - claim scope: `selected_region_tensor_shape_only`;
  - active null policy: west/south same-component organelle active nulls.
- [x] Update the P28 report schema and validator:
  - add optional `L2t_readback_tensor_shape_selected_region`;
  - require Step-44 provenance;
  - require selected source family/envelope scope;
  - require `post_K_raw::rb_term`;
  - require positive anisotropy, nonflat, and tensor-strength deltas;
  - require selected-region tensor-shape claim scope.
- [x] Emit and validate an example L2t report fixture.
- [x] Keep semantic L2 unavailable:
  - `L2_curvature_classes` remains unavailable;
  - basin/ridge/saddle classing remains blocked.
- [x] Preserve blocked claims:
  - no semantic L2 basin/ridge/saddle classes;
  - no global L2 from selected regions;
  - no experience or agency claim;
  - no spark/collapse claim;
  - no `post_g_postblend` L2 promotion.

Acceptance:
- Step 45 may formalize only `L2t`, not broad or semantic `L2`.
- Step 45 must preserve `L2_curvature_classes` as unavailable.
- Step 45 must not promote `post_K_raw` or `post_g_postblend` L2.

Implementation boundary:
- Step 45 changes only report schema/validator, fixture, summary artifact, tests, and checklist.
- Step 45 does not change simulation code, source geometry, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added Step-45 decision and fixture artifacts:
  - `experiments/scripts/p28_build_step45_l2t_report_layer_decision.py`;
  - `experiments/configs/p28_step45_l2t_report_layer_decision_v1.json`;
  - `experiments/configs/p28_flux_curvature_experience_report_l2t_example_v1.json`;
  - `outputs/p28/step45-l2t-report-layer-decision-v1/p28_step45_l2t_report_layer_decision.md`.
- Updated report contract/schema:
  - `experiments/scripts/p28_flux_curvature_experience_report_contract.py`;
  - `experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json`.
- Verdict:
  - `L2t_readback_tensor_shape_selected_region_formalized`.
- Formalized layer:
  - `L2t_readback_tensor_shape_selected_region`;
  - tensor stage: `post_K_raw::rb_term`;
  - scope: `selected_region_tensor_shape_only`.
- Emitted rows:
  - 4 selected source/envelope/region rows;
  - all rows pass `3 / 3` seed-region corners.
- Preserved boundaries:
  - `L2_curvature_classes` remains unavailable;
  - `post_K_raw` remains context only;
  - `post_g_postblend` remains blocked;
  - no global L2, semantic curvature, experience/agency, or spark/collapse claim is licensed.
- Next-step decision:
  - Step 46 should refresh the P28 ladder with `L2t` now included as a working optional layer.

## **Step 46 - Final Flux-Curvature Diagnostic Ladder Closeout**

- [x] Consume the final closeout sources:
  - Step 43 current ladder closeout with L4rb;
  - Step 45 L2t report-layer decision.
- [x] Freeze the final working diagnostic ladder:
  - `L0`: reportable flux-gradient alignment/tension/persistence diagnostic;
  - `L1d`: reportable structure-tensor direction proxy;
  - `L1r`: optional selected-region true Hessian-direction layer;
  - `L2t`: optional selected-region readback-tensor shape layer;
  - `L3a`: optional targeted update-correlation layer;
  - `L4rb`: optional selected-region readback-term operator-direction layer.
- [x] Freeze blocked or deferred layers:
  - semantic `L2`;
  - `L3b`;
  - broad `L4_induced_geometry`;
  - `post_g_postblend` alignment.
- [x] Freeze the safe Paper-28 claim:
  - PDE-RC artifacts contain measurable flux-curvature phenomena under geometry qualification, regional scoping, active-null controls, and stage-specific tensor provenance;
  - P28 does not prove subjective experience, agency, semantic events, semantic L2 curvature classes, or broad induced-geometry L4.
- [x] Preserve blocked claims:
  - subjective experience;
  - agency;
  - semantic transfer;
  - formal spark/collapse;
  - global true L1;
  - semantic L2 basin/ridge/saddle classes;
  - general L3b reinforcement/erosion/no-change;
  - broad L4 induced-geometry alignment;
  - `post_g_postblend` alignment;
  - global geometry-quality ranking;
  - PyGRC-equivalent event semantics.

Acceptance:
- Step 46 must close the current P28 ladder rather than add new metrics.
- Step 46 must include `L2t` as a working optional layer after Step 45.
- Step 46 must preserve all semantic and phenomenological blocked claims.

Implementation boundary:
- Step 46 changes only closeout documentation, summary artifacts, and tests.
- Step 46 does not change simulation code, source geometry, analyzer math, report schema, runtime envelopes, detector gates, or claim ceilings.

Implementation details:
- Added Step-46 closeout artifact:
  - `experiments/scripts/p28_build_step46_final_ladder_closeout.py`;
  - `experiments/configs/p28_step46_final_flux_curvature_ladder_closeout_v1.json`;
  - `outputs/p28/step46-final-flux-curvature-ladder-closeout-v1/p28_step46_final_flux_curvature_ladder_closeout.md`.
- Verdict:
  - `P28_flux_curvature_diagnostic_ladder_final_closeout`.
- Final synthesis:
  - P28 supports selected-region flux-curvature/operator-direction readback across `L0`, `L1d`, `L1r`, `L2t`, targeted `L3a`, and `L4rb`;
  - semantic `L2`, `L3b`, broad `L4`, `post_g_postblend`, subjective experience, agency, and event claims remain blocked.
- Next-step decision:
  - update the Paper 28 narrative and retrospective with this final ladder state before adding any new P28 layers.

## Current Status

Paper 28 and this checklist are drafted.

Steps 1, 2, 2B, 3, 3B, 4, 5, 6, 7, 7B, 7C, 7D, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, and 46 are complete.

Step 9 initial registration is complete, but the public docs refresh remains deferred until after the current continuation decision is stable.

Step 26 is now complete. It emits and validates `p28_flux_curvature_experience_report_l1r_example_v1.json` with exactly one selected-region L1r record for `east_organelle_pressure_baffle`, while keeping global true L1 and L2 unavailable.

Step 27 is now complete. It closes L1r as a selected-region, geometry-qualified, active-null-replicated, diagnostic-only true-Hessian-direction layer and blocks all global L1, L2, semantic curvature, event, and experience-language overreads.

Step 28 is now complete. It keeps L1r selected-region only and blocks both L1c region-class promotion and global true L1.

Step 29 is now complete. It finds neutral L2 exploratory signal in L1r regions, but does not promote L2 because active nulls are too similar and real targets rarely beat them under the neutral-class gate.

Step 30 is now complete. It refines the shared `indefinite` class and finds partial within-class separation, especially in `east_organelle_pressure_baffle`, but L2 remains exploratory because real targets beat active nulls only `10 / 24` times and semantic curvature names remain blocked.

Step 31 is now complete. It closes the current state as a flux-curvature property classification ladder, not a direct experience classifier. Step 32 still follows as an L3 curvature-update classification feasibility step if P28 continues.

Step 32 is now complete. It finds stronger positive flux-to-curvature-update correlation in selected L1r regions than in active nulls, especially pressure-baffle, but every row remains `mixed`, so L3 reinforcement/erosion/no-change classification is not promoted.

Step 33 is now complete. It partially replicates the L3a update-correlation advantage across windows and curvature scalars, especially in `cell_4_stable_withtransit` and E1 adaptive/homeostatic strata, but the result remains exploratory and `L3b` classes stay blocked.

Step 34 is now complete. It confirms a narrow targeted L3a update-correlation candidate in the `cell_4_stable_withtransit` / E1 adaptive-homeostatic stratum, with `6 / 6` rows passing and `54 / 54` accepted scalar-window wins. This does not promote general L3a or L3b classes.

Step 35 is now complete. It formalizes `L3a_targeted_update_correlation_cell4_E1` as an optional targeted report layer with strict Step-34 provenance and scope gates. General L3a and L3b remain blocked.

Step 36 is now complete. It defers higher-cadence L3a/L3b telemetry and inventories L4 operator provenance. Existing artifacts are blocked for reportable L4 because they store scalar trace/Frobenius operator proxies but not tensor components or induced-geometry fields.

Step 37 is now complete. It redoes the Step-36 L4 decision using 28C evidence. Historical trace-only artifacts remain unavailable for L4, but new opt-in 28C tensor telemetry is provenance-ready for a non-promoting L4 analyzer prototype. L4 report emission remains unavailable until analyzer validation passes.

Step 38 is now complete. It builds the first non-promoting L4 analyzer prototype over the 28C tensor smoke dump. The prototype computes whole-field `J^T T J`-style operator alignment with a rotated-flux null and stage separation. It finds directional signal in `post_K_raw`, especially in the readback term, while `post_g_postblend` is near null/isotropic in this smoke run. This remains prototype-only; formal L4 report emission is still unavailable.

Step 39 is now complete. It validates and regionalizes the Step-38 prototype with stronger controls. `post_K_raw` retains only limited derived-region signal, `post_K_raw::rb_term` survives first-pass controls most strongly, and `post_g_postblend` remains non-promoting. Because this uses one smoke dump and derived masks rather than authored/L1r regions, L4 remains prototype-only.

Step 40 is now complete. It reruns the strongest L3a target (`cell_4_stable_withtransit` / E1 / seeds `2701-2703`) with 28C tensor telemetry enabled and evaluates authored target regions. `post_K_raw` and especially `post_K_raw::rb_term` pass first controls across all three seeds and both authored target regions, while `post_g_postblend` remains non-promoting. L4 is now stronger than smoke-level but still stage-specific and non-promoting.

Step 41 is now complete. It locks the L4 comparator policy and declares the Step-40 targeted `post_K_raw`/`rb_term` evidence ready for a narrow optional layer decision. `post_g_postblend`, global L4, final induced-metric alignment, experience/agency language, and semantic event claims remain blocked.

Step 42 is now complete. It formalizes the narrow optional `L4rb_readback_term_direction_selected_region` report layer for selected `post_K_raw::rb_term` regions only. Both `east_organelle_pressure_baffle` and `east_organelle_moderate_membrane` pass all three seed-region corners under Step-41 max-null authority. Broad `L4_induced_geometry`, final/postblend induced-metric alignment, and semantic/experience claims remain blocked.

Step 43 is now complete. It freezes the current P28 ladder as `L0`, `L1d`, `L1r`, targeted `L3a`, and `L4rb` working diagnostic layers, while keeping `L2`, `L3b`, broad `L4_induced_geometry`, and `post_g_postblend` exploratory or blocked. The next work should update the P28 paper narrative/retrospective before reopening deferred technical followups.

Step 44 is now complete. It reopens L2 through a narrow tensor-refined neutral path and finds a selected-region `L2t` candidate in `post_K_raw::rb_term`: all `12 / 12` selected seed-region rows beat active west/south organelle nulls on anisotropy, nonflat fraction, and tensor strength. Broad `post_K_raw`, `post_g_postblend`, global L2, and semantic basin/ridge/saddle classing remain blocked.

Step 45 is now complete. It formalizes the narrow optional `L2t_readback_tensor_shape_selected_region` report layer over `post_K_raw::rb_term` tensor-shape features. Semantic `L2_curvature_classes`, global L2, broad `post_K_raw` L2, and `post_g_postblend` L2 remain blocked.

Step 46 is now complete. It closes the final P28 flux-curvature diagnostic ladder: `L0`, `L1d`, `L1r`, `L2t`, targeted `L3a`, and `L4rb` are working diagnostic layers. Semantic `L2`, `L3b`, broad `L4_induced_geometry`, `post_g_postblend`, subjective experience, agency, semantic transfer, spark/collapse, and PyGRC-equivalent event claims remain blocked.

Open return note: L2 is now the weakest rung in the P28 ladder. `L2-neutral` is stable but non-discriminating, `L2-indefinite-refined` is only exploratory partial signal, and `L2-semantic` remains blocked. After the L4 provenance path is closed or versioned, return to L2 using the same narrowing strategy that worked for L3: target the strongest confirmed stratum (`cell_4_stable_withtransit` / E1), exclude non-promoting features, preserve active-null comparison, and test whether a narrower neutral/refined L2 candidate can separate real regions from active nulls without introducing semantic basin/ridge/saddle names.

Open return note: higher-cadence L3a/L3b telemetry remains deferred. It should be resumed only after the L4 provenance decision, using the Step-35 formalized target scope and without widening general L3a/L3b claim language.
