# **Sparks Implementation Checklist (Paper-21A)**

Date: 2026-03-07

Companion to:
- `experiments/papers/21-Sparks-GapAndPlan.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`

Program scope:
- Deliver the initial `v21` simulator branch as an explore-only spark/effective-split lane.
- Preserve Paper-20 consumer compatibility as long as practical by holding the existing `v19` artifact contract.
- Reduce semantic debt around spark handling, especially same-step forcing and proxy/event naming.
- Strengthen `v21` first as a Level-A and Level-B engine:
  - Level A = collapse-adjacent and spark-proxy phenomenology,
  - Level B = effective split behavior and diagnostics,
  - Level C = formal spark / basin-birth semantics remains out of scope for the initial branch.
- Keep the `v19` claim lane, policy surface, calibration bundles, and lineage freezes sealed unless explicitly versioned and widened later.

Policy:
- Initial `v21` is explore-only, not claim-capable.
- Paper-20 consumers are contract consumers, not simulator-name consumers:
  - compatibility is defined by artifact schema, not by script filename.
- Compatibility hardening must validate contractual keys, types, and container shapes where consumers depend on them.
- Runtime `spark` semantics in `v21` are simulator spark-proxy semantics unless explicit Level-C certification machinery exists.
- No hidden same-step forcing is allowed in the new branch:
  - every direct forcing term must be explicit, parameterized, and emitted in runtime provenance.
- Semantic provenance must be machine-checkable, not only documentary:
  - `spark_semantics = "proxy_instability"`,
  - `split_semantics = "none" | "level_b_effective"` for the initial branch.
- Level/target discipline is mandatory in docs and outputs:
  - `level in {A,B,C}`,
  - `target in {1,2}`,
  - no Level-B success may be described as Level-C success.
- Claim/governance widening is forbidden during the initial migration wave:
  - no silent policy-id reuse,
  - no silent threshold-bundle widening,
  - no silent calibration/lineage carryover.
- Development trace is mandatory during implementation:
  - every non-trivial design decision must be recorded with rationale, alternatives considered, and artifact/test evidence,
  - no checklist item is marked done without reproducible evidence.

## **20A / 19A Delta Pointers (Affected Contracts)**

| Prior checklist section | Paper-21A delta summary | Normative reference | Impact scope |
|---|---|---|---|
| `20A` Pre-Coding Guardrails | Guardrails now need to preserve a `v19`-sealed claim surface while allowing a distinct `v21` explore lane with explicit simulator identity. | `experiments/papers/21-Sparks-GapAndPlan.md` -> "Migration strategy", "Provenance and naming discipline" | `explore`, artifact identity |
| `20A` Telemetry/feature contract | Paper-20 consumers remain authoritative, so `v21` must initially preserve required stage surfaces and run-summary keys. | `experiments/papers/21-Sparks-GapAndPlan.md` -> "Compatibility contract" | `explore`, consumer compatibility |
| `19A` Lineage freeze / identity contract | `v21` is a new simulator family and must not be mistaken for `v19`, even if it remains contract-compatible for exploration. | `experiments/papers/21-Sparks-GapAndPlan.md` -> "Recommended migration order", "Provenance and naming discipline" | artifact identity/comparability |
| `19A` claim-lane governance | The initial `v21` branch must not reuse the `v19` claim lane as if it were a drop-in family extension. | `experiments/papers/21-Sparks-GapAndPlan.md` -> "What should remain deliberately separate" | `claim` |

---

## **Pre-Coding Guardrails (Must Complete First)**

- [x] Add `v21_sim_identity_boundary_smoke`:
  - asserts `sim_family="v21"` / `sim_script=simulation-v21-cuda.py` are emitted in authoritative runtime artifacts,
  - fails if a `v21` run can be mistaken for `v19`.
- [x] Add `v21_explore_lane_boundary_smoke`:
  - verifies no Paper-21 work mutates `v19` claim surfaces, calibration bundles, threshold manifests, lineage freezes, or claim-root outputs.
- [x] Add `v21_contract_compat_smoke`:
  - fails if required Paper-20 stage surfaces disappear:
    - `post_core_pre_closure`,
    - `post_g_postblend`,
    - `post_K_raw`,
    - `run_summary`.
- [x] Add `v21_required_keys_compat_smoke`:
  - fails if required consumer keys disappear from `run_summary` and related runtime artifacts, including:
    - `rb_term_metric_update_norm_tail200_mean`,
    - `rb_term_metric_update_norm_early200_mean`,
    - `rb_injection_norm_tail200_mean`,
    - `sim_device`,
    - `guard_schema_version`,
    - `metric_reg_mode`,
    - `K_reg_mode`.
- [x] Add contractual type validation for required stage and `run_summary` fields:
  - presence alone is insufficient,
  - required numeric/string/bool fields must retain pinned types across the compatibility surface.
- [x] Add `v21_schema_drift_smoke`:
  - detects required-key renames, type drift, and incompatible shape/meaning drift on the explicit compatibility surface,
  - numeric range checks apply only to fields whose ranges are truly contractual and stable.
- [x] Add `v21_small_compatibility_smoke_suite` as an explicit migration gate:
  - verifies `sim_family="v21"` and `sim_script=simulation-v21-cuda.py`,
  - verifies required stages are present,
  - verifies required keys, types, and consumed container shapes are preserved,
  - verifies existing explore-lane consumers can read the packet without patch-specific overrides.
- [x] Add `v21_hidden_forcing_guard_smoke`:
  - fails if same-step spark forcing exists without explicit resolved metadata.
- [x] Add `v21_spark_semantics_lock_smoke`:
  - blocks promotion from simulator spark proxy to formal spark wording in explore outputs,
  - requires explicit semantic provenance fields:
    - `spark_semantics = "proxy_instability"`,
    - `split_semantics = "none" | "level_b_effective"`,
  - and checks both runtime metadata and summary/report outputs where semantic drift is likely to surface.
- [x] Add `v21_split_claim_boundary_smoke`:
  - blocks Level-C / basin-birth / attractor-count language unless explicit certification artifacts are present.
- [x] Add `v21_direct_runner_path_guard_smoke`:
  - fails if Paper-20 runner/consumer entrypoints required by the migration still hardcode `simulation-v19-cuda.py`.
- [x] Add `v21_performance_baseline_smoke`:
  - detects accidental migration overhead on a pinned small benchmark,
  - uses benchmark-specific tolerated envelopes rather than a global fixed slowdown threshold.

**Acceptance**
- Small-grid compatibility smoke suite passes for `v21`.
- Schema/type drift is fail-closed on the declared compatibility surface.
- Claim-surface snapshots before/after show no drift.
- A `v21` explore run is contract-compatible with Paper-20 consumers while remaining identity-distinct from `v19`.

---

## **0) Lineage Freeze and Explore-Lane Identity**

- [x] Fork `simulations/active/simulation-v19-cuda.py` into `simulations/active/simulation-v21-cuda.py`.
- [x] Add explicit lineage declaration:
  - parent = `v19`,
  - initial semantic state = `explore_only_contract_compatible_fork`,
  - rationale = spark/effective-split development branch.
- [x] Emit authoritative runtime identity tuple for `v21`:
  - `sim_family`,
  - `sim_version`,
  - `sim_script`,
  - `sim_script_name`,
  - `sim_script_hash`.
- [x] Emit explicit explore-lane provenance in `v21` outputs:
  - an explicit field or note indicating `v19`-contract-compatible explore output,
  - without creating any ambiguity about simulator family identity,
  - and with explicit semantic provenance:
    - `spark_semantics = "proxy_instability"`,
    - `split_semantics = "none" | "level_b_effective"`.
- [x] Ensure manifests and lock surfaces preserve explicit `v21` identity even when artifact-compatible with `v19`.
- [x] Preserve default block on cross-family compare unless policy explicitly opts in.

**Acceptance**
- `v19` and `v21` artifacts can be separated deterministically by metadata only.
- No `v21` packet can be passed off as `v19` evidence.

---

## **1) Artifact Compatibility Contract**

- [x] Publish a short explicit `v21` explore compatibility contract:
  - required stage surfaces,
  - required run-summary keys,
  - required field types,
  - required container shapes where consumed,
  - exact-name-pinned fields versus alias-allowed fields,
  - required hook/telemetry semantics,
  - known non-goals.
- [x] Preserve the authoritative Paper-20 stage surfaces in `v21`:
  - `post_core_pre_closure`,
  - `post_g_postblend`,
  - `post_K_raw`,
  - `run_summary`.
- [x] Preserve the current Paper-20 key contract unless explicitly versioned:
  - `rb_term_metric_update_norm_tail200_mean`,
  - `rb_term_metric_update_norm_early200_mean`,
  - `rb_injection_norm_tail200_mean`,
  - `sim_device`,
  - `guard_schema_version`,
  - `metric_reg_mode`,
  - `K_reg_mode`.
- [x] Validate the compatibility contract by type as well as presence:
  - stage payloads and `run_summary` fields used by consumers must retain pinned types,
  - list/dict/scalar shape drift on consumed surfaces does not count as compatible,
  - ambiguous coercion-compatible drift does not count as compatible.
- [x] State alias policy explicitly in the contract:
  - fields consumed by existing Paper-20 tooling remain pinned by exact name unless the contract explicitly permits an alias,
  - legacy consumer-facing names may be preserved temporarily while qualified provenance is added alongside them,
  - broad renaming of existing consumer surfaces is out of scope for the first migration wave.
- [x] Keep numeric range checks limited to fields whose ranges are genuinely contractual and stable.
- [x] Keep hook-stream surfaces usable by existing dt-collapse tooling.
- [x] Add a compatibility smoke flow that reuses existing Paper-20 consumers on a small `v21` run.
- [x] Make the compatibility smoke bundle an explicit gate for migration work:
  - no branch is considered `v21`-compatible until the smoke bundle passes.
- [x] Document contract exceptions explicitly if any field must move or be versioned.

**Acceptance**
- Existing Paper-20 explore tools can consume a `v21` output packet with minimal or no consumer-side change.
- Contract deviations, if any, are explicit and versioned rather than accidental.
- Any aliasing is deliberate, documented, and fail-closed rather than ad hoc.

---

## **2) Runner / Consumer Migration Patches**

- [x] Parameterize `experiments/scripts/v20_section6c_perturb_tranche.py` to accept `--sim-script`.
- [x] Audit remaining Paper-20 `v20_*` entrypoints for direct simulator-path assumptions.
- [x] Reuse `experiments/scripts/run_v19_readback_persistence_controls.py` as an initial generic producer via `--sim-script`.
- [x] Decide whether producer naming stays historical (`run_v19_*`) or gains a neutral alias/wrapper.
- [x] Record naming debt explicitly:
  - legacy names such as `run_v19_readback_persistence_controls.py` may remain temporarily,
  - but only when `--sim-script` is explicit and emitted metadata makes the active family identity unambiguous.
- [x] Add short operator note to Paper-20 docs/log guidance:
  - `v21` runs use the same consumer layer only while the compatibility contract holds.

**Acceptance**
- The immediate Paper-20 migration blocker list is empty.
- Running the current explore pipeline against `simulation-v21-cuda.py` is a CLI choice, not a manual code edit.

---

## **3) Spark-Forcing Hygiene**

- [x] Replace the hidden same-step deepening constant with a semantically honest resolved parameter such as `spark_proxy_direct_force_scale`.
- [x] Preserve explicit backward continuity policy:
  - current `v19`-equivalent value may remain the initial default only if continuity is required,
  - but it must never remain hidden.
- [x] Emit resolved deepening scale into authoritative runtime metadata and summaries.
- [x] Emit forcing semantics / forcing mode provenance:
  - enough information to distinguish legacy-continuity behavior from explicit resolved behavior.
- [x] Add easy ablation path:
  - `spark_proxy_direct_force_scale = 0.0`.
- [x] Avoid two sources of truth in the interface:
  - one canonical resolved control path must determine same-step spark forcing behavior.
- [x] Add minimal regression coverage for:
  - current-default resolution,
  - zero-deepening resolution,
  - metadata echo,
  - forcing-mode provenance.
- [x] Audit other direct spark-path constants and thresholds and record which are:
  - exposed runtime parameters,
  - frozen detector defaults,
  - diagnostics-only thresholds.

**Acceptance**
- Same-step spark forcing is explicit and reproducible.
- The simulator can be run with direct spark deepening on or off without code edits.
- Output provenance is sufficient to tell whether observed behavior used direct forcing.

---

## **3A) Future Work - Spark-Path Parameterization**

- [x] Externalize the hard-coded closure-local spark threshold formula into explicit controls:
  - current fixed formula:
    - `spark_threshold = 0.5 - 0.35 * closure_softness_local`
  - desired explicit controls (or equivalent):
    - `spark_threshold_base`,
    - `spark_threshold_closure_slope`.
- [x] Version and document the formula policy:
  - add a policy id for threshold-form parameterization and resolved defaults,
  - record rationale and compatibility impact in `21D`.
- [x] Emit resolved formula coefficients in authoritative runtime provenance:
  - report resolved values in `run_summary` and relevant reports.
- [x] Add fail-closed tests for formula parameterization:
  - preserve baseline behavior when defaults are unchanged,
  - detect silent drift in coefficient values or formula wiring.
- [x] Add runtime effect witness on locked r6 homeostat dt-drop envelope:
  - reuse authoritative dip windows (`cell1: [500,600]`, `cell4: [400,500]`),
  - verify parameter perturbations produce packet-local numeric effects on runtime and/or dip-window surfaces,
  - keep witness explicitly non-promoting (not phenomenological equivalence certification).
- [x] Canonicalize Section-3A runtime-effect gate to the dt-envelope witness surface:
  - canonical gate schema/policy:
    - `v21_section3a_parameter_effect_witness_dt_v1`,
    - `v21_section3a_parameter_effect_witness_dt_gate_v1`,
  - mark legacy generic witness (`v21_section3a_parameter_effect_witness_v1`) as deprecated/non-canonical compatibility surface.
- [x] Optional coverage hardening probe for slope sensitivity:
  - add a closure-softness-targeted slope probe packet,
  - verify slope deltas are suppressed at low softness and observable at high softness,
  - keep this probe non-promoting and explicitly coverage-only,
  - explicitly preserve evidence hierarchy:
    - S33 slope-coverage witness strengthens regime-specific slope coverage,
    - it does not replace or supersede the canonical S31 dt-envelope runtime-effect gate.

**Acceptance**
- Formula-shaped spark defaults are explicit, versioned, and provenance-visible.
- Baseline compatibility is preserved unless a policy/version bump is intentional and traced.
- Parameterized coefficients are effect-witnessed on the locked dt-drop envelope without promoting Level-B/Level-C claims.
- Section-3A runtime-effect gate is explicitly canonicalized to the dt-envelope witness surface.

---

## **4) Naming and Semantic Discipline**

- [x] Introduce explicit runtime/analysis wording:
  - `spark_proxy`,
  - `spark_proxy_score`,
  - `spark_proxy_mask`,
  - or equivalent qualified language where practical.
- [x] Audit bare `spark` fields and decide case-by-case whether to:
  - rename,
  - alias,
  - or preserve with explicit metadata qualification.
- [x] Prevent introduction of claim-like fields such as:
  - `spark_detected`,
  - `spark_event`,
  - `formal_split`,
  - unless certification machinery exists.
- [x] Forbid new event-sounding or certification-sounding field names in `v21` explore outputs unless certification machinery exists:
  - event-like naming must not imply certified spark or split events.
- [x] Add level/target metadata where summary/report surfaces discuss interpretation:
  - `level = A|B|C`,
  - `target = 1|2`.
- [x] Preserve the three-way distinction in docs and reports:
  - formal paper spark,
  - simulator spark proxy,
  - phenomenology-level spark/tension language.

**Acceptance**
- New outputs do not blur simulator spark proxy with formal spark semantics.
- Level-B effective split reporting remains non-promoting with respect to Level-C claims.

---

## **5) Level-A Diagnostics Cleanup**

- [x] Improve spark-proxy observability:
  - extent,
  - persistence,
  - counts / occupancy,
  - score summaries,
  - display consistency across live/snapshot/replay surfaces.
- [x] Improve identity-channel observability:
  - `I_cont`,
  - discrete births,
  - `n_active`,
  - `I_mass`,
  - birth/prune summaries.
- [x] Separate direct and indirect feedback surfaces where practical:
  - same-step spark forcing,
  - next-step identity-mediated feedback.
- [x] Add diagnostics that help interpret instability without overclaiming split:
  - proxy concentration near interfaces,
  - persistence of proxy activation,
  - identity accumulation near proxy bands.
- [x] Add coherence-invariant observability:
  - `coherence_conservation_error`,
  - explicit projection/provenance logging when conservation is restored numerically.
- [x] Add a conservation/projection observability smoke rule:
  - fail when conservation drift exceeds tolerance without corresponding projection logging.
- [x] Improve metadata/comment clarity around what each diagnostic means and does not mean.

**Acceptance**
- `v21` becomes easier to use as a collapse-adjacent / spark-proxy phenomenology engine.
- Observability improves without introducing new claim semantics.
- Invariant restoration behavior is visible and auditable rather than implicit.

---

## **6) Level-B Effective Split Diagnostics**

- [x] Publish a short operational definition for Level-B effective split behavior.
- [x] Add `level_b_split_config_v1.json`:
  - versioned thresholds/criteria for Level-B split diagnostics,
  - required by Level-B report generation.
- [x] Add persistent two-lobe organization metrics.
- [x] Add neck / pinch persistence metrics.
- [x] Add side-specific perturb-response asymmetry metrics.
- [x] Add interface-localized spark/identity concentration metrics.
- [x] Add post-trigger persistence / re-merge lifetime metrics.
- [x] Add identity-mediated stabilization signatures:
  - division persists longer with identity feedback than without.
- [x] Add Section-6 summary-surface coherence guard:
  - pin compact six-family rollup + ordered joint-support contract in JSON/markdown,
  - require family-prefixed per-cell lines and explicit non-promotion/Level-B scope wording.
- [x] Add packet-level Section-6 coherence gate report:
  - fail-closed checker over emitted Section-6 JSON/markdown surfaces,
  - intended as mandatory precondition for future Section-6 modifications.
- [x] Add deterministic report artifacts for split-like behavior with explicit non-Level-C wording.
- [x] Define fail-closed semantics:
  - front instability alone must not be labeled effective split.
  - missing or ambiguous `level_b_split_config_v1.json` must fail closed rather than silently fallback.
- [x] Echo `level_b_split_config_v1.json` identity in Level-B provenance:
  - config id/path/hash or equivalent resolved identity must be present whenever Level-B reporting is emitted.

**Acceptance**
- `v21` can distinguish effective split behavior from simple steep-front instability.
- Level-B claims become testable and reproducible without pretending to certify basin birth.
- Level-B semantics are versioned in config rather than drifting across docs and code.
- Level-B reporting does not count as present unless `level_b_split_config_v1.json` is loaded and echoed in provenance.

---

## **7) Paper-20 Consumer Integration**

- [x] Verify that output-hygiene and manifest tools still work for `v21` explore outputs under the sealed-`v19` contract.
- [x] Verify that Section-1/Section-6/Section-7 Paper-20 consumers remain usable on representative `v21` packets.
- [x] Decide which Paper-20 docs need minimal delta notes for `v21` compatibility and which should remain purely historical.
- [x] Keep explore-output roots clearly segregated from claim roots.
- [x] Add at least one end-to-end explore packet smoke run using `v21` as simulator and Paper-20 consumers as downstream readers.

**Acceptance**
- Paper-20 remains a consumer layer over `v21` explore outputs during the initial migration wave.
- No claim-lane or calibration bundle semantics are widened by that reuse.

---

## **8) Claim-Lane Boundary (Deliberately Deferred)**

- [x] Do not introduce a `v21` claim lane in the initial branch.
- [x] Do not reuse `v19` calibration bundles as if they were `v21`-authoritative.
- [x] Do not widen `v19` policy ids / threshold manifests / lineage freezes to cover `v21` silently.
- [x] Add CI-enforced claim-lane boundary checks:
  - block any `v21` artifact from entering claim-lane manifests or lineage freezes,
  - block use of `v19` claim policy ids on `v21` runs,
  - block accidental `claim_lane_id` contamination in `v21` explore outputs.
- [x] Harden claim-lane boundary checks for routine edge cases:
  - source + emitted artifact/report surfaces both scanned,
  - forbidden claim-policy checks use exact id matches,
  - lock-anchor drift emits explicit fail-closed reason text,
  - `v21` claim-gate policy id is scope-pinned to explore-only boundary usage.
- [x] If a later claim-capable `v21` lane is desired, create separately versioned artifacts:
  - policy ids,
  - threshold bundles,
  - calibration bundles,
  - lineage freeze,
  - nightly golden mapping,
  - campaign validation path.

**Acceptance**
- The boundary between `v19` claim evidence and `v21` explore evidence remains explicit and enforceable.
- The boundary is automated in CI/smoke checks rather than left only to checklist discipline.

---

## **9) Optional Level-C Bridge Work (Later, Separate Wave)**

- [x] Define what minimum evidence would count as Level-C bridge work rather than Level-B phenomenology.
- [x] Evaluate whether explicit split-certification logic is feasible in the smooth-reflexive lane.
- [x] Add basin-count approximation or support-topology transition diagnostics only if they can be versioned honestly.
- [x] Add stronger critical-point diagnostics only if their semantics are explicit and testable.
- [x] Keep any Level-C bridge outputs separate from the initial `v21` explore packet family.

**Acceptance**
- Any future Level-C work is clearly staged as a new, harder target rather than backfilled into Level-A / Level-B outputs.

---

## **10) Delivery Artifacts and Development Trace**

- [x] Create a dedicated Paper-21 experimentation log once implementation starts.
- [x] Emit reproducible smoke artifacts for each completed wave.
- [x] Keep output manifests/hash discipline consistent with earlier papers.
- [x] Record each material decision/reversal with:
  - date,
  - rationale,
  - alternatives considered,
  - evidence paths.
- [x] Require artifact/test references before checking off any item in this checklist.

**Acceptance**
- Paper-21 implementation progress is auditable in the same style as Papers 19A and 20A.

---

## **11) Priority Order and Phaseable Delivery**

**First-wave blockers**

- [x] schema drift and contractual type validation.
- [x] explicit small compatibility smoke suite.
- [x] claim-lane CI enforcement.
- [x] spark-forcing provenance hardening.
- [x] explicit `v21` provenance fields including semantic provenance lock.
- [x] runner parameterization / direct migration blockers.

**Second-wave hardening**

- [x] `level_b_split_config_v1.json`, fail-closed Level-B diagnostics, and provenance echo.
- [x] coherence conservation / projection observability.
- [x] full schema drift checks on consumed shapes.

**Nice-to-add if low-friction**

- [x] performance baseline smoke.
- [x] naming-debt note for legacy `run_v19_*` entrypoints.

---

## 12) Implementation Gotchas

This should be a short “common ways this branch can go wrong” section. The most important gotchas, based on the current 21A structure, are:

* **Identity-distinct but semantically ambiguous outputs**
  `sim_family="v21"` may be present, yet summaries or report text can still make the run read like certified spark/split evidence. This is why the semantic-lock smoke must cover summary surfaces, not just metadata. 

* **Contract-compatible in appearance, not in consumed shape**
  A field can keep the same name and nominal type while changing list/dict/scalar shape or meaning enough to break consumers silently. Your compatibility contract already recognizes this; the gotcha section should name it explicitly because it is an implementation trap, not just a schema issue.

* **Explicit forcing added, but not actually ablatable**
  It is easy to emit `spark_proxy_direct_force_scale` and still have hidden same-step forcing through another path, default, or fused logic branch. The gotcha is “parameterized” versus truly isolated/ablatable. 

* **Direct and indirect feedback remain entangled**
  If same-step proxy forcing and next-step identity-mediated feedback are still mixed operationally, later interpretation becomes muddy even if the code technically passes smoke. 21A already points toward separating these surfaces where practical; this deserves a gotcha callout. 

* **Level-B instrumentation quietly becomes event language**
  Two-lobe persistence, pinch metrics, or asymmetry metrics can easily become described as “split event” evidence unless the wording and field names are locked down.

* **Runner migration succeeds locally but leaves hidden hardcoded `v19` paths elsewhere**
  The main obvious blocker is known, but the broader gotcha is partial parameterization that leaves one consumer or helper script still implicitly pinned to `simulation-v19-cuda.py`.

* **Explore outputs leak into claim directories by path habit, not policy intent**
  This is especially likely when reusing old producer names and old output roots. 21A covers the boundary, but the gotcha section should make the operational risk explicit.

* **Conservation diagnostics are emitted but not interpreted consistently**
  Adding `coherence_conservation_error` helps, but if projection/restoration logging is inconsistent, later analysis will treat the signal as comparable when it may not be. 

## 13) Implementation Watchlist

This should be a “keep checking throughout the branch” section. Not blockers by themselves, but things that should remain visible in logs/reviews.

Recommended watchlist:

* Does every authoritative artifact preserve explicit `v21` identity?
* Are any summary/report outputs drifting into Level-C wording?
* Are old consumer-facing names being changed unnecessarily in wave 1?
* Are any new fields sounding certified, event-like, or theorem-level?
* Is `spark_proxy_direct_force_scale` present, resolved, and actually controlling behavior?
* Can direct and indirect spark-related feedback be inspected separately?
* Are Paper-20 consumers still loading `v21` packets without patch-local hacks?
* Are explore-output roots cleanly segregated from claim roots?
* Are Level-B reports always tied to `level_b_split_config_v1.json` identity?
* Are conservation/projection logs present whenever restoration occurs?
* Is performance on the small benchmark still within tolerated envelope?
* Is naming debt around `run_v19_*` staying temporary rather than spreading?

The watchlist should be short and operational. Think of it as the list you reread before merging each patch wave.

## 14) First-Wave Acceptance Criteria (Consolidated)

You already have section-level acceptance and initial exit criteria, but I would still add one **single consolidated checklist** for wave 1 closure. That makes closeout much easier.

I would phrase it as:

* `simulation-v21-cuda.py` exists and runs as an identity-distinct fork.
* authoritative runtime metadata emits:

  * `sim_family="v21"`
  * script identity fields
  * semantic provenance fields
* Paper-20 compatibility smoke suite passes on a small `v21` packet.
* required stages, keys, types, and consumed shapes are preserved on the declared compatibility surface.
* `v20_section6c_perturb_tranche.py` accepts `--sim-script`.
* no required migration entrypoint remains hardcoded to `simulation-v19-cuda.py`.
* same-step spark forcing is explicit, resolved, and ablatable.
* no hidden same-step forcing survives without provenance.
* `v21` outputs remain explore-only and fail claim-lane boundary checks if routed incorrectly.
* summaries/reports do not use formal spark / basin-birth / attractor-count language without certification artifacts.
* Level-A observability is improved relative to `v19`.
* Level-B scaffolding exists in fail-closed form, even if strong cases are still rare.
* any emitted Level-B reporting loads and echoes `level_b_split_config_v1.json`.
* claim-surface snapshots before/after show no drift in the sealed `v19` lane.
* smoke artifacts and decision trace are recorded in the experimentation log.

That section would give you a true “stop/go” closeout list instead of making readers reconstruct acceptance from multiple sections.


## **Initial Exit Criteria**

The initial Paper-21 migration wave is complete only when all of the following are true:

- [x] `simulation-v21-cuda.py` exists as an identity-distinct fork.
- [x] Paper-20 consumer compatibility is demonstrated on a small `v21` packet.
- [x] same-step spark forcing is explicit and ablatable.
- [x] semantic provenance is explicit and machine-checkable:
  - `spark_semantics = "proxy_instability"`,
  - `split_semantics = "none" | "level_b_effective"`.
- [x] Level-A observability is improved without claim drift.
- [x] Level-B diagnostic scaffolding exists, even if effective split remains rare.
- [x] any emitted Level-B reporting loads `level_b_split_config_v1.json` and echoes it in provenance.
- [x] the `v19` claim lane remains sealed and unchanged.

Until those conditions are met, Paper-21 remains in migration/compatibility mode rather than mature `v21` exploration mode.
