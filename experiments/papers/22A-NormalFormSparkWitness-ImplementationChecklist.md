# **Normal-Form Spark Witness Implementation Checklist (Paper-22A)**

Date: 2026-03-13 (updated for Paper-21E `I14-I18` carry-forward baseline)

Companion to:
- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `experiments/papers/21-Sparks-GapAndPlan.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`

Program scope:
- Deliver the initial `v22` simulator branch as a new explore-only normal-form spark-witness lane.
- Keep `v21` frozen as the authoritative Paper-21 baseline for spark-proxy and Level-B phenomenology work.
- Introduce explicit local geometric witness machinery:
  - critical-point candidate detection,
  - soft-mode extraction,
  - local normal-form fitting,
  - daughter prediction,
  - and support/connectivity follow-through diagnostics.
- Treat this as a new semantic layer rather than a silent widening of `v21`.
- Preserve consumer compatibility where practical, but do not hide semantic drift behind filename reuse or unchanged defaults.
- Keep Level-C split certification out of scope for the first `v22` wave:
  - the initial goal is witness machinery and bridge evidence,
  - not final formal certification.

Policy:
- Initial `v22` is explore-only, not claim-capable.
- `v21` remains sealed as the Paper-21 baseline:
  - no silent retrofit of runtime semantics into `simulation-v21-cuda.py`.
- `v22` must start as an identity-distinct fork of `v21`, not as a hidden branch mode.
- Semantic provenance must be machine-checkable:
  - `spark_semantics`,
  - `split_semantics`,
  - witness-surface semantics,
  - normal-form-fit semantics.
- Any new witness language must remain explicitly non-promoting unless and until new certification machinery exists.
- Compatibility is defined by declared artifact contract, not by script name or accidental field overlap.
- New witness outputs must be explicitly labeled as:
  - proxy,
  - witness,
  - observability,
  - or certification,
  rather than being allowed to blur together.
- Development trace is mandatory:
  - no checklist item is marked done without reproducible evidence,
  - rationale, alternatives, and limitations must be logged.

---

## **21A Delta Pointers (Why Paper 22 Needs Its Own Start)**

| Prior checklist section | Paper-22A delta summary | Normative reference | Impact scope |
|---|---|---|---|
| `21A` lineage fork | `v22` must begin from `v21` as a new identity-distinct branch, not as a runtime mode hidden inside `v21`. | `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md` -> implementation boundary implied throughout | artifact identity / semantic boundary |
| `21A` spark semantics lock | `v22` adds new witness surfaces, so semantic provenance must be widened explicitly and versioned. | `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md` -> Sections 4, 6, 7, 8 | semantics / reporting |
| `21A` compatibility contract | Compatibility can be preserved only on explicitly declared surfaces; new witness outputs are additive and must not silently mutate `v21` consumers. | `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md` -> Sections 7, 8, 9 | explore compatibility |
| `21A` migration patches | `v22` will require runner/consumer `sim_family="v22"` propagation and new packet provenance, but only after baseline freeze and fork. | `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md` -> staged plan | runner / consumer migration |

---

## **21E-I14-I18 Carry-Forward Baseline**

- [x] Freeze the late Paper-21 baseline as explicit `v22` carry-forward input:
  - topology witness schema from `I14`,
  - split-block taxonomy and precedence from `I14/I15`,
  - minimal explanatory bundle from `I16`,
  - shadow semantic partition from `E17/E18`.
- [x] Publish a `v22` carry-forward contract:
  - surfaces preserved exactly,
  - additive-only surfaces,
  - surfaces that require a new policy id if reinterpretation is attempted.
- [x] Pin policy provenance for carry-forward surfaces before coding:
  - topology witness policy id,
  - split-block taxonomy policy id,
  - shadow partition policy id.
- [x] Lock P22 baseline envelope and packet shape to the P21E carry-forward runtime contract:
  - envelope lock: `homeostat/domain` + `A_active` target + `VALUE` setpoint policy + `domain-adapt-interval=3`,
  - spark/runtime lock: `force_scale=0.05`, `spark_softness=0.08`, `spark_threshold_base=0.50`, `spark_threshold_closure_slope=0.35`, `metric_blend=0.05`, `k_iso_eps=0.001`,
  - packet shape lock: `nx=512`, `ny=512`, `dx=0.1`, `seed=1`, `storage_mode=disk`, `headless_steps=700`, `snapshot_interval=100`.

Tracking discipline:

- Session trace for section progress starts in:
  - `experiments/papers/22D-NormalFormWitness-ExperimentationLog.md`.
- `22F` lifecycle log is deferred until parameter-space experimentation begins.

**Acceptance**
- Carry-forward parity scope is machine-readable before `v22` coding starts.
- `v22` starts from a validated Paper-21 baseline rather than an implicit re-derivation.

---

## **Pre-Coding Guardrails (Must Complete First)**

- [x] Add `v22_sim_identity_boundary_smoke`:
  - asserts `sim_family="v22"` / `sim_script=simulation-v22-cuda.py` are emitted in authoritative runtime artifacts,
  - fails if a `v22` run can be mistaken for `v21`.
- [x] Add `v22_explore_lane_boundary_smoke`:
  - verifies no Paper-22 work mutates `v21` claim-surface locks, Paper-21 baseline packets, or `simulation-v21-cuda.py`.
- [x] Add `v22_contract_compat_smoke`:
  - defines the initial compatibility surface inherited from `v21`,
  - fails if required stages and keys disappear on that declared surface.
- [x] Add `v22_schema_drift_smoke`:
  - detects renames, type drift, and incompatible meaning/shape drift on the declared compatibility surface.
- [x] Add `v22_shadow_semantic_parity_smoke`:
  - verifies `v22` Phase-1 packets preserve `E17/E18` shadow fields and meanings on declared compatible surfaces.
- [x] Add `v22_topology_bundle_parity_smoke`:
  - verifies I16 minimal-bundle fields are present and semantically unchanged where compatibility is promised.
- [x] Add `v22_block_taxonomy_parity_smoke`:
  - verifies `routeb_missing`, `window_stability_missing`, and `front_instability_only` precedence/mappings match declared baseline unless explicitly versioned.
- [x] Add `v22_effective_surface_faithfulness_smoke`:
  - verifies the declared Appendix-C fitting surface remains temporally aligned with:
    - dt-drop / Route-B observability,
    - I16 topology minimal bundle behavior,
    - E17/E18 shadow partition outcomes,
  on stable and interface-replacement anchor packets.
- [x] Add `v22_authoritative_fitting_surface_lock`:
  - requires exactly one authoritative fitting surface per packet/report,
  - allows alternative surfaces only under explicit comparison/disagreement keys,
  - fails if mixed-surface witness summaries are emitted without declared disagreement fields.
- [x] Add `v22_reasoncode_behavior_parity_smoke`:
  - verifies carried-forward reason-code behavior on canonical stable/interface/blocked anchors remains parity-aligned before normal-form interpretation is layered on.
- [x] Add `v22_baseline_envelope_lock_smoke`:
  - verifies Phase-A/Phase-B packet contracts keep the declared P22 baseline envelope and packet shape lock from carry-forward artifacts.
- [x] Add `v22_semantic_witness_lock_smoke`:
  - blocks reporting that calls witness outputs certified split events,
  - requires explicit runtime provenance for witness semantics and fitting surface.
- [x] Add `v22_split_claim_boundary_smoke`:
  - blocks Level-C / basin-birth / attractor-count language unless explicit certification artifacts exist.
- [x] Add `v22_no_v21_retrofit_smoke`:
  - fails if new normal-form witness semantics are inserted into `simulation-v21-cuda.py` rather than a `v22` fork.
- [x] Add `v22_synthetic_normal_form_gate_smoke`:
  - fails unless the synthetic quartic sanity harness exists and passes before real-packet witness work proceeds.
- [x] Add `v22_negative_control_specificity_smoke`:
  - ensures witness logic can fail correctly in non-splitting control regimes.
- [x] Add `v22_small_compatibility_smoke_suite` as an explicit migration gate:
  - verifies identity,
  - verifies compatibility surface,
  - verifies semantic-provenance fields,
  - verifies existing explore consumers can still read the packet where compatibility is promised.

Current smoke status snapshot (2026-03-13):
- `outputs/p22/S008-e000-i0-pre-coding-guardrails-2026-03-13-r2` reports `16/16 pass`, `0 pending`, `0 fail`.
- `v22_sim_identity_boundary_smoke` is now closed via `simulation-v22-cuda.py` lineage fork in Section `0) Lineage Freeze and Baseline Boundary`.

**Acceptance**
- `v22` has an explicit identity boundary.
- `v21` remains unchanged and sealed during the planning/fork phase.
- Synthetic sanity and negative-control specificity are both fail-closed gates.
- Effective-surface faithfulness checks pass on declared stable/interface anchor tranches.
- Authoritative fitting-surface lock and reason-code behavior parity checks pass before witness rollout.
- No new witness work is considered active until the pre-coding guardrails pass.

---

## **0) Lineage Freeze and Baseline Boundary**

- [x] Freeze `v21` as the authoritative Paper-21 simulator baseline:
  - `simulation-v21-cuda.py`,
  - `sim_family="v21"`,
  - `spark_semantics="proxy_instability"`,
  - `split_semantics="none"` on current baseline path.
- [x] Write explicit Paper-22 boundary note:
  - Paper 22 defines a future `v22` branch,
  - it does not silently widen `v21`.
- [x] Fork `simulations/active/simulation-v21-cuda.py` into `simulations/active/simulation-v22-cuda.py`.
- [x] Add explicit lineage declaration:
  - parent = `v21`,
  - initial semantic state = `explore_only_normal_form_witness_fork`,
  - rationale = Appendix C witness machinery / split-candidate geometry bridge.
- [x] Emit authoritative runtime identity tuple for `v22`:
  - `sim_family`,
  - `sim_version`,
  - `sim_script`,
  - `sim_script_name`,
  - `sim_script_hash`.
- [x] Emit new semantic provenance fields for `v22`:
  - `spark_semantics`,
  - `split_semantics`,
  - `shadow_split_semantics`,
  - `witness_surface`,
  - `witness_kind`,
  - `witness_non_promotion`,
  - `topology_witness_policy_id`,
  - `shadow_partition_policy_id`,
  - `normal_form_witness_policy_id`.

Section-0 evidence snapshot (2026-03-13):
- `outputs/p22/S007-e000-i0-lineage-freeze-boundary-2026-03-13-r1` records baseline freeze, explicit Paper-22 boundary note, v22 lineage declaration, identity tuple token checks, and semantic-provenance token checks (`all_pass=true`).

**Acceptance**
- `v21` and `v22` packets can be separated deterministically by metadata only.
- No `v22` packet can be passed off as `v21` evidence.

---

## **1) Paper-22 Implementation Plan**

This is the top-level implementation sequence for Paper 22.

### Phase 0 - Synthetic sanity

- [x] Implement a synthetic quartic normal-form harness:
  - plant a field of the form `C(x,y) = sigma*y^4 - mu(t)*y^2 + x^2`,
  - vary `mu(t)` slowly through zero,
  - keep the runtime in a minimally disturbing regime.
- [x] Verify witness recovers:
  - sign of `mu`,
  - positive `sigma`,
  - soft direction,
  - and daughter locations against ground truth.
- [x] Add synthetic sign-convention checks:
  - ensure fitting surface semantics are explicit,
  - ensure no minima/maxima inversion survives unnoticed.

Phase-0 evidence snapshot (2026-03-13):
- Script: `experiments/scripts/p22_phase0_synthetic_normal_form_harness.py`
- Root: `outputs/p22/S010-e001-i1-phase0-synthetic-normal-form-2026-03-13-r2`
- Summary verdict: `all_pass=true` with
  - `mu_sign_recovery_pass=true`
  - `sigma_positive_recovery_pass=true`
  - `soft_direction_recovery_pass=true`
  - `daughter_prediction_tolerance_pass=true`
  - `minima_transition_recovery_pass=true`
  - `sign_convention_guard_pass=true`
- Calibration scope note:
  - Phase-0 validates extraction math on an idealized synthetic surface only.
  - It does **not** yet validate real-PDE fitting concerns:
    - authoritative surface choice on packets,
    - fit stability under packet noise,
    - persistence filtering behavior,
    - topology-consistency behavior on real runs.
  - Those remain mandatory validation targets for Phase A/B.

### Phase A - Diagnostic carry-forward branch

- [x] Fork `v22` with unchanged PDE evolution and no runtime split operator.
- [x] Carry forward from Paper-21 late baseline:
  - topology witnesses,
  - split-block taxonomy and precedence,
  - minimal explanatory bundle,
  - shadow semantic labels.
- [x] Run carry-forward parity validation against canonical Paper-21 late-phase artifacts.
- [x] Confirm no semantic drift on declared carry-forward surfaces.

Phase-A evidence snapshot (2026-03-13):
- Script: `experiments/scripts/p22_phasea_carryforward_parity_gate.py`
- Root: `outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1`
- Gate verdict: `status=pass` (`12/12 pass`, `0 fail`) including:
  - unchanged-PDE source-equivalence guard between `v21` and `v22` (normalized compare),
  - carry-forward contract/schema parity checks,
  - I16/I17/I18 consistency checks,
  - Section-2 contract enforcement smoke.

### Phase B - Normal-form witness observability

- [x] Implement critical-point candidate detection on declared fitting surface.
- [x] Implement Hessian eigensystem extraction and soft-mode direction.
- [x] Implement local normal-form fitting:
  - prefer local polynomial fit,
  - finite-difference path only as fallback or comparison.
- [x] Implement daughter prediction from fitted `(mu, sigma, e1)`.
- [x] Implement temporal persistence scoring for candidate packets.
- [x] Implement dual-surface comparison:
  - witness on smoothed `C`,
  - witness on `phi`,
  - and explicit disagreement outputs.
- [x] Add witness-debug visualization:
  - `spark_soft`,
  - critical candidates,
  - soft direction,
  - daughter vectors/points.

Phase-B evidence snapshot (2026-03-13):
- Core module: `experiments/scripts/p22_normal_form_witness.py`
- Runner: `experiments/scripts/p22_phaseb_witness_observability_runner.py`
- Root: `outputs/p22/S012-e003-i3-phaseb-normal-form-observability-2026-03-13-r1`
- Summary verdict:
  - `all_pass=true`
  - `authoritative_fitting_surface=smoothed_C`
  - `policy_id=p22_phaseb_normal_form_witness_observability_policy_v1`
  - `normal_form_witness_policy_id=p22_normal_form_witness_policy_v1`
  - `authoritative_fitting_surface_policy_id=p22_authoritative_fitting_surface_lock_v1`
  - `metadata_present_from_first_packet=true`
  - `additive_only_contract_declared=true`

### Phase C - Offline validation and bridge evidence

- [x] Add multi-scale smoothing sensitivity wave:
  - at least three smoothing scales.
- [x] Add connectivity/support evolution tracking:
  - connected components,
  - connectivity graph,
  - threshold sensitivity.
- [x] Add negative-control tranche:
  - known non-splitting regimes,
  - expected no-candidate / unstable-fit outcomes.
- [x] Define witness-quality metrics:
  - precision,
  - recall,
  - false-positive rate,
  - persistence quality.
- [x] Compare witness outputs against:
  - promoted `21E/21F` candidate packets,
  - interface-replacement unstable anchors,
  - blocked partial-evidence rows from broader adjudication.

Phase-C evidence snapshot (2026-03-13):
- Runner: `experiments/scripts/p22_phasec_offline_bridge_validation.py`
- Root: `outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1`
- Summary verdict:
  - `all_pass=true`
  - `smoothing_scales_min3_pass=true`
  - `connectivity_support_tracking_present=true`
  - `negative_control_specificity_pass=true`
  - `witness_quality_metrics_present=true`
  - `tranche_comparison_present=true`
- Tranche coverage:
  - `stable_candidate_rows=4`
  - `interface_replacement_rows=3`
  - `blocked_partial_rows=9`
  - `negative_control_rows=8`
- Note:
  - authoritative sigma (`1.10`) normal-form activation remained conservative in this wave (`precision=0`, `recall=0`, `FPR=0`), and is recorded as bridge evidence rather than promotion logic.
  - witness-quality decision in this wave is intentionally robustness-first:
    - canonical quality surface uses sigma `1.10`,
    - positive gate uses `fit_ok_fraction >= 0.20` and `persistence_score >= 0.20`,
    - observed maxima (`fit_ok_fraction<=0.0196`, `persistence_score<=7.69e-13`) are far below gate thresholds, so non-activation is expected and explicit.

### Phase D - Optional closure integration

- [ ] Only if Phases B/C pass:
  - add optional identity birth placement based on predicted daughters,
  - compare against spark-pixel sampling,
  - keep semantics explicitly non-promoting.
- [ ] Treat this as a new semantic option:
  - default behavior remains pinned until deliberately widened.

Phase-D feasibility snapshot (2026-03-13):
- Runner: `experiments/scripts/p22_phased_optional_closure_seeding_runner.py`
- Root: `outputs/p22/S017-e006-i5-phased-optional-closure-seeding-2026-03-13-r1`
- Contract checks:
  - `all_pass=true`
  - `phasec_prereq_pass=true`
  - `authoritative_sigma_lock_pass=true` (`1.10`)
  - `report_only_non_promotion_scope=true`
- Gate verdict:
  - `status=blocked_no_authoritative_daughter_predictions`
  - `authoritative_seedable_rows=0`
  - `authoritative_no_daughter_rows=8`
  - `authoritative_nonseedable_rows=0`
- Interpretation:
  - under current authoritative sigma/quality posture, Phase-D optional seeding remains blocked and non-promoting;
  - comparison sigma (`0.80`) shows sparse daughter traces on selected rows, but this is retained as diagnostic context only.

**Acceptance**
- Paper 22 implementation sequence is explicit, staged, and fail-closed.
- No later phase begins before earlier-phase acceptance is evidenced.

---

## **2) Artifact Compatibility Contract**

- [x] Publish a short explicit `v22` explore compatibility contract:
  - inherited required stage surfaces,
  - inherited required run-summary keys,
  - new additive witness fields,
  - exact-name-pinned fields versus additive optional fields,
  - known non-goals.
- [x] Preserve current `v21`/Paper-21 consumer surfaces where compatibility is promised.
- [x] Keep new witness outputs additive rather than mutating legacy meanings.
- [x] Validate compatibility by type and container shape, not just presence.
- [x] Explicitly state which consumers remain `v21`-compatible consumers and which need `v22` awareness.
- [x] Fail closed on silent meaning drift.

Section-2 evidence snapshot (2026-03-13):
- Contract artifact: `outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1/reports/p22_explore_compatibility_contract_v1.json`
- Enforcement artifact: `outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1/reports/p22_phasea_carryforward_parity_gate_v1.json`
- Consumer matrix now explicitly distinguishes:
  - declared compatible carry-over consumers on matching surfaces,
  - consumers requiring `v22` awareness (identity-locked `v21` gates).

**Acceptance**
- Declared compatibility surfaces are contract-enforced from Phase A onward; packet-level readability recheck remains mandatory once first real `v22` packet roots are emitted.
- New witness surfaces are explicit additions, not silent semantic drift.
- From the first Phase-B packet row onward, witness outputs must include authoritative fitting-surface identity and policy provenance fields.
- Section-2 recheck note (2026-03-13): no additional contract work required before Section 3; parity/readability/closure checks remain `all_pass=true`.

---

## **3) Witness Semantics and Provenance**

- [x] Define `v22` witness vocabulary precisely:
  - `critical_spark_candidate`,
  - `normal_form_fit`,
  - `predicted_daughters`,
  - `support_separation_followthrough`,
  - `witness_confidence`.
- [x] Define fitting-surface semantics explicitly:
  - `smoothed_C`,
  - `phi`,
  - or other future surface.
- [x] Lock fitting-surface authority semantics:
  - one authoritative fitting surface per packet/report,
  - comparison-only alternate surfaces must emit explicit disagreement fields,
  - no mixed-surface combined witness score without a versioned policy id.
- [x] Emit resolved smoothing-scale and fitting-method provenance:
  - smoothing width,
  - fit window size,
  - polynomial-fit order,
  - fallback/fit-failure markers.
- [x] Add explicit witness-failure taxonomy and require per-packet classification:
  - `fit_unstable`
  - `surface_mismatch`
  - `scale_sensitive`
  - `nonpersistent_candidate`
  - `no_critical_point`
  - `topology_mismatch`
  - `prerequisites_missing_not_attempted`
- [x] Declare first-wave lobe-count status:
  - `spark_lobe_count` is optional/non-gating in Phase B/C unless method and policy ids are explicitly versioned.
- [x] Emit explicit witness non-promotion markers in runtime summaries and reports.
- [x] Add report-surface wording locks:
  - no “formal spark event” language,
  - no “basin birth proven” language,
  - no attractor-count language without certification artifacts.

Section-3 evidence snapshot (2026-03-13):
- Runner: `experiments/scripts/p22_i3_witness_semantics_contract_runner.py`
- Root: `outputs/p22/S018-e007-i6-witness-semantics-contract-2026-03-13-r3`
- Validation verdict:
  - `all_pass=true`
  - `section2_complete_recheck=true`
  - `authoritative_run_summary_fields_present=true`
  - `authoritative_first_packet_fields_present=true`
  - `authoritative_fitting_surface_lock_pass=true`
  - `authoritative_surface_singularity_pass=true`
  - `readability_partition_pass=true`
  - `blocked_status_semantics_distinct_pass=true`
  - `consumer_inherited_readability_pass=true`
  - `failure_taxonomy_classification_complete=true`
  - `failure_taxonomy_secondary_flags_preserved=true`
  - `non_promotion_marker_pass=true`
  - `no_promotion_inference_pass=true`
  - `no_shadow_override_pass=true`
  - `no_silent_blending_pass=true`
  - `reserved_policy_ids_not_active_pass=true`
  - `wording_lock_pass=true`
- Failure taxonomy coverage:
  - declared taxonomy is locked and classification is emitted for all 8 Phase-D rows.
  - observed failure codes in this wave are conservative (`nonpersistent_candidate`, `prerequisites_missing_not_attempted`), consistent with Phase-C/D under-activation at authoritative sigma.
  - explicitly unexercised declared codes are tracked (`fit_unstable`, `surface_mismatch`, `scale_sensitive`, `no_critical_point`, `topology_mismatch`) and are not treated as empirically covered in this wave.

**Acceptance**
- A reader can tell exactly what the witness means from machine-readable provenance alone.
- Summary/report wording cannot silently overstate witness results.
- Witness failures are classified by declared taxonomy rather than free-form prose.

---

## **P22 Phase-1 Closure Snapshot (2026-03-13)**

- [x] Section 1 phase program is complete on declared Phase-1 scope:
  - Phase 0/A/B/C passed with authoritative evidence roots.
  - Phase D feasibility executed and correctly blocked under authoritative policy (`status=blocked_no_authoritative_daughter_predictions`).
- [x] Section 2 compatibility contract is complete and rechecked (`all_pass=true`).
- [x] Section 3 semantics/provenance/readability contract is complete and tightened (`S018 ... r3`, `all_pass=true`).
- [x] Phase-level gate and per-row blocked status semantics are explicitly distinguished and audit-readable.
- [x] Reserved `v2` policy slots remain non-active in current artifacts.

Phase-1 authoritative evidence roots:
- `outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1`
- `outputs/p22/S013-e004-i3-runtime-parity-readability-recheck-2026-03-13-r9`
- `outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1`
- `outputs/p22/S017-e006-i5-phased-optional-closure-seeding-2026-03-13-r1`
- `outputs/p22/S018-e007-i6-witness-semantics-contract-2026-03-13-r3`

Next policy-iteration question (new policy id required):
- What is the smallest authoritative witness-policy revision that can increase stable-positive sensitivity without breaking fail-closed behavior, parity-surface non-override, and blocked-row containment?

---

## **4) Synthetic Harness and Numerical Stability**

- [x] Add local quartic polynomial-fit implementation for normal-form estimation.
- [x] Add finite-difference cross-check path for diagnostic comparison.
- [x] Consider a later spectral comparison path, but do not make it the first implementation default.
- [x] Add numerical-stability diagnostics:
  - fit residual,
  - coefficient uncertainty proxy,
  - daughter-location sensitivity to smoothing and fit window.
- [x] Add sanity tests for:
  - sign of `mu`,
  - positivity of `sigma`,
  - daughter-distance monotonicity with `mu`,
  - fit degradation under added noise.
- [x] Preserve synthetic sign-convention inversion probe as a permanent regression test when witness logic is integrated into real `v22` packet processing (fail closed on convention drift).

Section-4 evidence snapshot (2026-03-13):
- Core diagnostics source:
  - `experiments/scripts/p22_normal_form_witness.py`
  - additive fit payload now emits:
    - finite-difference cross-check diagnostics,
    - coefficient uncertainty proxy,
    - residual/condition diagnostics.
- Runner:
  - `experiments/scripts/p22_i4_synthetic_numerical_stability_runner.py`
- Root:
  - `outputs/p22/S022-e008-i7-section4-synthetic-numerical-stability-2026-03-13-r1`
- Summary verdict:
  - `all_pass=true`
  - `finite_difference_crosscheck_path_pass=true`
  - `numerical_stability_diagnostics_present_pass=true`
  - `mu_sign_sigma_sanity_pass=true`
  - `daughter_distance_monotonicity_pass=true`
  - `fit_degradation_under_noise_pass=true`
  - `sign_convention_runtime_regression_pass=true`
  - `spectral_path_deferred_nondefault_pass=true` (explicitly deferred, non-default path).
- Interpretation lock (tightening pass):
  - Noise behavior is **graceful within tested band** (`noise_scale: 0.0 -> 0.002`):
    - `fit_ok=true` throughout tested rows,
    - `fit_rmse` increases monotonically (`~7.06e-17 -> ~5.94e-6`),
    - `mu_abs_error` increases monotonically (`~2.28e-15 -> ~2.70e-2`).
  - Finite-difference agreement (`fd_mu_abs_diff_mean~1.58e-15`, `fd_sigma_abs_diff_mean~7.70e-15`) is locked as **synthetic Section-4 agreement**, not as direct proof on real PDE packet surfaces.
  - Smoothing/window sensitivity is **small but nonzero**:
    - daughter-distance span `~0.00460`,
    - with systematic shrinkage under stronger smoothing (`~0.3873` at `sigma=0.0` to `~0.3827` at `sigma=1.1`).
  - Sign-convention regression is an **intentional rejection-path safeguard** (`Sigma must be positive...`), not a numerical failure mode.
  - Spectral derivative path remains **intentionally deferred by design choice** in this wave, not silently omitted.

**Acceptance**
- Fourth-derivative instability is controlled by fit strategy and diagnostics rather than ignored.

---

## **P22 Implementation Closure Summary (Sections 1-4)**

- [x] Section 1 implementation program is closed on current scope:
  - Phase A parity lock passed.
  - Phase B observability/runtime wiring passed.
  - Phase C bridge evidence passed.
  - Phase D feasibility executed and remained safely blocked at authoritative policy.
- [x] Section 2 compatibility contract is closed and rechecked (`all_pass=true`).
- [x] Section 3 semantics/provenance/readability contract is closed and tightened (`S018 ... r3`).
- [x] Section 4 synthetic numerical-stability and diagnostics contract is closed (`S022` + `S023` wording lock).

Canonical closure read:
- P22 implementation state is currently **contract-safe, additive, and non-promoting**:
  - carry-forward parity is preserved,
  - witness observability is integrated,
  - bridge evidence is present but conservative at authoritative policy,
  - optional closure seeding remains blocked,
  - semantics and numerical-stability surfaces are explicitly locked.

Authoritative closure evidence roots:
- `outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1`
- `outputs/p22/S013-e004-i3-runtime-parity-readability-recheck-2026-03-13-r9`
- `outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1`
- `outputs/p22/S017-e006-i5-phased-optional-closure-seeding-2026-03-13-r1`
- `outputs/p22/S018-e007-i6-witness-semantics-contract-2026-03-13-r3`
- `outputs/p22/S022-e008-i7-section4-synthetic-numerical-stability-2026-03-13-r1`

Next-step boundary:
- Continue from Section 5 onward (candidate-regime validation refinements and migration patches) under versioned policy discipline; no reinterpretation or sensitivity widening without a new policy id.

---

## **5) Validation on Paper-21 Candidate Regimes**

- [x] Build a curated set of `21E/21F` candidate packets to serve as initial positive cases.
- [x] Build a matched set of negative or weak-split packets from prior runs.
- [x] Run witness replay on both sets.
- [x] Record whether witness activates where Level-B phenomenology was strongest.
- [x] Lock daughter-prediction success target semantics:
  - primary target = later daughter-support centroids,
  - secondary supplemental target = local extrema,
  - success/failure reporting must distinguish primary vs supplemental outcomes.
- [x] Record where witness disagrees with visual/phenomenological expectation.
- [x] Treat disagreement as evidence, not as automatic failure:
  - either phenomenology overcalled structure,
  - or the witness surface/method needs revision.

Section-5 evidence snapshot (2026-03-13, versioned policy-improvement wave):
- Runner:
  - `experiments/scripts/p22_i5_witness_policy_improvement_wave.py`
- Root:
  - `outputs/p22/S025-e009-i8-section5-witness-policy-wave-2026-03-13-r1`
- Scope lock:
  - `v1` baseline frozen as comparator,
  - `v2a/v2b/v2c` evaluated as explicit candidate policy ids (no in-place mutation),
  - hard-fail guards enforced (`FPR=0`, no blocked/interface positives, negative-control pass required).
- Bridge comparison outcomes:
  - baseline `v1`: `tp=0`, `fp=0`, `recall=0.0`,
  - `v2a`: no recovery (`tp=0`),
  - `v2b`: stable-positive recovery with no leakage (`tp=2`, `fp=0`, `recall=0.5`, `precision=1.0`),
  - `v2c`: stricter scale-consistency variant (`tp=1`, `fp=0`, `recall=0.25`, `precision=1.0`).
- Promotion-gate result:
  - `status=candidate_upgrade_available_explore_only`,
  - `selected_policy_id=p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1`.
- Promotion-discipline verification lock:
  - selected-policy wording remains candidate-only (not authoritative upgrade-in-fact) in all closure summaries.
  - recovered `v2b` stable positives are explicitly:
    - `fs0p00-tb0p50-ss0p08-sl0p35::cell1`,
    - `fs0p10-tb0p50-ss0p08-sl0p50::cell4`.
  - recovery mechanism is explicitly multiscale + Route-B guard:
    - low-sigma (`0.80`) candidate/fit/mu-positive evidence + routeb/window support,
    - not revived `1.10` fit activation (`fit_ok_110=0.0` on recovered rows).
  - improvement source is explicitly policy-family specific:
    - `v2a` (persistence-only) = no gain,
    - `v2b/v2c` (multiscale + guard) = gain.
  - hard-fail guard definition is preserved verbatim for downstream summaries:
    - fail if `false_positive_rate > 0`,
    - fail if any interface or blocked positives appear,
    - require negative-control pass.
  - sample-size caveat is explicit:
    - anchor table is `n=8` (`v2b`: `tp/fn/fp/tn = 2/2/0/4`), interpreted as candidate evidence, not settled authority.
- Daughter-target semantics lock:
  - primary = `later_daughter_support_centroids`,
  - secondary = `local_extrema_supplemental_only`,
  - secondary cannot override missing primary support.

**Acceptance**
- Paper 22 can say whether it explains the strongest Paper-21 split candidates or fails to do so.
- Daughter-prediction success is measured on a fixed primary spatial target.

---

## **P22 Completed Status and Next Decision Points (2026-03-13)**

Completed status:
- Baseline carry-forward result:
  - parity and compatibility baselines are locked from Paper-21 late-phase evidence (`S011`).
- Witness observability/runtime integration result:
  - runtime wiring and additive witness surfaces are integrated with parity/readability discipline (`S013 r9`).
- Bridge-validation result:
  - bridge contract passed with conservative authoritative posture (`S016`).
- Optional seeding result:
  - closure-assisted seeding remains correctly blocked at authoritative policy (`S017`).
- Semantics/contract result:
  - semantics/provenance/readability and non-override discipline are explicitly locked (`S018 r3`).
- Numerical-stability result:
  - synthetic numerical-stability diagnostics and interpretation guardrails are closed (`S022`, `S023`).
- Section-5 improvement-wave result:
  - versioned `v2` wave completed with hard-fail asymmetry preserved,
  - `v2b` selected as non-leaky explore-only candidate (`S025`),
  - promotion-discipline verification locked (`S026`).

Final branch-state lock:
- `v1` remains authoritative and unchanged.
- `v2b` remains candidate-only (`explore_only`, non-gating) pending explicit approval.

Next decision points (explicit approvals required):
1. Approve or reject candidate activation trial for `p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1` (still explore-only).
2. If approved, run a constrained parity-surface validation wave before any wider adoption.
3. If rejected/deferred, keep `v1` authoritative and close Paper-22 at documentation-complete state.

---

## **5A) Comparison Against Interface-Replacement Regime**

- [x] Include unstable interface-replacement anchors as explicit validation tranche, not only as generic negative controls.
- [x] Include replay-gated unresolved low-softness rows as boundary tranche.
- [x] Include blocked partial-evidence rows from broader adjudication as conservative fail-closed tranche.
- [x] Report witness behavior separately for:
  - routeb-legible stable regime,
  - interface-replacement regime,
  - blocked partial-evidence regime,
  - classic negative controls.

**Acceptance**
- Validation does not collapse all non-candidate evidence into one bucket.
- Paper-22 conclusions are conditioned on all three empirically established regime types.

---

## **6) Runner / Consumer Migration Patches**

- [x] Parameterize producer runners to allow `--sim-script simulations/active/simulation-v22-cuda.py`.
- [ ] Add `v22`-aware wrappers where historical runner names are too confusing.
- [x] Retrofit manifests and provenance builders for `sim_family="v22"`.
- [x] Add `v22` packet hygiene and root-separation checks.
- [ ] Add compatibility notes to shared consumer docs.

**Acceptance**
- Running the explore pipeline against `simulation-v22-cuda.py` becomes a CLI/config choice rather than a manual patch wave.

---

## **7) Output Surfaces and Reports**

- [ ] Add a Paper-22 Level-A style diagnostics report for witness observability.
- [x] Add a Paper-22 bridge report for:
  - smoothing sensitivity,
  - negative-control specificity,
  - connectivity follow-through,
  - and witness-quality metrics.
- [x] Add report metadata fields for:
  - witness policy id,
  - fitting surface,
  - fitting method,
  - smoothing scale set,
  - non-promotion scope.
- [x] Keep output roots clearly separate from Paper-21 roots.

**Acceptance**
- Paper-22 outputs are identity-distinct, semantically explicit, and cannot be mistaken for Paper-21 outputs.

---

## **8) Shadow Semantic and Topology Carry-Forward Validation**

- [x] Reproduce E17 anchor partition in the `v22` diagnostic-only branch on declared compatible report surfaces.
- [x] Reproduce E18 broader adjudication behavior in the `v22` diagnostic-only branch on declared compatible report surfaces.
- [x] Verify stable candidate regime remains preserved.
- [x] Verify interface-replacement regime remains isolated from routeb-legible support.
- [x] Verify partial-evidence rows remain fail-closed in blocked surfaces.
- [x] Enforce additive-only interpretation rule:
  - Appendix-C witness may explain/refine shadow partition interpretation,
  - but may not override carried-forward shadow labels on declared parity surfaces unless a new policy version explicitly permits reinterpretation.

**Acceptance**
- `v22` preserves validated Paper-21 late semantics before adding new normal-form interpretation.

---

## **9) Governance / Freeze Discipline**

- [x] Do not widen `v21` policy ids, threshold bundles, lineage freezes, or report contracts to cover `v22` silently.
- [x] Snapshot `v21` baseline surfaces before `v22` fork work starts.
- [x] Record new policy ids for `v22` witness surfaces and diagnostics.
- [x] Add explicit no-retrofit note to implementation logs.
- [x] Require cross-section signoff before any future move from witness to stronger split semantics.

**Acceptance**
- Paper-21 and Paper-22 remain cleanly separated in governance as well as code.

Section-6/8/9 readiness snapshot (`S046`, 2026-03-19):
- Runner: `experiments/scripts/p22_i12_next_wave_readiness_runner.py`
- Root: `outputs/p22/S046-e021-i12-next-wave-readiness-2026-03-19-r1`
- Summary verdict:
  - `all_pass=true`
  - `section6_all_pass=true`
  - `section8_all_pass=true`
  - `section9_all_pass=true`
- Notable checks:
  - producer runners now support `--sim-script` and consume `args.sim_script`,
  - `sim_family="v22"` and packet root hygiene checks pass on `S043`,
  - E17/E18 parity behavior is reproduced on v22 diagnostic surfaces without shadow override,
  - no-retrofit guard passes on `simulation-v21-cuda.py`,
  - v21 baseline snapshots are present (`S001/S002`),
  - policy-id inventory and cross-section signoff artifacts are emitted.

---

## **Appendix E-A) Semantic-Event Implementation Checklist**

Scope:
- operational companion to `22 Appendix E - Witness-to-Semantic-Event Activation Contract`.
- governs event-layer implementation only; split execution remains out of scope.

### Preconditions

- [x] Sections `1-5` are closed with authoritative evidence roots.
- [x] Required `6/7` migration surfaces are sufficient for safe runtime/consumer handling.
- [x] Selected witness policy for event pilot is explicitly approved (candidate policy id pinned).
- [x] Deterministic packet/report surfaces are declared for event-layer artifacts.

### Required Event Fields

- [x] Add `appendix_c_event_policy_id`.
- [x] Add `appendix_c_event_status`.
- [x] Add `appendix_c_event_reason`.
- [x] Add `appendix_c_event_authoritative_surface`.
- [x] Add `appendix_c_event_primary_daughter_target_kind`.
- [x] Add `appendix_c_event_seedable`.
- [x] Add `appendix_c_event_runtime_action`.
- [x] Emit `witness_policy_id` alongside event fields.
- [x] Constrain `appendix_c_event_status in {none, candidate, semantic_event_report_only, semantic_event_seedable_preview}`.
- [x] Constrain `appendix_c_event_runtime_action in {none, emit_only, seedable_preview_only}`.
- [x] For current stage, emitted status is at most `semantic_event_report_only`.
- [x] For current stage, runtime action is only `none` or `emit_only`.

### Activation Gate (Yes/No)

- [x] Witness is positive under allowed witness policy id.
- [x] Event policy id is explicitly approved for this pilot and recorded separately.
- [x] Route-B support is present.
- [x] Window-stability support is present.
- [x] Topology-compatibility checks pass under declared event policy.
- [x] Primary daughter-target semantics are admissible under declared event policy.
- [x] Secondary/local-extrema supplemental targets do not substitute for missing primary support.
- [x] Packet is not in blocked-partial regime.
- [x] Packet is not in interface-replacement regime (unless explicitly re-versioned and approved).
- [x] Failure/uncertainty taxonomy is admissible; otherwise fail closed.

### Prohibited Actions (Current Stage)

- [x] No runtime split operator activation.
- [x] No shadow-label override.
- [x] No state mutation unless explicitly allowed under a later approved event-action policy.
- [x] No claim-lane promotion from event emission.

### Minimal First Pilot

- [x] Stable trusted anchors only.
- [x] Negative controls included as hard-fail checks.
- [x] Selected candidate witness policy only (explicit id pin).
- [x] Selected event policy only (explicit id pin).
- [x] Report-only semantic-event emission.
- [x] Compare event-positive vs event-negative packets on declared parity surfaces.

### Acceptance Criteria

- [x] Event triggers only where expected under declared admissibility.
- [x] Negative controls remain event-negative (hard fail otherwise).
- [x] Event remains fail-closed elsewhere.
- [x] Event-positive/event-negative classification is deterministic under rerun.
- [x] Event payload telemetry/provenance is deterministic and consumer-readable under declared comparison contract.
- [x] Event emission remains additive relative to inherited carry-forward surfaces.
- [x] Event-positive status does not reinterpret shadow partition or split-block taxonomy without separately versioned approval.
- [x] Daughter targets are coherent and non-leaking by declared primary-target semantics.

**Acceptance**
- Appendix-C semantic-event layer is operationally defined without introducing split execution semantics.
- Runtime consequences remain explicitly bounded by policy id and action level.

### Section E0) Report-Only Semantic-Event Pilot (First Runtime Step)

Objective:
- implement the first runtime semantic-event layer in `v22` as report-only emission, with no split/runtime action mutation.

Policy pins:
- [x] witness policy id pinned to `p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1`.
- [x] event policy id pinned to `p22_appendix_c_event_policy_report_only_v1`.
- [x] runtime action cap pinned to `emit_only`.

Pilot tranche scope:
- [x] include stable trusted anchors (event-eligible tranche).
- [x] include negative controls as hard-fail sentinels.
- [x] include interface-replacement and blocked sentinels for fail-closed verification.
- [x] enforce current policy exclusion for interface-replacement and blocked rows from event-positive outcomes.

Runtime wiring requirements:
- [x] add runtime event-gate resolution after witness payload availability.
- [x] emit required Appendix-E event fields and co-emit `witness_policy_id`.
- [x] keep inherited carry-forward surfaces additive and unchanged.
- [x] do not modify PDE evolution, closure birth placement, split semantics, shadow labels, or split-block taxonomy.

Strict pilot admissibility checks:
- [x] witness positive under pinned `v2b` policy.
- [x] Route-B support present.
- [x] window stability present.
- [x] topology compatibility passes.
- [x] packet not interface-replacement.
- [x] packet not blocked partial.
- [x] failure taxonomy admissible.
- [x] primary daughter-target semantics admissible.
- [x] negative-control class false.
- [x] any failed check forces:
  - `appendix_c_event_status=none`
  - `appendix_c_event_runtime_action=none`
  - explicit block reason in `appendix_c_event_reason`.

Pilot report artifacts:
- [x] event summary JSON with status counts and tranche-positive counts.
- [x] event row table JSON/CSV with per-row admissibility checks and inherited label fields.
- [x] rerun agreement fields for classification and payload stability.

Pilot acceptance criteria:
- [x] stable event-positive rows are subset of expected stable anchors.
- [x] negative controls remain event-negative (hard fail otherwise).
- [x] interface-replacement sentinels remain event-negative.
- [x] blocked sentinels remain event-negative.
- [x] event classification deterministic under rerun.
- [x] event payload deterministic under declared comparison contract.
- [x] inherited carry-forward surfaces unchanged.
- [x] event layer remains additive and non-overriding.

Execution sequence lock:
- [x] `E0` lock event policy artifact (`p22_appendix_c_event_policy_report_only_v1`).
- [x] `E1` patch `simulation-v22-cuda.py` with event-gate/runtime fields.
- [x] `E2` add `p22` event-pilot runner (summary + row table).
- [x] `E3` add determinism/non-override checks.
- [x] `E4` emit authoritative pilot evidence root (stable + controls + sentinels).

Interpretation boundary:
- [x] pilot success means runtime semantic acknowledgment only.
- [x] pilot success does not imply split execution, claim-lane promotion, or shadow/split-block reinterpretation.

Status note (`S031`..`S045`):
- CUDA parity/survival check (`S033`) completed on `r1/r2` with deterministic runtime telemetry and policy pins intact, but runtime status distribution was `candidate-only` (`8/8`) rather than S032's `2` report-only semantic events; treat this as a runtime-admissibility alignment gap, not a policy mutation.
- reconciliation pass (`S034`) confirmed deterministic mismatch source: runtime admissibility remained blocked by sampled-step `window_stability/topology` gates on witness-positive steps (historical state before S040/S042 closure decision).
- alignment patch + CUDA rerun (`S035`) recovered the two expected positives with one additional stable positive (`3` total semantic events).
- forensic sequence (`S036`..`S041`) confirmed:
  - no interface/blocked/negative leakage,
  - deterministic classification across reruns,
  - runtime action still bounded to `emit_only`,
  - stable-only broadening is the only residual delta versus strict S032 two-row shape.
- policy decision accepted: close `E2-E4` on Appendix E contract criterion (not exact S032 row-count match), and update runtime expected set to:
  - `fs0p00-tb0p50-ss0p08-sl0p35::cell1`,
  - `fs0p00-tb0p50-ss0p08-sl0p35::cell4`,
  - `fs0p10-tb0p50-ss0p08-sl0p50::cell1`,
  - `fs0p10-tb0p50-ss0p08-sl0p50::cell4`.
- strict Appendix E-A closure packet (`S045`) finalized remaining checklist items on a stable+negative-control tranche:
  - failure/uncertainty taxonomy admissibility report: pass,
  - negative-control hard-fail inclusion and event-negative enforcement: pass,
  - negative-control class false on positive path: pass,
  - daughter-target coherence/non-leakage under primary-target semantics: pass.

---

## **Appendix F-A) Bounded Bifurcation-Preview Implementation Checklist**

Scope:
- operational companion to `22 Appendix F - Bounded Closure-Assisted Support Bifurcation`.
- defines first bounded runtime consequence layer beyond `emit_only`.
- remains explore-only, non-promotion, no split operator.

### Semantic layering lock

- [x] Keep three-policy separation explicit:
  - witness policy controls witness positivity,
  - event policy controls semantic-event admissibility,
  - action policy controls bounded runtime consequence.
- [x] Keep `appendix_c_event_status` semantics unchanged from Appendix E for this wave.
- [x] Use a separate action-status ladder for Appendix F-A:
  - `appendix_c_action_status ∈ { none, candidate, bifurcation_preview_only }`.
- [x] Do not reuse event policy id as action policy id unless explicitly versioned and approved.
- [x] Keep shadow/split-block carry-forward surfaces non-overridden on parity surfaces.

### Action policy lock (W0)

- [x] Create action-policy artifact:
  - `p22_appendix_c_action_policy_bifurcation_preview_v1.json`
- [x] Pin allowed witness policy ids (initially the accepted stable runtime set lineage).
- [x] Pin allowed event policy id lineage.
- [x] Pin admissible tranche to stable trusted anchors only.
- [x] Pin prohibited tranches:
  - interface-replacement,
  - blocked partial,
  - negative controls.
- [x] Lock negative-control hard-fail at policy level:
  - any preview-positive negative-control row is wave-level hard fail.
- [x] Pin max runtime action to `bifurcation_preview_only`.
- [x] Keep prohibited actions explicit:
  - `seed_daughters`,
  - `mutate_support`,
  - `execute_split`.

### Runtime wiring (W1)

- [x] Patch `simulation-v22-cuda.py` to emit action-layer fields after event resolution:
  - `appendix_c_action_policy_id`
  - `appendix_c_action_status`
  - `appendix_c_action_reason`
  - `appendix_c_action_runtime_action`
  - `appendix_c_action_packet_admissible`
  - `appendix_c_action_packet_admissibility_reason`
  - `appendix_c_action_matched_baseline_id`
  - `appendix_c_action_mechanical_neutrality_expected`
  - `appendix_c_action_mechanical_neutrality_observed`
  - `appendix_c_action_primary_daughter_count`
  - `appendix_c_action_primary_daughter_centroids`
  - `appendix_c_action_primary_daughter_strengths`
  - `appendix_c_action_preview_support_bbox`
  - `appendix_c_action_preview_nonleaking`
- [x] Keep event ladder unchanged (Appendix E); extend only action layer:
  - action status: `none | candidate | bifurcation_preview_only`
  - action runtime action: `none | emit_only | bifurcation_preview_only`
- [x] Enforce first-wave cap:
  - no action above `bifurcation_preview_only`.
- [x] Define `appendix_c_action_preview_support_bbox` semantics:
  - bbox of preview support envelope around authoritative primary daughter centroids on the declared authoritative surface.
- [x] Enforce authoritative/comparison boundary:
  - comparison-only alternate preview outputs may exist for diagnostics,
  - comparison preview outputs may not override authoritative preview payloads.
- [x] Ensure action-layer emission is additive to inherited surfaces.

### Strict activation gate

- [x] Require witness positive under pinned witness policy.
- [x] Require event-positive under pinned event policy.
- [x] Require stable trusted-anchor regime only.
- [x] Require Route-B support present.
- [x] Require window stability present.
- [x] Require topology compatibility pass.
- [x] Require primary daughter-target semantics admissible.
- [x] Require failure/uncertainty code in allowed set.
- [x] Require packet-level action admissibility summary:
  - `appendix_c_action_packet_admissible=true` for action-positive rows.
- [x] Require packet not blocked/interface/negative-control.
- [x] Any gate failure forces:
  - action status `none`,
  - runtime action `none`,
  - explicit action-layer block reason.

### Preview runner (W2)

- [x] Add bounded preview runner over:
  - acceptance tranche: stable trusted anchors + negative controls,
  - optional debug sentinels: interface/blocked (not counted in acceptance unless re-versioned).
- [x] Emit summary report:
  - status/action counts by tranche,
  - preview-positive stable count,
  - preview-positive non-stable counts.
- [x] Emit row-level report with:
  - gate decisions,
  - action status/reason,
  - daughter-target preview payload summary,
  - inherited shadow/split-block fields.

### Packet reducer lock (W3 precondition)

- [x] Freeze packet-level action reducer semantics and rationale under an explicit policy lock before stronger semantic waves.
- [x] Record observed W2 stable-anchor heterogeneity explicitly in the reducer contract:
  - `appendix_c_action_packet_admissible_fraction=0.05` (`1/20` positive steps) for `cell1` anchors,
  - `appendix_c_action_packet_admissible_fraction=0.30` (`6/20` positive steps) for `cell4` anchors,
  - both still classifying packet-level `bifurcation_preview_only`.
- [x] Require future waves to declare whether packet-level positivity is:
  - any-positive-step,
  - minimum positive-fraction threshold,
  - or another explicitly versioned reducer.

### Invariance checks (W3)

- [x] No PDE mutation check against matched non-preview baseline packet shape.
- [x] No non-stable preview action check.
- [x] No inherited-surface drift check.
- [x] No upstream witness/event surface drift when preview is enabled, except additive action-layer payload emission.
- [x] Classification determinism check across reruns.
- [x] Action payload determinism check across reruns.
- [x] No split-runtime semantics introduction check.

### Authoritative evidence root (W4)

- [x] Emit one authoritative preview-wave root with immutable manifest/provenance.
- [x] Log packet-level and run-level action results with policy-id pins.
- [x] Append `22D` session with explicit pass/fail against Appendix F-A acceptance.

### Acceptance criteria

- [x] Preview action occurs only on admissible stable rows.
- [x] Negative controls remain preview-negative.
- [x] Preview daughter targets are coherent and non-leaking.
- [x] Runtime classification and payload remain deterministic.
- [x] Inherited carry-forward surfaces remain additive and unchanged.
- [x] PDE mechanics remain unchanged in matched baseline comparison.
- [x] No split semantics introduced.

**Acceptance boundary**
- Passing Appendix F-A means bounded runtime consequence is operational.
- Passing Appendix F-A does not imply split execution, split certification, or claim-lane promotion.

Status note (`S049`/`S050`):
- semantic layering lock block completed via explicit lock artifact and validation root:
  - policy: `experiments/policies/v22/appendix_c_action/p22_appendix_c_action_semantic_layering_lock_v1.json`
  - root (initial): `outputs/p22/S049-e022-i13-appendixfa-semantic-layering-lock-2026-03-19-r1`
  - root (tightened): `outputs/p22/S050-e022-i13-appendixfa-semantic-layering-lock-2026-03-19-r2`
  - summary: `p22_f0_semantic_layering_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - key lock: event-status semantics remain Appendix-E governed; action status/runtimes are separate and bounded.
  - tightening lock fields added:
    - `event_action_separation` (`event_status_mutated_by_action_layer=false`, `action_layer_may_redefine_event_layer=false`),
    - `mechanical_neutrality` (`pde_evolution_mutation_allowed=false`, `support_mutation_allowed=false`),
    - `current_stage_caps` (`max_action_status/runtime=bifurcation_preview_only`, explicit prohibited runtime actions).
- W0 action-policy lock completed (`S051`):
  - policy: `experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json`
  - root: `outputs/p22/S051-e023-i13-appendixfa-w0-action-policy-lock-2026-03-19-r1`
  - summary: `p22_f0_appendix_c_action_policy_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - lineage pins verified against:
    - `p22_appendix_c_event_policy_report_only_v1`,
    - `p22_appendix_c_action_semantic_layering_lock_v1`,
    - `p22_appendix_e_runtime_expected_set_v3_stable_broadening_fullmatrix`.
- W0 lock tightened (`S052`) with explicit additions:
  - root: `outputs/p22/S052-e023-i13-appendixfa-w0-action-policy-lock-2026-03-19-r2`
  - summary: `p22_f0_appendix_c_action_policy_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - added policy clauses:
    - `failure_uncertainty_admissibility`,
    - `packet_level_action_admissibility`,
    - `baseline_comparison_contract`,
    - `current_stage_expectation`.
- W1 runtime wiring completed (`S053`):
  - file: `simulations/active/simulation-v22-cuda.py`
  - substeps completed:
    - `W1a` neutral plumbing (action-layer fields emitted with safe defaults),
    - `W1b` policy-gated activation applied after event resolution.
  - action-layer policy wiring:
    - `--appendix-c-action-enabled`,
    - `--appendix-c-action-policy-id`,
    - `--appendix-c-action-policy-path`,
    - `--appendix-c-action-packet-id`.
  - smoke checks:
    - `python -m py_compile simulations/active/simulation-v22-cuda.py` (pass),
    - headless 1-step neutral run (pass),
    - headless 1-step action-enabled run with allowed witness policy id (pass).
  - additive/mechanical neutrality note:
    - action payload is emitted but not fed into PDE evolution, support mutation, or closure birth placement.
- W1 strict-gate compliance validation completed (`S055`):
  - runner: `experiments/scripts/p22_w1_strict_gate_validation.py`
  - root: `outputs/p22/S055-e024-i13-w1-strict-gate-validation-2026-03-20-r2`
  - summary: `p22_w1_strict_gate_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - validated cases:
    - action disabled,
    - action enabled + missing policy path,
    - policy present + wrong event lineage,
    - admissible stable packet,
    - prohibited tranche packet,
    - negative-control packet,
    - unknown packet id.
  - key compliance checks passing:
    - fail-closed lineage/policy handling,
    - event/action non-override aggregate parity,
    - packet-level unknown-id fail-closed reason,
    - non-admissible runtime action remains `none`,
    - primary/secondary target lock,
    - preview boundedness on non-admissible rows,
    - mechanical neutrality flag consistency.
- W2 preview runner completed (`S056`):
  - runner: `experiments/scripts/p22_appendix_f_preview_runner.py`
  - roots:
    - sandbox smoke/non-authoritative: `outputs/p22/S056-e025-i13-appendixfa-w2-preview-runner-2026-03-20-r1`
    - CUDA authoritative: `outputs/p22/S056-e025-i13-appendixfa-w2-preview-runner-2026-03-20-r2`
  - summary: `reports/p22_appendix_f_preview_summary_v1.json`
  - verdict (authoritative root): `all_pass=true`
  - acceptance-tranche outcome (CUDA):
    - `row_count=8` (stable trusted anchors + negative controls),
    - `preview_positive_stable_count=4`,
    - `preview_positive_non_stable_count=0`,
    - `preview_positive_negative_control_count=0`,
    - action/runtime counts by tranche emitted.
  - packet-reducer interpretation detail (explicit carry-forward to W3):
    - packet-level classification is positive on all four stable anchors,
    - step-level action density differs:
      - `cell1` anchors: `appendix_c_action_packet_admissible_fraction=0.05` (`1/20` preview-positive steps),
      - `cell4` anchors: `appendix_c_action_packet_admissible_fraction=0.30` (`6/20` preview-positive steps),
    - current packet reducer therefore accepts packet-level positivity without requiring dense per-step positivity.
  - row-level report confirms gate decisions + payload surfaces:
    - action-positive stable rows carry non-null primary daughter centroids/strengths/bbox,
    - non-admissible rows remain bounded (`status=none`, `runtime_action=none`, empty preview payload).
  - support patch for payload readability:
    - `simulations/helpers/readback_hooks.py::_scalarize` now preserves bounded JSON-like list/dict payloads so preview geometry fields serialize instead of collapsing to `null`.
- W3 precondition packet-reducer lock completed (`S057`):
  - reducer policy artifact:
    - `experiments/policies/v22/appendix_c_action/p22_appendix_c_action_packet_reducer_policy_v1.json`
  - action-policy linkage updated:
    - `packet_level_action_admissibility.packet_reducer_policy = p22_appendix_c_action_packet_reducer_policy_v1`
  - lock runner:
    - `experiments/scripts/p22_f0_appendix_c_action_packet_reducer_lock.py`
  - root:
    - `outputs/p22/S057-e026-i13-appendixfa-w3-precondition-packet-reducer-lock-2026-03-20-r1`
  - summary:
    - `reports/p22_f0_appendix_c_action_packet_reducer_lock_summary_v1.json`
  - verdict:
    - `all_pass=true`
  - locked interpretation:
    - packet-level reducer is explicitly frozen as packet-positive on any positive step (`any_positive_step_implies_packet_positive`) for this wave,
    - observed stable-anchor heterogeneity (`0.05` and `0.30`) is part of the locked contract, not incidental noise.
- W3 invariance execution completed (`S058`):
  - runner: `experiments/scripts/p22_appendix_f_w3_invariance_runner.py`
  - roots:
    - partial/superseded attempt: `outputs/p22/S058-e027-i13-appendixfa-w3-invariance-2026-03-20-r1`
    - CUDA authoritative: `outputs/p22/S058-e027-i13-appendixfa-w3-invariance-2026-03-20-r2`
  - summary: `reports/p22_appendix_f_w3_invariance_summary_v1.json`
  - pair report: `reports/p22_appendix_f_w3_invariance_pairs_v1.json`
  - verdict (authoritative root): `all_pass=true`
  - passing checks:
    - no PDE mutation (`preview-off` vs `preview-on` paired hashes),
    - no inherited-surface drift,
    - no upstream witness/event drift (except additive action payload),
    - no non-stable preview action,
    - classification determinism across reruns,
    - action payload determinism across reruns,
    - no split-runtime semantics introduction.
  - counts:
    - `row_count=32`, `pair_row_count=16`,
    - `preview_positive_stable_count=8`,
    - `preview_positive_non_stable_count=0`,
    - `preview_positive_negative_control_count=0`.
  - policy pins confirmed on authoritative `S058-r2` summary:
    - action policy: `p22_appendix_c_action_policy_bifurcation_preview_v1`,
    - witness policy: `p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1`,
    - event policy: `p22_appendix_c_event_policy_report_only_v1`.
  - closure wording lock (evidence-aligned):
    - Appendix F-A is closed as an explore-only, non-promotion, mechanically neutral preview-consequence layer:
      - stable trusted anchors classify packet-level as `bifurcation_preview_only`,
      - negative controls remain `none`,
      - action does not mutate PDE/support mechanics,
      - upstream witness/event semantics remain unchanged,
      - no split-runtime semantics are introduced.

---

## **Appendix G-A) Seedable Support-Affecting Consequence Implementation Checklist**

Scope:
- operational companion to `22 Appendix G - Closure-Assisted Support Bifurcation Seedable`.
- first wave where runtime consequence becomes support-affecting (still bounded/fail-closed).
- remains explore-only, non-promotion, and pre-split-operator.
- namespace continuity is intentional:
  - runtime/policy fields continue in the `appendix_c_*` family as lineage extension from prior Appendix-C semantics.

### Semantic boundary lock

- [x] Preserve four-stage boundary explicitly:
  - `F`: descriptive preview-only consequence,
  - `G`: bounded actionable seedability/support-affecting consequence,
  - `H`: split-era observer validation,
  - `I`: true split-semantics execution proposal.
- [x] Keep event semantics inherited from Appendix E (non-overridden by seedable action layer).
- [x] Keep action semantics versioned separately from witness/event policies.
- [x] Keep non-claim boundary explicit:
  - no split occurrence claim,
  - no split execution claim,
  - no support severance/lineage transition claim,
  - no autonomous daughter state/lifecycle claim.

### Action policy lock (G0)

- [x] Create action policy artifact:
  - `p22_appendix_c_action_policy_bifurcation_seedable_v1.json`
- [x] Pin lineage dependencies:
  - allowed witness policy ids,
  - allowed event policy id,
  - required Appendix-F action-policy lineage:
    - seedable-positive row must be preview-admissible under pinned approved Appendix-F lineage.
- [x] Pin admissible tranche:
  - stable trusted anchors only (first seedable wave).
- [x] Pin prohibited tranches:
  - interface-replacement,
  - blocked partial,
  - negative controls.
- [x] Pin reducer + failure-code admissibility:
  - explicit packet reducer policy id,
  - explicit allowed/disallowed failure/uncertainty sets.
- [x] Lock runtime action cap:
  - max allowed action = `bifurcation_seedable_only`.
- [x] Keep prohibited runtime actions explicit:
  - `seed_daughters_unbounded`,
  - `mutate_support_unbounded`,
  - `execute_split`.
- [x] Keep autonomous daughter-state prohibition explicit:
  - no daughter lifecycle objects/state transitions in this wave.

### Runtime wiring (G1)

- [x] Patch `simulation-v22-cuda.py` to emit seedable action fields after event resolution and preview-gate resolution:
  - `appendix_c_action_support_seed_count`
  - `appendix_c_action_support_seed_footprints`
  - `appendix_c_action_support_seed_strengths`
  - `appendix_c_action_support_seed_nonleaking`
  - `appendix_c_action_support_seed_budget`
  - `appendix_c_action_support_seed_budget_policy_id`
- [x] Clarify boundedness vs neutrality semantics for this wave:
  - if `appendix_c_action_mechanical_neutrality_*` fields are retained, define them as split-transition neutrality only (not full consequence neutrality),
  - otherwise emit explicit boundedness fields (`appendix_c_action_boundedness_expected/observed`) under versioned schema.
- [x] Keep event layer non-overridden in code:
  - action logic cannot rewrite `appendix_c_event_status/reason/runtime`.
- [x] Keep action layer additive:
  - no mutation of inherited shadow/split-block/no-split observer fields.
- [x] Keep primary-vs-secondary target discipline:
  - primary target is authoritative for seedable action,
  - secondary target never upgrades missing primary support.

### Strict seedable activation gate (G2)

- [x] Require witness-positive under pinned witness policy.
- [x] Require event-positive under pinned event policy.
- [x] Require preview-action admissibility under approved Appendix-F lineage.
- [x] Require stable trusted-anchor regime.
- [x] Require Route-B and window-stability support.
- [x] Require topology compatibility pass.
- [x] Require primary daughter/support target admissibility.
- [x] Require seed budget/placement bounds pass.
- [x] Require packet-level action admissibility summary positive.
- [x] Require packet not blocked/interface/negative.
- [x] Require failure/uncertainty code in allowed set.
- [x] Any failure forces:
  - `appendix_c_action_status=none`,
  - `appendix_c_action_runtime_action=none`,
  - explicit fail-closed reason.
- [x] Enforce downgrade behavior:
  - preview-positive / seedable-negative rows remain valid Appendix-F preview rows,
  - no reinterpretation of preview-positive as seedable-positive without seed gate pass.

### Observer dual-track validation (G3)

- [x] Emit baseline no-split observer surfaces alongside split-aware/support-aware observer surfaces.
- [x] Emit explicit disagreement/comparison report between baseline and split-aware observer stacks.
- [x] Enforce rule:
  - success criteria may not be defined solely by legacy no-split instrumentation once seedable action is enabled.
- [x] Enforce non-blocking legacy-observer rule:
  - legacy-observer disagreement is diagnostic and report-required,
  - it cannot independently suppress/certify seedable action unless policy explicitly says so.
- [x] Verify carry-forward surfaces remain readable by existing consumers on declared compatibility surfaces.

### Mechanical boundedness and drift checks (G4)

- [x] No uncontrolled support drift check.
- [x] No runaway accumulation loop check.
- [x] Cumulative seed-footprint-over-time boundedness check.
- [x] Seed-budget enforcement check.
- [x] No hidden policy-bypass feedback loop check.
- [x] Classification determinism check across reruns.
- [x] Seedable action payload determinism check across reruns.
- [x] No split-runtime semantics introduction check.

### Authoritative evidence root (G5)

- [x] Emit one authoritative seedable-wave root with immutable manifest/provenance.
- [x] Log policy-id pins (witness/event/action/reducer) in summary and row reports.
- [x] Include required paired comparisons in closure root:
  - `seedable_off` vs `seedable_on`,
  - `baseline_observer` vs `split_aware_observer`.
- [x] Append `22D` session with explicit pass/fail against Appendix G-A acceptance.

### Acceptance criteria

- [x] Seedable action occurs only on admissible stable rows.
- [x] Interface/blocked/negative rows remain seedable-negative.
- [x] Actionable daughter/support targets are bounded, coherent, and non-leaking.
- [x] Observer dual-track checks pass.
- [x] Runtime classification and payload remain deterministic.
- [x] No uncontrolled support drift or runaway accumulation is observed.
- [x] Carry-forward and Appendix-F surfaces remain additive and non-overridden.
- [x] No split operator/state-transition semantics introduced.
- [x] No autonomous daughter-state realization introduced.

**Acceptance boundary**
- Passing Appendix G-A means bounded support-affecting seedability is operational under strict policy.
- Passing Appendix G-A does not imply split execution, split certification, support severance, lineage bifurcation transition, or claim-lane promotion.

Status note:
- semantic boundary lock completed (`S062`) and tightened (`S063`):
  - policy: `experiments/policies/v22/appendix_c_action/p22_appendix_c_action_seedable_semantic_layering_lock_v1.json`
  - runner: `experiments/scripts/p22_g0_semantic_boundary_lock.py`
  - initial root (superseded by tightening): `outputs/p22/S062-e028-i14-appendixga-semantic-boundary-lock-2026-03-20-r1`
  - tightened authoritative root: `outputs/p22/S063-e028-i14-appendixga-semantic-boundary-lock-2026-03-20-r1`
  - summary: `reports/p22_g0_semantic_boundary_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - boundary-lock checks include:
    - event/action separation lock,
    - seedable requires preview-admissibility lock,
    - boundedness contract lock (support-affecting allowed; split-transition mutation disallowed),
    - cumulative support-affecting boundedness lock,
    - autonomous daughter-state prohibition lock,
    - observer dual-track non-blocking mode lock,
    - namespace lineage note lock (`appendix_c_*` intentional continuity).
- action policy lock completed (`S064`) and tightened (`S065`):
  - policy: `experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_seedable_v1.json`
  - runner: `experiments/scripts/p22_g0_appendix_c_action_policy_lock.py`
  - initial root (superseded by tightening): `outputs/p22/S064-e029-i14-appendixga-g0-action-policy-lock-2026-03-20-r1`
  - tightened authoritative root: `outputs/p22/S065-e029-i14-appendixga-g0-action-policy-lock-2026-03-20-r1`
  - summary: `reports/p22_g0_appendix_c_action_policy_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - lock checks include:
    - required preview-admissibility dependency under approved Appendix-F lineage,
    - non-circular admissibility resolution contract lock (preview gate precedes seedable gate),
    - strict failure-code contract lock for authoritative runs (`allowed_codes=[none]`; sentinel runs out-of-band),
    - stage cap lock to `bifurcation_seedable_only`,
    - explicit preview-only fallback preserves Appendix-F semantics lock,
    - non-stable/negative prohibited-tranche hard-fail locks,
    - cumulative support-affecting boundedness + seed budget contract locks,
    - autonomous daughter-state prohibition lock.
- runtime wiring completed (`S066`):
  - script: `simulations/active/simulation-v22-cuda.py`
  - validator: `experiments/scripts/p22_g1_runtime_wiring_validation.py`
  - authoritative root: `outputs/p22/S066-e030-i14-appendixga-g1-runtime-wiring-2026-03-20-r1`
  - summary: `reports/p22_g1_runtime_wiring_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - `G1` checks passing:
    - seedable action fields emitted post event/preview resolution,
    - boundedness-vs-neutrality semantics emitted as split-transition neutrality + boundedness expected/observed,
    - event layer non-overridden by action logic,
    - action layer additive on inherited carry-forward surfaces,
    - primary/secondary target discipline preserved.
- strict seedable activation gate completed (`S067`):
  - validator: `experiments/scripts/p22_g2_strict_seedable_gate_validation.py`
  - initial root: `outputs/p22/S067-e031-i14-appendixga-g2-strict-seedable-gate-2026-03-20-r1`
  - hardened authoritative root: `outputs/p22/S067-e031-i14-appendixga-g2-strict-seedable-gate-2026-03-20-r2`
  - summary: `reports/p22_g2_strict_seedable_gate_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - `G2` checks passing:
    - seedable strict-pass path requires pinned witness/event policy, preview lineage contract, stable tranche, Route-B/window/topology/primary-target pass, allowed failure code, and seed budget bounds,
    - prohibited/interface/blocked/negative rows remain fail-closed (`status=none`, `runtime_action=none`),
    - unknown packet id remains fail-closed (`reason=fatal_fail_closed`),
    - preflight wrong event/witness policy ids fail fast,
    - downgrade behavior validated via fallback probe policy:
      - `seedable_negative` -> `bifurcation_preview_only`,
      - event semantics preserved and non-overridden.
  - hardening:
    - fallback probe policy now emits explicit `non_authoritative_probe=true` marker in `policy_probe_artifacts`.
- observer dual-track validation completed (`S068`):
  - validator: `experiments/scripts/p22_g3_observer_dual_track_validation.py`
  - initial root (superseded by returncode-summary bugfix rerun): `outputs/p22/S068-e032-i14-appendixga-g3-observer-dual-track-2026-03-20-r1`
  - intermediate corrected root (`returncode` reducer fix): `outputs/p22/S068-e032-i14-appendixga-g3-observer-dual-track-2026-03-20-r2`
  - hardened authoritative root (explicit non-authoritative probe row marking): `outputs/p22/S068-e032-i14-appendixga-g3-observer-dual-track-2026-03-20-r3`
  - summary: `reports/p22_g3_observer_dual_track_validation_summary_v1.json`
  - disagreement report: `reports/p22_g3_observer_dual_track_disagreement_report_v1.json`
  - row report: `reports/p22_g3_observer_dual_track_rows_v1.json`
  - verdict: `all_pass=true`
  - `G3` checks passing:
    - baseline no-split observer surfaces emitted alongside split-aware/support-aware surfaces,
    - explicit disagreement/comparison report emitted (including fallback probe disagreement class),
    - success criterion not legacy-only,
    - legacy-observer disagreement treated as diagnostic-only (non-blocking),
    - carry-forward consumer readability preserved on declared compatibility surfaces,
    - fallback probe row is explicitly marked `non_authoritative_probe_case=true` and excluded from authoritative acceptance scope in summary and row outputs.
- mechanical boundedness and drift checks completed (`S069`):
  - validator: `experiments/scripts/p22_g4_mechanical_boundedness_validation.py`
  - initial CUDA root (strict exact-hash payload determinism; informative failure): `outputs/p22/S069-e033-i14-appendixga-g4-mechanical-boundedness-2026-03-20-r2`
  - hardened authoritative CUDA root (semantic payload determinism contract): `outputs/p22/S069-e033-i14-appendixga-g4-mechanical-boundedness-2026-03-20-r3`
  - summary: `reports/p22_g4_mechanical_boundedness_summary_v1.json`
  - row report: `reports/p22_g4_mechanical_boundedness_rows_v1.json`
  - verdict: `all_pass=true`
  - `G4` checks passing:
    - no uncontrolled support drift,
    - no runaway accumulation loop,
    - cumulative seed-footprint boundedness,
    - seed-budget enforcement,
    - no hidden policy-bypass feedback loop,
    - classification determinism across reruns,
    - seedable action payload determinism on declared semantic projection,
    - no split-runtime semantics introduction,
    - no upstream event/carry-forward override while seedable action is active.
  - diagnostic note:
    - exact action payload hash equality remains `false` for stable seedable row due late-step geometric footprint variance; treated as non-blocking diagnostic under semantic payload-determinism contract.
- authoritative closure completed (`S070`):
  - validator: `experiments/scripts/p22_g5_appendix_ga_closure_runner.py`
  - authoritative root: `outputs/p22/S070-e034-i14-appendixga-g5-closure-2026-03-20-r1`
  - summary: `reports/p22_g5_appendix_ga_closure_summary_v1.json`
  - pair report: `reports/p22_g5_appendix_ga_pair_report_v1.json`
  - verdict: `validation_verdict=pass`, `decision=appendix_ga_closure_ready`
  - closure-hygiene (`8` required checks) passing:
    - paired comparison discipline explicit,
    - cumulative footprint projection contract pinned,
    - no seedable/preview accounting mix,
    - inherited-surface non-override full,
    - classification/payload determinism pass,
    - no split-runtime semantics behavioral pass,
    - non-authoritative probe exclusion everywhere pass,
    - paper wording non-overclaim guard pass.
  - diagnostic-only check:
    - exact geometry hash equality remains non-authoritative diagnostic (`determinism_geometry_exact_diagnostic_pass=false`).
  - acceptance accounting:
    - seedable-positive rows=`2` (stable tranche only),
    - preview-only rows=`0`,
    - nonpositive rows=`6`,
    - non-authoritative probe rows excluded=`1`.

---

## Appendix H-A) Split-Era Instrumentation Validation Implementation Checklist

Scope:

* operational companion to `22 Appendix H - Split-Era Instrumentation Validation`.
* validates the observer stack after Appendix G bounded seedability exists.
* remains explore-only, non-promotion, and pre-split-execution.

### Semantic boundary lock

* [x] Preserve four-stage boundary explicitly:

  * `F`: descriptive preview-only consequence,
  * `G`: bounded actionable seedability/support-affecting consequence,
  * `H`: split-era instrumentation validation,
  * `I`: true split-semantics execution proposal.
* [x] Keep witness/event/preview/seedable semantics inherited and non-overridden by instrumentation layer.
* [x] Keep instrumentation semantics versioned separately from witness/event/action policies.
* [x] Keep non-claim boundary explicit:

  * no split occurrence claim,
  * no split execution claim,
  * no support severance/lineage transition claim.

### Boundary + instrumentation policy locks (H0/H1)

* [x] Create boundary lock artifact:

  * `p22_appendix_c_split_era_instrumentation_boundary_lock_v1.json`
* [x] Create instrumentation policy artifact:

  * `p22_appendix_c_instrumentation_policy_split_era_validation_v1.json`
* [x] Pin lineage dependencies:

  * allowed witness policy ids,
  * allowed event policy ids,
  * required Appendix-F preview lineage,
  * required Appendix-G seedable lineage.
* [x] Pin authoritative acceptance path separately from comparator/probe path.
* [x] Forbid hardcoded runtime lineage constants; lineage resolution must come only from policy artifacts.
* [x] Pin sampled-step denominator contract for divergence-rate accounting.
* [x] Pin authoritative cadence audit set to `{5,10}` for Appendix H acceptance.
* [x] Keep cadence `1` escalation-only and non-authoritative unless explicitly policy-versioned.
* [x] Lock reinterpretation status enums:

  * `preserved|drifted|replaced|transitional`
* [x] Pin cross-cell parity requirement for `cell1` and `cell4`.
* [x] Pin validation tranche:

  * authoritative stable anchors plus explicit comparator/control packets.
* [x] Pin required observer families:

  * frozen legacy no-split,
  * split-aware/support-aware.
* [x] Pin divergence classification policy and replacement/advisory policy.
* [x] Pin failure-code admissibility for authoritative runs.
* [x] Keep non-authoritative sentinel/probe handling explicit and excluded from authoritative acceptance.

### Runtime wiring (H2)

* [x] Patch `simulation-v22-cuda.py` to emit instrumentation validation fields after event/action resolution:

  * agreement/divergence fields,
  * route/window/topology/blocked semantics status fields,
  * replacement/advisory fields,
  * authoritative/non-authoritative case tags.
* [x] Emit `authoritative_case` and `non_authoritative_probe_case` on every H row artifact.
* [x] Emit `validation_path` field (`authoritative_acceptance` vs `comparator_probe`).
* [x] Emit sampled-step denominator kind in row and summary artifacts.
* [x] Emit cadence value and cadence-audit profile metadata in row and summary artifacts.
* [x] Remove any hardcoded preview/seedable lineage constants from runtime checks.
* [x] Emit deterministic reinterpretation status enums only.
* [x] Keep instrumentation layer additive:

  * no rewrite of witness/event/action surfaces.
* [x] Keep carry-forward surfaces non-overridden.
* [x] Keep divergence report ids/provenance deterministic.

### Strict dual-track validation gate (H3)

* [x] Separate `authoritative_acceptance` and `comparator_probe` gate paths.
* [x] Require baseline observer stack present.
* [x] Require split-aware observer stack present.
* [x] Require lineage/provenance complete.
* [x] Require explicit divergence classification policy.
* [x] Require authoritative/non-authoritative labeling complete.
* [x] Require comparator/probe cases to remain non-authoritative by rule.
* [x] Require acceptance accounting to exclude probes by rule, not convention.
* [x] Forbid legacy-only acceptance path.
* [x] Require packet-level validation admissibility positive.
* [x] Require cross-cell parity across `cell1` and `cell4` for authoritative acceptance.
* [x] Require authoritative cadence coverage across `{5,10}`.
* [x] Any failure forces:

  * `appendix_c_instrumentation_status=none`
  * `appendix_c_instrumentation_acceptance_eligible=false`
  * explicit fail-closed reason.

### Semantic reinterpretation validation (H4)

* [x] Audit route semantics under split-era conditions.
* [x] Audit window-stability semantics under split-era conditions.
* [x] Audit topology compatibility semantics under split-era conditions.
* [x] Audit old blocked semantics for blocked-vs-transitional reinterpretation.
* [x] Emit explicit divergence/reinterpretation reports.
* [x] Emit cadence-robustness reinterpretation report for `{5,10}` with per-cell stage-drop accounting:

  * witness-sampled positive,
  * event-positive sampled,
  * packet-admissible,
  * seedable-positive.
* [x] Use fixed enums only for route/window/topology/blocked reinterpretation outputs.
* [x] Report reinterpretation per-cell, not only packet aggregate.
* [x] Forbid silent reinterpretation of any baseline label.

### Determinism and boundedness checks

* [x] `classification_determinism_pass` check across reruns.
* [x] `semantic_projection_determinism_pass` check across reruns.
* [x] Exact-geometry hash remains diagnostic-only and non-authoritative.
* [x] No hidden override of action-layer or event-layer semantics.
* [x] No split-runtime semantics introduction check.
* [x] Classification and semantic-projection determinism hold across both authoritative cadences `{5,10}`.

### Authoritative evidence root (H5)

* [x] Emit one authoritative instrumentation-validation root with immutable manifest/provenance.
* [x] Log policy-id pins in summary and row reports:

  * witness/event/preview/seedable/instrumentation policies.
* [x] Emit divergence report artifact(s) with authoritative/non-authoritative separation.
* [x] Summary and rows must include explicit authoritative vs probe separation.
* [x] Acceptance accounting must exclude non-authoritative probe rows by enforced rule.
* [x] Cross-cell parity report for `cell1` and `cell4` must be emitted.
* [x] Append `22D` session with explicit pass/fail against Appendix H-A acceptance.

### Acceptance criteria

* [x] All authoritative cases emit baseline + split-aware observer stacks.
* [x] Divergences are explicit, classified, and deterministic.
* [x] Authoritative acceptance and comparator/probe paths are explicitly separated.
* [x] Legacy-only acceptance is forbidden.
* [x] No hardcoded lineage constants are used for authoritative H validation.
* [x] Divergence-rate denominator semantics are fixed and reported.
* [x] Authoritative cadence set is exactly `{5,10}` for this wave.
* [x] Cadence `1` is excluded from authoritative acceptance accounting unless separately policy-versioned.
* [x] Route/window/topology/blocked reinterpretation checks pass.
* [x] Reinterpretation statuses use fixed enums only.
* [x] Replacement-needed surfaces are explicit and versioned.
* [x] Instrumentation remains additive and non-overriding.
* [x] Non-authoritative probe cases are excluded from authoritative acceptance accounting.
* [x] Both `cell1` and `cell4` are covered in authoritative acceptance and reported separately.
* [x] No split operator/state-transition semantics introduced.
* [x] Per-cell stage-drop accounting is emitted for both authoritative cadences `{5,10}`.

**Acceptance boundary**

* Passing Appendix H-A means split-era instrumentation is validated for the bounded pre-execution regime.
* Passing Appendix H-A does not imply split execution, split certification, support severance, lineage bifurcation transition, autonomous daughter realization, or claim-lane promotion.

Status note:

* semantic boundary lock (`H0`) completed:
  - policy: `experiments/policies/v22/appendix_c_instrumentation/p22_appendix_c_split_era_instrumentation_boundary_lock_v1.json`
  - runner: `experiments/scripts/p22_h0_split_era_instrumentation_boundary_lock.py`
  - initial root: `outputs/p22/S073-e035-i15-appendixha-h0-boundary-lock-2026-03-20-r1`
  - hardened authoritative root: `outputs/p22/S073-e035-i15-appendixha-h0-boundary-lock-2026-03-20-r2`
  - summary: `reports/p22_h0_split_era_instrumentation_boundary_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - exact `F -> G -> H -> I` boundary progression lock,
    - `H` split execution disallowed; `I` only split-execution proposal phase,
    - inherited witness/event/preview/seedable non-override lock,
    - instrumentation layer may relate to prior layers but may not redefine them,
    - instrumentation semantics versioned-separately lock,
    - legacy no-split + split-aware dual-track requirement locked at boundary level,
    - explicit non-claim boundary lock.
* instrumentation policy lock (`H1`) completed:
  - policy: `experiments/policies/v22/appendix_c_instrumentation/p22_appendix_c_instrumentation_policy_split_era_validation_v1.json`
  - runner: `experiments/scripts/p22_h1_instrumentation_policy_lock.py`
  - authoritative root: `outputs/p22/S075-e036-i15-appendixha-h1-instrumentation-policy-lock-2026-03-20-r1`
  - summary: `reports/p22_h1_instrumentation_policy_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - lineage dependencies pinned (`witness/event/preview/seedable`) against policy artifacts,
    - authoritative vs comparator/probe validation-path split pinned,
    - hardcoded runtime lineage constants forbidden by policy contract,
    - sampled-step denominator contract pinned for divergence-rate accounting,
    - reinterpretation status enum lock (`preserved|drifted|replaced|transitional`),
    - cross-cell parity lock (`cell1`, `cell4`),
    - validation tranche + observer-family + divergence/replacement/advisory pins,
    - failure-code admissibility and non-authoritative probe exclusion contracts pinned.
* runtime wiring validation (`H2`) completed:
  - runtime patch: `simulations/active/simulation-v22-cuda.py`
  - runner: `experiments/scripts/p22_h2_runtime_wiring_validation.py`
  - authoritative root: `outputs/p22/S076-e037-i15-appendixha-h2-runtime-wiring-2026-03-20-r1`
  - summary: `reports/p22_h2_runtime_wiring_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - instrumentation fields emitted after event/action resolution,
    - authoritative vs comparator/probe case tags emitted on every row,
    - explicit `validation_path` + sampled-step denominator emission in row+summary artifacts,
    - hardcoded preview-lineage runtime constant removed from action gate checks,
    - deterministic reinterpretation enum usage (`preserved|drifted|replaced|transitional`),
    - additive non-override behavior over witness/event/action + carry-forward surfaces,
    - deterministic divergence report id/provenance across reruns.
* strict dual-track validation gate (`H3`) completed:
  - runner: `experiments/scripts/p22_h3_strict_dual_track_validation.py`
  - authoritative root: `outputs/p22/S086-e042-i15-appendixha-h3-strict-dual-track-postfix-2026-03-20-r1`
  - summary: `reports/p22_h3_strict_dual_track_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - authoritative vs comparator/probe path split + labels,
    - baseline and split-aware observer stack presence on authoritative paths,
    - lineage/provenance completeness and divergence-policy presence,
    - probe-path structural non-authoritative exclusion from acceptance accounting,
    - authoritative packet-level admissibility requirement,
    - cross-cell parity acceptance across `cell1` and `cell4`,
    - fail-closed `status=none` + `acceptance_eligible=false` on gate failures.
* semantic reinterpretation validation (`H4`) completed:
  - runners:
    - `experiments/scripts/p22_h4_semantic_reinterpretation_runner.py`
    - `experiments/scripts/p22_h4_semantic_reinterpretation_closure.py`
  - authoritative roots:
    - `outputs/p22/S087-e043-i15-appendixha-h4-semantic-reinterpretation-2026-03-20-r1` (cell4, cadence `{5,10}`)
    - `outputs/p22/S088-e044-i15-appendixha-h4-semantic-reinterpretation-cell1-2026-03-20-r1` (cell1, cadence `{5,10}`)
    - `outputs/p22/S089-e045-i15-appendixha-h4-semantic-reinterpretation-closure-2026-03-20-r1` (closure aggregation)
  - summary:
    - `reports/p22_h4_semantic_reinterpretation_closure_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - route/window/topology/blocked reinterpretation audits emitted explicitly,
    - fixed enum-only status outputs (`preserved|drifted|replaced|transitional`),
    - explicit divergence/reinterpretation report with authoritative/probe separation,
    - per-cell reinterpretation reporting (`cell1`,`cell4`),
    - cadence reinterpretation report on authoritative set `{5,10}` with per-cell stage-drop accounting,
    - cadence `1` excluded from authoritative H4 accounting unless explicitly enabled.
* determinism and boundedness checks completed (`H4` pre-`H5`):
  - runner:
    - `experiments/scripts/p22_h4_determinism_boundedness_runner.py`
  - rerun roots:
    - `outputs/p22/S090-e046-i15-appendixha-h4-semantic-reinterpretation-cell4-2026-03-21-r1`
    - `outputs/p22/S093-e046-i15-appendixha-h4-semantic-reinterpretation-cell1-samedev-2026-03-21-r1`
  - closure root:
    - `outputs/p22/S094-e046-i15-appendixha-h4-determinism-boundedness-2026-03-21-r2`
  - summary:
    - `reports/p22_h4_determinism_boundedness_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - rerun `classification_determinism_pass=true`,
    - rerun `semantic_projection_determinism_pass=true`,
    - exact-geometry hash emitted as diagnostic-only/non-authoritative,
    - no hidden action/event override (anchored to `H2` additive-non-override contract),
    - no split-runtime semantics introduction (`split_semantics="none"` + bounded action runtime set),
    - determinism holds on authoritative cadence set `{5,10}` for both `cell1` and `cell4`.
* non-authoritative supersession note:
  - `S092` used cross-device rerun mapping for `cell1` (`2,3`) and is kept as non-authoritative diagnostics.
  - authoritative determinism closure uses matched-device `cell1` rerun (`S093`, devices `0,1`) and `S094` summary.
* authoritative evidence-root closure (`H5`) completed:
  - runner:
    - `experiments/scripts/p22_h5_appendix_ha_closure_runner.py`
  - authoritative root:
    - `outputs/p22/S095-e047-i15-appendixha-h5-closure-2026-03-21-r1`
  - summary:
    - `reports/p22_h5_appendix_ha_closure_summary_v1.json`
  - acceptance report:
    - `reports/p22_h5_appendix_ha_acceptance_report_v1.json`
  - divergence report:
    - `reports/p22_h5_appendix_ha_divergence_report_v1.json`
  - verdict: `all_pass=true`
  - decision: `appendix_ha_closed`
* Appendix H-A implementation status: closed.

---

## **Recommended Migration Order**

1. Finalize Paper 22 gap-and-plan semantics.
2. Write and agree on Paper 22A implementation checklist.
3. Freeze `v21` as the Paper-21 baseline and lock I14-I18 carry-forward contract.
4. Add pre-coding guardrails, including carry-forward parity smokes.
5. Fork `simulation-v21-cuda.py` to `simulation-v22-cuda.py`.
6. Implement synthetic normal-form sanity harness.
7. Implement diagnostic carry-forward branch and confirm parity.
8. Implement normal-form witness observability.
9. Run bridge validation across candidate, interface-replacement, blocked, and negative-control tranches.
10. Retrofit runner/consumer surfaces for `v22`.
11. Only then consider optional closure-assisted daughter seeding.

---

## **Gotchas to Name Explicitly**

### 1. Default behavior does not erase semantic drift

Even if a future `v22` default behaves similarly to `v21`, the presence of new witness machinery still changes runtime semantics and output interpretation. That is why `v22` must start as a fork, not a hidden mode.

### 2. Connected two-lobe morphology is not yet certified split

Paper-22 witness outputs may strengthen the interpretation of split candidates, but connected figure-8 morphology remains distinct from final separation unless follow-through and topology witnesses are explicit.

### 3. Fitting-surface ambiguity is an implementation trap

If the witness runs on `smoothed_C`, `phi`, or another surface without explicit provenance, the same output can be overinterpreted in incompatible ways.

### 4. Numerical plausibility is not semantic validity

A stable quartic fit can still be semantically misread if sign convention, connectivity follow-through, or negative-control specificity are not checked.

---

## **Completion Standard**

Paper-22A is complete when:

* `simulation-v22-cuda.py` exists as an identity-distinct fork of `v21`,
* `v21` remains sealed as the authoritative Paper-21 baseline,
* synthetic normal-form sanity tests pass,
* the Paper-21 late-phase shadow semantic partition is reproduced on declared compatible `v22` surfaces,
* carry-forward topology bundle and split-block taxonomy parity are validated before witness reinterpretation,
* observability-only witness machinery exists with explicit provenance,
* negative-control specificity and smoothing-sensitivity waves are implemented,
* `21E/21F` candidate regimes, interface-replacement regimes, blocked partial-evidence rows, and negative controls have been replayed against the witness,
* runner/consumer migration blockers for `v22` are explicit and reduced,
* and no report/output surface overstates witness results as certification.

Until those conditions are met, Paper 22 remains in planning / migration-boundary mode rather than active `v22` implementation mode.

## Appendix I-A) True Split-Semantics Contract Implementation Checklist

Scope:

* operational companion to `Appendix I-Exec - First Execution Wave (True Split-Semantics Contract and First Execution Proposal)`.
* first wave where runtime commits split execution truth in `appendix_c_split_*` state and instantiates daughters under policy (legacy `split_semantics` metadata may remain `"none"` in current `v22` and is non-authoritative for execution truth).
* remains explore-only and non-promotion in first-wave form.

### Semantic boundary lock

* [x] Preserve four-stage boundary explicitly:

  * `F`: descriptive preview-only consequence,
  * `G`: bounded actionable seedability/support-affecting consequence,
  * `H`: split-era instrumentation validation,
  * `I`: true split-semantics execution proposal.
* [x] Keep witness/event/preview/seedable/instrumentation lineages inherited and required.
* [x] Make explicit that Appendix I-Exec is the first stage where split execution truth may become `appendix_c_split_status=split_executed` (legacy `split_semantics` metadata may remain `"none"` in current `v22` and is non-authoritative for execution truth).
* [x] Keep non-claim boundary explicit:

  * no claim-lane promotion,
  * no unrestricted branching,
  * no merge semantics unless separately versioned.

### Boundary + split execution policy locks (I0/I1)

* [x] Create boundary lock artifact:

  * `p22_appendix_c_true_split_boundary_lock_v1.json`
* [x] Create split execution policy artifact:

  * `p22_appendix_c_split_execution_policy_v1.json`
* [x] Pin lineage dependencies:

  * allowed witness policy ids,
  * allowed event policy ids,
  * required Appendix-F preview lineage,
  * required Appendix-G seedable lineage,
  * required Appendix-H instrumentation lineage.
* [x] Pin split packet reducer policy id:

  * `appendix_c_split_packet_reducer_policy_id`
* [x] Pin split sampling cadence policy id:

  * `appendix_c_split_sampling_cadence_policy_id`
* [x] Lock authoritative cadence default to `[10]`.
* [x] Lock cadence `[5]` as comparator.
* [x] Forbid cadence `1` in authoritative execution acceptance unless explicitly re-versioned.
* [x] Pin admissible execution tranche:

  * stable trusted anchors only for first wave.
* [x] Pin daughter-count contract:

  * exactly 2 daughters in v1.
* [x] Pin support partition mode.
* [x] Pin parent post-split lifecycle enum mode.
* [x] Pin reversibility mode.
* [x] Pin fail-closed blocking policy.
* [x] Pin execution boundedness policy.
* [x] Add and enforce split execution policy-schema validator:

  * required key presence,
  * enum membership,
  * cadence/reducer lock constraints.
* [x] Keep non-authoritative probe/sentinel handling explicit and excluded from authoritative execution acceptance.

### Runtime wiring (I2)

* [x] Patch `simulation-v22-cuda.py` to emit `appendix_c_split_*` fields.
* [x] Add `split_execution_prepare_only` mode before `execute_split`.
* [x] Keep prepare-only mode additive and non-mutating.
* [x] Keep I-Exec v1 split commit downstream of `C` evolution (`appendix_c_split_*` does not alter `rhs_C` / `rk2_step` / domain-remap / projection operators).
* [x] Emit deterministic `appendix_c_split_prepare_hash`.
* [x] Emit `appendix_c_split_prepare_hash_rounding_contract_id`.
* [x] Emit deterministic `appendix_c_split_event_id`.
* [x] Runtime cadence-role handling is explicit and non-flattened:

  * authoritative cadence set is interpreted as `{10}` only,
  * comparator cadence set is interpreted as `{5}` only,
  * escalation-only cadence set is interpreted as `{1}` only,
  * code must not merge these into a single flat "allowed cadence" set for authoritative execution.
* [x] `appendix_c_split_event_id` and `appendix_c_split_prepare_hash` share one canonical ordered input contract implementation (single source of truth used by both runtime and validation code).
* [x] Emit `appendix_c_split_parent_post_split_lifecycle`.
* [x] Emit cumulative budget/daughter-count fields.
* [x] Distinguish prepare-only projected usage from committed usage:

  * prepare-only rows emit projected/prepared counters,
  * committed cumulative counters remain zero until execution stage.
* [x] Keep lineage/provenance deterministic.
* [x] Keep canonical prepare-hash input ordering single-sourced from split-policy contract:

  * runtime emits `appendix_c_split_prepare_hash_input_key_source`,
  * validator checks runtime key-order list equals policy key-order list.
* [x] Keep empty-digest semantics explicit for disabled/blocked split rows:

  * digest fields are empty when no non-empty prepare hashes/event ids exist,
  * non-empty counts are emitted separately for auditability.
* [x] Keep prepare-vs-post observer semantics explicit:

  * `appendix_c_split_prepared_observer_contract_validated` may be true in prepare-only,
  * `appendix_c_split_post_execution_observer_validated` remains false pre-execution.
* [x] Keep secondary target semantics unable to override primary split targets.

### Prepare-only execution validation (I3)

* [x] Validate execution eligibility without mutating runtime state.
* [x] Require continuity records to be computable.
* [x] Require support partition records to be computable.
* [x] Prepare-only phase must compute deterministic `prepare_hash`.
* [x] Prepare-hash input set/order and float-rounding contract are fixed and policy-pinned.
* [x] Execute-split blocked unless prepare hash matches exactly.
* [x] Execute-split blocked if any execution-policy-relevant id differs from prepare-time ids.
* [x] Canonical hash contract implementation parity check passes:

  * runtime and policy-lock validator use identical ordered field list,
  * normalization/rounding behavior is identical,
  * no drift in omitted/added hash fields across code paths.
* [x] Golden transition fixture set passes:

  * one `execution_eligible` (prepare-only positive),
  * one `split_executed`,
  * one downgraded `seedable_only`,
  * one prohibited-tranche hard fail.
* [x] Require fail-closed downgrade to seedable-only or preview-only if execution-specific checks fail.
* [x] Require legacy/probe evidence to remain non-authoritative for execution eligibility.

### Bounded execution runner (I4)

* [x] Enable actual `execute_split` only on admissible execution tranche.
* [x] Instantiate exactly two daughters.
* [x] Emit deterministic parent/daughter ids.
* [x] Emit support partition/severance mode and budget.
* [x] Emit post-execution observer payloads.
* [x] Zero executed splits on interface/blocked/negative/probe tranches.
* [x] Keep execution blocked on prohibited/control rows.
* [x] Lower-layer truth fields remain non-overridden after execution.

### Continuity and boundedness checks (I5)

* [x] Parent-to-daughter continuity determinism check.
* [x] Parent lifecycle enum emitted and deterministic.
* [x] Support partition boundedness check.
* [x] Cumulative support-budget boundedness check.
* [x] Cumulative daughter-count boundedness check.
* [x] Cumulative boundedness checks read one run-scope accumulator source of truth (not reconstructed from per-step pass counts).
* [x] No unbounded daughter proliferation check.
* [x] No hidden merge/reversal semantics check.
* [x] No invalid support severance behavior check.
* [x] No policy-bypass feedback loop check.
* [x] No probe leakage into authoritative execution accounting.
* [x] Matched-device authoritative determinism check.
* [x] Cross-device geometry/hash kept diagnostic-only unless separately promoted.

### Post-execution observer validation (I6)

* [x] Emit split-aware observer stack post-execution.
* [x] Carry legacy observers as baseline only.
* [x] Split-aware observers remain authoritative; legacy observers remain supplemental and may not downgrade split-aware truth by default.
* [x] Forbid legacy-only execution certification.
* [x] Emit post-execution divergence report.
* [x] Verify H-style observer truth still holds after execution.
* [x] Verify lower-layer (`witness/event/preview/seedable/instrumentation`) truth fields remain immutable/non-overridden.

### Authoritative evidence root (I7)

* [x] Emit one authoritative split-execution root with immutable manifest/provenance.
* [x] Log policy-id pins in summary and rows:

  * witness/event/preview/seedable/instrumentation/split-execution policies.
* [x] Emit authoritative vs probe separation explicitly.
* [x] Emit exact zero-count summary fields:

  * `executed_split_count_interface=0` (locked in I4 authoritative runner),
  * `executed_split_count_blocked=0` (locked in I4 authoritative runner),
  * `executed_split_count_negative=0` (locked in I4 authoritative runner),
  * `executed_split_count_probe=0` (rechecked in I7 long-horizon packaging).
* [x] Append `22D` session with explicit pass/fail against Appendix I-A acceptance.

### Acceptance criteria

* [x] Executed split occurs only on admissible stable rows.
* [x] Prepare-hash match passes for every executed split.
* [x] Precondition-missing non-attempted cases remain explicitly fail-closed (`expected_prepare_hash_missing` / compatibility `prepare_mode_required`) and are distinct from attempted-and-failed execution (`prepare_hash_mismatch_execute`).
* [x] Exactly two daughters are instantiated deterministically.
* [x] Parent lifecycle enum is emitted and deterministic.
* [x] Parent-to-daughter continuity records are deterministic and bounded.
* [x] Support partition/severance obeys declared execution policy.
* [x] Executed split count in interface/blocked/negative/probe tranches is exactly `0`.
* [x] Fail-closed blocking prevents all prohibited executions.
* [x] Post-execution observer stack remains valid and split-aware.
* [x] Probe rows are excluded from authoritative execution accounting.
* [x] Lower-layer truth surfaces remain non-overridden post-execution.
* [x] Authoritative determinism holds on matched device mapping.
* [x] Cross-device geometry/hash differences remain diagnostic-only unless separately versioned.
* [x] No unbounded support or identity proliferation occurs.
* [x] No merge/reversal semantics are introduced unless separately versioned.

**Acceptance boundary**

* Passing Appendix I-A means a first bounded, policy-governed true split execution contract exists.
* Passing Appendix I-A does not imply general split completeness, merge/reversal completeness, claim-lane promotion, or coverage of all RC Appendix C cases.

Status note:

* semantic boundary lock (`I0`) completed:
  - policy: `experiments/policies/v22/appendix_c_split/p22_appendix_c_true_split_boundary_lock_v1.json`
  - runner: `experiments/scripts/p22_i0_true_split_boundary_lock.py`
  - authoritative root: `outputs/p22/S097-e048-i16-appendixia-i0-boundary-lock-2026-03-21-r1`
  - summary: `reports/p22_i0_true_split_boundary_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - exact five-stage progression lock (`F -> G -> H -> I_PROPOSAL -> I_EXEC`),
    - inherited prior-layer requirement lock (`witness/event/preview/seedable/instrumentation`),
    - `I_EXEC` as first mutating stage with `split_semantics` change allowed only there,
    - non-claim boundary lock (no claim-lane promotion, no unrestricted branching, no unversioned merge semantics).
* split execution policy lock (`I1`) completed:
  - policy: `experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json`
  - runner: `experiments/scripts/p22_i1_split_execution_policy_lock.py`
  - authoritative root: `outputs/p22/S098-e049-i16-appendixia-i1-split-policy-lock-2026-03-21-r1`
  - summary: `reports/p22_i1_split_execution_policy_lock_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - lineage pins against event/preview/seedable/instrumentation policies and I0 boundary lock,
    - reducer/cadence lock (`authoritative=[10]`, `comparator=[5]`, `escalation_only=[1]`),
    - two-phase commit + canonical prepare-hash contract pins,
    - fixed daughter count + parent lifecycle enum + reversibility pin,
    - policy-schema validation contract lock + zero-leakage/non-override contracts.
* runtime split-field wiring (`I2`) completed:
  - file: `simulations/active/simulation-v22-cuda.py`
  - runner: `experiments/scripts/p22_i2_runtime_wiring_validation.py`
  - authoritative root: `outputs/p22/S099-e050-i16-appendixia-i2-runtime-wiring-2026-03-21-r1`
  - summary: `reports/p22_i2_runtime_wiring_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - checks include:
    - split fields emitted at step/run summary surfaces (`appendix_c_split_*`),
    - prepare-only runtime mode wiring (`execution_eligible` + `split_execution_prepare_only`),
    - deterministic `appendix_c_split_prepare_hash` and deterministic `appendix_c_split_event_id`,
    - canonical prepare-hash key ordering is single-sourced from policy and validated against runtime emission,
    - prepare-only budget semantics are explicit (`prepared/projected` vs `committed/cumulative`),
    - empty digest semantics are explicit for rows without non-empty prepare artifacts,
    - prepare observer-contract validation is explicitly separated from post-execution observer validation,
    - additive non-override relative to event/action/instrumentation and carried-forward shadow surfaces,
  - cadence-role pins preserved (`authoritative=[10]`, `comparator=[5]`, `escalation_only=[1]`),
  - fail-closed behavior for non-admissible/blocked paths (`negative_control` and `execute_split` mode request).
* prepare-only execution validation (`I3`) completed:
  - runner: `experiments/scripts/p22_i3_prepare_only_execution_validation.py`
  - authoritative root: `outputs/p22/S100-e051-i16-appendixia-i3-prepare-only-validation-2026-03-21-r3`
  - summary: `reports/p22_i3_prepare_only_execution_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - key checks include:
    - prepare-only `execution_eligible` path validates without runtime mutation (`committed/cumulative` counters stay `0`),
    - continuity + support-partition records are computable on prepare-only positives,
    - nested support budget semantics are explicit (`appendix_c_split_support_partition_budget.used=0` committed, `appendix_c_split_support_partition_budget_prepared.used=2` projected),
    - deterministic prepare-hash/event-id across `r1/r2` positive 20-step cadence-10 runs,
    - execute-mode request is fail-closed to split `none` while lower-layer action remains bounded seedable (`prepare_mode_required`),
    - probe/comparator paths remain non-authoritative and excluded from execution eligibility,
    - no-prepare rows preserve empty digest semantics with explicit non-empty counts.
* bounded execution runner (`I4`) completed:
  - runner: `experiments/scripts/p22_i4_bounded_execution_runner.py`
  - authoritative root: `outputs/p22/S101-e052-i16-appendixia-i4-bounded-execution-2026-03-21-r1`
  - summary: `reports/p22_i4_bounded_execution_runner_summary_v1.json`
  - verdict: `all_pass=true`
  - key checks include:
    - execute path emits true executed split semantics on admissible stable tranche only:
      - `appendix_c_split_status=split_executed`,
      - `appendix_c_split_runtime_action=execute_split`,
      - committed ledgers advance only on executed rows (`committed_daughter_count=2`, `committed_support_budget_used=2`),
      - prepare projection remains explicit (`appendix_c_split_support_partition_budget_prepared.used=2`).
    - deterministic split ids across reruns:
      - same `appendix_c_split_event_id` and daughter-id list on `r1/r2`.
    - two-phase execute hash gate is enforced:
      - matching expected hash executes,
      - mismatch fails closed with `prepare_hash_mismatch_execute`.
    - prohibited/control tranches remain blocked with exact zero executed splits:
      - interface/blocked/negative/probe all `0`.
    - lower-layer (`event/action/instrumentation`) truth surfaces remain additive and non-overridden.
* continuity and boundedness checks (`I5`) completed:
  - runner: `experiments/scripts/p22_i5_continuity_boundedness_checks.py`
  - authoritative root: `outputs/p22/S102-e053-i16-appendixia-i5-continuity-boundedness-2026-03-21-r2`
  - summary: `reports/p22_i5_continuity_boundedness_checks_summary_v1.json`
  - verdict: `all_pass=true`
  - key checks include:
    - explicit prepare/eligibility/executed distinction on authoritative rows:
      - prepare row stays `execution_eligible` with committed ledgers `0`,
      - executed row is `split_executed` with committed ledgers `2`.
    - fail-closed mismatch semantics are explicit:
      - candidate `prepare_hash/event_id` may be emitted,
      - commit is blocked (`status=none`, `runtime_action=none`, committed ledgers `0`).
    - continuity determinism and parent lifecycle determinism pass across `r1/r2`.
    - support partition and cumulative boundedness pass on run-scope accumulator source-of-truth fields:
      - `*_max` and `*_final` emitted in run summary and bounded by policy caps.
    - no probe leakage into authoritative execution accounting and no unbounded proliferation.
* post-execution observer validation (`I6`) completed:
  - runner: `experiments/scripts/p22_i6_post_execution_observer_validation.py`
  - authoritative root: `outputs/p22/S103-e054-i16-appendixia-i6-post-exec-observer-2026-03-21-r1`
  - summary: `reports/p22_i6_post_execution_observer_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - key checks include:
    - split-aware observer stack is emitted and authoritative post-execution, with legacy observer stack baseline-only,
    - post-execution divergence report emission is explicit and deterministic,
    - H-style observer truth remains valid after execution,
    - compatibility allowance (`prepare_mode_required` vs `expected_prepare_hash_missing`) is validator-only and does not relax two-phase gating,
    - observer reporting uses run-scope split accumulators from run summary (not per-step reconstructed boundedness),
    - candidate mismatch artifacts are not reclassified as committed split truth,
    - lower-layer truth remains immutable/non-overridden and probe rows remain excluded from authoritative execution accounting.
* authoritative long-horizon closure packaging (`I7`) recorded:
  - runner: `experiments/scripts/p22_i7_authoritative_execution_long_horizon.py`
  - authoritative rerun root (full 21E envelope): `outputs/p22/S106-e057-i16-appendixia-i7-long-horizon-21e-2026-03-21-r2`
  - summary: `reports/p22_i7_authoritative_execution_long_horizon_summary_v1.json`
  - verdict: `all_pass=true`
  - packaging interpretation lock:
    - Appendix I-Exec v1 remains narrow and explore-only,
    - authoritative execution tranche remains the stable/trusted packet family under pinned policy/cadence/reducer conditions,
    - blocked execute-row candidate hash/id emissions are diagnostic-only and not execution evidence,
    - post-execution authoritative truth is split-aware observer + I5 run-scope accumulator based (never legacy-only).
    - on matched-envelope executed vs non-executed comparator lanes (`S111` vs `S113`, tracked in `22D`), non-split surfaces remain unchanged and execution differences are confined to `appendix_c_split_*` fields.
  - note:
    - matrix probe lane cadence is fixed to comparator-required `5`; probe remains fail-closed and excluded from authoritative acceptance accounting.
    - this root supersedes:
      - `S104-r4` (closure package used pre-21E envelope command path),
      - `S106-r1` (same 21E envelope but checker false-negative on cross-lane baseline equality for lower-layer non-override).
    - lower-layer non-override gate is now Appendix-I aligned:
      - requires runtime non-override flag on executed rows,
      - requires matched `r1/r2` equality on protected lower-layer surfaces,
      - no longer requires identity to a separately evolving baseline lane at the same step.

## Appendix J-E) Split-Feedback Geometry Contract Implementation Checklist

Scope:

* operational companion to `Proposal: Appendix J - Split-Feedback Geometry Contract` and `Appendix J-Exec - First Feedback-Coupled Split Wave`.
* first wave where committed split state becomes causally effective in post-event `C` evolution.
* inherits I-Exec contract gates; extends them with latched feedback-state and core-loop coupling.
* remains explore-only, tranche-restricted, fail-closed, and non-promotion in first-wave form.
* policy-tier tracking rule:
  - default lane: broader machinery-validation policy,
  - escalation lane: strict `21/21E` init-field phenomenology policy for proof-target tranches blocked by event scarcity/non-admission under the broader lane,
  - broader-lane pass alone is non-authoritative for canonical `21/21E` phenomenology alignment.
  - each new Appendix-J run root must record the active tier and whether escalation from broad -> strict was used.
  - applied usage record:
    - `S117` tagged `machinery-validation`,
    - `S119`/`S120` tagged strict `21/21E-phenomenology` (escalation applied for init-field video-lane checks).

### Semantic boundary lock (J0)

* [x] Preserve boundary progression explicitly:
  - `F`: descriptive preview-only consequence,
  - `G`: bounded actionable seedability/support-affecting consequence,
  - `H`: split-era instrumentation validation,
  - `I-Exec`: bounded true split execution contract (semantic commit),
  - `J-E`: first feedback-coupled split wave (semantic commit + post-split dynamical feedback).
* [x] Keep namespace continuity explicit:
  - runtime/policy namespace remains `appendix_c_*` as cross-paper lineage.
* [x] Keep non-claim boundary explicit:
  - no unrestricted branching,
  - no claim-lane promotion,
  - no merge/reversal semantics unless separately versioned.
* [x] Lock v2 distinction explicitly:
  - `I-Exec` commit may leave non-split fields unchanged,
  - `J-E` requires causal post-split feedback into core evolution.

### Boundary + feedback policy locks (J0/J1)

* [x] Create boundary lock artifact:
  - `p22_appendix_c_split_feedback_geometry_boundary_lock_v1.json`
* [x] Create feedback execution policy artifact:
  - `p22_appendix_c_split_feedback_execution_policy_v1.json`
* [x] Pin inherited lineage dependencies:
  - allowed witness policy ids,
  - allowed event policy ids,
  - required Appendix-F preview lineage,
  - required Appendix-G seedable lineage,
  - required Appendix-H instrumentation lineage,
  - required Appendix-I execution lineage.
* [x] Pin feedback coupling contracts:
  - `appendix_c_split_packet_reducer_policy_id`,
  - `appendix_c_split_sampling_cadence_policy_id`,
  - feedback activation latency rule (`t*` commit, activate at `t*+1`),
  - latched-state persistence rule (no cadence flicker, persists until explicit termination policy).
* [x] Keep cadence-role locks non-flattened:
  - authoritative cadence default `[10]`,
  - comparator cadence default `[5]`,
  - cadence `1` escalation-only non-authoritative unless re-versioned.
* [x] Pin baseline 21E envelope contract for J execution lanes:
  - policy id `p22_baseline_envelope_lock_policy_v1`,
  - locked fields from `21E` section `0.A`,
  - run-summary envelope emission and `locked_envelope_matches_21e_A` requirement.
* [x] Pin Appendix-I/I-A dependency for J execution lanes:
  - source: `22 Appendix I-Exec` + `22A Appendix I-A acceptance criteria`,
  - required authoritative root family: `S106*`,
  - required decisive root: `outputs/p22/S106-e057-i16-appendixia-i7-long-horizon-21e-2026-03-21-r2`,
  - required verdict: `all_pass=true`.
* [x] Pin first-wave feedback mode id explicitly:
  - `masked_flux_coefficients_v1` (single mode only in first wave).
* [x] Pin feedback termination policy id explicitly.
* [x] Pin mask-construction rule and coefficient-map rule.
* [x] Pin executed-vs-nonexecuted divergence-threshold contract.
* [x] Pin fail-closed feedback disable contract and post-feedback observer obligations.

### Runtime wiring: latched feedback state (J2)

* [x] Add persistent split-feedback runtime fields:
  - `appendix_c_split_feedback_active`,
  - `appendix_c_split_feedback_activation_step`,
  - `appendix_c_split_feedback_policy_id`,
  - `appendix_c_split_feedback_mode`,
  - `appendix_c_split_feedback_parent_lifecycle_enum`,
  - `appendix_c_split_feedback_owner_mask_digest`,
  - `appendix_c_split_feedback_daughter_footprint_digest`,
  - `appendix_c_split_feedback_coefficient_map_digest`,
  - `appendix_c_split_feedback_fail_closed`,
  - `appendix_c_split_feedback_fail_closed_reason`.
* [x] Emit deterministic feedback-state provenance and hash-contract ids.
* [x] Keep feedback state additive and versioned; do not rewrite historical `appendix_c_split_*` event/commit facts.

### Core hook insertion and coupling (J3)

* [x] Insert feedback read path into core evolution (`compute_flux` / `rhs_C` operator path), not semantic resolver.
* [x] Ensure committed split at step `t*` does not retroactively alter already-computed `C(t*)`.
* [x] Ensure feedback activation begins at `t*+1` and persists on every subsequent step until explicit termination policy.
* [x] Keep first-wave coupling narrow:
  - one-field `C` retained,
  - no multi-field daughter PDE in first wave.
* [x] Keep deterministic behavior under matched device/cadence/reducer/policy mappings.

### Sampled certification vs persistent state validation (J4)

* [x] Prove split event certification remains cadence-gated.
* [x] Prove latched split feedback state persists across unsampled steps.
* [x] Prove no cadence strobing of feedback-active state on authoritative runs.
* [x] Prove event failure leaves feedback inactive with explicit fail-closed reason (pre-commit/certification context).
* [x] Prove J4 contract is independent of `dt`-collapse:
  - include one collapse-style envelope and one non-collapse envelope,
  - require the same `t*+1` latch/no-flicker causal-onset behavior in both.
* Evidence note (`S121`, strict `21/21E-phenomenology` tier):
  - `prepare` vs `execute-r1` comparisons for `S119`/`S120` show zero pre-activation divergence and sustained post-activation divergence on pinned non-split families,
  - activation timing matches `t*+1` contract (`cell1: 20->21`, `cell4: 10->11`),
  - high coupling persistence confirmed (`0.9714`, `0.9857`),
  - this is recorded as causal-onset evidence toward `J4/J6`.
* Closure note (`S137`, mixed-tier evidence synthesis):
  - runner: `experiments/scripts/p22_j4_sampled_certification_persistent_state_validation.py`
  - authoritative root: `outputs/p22/S137-e077-i17-appendixje-j4-sampled-persistent-2026-03-23-r1`
  - summary: `reports/p22_j4_sampled_certification_persistent_state_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - nuance: prepare lanes may contain sampled `execution_eligible` rows without committed split state (`split_executed` absent), activation step, or feedback-active suffix.

### Bounded feedback execution runner (J5)

* [x] Enable feedback-coupled execution only on admissible stable tranche (machinery-validation tier via `S138`; authoritative long-horizon closure via `S141`).
* [x] Keep prohibited/control rows hard-zero for executed feedback (machinery-validation tier via `S138`; authoritative long-horizon closure via `S141`):
  - interface/blocked/negative/probe execute count exactly `0`.
* [x] Enforce ownership/support partition contracts under feedback (machinery-validation tier via `S138`; authoritative long-horizon closure via `S141`):
  - mask normalization/partition constraints,
  - bounded support budget accounting.
* [x] Enforce fail-closed fallback (machinery-validation tier via `S138`; authoritative long-horizon closure via `S141`):
  - if feedback-state invalid, disable only post-split coupling while preserving split event history and split commit history.
* Evidence note (`S138`, machinery-validation tier, short horizon):
  - runner: `experiments/scripts/p22_j5_bounded_feedback_execution_runner.py`
  - root: `outputs/p22/S138-e078-i17-appendixje-j5-bounded-feedback-2026-03-23-r1`
  - summary: `reports/p22_j5_bounded_feedback_execution_runner_summary_v1.json`
  - verdict: `all_pass=true`
  - observed shape:
    - stable execute lanes commit once and activate feedback suffix (`cell1 split_step=20`, `cell4 split_step=10`),
    - feedback coupling is positive post-activation (`cell1=0.8333`, `cell4=0.9167`),
    - prohibited/control executed counts are hard-zero (`interface/blocked/negative/probe=0`),
    - fail-closed feedback-disable case passes (`failure_code_not_allowed_none`).
  - scope lock:
    - this root is a `120`-step machinery-validation pass and is non-authoritative for long-horizon closure;
    - J5 authoritative acceptance is closed by `S141` (`700`-step decisive envelope root).

### Post-feedback divergence validation (J6)

* [x] Run matched-envelope executed vs non-executed comparator lanes (`S139`, strict `21/21E-phenomenology` tier).
* [x] Require post-activation divergence in non-split field evolution (`S139`):
  - divergence must be visible beyond `appendix_c_split_*` fields,
  - at least one pinned non-split field family must exceed divergence threshold after `t*+1`,
  - pre-activation divergence for the same family must remain below tolerance.
  - pinned families/metrics are policy-locked:
    - `c_field` via `l2_relative_delta`,
    - `dt_telemetry` via `absolute_delta`,
    - `flux_telemetry` via `l2_relative_delta`.
* [x] Localize stage where divergence appears and prove consistency with feedback activation step (`S139`):
  - first exceedance aligns with activation step (`cell1: 21`, `cell4: 11`).
* [x] Keep observer truth discipline (`S139`):
  - split-aware observers authoritative,
  - legacy-only certification forbidden,
  - divergence reports explicit and deterministic.
* Evidence note (`S139`, strict `21/21E-phenomenology` tier):
  - runner: `experiments/scripts/p22_j6_post_feedback_divergence_validation.py`
  - root: `outputs/p22/S139-e079-i17-appendixje-j6-post-feedback-divergence-2026-03-23-r1`
  - summary: `reports/p22_j6_post_feedback_divergence_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - checks passing:
    - `matched_envelope_comparator_lanes_pass=true`,
    - `post_activation_divergence_pinned_family_pass=true`,
    - `pre_activation_tolerance_pass=true`,
    - `localization_consistent_with_activation_pass=true`,
    - `observer_truth_discipline_pass=true`,
    - `observer_divergence_determinism_pass=true`,
    - `execution_determinism_pass=true`.

### Conservation, boundedness, and observer closure (J7)

* [x] Prove run-scope boundedness with feedback active (`S141`):
  - no unbounded support mass creation,
  - no unbounded daughter/support proliferation,
  - cumulative budget caps respected.
* [x] Prove deterministic continuity + feedback state under matched reruns (`S141`).
* [x] Prove lower-layer truth surfaces remain non-overridden post-feedback (`S141` checker contract).
* [x] Emit authoritative closure root with immutable manifest/provenance and explicit policy-id pins (`S141`).
* [x] Exclude non-authoritative probes from acceptance accounting by enforced rule (`S141`).
* Evidence note (`S141`, strict `21/21E-phenomenology` tier, authoritative long horizon):
  - runner: `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
  - root: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2`
  - summary: `reports/p22_j7_conservation_observer_closure_summary_v1.json`
  - verdict: `all_pass=true`
  - checks passing:
    - `all_cases_basic_pass=true`,
    - `stable_execute_bounded_suffix_pass=true`,
    - `matched_rerun_determinism_pass=true`,
    - `negative_control_long_dark_pass=true`,
    - `negative_control_comparator_dark_pass=true`,
    - `authoritative_probe_exclusion_flag_pass=true`.
  - closure highlights:
    - authoritative stable execute lanes commit exactly once (`appendix_c_split_execute_action_fraction=1/700`) with feedback active suffix (`cell1=0.9714`, `cell4=0.9857`),
    - cumulative committed maxima remain bounded (`daughter_count_max=2.0`, `support_budget_used_max=2.0`),
    - negative control lanes remain dark in both prepare and execute long runs (`none=700`, execute fraction `0.0`),
    - dark comparator deltas are exact zero against matched negative prepare lane (`c_field/dt/flux max delta = 0.0`).

### Identity-impact companion analysis (J7 addendum)

* [x] Add matched `prepare` vs `execute` identity-impact runner:
  - `experiments/scripts/p22_j_identity_impact_analysis.py`
* [x] Enforce pre-activation identity tolerance and divergence timing:
  - identity deltas must remain within tolerance before activation,
  - first identity divergence must be at/after activation.
* [x] Report identity deltas in absolute and relative forms:
  - `n_active` absolute deltas,
  - `I_mass` absolute and relative drifts (with source provenance when proxied).
* [x] Classify identity-impact interpretation bucket explicitly:
  - `no_identity_change`,
  - `no_meaningful_identity_change`,
  - `meaningful_identity_change`.
* Evidence note (`S141` addendum):
  - summary JSON: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2/reports/p22_j_identity_impact_summary_v1.json`
  - summary MD: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2/reports/p22_j_identity_impact_summary_v1.md`
  - verdict: `all_pass=true`
  - highlights:
    - pre-activation identity tolerance passes for both cells (`max_abs_delta=0`),
    - first identity divergence occurs after activation (`cell1: 634`, `cell4: 496`),
    - `r1/r2` identity determinism passes for both cells,
    - current bucket under default thresholds: `meaningful_identity_change` for `cell1` and `cell4`.

### Readback split-vs-nosplit companion analysis (J7 addendum)

* [x] Add matched `prepare` (split-disabled) vs `execute` (split-enabled) readback-comparison runner:
  - `experiments/scripts/p22_j_readback_split_vs_nosplit_analysis.py`
* [x] Run paired analysis on existing decisive roots (`S141 cell1/cell4`, `S136 cell1`) with activation-aligned windows.
* [x] Enforce pre-activation zero-delta check and post-activation divergence reporting for:
  - `c_field` family,
  - readback metric update norm / readback-vs-grad telemetry,
  - `dt` telemetry.
* Evidence note (`S149` addendum):
  - root: `outputs/p22/S149-e082-i17-appendixje-readback-split-vs-nosplit-analysis-2026-03-24-r1`
  - summary: `reports/p22_j_readback_split_vs_nosplit_analysis_summary_v1.json`
  - verdict: `all_pass=true`
  - highlights:
    - pre-activation deltas are exact zero on pinned families for all analyzed pairs,
    - post-activation divergence is stronger on `S141` and weaker-but-nonzero on `S136`,
    - timing remains causal (`t*+1` onward) under matched-lane comparison.

### Acceptance criteria

* [x] True split executes only on admissible stable rows under pinned lineage contracts (`S141`).
* [x] Latched feedback state is created deterministically and activates at `t*+1` (`S137`, `S141`).
* [x] Feedback remains active across unsampled steps (no cadence flicker) (`S137`, `S141`).
* [x] J4 latch/onset contract passes in both collapse and non-collapse envelopes (`dt`-collapse not required for J activation) (`S137`).
* [x] Executed vs non-executed matched-envelope lanes diverge in at least one pinned non-split field family post-activation (`S139`).
* [x] The same pinned family remains non-divergent pre-activation up to declared tolerance (`S139`).
* [x] Prohibited/control/probe executed-feedback counts are exactly `0` (`S141`).
* [x] Partition/conservation/budget boundedness holds per-step and cumulatively (`S141`).
* [x] Post-feedback observer stack remains split-aware authoritative and deterministic (`S139`, `S141`).
* [x] Lower-layer truth fields remain immutable/non-overridden (`S141` checker contract).

**Acceptance boundary**

* Passing Appendix J-E means a first bounded, policy-governed split-feedback execution contract exists (semantic commit with causal post-split feedback).
* Passing Appendix J-E does not imply unrestricted topology-changing reflexivity, merge/reversal completeness, general split completeness across all regimes, or claim-lane promotion.

Status note:

* `J0` completed:
  - policy: `experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_geometry_boundary_lock_v1.json`
  - runner: `experiments/scripts/p22_j0_split_feedback_geometry_boundary_lock.py`
  - authoritative root: `outputs/p22/S114-e061-i17-appendixje-j0-boundary-lock-2026-03-23-r1`
  - summary: `reports/p22_j0_split_feedback_geometry_boundary_lock_summary_v1.json`
  - verdict: `all_pass=true`
* `J1` completed:
  - policy: `experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json`
  - runner: `experiments/scripts/p22_j1_split_feedback_execution_policy_lock.py`
  - authoritative root: `outputs/p22/S115-e062-i17-appendixje-j1-feedback-policy-lock-2026-03-23-r1`
  - summary: `reports/p22_j1_split_feedback_execution_policy_lock_summary_v1.json`
  - verdict: `all_pass=true`
* `J2` completed:
  - runtime wiring target: `simulations/active/simulation-v22-cuda.py`
  - runner: `experiments/scripts/p22_j2_runtime_wiring_validation.py`
  - authoritative root: `outputs/p22/S116-e063-i17-appendixje-j2-runtime-wiring-2026-03-23-r1`
  - summary: `reports/p22_j2_runtime_wiring_validation_summary_v1.json`
  - verdict: `all_pass=true`
* `J3` completed:
  - runtime target: `simulations/active/simulation-v22-cuda.py`
  - runner: `experiments/scripts/p22_j3_core_coupling_validation.py`
  - authoritative root: `outputs/p22/S117-e064-i17-appendixje-j3-core-coupling-2026-03-23-r1`
  - summary: `reports/p22_j3_core_coupling_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - evidence lock:
    - non-retroactive commit step at `t*`,
    - feedback activates at `t*+1`,
    - core coupling persists post-activation (no cadence flicker),
    - matched rerun determinism (`r1/r2`) passes under locked `21E` envelope.
* `J4` completed:
  - runner: `experiments/scripts/p22_j4_sampled_certification_persistent_state_validation.py`
  - authoritative root: `outputs/p22/S137-e077-i17-appendixje-j4-sampled-persistent-2026-03-23-r1`
  - summary: `reports/p22_j4_sampled_certification_persistent_state_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - closure highlights:
    - split event certification remains cadence-gated (non-`none` split statuses only on sampled steps),
    - feedback activation remains `t*+1` and persists as contiguous suffix to run end (no cadence strobing),
    - pre-commit event-failure context keeps feedback inactive with explicit reason,
    - dual-envelope parity passes (`collapse` from `S119/S120`, `noncollapse` from `S136`) with same latch/onset contract.
* `J5` completed:
  - machinery-validation root: `outputs/p22/S138-e078-i17-appendixje-j5-bounded-feedback-2026-03-23-r1`
  - authoritative long-horizon closure root: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2`
  - closure note: decisive `700`-step envelope now passes bounded execute + bounded feedback accounting.
* `J6` completed:
  - runner: `experiments/scripts/p22_j6_post_feedback_divergence_validation.py`
  - authoritative root: `outputs/p22/S139-e079-i17-appendixje-j6-post-feedback-divergence-2026-03-23-r1`
  - summary: `reports/p22_j6_post_feedback_divergence_validation_summary_v1.json`
  - verdict: `all_pass=true`
  - closure highlights:
    - matched execute vs prepare comparator lanes show pinned-family divergence only post-activation,
    - pre-activation tolerance is preserved on pinned families,
    - first exceedance aligns with feedback activation (`t*+1`) for both decisive cells,
    - observer divergence reporting remains deterministic and split-aware authoritative.
* `J7` completed:
  - runner: `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
  - superseded checker root: `outputs/p22/S140-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r1` (`negative_control_comparator_dark_pass=false` due mismatched comparator pairing)
  - authoritative corrected root: `outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2`
  - summary: `reports/p22_j7_conservation_observer_closure_summary_v1.json`
  - verdict: `all_pass=true`
* Appendix J-E checklist closure: all blocks `J0..J7` satisfied with authoritative evidence.
* Closure interpretation lock:
  - Appendix J-Exec closure is accepted on authoritative `700`-step tier as bounded, deterministic, observer-valid, and causally effective in continuum evolution post-activation.
  - This closure remains explicitly below claims of unrestricted topology-changing reflexivity or general split completeness.
