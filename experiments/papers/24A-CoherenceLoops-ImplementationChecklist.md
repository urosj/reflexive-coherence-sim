# **Coherence Loops Search Implementation Checklist (Paper-24A)**

Date: 2026-03-31

Companion to:
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/papers/23-BasinSplitValidation-GapAndPlan.md`
- `experiments/papers/23A-BasinSplitValidation-ImplementationChecklist.md`
- `experiments/papers/23D-BasinSplitValidation-ExperimentationLog.md`
- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`
- `experiments/papers/22D-NormalFormWitness-ExperimentationLog.md`
- `experiments/papers/14-ExperienceReadback-GapAndPlan.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`

Program scope:
- Execute Paper-24 as a dual-purpose program:
  - scientific search for organized coherent-loop regimes,
  - repository-facing methodology for how RC space is explored and extended.
- Preserve P22/P23 truth discipline while expanding search breadth.
- Keep all outputs explore-only, non-promotional, fail-closed, and reproducible.

---

## **Step 1 — P24 Foundation Lock (Dual Purpose + Inheritance)**

- [x] Encode dual purpose in P24 framing:
  - scientific regime discovery,
  - reusable RC-space exploration methodology.
- [x] Pin authoritative inherited P22/P23 roots in P24 text.
- [x] Pin authority ordering in P24 text:
  - `P1d` authoritative,
  - `P1e-v3` projection/diagnostic,
  - `P1viz` non-override sidecar.
- [x] Pin strict daughter-separation truth gate in P24 text:
  - `P1d` separated class,
  - `division_like_audit_status=division_like_separation_supported`.
- [x] Pin adapt-envelope baseline distinction in P24 text:
  - adapt3 decisive execute daughter-pairs `disruption_dominant`,
  - adapt50 decisive execute daughter-pairs `mixed_with_disruption`.
- [x] Pin reconstruction-tier startup requirement in P24 text:
  - `core`, `closure`, `extended`.
- [x] Add explicit plateau-contract synchronization note in P24 text.

Acceptance:
- P24 narrative contracts are explicit, code-aligned, and traceable to existing roots.

---

## **Step 2 — Campaign Contract Package (P24A Core Artifacts)**

- [x] Create P24 campaign contract artifact:
  - `experiments/policies/p24/p24_campaign_contract_v1.json`.
- [x] Create P24 phase taxonomy contract artifact:
  - `experiments/policies/p24/p24_phase_taxonomy_contract_v1.json`.
- [x] Create P24 verdict contract artifact:
  - `experiments/policies/p24/p24_search_verdict_contract_v1.json`.
- [x] Create P24 determinism/rerun contract artifact:
  - `experiments/policies/p24/p24_determinism_rerun_contract_v1.json`.
- [x] Create P24 visualization contract artifact:
  - `experiments/policies/p24/p24_visualization_contract_v1.json`.
- [x] Create P24 experimentation-log/reconstruction contract artifact:
  - `experiments/policies/p24/p24_log_reconstruction_contract_v1.json`.
- [x] Create per-stage gate metrics contract artifact:
  - `experiments/policies/p24/p24_stage_gate_contract_v1.json`.
- [x] Create control/comparator package contract artifact:
  - `experiments/policies/p24/p24_control_comparator_contract_v1.json`.
- [x] Create search budget / expansion-stop contract artifact:
  - `experiments/policies/p24/p24_search_budget_contract_v1.json`.
- [x] Create canonical windows/checkpoints contract artifact:
  - `experiments/policies/p24/p24_window_checkpoint_contract_v1.json`.
- [x] Create redistribution operational contract artifact:
  - `experiments/policies/p24/p24_redistribution_contract_v1.json`.
- [x] Create policy id bundle + lock bundle:
  - `experiments/policies/p24/p24_policy_ids_v1.json`,
  - `experiments/policies/p24/p24_policy_bundle_v1.json`.
- [x] Require educational contract fields in every Step-2 artifact:
  - `purpose`,
  - `intent`,
  - `educational_notes.why_this_exists`,
  - `educational_notes.how_to_use`,
  - `educational_notes.what_not_to_do`.

Acceptance:
- P24 contracts are machine-readable, versioned, tied to explicit policy ids, and self-explanatory for new contributors.

---

## **Step 3 — Stage Entry/Exit Metrics Contract**

- [x] Define per-stage required upstream fields in `p24_stage_gate_contract_v1.json`.
- [x] Define per-stage pass predicates:
  - Stage-A growth pass,
  - Stage-B maturation pass,
  - Stage-C differentiation pass,
  - Stage-D bifurcation activation pass,
  - Stage-E redistribution outcome pass,
  - Stage-F persistence/autonomy candidate pass.
- [x] Define per-stage downgrade predicates and reason-code enums.
- [x] Define per-stage insufficient-evidence predicates and reason-code enums.
- [x] Define required evaluation horizons/windows per stage.
- [x] Define required rerun count and rerun stability criteria before stage promotion.
- [x] Add canonical field-derivation bindings for all stage required fields:
  - direct source mapping or explicit derivation rule id per field.
- [x] Add preflight cross-contract checks for:
  - window/checkpoint id synchronization,
  - redistribution class enum synchronization,
  - campaign horizon compatibility with stage windows.

Acceptance:
- Stage promotion is contract-driven, machine-auditable, and non-informal.

---

## **Step 4 — Control and Comparator Package**

- [x] Require baseline split-neutral comparator per campaign.
- [x] Require at least one prior-band neighbor-failure comparator per promoted candidate.
- [x] Require adapt3-vs-adapt50 paired comparator when both envelopes are in scope.
- [x] Emit per-stage candidate-vs-nearby-miss comparison rows.
- [x] Emit comparator package summary:
  - selected controls,
  - matched conditions,
  - interpretation deltas.
- [x] Pin minimum comparator set required before "interesting candidate" status:
  - always required: `baseline_neutral`, `neighbor_failure`, `candidate_vs_near_miss`,
  - additionally required when both envelopes in scope: `adapt_pair`.
- [x] Enforce comparator parity rules with explicit allowed differences:
  - same startup packet where required,
  - same tier where required,
  - same policy bundle where required,
  - family-specific allowed differences only.
- [x] Wire comparator emission requirements across surfaces:
  - stage rows,
  - verdict rows,
  - campaign summary,
  - manifest.

Acceptance:
- P24 explains why a regime works by contrast, not only that it appears positive.

---

## **Step 5 — Search Budget and Expansion-Stop Contract**

Implementation intent (must be explicit in runtime/docs outputs):

* search budget is a bound on exploratory drift, not only a compute cap,
* widening must be bounded, reason-coded, and comparator-aware,
* stop/rollback/freeze/close decisions must be emitted as first-class artifacts,
* search governance decisions are methodological evidence, not hidden runner internals.

- [x] Define max expansion radius per axis family in `p24_search_budget_contract_v1.json`.
- [x] Define max simultaneous free axes per execution wave.
- [x] Define promotion requirement before search-width increase.
- [x] Define explicit stop conditions for unproductive expansion.
- [x] Define rollback rule to last stable prior band.
- [x] Define branch exhaustion and band-freeze conditions:
  - branch close conditions,
  - freeze-for-deep-study conditions.
- [x] Define anti-drift stop-force rule:
  - when stop triggers, action must be deepen, rollback, freeze, or close (never continue widening).
- [x] Emit expansion trace fields per run:
  - expansion radius,
  - free-axis count,
  - stop/rollback trigger reason.
- [x] Add expansion trace and branch summary output schemas:
  - `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_branch_summary_schema_v1.json`.
- [x] Add minimum expansion trace fixture:
  - `experiments/configs/p24_search_budget_trace_minimum_v1.json`.
- [x] Require search-governance lineage in summaries/manifests/logs:
  - prior-band entry/exit status and reason,
  - expansion-step and branch-status timeline,
  - stop-force action (`deepen`/`rollback`/`freeze`/`close`) with explicit reason codes.

## Search budget and expansion-stop enforcement

- [x] Search budget is defined per branch:
  - registered prior band or declared off-prior start,
  - allowed expansion radius,
  - maximum simultaneously freed axes,
  - required comparator package for widened branches.
- [x] Controlled expansion emits first-class governance fields:
  - `expansion_step_index`,
  - `inside_prior_band_flag`,
  - `prior_band_exit_reason_code`,
  - branch/source lineage,
  - comparator linkage.
- [x] Expansion-stop rules are enforced:
  - widening stops at configured radius,
  - repeated downgrade or insufficient-evidence outcomes trigger stop or rollback,
  - promising candidates freeze for confirmation instead of widening further,
  - exhausted branches emit explicit exhaustion state.
- [x] Search-governance decisions are logged and reconstructable:
  - stop reason code,
  - rollback target if any,
  - branch exhausted flag,
  - frozen-candidate flag if applicable.
- [x] Search-budget traces are retained as first-class campaign artifacts and included in summaries/manifests/logs.

Enforcement acceptance:

* Search widening, stopping, rollback, exhaustion, and freezing are machine-auditable and cannot occur only as informal narrative choices.

Baseline acceptance:
- Controlled expansion is operationally bounded and cannot drift into unconstrained sweeps.

---

## **Step 6 — Canonical Windows and Checkpoints**

- [x] Pin canonical window ids and exact selection logic in `p24_window_checkpoint_contract_v1.json`:
  - `growth_window`,
  - `maturation_window`,
  - `differentiation_window`,
  - `bifurcation_onset_window`,
  - `redistribution_window`,
  - `persistence_window`.
- [x] Pin canonical checkpoint ids and mandatory stage checkpoint mapping:
  - `pre_growth`,
  - `mature_parent`,
  - `pre_bifurcation`,
  - `immediate_post_bifurcation`,
  - `late_redistribution`,
  - `persistence_tail`.
- [x] Pin fallback behavior when canonical window is unavailable:
  - fail-closed,
  - emit `insufficient_evidence`,
  - emit window-unavailable reason code,
  - forbid ad-hoc substitute windows.
- [x] Pin stage-gate correspondence:
  - one canonical window per stage,
  - required checkpoint ids per stage synchronized with stage-gate contract.
- [x] Pin visualization correspondence:
  - canonical window/checkpoint ids required in P24 panel contract,
  - window-to-panel checkpoint mapping explicit.
- [x] Pin cross-envelope comparability rules:
  - same window ids,
  - same checkpoint ids,
  - same selection policy,
  - no mixed window profiles.
- [x] Require coverage reporting and schema lock:
  - `p24_window_checkpoint_coverage_report_v1.json` required campaign output,
  - `experiments/schemas/p24/p24_window_checkpoint_coverage_report_schema_v1.json`,
  - `experiments/configs/p24_window_checkpoint_coverage_minimum_v1.json`.
- [x] Require parity checks in audit runner:
  - schema enum parity (stage/verdict/comparator rows),
  - stage-map parity,
  - coverage/report parity,
  - cross-envelope comparability flag.

Acceptance:
- If two campaigns claim the same stage, they are compared on the same canonical temporal slices with explicit coverage evidence.

---

## **Step 7 — Runtime Enum and Mapping Lock**

- [x] Use exact `P1d` runtime topology enums in P24 runtime-facing outputs:
  - `single_basin_compact`,
  - `single_basin_rough`,
  - `connected_multi_center_basin`,
  - `subbasin_cluster_within_single_support`,
  - `connected_two_lobe`,
  - `necked_preseparation`,
  - `two_basin_separated_transient`,
  - `two_basin_separated_persistent`,
  - `persistent_with_remerge_late`.
- [x] Use exact `P1f-b` panel statuses in P24 runtime-facing outputs:
  - `all_agree`,
  - `mixed`,
  - `mixed_with_disruption`,
  - `disruption_dominant`,
  - `competitive_mixed`.
- [x] Lock runtime enum sets in policy artifact:
  - `experiments/policies/p24/p24_runtime_enum_lock_v1.json`.
- [x] Define one explicit mapping table artifact:
  - `experiments/policies/p24/p24_runtime_enum_mapping_v1.json`,
  - no silent synonym drift.
- [x] Require mapping-table hash emission in verdict/summaries/manifests:
  - `mapping_table_hash_or_none` in verdict rows,
  - `runtime_enum_mapping_table_hashes` in campaign summary and manifest.
- [x] Lock enum-bearing schema fields:
  - `runtime_enum_values.p1d_topology_class` enum-locked,
  - `runtime_enum_values.p1f_panel_status` enum-locked,
  - `runtime_enum_values.division_like_separation_audit_status` enum-locked.

Acceptance:
- P24 taxonomy/verdict language is enum-stable and audit-safe.

---

## **Step 8 — Truth-Gate and Downgrade Enforcement**

- [x] Implement P24 truth-gate helper for daughter-separation candidate claims:
  - requires `P1d` separated class at decisive or promoted evaluation rows,
  - requires `division_like_audit_status=division_like_separation_supported`.
- [x] Reference truth-gate helper directly in verdict derivation payload:
  - `truth_gate_helper_rule_id` required in verdict rows,
  - `truth_gate_evaluation` required in verdict rows.
- [x] Enforce mandatory downgrades:
  - `connected_multi_center_basin` blocks daughter-separation claims,
  - transient+remerge downgrades,
  - one-daughter-fragment downgrades autonomy,
  - rerun fragility downgrades candidate class.
- [x] Emit explicit fail/downgrade reason codes in P24 per-run verdict rows:
  - `downgrade_reason_codes` schema-required (verdict rows).
- [x] Make candidate promotion impossible without audit gate:
  - verdict schema enforces truth-gate pass for ladder classes `L5/L6/L7`.
- [x] Pin deterministic downgrade precedence:
  - `downgrade_precedence_rule_id` required in verdict rows,
  - precedence order declared in verdict contract and checked in audit.
- [x] Forbid any P1viz-only promotion path.
- [x] Reflect decisive/promoted wording in fixtures:
  - `truth_gate_evaluation.evaluation_row_scope=decisive_or_promoted_rows` in verdict minimum fixture.

Acceptance:
- P24 cannot overcall division-like separation through morphology or visualization alone.

---

## **Step 9 — P14/P18/P19 Prior Registry and Axis-I Seeding**

- [x] Create prior registry artifact:
  - `experiments/configs/p24_axis1_prior_registry_v1.json`.
- [x] Populate registry with:
  - P14 read-back efficacy priors,
  - P18 mechanism-lens sweep coordinates,
  - P19 scale-free guard/severity constraints.
- [x] Implement prior-band seeding policy:
  - Stage-A/B start inside registered prior bands,
  - expansion outside bands only by controlled step rules.
- [x] Emit per-run prior provenance:
  - `prior_source_ids`,
  - `expansion_step_index`,
  - `inside_prior_band_flag`,
  - `prior_band_exit_reason_code`.
- [x] Bind search-budget to prior registry directly:
  - `prior_registry_reference.registry_policy_id=p24_axis1_prior_registry_v1`,
  - selected prior band must exist in registry,
  - forbid duplicated band ranges outside registry.

Acceptance:
- Axis-I search begins from explicit priors instead of cold-start random sweeps.

---

## **Step 10 — P24 Runner Spine (Stage-Disciplined)**

- [x] Add minimum emitted row fixtures before runner coding:
  - `experiments/configs/p24_stage_row_minimum_examples_v1.json` (A..F examples).
- [x] Implement Stage-A/B runner (growth+maturation):
  - `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`.
- [x] Implement Stage-C/D runner (differentiation+bifurcation activation):
  - `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`.
- [x] Implement Stage-E runner (redistribution outcome):
  - `experiments/scripts/p24_stage_e_redistribution_runner.py`.
- [x] Implement Stage-F runner (strong persistence/autonomy candidate checks):
  - `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`.
- [x] Implement integrated campaign wrapper (legacy/manual-chain diagnostic path):
  - `experiments/scripts/run_p24_campaign_from_p23.sh`.
  - authority note:
    - retained for probe/diagnostic orchestration,
    - authoritative/default P24 execution entrypoint is `experiments/scripts/run_p24_governed_campaign.py` in campaign mode (see 24B/24C).
- [x] Enforce stage-to-stage entry gates:
  - no Stage-D without Stage-C pass,
  - no Stage-E without Stage-D candidate,
  - no Stage-F without Stage-E redistribution-success candidate.

Acceptance:
- P24 execution is stage-structured, deterministic, and gate-enforced.

---

## **Step 10A — Stage A/B Completion Hardening (Beyond Minimal Spine)**

- [x] Replace placeholder startup fixture with campaign startup packet contract artifact:
  - `p24_campaign_startup_packet_v1.json` as primary input to runner.
- [x] Enforce startup packet parity with upstream evidence roots:
  - validate `upstream_summary_hashes` against referenced summary files,
  - fail-closed on hash mismatch.
- [x] Remove Stage A/B placeholder comparator rows:
  - consume real comparator artifacts when available,
  - emit explicit `insufficient_evidence`/reason codes when comparator evidence is missing.
- [x] Replace fixed expansion trace defaults with campaign-provided expansion context:
  - require `axis_radius_by_family`,
  - require `free_axis_count`,
  - enforce profile limits from `p24_search_budget_contract_v1.json`.
- [x] Implement Stage A/B rerun-determinism check in runner path:
  - compare canonicalized row digests across reruns per stage contract.
- [x] Add multi-unit Stage A/B support in one run:
  - handle `cell1`/`cell4`,
  - handle `prepare`/`execute`,
  - emit per-unit verdict rows deterministically ordered.
- [x] Add envelope-paired Stage A/B campaign proof:
  - run matched `adapt3`/`adapt50` units,
  - verify canonical window/checkpoint comparability reporting.
- [x] Tighten parent-quality near-miss retention in Stage A/B output rows:
  - select observed near-miss rows from the same artifact bundle when available,
  - emit threshold-margin deltas (`a_pass_margin_min`, `b_pass_margin_min`, `b_fragility_buffer_min`) in comparator rows,
  - carry near-miss linkage fields into rejected-regime retention rows.
- [x] Close strict near-miss reconstructability gap in comparator rows:
  - emit `near_miss_selection_rule_id`,
  - emit `delta_metrics.near_miss_selection_score`,
  - emit `delta_metrics.near_miss_selection_score_components`.
- [x] Confirm growth/maturation metrics are not proof-run-shaped:
  - run multi-case matrix across both envelopes and both cells,
  - emit matrix summary report with per-envelope status counts and metric ranges.
- [x] Add explicit partial-run fail-closed path tests for Stage A/B:
  - A pass + B blocked/insufficient,
  - preflight failure,
  - missing upstream fields.
- [x] Add runner README usage contract:
  - required inputs,
  - output pack semantics,
  - reason-code behavior,
  - common failure modes.
- [x] Add smoke wrapper for reproducible Stage A/B invocation:
  - `experiments/scripts/run_p24_stage_ab_smoke.sh`.

Acceptance:
- Stage A/B runner moves from minimal proof spine to production-ready campaign component with real comparator/search context, verified provenance, and rerun-stable multi-unit output.

---

## **Step 10B — Stage C/D Completion Hardening (Beyond Minimal Spine)**

- [x] Replace heuristic Stage-C differentiation derivation with contract-pinned field bindings:
  - document exact source fields and derivation rule ids for:
    - `internal_differentiation_flag`,
    - `primitive_ridge_count`,
    - `primitive_valley_channel_count`,
    - `differentiation_persistence_steps`.
- [x] Replace Stage-D split-semantic summary proxy with campaign-bound activation evidence source:
  - pin source path/policy in runner args and emitted provenance,
  - fail-closed when activation source is missing or mismatched.
- [x] Remove placeholder C/D comparator deltas:
  - consume real candidate-vs-nearby-miss rows when available,
  - emit `insufficient_evidence` with explicit reason codes when comparator context is absent.
- [x] Add multi-unit Stage C/D support in one run:
  - `cell1`/`cell4`,
  - `prepare`/`execute`,
  - deterministic per-unit stage and verdict ordering.
- [x] Add envelope-paired Stage C/D proof:
  - matched `adapt3`/`adapt50` runs,
  - canonical window/checkpoint parity report present and compared.
- [x] Implement Stage C/D rerun determinism checks in runner path:
  - canonical row-digest equality across reruns for both stages.
- [x] Add explicit partial-run fail-closed path tests for C/D:
  - `C pass + D blocked`,
  - `C insufficient + D blocked`,
  - preflight startup mismatch.
- [x] Add runner README usage contract:
  - required inputs and provenance assumptions,
  - C/D-specific failure modes and reason-code semantics.
- [x] Add reproducible C/D smoke wrapper:
  - `experiments/scripts/run_p24_stage_cd_smoke.sh`.

Acceptance:
- Stage C/D runner moves from minimal proof spine to production-ready stage component with pinned derivations, real comparator context, rerun stability checks, and multi-unit parity evidence.

---

## **Step 10C — Stage E Completion Hardening (Beyond Minimal Spine)**

- [x] Replace Stage-E support-retention fallback with contract-pinned derivation coverage:
  - ensure `post_split_support_retained_fraction` is derived from policy-pinned observer surfaces per window,
  - emit explicit insufficiency reason when required source slices are absent.
- [x] Replace Stage-E comparator placeholder deltas with emitted comparator evidence rows:
  - consume real candidate-vs-nearby-miss comparisons,
  - fail-closed with explicit reason codes when comparator evidence is missing.
- [x] Add multi-unit Stage-E support in one run:
  - `cell1`/`cell4`,
  - `prepare`/`execute`,
  - deterministic per-unit Stage-E ordering.
- [x] Add envelope-paired Stage-E proof:
  - matched `adapt3`/`adapt50` Stage-E runs,
  - explicit redistribution-class parity/difference report.
- [x] Implement Stage-E rerun determinism checks in runner path:
  - canonical row-digest equality across reruns for Stage-E rows and verdict rows.
- [x] Add explicit partial-run fail-closed tests for Stage-E:
  - `D pass + E insufficient`,
  - `D pass + E downgrade`,
  - `D non-pass + E blocked`.
- [x] Add runner README usage contract:
  - required Stage-D dependency input,
  - redistribution evidence assumptions,
  - Stage-E reason-code semantics.
- [x] Add reproducible Stage-E smoke wrapper:
  - `experiments/scripts/run_p24_stage_e_smoke.sh`.

Acceptance:
- Stage-E runner moves from minimal proof spine to production-ready redistribution component with pinned derivations, comparator-backed deltas, rerun stability checks, and multi-unit envelope parity coverage.

---

## **Step 10D — Stage F Completion Hardening (Beyond Minimal Spine)**

- [x] Replace Stage-F daughter-independence heuristic blend with contract-pinned derivation coverage:
  - document exact source fields and derivation rule ids for `daughter_independence_score`,
  - emit explicit insufficiency reason when daughter-localization inputs are missing/ambiguous.
- [x] Require Stage-F to consume and cross-check Stage-E handoff surfaces:
  - `redistribution_class`,
  - `insufficient_evidence_flag`,
  - `reason_codes`,
  - `derivation_rule_ids`,
  - `interaction_rule_ids`,
  - `row_digest`,
  - fail-closed on any mismatch between decision row and Stage-E stage-summary rollup.
- [x] Replace Stage-F comparator placeholder deltas with emitted comparator evidence rows:
  - consume real candidate-vs-nearby-miss comparisons for persistence/autonomy metrics,
  - fail-closed with explicit reason codes when comparator evidence is missing.
- [x] Add multi-unit Stage-F support in one run:
  - `cell1`/`cell4`,
  - `prepare`/`execute`,
  - deterministic per-unit Stage-F ordering.
- [x] Add envelope-paired Stage-F proof:
  - matched `adapt3`/`adapt50` Stage-F runs,
  - explicit persistence/autonomy parity-difference report.
- [x] Implement Stage-F rerun determinism checks in runner path:
  - canonical row-digest equality across reruns for Stage-F and verdict rows.
- [x] Add explicit partial-run fail-closed tests for Stage-F:
  - `E pass + F insufficient`,
  - `E pass + F downgrade`,
  - `E non-pass + F blocked`.
- [x] Add runner README usage contract:
  - required Stage-E dependencies and handoff semantics,
  - persistence/autonomy evidence assumptions,
  - Stage-F reason-code semantics.
- [x] Add reproducible Stage-F smoke wrapper:
  - `experiments/scripts/run_p24_stage_f_smoke.sh`.

Acceptance:
- Stage-F runner moves from minimal proof spine to production-ready persistence/autonomy component with contract-pinned handoff checks, rerun stability, and multi-unit envelope parity evidence.

---

## **Step 11 — Reconstruction-Tier Startup and Provenance Discipline**

- [x] Require P24 startup references to state selected P23 tier package:
  - `core`, `closure`, or `extended`.
- [x] Require `extended` as default startup tier for full P24 campaigns.
- [x] Emit startup lineage block in every P24 summary:
  - source P22 roots,
  - source P23 roots,
  - tier id,
  - policy bundle hashes.
- [x] Implement preflight validator:
  - fails when required upstream summaries are missing,
  - fails when upstream checks `all_pass != true`,
  - fails when startup packet hash/policy-id lineage mismatches pinned campaign startup package.
- [x] Emit campaign startup snapshot packet:
  - `p24_campaign_startup_packet_v1.json`,
  - includes inherited root ids, upstream summary hashes, selected cells/cases, selected envelopes, selected tier, selected prior band, selected comparator package, policy bundle hash.
- [x] Full-completion follow-ons:
  - [x] Require explicit upstream summary path list in startup packet (forbid implicit summary auto-discovery).
  - [x] Emit startup parity report artifact:
    - resolved summary paths,
    - computed hashes,
    - all-pass checks per root.
  - [x] Add tier-specific upstream requirements:
    - `core`/`closure`/`extended` must each define required root classes and fail-closed checks.
  - [x] Add startup replay helper:
    - one command/script that re-validates startup packet lineage against current roots before any stage runner call.

Acceptance:
- Every P24 run is reproducibly anchored to explicit upstream evidence roots.

---

## **Step 12 — Visualization and Non-Override Contract**

- [x] Reuse/extend P1viz checkpoint panels for P24 stage diagnostics.
- [x] Keep panel captions explicit:
  - `P1d=<...>`,
  - `P1e-v3=<...>`,
  - `cmp=agreement|disagree`.
- [x] Add stage overlays (A..F) as diagnostic annotations only.
- [x] Emit P24 visualization summary with non-override attestation.
- [x] Full-completion follow-ons:
  - [x] Generate actual P24 checkpoint panels for canonical windows/checkpoints (not summary-only attestation).
  - [x] Emit panel manifest in visualization summary:
    - image paths,
    - checkpoint ids,
    - stage overlay ids.
  - [x] Add explicit disagreement panel set:
    - `P1d` vs `P1e-v3` disagreement rows surfaced as dedicated diagnostics.
  - [x] Add visualization parity checks across `adapt3`/`adapt50` comparison bundles.

Acceptance:
- Visual outputs improve interpretability without changing truth ownership.

---

## **Step 13 — Experimentation Log as First-Class Artifact**

- [x] Create P24 experimentation log:
  - `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`.
- [x] Enforce per-session minimum log payload:
  - goal,
  - changed files,
  - exact commands,
  - outcomes,
  - failed attempts/reversals,
  - persistent evidence paths.
- [x] Require claim-to-root traceability in every interpretation update.
- [x] Require explicit downgrade rationale logging when candidate status changes.
- [x] Full-completion follow-ons:
  - [x] Add automated log lint/check script enforcing required sections and traceability fields per session.
  - [x] Add manifest/hash existence checks for all logged persistent artifact paths.
  - [x] Require stage/verdict reason-code excerpts in each run log entry (not only file references).
  - [x] Add reconstruction drill:
    - periodic replay of one logged session into regenerated outputs/hashes.

Acceptance:
- P24 log stream is sufficient for independent reconstruction and interpretation audit.

---

## **Step 14 — Negative-Result Retention Contract**

- [x] Require rejected-regime registry artifact:
  - `p24_rejected_regimes_v1.jsonl`.
- [x] Require rejection reason-code enum and evidence-root references.
- [x] Require near-miss retention classes:
  - near-miss parent regimes,
  - near-miss daughter-separation regimes.
- [x] Require per-wave negative-result summaries:
  - why rejected,
  - what constraint failed,
  - whether rejected regime informs next expansion boundary.
- [x] Full-completion follow-ons:
  - [x] Retain all near-miss rows per wave (not single representative placeholder row).
  - [x] Emit rejection linkage to comparator package and stage-gate rule ids for each retained rejection.
  - [x] Enforce branch-level negative summary:
    - counts by rejection class/reason,
    - boundary update decision (`deepen`/`rollback`/`freeze`/`close`).
  - [x] Add audit check that expansion decisions reference retained negative-result evidence.

Acceptance:
- Failed searches remain reusable evidence, not discarded exploratory noise.

---

## **Step 15 — Schemas and Output Pack**

- [x] Add P24 schemas:
  - `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`,
  - `experiments/schemas/p24/p24_stage_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_manifest_schema_v1.json`.
- [x] Add comparator output schemas:
  - `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_comparator_package_summary_schema_v1.json`.
- [x] Add search-budget output schemas:
  - `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_branch_summary_schema_v1.json`.
- [x] Validate minimum fixtures against schemas:
  - `experiments/configs/p24_stage_row_minimum_examples_v1.json` -> `p24_stage_rows_schema_v1.json`,
  - `experiments/configs/p24_verdict_row_minimum_examples_v1.json` -> `p24_verdict_rows_schema_v1.json`.
- [x] Emit canonical outputs per campaign:
  - `p24_campaign_summary_v1.json`,
  - `p24_stage_rows_v1.jsonl`,
  - `p24_verdict_rows_v1.jsonl`,
  - `p24_manifest_v1.json`,
  - `file_hashes.sha256`.
- [x] Emit per-envelope and per-cell summaries as required buckets (no silent omission).

Acceptance:
- P24 output surface is deterministic, schema-pinned, and machine-consumable.

---

## **Step 16 — Derived Verdict Provenance Contract**

- [x] Require verdict derivation provenance fields in `p24_verdict_rows_v1.jsonl`:
  - authoritative source fields used,
  - runtime enum values used,
  - mapping-table version/hash (when mapping is active),
  - verdict derivation rule id,
  - downgrade chain (if any).
- [x] Run round-trip derivation smoke check:
  - startup packet -> stage rows -> triggered rules/reason codes -> verdict row -> campaign summary -> manifest linkage,
  - verify re-derivation reproduces verdict class.
- [x] Require deterministic verdict re-derivation check from provenance payload.

Acceptance:
- Campaign-level ladder verdicts are fully reconstructable from emitted provenance.

---

## **Step 17 — Redistribution Operational Contract**

- [x] Define redistribution input surfaces in `p24_redistribution_contract_v1.json`:
  - topology (`P1d` classes + `division_like_audit_status`),
  - persistence/remerge channels,
  - reinforcement panel statuses (`P1f-b`),
  - identity/basin-area sidecars where applicable.
- [x] Define class-separation predicates:
  - collapse-dominant,
  - fragmentation-dominant,
  - mixed-with-disruption,
  - redistribution-success,
  - daughter-supported redistribution.
- [x] Define insufficient-evidence conditions distinct from negative verdicts.
- [x] Define explicit interaction rules between reinforcement panel status and topology/persistence evidence.
- [x] Emit redistribution decision rows with:
  - class,
  - insufficient-evidence flag,
  - reason codes,
  - source fields used.
- [x] Pin Stage-F handoff semantics to redistribution decision-row surface:
  - Stage-F must consume Stage-E decision-row fields (`class`, `insufficient-evidence`, `reason/derivation/interaction`, `row_digest`),
  - Stage-F must not locally re-derive redistribution class outside Step-17 contract.

Acceptance:
- Redistribution interpretations are operationally pinned, non-rhetorical, and auditable.

---

## **Step 18 — Plateau Vocabulary Synchronization Closure**

- [x] Resolve P23 policy drift for plateau in primitive-composition contract:
  - either update `p23_policy_bundle_v1.json` primitive vocabulary,
  - or ship explicit P24-side authority note with hash pin and migration plan.
- [x] Add one closure check in P24 preflight:
  - fail if plateau authority source is ambiguous.

Acceptance:
- Plateau primitive semantics are contract-clear for P24 campaigns.

---

## **Step 19 — P24A Acceptance and Closeout Criteria**

- [x] Dual-purpose framing is implemented in runtime/docs outputs (scientific + methodological).
- [x] Stage A..F runner spine exists and passes deterministic rerun checks.
- [x] Stage gate metrics contract is enforced for all stage promotions.
- [x] Control/comparator package is emitted for promoted candidates.
- [x] Search budget/expansion-stop rules are enforced and logged.
- [x] Canonical windows/checkpoints are emitted across stage summaries.
- [x] Truth-gate/downgrade enforcement prevents overclaiming.
- [x] Prior registry (P14/P18/P19) drives initial exploration coordinates.
- [x] Reconstruction-tier startup discipline is enforced and emitted.
- [x] Experimentation-log contract is active and followed.
- [x] Negative-result retention is active and evidence-linked.
- [x] Derived verdict provenance is complete and re-derivable.
- [x] Redistribution operational contract is active and evidence-auditable.
- [x] Plateau contract ambiguity is resolved.
- [x] P24 outputs remain explore-only, non-promotional, fail-closed.

Final acceptance:
- Paper 24 is executable as both:
  - a disciplined organized-loop search program, and
  - a reusable methodology showing how RC space is explored and extended.
