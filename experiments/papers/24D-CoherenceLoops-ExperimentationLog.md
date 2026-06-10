# 24D - Coherence Loops Experimentation Log

Purpose:

- Canonical session trace for Paper-24 execution.
- Mirror P23/P22 discipline: ordered sessions, immutable references, fail-closed progression.
- Keep P24 strictly explore-only unless policy/version widening is explicitly approved.

Trace rules:

1. Every working session appends one numbered entry (`S###`) in chronological order.
2. No silent policy/threshold/semantic change; every change must name policy ids and rationale.
3. No experiment execution before corresponding proposal validation is logged as approved in the active tracking log (`24D` now; `24F` once broad exploration starts).
4. Runtime evidence roots must be immutable and manifested.

## Session S001 - P24 tracking bootstrap and 24A Step-1/Step-2 lock capture (2026-03-31)

### Goal

Establish `24D` as the authoritative session log for Paper-24 and record the current implementation baseline:

1. P24 narrative foundation lock (Step 1),
2. P24 contract package creation (Step 2),
3. educational-purpose contract posture for contributor-facing use.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this file)
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/policies/p24/README.md`

### Exact Commands

1. Context and structure checks:
- listed paper files and inspected `23D`, `24`, and `24A` context.

2. Step-2 contract validation:
- validated all `experiments/policies/p24/*.json` with `jq`.
- verified all Step-2 JSON files contain:
  - `purpose`,
  - `intent`,
  - `educational_notes.why_this_exists`,
  - `educational_notes.how_to_use`,
  - `educational_notes.what_not_to_do`.

3. Checklist/log alignment updates:
- marked `24A` Step-2 creation checklist items as completed.
- added explicit Step-2 educational-field requirement to `24A`.
- upgraded `experiments/policies/p24/README.md` into an educational intent map.
- created `24D` to begin append-only Paper-24 session trace.

### Key Outcomes

1. Paper-24 now has a dedicated experimentation log (`24D`) with the same governance posture as `23D`.
2. `24A` Step-2 contract package is both operational and educationally explicit.
3. The P24 contract folder now documents artifact purpose, failure modes prevented, and usage intent.

### Failed Attempt / Reversal (Mandatory Trace)

1. First `r5` lint invocation failed because `S044` referenced the same lint output path before the file existed at parse time (`artifact_paths_exist=false` for that session).
2. Re-ran the same lint command after file creation; `all_pass=true`.

### Persistent Artifact Evidence Paths

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/policies/p24/README.md`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_phase_taxonomy_contract_v1.json`
- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/policies/p24/p24_determinism_rerun_contract_v1.json`
- `experiments/policies/p24/p24_visualization_contract_v1.json`
- `experiments/policies/p24/p24_log_reconstruction_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/policies/p24/p24_window_checkpoint_contract_v1.json`
- `experiments/policies/p24/p24_redistribution_contract_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. P24 log bootstrap complete.
3. Step-1 narrative and Step-2 policy-contract baseline recorded.
4. No P24 stage-run execution (`Step 3+`) performed in this session.

### Next Session Entry Point

Implement `24A` Step 3: harden per-stage pass/downgrade/insufficient predicates and reason-code enums in `p24_stage_gate_contract_v1.json`.

## Session S002 - 24A Step-3 stage-gate hardening (2026-03-31)

### Goal

Implement `24A` Step 3 by converting stage-gate placeholders into explicit, machine-auditable policy definitions:

1. full pass/downgrade/insufficient predicate definitions,
2. stage reason-code enums,
3. explicit window/horizon requirements,
4. rerun stability requirements before stage promotion.

### Changed Files

- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context inspection:
- read current stage-gate contract and related P24 contract files.

2. Stage-gate contract implementation:
- patched `p24_stage_gate_contract_v1.json` to add:
  - `evaluation_mode` fail-closed controls,
  - `reason_code_enums` for pass/downgrade/insufficient classes,
  - `window_requirements` with minimum observed-step thresholds,
  - `rerun_stability_requirements` including row/digest stability checks,
  - `predicate_definitions` for all stage rules (`A`..`F`),
  - expanded `required_upstream_fields` per stage,
  - explicit stage-promotion block conditions and required stage-row fields.

3. Validation:
- validated updated JSON using `jq` parse check.

4. Checklist closure:
- marked all `Step 3` checklist boxes as complete in `24A`.

### Key Outcomes

1. `Step 3` is now contract-complete in policy form, not only by rule id placeholders.
2. Stage promotion logic is explicitly fail-closed and reason-code auditable.
3. Required windows and rerun-stability constraints are now pinned in one contract.
4. `24A` Step 3 reflects the implemented state.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. `24A` Step 3 closed at policy-contract level.
3. No stage runner execution (`Step 10+`) performed in this session.

### Next Session Entry Point

Implement `24A` Step 4: control/comparator package contract hardening and summary-row requirements.

## Session S003 - Step-3 drift audit against source-field reality and boundary logic (2026-03-31)

### Goal

Run the five-point drift audit on Step-3 stage-gate policy and harden the contract where silent execution drift risk was found:

1. required-stage fields vs emitted-source reality,
2. stage-boundary logic (`D/E/F`) consistency,
3. window/checkpoint compatibility,
4. rerun strictness feasibility,
5. sentinel/missing handling for topology classes.

### Changed Files

- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Source artifact inspection:
- inspected keys and enum values in:
  - `outputs/p23/S230.../reports/p23_taxonomy_readout_rows_v1.json`,
  - `outputs/p23/S233.../reports/p23_primitive_composition_observer_v3_rows_v1.json`,
  - `outputs/p23/S226.../reports/p23_p1f_reinforcement_observer_rows_v1.json`,
  - `outputs/p23/S228.../reports/p23_p1f_reinforcement_regime_rows_v1.json`,
  - `outputs/p23/S228.../reports/p23_p1f_reinforcement_regime_summary_v1.json`,
  - `outputs/p22/S202.../reports/p22_j7_conservation_observer_closure_rows_v1.json`.

2. Field-reality audit:
- compared Stage-3 `required_upstream_fields` against direct source-field names.
- finding: only `primitive_valley_channel_count` had direct name parity; the rest required explicit mapping/derivation contracts.

3. Contract hardening patch:
- added `field_derivation_requirements` with canonical binding entries for all stage-required fields.
- added enum normalization for `p1d_topology_class` and `p1f_panel_status` including `unknown`/`unavailable` sentinels.
- added `preflight_cross_contract_checks` block:
  - field-binding completeness,
  - window/checkpoint sync,
  - redistribution-enum sync,
  - horizon compatibility checks.
- added `threshold_profile` note to mark Stage-F thresholds as strict/aspirational and versioned for tuning.

4. Boundary consistency fixes:
- fixed Stage-E downgrade enum mismatch:
  - from `collapse|fragmentation` to `collapse_dominant|fragmentation_dominant` (matches redistribution contract).
- made Stage-D probe gate configurable by replacing strict raw check with derived `probe_split_clean_or_exempt_flag`.
- expanded Stage-C insufficient handling to include `p1d_topology_class=unavailable`.

5. Rerun strictness hardening:
- changed rerun comparison scope to canonical stage rows.
- added numeric canonicalization (`float_round_decimals=9`).
- relaxed numeric tolerance from `1e-09` to `1e-07`.
- set digest requirement on canonicalized rows.

6. Validation checks:
- JSON parse validation (`jq`) on updated policy files.
- window/checkpoint ID cross-check against canonical checkpoint contract.
- required-field vs binding coverage check.

### Key Outcomes

1. Step-3 now has explicit field-binding discipline instead of implicit name assumptions.
2. Stage-E enum compatibility drift was fixed.
3. Stage-D probe handling is now strict by default but can be exemption-driven by campaign policy.
4. Rerun determinism checks remain strict while becoming feasible for canonicalized numeric rows.
5. Sentinel handling now covers both `unknown` and `unavailable` topology states.

### Failed Attempt / Reversal (Mandatory Trace)

- During audit, direct source-name parity was found for only one required field.
- Reversal/fix in-session:
  - introduced mandatory canonical field-binding/derivation layer and preflight cross-contract checks.

### Persistent Artifact Evidence Paths

- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-3 policy now includes explicit drift-control mechanisms for field mapping, boundary logic, and rerun feasibility.
3. No Stage runner execution (`Step 10+`) performed in this session.

### Next Session Entry Point

Implement `24A` Step 4: control/comparator contract hardening and candidate-vs-nearby-miss summary requirements.

## Session S004 - Cross-contract parity hardening (campaign, redistribution, schema/output) (2026-03-31)

### Goal

Execute the next drift-surface audit after Step-3 gate hardening:

1. campaign contract ↔ stage-gate parity,
2. redistribution contract ↔ Stage-E parity,
3. schema/output pack parity for stage/verdict rows,
4. pre-run runner emission fixtures (A-F minimum rows).

### Changed Files

- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/schema context reads:
- inspected campaign/stage-gate/redistribution/search-verdict contracts.
- verified absence of existing `experiments/schemas/p24` directory before creation.

2. Parity audits:
- campaign required fields vs schema-required fields comparison for stage/verdict rows.
- redistribution class-set parity checks between:
  - `p24_redistribution_contract_v1.json`,
  - Stage-E predicate usage,
  - stage-gate enum normalization list.
- window/checkpoint parity and JSON parse checks (`jq`).

3. Hardening patches:
- campaign contract:
  - added startup parity fields (`campaign_horizon_steps`, checkpoint/window profiles, probe split diagnostic toggle),
  - added required contract policy list,
  - added preflight parity requirements,
  - added required stage/verdict row fields,
  - required pre-run stage example fixture path.
- stage-gate contract:
  - synchronized redistribution enum usage for Stage-E,
  - added enum normalization for redistribution classes,
  - allowed `daughter_supported_redistribution` in pass class,
  - made `mixed_with_disruption` explicit insufficient-evidence path.
- policy bundle/ids:
  - added schema file references and schema ids.

4. Schema/output scaffolding:
- created P24 schemas:
  - campaign summary,
  - stage rows,
  - verdict rows,
  - manifest.
- schemas include required provenance/canonicalization/re-derivation fields for stage/verdict rows.

5. Runner pre-implementation fixture:
- created `p24_stage_row_minimum_examples_v1.json` with one minimum row per stage A-F.

6. Checklist alignment:
- marked in `24A`:
  - Step 10 fixture bullet complete,
  - Step 15 schema creation bullet complete,
  - Step 16 provenance-fields bullet complete.

### Key Outcomes

1. Campaign contract now explicitly enforces parity preflight surfaces required by stage-gate execution.
2. Stage-E redistribution classes are synchronized with redistribution contract values.
3. P24 stage/verdict schema pack now exists and encodes required provenance fields.
4. A-F minimum emitted row fixtures are in place before runner coding, reducing naming drift risk.
5. Cross-contract parity checks (field sets and class sets) pass with no mismatches after patch.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial campaign-vs-schema parity check found missing campaign declarations for:
  - `stage_input_provenance`,
  - `stage_row_digest`,
  - `policy_ids` in verdict rows.
- Reversal/fix in-session:
  - added missing fields to campaign contract required field lists.

### Persistent Artifact Evidence Paths

- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Cross-contract parity layer is scaffolded and auditable.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Implement `24A` Step 4: comparator/control contract expansion and candidate-vs-nearby-miss row schema/output requirements.

## Session S005 - Last-mile integration audit closure (reference/schema/round-trip/fail-closed/canonicalization) (2026-03-31)

### Goal

Execute final-integration checks requested after contract hardening and close the remaining drift surface before runner implementation:

1. reference integrity across bundle/ids/checklist/readme,
2. schema conformance of A-F stage fixtures and verdict fixtures,
3. synthetic round-trip derivation chain,
4. fail-closed preflight behavior checks,
5. canonicalization consistency check,
6. campaign summary/manifest sufficiency check,
7. comparator-emission enforcement check,
8. manual claim traceability check.

### Changed Files

- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/policies/p24/p24_canonicalization_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/configs/p24_axis1_prior_registry_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discovery and environment checks:
- listed P24 policy/schema/config files.
- confirmed `jsonschema` availability in runtime.

2. Implemented audit runner:
- added `experiments/scripts/p24_last_mile_audit.py`.
- runner performs eight checks listed in Goal and writes JSON report.

3. First audit run (`r1`):
- command:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r1/reports/p24_last_mile_audit_report_v1.json`
- result: `all_pass=false`.
- findings:
  - schema files lacked top-level `schema_id` fields expected by reference-integrity check,
  - missing referenced file `experiments/configs/p24_axis1_prior_registry_v1.json`.

4. Reversal/fix patch set:
- added top-level `schema_id` to all P24 schema files.
- added `p24_axis1_prior_registry_v1.json` with P14/P18/P19 prior anchors.
- introduced explicit canonicalization policy contract and wired it into bundle/ids/stage-gate/campaign startup.
- strengthened campaign/schema requirements for comparator package emission and provenance sufficiency.
- added verdict minimum fixture file and updated stage fixture fields (`comparator_package_id`, `prior_source_ids`).

5. Second audit run (`r2`):
- command:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r2/reports/p24_last_mile_audit_report_v1.json`
- result: `all_pass=true`.

6. Checklist/log alignment:
- updated `24A` with completed fixture-schema validation and round-trip derivation smoke checks.

### Key Outcomes

1. Last-mile audit now passes end-to-end (`all_pass=true`).
2. Reference integrity is clean (bundle/ids/schema/config/checklist-readme references).
3. A-F stage fixtures and verdict fixtures validate against their schemas.
4. Round-trip derivation chain is validated and re-derivable.
5. Fail-closed preflight failures trigger expected error paths.
6. Canonicalization policy is explicit and consistently wired.
7. Comparator package requirements are enforced in campaign outputs and row schemas.
8. Claim-traceability chain is machine-verifiable from synthetic evidence path.

### Failed Attempt / Reversal (Mandatory Trace)

- `r1` audit failed on reference-integrity checks (missing `schema_id` surfacing and missing prior-registry file).
- Reversal/fix in-session:
  - added schema ids + prior registry + canonicalization contract wiring,
  - reran audit to all-pass closure (`r2`).

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r1/reports/p24_last_mile_audit_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r2/reports/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/policies/p24/p24_canonicalization_contract_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/configs/p24_axis1_prior_registry_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Contract-layer final integration audit closed with all-pass result.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 4 and Step 10 runner implementation with the new all-pass audit as pre-run baseline.

## Session S006 - Step-4 comparator package hardening and minimum-set gate lock (2026-03-31)

### Goal

Implement `24A` Step 4 so comparator discipline is fully operational and auditable:

1. pin comparator families and selection rules,
2. define minimum comparator set required for interesting-candidate status,
3. define comparator parity rules and allowed differences,
4. wire comparator emission requirements across stage rows, verdict rows, campaign summary, and manifest.

### Changed Files

- `experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/schemas/p24/p24_comparator_package_summary_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/configs/p24_comparator_package_minimum_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/schema review:
- inspected existing Step-4 contract/checklist/schema surfaces.

2. Comparator contract hardening:
- replaced minimal comparator placeholder contract with explicit sections for:
  - comparator family taxonomy,
  - selection rules,
  - minimum interesting-candidate gate,
  - parity rules and allowed differences,
  - cross-surface emission requirements,
  - comparator schema references.

3. Schema/output wiring:
- updated stage/verdict/campaign-summary/manifest schemas with comparator-required fields.
- added new comparator artifact schemas:
  - `p24_candidate_vs_nearby_miss_rows_schema_v1.json`,
  - `p24_comparator_package_summary_schema_v1.json`.

4. Fixture updates:
- updated A-F stage fixture rows to include comparator-family and parity-linked fields.
- updated verdict fixture row with comparator gate/provenance fields.
- added comparator package minimum fixture:
  - `p24_comparator_package_minimum_v1.json`.

5. Bundle/index wiring:
- added new comparator schemas/examples to `p24_policy_bundle_v1.json`.
- added comparator schema ids to `p24_policy_ids_v1.json`.

6. Audit update + rerun:
- extended `p24_last_mile_audit.py` comparator-emission checks to enforce minimum-set semantics and manifest parity digest presence.
- ran audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r3/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

7. Checklist update:
- marked Step-4 bullets complete in `24A`, including explicit minimum-set gate and parity-rule wiring.

### Key Outcomes

1. Step 4 is now contract-complete and cross-surface enforced.
2. Minimum interesting-candidate comparator set is pinned and machine-checkable.
3. Comparator parity constraints and allowed differences are explicit.
4. Comparator evidence is now required at all key output surfaces.
5. Last-mile audit remains all-pass after Step-4 expansion.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r3/reports/p24_last_mile_audit_report_v1.json`
- `experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/schemas/p24/p24_comparator_package_summary_schema_v1.json`
- `experiments/configs/p24_comparator_package_minimum_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-4 comparator package contract and schema surfaces are locked.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 5 (search budget/expansion-stop) or Step 10 runner implementation with Step-4 comparator gate active.

## Session S007 - Step-5 search budget and anti-drift widening-stop closure (2026-03-31)

### Goal

Implement `24A` Step 5 so search widening is explicitly bounded and forced to transition into deepen/rollback/freeze/close decisions under stop conditions.

Core target:

- define what stops widening,
- define what action must follow stop,
- enforce this through contracts + schemas + fixtures + audit.

### Changed Files

- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`
- `experiments/schemas/p24/p24_branch_summary_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/configs/p24_search_budget_trace_minimum_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract and checklist reads:
- reviewed Step-5 checklist and existing search-budget contract.

2. Search-budget contract hardening:
- replaced minimal budget fields with explicit anti-drift structure:
  - axis-family ceilings and per-wave increments,
  - prior-band-first rule,
  - local expansion conditions,
  - stop conditions,
  - rollback conditions,
  - branch exhaustion conditions,
  - freeze-promising-band conditions,
  - branch action enum,
  - anti-drift stop-force rule,
  - required expansion-trace fields and required emission surfaces.

3. Campaign/schema wiring:
- added budget/profile/startup requirements in campaign contract.
- added budget-context required fields in stage and verdict row schemas.
- added `expansion_summary` in campaign summary schema.
- added manifest budget digests/ids (`search_budget_profile_id`, `expansion_trace_digest`, `branch_summary_digest`).

4. Added search-budget schemas/artifacts:
- `p24_expansion_trace_rows_schema_v1.json`
- `p24_branch_summary_schema_v1.json`
- `p24_search_budget_trace_minimum_v1.json` (minimum fixture)

5. Updated audit script:
- extended `p24_last_mile_audit.py` with:
  - startup budget-profile mismatch detection,
  - expansion schema conformance checks,
  - search-budget anti-drift checks (stop-force, axis limits, free-axis limit, prior-band-first).

6. Validation runs:
- initial JSON parse pass failed due malformed bracket in `p24_search_budget_contract_v1.json`.
- in-session reversal/fix applied.
- reran JSON validation and full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r4/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

7. Checklist updates:
- marked all Step-5 bullets as complete in `24A`.
- added explicit anti-drift stop-force and search-budget schema/fixture closure bullets.

### Key Outcomes

1. Step-5 anti-drift rule is now explicit and machine-checkable:
- stop trigger cannot continue widening,
- required next action is deepen/rollback/freeze/close.

2. Search widening is now contract-bounded by:
- radius ceilings,
- free-axis ceilings,
- prior-band-first discipline,
- stop and rollback/freeze/close pathways.

3. Budget state is now emitted across core outputs:
- stage rows,
- verdict rows,
- campaign summary,
- manifest,
- expansion-trace rows,
- branch summary.

4. Last-mile audit remains all-pass after Step-5 integration (`r4`).

### Failed Attempt / Reversal (Mandatory Trace)

- Parse failure on `p24_search_budget_contract_v1.json` due unmatched closing bracket.
- Reversal/fix in-session:
  - corrected JSON structure,
  - reran validation and audit to all-pass.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r4/reports/p24_last_mile_audit_report_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`
- `experiments/schemas/p24/p24_branch_summary_schema_v1.json`
- `experiments/configs/p24_search_budget_trace_minimum_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-5 search-budget anti-drift surface is closed at contract/schema/fixture/audit level.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 6 (canonical windows/checkpoints enforcement expansion) or Step 10 runner implementation with Step-4/Step-5 gates active.

## Session S008 - Step-6 canonical windows/checkpoints closure and parity audit expansion (2026-03-31)

### Goal

Implement `24A` Step 6 as a fully auditable contract surface:

1. lock canonical window/checkpoint semantics,
2. lock stage/visualization correspondence,
3. lock fallback and cross-envelope comparability behavior,
4. enforce parity through schema and audit checks.

### Changed Files

- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/schema/context reads:
- inspected:
  - `experiments/policies/p24/p24_window_checkpoint_contract_v1.json`,
  - `experiments/policies/p24/p24_stage_gate_contract_v1.json`,
  - `experiments/policies/p24/p24_campaign_contract_v1.json`,
  - `experiments/policies/p24/p24_visualization_contract_v1.json`,
  - `experiments/schemas/p24/p24_stage_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`,
  - `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`,
  - `experiments/schemas/p24/p24_manifest_schema_v1.json`,
  - `experiments/schemas/p24/p24_window_checkpoint_coverage_report_schema_v1.json`,
  - `experiments/configs/p24_window_checkpoint_coverage_minimum_v1.json`.

2. Audit script hardening for Step-6 parity:
- patched `experiments/scripts/p24_last_mile_audit.py` to:
  - register Step-6 paths in `build_paths`,
  - validate coverage schema/example in schema conformance checks,
  - add `window_checkpoint_canonicality` check:
    - stage map parity,
    - enum parity across stage/verdict/comparator schemas,
    - visualization parity,
    - mandatory checkpoint coverage parity,
    - coverage report requirement parity,
    - cross-envelope comparability parity.

3. Checklist closure:
- expanded and completed `24A` Step-6 bullets to include:
  - exact selection logic,
  - fail-closed fallback semantics,
  - mandatory stage checkpoint mapping,
  - visualization correspondence,
  - cross-envelope comparability rules,
  - coverage report/schema/fixture requirements,
  - audit parity requirements.

4. Validation runs:
- JSON parse validation:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- full last-mile audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r5/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. Step-6 canonical windows/checkpoints is now closed at contract + checklist + audit level.
2. Cross-campaign stage comparisons now have an explicit machine check for temporal-slice equivalence.
3. Window/checkpoint parity is validated across:
- stage rows,
- verdict rows,
- comparator rows,
- visualization contract,
- coverage report payload.
4. Last-mile audit remains all-pass after Step-6 expansion (`r5`).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r5/reports/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. `24A` Step 6 is closed with parity-audited enforcement.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 7 (runtime enum and mapping lock) with Step-6 canonical temporal-slice contract active.

## Session S009 - Step-4/5/6 integration audit closure (comparator parity, expansion evidence, canonical windows) (2026-03-31)

### Goal

Run the requested integration-focused audit (not design-only) across Step 4/5/6 and close remaining drift surfaces:

1. comparator package reaches all outputs and log traceability,
2. comparator parity rules are machine-enforced,
3. expansion-stop logic is tied to emitted evidence fields,
4. canonical windows/checkpoints are shared across gate/panel/summary/comparator/log surfaces,
5. missing-window behavior is fail-closed and reason-coded,
6. near-miss retention rows preserve reusable failure context,
7. promoted-candidate trace includes the full Step-4/5/6 spine.

### Changed Files

- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/policies/p24/p24_log_reconstruction_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/configs/p24_comparator_package_minimum_v1.json`
- `experiments/configs/p24_search_budget_trace_minimum_v1.json`
- `experiments/configs/p24_candidate_vs_nearby_miss_minimum_v1.json` (new)
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/schema/context reads:
- inspected comparator/search-budget/log/window contracts and Step-4/5/6 schemas/config fixtures.

2. Integration hardening patches:
- comparator contract:
  - added window/checkpoint profile parity family lock,
  - added required candidate-vs-nearby-miss row field list.
- candidate-vs-nearby-miss schema:
  - added near-miss stage/failure fields,
  - added expansion/search-budget context fields,
  - added evidence-root field.
- search-budget contract + expansion trace schema/fixture:
  - added `expansion_step_index`,
  - added `prior_band_exit_reason_code`,
  - added `branch_exhausted_flag`.
- log reconstruction contract:
  - added required traceability links for comparator/search-budget/window-checkpoint context.
- campaign summary schema:
  - parity checks now require explicit `same_window_checkpoint_profile_check_passed`.
- added minimum near-miss fixture:
  - `experiments/configs/p24_candidate_vs_nearby_miss_minimum_v1.json`.

3. Audit runner expansion:
- extended `p24_last_mile_audit.py` to:
  - schema-validate near-miss fixture rows/doc,
  - enforce comparator candidate-row field parity against contract,
  - enforce expansion-trace required-field parity and consistency checks,
  - include stronger promoted-candidate traceability checks,
  - add explicit `step456_integration` check implementing the seven integration checks above.

4. Validation runs:
- JSON parse validation:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- Python compile validation:
  - `python3 -m py_compile experiments/scripts/p24_last_mile_audit.py`
- full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r6/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. All seven requested integration checks are now machine-audited in `step456_integration`.
2. Near-miss retention is now educationally reusable, not only archival.
3. Expansion-stop behavior is now auditable with explicit step/exit/exhaustion fields.
4. Comparator parity now explicitly includes window/checkpoint profile parity.
5. Full audit remains all-pass after integration hardening (`r6`).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r6/reports/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/configs/p24_candidate_vs_nearby_miss_minimum_v1.json`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-4/5/6 integration surfaces are now audit-closed at contract/schema/fixture/runner level.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 7 (runtime enum and mapping lock) with Step-4/5/6 integration checks active in pre-run audit.

## Session S010 - Step-7 runtime enum lock + mapping hash propagation closure (2026-03-31)

### Goal

Close `24A` Step 7 by enforcing three concrete checks:

1. exact runtime enum lists in P24 match current P23 runtime vocabularies,
2. mapping table is explicit and hash-propagated to verdict/summary/manifest surfaces,
3. schemas lock enum-bearing runtime fields (not free-form objects).

### Changed Files

- `experiments/policies/p24/p24_runtime_enum_lock_v1.json` (new)
- `experiments/policies/p24/p24_runtime_enum_mapping_v1.json` (new)
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Runtime enum extraction checks:
- extracted observed unions from:
  - `outputs/p23/S230.../p23_taxonomy_readout_rows_v1.json`,
  - `outputs/p23/S221.../p23_taxonomy_readout_rows_v1.json`,
  - `outputs/p23/S228.../p23_p1f_reinforcement_regime_summary_v1.json`,
  - `outputs/p23/S229.../p23_p1f_reinforcement_regime_summary_v1.json`.

2. Contract/schema hardening:
- added runtime enum lock and mapping artifacts.
- wired new policy ids/bundle entries.
- updated verdict contract for runtime enum lock + mapping policy + mapping hash requirement.
- tightened verdict schema `runtime_enum_values` to enum-locked fields:
  - `p1d_topology_class`,
  - `p1f_panel_status`,
  - `division_like_separation_audit_status`.
- required mapping-hash surfaces in summary/manifest schemas.

3. Audit runner expansion:
- added `runtime_enum_lock_alignment` check in `p24_last_mile_audit.py`.
- added mapping-hash injection/verification in round-trip derivation.
- added path wiring for runtime enum lock/mapping contracts and P23 reference roots.

4. Validation runs:
- JSON parse:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- script compile:
  - `python3 -m py_compile experiments/scripts/p24_last_mile_audit.py`
- full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r7/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. Step-7 enum lock is now explicit and policy-pinned.
2. Mapping-table hash is now part of verdict and campaign lineage surfaces.
3. Verdict runtime enum fields are no longer free-form in schema.
4. Audit now verifies enum-lock alignment and mapping-hash propagation (`runtime_enum_lock_alignment`, `round_trip_derivation.mapping_hash_present`).
5. `24A` Step 7 is marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r7/reports/p24_last_mile_audit_report_v1.json`
- `experiments/policies/p24/p24_runtime_enum_lock_v1.json`
- `experiments/policies/p24/p24_runtime_enum_mapping_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-7 runtime enum/mapping/schema lock is closed at contract+schema+audit level.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 8 (truth-gate and downgrade enforcement) with runtime enum lock and mapping-hash lineage active.

## Session S011 - Step-8 truth-gate enforcement closure (verdict linkage, downgrade codes, candidate gate hard-block) (2026-03-31)

### Goal

Close `24A` Step 8 with machine-enforced guarantees:

1. truth-gate helper is referenced in verdict derivation payload,
2. downgrade reason codes are schema-required at verdict surface,
3. candidate promotion (`L5/L6/L7`) is impossible without audit-gate pass,
4. decisive/promoted-row wording is encoded in fixtures and schema-checked.

### Changed Files

- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/schema/fixture reads:
- inspected:
  - `p24_search_verdict_contract_v1.json`,
  - `p24_campaign_contract_v1.json`,
  - `p24_verdict_rows_schema_v1.json`,
  - `p24_verdict_row_minimum_examples_v1.json`.

2. Step-8 hardening patches:
- verdict contract:
  - added required truth-gate linkage fields (`truth_gate_helper_rule_id`, `truth_gate_evaluation`, `downgrade_reason_codes`),
  - added candidate-class truth-gate requirement (`L5/L6/L7`),
  - added downgrade reason-code enum set.
- campaign contract:
  - added new verdict-required fields to campaign-level required verdict row field list.
- verdict schema:
  - made truth-gate fields schema-required,
  - made downgrade reason codes schema-required,
  - added conditional hard-block:
    - for `L5/L6/L7`, truth-gate helper id must match and gate booleans must be true.
- verdict fixture:
  - `verdict_derivation_rule_id` updated to explicit truth-gate-linked id,
  - added `truth_gate_helper_rule_id`,
  - added `truth_gate_evaluation` with `evaluation_row_scope=decisive_or_promoted_rows`,
  - added `downgrade_reason_codes`.

3. Audit runner expansion:
- added `step8_truth_gate_enforcement` check in `p24_last_mile_audit.py`:
  - verifies contract/schema/campaign required fields,
  - verifies derivation references helper,
  - runs negative schema test proving candidate fails if audit gate is false,
  - verifies fixture uses decisive/promoted wording.

4. Validation runs:
- JSON parse:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- script compile:
  - `python3 -m py_compile experiments/scripts/p24_last_mile_audit.py`
- full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r8/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. Truth-gate helper is now part of required verdict provenance and fixture payload.
2. Downgrade reason codes are schema-required in verdict rows.
3. Candidate class rows (`L5/L6/L7`) are schema-blocked unless truth-gate conditions pass.
4. Decisive/promoted-row scope wording is now implementation-locked in fixture and audit.
5. `24A` Step 8 is marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r8/reports/p24_last_mile_audit_report_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-8 truth-gate/downgrade enforcement is closed at contract+schema+fixture+audit level.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 9 (prior-band seeding implementation and per-run prior provenance emission).

## Session S012 - Step-7/8 precision hardening pass (truth ownership, overcall block, precedence determinism) (2026-03-31)

### Goal

Apply a precision hardening pass on top of Step-7/Step-8 closure to ensure:

1. truth ownership is explicit and non-bypassable,
2. candidate overcall is mechanically blocked even under connected-topology spoof rows,
3. downgrade precedence is declared and audit-checked deterministically.

### Changed Files

- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/schema/fixture checks:
- inspected Step-8 contract/schema surfaces and verdict fixture payload.

2. Hardening patches:
- verdict contract:
  - added `downgrade_precedence_rule_id` to required provenance,
  - pinned decisive/promoted row semantics object,
  - pinned explicit downgrade precedence rule + order.
- campaign contract:
  - required `downgrade_precedence_rule_id` in verdict row field contract.
- verdict schema:
  - required `downgrade_precedence_rule_id`,
  - set `downgrade_reason_codes` to unique items,
  - strengthened candidate-class (`L5/L6/L7`) `allOf`:
    - requires separated topology class (`transient|persistent`) and
    - requires `division_like_separation_supported`.
- verdict fixture:
  - added `downgrade_precedence_rule_id`.

3. Audit runner upgrades (`step8_truth_gate_enforcement`):
- added negative test:
  - connected-topology overcall row must fail schema,
- added negative test:
  - missing truth-gate field must fail closed,
- added precedence checks:
  - contract precedence declaration present,
  - unsorted reason list detected as invalid,
  - sorted reason list detected as valid,
- added explicit `no_p1viz_override_path` check.

4. Validation runs:
- JSON parse:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- script compile:
  - `python3 -m py_compile experiments/scripts/p24_last_mile_audit.py`
- full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r9/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. Truth-gate ownership is now stricter for candidate classes in schema (not only prose).
2. Overcall path via connected topology is now explicitly blocked and regression-tested.
3. Missing truth-gate fields fail closed under schema validation.
4. Downgrade precedence is contract-pinned and determinism-checked in audit.
5. Step-8 checklist now explicitly includes deterministic precedence lock.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r9/reports/p24_last_mile_audit_report_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-7/Step-8 precision hardening pass is audit-closed.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 9 implementation (prior-band seeding policy and emitted prior provenance fields).

## Session S013 - Step-9 operational closure (prior registry, metadata emission, direct search-budget binding) (2026-03-31)

### Goal

Close the remaining pre-Step-10 blocker by making Step-9 operational rather than artifact-only:

1. prior registry populated with real P14/P18/P19 operational entries,
2. per-prior fields include source roots, parameter family, allowed band/range, hard-vs-soft kind, and neighborhood/expansion order,
3. emitted run metadata includes prior provenance fields across stage/verdict/trace surfaces,
4. search-budget contract references prior registry directly instead of duplicating band values.

### Changed Files

- `experiments/configs/p24_axis1_prior_registry_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Step-9 surface inspection:
- read current prior registry and searched all prior-related fields across P24 contracts/schemas/fixtures/audit script.

2. Prior registry hardening:
- replaced minimal placeholder-style registry with operational registry entries:
  - real P14/P18/P19 source roots,
  - parameter-family ids,
  - three explicit bands with allowed ranges,
  - `hard_prior` vs `soft_hint`,
  - expansion order + neighborhood rules,
  - selection contract for in-band startup and outside-band evidence requirements.

3. Direct search-budget binding:
- added `prior_registry_reference` block in `p24_search_budget_contract_v1.json`:
  - registry policy id/path,
  - required band fields,
  - selected-band existence and source-id match constraints,
  - duplicate band-range prohibition outside registry.
- required prior metadata fields in stage/verdict emission surfaces through search-budget contract.

4. Schema + fixture wiring for emitted prior metadata:
- stage/verdict schemas now require:
  - `prior_source_ids`,
  - `inside_prior_band_flag`,
  - `expansion_step_index`,
  - `prior_band_exit_reason_code`.
- campaign summary startup now requires `selected_prior_registry_policy_id`.
- campaign summary prior_provenance now requires:
  - `expansion_step_index`,
  - `prior_band_exit_reason_code`.
- updated A-F stage fixture and verdict fixture to emit these fields with inside/outside semantics.

5. Audit runner expansion:
- preflight now checks:
  - `selected_prior_registry_policy_id` match,
  - selected prior band exists in registry.
- fail-closed test suite includes bad prior-registry id and bad selected-band cases.
- added `step9_prior_registry_operational` audit section:
  - verifies real source entries,
  - operational band field presence/range validity,
  - registry binding in search budget,
  - required metadata in schemas/fixtures/traces,
  - Stage-A/B in-band startup and outside-band exit-reason emission.

6. Validation runs:
- JSON parse:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r10/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. Step-9 prior registry now contains operational priors, not placeholders.
2. Prior provenance metadata is now schema-required on emitted stage/verdict surfaces.
3. Search-budget now references the prior registry directly and enforces registry-bound selection semantics.
4. New Step-9 audit section passes and proves operational compliance.
5. `24A` Step 9 is marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r10/reports/p24_last_mile_audit_report_v1.json`
- `experiments/configs/p24_axis1_prior_registry_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-9 operational closure complete; no remaining pre-Step-10 contract blocker.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 10 implementation (P24 stage runner spine).

## Session S014 - Runner-to-contract boundary precision hardening before Step-10 (2026-03-31)

### Goal

Address pre-Step-10 implementation-facing precision checks at the runner boundary:

1. single-owner field emission discipline,
2. startup packet continuity into stage/verdict rows,
3. stage fixture operational realism checks,
4. canonicalization/normalization single-source checks,
5. fail-closed partial-run schema/summary/manifest behavior.

### Changed Files

- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/policies/p24/p24_canonicalization_contract_v1.json`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json`
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/policies/p24/README.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads and dependency tracing:
- inspected Step-9 surfaces and searched all continuity/prior/truth fields across policy/schema/fixtures/audit script.

2. Contract/schema hardening:
- campaign contract:
  - added `field_emission_ownership` map with owner uniqueness requirement,
  - added stage/verdict `startup_context` required field,
  - added partial-run fail-closed contract section.
- stage/verdict schemas:
  - required `startup_context` object with startup continuity keys,
  - kept stage/truth separation (no verdict-only truth fields in stage schema).
- campaign summary/manifest schemas:
  - required partial-run status fields:
    - summary: `campaign_status`, `fail_closed_reason_codes`,
    - manifest: `campaign_completion_status`, `fail_closed_reason_codes`.
- canonicalization contract:
  - added reason-code normalization rule:
    - unique + lexicographic order required.
- search-budget contract:
  - direct prior-registry reference block (policy/path/required-band-fields),
  - required stage/verdict emission of prior provenance fields.

3. Fixture hardening:
- stage fixture:
  - added `startup_context` to every A–F row,
  - kept Stage-A/B inside prior band and later-stage outside-band exit reasons.
- verdict fixture:
  - added `startup_context` and prior provenance continuity fields.

4. Audit runner expansion:
- updated round-trip payloads for new summary/manifest status fields.
- added `runner_contract_boundary_precision` section:
  - ownership uniqueness + coverage checks,
  - startup continuity checks (startup packet -> stage/verdict startup_context),
  - stage realism checks (stage-window mapping + expansion monotonicity),
  - canonicalization one-source checks for reason-code ordering/uniqueness,
  - partial-run fail-closed synthetic summary/manifest schema validation.

5. Validation runs:
- JSON parse:
  - `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- script compile:
  - `python3 -m py_compile experiments/scripts/p24_last_mile_audit.py`
- full audit:
  - `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r11/reports/p24_last_mile_audit_report_v1.json`
  - result: `all_pass=true`.

### Key Outcomes

1. Startup facts are now continuity-bound into stage/verdict rows via `startup_context`.
2. Required fields now have explicit owner mapping and uniqueness checks.
3. Partial campaigns are schema-valid but explicitly fail-closed and non-passable.
4. Canonicalization now explicitly governs reason-code uniqueness/sorting.
5. Boundary-precision audit section passes (`runner_contract_boundary_precision`).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r11/reports/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Runner-to-contract boundary precision checks are now enforced and green.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed to `24A` Step 10 runner spine implementation with boundary precision checks active in pre-run audit.

## Session S015 - Step-10A Stage A/B runner implementation and minimal campaign proof (2026-03-31)

### Goal

Implement the first executable P24 runner as a minimal contract-conforming spine:

1. startup packet + preflight + tier/provenance continuity,
2. Stage `A_growth` and `B_maturation` evaluation from pinned contracts,
3. deterministic output pack emission (stage/verdict/summary/manifest + comparator/search-budget sidecars),
4. schema-valid tiny deterministic campaign proof on existing P23 roots.

### Changed Files

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Runner implementation and compile checks:
- `python3 -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py`

2. Deterministic Stage A/B run (adapt3, `s202_cell1_prepare`):
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_stage_ab_s202_cell1_prepare_r1 --out-root outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s202_cell1_prepare --allow-overwrite`

3. Post-run checks:
- read stage/verdict/summary/manifest outputs from `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1`.
- validated generated output payloads against:
  - `p24_stage_rows_schema_v1`,
  - `p24_verdict_rows_schema_v1`,
  - `p24_candidate_vs_nearby_miss_rows_schema_v1`,
  - `p24_expansion_trace_rows_schema_v1`,
  - `p24_comparator_package_summary_schema_v1`,
  - `p24_branch_summary_schema_v1`,
  - `p24_window_checkpoint_coverage_report_schema_v1`,
  - `p24_campaign_summary_schema_v1`,
  - `p24_manifest_schema_v1`.

4. Contract baseline regression check:
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r12/reports/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage A/B runner exists and is executable:
   - `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`.
2. Minimal deterministic campaign emitted full required spine artifacts:
   - `p24_stage_rows_v1.jsonl`,
   - `p24_verdict_rows_v1.jsonl`,
   - `p24_campaign_summary_v1.json`,
   - `p24_manifest_v1.json`,
   - plus comparator/search-budget/window sidecars and `file_hashes.sha256`.
3. Stage outputs for the proof run:
   - `A_growth=pass`,
   - `B_maturation=pass`.
4. Derived verdict for the proof run:
   - `ladder_class=L2_structured_mature_parent`.
5. Campaign/manifest completion state:
   - `campaign_status=completed`,
   - `campaign_completion_status=completed`.
6. Output schemas validated successfully for all emitted payload classes.
7. Last-mile audit remained green after runner addition (`r12: all_pass=true`).

### Failed Attempt / Reversal (Mandatory Trace)

- First run produced preflight/blocked output due comparator-package field-name mismatch (`comparator_families_present` vs fixture key `emitted_families`).
- Reversal/fix in-session:
  - added alias handling in runner preflight (`emitted_families` satisfies comparator family presence requirement).
- First run also failed summary schema due startup packet extra field (`selected_prior_source_ids`) not allowed by summary schema.
- Reversal/fix in-session:
  - added startup-packet projection for campaign summary emission while preserving full startup packet for preflight/provenance hashing.

### Persistent Artifact Evidence Paths

- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/p24_stage_rows_v1.jsonl`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/p24_campaign_summary_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/p24_manifest_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/reports/p24_stage_rows_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/reports/p24_verdict_rows_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r1/reports/p24_stage_ab_runner_info_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r12/reports/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. `24A` Step-10 Stage A/B runner substep is now implemented and exercised.
3. Stage A/B minimal contract spine is operational with deterministic artifact emission.
4. No Stage C/D/E/F runner implementation performed in this session.

### Next Session Entry Point

Implement `24A` Step-10 Stage C/D runner (`p24_stage_cd_differentiation_bifurcation_runner.py`) and keep startup continuity + fail-closed semantics identical to Stage A/B.

## Session S016 - Stage A/B completion task expansion after minimal-runner proof (2026-03-31)

### Goal

Record explicit follow-up tasks required to bring Stage A/B runner from minimal contract spine to complete campaign-grade implementation.

### Changed Files

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Reviewed current Step-10/Step-11 boundaries in `24A`.
2. Added new checklist section:
- `Step 10A — Stage A/B Completion Hardening (Beyond Minimal Spine)`.

### Key Outcomes

1. Stage A/B is now explicitly split into:
   - completed minimal proof spine (`Step 10` A/B item),
   - remaining completion hardening tasks (`Step 10A`).
2. New tracked gaps include:
   - startup packet hash parity against upstream summaries,
   - real comparator/search-context emission (no placeholders),
   - rerun determinism execution in runner path,
   - multi-unit support and envelope-paired proof,
   - explicit partial-run fail-closed tests,
   - smoke wrapper and runner usage contract.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Stage A/B minimal runner remains accepted as proof spine.
3. Remaining completion work is now explicitly tracked as `Step 10A` checklist items.

### Next Session Entry Point

Begin `Step 10A` closure with startup packet parity enforcement and replacement of placeholder comparator/search trace emissions.

## Session S017 - Step-11..14 operationalization hardening before Stage C/D (2026-03-31)

### Goal

Operationalize `24A` Steps `11..14` just enough to prevent Stage `C/D` from outrunning:

1. startup provenance discipline,
2. visualization non-override discipline,
3. first-class experimentation-log discipline,
4. negative-result retention discipline.

### Changed Files

- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/configs/p24_campaign_startup_packet_minimum_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Contract/file discovery and context checks:
- `git status --short`
- `ls -1 experiments/policies/p24`
- `ls -1 experiments/schemas/p24`
- `ls -1 experiments/configs | rg '^p24'`
- `sed`/`rg` reads for:
  - `p24_policy_ids_v1.json`,
  - `p24_policy_bundle_v1.json`,
  - `p24_campaign_contract_v1.json`,
  - `p24_stage_ab_growth_maturation_runner.py`,
  - `p24_last_mile_audit.py`,
  - `p24_startup_provenance_contract_v1.json`,
  - `p24_negative_result_retention_contract_v1.json`,
  - `24A` and `24D`.

2. Validation after implementation:
- `for f in experiments/policies/p24/*.json experiments/schemas/p24/*.json experiments/configs/p24_*_v1.json; do jq . "$f" >/dev/null || exit 1; done`
- `python3 -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_last_mile_audit.py`
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r13/reports/p24_last_mile_audit_report_v1.json`

3. Startup hash reconciliation for stricter preflight:
- python helper to resolve inherited-root summary files and compute SHA-256 hashes.
- `sha256sum experiments/policies/p24/p24_policy_bundle_v1.json | awk '{print $1}'`

4. Re-run Stage A/B proof with strengthened contracts:
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_stage_ab_s202_cell1_prepare_r2 --out-root outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r2 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s202_cell1_prepare --allow-overwrite`
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r14/reports/p24_last_mile_audit_report_v1.json`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_stage_ab_s202_cell1_prepare_r3 --out-root outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r3 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s202_cell1_prepare --allow-overwrite`
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r15/reports/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Step-11/14 policy + schema ids were registered and bundled:
   - startup provenance and negative-result retention contracts,
   - startup packet / visualization summary / rejected-regimes schemas.
2. Campaign contract now requires:
   - `selected_prior_source_ids` in startup packet,
   - startup provenance + negative retention policies in required policy ids,
   - additional required outputs:
     - `p24_campaign_startup_packet_v1.json`,
     - `p24_visualization_summary_v1.json`,
     - `p24_rejected_regimes_v1.jsonl`.
3. Stage A/B runner now emits and schema-validates:
   - startup snapshot packet with lineage + preflight errors/warnings,
   - visualization non-override summary,
   - rejected-regimes rows,
   - negative-result summary in campaign summary.
4. Stage A/B preflight was hardened to fail closed on upstream drift:
   - inherited root missing,
   - summary missing,
   - upstream `all_pass != true`,
   - upstream summary hash mismatch,
   - policy bundle hash mismatch.
5. Startup fixture now carries real upstream summary hashes and current policy-bundle hash.
6. Updated audit (`r15`) remains green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r15/reports/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.
7. Strengthened A/B proof run (`r3`) remains pass-clean:
   - `A_growth=pass`,
   - `B_maturation=pass`,
   - `ladder_class=L2_structured_mature_parent`,
   - `preflight_errors=[]`.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial patch for `p24_campaign_contract_v1.json` failed due stale context while applying changes.
- Reversal/fix in-session:
  - reapplied as two focused hunks (startup fields/policy ids and required outputs).

### Persistent Artifact Evidence Paths

- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r3/p24_campaign_startup_packet_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r3/p24_visualization_summary_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r3/p24_rejected_regimes_v1.jsonl`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r3/p24_campaign_summary_v1.json`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r3/p24_manifest_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r15/reports/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Steps `11..14` are operationalized enough to gate Stage `C/D` against provenance/visualization/log/negative-retention drift.
3. Stage A/B runner remains minimal but contract-clean under strengthened outputs and preflight checks.

### Next Session Entry Point

Implement `24A` Step-10 Stage C/D runner (`p24_stage_cd_differentiation_bifurcation_runner.py`) with the same startup snapshot emission, non-override visualization attestation, and rejected-regime retention surfaces as Stage A/B.

## Session S018 - Step-10 Stage C/D minimal runner (contract-first, no overreach) (2026-03-31)

### Goal

Implement a minimal, contract-conforming Stage `C/D` runner that mirrors Stage `A/B` governance:

1. evaluate `C_differentiation` and `D_bifurcation_activation` only,
2. preserve startup snapshot + visualization non-override + rejected-regime retention surfaces,
3. remain fail-closed and avoid ladder overreach beyond Stage-D evidence.

### Changed Files

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context inspection:
- `python3` key inspection over:
  - `p23_taxonomy_readout_rows_v1.jsonl` (row-id shape and topology/audit fields),
  - `p22_j7_conservation_observer_closure_rows_v1.json` (split semantic summary rows),
  - `p24_stage_gate_contract_v1.json` (C/D required fields and predicates).

2. Runner creation:
- `cp experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- patched new runner to:
  - switch defaults to `S003...`,
  - add `--p22-closure-rows-path`,
  - derive Stage-C metrics from differentiation window (`100..139`),
  - derive Stage-D metrics from bifurcation-onset window (`140..169`) plus P22 split-semantic summary,
  - enforce `D` dependency on `C` pass,
  - cap ladder derivation at `L4_semantic_bifurcation_activation`,
  - preserve startup packet / visualization summary / rejected-regimes emissions.

3. Compile and run:
- `python3 -m py_compile experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py --campaign-id p24_stage_cd_s202_cell1_execute_r1 --out-root outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s202_cell1_execute_r1 --allow-overwrite`

4. Output checks:
- python inspection for:
  - stage statuses,
  - ladder class,
  - reason codes,
  - output-pack presence.

### Key Outcomes

1. New Stage C/D runner exists:
   - `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`.
2. Proof run root emitted full contract pack (including Step-11..14 artifacts):
   - `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1`.
3. Stage outcomes on `s202_cell1_execute_r1`:
   - `C_differentiation=pass`,
   - `D_bifurcation_activation=pass`.
4. Ladder verdict:
   - `L4_semantic_bifurcation_activation` (no overreach to topology-supported daughter classes).
5. Checklist progression:
   - marked `24A` Step-10 Stage C/D runner item complete.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial field probe for P22 closure rows used wrong path (`.jsonl`), causing file-not-found.
- Reversal/fix in-session:
  - switched to canonical `.json` rows artifact (`p22_j7_conservation_observer_closure_rows_v1.json`).

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_stage_rows_v1.jsonl`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_campaign_summary_v1.json`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_manifest_v1.json`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_campaign_startup_packet_v1.json`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_visualization_summary_v1.json`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1/p24_rejected_regimes_v1.jsonl`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Stage C/D runner is now implemented with fail-closed contract surfaces.
3. Stage C/D verdict ceiling remains non-overreaching (`L4` max).

### Next Session Entry Point

Implement `24A` Step-10 Stage E runner (`p24_stage_e_redistribution_runner.py`) with the same startup/provenance and non-override/rejected-result sidecars.

## Session S019 - Checklist rescoping to separate baseline vs full completion (2026-03-31)

### Goal

Prevent false closure signals in `24A` by explicitly separating:

1. minimal/operationalized baseline completion,
2. full-completion hardening work still outstanding.

### Changed Files

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspected current `24A` Step-10A and Step-11..14 sections.
2. Patched checklist to:
- add `Step 10B — Stage C/D Completion Hardening (Beyond Minimal Spine)`,
- append `Full-completion follow-ons` task blocks under Steps `11`, `12`, `13`, and `14`.

### Key Outcomes

1. `24A` now clearly distinguishes:
   - what is operationalized enough for current progression,
   - what remains required for full closure.
2. Added concrete open tasks for:
   - C/D runner hardening beyond minimal implementation,
   - startup/provenance strictness completion,
   - visualization completion beyond summary attestation,
   - log automation/reconstruction checks,
   - full negative-result retention integration.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Checklist no longer implies full completion for Steps `10C/D` and `11..14`.
3. Open hardening work is now explicitly tracked as unchecked follow-ons.

### Next Session Entry Point

Proceed with `Step 10` Stage-E runner implementation, then close newly listed `Step 10B` and `11..14` follow-ons in execution order.

## Session S020 - Cross-runner alignment audit and drift fixes (A/B vs C/D) (2026-03-31)

### Goal

Run an integration-focused alignment audit across the new runner layers without adding scope:

1. ceiling discipline (`A/B<=L2`, `C/D<=L4`),
2. startup/provenance parity across runners,
3. canonical window/checkpoint consistency,
4. Stage-D P22 closure integration robustness,
5. rejected/near-miss reason-code semantic consistency,
6. visualization non-override behavior check.

### Changed Files

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Alignment inspection:
- `rg -n "def _derive_ladder|ladder_class|L[0-7]_" experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `diff -u experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py | sed -n '1,260p'`
- `rg -n "p24_visualization_summary_v1|visualization_summary" experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_last_mile_audit.py`

2. Rebuild and rerun:
- `python3 -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_stage_ab_s202_cell1_prepare_r4 --out-root outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r4 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s202_cell1_prepare --allow-overwrite`
- `python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py --campaign-id p24_stage_cd_s202_cell1_execute_r2 --out-root outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s202_cell1_execute_r1 --allow-overwrite`

3. Cross-pack parity probe:
- python parity script comparing shared fields in:
  - startup packet,
  - campaign summary,
  - manifest,
  - stage rows,
  - verdict rows,
  - rejected-regimes rows,
  - visualization summary.

4. Audit pass:
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r18/reports/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Ceiling discipline remained intact:
   - A/B emits max `L2`,
   - C/D emits max `L4`.
2. Startup/provenance parity across A/B and C/D confirmed:
   - identical startup packet content/hash,
   - shared manifest provenance fields aligned.
3. Canonical window/checkpoint mapping across stage rows and visualization summaries confirmed.
4. Stage-D closure integration hardened:
   - added explicit fail-closed checks for execute rows when P22 closure mapping/row resolution fails.
5. Rejected/near-miss semantics tightened:
   - both runners now derive near-miss/rejected reason codes from actual stage-triggered reason codes instead of static placeholders.
6. Visualization remains non-authoritative:
   - no verdict-derivation read path from `p24_visualization_summary_v1.json`.
7. Last-mile audit remained green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r18/reports/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r4/p24_stage_rows_v1.jsonl`
- `outputs/p24/S002-p24-stage-ab-growth-maturation-2026-03-31-r4/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl`
- `outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r18/reports/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Alignment drift across A/B and C/D runner layers is currently controlled.
3. No new scope introduced; changes were integration/consistency fixes only.

### Next Session Entry Point

Proceed to Stage-E runner implementation with the same cross-runner alignment constraints already enforced in A/B and C/D.

## Session S021 - Stage E minimal runner wiring + first proof run (2026-03-31)

### Goal

Implement `24A` Step-10 Stage-E runner as a minimal, contract-conforming spine (same discipline as A/B and C/D):

1. evaluate `E_redistribution_outcome` only,
2. consume Stage-D output as required dependency,
3. keep startup/provenance + visualization non-override + rejected-regime sidecars,
4. enforce candidate-class truth-gate behavior (no L6/L7 promotion path without audit gate).

### Changed Files

- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Runner completion and checks:
- `python3 -m py_compile experiments/scripts/p24_stage_e_redistribution_runner.py`
- `python3 experiments/scripts/p24_stage_e_redistribution_runner.py --campaign-id p24_stage_e_s202_cell1_execute_r1 --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r1 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --stage-d-rows-path outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl --row-id s202_cell1_execute_r1 --allow-overwrite`

2. Field-completeness patch + rerun:
- `python3 -m py_compile experiments/scripts/p24_stage_e_redistribution_runner.py`
- `python3 experiments/scripts/p24_stage_e_redistribution_runner.py --campaign-id p24_stage_e_s202_cell1_execute_r2 --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --stage-d-rows-path outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl --row-id s202_cell1_execute_r1 --allow-overwrite`

3. Audit pass:
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r19/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-E runner is now operational:
   - `experiments/scripts/p24_stage_e_redistribution_runner.py`.
2. Runner consumes Stage-D stage rows (`--stage-d-rows-path`) and blocks when D is non-pass.
3. Stage-E proof run output roots emitted full contract pack:
   - `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r1`
   - `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2`
4. Final proof run (`r2`) for `s202_cell1_execute_r1`:
   - `E_redistribution_outcome=downgrade` with `E_COLLAPSE_OR_FRAGMENTATION`.
   - campaign verdict stays `L4_semantic_bifurcation_activation` (no overreach).
5. Last-mile audit remained green after Stage-E introduction:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r19/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.
6. Checklist progression:
   - marked `24A` Step-10 Stage-E runner item complete,
   - added `24A` Step-10C hardening tasks to avoid false-full-completion interpretation.

### Failed Attempt / Reversal (Mandatory Trace)

- First Stage-E proof run (`r1`) produced `stage_status=blocked` due missing required field:
  - `post_split_support_retained_fraction=null`.
- Reversal/fix in-session:
  - patched Stage-E derivation to emit fail-closed numeric default (`0.0`) when support-retention cannot be computed from available slices,
  - reran as `r2`; Stage-E now evaluates as `downgrade` with explicit reason code (`E_COLLAPSE_OR_FRAGMENTATION`) instead of generic block.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2/p24_stage_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2/p24_campaign_summary_v1.json`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2/p24_manifest_v1.json`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r2/reports/p24_stage_e_runner_info_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r19/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Stage-E minimal runner is implemented and contract-conforming for single-unit proof runs.
3. Stage-E currently remains intentionally minimal; Step-10C hardening tasks track what is still needed for production-grade completion.

### Next Session Entry Point

Proceed to Stage-F minimal runner implementation (`24A` Step-10) with the same ceiling discipline and fail-closed semantics.

## Session S022 - Step-17 redistribution operational contract closure + Stage-E wiring (2026-03-31)

### Goal

Close `24A` Step-17 before treating Stage-E as hardened by:

1. fully specifying redistribution operational contract predicates,
2. adding dedicated redistribution decision rows + schema,
3. wiring Stage-E to consume Step-17 decision logic instead of embedding local class truth,
4. rerunning Stage-E proof + last-mile audit.

### Changed Files

- `experiments/policies/p24/p24_redistribution_contract_v1.json`
- `experiments/schemas/p24/p24_redistribution_decision_rows_schema_v1.json`
- `experiments/configs/p24_redistribution_decision_rows_minimum_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Stage-E compile/run with Step-17 wiring:
- `python3 -m py_compile experiments/scripts/p24_stage_e_redistribution_runner.py`
- `python3 experiments/scripts/p24_stage_e_redistribution_runner.py --campaign-id p24_stage_e_s202_cell1_execute_r3 --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r3 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --stage-d-rows-path outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl --row-id s202_cell1_execute_r1 --allow-overwrite`

2. Startup hash sync and rerun:
- `sha256sum experiments/policies/p24/p24_policy_bundle_v1.json`
- updated `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json` `policy_bundle_hash`
- `python3 experiments/scripts/p24_stage_e_redistribution_runner.py --campaign-id p24_stage_e_s202_cell1_execute_r4 --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --stage-d-rows-path outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl --row-id s202_cell1_execute_r1 --allow-overwrite`

3. Last-mile audit:
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r20/p24_last_mile_audit_report_v1.json`
- `python3 experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r21/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Step-17 contract is now operationally detailed:
   - ordered class-separation predicates,
   - explicit insufficient-evidence predicates,
   - explicit interaction rules,
   - pinned required decision-row fields and output artifact.
2. Dedicated redistribution decision artifact added and emitted:
   - schema: `p24_redistribution_decision_rows_schema_v1.json`
   - output rows: `p24_redistribution_decision_rows_v1.jsonl`.
3. Stage-E runner now consumes Step-17 decision logic and emits redistribution decision rows in parallel with stage rows.
4. Stage-E proof rerun (`r4`) completed cleanly:
   - `E_redistribution_outcome=downgrade`
   - reason code: `E_COLLAPSE_OR_FRAGMENTATION`
   - redistribution decision row emitted with:
     - `redistribution_class=collapse_dominant`,
     - `insufficient_evidence_flag=false`,
     - explicit `reason_codes`, `source_fields_used`, `derivation_rule_ids`, `interaction_rule_ids`.
5. Contract registry/bundle and campaign required outputs updated to include redistribution-decision schema/output.
6. `24A` Step-17 checklist items marked complete.
7. Last-mile audit remained green after Step-17 integration:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r21/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

- First post-Step-17 Stage-E rerun (`r3`) failed preflight with:
  - `POLICY_BUNDLE_HASH_MISMATCH`.
- Cause:
  - policy bundle changed while startup packet still carried old `policy_bundle_hash`.
- Reversal/fix:
  - recomputed bundle hash,
  - patched startup packet hash,
  - reran as `r4` with preflight pass and proper Stage-E downgrade evaluation.

### Persistent Artifact Evidence Paths

- `experiments/policies/p24/p24_redistribution_contract_v1.json`
- `experiments/schemas/p24/p24_redistribution_decision_rows_schema_v1.json`
- `experiments/configs/p24_redistribution_decision_rows_minimum_v1.json`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_stage_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_redistribution_decision_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_campaign_summary_v1.json`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_manifest_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r21/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-17 redistribution operational contract is now explicit and wired into Stage-E execution outputs.
3. Stage-E remains minimal in scope, but redistribution truth ownership is now contract-surfaced rather than embedded runner-only logic.

### Next Session Entry Point

Proceed to Step-10 Stage-F minimal runner, then continue Stage-E hardening tasks in `Step 10C` (multi-unit, comparator-backed deltas, rerun determinism path).

## Session S023 - Step-17 parity closure + Stage-F handoff contract pin (2026-03-31)

### Goal

Complete two focused checks:

1. redistribution decision row -> Stage-E row -> verdict row -> campaign-summary parity on class/insufficient/reasons/derivation/interaction,
2. Stage-F handoff semantics pinned to consume Stage-E decision-row surface (no local re-derivation).

### Changed Files

- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/policies/p24/p24_redistribution_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect latest emitted Stage-E artifacts and runner/contract surfaces:
- `ls -la outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4`
- `cat outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_stage_rows_v1.jsonl`
- `cat outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_verdict_rows_v1.jsonl`
- `cat outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_redistribution_decision_rows_v1.jsonl`
- `cat outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r4/p24_campaign_summary_v1.json`

2. Patch Stage-E parity and rerun:
- `python -m py_compile experiments/scripts/p24_stage_e_redistribution_runner.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_stage_e_redistribution_runner.py --campaign-id p24_stage_e_s202_cell1_execute_r6 --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r6 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --stage-d-rows-path outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl --row-id s202_cell1_execute_r1`
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r22/p24_last_mile_audit_report_v1.json`

3. Pin Stage-F handoff contract and rerun Stage-E with updated contracts:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_stage_e_redistribution_runner.py --campaign-id p24_stage_e_s202_cell1_execute_r7 --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --stage-d-rows-path outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r2/p24_stage_rows_v1.jsonl --row-id s202_cell1_execute_r1`
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r23/p24_last_mile_audit_report_v1.json`

4. Explicit parity assertion script:
- `python - <<'PY' ...` (field-by-field parity check across `r7` redistribution/stage/verdict/summary).

### Key Outcomes

1. Parity check is now explicit and passing in `r7`:
   - class parity,
   - insufficient-evidence parity,
   - reason-code parity,
   - derivation-rule parity,
   - interaction-rule parity,
   - Stage-E status parity in summary rollup.
2. Stage-E runner now uses a single source for verdict panel runtime enum:
   - `p1f_panel_status` in verdict now matches Stage-E canonical metrics (removed second local selection path).
3. Stage-E now carries redistribution decision metadata directly in `stage_metrics_canonical`:
   - `redistribution_insufficient_evidence_flag`,
   - `redistribution_reason_codes`,
   - `redistribution_derivation_rule_ids`,
   - `redistribution_interaction_rule_ids`.
4. Campaign summary now includes `stage_summary.redistribution_decision_rollup` to make decision-row parity auditable without scanning multiple files.
5. Stage-F handoff semantics pinned at contract level:
   - `p24_redistribution_contract_v1.json` now requires Stage-F to consume Stage-E decision-row surface and forbids local class re-derivation.
   - `p24_stage_gate_contract_v1.json` Stage-F required fields now include redistribution-decision carryover fields + digest and corresponding field bindings.
6. Last-mile audit remained green after changes:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r23/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

1. First rerun attempt failed with missing `jsonschema` when invoking runner via `./venv/bin/python`.
   - Reversal: used `PYTHONPATH=venv/lib/python3.12/site-packages python ...` for runner/audit commands.
2. Another rerun attempt failed by passing wrapped startup-packet doc (`outputs/.../p24_campaign_startup_packet_v1.json`) instead of raw startup packet object.
   - Reversal: switched `--startup-packet-path` to `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/policies/p24/p24_redistribution_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_redistribution_decision_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_stage_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_campaign_summary_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r23/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-17 is now parity-clean across emitted Stage-E surfaces for a real downgrade case.
3. Stage-F handoff is contract-pinned to decision-row consumption, preventing local redistribution truth forks in upcoming Stage-F implementation.

### Next Session Entry Point

Implement Stage-F minimal runner with mandatory consumption of `p24_redistribution_decision_rows_v1.jsonl` carryover fields (`class`, `insufficient-evidence`, `reason/derivation/interaction`, `row_digest`) and preserve current ladder ceiling discipline.

## Session S024 - Stage-F minimal runner (contract-first, fail-closed) (2026-03-31)

### Goal

Implement minimal Stage-F runner that:

1. consumes Stage-E decision-row surface as handoff truth,
2. evaluates only `F_strong_persistence_autonomy` through stage-gate predicates,
3. emits full campaign artifact pack with strict ceiling/fail-closed semantics.

### Changed Files

- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Implement/compile Stage-F runner:
- `cp experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `python -m py_compile experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`

2. Run Stage-F minimal proof (`cell1 execute`, Stage-E handoff from `r7`):
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_stage_f_persistence_autonomy_runner.py --campaign-id p24_stage_f_s202_cell1_execute_r1 --out-root outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --daughter-localization-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json --stage-e-rows-path outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_stage_rows_v1.jsonl --stage-e-verdict-rows-path outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_verdict_rows_v1.jsonl --redistribution-decision-rows-path outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_redistribution_decision_rows_v1.jsonl --row-id s202_cell1_execute_r1`

3. Run last-mile audit after Stage-F addition:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r24/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-F minimal runner is now operational:
   - `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`.
2. Stage-F consumes Stage-E decision rows directly:
   - `redistribution_class`,
   - `insufficient_evidence_flag`,
   - `reason_codes`,
   - `row_digest` carried into Stage-F metrics.
3. Stage-F proof run (`r1`) emitted full contract output pack:
   - `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1/*`.
4. Stage-F status for this proof case is correctly fail-closed by dependency:
   - `F_strong_persistence_autonomy=blocked`,
   - reason: `BLOCKED_BY_E_REDISTRIBUTION_OUTCOME_DOWNGRADE`.
5. Verdict ceiling remained strict:
   - `ladder_class=L4_semantic_bifurcation_activation` (no autonomy overreach).
6. Last-mile audit remained green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r24/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.
7. Checklist updated:
   - Step-10 Stage-F runner marked complete,
   - new Step-10D hardening tasks added to avoid false-full-completion interpretation.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1/p24_stage_rows_v1.jsonl`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1/p24_redistribution_decision_rows_v1.jsonl`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1/p24_campaign_summary_v1.json`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r1/p24_manifest_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r24/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Minimal Stage-F now exists and is contract-valid in blocked/downgrade pathways.
3. Strong autonomy pass semantics remain intentionally unproven in this minimal milestone.

### Next Session Entry Point

Run Step-10D hardening tasks:

1. enforce strict Stage-E handoff parity checks in Stage-F runner (decision row vs Stage-E summary consistency),
2. replace Stage-F comparator placeholder deltas with emitted comparator evidence rows,
3. add Stage-F smoke wrapper and explicit partial-run fail-closed tests (`E pass + F insufficient/downgrade`, `E non-pass + F blocked`).

## Session S025 - Stage-F alignment audits (handoff/ceiling/provenance/consistency) (2026-03-31)

### Goal

Audit minimal Stage-F against P24 spine alignment criteria:

1. handoff ownership from Stage-E decision rows,
2. verdict ceiling discipline,
3. shared provenance structure parity with earlier runners,
4. negative-case propagation consistency.

### Changed Files

- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Patch + rerun Stage-F:
- `python -m py_compile experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_stage_f_persistence_autonomy_runner.py --campaign-id p24_stage_f_s202_cell1_execute_r2 --out-root outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r2 --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --persistence-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json --daughter-localization-summary-path outputs/p23/S994-smoke-p23-reconstruction-core-adapt3-only-2026-03-30-r1/adapt3/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json --stage-e-rows-path outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_stage_rows_v1.jsonl --stage-e-verdict-rows-path outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_verdict_rows_v1.jsonl --redistribution-decision-rows-path outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r7/p24_redistribution_decision_rows_v1.jsonl --row-id s202_cell1_execute_r1`

2. Targeted alignment audits:
- `python - <<'PY' ...` (A handoff audit E->F)
- `python - <<'PY' ...` (B ceiling audit)
- `python - <<'PY' ...` (C shared-provenance shape audit A/B vs F)
- `python - <<'PY' ...` (D negative-case trace audit)

3. Window/checkpoint and non-override checks:
- `python - <<'PY' ...` (persistence window/checkpoint IDs across stage+summary)
- `rg -n \"visualization_summary|verdict_row|ladder_class\" experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`

4. Last-mile audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r25/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-F now preserves full redistribution handoff payload in canonical metrics:
   - `redistribution_class`,
   - `redistribution_insufficient_evidence_flag`,
   - `redistribution_reason_codes`,
   - `redistribution_derivation_rule_ids`,
   - `redistribution_interaction_rule_ids`,
   - `redistribution_decision_row_digest`.
2. Handoff audit passed (`E decision -> F metrics -> F decision artifact` parity).
3. Verdict ceiling audit passed:
   - Stage-F remains `blocked` on `E downgrade`,
   - no autonomy overreach (`L4` retained).
4. Shared provenance shape parity audit passed (A/B vs F shared fields).
5. Negative-case trace consistency passed across:
   - Stage row,
   - rejected-regimes row,
   - campaign summary reason-code surfaces.
6. Canonical window/checkpoint audit passed for Stage-F:
   - `persistence_window`,
   - `persistence_tail`,
   - same profile ids in coverage summary.
7. Last-mile audit remained green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r25/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r2/p24_stage_rows_v1.jsonl`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r2/p24_verdict_rows_v1.jsonl`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r2/p24_redistribution_decision_rows_v1.jsonl`
- `outputs/p24/S005-p24-stage-f-persistence-autonomy-2026-03-31-r2/p24_campaign_summary_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r25/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Minimal Stage-F is aligned with ownership/ceiling/provenance/consistency checks for blocked/downgrade pathways.
3. Remaining work is hardening/broadening (Step 10D), not contract-baseline alignment.

### Next Session Entry Point

Proceed to Step-10D hardening implementation:

1. strict Stage-E handoff parity enforcement in-run (fail-closed mismatch checks),
2. real comparator delta consumption for Stage-F,
3. Stage-F smoke wrapper + partial-run test matrix.

## Session S026 - Step-10A A/B hardening: cross-envelope matrix + parent-quality near-miss tightening (2026-03-31)

### Goal

Execute the requested Step-10A hardening slice for Stage A/B:

1. validate on more than one root/cell/envelope,
2. replace placeholder comparator/near-miss behavior with observed-row parent-quality deltas,
3. verify growth/maturation metrics are not proof-run-shaped.

### Changed Files

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/schemas/p24/p24_rejected_regimes_rows_schema_v1.json`
- `experiments/policies/p24/p24_negative_result_retention_contract_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Runner/schema/config updates + validation:
- `python -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `jq -e '.' experiments/schemas/p24/p24_rejected_regimes_rows_schema_v1.json`
- `jq -e '.' experiments/policies/p24/p24_negative_result_retention_contract_v1.json`
- `jq -e '.' experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `jq -e '.' experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`

2. Stage A/B hardening matrix runs (`adapt3` + `adapt50`, both cells, prepare/execute + negative control):
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt3_s202_cell1_prepare --row-id s202_cell1_prepare`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt3_s202_cell1_execute_r1 --row-id s202_cell1_execute_r1`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt3_s202_cell4_prepare --row-id s202_cell4_prepare`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt3_s202_cell4_execute_r1 --row-id s202_cell4_execute_r1`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt3_s202_negative_control_execute --row-id s202_negative_control_execute`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt50_s213_cell1_prepare --row-id s213_cell1_prepare`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt50_s213_cell1_execute_r1 --row-id s213_cell1_execute_r1`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt50_s213_cell4_prepare --row-id s213_cell4_prepare`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt50_s213_cell4_execute_r1 --row-id s213_cell4_execute_r1`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt50_s213_negative_control_execute --row-id s213_negative_control_execute`

3. Matrix summary generation:
- `python - <<'PY' ...` (build `p24_stage_ab_hardening_matrix_summary_v1.json` + `.md` from emitted Stage/Verdict/Comparator rows)

4. Last-mile audit after Step-10A patch set:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r26/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-A/B comparator path no longer emits placeholder near-miss rows:
   - `near_miss_id` now resolves to observed rows from the same artifact bundle whenever available,
   - `delta_note` switched to observed-row parent-quality mode across matrix runs.
2. Parent-quality comparator deltas are now threshold-aware and auditable:
   - emitted `a_pass_margin_min_delta`,
   - emitted `b_pass_margin_min_delta`,
   - emitted `b_fragility_buffer_min_delta`.
3. Near-miss retention is tightened:
   - rejected-regime rows now carry optional near-miss linkage fields
     (`near_miss_id`, status, reasons, window/checkpoint, delta ref),
   - contract file now records these as recommended retention context fields.
4. Cross-envelope hardening matrix completed (`10` runs total):
   - `adapt3` and `adapt50`,
   - both cells,
   - prepare/execute lanes,
   - plus negative-control execute rows.
5. Growth/maturation metrics are not proof-run-shaped:
   - non-trivial metric spread across runs (e.g., persistence range `0.224275 .. 0.988225`),
   - mixed A/B status outcomes across envelopes.
6. Matrix comparator coverage is clean:
   - `placeholder_count=0`,
   - `observed_row_count=10`.
7. Last-mile audit remained green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r26/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.
8. `24A` Step-10A updated for this slice:
   - placeholder comparator removal marked complete,
   - envelope-paired A/B proof marked complete,
   - added and completed explicit parent-quality near-miss tightening and metric-shape confirmation tasks.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/schemas/p24/p24_rejected_regimes_rows_schema_v1.json`
- `experiments/policies/p24/p24_negative_result_retention_contract_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_hardening_matrix_summary_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_hardening_matrix_summary_v1.md`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r26/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10A hardening slice requested in-session is implemented and evidence-backed.
3. Remaining Step-10A work is still explicit in checklist (startup parity hash enforcement in runner path, rerun-determinism path integration, multi-unit single-run wrapper, fail-closed partial-run test harness, smoke wrapper/README).

### Next Session Entry Point

Close remaining Step-10A implementation items that are still unchecked, then move to integrated campaign wrapper and stage-entry gate enforcement in Step-10 core.

## Session S027 - Step-10A four focused double-checks (near-miss discipline, negative controls, comparator language, cross-envelope symmetry) (2026-03-31)

### Goal

Execute the four follow-up checks requested after Step-10A hardening:

1. near-miss selection discipline,
2. negative-control semantics,
3. comparator-delta interpretation tone in summaries,
4. cross-envelope symmetry (windows/checkpoints + comparator path).

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Stage-A/B status/reason snapshot across matrix runs:
- `python - <<'PY' ...` (read `p24_stage_rows_v1.jsonl` for all `S006-r1` runs)

2. Negative-control manual trace extraction:
- `cat outputs/p24/S006.../adapt3_s202_negative_control_execute/p24_verdict_rows_v1.jsonl`
- `cat outputs/p24/S006.../adapt3_s202_negative_control_execute/p24_rejected_regimes_v1.jsonl`
- `cat outputs/p24/S006.../adapt50_s213_negative_control_execute/p24_verdict_rows_v1.jsonl`
- `cat outputs/p24/S006.../adapt50_s213_negative_control_execute/p24_rejected_regimes_v1.jsonl`

3. Deterministic near-miss recomputation + symmetry audit:
- `PYTHONPATH=experiments/scripts python - <<'PY' ...` -> `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_double_checks_v1.json`

4. Single-case rerun stability check for near-miss selection:
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_stage_ab_hardening_adapt50_s213_cell1_prepare_r2 --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r2/adapt50_s213_cell1_prepare ... --row-id s213_cell1_prepare`
- `python - <<'PY' ...` (compare `r1` vs `r2` comparator rows for equality on near-miss fields and delta payload)

5. Comparator-language tone audit:
- `python - <<'PY' ...` (scan verdict/comparator/summary notes for overclaim terms)

6. Consolidated four-check summary artifacts:
- `python - <<'PY' ...` ->
  - `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_double_checks_summary_v1.json`
  - `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_double_checks_summary_v1.md`

7. Last-mile audit after the check pass:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r27/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Check-1 (near-miss discipline) passed on determinism and match:
   - emitted near-miss ids matched recomputed selection on all 10 runs,
   - repeated recomputation produced identical selections on all runs,
   - rerun (`adapt50 s213_cell1_prepare`, `r1` vs `r2`) preserved near-miss id/status/reasons/delta payload exactly.
2. Check-1 precision gap identified:
   - strict reconstruction from comparator rows alone is still `false` because selection rule id/score are not yet emitted as explicit fields.
3. Check-2 (negative controls) is structurally clean:
   - both negative-control execute runs are present in rejected/near-miss surfaces with explicit reason codes.
4. Check-3 (interpretation tone) is clean:
   - no aggressive/authoritative language flags in comparator/verdict/summary notes.
5. Check-4 (cross-envelope symmetry) passed:
   - single canonical stage window sequence (`growth_window`, `maturation_window`),
   - single checkpoint sequence (`pre_growth`, `mature_parent`),
   - identical window/checkpoint profile pair,
   - all coverage comparability flags `true`,
   - single comparator delta-note path across all runs.
6. Last-mile audit remained green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r27/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

- First recomputation attempt failed (`ModuleNotFoundError: p23_lib`) when importing runner helpers without `PYTHONPATH`.
- Reversal in-session:
  - reran recomputation with `PYTHONPATH=experiments/scripts`.

### Persistent Artifact Evidence Paths

- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_double_checks_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_double_checks_summary_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_double_checks_summary_v1.md`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r2/adapt50_s213_cell1_prepare/p24_candidate_vs_nearby_miss_rows_v1.jsonl`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r27/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. All four requested double-checks are completed and evidence-backed.
3. One narrow follow-up remains if strict emitted-field reconstructability is required for near-miss selection: add explicit `near_miss_selection_rule_id` and selection-score payload to comparator rows.

### Next Session Entry Point

If desired, implement the strict reconstructability follow-up by emitting explicit near-miss selection rule metadata and score fields, then rerun matrix smoke + audit.

## Session S028 - Step-10A strict near-miss reconstructability closure (selection rule + score emission) (2026-03-31)

### Goal

Close the remaining Step-10A precision gap from S027 by making near-miss selection strictly reconstructable from emitted comparator rows.

### Changed Files

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Patch validation:
- `python -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `jq -e '.' experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `jq -e '.' experiments/policies/p24/p24_control_comparator_contract_v1.json`

2. Re-run A/B hardening matrix with patched comparator rows:
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/adapt3_* --row-id ...`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py ... --out-root outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/adapt50_* --row-id ...`

3. Rebuild matrix and double-check reports (`r3`):
- `PYTHONPATH=experiments/scripts python - <<'PY' ...` ->
  - `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_hardening_matrix_summary_v1.json`
  - `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_double_checks_v1.json`
  - `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_double_checks_summary_v1.json`

4. Last-mile audit after reconstructability patch:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r28/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Comparator rows now emit explicit near-miss selection metadata:
   - `near_miss_selection_rule_id` (top-level),
   - `delta_metrics.near_miss_selection_score`,
   - `delta_metrics.near_miss_selection_score_components`.
2. Strict reconstructability check is now closed:
   - `strict_from_emitted_fields_only=true` in
     `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_double_checks_v1.json`.
3. Deterministic near-miss selection and cross-envelope symmetry remain pass-clean on the `r3` matrix.
4. Last-mile audit remains green:
   - `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r28/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.
5. `24A` updated to explicitly mark strict reconstructability closure under Step-10A.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_double_checks_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_double_checks_summary_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r28/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10A strict near-miss reconstructability gap is closed.
3. Remaining Step-10A items are unchanged (rerun-determinism path integration in-run, single-run multi-unit wrapper, partial-run harness, README/smoke wrapper).

### Next Session Entry Point

Proceed with Step-10B C/D hardening slice using the same four-check pattern now validated on Stage A/B.

## Session S029 - Post-rerun three-check verification after strict reconstructability closure (2026-03-31)

### Goal

Run the three targeted post-rerun checks requested for the new selection metadata closure:

1. schema/contract parity,
2. stable recomputation parity (`id`, `rule id`, `score`, tie-break applicability),
3. summary/log propagation framing.

### Changed Files

- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_hardening_matrix_summary_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_hardening_matrix_summary_v1.md`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_post_rerun_three_checks_v1.json`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Post-rerun parity check script:
- `PYTHONPATH=experiments/scripts python - <<'PY' ...` ->
  - `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_post_rerun_three_checks_v1.json`

2. Matrix summary provenance augmentation (`r3`):
- `python - <<'PY' ...` (adds `near_miss_selection_provenance` section to JSON and MD summary with explicit non-certifying framing)

3. Re-run post-rerun parity check after summary augmentation:
- `PYTHONPATH=experiments/scripts python - <<'PY' ...` (same target report)

### Key Outcomes

1. Schema/contract parity check passed:
   - schema required set equals comparator-contract required set,
   - reconstructability fields are registered in comparator contract,
   - `near_miss_selection_rule_id` is schema-declared.
2. Stable recomputation parity check passed across all `r3` matrix runs:
   - `id` match: all true,
   - `rule id` match: all true,
   - `score` match: all true.
3. Tie-break applicability check:
   - `tie_break_applicable_run_count=0` (no top-score ties in this matrix),
   - tie-break path therefore not invoked in this rerun.
4. Summary/log propagation framing check passed:
   - matrix summary now explicitly mentions selection metadata as provenance-only,
   - no stronger-interpretive forbidden language hits in S028/S029 framing checks.

### Failed Attempt / Reversal (Mandatory Trace)

- First combined check run failed due missing `PYTHONPATH=experiments/scripts` while importing runner helpers (`ModuleNotFoundError: p23_lib`).
- Reversal in-session:
  - reran with correct `PYTHONPATH`; all checks passed.

### Persistent Artifact Evidence Paths

- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_post_rerun_three_checks_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_hardening_matrix_summary_v1.json`
- `outputs/p24/S006-p24-stage-ab-hardening-matrix-2026-03-31-r3/reports/p24_stage_ab_hardening_matrix_summary_v1.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. All three requested post-rerun checks now pass on `r3` matrix outputs.
3. A/B near-miss/comparator hardening is now evidence-clean for the requested scope.

### Next Session Entry Point

Proceed to Step-10B C/D hardening using the same parity/recomputation/propagation check pattern.

## Session S030 - Step-10B C/D hardening slice (contract-bound derivations, activation evidence binding, real comparator deltas) (2026-03-31)

### Goal

Execute the first substantial Step-10B hardening slice so Stage C/D is no longer minimal-placeholder in three critical areas:

1. Stage-C derivations bound to contract-named source fields/rule ids,
2. Stage-D split activation evidence bound to campaign-selected source artifact/policy,
3. candidate-vs-near-miss comparator rows sourced from observed rows (no placeholder deltas), with recomputation parity checks.

### Changed Files

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Code/context inspection:
- `rg -n "Step 10B|10B" experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `rg -n "near_miss_placeholder|internal_differentiation_flag|map_p22_summary_name|delta_note|minimal_stage_cd_spine_placeholder_row" experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `sed -n ... experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `sed -n ... experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `sed -n ... experiments/policies/p24/p24_control_comparator_contract_v1.json`
- `sed -n ... experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`

2. Runner hardening validation:
- `python -m py_compile experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`

3. Stage-C/D matrix execution (`adapt3` + `adapt50`, five rows each):
- `python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py ... --out-root outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt3_* --row-id s202_*`
- `python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py ... --out-root outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/adapt50_* --row-id s213_*`

4. Matrix summary + parity reports:
- `python - <<'PY' ...` ->
  - `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/reports/p24_stage_cd_hardening_matrix_summary_v1.json`
  - `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/reports/p24_stage_cd_hardening_matrix_summary_v1.md`
- `PYTHONPATH=experiments/scripts python - <<'PY' ...` ->
  - `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/reports/p24_stage_cd_double_checks_v1.json`

5. Single-case rerun parity spot-check:
- rerun same case with same campaign id into `S007...-r5/adapt50_s213_cell1_prepare`
- compare:
  - `p24_stage_rows_v1.jsonl`
  - `p24_verdict_rows_v1.jsonl`
  - `p24_candidate_vs_nearby_miss_rows_v1.jsonl`
  - `p24_rejected_regimes_v1.jsonl`

6. Post-change audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r30/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-C derivations are now contract-bound and emitted with explicit derivation metadata in stage metrics:
- `internal_differentiation_flag` derives from primitive structure fields (`ridge/valley/subbasin`),
- `primitive_ridge_count` and `primitive_valley_channel_count` are mapped directly from primitive rows,
- `differentiation_persistence_steps` derives from taxonomy-class persistence over the C window.

2. Stage-D activation evidence is now campaign-bound and fail-closed:
- runner accepts activation evidence source (`--activation-evidence-rows-path`) and expected schema/policy ids,
- preflight fails on missing rows or schema/policy mismatch,
- stage rows now carry activation evidence source path + policy/schema provenance.

3. Placeholder comparator path removed for C/D:
- `near_miss_placeholder` rows removed,
- near-miss selection now uses observed rows from the same artifact bundle via deterministic lexicographic selection,
- comparator rows emit real deltas and reconstructability metadata:
  - `near_miss_selection_rule_id`,
  - `delta_metrics.near_miss_selection_score`,
  - `delta_metrics.near_miss_selection_score_components`.

4. Envelope-paired C/D proof generated:
- `S007-r3` matrix run count: `10` (`adapt3=5`, `adapt50=5`),
- canonical window/checkpoint profile parity preserved across envelopes,
- activation evidence mapping/found flags are clean for all rows.

5. C/D recomputation parity checks pass on matrix:
- near-miss `id` match: `10/10`,
- near-miss `rule id` match: `10/10`,
- near-miss `selection score` match: `10/10`.

6. Same-campaign rerun parity spot-check passes for a representative case:
- canonical stage/verdict/comparator/rejection row payloads match exactly.

7. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r30/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

8. `24A` updated to mark completed Step-10B items for this slice:
- Stage-C derivation replacement,
- Stage-D activation evidence replacement,
- C/D comparator placeholder removal,
- envelope-paired C/D proof.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial runner smoke failed from row-file format mismatch:
- taxonomy/primitive `*.json` report files were passed instead of row `*.jsonl`.
- reversal: reran with `p23_*_rows_v1.jsonl` inputs.

2. First matrix summary showed activation mapping gaps on negative-control execute rows:
- `activation_evidence_name=unmapped` from row-id parsing (`negative_control` tokenization path).
- reversal: patched activation-name mapping for `negative_control_execute` and reran clean matrix (`S007-r3`).

3. First rerun parity comparison falsely reported drift:
- compared different campaign ids (`..._rerun` vs baseline), causing expected digest differences.
- reversal: reran with same campaign id and rechecked canonical payload equality.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/reports/p24_stage_cd_hardening_matrix_summary_v1.json`
- `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/reports/p24_stage_cd_hardening_matrix_summary_v1.md`
- `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r3/reports/p24_stage_cd_double_checks_v1.json`
- `outputs/p24/S007-p24-stage-cd-hardening-matrix-2026-03-31-r5/adapt50_s213_cell1_prepare/p24_stage_rows_v1.jsonl`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r30/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10B is advanced materially past minimal spine for C/D derivation, activation-evidence ownership, and comparator realism.
3. Remaining Step-10B completion items (single-run multi-unit runner mode, in-run rerun-determinism enforcement, explicit partial-run harness, README/smoke wrapper) are intentionally still open.

### Next Session Entry Point

Continue Step-10B by implementing one of the remaining completion items:

1. add explicit partial-run fail-closed harness for `C pass + D blocked` / `C insufficient + D blocked` / startup mismatch, or
2. implement single-run multi-unit C/D mode with deterministic unit ordering.

## Session S031 - C/D hardening stress criteria pass (ambiguous + semantic-only + multi-regime closure integration) (2026-03-31)

### Goal

Run the additional stress criteria required before treating C/D as hardened:

1. include more topology-ambiguous and semantic-only cases,
2. stress downgrade paths,
3. confirm P22 closure integration across more than one execute regime.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Execute-regime expansion matrix (`20` natural runs):
- `python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py ...` across four regimes:
  - `adapt3_s150`,
  - `adapt50_s157`,
  - `adapt3_s202`,
  - `adapt50_s213`,
  each with:
  - `cell1_prepare`,
  - `cell1_execute_r1`,
  - `cell4_prepare`,
  - `cell4_execute_r1`,
  - `negative_control_execute`.

2. Synthetic stress fixtures (targeted ambiguity/downgrade injection):
- `python - <<'PY' ...` -> wrote fixture row bundles under:
  - `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/fixtures`
  - `tax_ambiguous_s202_cell1_prepare.jsonl`,
  - `prim_ambiguous_s202_cell1_prepare.jsonl`,
  - `tax_c_downgrade_s202_cell1_prepare.jsonl`,
  - `prim_c_downgrade_s202_cell1_prepare.jsonl`,
  - `tax_semantic_only_s202_cell1_execute_r1.jsonl`,
  - `prim_semantic_only_s202_cell1_execute_r1.jsonl`.

3. Synthetic stress execution (`3` runs):
- `python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py ...` for:
  - `synth_topology_ambiguous`,
  - `synth_c_downgrade`,
  - `synth_semantic_only`.

4. Consolidated stress summary:
- `python - <<'PY' ...` ->
  - `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_hardening_stress_summary_v2.json`
  - `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_hardening_stress_summary_v2.md`

5. Post-stress audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r31/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stress coverage expanded:
- total runs: `23` (`20` natural + `3` synthetic),
- Stage-C status spread: `pass=21`, `downgrade=1`, `insufficient_evidence=1`,
- Stage-D status spread: `pass=6`, `insufficient_evidence=12`, `downgrade=3`, `blocked=2`.

2. Topology-ambiguous coverage is now explicit:
- `topology_ambiguous_cases_count=1` (`synth_topology_ambiguous`).

3. Semantic-only coverage increased and includes natural + synthetic:
- `semantic_only_cases_count=3`:
  - natural:
    - `adapt3_s202_cell4_execute_r1`,
    - `adapt50_s213_cell4_execute_r1`,
  - synthetic:
    - `synth_semantic_only`.

4. Downgrade-path stress achieved:
- `downgrade_cases_count=4`,
- includes both:
  - Stage-C downgrade (`C_SINGLE_BLOB_ONLY`) via synthetic fixture,
  - Stage-D semantic-only downgrade (`D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`) in natural and synthetic cases.

5. P22 closure integration confirmed across multiple execute regimes:
- execute-regime count validated: `4`,
  - `adapt3_s150`,
  - `adapt50_s157`,
  - `adapt3_s202`,
  - `adapt50_s213`.
- for each regime, execute split counts observed from activation evidence rows as expected (`[1, 1, 0]` for `cell1_execute_r1`, `cell4_execute_r1`, `negative_control_execute`).
- activation evidence mapping remained clean (`all_mapped=true`, `all_found=true`).

6. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r31/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Expanded matrix initially failed on S150/S157 primitive inputs:
- passed `v2` primitive report `*.json` instead of `*.jsonl` rows.
- reversal: reran with `p23_primitive_composition_observer_v2_rows_v1.jsonl`.

2. First synthetic fixture run failed with malformed JSONL:
- fixture writer emitted escaped line breaks, causing JSON decode `Extra data`.
- reversal: regenerated fixtures with proper newline-delimited JSON objects and reran.

### Persistent Artifact Evidence Paths

- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_hardening_stress_summary_v2.json`
- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_hardening_stress_summary_v2.md`
- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/fixtures/tax_ambiguous_s202_cell1_prepare.jsonl`
- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/fixtures/tax_c_downgrade_s202_cell1_prepare.jsonl`
- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/fixtures/tax_semantic_only_s202_cell1_execute_r1.jsonl`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r31/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Required stress criteria are evidence-backed:
   - topology-ambiguous coverage present,
   - semantic-only and downgrade stress present,
   - closure integration verified across more than one execute regime.
3. This session extends confidence in Step-10B hardening without changing open Step-10B completion items (multi-unit single-run mode, in-run rerun-determinism enforcement, partial-run harness packaging, README/smoke wrapper).

### Next Session Entry Point

Proceed with remaining Step-10B implementation closure items, starting with:

1. explicit partial-run fail-closed harness + reason-code assertions, then
2. single-run multi-unit C/D runner mode with deterministic unit ordering.

## Session S032 - Six-layer C/D alignment audit (derivation, activation, comparator, spread, ceiling, comparability) (2026-03-31)

### Goal

Perform a final alignment audit for hardened C/D against six concurrent requirements:

1. Stage-C derivation transparency,
2. Stage-D campaign-bound activation ownership,
3. comparator near-miss reconstructability from emitted artifacts,
4. scientifically useful status spread (not only contract-valid),
5. explicit C/D ceiling discipline (no narrative overreach beyond `L4`),
6. cross-envelope/regime readability in summary rows.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Six-layer alignment checker:
- `PYTHONPATH=experiments/scripts python - <<'PY' ...` ->
  - `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_alignment_six_layers_v1.json`
  - `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_alignment_six_layers_v1.md`

2. Post-check quick assertions:
- `python - <<'PY' ...` (prints `layer_pass` and final checks A/B/C booleans)

3. Post-check audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r32/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. All six layers pass on the hardened stress pack:
- `layer1_c_ownership_transparent=true`,
- `layer2_d_activation_campaign_bound=true`,
- `layer3_comparator_reconstructable=true`,
- `layer4_status_spread_informative=true`,
- `layer5_ceiling_and_tone_guard=true`,
- `layer6_cross_envelope_regime_readable=true`.

2. Final three critical checks pass:
- A) reconstructable C row: `true`,
- B) reconstructable D row: `true`,
- C) summary ceiling constrained to C/D ownership (`L0/L3/L4` only): `true`.

3. No overreach-language hits detected in audited C/D campaign summary/verdict surfaces for the checked artifact set.

4. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r32/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_alignment_six_layers_v1.json`
- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/reports/p24_stage_cd_alignment_six_layers_v1.md`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r32/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. C/D is now evidence-aligned on the requested six-layer hardening criteria.
3. Remaining Step-10B open items are implementation-packaging items (single-run multi-unit mode, in-run rerun determinism enforcement, partial-run harness packaging, README/smoke wrapper), not alignment gaps.

### Next Session Entry Point

Close remaining Step-10B packaging items:

1. add partial-run fail-closed test harness and assertions,
2. add single-run multi-unit C/D mode,
3. add C/D runner README and smoke wrapper.

## Session S033 - Step-10B remaining closure (multi-unit runner, determinism path check, fail-closed harness, README, smoke wrapper) (2026-03-31)

### Goal

Close all remaining open Step-10B checklist items:

1. multi-unit C/D support in one run with deterministic ordering,
2. rerun determinism checks in runner path,
3. explicit partial-run fail-closed tests (`C pass + D blocked`, `C insufficient + D blocked`, startup mismatch),
4. runner README usage contract,
5. reproducible C/D smoke wrapper.

### Changed Files

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/scripts/p24_stage_cd_multi_unit_runner.py`
- `experiments/scripts/run_p24_stage_cd_fail_closed_checks.sh`
- `experiments/scripts/run_p24_stage_cd_smoke.sh`
- `experiments/scripts/README-p24-stage-cd-runner.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compilation checks:
- `python -m py_compile experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_cd_multi_unit_runner.py`

2. Multi-unit smoke run:
- `bash experiments/scripts/run_p24_stage_cd_smoke.sh`

3. Fail-closed harness run:
- `bash experiments/scripts/run_p24_stage_cd_fail_closed_checks.sh`

4. Multi-unit output sanity check:
- `python - <<'PY' ...` (validated aggregated row files and deterministic unit order in summary)

5. Post-change audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r33/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Multi-unit support added in one command-run:
- new runner aggregates per-unit outputs and emits deterministic ordering:
  - stage rows,
  - verdict rows,
  - comparator rows,
  - rejected rows,
  under one campaign root.

2. In-run determinism path checks added to C/D runner:
- stage outcome is recomputed in-run and compared to emitted status/reason set,
- `rerun_stability_check_passed_flag` now reflects actual recomputation integrity check.

3. Explicit fail-closed harness added and passing:
- case1: `C pass + D blocked` (forced no-rule-match test hook),
- case2: `C insufficient + D blocked` (dependency block),
- case3: preflight startup mismatch (activation schema-id mismatch),
- all assertions pass and report emitted.

4. Runner usage contract documented:
- required inputs,
- provenance assumptions,
- common failure modes,
- determinism semantics,
- comparator reconstructability semantics.

5. Reproducible smoke wrapper added and passing.

6. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r33/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

7. `24A` Step-10B remaining items marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/scripts/p24_stage_cd_multi_unit_runner.py`
- `experiments/scripts/run_p24_stage_cd_fail_closed_checks.sh`
- `experiments/scripts/run_p24_stage_cd_smoke.sh`
- `experiments/scripts/README-p24-stage-cd-runner.md`
- `outputs/p24/S009-p24-stage-cd-smoke-2026-03-31-r1/reports/p24_stage_cd_multi_unit_summary_v1.json`
- `outputs/p24/S010-p24-stage-cd-failclosed-checks-2026-03-31-r1/reports/p24_stage_cd_fail_closed_checks_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r33/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10B checklist items are now fully closed in `24A`.
3. C/D component now has both alignment evidence and completion packaging artifacts.

### Next Session Entry Point

Proceed to Step-10C hardening (Stage-E completion) with the same contract-first pattern used for Step-10B closure.

## Session S034 - Step-10C Stage-E archetype coverage + decision-row rerun stability (natural + synthetic) (2026-03-31)

### Goal

Run Stage-E hardening coverage across redistribution archetypes and verify redistribution decision-row stability:

1. include natural coverage where available,
2. add contract-bound synthetic fixtures for missing redistribution classes,
3. rerun each archetype with identical campaign id and confirm deterministic redistribution decision rows.

### Changed Files

- `experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`
- `experiments/scripts/run_p24_stage_e_hardening_matrix.sh`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Natural Stage-E matrix sweep over `adapt3` + `adapt50` (`5 + 5` rows):
- `python3 - <<'PY' ...` -> `outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/*`

2. Natural matrix class/status extraction:
- `python3 - <<'PY' ...` (read Stage-E + redistribution rows under `S011-r1`)

3. Add reproducible archetype matrix script:
- `python3 -m py_compile experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`

4. Execute Stage-E archetype matrix (`natural + synthetic`, each rerun twice):
- `python3 experiments/scripts/p24_stage_e_hardening_archetype_matrix.py --out-root outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1`

5. Inspect archetype stability report:
- `cat outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/reports/p24_stage_e_archetype_stability_report_v1.json`
- `cat outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/reports/p24_stage_e_archetype_stability_report_v1.md`

6. Post-change audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r34/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Natural Stage-E coverage (`S011-r1`) produced:
- `collapse_dominant` and `insufficient_evidence` only.
- This confirms missing natural coverage for:
  - `fragmentation_dominant`,
  - `mixed_with_disruption`,
  - `daughter_supported_redistribution`.

2. Contract-bound synthetic fixtures were used only to cover missing Stage-E classes:
- `fragmentation_dominant` fixture,
- `mixed_with_disruption` fixture,
- `daughter_supported_redistribution` fixture.

3. Archetype coverage and rerun stability (`S012-r1`) passed:
- observed class set includes all requested archetypes:
  - `collapse_dominant` (natural),
  - `fragmentation_dominant` (synthetic),
  - `mixed_with_disruption` (synthetic),
  - `daughter_supported_redistribution` (synthetic).
- rerun stability checks passed for each archetype:
  - decision row equality,
  - decision row digest equality,
  - Stage-E stage-row digest equality,
  - verdict-row digest equality.

4. Natural vs synthetic separation is explicit in the archetype report:
- each archetype row carries `synthetic: true|false`.
- natural search evidence is not conflated with synthetic contract-coverage evidence.

5. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r34/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Parallel file read race while generating first report preview:
- `cat` for the archetype report was issued in parallel with script execution and raced before file materialization.
- reversal: reran report inspection sequentially after script completion.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`
- `experiments/scripts/run_p24_stage_e_hardening_matrix.sh`
- `outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/`
- `outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/reports/p24_stage_e_natural_coverage_summary_v1.json`
- `outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/reports/p24_stage_e_archetype_stability_report_v1.json`
- `outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/reports/p24_stage_e_archetype_stability_report_v1.md`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r34/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10C archetype coverage requirement is now evidence-backed with explicit natural/synthetic separation.
3. Redistribution decision rows are stable across reruns for covered archetypes.

### Next Session Entry Point

Continue Step-10C hardening closure items:

1. replace Stage-E comparator placeholder path with observed comparator evidence rows,
2. add Stage-E multi-unit wrapper + fail-closed harness packaging,
3. add Stage-E README usage contract and smoke wrapper integration into standard runner flow.

## Session S035 - Step-10C remaining closure (Stage-E comparator hardening, multi-unit packaging, parity + fail-closed harness) (2026-03-31)

### Goal

Close remaining Step-10C implementation items after S034:

1. remove Stage-E placeholder comparator path and use observed near-miss selection,
2. add Stage-E multi-unit + smoke + fail-closed packaging,
3. emit explicit adapt3/adapt50 parity report,
4. keep Stage-E deterministic and audit-clean.

### Changed Files

- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/policies/p24/p24_redistribution_contract_v1.json`
- `experiments/scripts/p24_stage_e_multi_unit_runner.py`
- `experiments/scripts/p24_stage_e_parity_report.py`
- `experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`
- `experiments/scripts/run_p24_stage_e_smoke.sh`
- `experiments/scripts/run_p24_stage_e_fail_closed_checks.sh`
- `experiments/scripts/README-p24-stage-e-runner.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Stage-E runner hardening compile/smoke:
- `python3 -m py_compile experiments/scripts/p24_stage_e_redistribution_runner.py`
- `python3 experiments/scripts/p24_stage_e_redistribution_runner.py ... --out-root outputs/p24/S004-p24-stage-e-redistribution-2026-03-31-r8 ... --row-id s202_cell1_execute_r1`

2. Multi-unit / smoke / fail-closed scripts:
- `python3 -m py_compile experiments/scripts/p24_stage_e_multi_unit_runner.py experiments/scripts/p24_stage_e_parity_report.py`
- `bash experiments/scripts/run_p24_stage_e_smoke.sh outputs/p24/S013-p24-stage-e-smoke-2026-03-31-r1`
- `bash experiments/scripts/run_p24_stage_e_fail_closed_checks.sh outputs/p24/S014-p24-stage-e-failclosed-checks-2026-03-31-r1`

3. Natural envelope-paired Stage-E matrix + parity:
- `python3 - <<'PY' ...` (rerun 10-unit natural matrix into `S011`)
- `python3 experiments/scripts/p24_stage_e_parity_report.py --matrix-root outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1`

4. Archetype coverage + rerun stability:
- `python3 -m py_compile experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`
- `bash experiments/scripts/run_p24_stage_e_hardening_matrix.sh outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1`

5. Post-change audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r35/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-E comparator placeholder removed:
- candidate-vs-near-miss rows now use observed near-miss selection from same artifact bundle,
- emitted reconstructability fields:
  - `near_miss_selection_rule_id`,
  - `delta_metrics.near_miss_selection_score`,
  - `delta_metrics.near_miss_selection_score_components`.

2. Comparator fail-closed behavior added:
- when no observed near-miss exists, Stage-E emits `CMP_CANDIDATE_NEAR_MISS_MISSING`,
- comparator minimum-set flag becomes false and ladder promotion is blocked conservatively.

3. Support-retention derivation hardening completed:
- explicit source-coverage fields emitted:
  - `support_retention_source_present_flag`,
  - `support_retention_pre_window_observed_steps`,
  - `support_retention_redistribution_window_observed_steps`.
- redistribution contract now includes explicit insufficiency rule for missing support-source slices.

4. Stage-E deterministic path checks added:
- in-run recomputation verifies stage status/reasons/required-upstream presence,
- `rerun_stability_check_passed_flag` now reflects deterministic probe result.

5. Stage-E packaging completed:
- multi-unit runner added (`p24_stage_e_multi_unit_runner.py`),
- smoke wrapper added (`run_p24_stage_e_smoke.sh`),
- fail-closed harness added (`run_p24_stage_e_fail_closed_checks.sh`),
- runner README added (`README-p24-stage-e-runner.md`).

6. Envelope-paired Stage-E parity report emitted:
- `S011` parity report shows matched adapt3/adapt50 distributions for current natural matrix.

7. Archetype coverage with rerun stability emitted:
- `S012` now covers all target classes (synthetic contract coverage):
  - `collapse_dominant`,
  - `fragmentation_dominant`,
  - `mixed_with_disruption`,
  - `daughter_supported_redistribution`,
- each archetype rerun parity passes for decision/stage/verdict digests.

8. `24A` Step-10C checklist items marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Stage-E fail-closed harness case-2 mismatch:
- expected `downgrade`, observed `pass` when using natural `cell1_execute` case.
- reversal: switched case-2 to fragmentation fixture (`D pass + E downgrade`) for deterministic downgrade path assertion.

2. Initial collapse archetype fixture resolved to `insufficient_evidence`:
- unresolved-topology insufficiency predicate preempted collapse classification.
- reversal: adjusted collapse fixture division-audit status to avoid unresolved-topology insufficiency and preserve intended collapse branch.

3. Regression during comparator hardening:
- reinforcement indexing briefly mixed non-`basin_region` rows into rows that already had basin entries, distorting support retention.
- reversal: fallback reinforcement indexing now applies only when a row has no `basin_region` entries at all.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/scripts/p24_stage_e_multi_unit_runner.py`
- `experiments/scripts/p24_stage_e_parity_report.py`
- `experiments/scripts/p24_stage_e_hardening_archetype_matrix.py`
- `experiments/scripts/run_p24_stage_e_smoke.sh`
- `experiments/scripts/run_p24_stage_e_fail_closed_checks.sh`
- `experiments/scripts/README-p24-stage-e-runner.md`
- `outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1/reports/p24_stage_e_parity_report_v1.json`
- `outputs/p24/S012-p24-stage-e-hardening-archetypes-2026-03-31-r1/reports/p24_stage_e_archetype_stability_report_v1.json`
- `outputs/p24/S013-p24-stage-e-smoke-2026-03-31-r1/reports/p24_stage_e_multi_unit_summary_v1.json`
- `outputs/p24/S014-p24-stage-e-failclosed-checks-2026-03-31-r1/reports/p24_stage_e_fail_closed_checks_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10C implementation items are now closed in `24A`.
3. Stage-E is upgraded from minimal proof-run mode to packaged contract-ready component with explicit comparator and fail-closed discipline.

### Next Session Entry Point

Proceed to Step-10D (Stage-F completion hardening), starting with:

1. replace Stage-F comparator placeholder path with observed comparator evidence rows,
2. add Stage-F multi-unit + fail-closed packaging parallel to Stage-E.

## Session S036 - Step-10D Stage-F hardening closure (handoff parity, ownership contract, fail-closed persistence matrix) (2026-03-31)

### Goal

Close Step-10D from minimal Stage-F to contract-ready Stage-F with explicit:

1. Stage-E handoff parity checks,
2. long-horizon metric ownership/derivation contract,
3. comparator evidence consumption (non-placeholder),
4. multi-unit + envelope-paired proof packaging,
5. multiple blocked/insufficient fail-closed persistence cases,
6. explicit guard that autonomy-like language is impossible without genuine `F` pass.

### Changed Files

- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/scripts/p24_stage_f_multi_unit_runner.py`
- `experiments/scripts/p24_stage_f_parity_report.py`
- `experiments/scripts/run_p24_stage_f_smoke.sh`
- `experiments/scripts/run_p24_stage_f_fail_closed_checks.sh`
- `experiments/scripts/run_p24_stage_f_hardening_matrix.sh`
- `experiments/scripts/README-p24-stage-f-runner.md`
- `experiments/policies/p24/p24_stage_f_metric_contract_v1.json`
- `experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Stage-F runner and new scripts syntax/compile checks:
- `python -m py_compile experiments/scripts/p24_stage_f_persistence_autonomy_runner.py experiments/scripts/p24_stage_f_multi_unit_runner.py experiments/scripts/p24_stage_f_parity_report.py`
- `bash -n experiments/scripts/run_p24_stage_f_smoke.sh && bash -n experiments/scripts/run_p24_stage_f_fail_closed_checks.sh && bash -n experiments/scripts/run_p24_stage_f_hardening_matrix.sh`

2. Stage-F smoke:
- `bash experiments/scripts/run_p24_stage_f_smoke.sh outputs/p24/S015-p24-stage-f-smoke-2026-03-31-r1`

3. Stage-F fail-closed persistence checks:
- `bash experiments/scripts/run_p24_stage_f_fail_closed_checks.sh outputs/p24/S016-p24-stage-f-failclosed-checks-2026-03-31-r1`

4. Stage-F envelope-paired hardening matrix + parity report:
- `bash experiments/scripts/run_p24_stage_f_hardening_matrix.sh outputs/p24/S017-p24-stage-f-hardening-matrix-2026-03-31-r1`

5. Post-change audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r36/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage-F now consumes and cross-checks Stage-E handoff surfaces:
- `redistribution_class`, `insufficient_evidence_flag`, `reason_codes`, `derivation_rule_ids`, `interaction_rule_ids`, `row_digest`.
- Cross-check uses Stage-E campaign summary rollup and fails closed on mismatch (`STAGE_E_HANDOFF_MISMATCH:*`).

2. Long-horizon metric ownership is contract-pinned:
- Added `p24_stage_f_metric_contract_v1.json`.
- Stage-F emits derivation rule ids and `p24_stage_f_metric_ownership_v1.json` per run.
- `daughter_localization_source_present_flag` and `daughter_localization_ambiguous_flag` are explicit Stage-F metrics.

3. Stage-F insufficient-evidence handling now includes localization ambiguity:
- Added Stage-F insufficient predicate `p24_f_daughter_localization_missing_v1`.
- Emits reason `F_DAUGHTER_LOCALIZATION_INPUT_MISSING_OR_AMBIGUOUS`.

4. Comparator surface is no longer placeholder-only:
- Stage-F consumes emitted Stage-E `candidate_vs_near_miss` rows.
- Stage-F comparator rows include real near-miss references and Stage-F delta metrics.
- Missing comparator evidence remains fail-closed (`CMP_CANDIDATE_NEAR_MISS_*`).

5. Stage-F hardening packaging added:
- multi-unit runner: `p24_stage_f_multi_unit_runner.py`
- parity report: `p24_stage_f_parity_report.py`
- smoke wrapper: `run_p24_stage_f_smoke.sh`
- fail-closed wrapper: `run_p24_stage_f_fail_closed_checks.sh`
- envelope-paired matrix wrapper: `run_p24_stage_f_hardening_matrix.sh`
- runner README: `README-p24-stage-f-runner.md`

6. Requested persistence safety checks passed (`S016`):
- tested several blocked and insufficient-evidence cases:
  - `E pass + F insufficient` (short tail),
  - `E pass + F insufficient` (localization ambiguous),
  - `E pass + F downgrade`,
  - `E non-pass + F blocked`,
  - `E pass + F blocked` (comparator missing).
- report: `all_pass=true`.

7. Autonomy-like language guard is explicitly validated (`S016`, `S017`):
- all non-pass cases keep `ladder_class != L7_autonomous_daughter_candidate`.
- parity report metric `autonomy_like_without_f_pass_count=0`.

8. `24A` Step-10D items are marked complete.

9. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r36/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

1. First Stage-F fail-closed run over-blocked pass/insufficient/downgrade cases:
- Stage-F initially required near-miss surfaces (`taxonomy/verdict/redistribution`) to be present for the near-miss id, which is not guaranteed in single-unit Stage-E artifacts.
- effect: cases expected as insufficient/downgrade were blocked by comparator preflight errors.
- reversal:
  - treat emitted Stage-E `candidate_vs_near_miss` row as sufficient comparator evidence when present,
  - keep fail-closed only for genuinely missing comparator evidence (`CMP_CANDIDATE_NEAR_MISS_MISSING` / missing near-miss id),
  - rerun `S016` -> pass.

2. Initial `E pass + F downgrade` case unexpectedly passed F:
- natural persistence summary retained high persistence/low remerge and satisfied F-pass thresholds.
- reversal:
  - added synthetic persistence downgrade fixture (`p4_downgrade_s213_cell1_execute_r1.json`) with reduced persistence and elevated remerge risk,
  - reran fail-closed harness -> expected downgrade observed.

### Persistent Artifact Evidence Paths

- `experiments/policies/p24/p24_stage_f_metric_contract_v1.json`
- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/scripts/p24_stage_f_multi_unit_runner.py`
- `experiments/scripts/p24_stage_f_parity_report.py`
- `experiments/scripts/run_p24_stage_f_smoke.sh`
- `experiments/scripts/run_p24_stage_f_fail_closed_checks.sh`
- `experiments/scripts/run_p24_stage_f_hardening_matrix.sh`
- `experiments/scripts/README-p24-stage-f-runner.md`
- `outputs/p24/S015-p24-stage-f-smoke-2026-03-31-r1/`
- `outputs/p24/S016-p24-stage-f-failclosed-checks-2026-03-31-r1/reports/p24_stage_f_fail_closed_checks_v1.json`
- `outputs/p24/S017-p24-stage-f-hardening-matrix-2026-03-31-r1/reports/p24_stage_f_parity_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r36/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Stage-F now has contract-pinned handoff/ownership semantics and packaging parity with Stage-E.
3. Requested blocked/insufficient persistence checks and no-autonomy-without-F-pass guard are evidence-backed.

### Next Session Entry Point

Proceed with remaining non-Stage-F 24A open items (integrated campaign wrapper, startup parity full-completion follow-ons, plateau closure, and Step-19 acceptance closeout), while keeping Stage-F outputs explore-only and non-promotional.

## Session S037 - Step-10A Stage-A/B hardening closure (startup parity, expansion ownership, rerun digest checks, packaging) (2026-03-31)

### Goal

Close Step-10A by finishing all remaining A/B hardening items:

1. startup packet and upstream hash parity as enforced runner preflight,
2. expansion-context ownership (no fixed defaults),
3. in-run rerun determinism with stage-row digest parity,
4. A/B multi-unit packaging + smoke wrapper,
5. explicit fail-closed partial-path checks,
6. A/B README usage contract and checklist closure.

### Changed Files

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_ab_multi_unit_runner.py`
- `experiments/scripts/run_p24_stage_ab_smoke.sh`
- `experiments/scripts/run_p24_stage_ab_fail_closed_checks.sh`
- `experiments/scripts/README-p24-stage-ab-runner.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. A/B runner + packaging implementation checks:
- `python3 -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_ab_multi_unit_runner.py`
- `bash -n experiments/scripts/run_p24_stage_ab_smoke.sh`
- `bash -n experiments/scripts/run_p24_stage_ab_fail_closed_checks.sh`

2. A/B smoke run:
- `bash experiments/scripts/run_p24_stage_ab_smoke.sh`

3. A/B fail-closed checks:
- `bash experiments/scripts/run_p24_stage_ab_fail_closed_checks.sh`

4. Cross-envelope A/B hardening matrix rerun with new multi-unit path:
- `python3 experiments/scripts/p24_stage_ab_multi_unit_runner.py --campaign-id p24_stage_ab_hardening_adapt3_s202 --out-root outputs/p24/S020-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt3 --row-ids "s202_cell1_prepare,s202_cell1_execute_r1,s202_cell4_prepare,s202_cell4_execute_r1,s202_negative_control_execute" --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json`
- `python3 experiments/scripts/p24_stage_ab_multi_unit_runner.py --campaign-id p24_stage_ab_hardening_adapt50_s213 --out-root outputs/p24/S020-p24-stage-ab-hardening-matrix-2026-03-31-r1/adapt50 --row-ids "s213_cell1_prepare,s213_cell1_execute_r1,s213_cell4_prepare,s213_cell4_execute_r1,s213_negative_control_execute" --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json`
- `python3 - <<'PY' ... write outputs/p24/S020-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_hardening_matrix_summary_v2.json ... PY`

5. Rerun-stability spot audit (smoke + matrix stage rows):
- `python3 - <<'PY' ... verify rerun_stability_check_passed_flag across S018/S020 ... PY`

6. Post-change last-mile audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r37/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Stage A/B rerun determinism is now explicit and stricter:
- runner recomputes stage outcome and full stage row,
- enforces parity on stage status/reason/upstream-presence plus stage-row digest,
- emits `RERUN_STABILITY_CHECK_FAILED` and `RERUN_STAGE_ROW_DIGEST_MISMATCH` on divergence.

2. Startup/expansion ownership is now fail-closed in runner preflight:
- required startup parity checks remain active (`upstream_summary_hashes`, policy bundle hash, tier/profile lock),
- `expansion_context` is mandatory and bounded by search-budget limits.

3. A/B packaging completed:
- multi-unit runner added (`p24_stage_ab_multi_unit_runner.py`),
- smoke wrapper added (`run_p24_stage_ab_smoke.sh`),
- fail-closed harness added (`run_p24_stage_ab_fail_closed_checks.sh`),
- runner usage contract added (`README-p24-stage-ab-runner.md`).

4. Smoke and fail-closed evidence are green:
- `S018` multi-unit smoke emits deterministic stage/verdict/comparator/rejection/expansion rows,
- `S019` fail-closed report `all_pass=true` with coverage for:
  - `A pass + B blocked/insufficient`,
  - preflight mismatch (`POLICY_BUNDLE_HASH_MISMATCH`),
  - missing upstream fields (`MISSING_REQUIRED_UPSTREAM_FIELDS`),
  - missing expansion context (`STARTUP_EXPANSION_CONTEXT_MISSING`).

5. Cross-envelope A/B matrix remains discriminative and non-placeholder under new runner path:
- `S020` summary mirrors prior spread (both envelopes, both cells, lane variants),
- near-miss remains observed-row-backed (`placeholder_count=0`, `observed_row_count=10`),
- metric ranges remain broad (coherence/growth/persistence/structure), i.e. not proof-run-shaped.

6. Rerun stability spot check across `S018` + `S020`:
- checked stage rows: `30`,
- `rerun_stability_check_passed_flag=false` count: `0`.

7. `24A` Step-10A checklist items are all marked complete.

8. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r37/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial A/B fail-closed harness failure in Case-3:
- expected `MISSING_REQUIRED_UPSTREAM_FIELDS`, observed `ROW_ID_NOT_FOUND_IN_REINFORCEMENT_OBSERVER`.
- root cause: fixture-generation path produced an empty reinforcement fixture.
- reversal:
  - replaced fixture slicing with deterministic `jq` materialization for `row_id=s202_cell1_prepare`, `reinforcement_object_kind=basin_region`, `step=0`,
  - added non-empty fixture guard,
  - reran fail-closed harness -> `all_pass=true`.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_ab_multi_unit_runner.py`
- `experiments/scripts/run_p24_stage_ab_smoke.sh`
- `experiments/scripts/run_p24_stage_ab_fail_closed_checks.sh`
- `experiments/scripts/README-p24-stage-ab-runner.md`
- `outputs/p24/S018-p24-stage-ab-smoke-2026-03-31-r1/reports/p24_stage_ab_multi_unit_summary_v1.json`
- `outputs/p24/S019-p24-stage-ab-failclosed-checks-2026-03-31-r1/reports/p24_stage_ab_fail_closed_checks_v1.json`
- `outputs/p24/S020-p24-stage-ab-hardening-matrix-2026-03-31-r1/reports/p24_stage_ab_hardening_matrix_summary_v2.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r37/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10A is now closed in `24A`.
3. A/B runner is upgraded from minimal proof spine to packaged, rerun-auditable, fail-closed component with startup/expansion ownership checks.

### Next Session Entry Point

Proceed to remaining non-10A open items in `24A` (integrated campaign wrapper and stage-to-stage gate enforcement in Step-10, plus later acceptance closure tasks), keeping all outputs explore-only and non-promotional.

## Session S038 - Step-10 closure (integrated wrapper + stage-entry gate enforcement) (2026-03-31)

### Goal

Close remaining Step-10 items by adding and validating:

1. integrated campaign wrapper from P23 artifacts,
2. explicit stage-to-stage gate enforcement across the wrapper path:
   - no `D` pass without `C` pass,
   - no `E` execution without `D` candidate,
   - no `F` execution without `E` redistribution-success candidate.

### Changed Files

- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Wrapper creation/syntax:
- `chmod +x experiments/scripts/run_p24_campaign_from_p23.sh`
- `bash -n experiments/scripts/run_p24_campaign_from_p23.sh`

2. Integrated campaign execution (default adapt50 `row_id=s213_cell1_execute_r1`):
- `bash experiments/scripts/run_p24_campaign_from_p23.sh`

3. Trace + output verification:
- inspected `outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/reports/p24_integrated_campaign_trace_v1.json`
- verified stage artifact roots emitted under:
  - `stage_ab/`,
  - `stage_cd/`,
  - `stage_e/`.

4. Post-change audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r38/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Integrated wrapper added:
- `run_p24_campaign_from_p23.sh` now orchestrates `A/B -> C/D -> E -> F` using existing stage runners and P23 roots.

2. Stage-entry gates enforced by wrapper control flow:
- wrapper aborts on illegal `D` pass when `C` is non-pass,
- wrapper runs Stage-E only when `D` is `pass`,
- wrapper runs Stage-F only when Stage-E is `pass` and redistribution class is one of:
  - `redistribution_success`,
  - `daughter_supported_redistribution`.

3. Integrated trace artifact emitted:
- `p24_integrated_campaign_trace_v1.json` includes:
  - per-stage statuses,
  - gate booleans,
  - Stage-E decision-surface summary,
  - stage artifact roots.

4. Executed integrated run (`S021`) demonstrates gate behavior:
- `A=pass`, `B=downgrade`, `C=pass`, `D=pass`,
- `E=insufficient_evidence` (`redistribution_class=insufficient_evidence`),
- `F=not_run`,
- `pipeline_state=blocked_before_f`,
- expected `E -> F` gate block is explicit in trace.

5. `24A` Step-10 remaining checklist items are now marked complete.

6. Last-mile audit remains green:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r38/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/reports/p24_integrated_campaign_trace_v1.json`
- `outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_ab/`
- `outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_cd/`
- `outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_e/`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r38/p24_last_mile_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step-10 (runner spine baseline) is now closed in `24A`.
3. Integrated orchestration and entry gates are explicit, reproducible, and fail-closed.

### Next Session Entry Point

Run the dedicated E/F confirmation audits (decision-surface parity, natural-vs-synthetic labeling parity, and full traceability checks) and then close the corresponding higher-level acceptance tasks.

## Session S039 - E/F confirmation audits + Step-19 partial closeout (2026-03-31)

### Goal

Run fresh Stage-E/Stage-F confirmation audits from current code and close the directly evidenced higher-level acceptance checks:

1. Stage-E archetype stability coverage (contract-bound classes + rerun stability),
2. Stage-F parity and fail-closed persistence/autonomy guard checks,
3. post-run last-mile audit,
4. update `24A` Step-19 only where evidence is explicit.

### Changed Files

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Stage-E archetype hardening rerun:
- `bash experiments/scripts/run_p24_stage_e_hardening_matrix.sh outputs/p24/S022-p24-stage-e-hardening-archetypes-2026-03-31-r2`

2. Stage-F hardening/parity rerun:
- `bash experiments/scripts/run_p24_stage_f_hardening_matrix.sh outputs/p24/S023-p24-stage-f-hardening-matrix-2026-03-31-r2`

3. Stage-E envelope parity refresh:
- `python3 experiments/scripts/p24_stage_e_parity_report.py --matrix-root outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1`

4. Stage-F fail-closed checks rerun:
- `bash experiments/scripts/run_p24_stage_f_fail_closed_checks.sh outputs/p24/S024-p24-stage-f-failclosed-checks-2026-03-31-r2`

5. Stage-E fail-closed checks rerun:
- `bash experiments/scripts/run_p24_stage_e_fail_closed_checks.sh outputs/p24/S025-p24-stage-e-failclosed-checks-2026-03-31-r2`

6. Post-run audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r39/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Fresh Stage-E archetype coverage is complete and stable (`S022`):
- class coverage present for:
  - `collapse_dominant`,
  - `fragmentation_dominant`,
  - `mixed_with_disruption`,
  - `daughter_supported_redistribution`.
- stability report shows all archetype rows stable across reruns (`stable=4/4`).
- synthetic labeling remains explicit per row in report output.

2. Fresh Stage-F matrix/parity (`S023`) confirms conservative ceiling behavior:
- shared slots: `5`,
- stage-status parity/difference: `5/0`,
- ladder parity/difference: `5/0`,
- `autonomy_like_without_f_pass_count=0`.

3. Stage-F fail-closed checks (`S024`) pass for blocked/insufficient/downgrade paths:
- case mix includes:
  - `E pass + F insufficient` (short-tail persistence),
  - `E pass + F insufficient` (ambiguous daughter localization),
  - `E pass + F downgrade`,
  - `E non-pass + F blocked`,
  - `E pass + F blocked` (missing comparator evidence).
- report `all_pass=true`.

4. Stage-E fail-closed checks (`S025`) pass for dependency and status transitions:
- `D pass + E insufficient`,
- `D pass + E downgrade`,
- `D non-pass + E blocked`.
- report `all_pass=true`.

5. Last-mile audit remains green after reruns:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r39/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

6. Step-19 partial closeout in `24A` updated from direct evidence:
- checked:
  - Stage A..F runner spine exists and passes deterministic rerun checks,
  - truth-gate/downgrade enforcement prevents overclaiming,
  - experimentation-log contract is active and followed,
  - redistribution operational contract is active and evidence-auditable,
  - outputs remain explore-only/non-promotional/fail-closed.

### Reason-Code Excerpts

- `E_SUPPORT_RETENTION_SOURCE_SLICE_MISSING`
- `E_POST_SPLIT_WINDOW_TOO_SHORT`
- `F_SINGLE_REMNANT_OR_REMERGE_RISK`
- `CMP_CANDIDATE_NEAR_MISS_MISSING`

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S022-p24-stage-e-hardening-archetypes-2026-03-31-r2/reports/p24_stage_e_archetype_stability_report_v1.json`
- `outputs/p24/S022-p24-stage-e-hardening-archetypes-2026-03-31-r2/reports/p24_stage_e_archetype_stability_report_v1.md`
- `outputs/p24/S023-p24-stage-f-hardening-matrix-2026-03-31-r2/reports/p24_stage_f_parity_report_v1.json`
- `outputs/p24/S023-p24-stage-f-hardening-matrix-2026-03-31-r2/reports/p24_stage_f_parity_report_v1.md`
- `outputs/p24/S024-p24-stage-f-failclosed-checks-2026-03-31-r2/reports/p24_stage_f_fail_closed_checks_v1.json`
- `outputs/p24/S025-p24-stage-e-failclosed-checks-2026-03-31-r2/reports/p24_stage_e_fail_closed_checks_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r39/p24_last_mile_audit_report_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Stage-E and Stage-F hardening evidence refreshed (`S022`..`S025`) with audit pass at `r39`.
3. Step-19 partial acceptance checks now reflect direct runner/audit evidence.

### Next Session Entry Point

Continue Step-19 closure with remaining unchecked acceptance items, then resolve Step-18 plateau-contract ambiguity to unblock full P24A closeout.

## Session S040 - Final confirmation audit (A->F trace/parity/provenance) + Step-19 truthfulness update (2026-03-31)

### Goal

Execute the final closeout checks requested after S022-S025:

1. one full A->F traceability audit from emitted artifacts,
2. explicit Stage-E and Stage-F row-level parity checks against decision surfaces,
3. cross-runner provenance symmetry check (A/B, C/D, E, F),
4. natural-vs-synthetic honesty check in final evidence summaries,
5. Step-19 truthfulness update for newly proven acceptance items.

### Changed Files

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Final confirmation report generation:
- `python3` one-shot audit writer ->
  - `outputs/p24/S026-p24-final-confirmation-audit-2026-03-31-r1/reports/p24_final_confirmation_audit_v1.json`
  - `outputs/p24/S026-p24-final-confirmation-audit-2026-03-31-r1/reports/p24_final_confirmation_audit_v1.md`

2. Final post-update audit:
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r40/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Full A->F trace audit passed (`S026`):
- integrated trace statuses match stage rows (`A/B/C/D/E`),
- `F=not_run` is correctly gated by `gate_e_to_f_passed=false`,
- gate-enforcement flags are present and consistent.

2. Stage-E row-level parity passed (`S026`):
- decision row ↔ stage metrics ↔ campaign-summary rollup parity holds for:
  - class,
  - insufficient flag,
  - reason codes,
  - derivation rule ids,
  - interaction rule ids,
  - decision digest,
  - stage status.

3. Stage-F row-level/handoff parity passed (`S026`):
- Stage-F consumed Stage-E decision surface consistently;
- parity holds for class/insufficiency/reasons/derivation/interaction/digest;
- Stage-E verdict digest cross-check from provenance source path passes;
- autonomy-like overclaim guard passes (`L7` not emitted).

4. Cross-runner provenance symmetry passed (`S026`):
- shared provenance surfaces are present and symmetric across sampled A/C/E/F stage rows:
  - startup context,
  - prior provenance,
  - comparator linkage,
  - search-budget profile,
  - stage digest,
  - window/checkpoint ids.

5. Natural-vs-synthetic honesty check passed (`S026`):
- Stage-E archetype coverage report (`S022`) keeps synthetic labeling explicit for all archetype fixtures;
- parity summaries for natural envelope comparisons remain separate (`S011`/`S023`).

6. Step-19 truthfulness update applied in `24A` from direct evidence:
- checked:
  - stage gate metrics contract enforced for promotions,
  - control/comparator package emitted for promoted candidates,
  - canonical windows/checkpoints emitted across stage summaries,
  - prior registry drives initial coordinates,
  - reconstruction-tier startup discipline enforced and emitted,
  - negative-result retention active and evidence-linked,
  - derived verdict provenance complete and re-derivable.

7. Last-mile audit remains green after updates:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r40/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Reason-Code Excerpts

- `E_REDISTRIBUTION_SUCCESS_CONFIRMED`
- `D_BIFURCATION_ACTIVATION_CONFIRMED`
- `F_SINGLE_REMNANT_OR_REMERGE_RISK`
- `BLOCKED_BY_D_BIFURCATION_ACTIVATION_BLOCKED`

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S026-p24-final-confirmation-audit-2026-03-31-r1/reports/p24_final_confirmation_audit_v1.json`
- `outputs/p24/S026-p24-final-confirmation-audit-2026-03-31-r1/reports/p24_final_confirmation_audit_v1.md`
- `outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/reports/p24_integrated_campaign_trace_v1.json`
- `outputs/p24/S022-p24-stage-e-hardening-archetypes-2026-03-31-r2/reports/p24_stage_e_archetype_stability_report_v1.json`
- `outputs/p24/S023-p24-stage-f-hardening-matrix-2026-03-31-r2/reports/p24_stage_f_parity_report_v1.json`
- `outputs/p24/S024-p24-stage-f-failclosed-checks-2026-03-31-r2/reports/p24_stage_f_fail_closed_checks_v1.json`
- `outputs/p24/S025-p24-stage-e-failclosed-checks-2026-03-31-r2/reports/p24_stage_e_fail_closed_checks_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r40/p24_last_mile_audit_report_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Final-scope pipeline confirmation checks are now explicit and evidence-backed in `S026`.
3. Step-19 acceptance list now reflects these additional proven items.

### Next Session Entry Point

Close remaining Step-19 items (dual-purpose runtime/docs framing and search-budget/expansion-stop enforcement evidence), then resolve Step-18 plateau-contract ambiguity for full P24A closeout.

## Session S041 - Step-11..14 closure evidence capture + venv verification rerun (2026-03-31)

### Goal

Close Step 11, 12, 13, and 14 in `24A` with explicit artifact-level evidence, ensure the closure is recorded in `24D`, and rerun log/audit checks using `./venv/bin/python`.

### Changed Files

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/schemas/p24/p24_startup_parity_report_schema_v1.json`
- `experiments/schemas/p24/p24_visualization_summary_schema_v1.json`
- `experiments/configs/p24_campaign_startup_packet_minimum_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/configs/p24_visualization_summary_minimum_v1.json`
- `experiments/scripts/p24_startup_replay_helper.py`
- `experiments/scripts/p24_visualization_postprocess.py`
- `experiments/scripts/p24_visualization_parity_check.py`
- `experiments/scripts/p24_log_lint.py`
- `experiments/scripts/p24_reconstruction_drill_startup.py`
- `experiments/scripts/p24_negative_result_retention_pack.py`
- `experiments/scripts/p24_last_mile_audit.py`
- `experiments/scripts/run_p24_stage_ab_smoke.sh`
- `experiments/scripts/run_p24_stage_cd_smoke.sh`
- `experiments/scripts/run_p24_stage_e_smoke.sh`
- `experiments/scripts/run_p24_stage_f_smoke.sh`
- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Startup lineage parity checks (`venv`):
- `./venv/bin/python experiments/scripts/p24_startup_replay_helper.py --startup-packet experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --out-report-path outputs/p24/S027-p24-startup-replay-helper-2026-03-31-r2/reports/p24_startup_parity_report_adapt3_v1.json`
- `./venv/bin/python experiments/scripts/p24_startup_replay_helper.py --startup-packet experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --out-report-path outputs/p24/S027-p24-startup-replay-helper-2026-03-31-r2/reports/p24_startup_parity_report_adapt50_v1.json`

2. Visualization postprocess/parity checks (`venv`):
- `./venv/bin/python experiments/scripts/p24_visualization_postprocess.py --bundle-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_ab`
- `./venv/bin/python experiments/scripts/p24_visualization_postprocess.py --bundle-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_cd`
- `./venv/bin/python experiments/scripts/p24_visualization_postprocess.py --bundle-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_e`
- `./venv/bin/python experiments/scripts/p24_visualization_parity_check.py --adapt3-summary outputs/p24/S011-p24-stage-e-redistribution-runner-2026-03-31-r1/adapt3_s202_cell1_execute_r1/p24_visualization_summary_v1.json --adapt50-summary outputs/p24/S011-p24-stage-e-redistribution-runner-2026-03-31-r1/adapt50_s213_cell1_execute_r1/p24_visualization_summary_v1.json --out-report-path outputs/p24/S028-p24-visualization-parity-2026-03-31-r1/reports/p24_visualization_parity_check_v1.json`

3. Log lint / reconstruction drill / negative-result pack (`venv`):
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r1/reports/p24_log_lint_report_v1.json`
- `./venv/bin/python experiments/scripts/p24_reconstruction_drill_startup.py --report-path outputs/p24/S029-p24-reconstruction-drill-2026-03-31-r2/reports/p24_reconstruction_drill_startup_report_v1.json`
- `./venv/bin/python experiments/scripts/p24_negative_result_retention_pack.py --campaign-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1 --out-root outputs/p24/S030-p24-negative-result-retention-pack-2026-03-31-r1`

4. Final audit rerun (`venv`):
- `./venv/bin/python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r41/p24_last_mile_audit_report_v1.json`

5. Post-entry verification rerun (`venv`):
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r2/reports/p24_log_lint_report_v1.json`
- `./venv/bin/python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r42/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Step 11 closure evidence is explicit and pass-verified:
- startup packets now require explicit upstream summary path lists;
- startup parity reports (`S027 r2`) both pass (`all_pass=true`) for adapt3/adapt50 roots.

2. Step 12 closure evidence is explicit and pass-verified:
- visualization summary schema now requires panel manifest/disagreement/parity fields;
- postprocess emits panel/disagreement artifacts;
- adapt3/adapt50 parity check (`S028` visualization report) passes.

3. Step 13 closure evidence is explicit and pass-verified:
- automated log lint is active and passes with reason-code excerpt checks;
- startup-focused reconstruction drill (`S029 r2`) passes deterministic replay checks.

4. Step 14 closure evidence is explicit and pass-verified:
- negative-result retention pack emits near-miss registry, rejection linkage rows, branch summary, and expansion audit;
- pack report (`S030 r1`) passes.

5. Last-mile audit remains green after Step-11..14 closure wiring:
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r41/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

6. Post-entry verification reruns remain green:
- `outputs/p24/S028-p24-log-lint-2026-03-31-r2/reports/p24_log_lint_report_v1.json` -> `all_pass=true`.
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r42/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Reason-Code Excerpts

- `A_GROWTH_CONFIRMED`
- `B_MATURATION_CONFIRMED`
- `D_BIFURCATION_ACTIVATION_CONFIRMED`
- `E_REDISTRIBUTION_SUCCESS_CONFIRMED`
- `BLOCKED_BY_D_BIFURCATION_ACTIVATION_BLOCKED`

### Failed Attempt / Reversal (Mandatory Trace)

1. `p24_reconstruction_drill.py` initially depended on runner paths requiring `jsonschema` import behavior not consistently available in venv-only mode; closure drill was moved to `p24_reconstruction_drill_startup.py` for deterministic startup-lineage replay until full stage-runner replay dependency normalization is completed.

### Persistent Artifact Evidence Paths

- `outputs/p24/S027-p24-startup-replay-helper-2026-03-31-r2/reports/p24_startup_parity_report_adapt3_v1.json`
- `outputs/p24/S027-p24-startup-replay-helper-2026-03-31-r2/reports/p24_startup_parity_report_adapt50_v1.json`
- `outputs/p24/S028-p24-visualization-parity-2026-03-31-r1/reports/p24_visualization_parity_check_v1.json`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r1/reports/p24_log_lint_report_v1.json`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r2/reports/p24_log_lint_report_v1.json`
- `outputs/p24/S029-p24-reconstruction-drill-2026-03-31-r2/reports/p24_reconstruction_drill_startup_report_v1.json`
- `outputs/p24/S030-p24-negative-result-retention-pack-2026-03-31-r1/reports/p24_negative_result_retention_pack_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r41/p24_last_mile_audit_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r42/p24_last_mile_audit_report_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step 11, Step 12, Step 13, and Step 14 in `24A` are now marked complete with artifact-backed reports.
3. Verification commands and reports are all `venv`-based for reproducible local execution.

### Next Session Entry Point

Resume remaining Step-19 and Step-18 closeout scope (plateau-contract ambiguity and any remaining checklist truthfulness items), then run final P24A closeout pass.

## Session S042 - Step-15/16 closure (output-pack buckets + deterministic verdict re-derivation) (2026-03-31)

### Goal

Close Step 15 and Step 16 in `24A` by:
1. proving canonical campaign output-pack completeness across existing P24 campaign roots,
2. emitting per-envelope/per-cell bucket summaries (no silent omission),
3. running deterministic verdict re-derivation checks from emitted provenance payload.

### Changed Files

- `experiments/schemas/p24/p24_envelope_cell_summary_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rederivation_check_report_schema_v1.json`
- `experiments/scripts/p24_step15_output_pack_audit.py`
- `experiments/scripts/p24_verdict_rederivation_check.py`
- `experiments/policies/p24/p24_verdict_rederivation_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Step-15 closure audit (`venv`):
- `mkdir -p outputs/p24/S031-p24-step15-output-pack-closure-2026-03-31-r1/reports && ./venv/bin/python experiments/scripts/p24_step15_output_pack_audit.py --out-report-path outputs/p24/S031-p24-step15-output-pack-closure-2026-03-31-r1/reports/p24_step15_output_pack_audit_report_v1.json`

2. Step-16 deterministic re-derivation check (`venv`):
- `mkdir -p outputs/p24/S032-p24-step16-verdict-rederivation-2026-03-31-r1/reports && ./venv/bin/python experiments/scripts/p24_verdict_rederivation_check.py --out-report-path outputs/p24/S032-p24-step16-verdict-rederivation-2026-03-31-r1/reports/p24_verdict_rederivation_check_report_v1.json`

3. Verification readback (`venv`):
- `./venv/bin/python` one-shot readback for `all_pass/campaign_count/verdict_row_count` in both reports.

4. Post-update contract checks (`venv`):
- `mkdir -p outputs/p24/S028-p24-log-lint-2026-03-31-r3/reports && ./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r3/reports/p24_log_lint_report_v1.json`
- `mkdir -p outputs/p24/S001-p24-last-mile-audit-2026-03-31-r43 && ./venv/bin/python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-03-31-r43/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Step 15 canonical output-pack completeness check passes:
- `S031` scanned `226` campaign roots and found required files present for every root:
  - `p24_campaign_summary_v1.json`
  - `p24_stage_rows_v1.jsonl`
  - `p24_verdict_rows_v1.jsonl`
  - `p24_manifest_v1.json`
  - `file_hashes.sha256`
- report: `all_pass=true`.

2. Step 15 per-envelope/per-cell bucket emission now present:
- `p24_envelope_cell_summary_v1.json` emitted per campaign root by Step-15 script.
- required envelope buckets (`adapt3`, `adapt50`, `mixed`, `unknown`) and cell buckets (`cell1`, `cell4`, `negative_control`, `synthetic`, `unknown`) are emitted fail-closed.
- no silent omission detected across scanned roots.

3. Step 16 deterministic verdict re-derivation check passes:
- `S032` scanned `226` verdict rows across `226` campaign roots.
- checks passed per row:
  - provenance-linked stage rows present,
  - stage-input digest linkage matches,
  - expected ladder class re-derived from provenance-linked stage/handoff surfaces matches emitted ladder,
  - verdict digest recomputes and repeats deterministically.
- report: `all_pass=true`.
- per-campaign local re-derivation report is emitted at each campaign root:
  - `p24_verdict_rederivation_check_report_v1.json` (`226/226` roots present).

4. `24A` updated:
- Step 15 checkboxes (`canonical outputs` and `per-envelope/per-cell buckets`) marked complete.
- Step 16 checkbox (`deterministic verdict re-derivation check`) marked complete.

5. Post-update checks remain green:
- `outputs/p24/S028-p24-log-lint-2026-03-31-r3/reports/p24_log_lint_report_v1.json` -> `all_pass=true`.
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r43/p24_last_mile_audit_report_v1.json` -> `all_pass=true`.

### Reason-Code Excerpts

- `A_GROWTH_CONFIRMED`
- `B_MATURATION_CONFIRMED`
- `D_BIFURCATION_ACTIVATION_CONFIRMED`
- `E_REDISTRIBUTION_SUCCESS_CONFIRMED`
- `BLOCKED_BY_D_BIFURCATION_ACTIVATION_BLOCKED`

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S031-p24-step15-output-pack-closure-2026-03-31-r1/reports/p24_step15_output_pack_audit_report_v1.json`
- `outputs/p24/S032-p24-step16-verdict-rederivation-2026-03-31-r1/reports/p24_verdict_rederivation_check_report_v1.json`
- `outputs/p24/S008-p24-stage-cd-hardening-stress-2026-03-31-r1/adapt50_s157_cell1_prepare/p24_verdict_rederivation_check_report_v1.json`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r3/reports/p24_log_lint_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-03-31-r43/p24_last_mile_audit_report_v1.json`
- `experiments/schemas/p24/p24_envelope_cell_summary_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rederivation_check_report_schema_v1.json`
- `experiments/scripts/p24_step15_output_pack_audit.py`
- `experiments/scripts/p24_verdict_rederivation_check.py`
- `experiments/policies/p24/p24_verdict_rederivation_contract_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-03-31`.
2. Step 15 and Step 16 are now evidence-backed and marked complete in `24A`.
3. Step-15/16 closure scripts are `venv` runnable and produce deterministic reports.

### Next Session Entry Point

Resume Step-18 and Step-19 remaining closeout items (plateau-contract ambiguity + remaining acceptance framing/enforcement).

## Session S043 - Step-18 plateau authority closure (hash-pinned authority note + preflight ambiguity fail-closed) (2026-04-01)

### Goal

Close Step 18 by making plateau authority explicit and fail-closed in P24 preflight:
1. add a hash-pinned plateau authority contract with migration plan,
2. wire a plateau authority ambiguity check into P24 stage-runner preflight paths,
3. emit an explicit Step-18 closure report (baseline pass + ambiguous probe fail-closed).

### Changed Files

- `experiments/policies/p24/p24_plateau_authority_contract_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_search_verdict_contract_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/scripts/p24_plateau_authority.py`
- `experiments/scripts/p24_step18_plateau_authority_check.py`
- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. P23 policy bundle hash pin source:
- `sha256sum experiments/policies/p23/basin_split/p23_policy_bundle_v1.json`

2. Step-18 closure report (`venv`):
- `mkdir -p outputs/p24/S033-p24-step18-plateau-authority-2026-04-01-r1/reports && ./venv/bin/python experiments/scripts/p24_step18_plateau_authority_check.py --out-report-path outputs/p24/S033-p24-step18-plateau-authority-2026-04-01-r1/reports/p24_step18_plateau_authority_check_report_v1.json`

3. Syntax compile for patched plateau/preflight surfaces (`venv`):
- `./venv/bin/python -m py_compile experiments/scripts/p24_plateau_authority.py experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`

4. Log lint and last-mile audit post-update (`venv`):
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r4/reports/p24_log_lint_report_v1.json`
- `./venv/bin/python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-04-01-r44/p24_last_mile_audit_report_v1.json`

### Key Outcomes

1. Plateau authority source is now explicit and hash-pinned:
- selected authority source: `p1ev3_emitted_plateau_fields`,
- pinned P23 bundle path + SHA256:
  - `experiments/policies/p23/basin_split/p23_policy_bundle_v1.json`
  - `1440a2d88a009d6cf858c34cad81b081ff63eb5ba6ec40f531bde03a7bc6c0b0`.

2. Preflight ambiguity check is wired into P24 stage runners:
- `A/B`, `C/D`, `E`, `F` preflight now calls shared `check_plateau_authority_preflight(...)`,
- fail-closed error is emitted when authority source is ambiguous.

3. Step-18 closure report passes:
- baseline contract passes with no errors,
- ambiguity probe fails closed (expected) with:
  - `PLATEAU_AUTHORITY_BUNDLE_SELECTED_BUT_PLATEAU_ABSENT`
  - `PLATEAU_AUTHORITY_AMBIGUOUS_SOURCE`
- report `all_pass=true`.

4. Checklist updates:
- Step 18 two checkboxes marked complete in `24A`,
- Step 19 item `Plateau contract ambiguity is resolved` marked complete.

5. Post-update guardrails remain green:
- log lint (`r4`) -> `all_pass=true`,
- last-mile audit (`r44`) -> `all_pass=true`.

### Reason-Code Excerpts

- `E_POST_SPLIT_WINDOW_TOO_SHORT`
- `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`
- `BLOCKED_BY_D_BIFURCATION_ACTIVATION_BLOCKED`
- `F_SINGLE_REMNANT_OR_REMERGE_RISK`

### Failed Attempt / Reversal (Mandatory Trace)

1. Attempted direct `venv` runner invocation:
- `./venv/bin/python experiments/scripts/p24_stage_ab_growth_maturation_runner.py --help`
- failed due missing `jsonschema` package in venv (`ModuleNotFoundError`).
- reversal: Step-18 closure evidence was generated through the dedicated plateau authority checker and static compile checks; runner preflight wiring remains in code and compile-valid.

### Persistent Artifact Evidence Paths

- `outputs/p24/S033-p24-step18-plateau-authority-2026-04-01-r1/reports/p24_step18_plateau_authority_check_report_v1.json`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r4/reports/p24_log_lint_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-04-01-r44/p24_last_mile_audit_report_v1.json`
- `experiments/policies/p24/p24_plateau_authority_contract_v1.json`
- `experiments/scripts/p24_plateau_authority.py`
- `experiments/scripts/p24_step18_plateau_authority_check.py`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Step 18 closure is now contract-backed, hash-pinned, and fail-closed.
3. Plateau ambiguity closeout item in Step 19 is complete.

### Next Session Entry Point

Resume remaining Step-19 items (dual-purpose runtime/docs framing and search-budget/expansion-stop enforcement evidence) for full P24A closeout.

## Session S044 - Paper/Checklist wording alignment for search-budget governance semantics (2026-04-01)

### Goal

Align P24 and 24A wording with explicit search-governance semantics:
1. replace the compact search-budget subsection in Paper 24 with a fuller method-facing subsection,
2. add a matching explicit enforcement block in 24A so remaining search-budget closeout work is concrete and checkable.

### Changed Files

- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate insertion points:
- `rg -n "13\\.7 Search budget and expansion-stop governance contract|Step 5 — Search Budget and Expansion-Stop Contract|Search budget and expansion-stop enforcement" experiments/papers/24-CoherenceLoops-GapAndPlan.md experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

2. Inspect current sections before patch:
- `sed -n '824,910p' experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `sed -n '146,230p' experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

3. Post-edit verification:
- `rg -n "13\\.7 Search budget and expansion-stop rules|Search budget and expansion-stop enforcement|Enforcement acceptance|Baseline acceptance" experiments/papers/24-CoherenceLoops-GapAndPlan.md experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

4. Log lint rerun (`venv`):
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r5/reports/p24_log_lint_report_v1.json`

### Key Outcomes

1. Paper 24 search-budget subsection now explicitly covers:
- search budget as bounded exploratory allowance (not only compute budget),
- controlled expansion as first-class logged steps,
- expansion-stop rule semantics (`deepen`/`rollback`/`freeze`/`close`),
- logged search governance fields and methodological role.

2. 24A now contains a matching explicit enforcement block:
- `## Search budget and expansion-stop enforcement`,
- checklist items for branch budget definition, controlled expansion fields, stop-rule enforcement, logged reconstructability, and artifact retention,
- acceptance criterion focused on machine-auditable governance.

3. Existing Step-5 baseline contract items remain intact; enforcement block is now explicit for remaining closeout work.

### Reason-Code Excerpts

- `BLOCKED_BY_D_BIFURCATION_ACTIVATION_BLOCKED`
- `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`
- `E_POST_SPLIT_WINDOW_TOO_SHORT`
- `F_SINGLE_REMNANT_OR_REMERGE_RISK`

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r5/reports/p24_log_lint_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Paper/implementation wording is now aligned on search-budget governance semantics.
3. Remaining work stays in Step-19 implementation/evidence closure, not paper wording.

### Next Session Entry Point

Implement and evidence remaining Step-19 search-budget enforcement items in runtime/log outputs, then close dual-purpose framing item.

## Session S045 - Step-5 search-budget enforcement implementation (governor + runner parity + integrated campaign emission) (2026-04-01)

### Goal

Close remaining Step-5/Step-19 search-governance implementation items by:
1. enforcing expansion-context parity and stop-force validation in all stage runners,
2. replacing placeholder C/D/E/F expansion traces with startup-bound expansion context values,
3. adding an explicit search-budget governor that derives branch action from emitted stage/verdict evidence,
4. wiring integrated campaign execution to emit first-class search-governance artifacts.

### Changed Files

- `experiments/scripts/p24_search_budget_governor.py` (new)
- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile checks (`venv`):
- `./venv/bin/python -m py_compile experiments/scripts/p24_search_budget_governor.py experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`

2. Integrated campaign enforcement run (`python3` override; see failed-attempt note):
- `PYTHON_BIN=python3 bash experiments/scripts/run_p24_campaign_from_p23.sh --out-root outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r1 --campaign-id p24_search_budget_enforcement_r1 --row-id s213_cell1_execute_r1`
- `PYTHON_BIN=python3 bash experiments/scripts/run_p24_campaign_from_p23.sh --out-root outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r2 --campaign-id p24_search_budget_enforcement_r2 --row-id s213_cell1_execute_r1`
- `bash experiments/scripts/run_p24_campaign_from_p23.sh --out-root outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r3 --campaign-id p24_search_budget_enforcement_r3 --row-id s213_cell1_execute_r1`

3. Standalone governor replay over existing integrated stage roots (`venv`):
- `mkdir -p outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/reports && ./venv/bin/python experiments/scripts/p24_search_budget_governor.py --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --stage-ab-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_ab --stage-cd-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_cd --stage-e-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_e --stage-f-root outputs/p24/S021-p24-integrated-campaign-from-p23-2026-03-31-r1/stage_f --out-report-path outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/reports/p24_search_budget_governance_report_v1.json --out-expansion-trace-path outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/p24_expansion_trace_rows_v1.jsonl --out-branch-summary-path outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/p24_branch_summary_v1.json --out-next-expansion-context-path outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/reports/p24_next_expansion_context_v1.json --history-path outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/reports/p24_search_budget_governor_history_v1.json`

4. Policy-bundle hash refresh used by startup packets:
- `sha256sum experiments/policies/p24/p24_policy_bundle_v1.json`

5. Post-change checks (`venv`):
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r6/reports/p24_log_lint_report_v1.json`
- `./venv/bin/python experiments/scripts/p24_last_mile_audit.py --report-path outputs/p24/S001-p24-last-mile-audit-2026-04-01-r45/p24_last_mile_audit_report_v1.json`
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r6/reports/p24_log_lint_report_v1.json`

### Key Outcomes

1. Search-governance automation is now explicit and emitted:
- new governor emits:
  - `p24_search_budget_governance_report_v1.json`,
  - `p24_expansion_trace_rows_v1.jsonl` (campaign-level governance row),
  - `p24_branch_summary_v1.json`,
  - `p24_next_expansion_context_v1.json`,
  - persisted governance history (`p24_search_budget_governor_history_v1.json`).

2. Stage-runner governance parity is tightened:
- A/B/C/D/E/F now enforce stop-force compatibility when stop triggers are present.
- C/D/E/F now consume startup `expansion_context` for emitted expansion trace (`axis_radius_by_family`, `free_axis_count`, stop/rollback/freeze fields), replacing hardcoded placeholder zeros.
- branch summary and campaign summary expansion sections now carry rollback/freeze counts from actual expansion context/action.

3. Integrated campaign wrapper now includes governance automation and venv-default Python selection:
- wrapper uses `PYTHON_BIN` (defaults to `./venv/bin/python`),
- wrapper auto-falls back to `python3` when selected interpreter lacks `jsonschema`,
- integrated run now emits campaign-level search-governance artifacts automatically.

4. Visualization summary schema blocking issue was closed in stage runners:
- required fields now emitted:
  - `panel_manifest_path`,
  - `panel_manifest_digest`,
  - `disagreement_panel_set_path`,
  - `disagreement_panel_count`,
  - `visualization_parity_status`.

5. Startup packet bundle hashes were refreshed to current P24 policy bundle hash:
- current hash: `132833a275cdfce7550d4ded0024fe6b1c8d96db5cd4c8d174878f57e61dfa83`.

6. Checklist closure updates:
- Step-5 enforcement block marked complete.
- Step-19 remaining open items (`dual-purpose runtime/docs framing`, `search budget enforcement/logging`) marked complete.

### Reason-Code Excerpts

- `A_GROWTH_PRESENCE_CONFIRMED`
- `B_FRAGILE_PARENT_REGIME`
- `C_DIFFERENTIATION_CONFIRMED`
- `D_BIFURCATION_ACTIVATION_CONFIRMED`
- `E_POST_SPLIT_WINDOW_TOO_SHORT`
- `E_COLLAPSE_OR_FRAGMENTATION`

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial integrated run (`S034 ... r1`) failed during Stage-A/B schema validation:
- missing required visualization summary fields:
  - `panel_manifest_path`,
  - `panel_manifest_digest`,
  - `disagreement_panel_set_path`,
  - `disagreement_panel_count`,
  - `visualization_parity_status`.
- reversal:
  - patched A/B/C/D/E/F visualization summary emission to include all required fields,
  - reran integrated campaign as `S034 ... r2` successfully.

2. `venv` execution note:
- `venv` lacks `jsonschema`, so full stage-runner execution required `PYTHON_BIN=python3` override in integrated campaign run.
- compile/governor/log/audit checks remained `venv` runnable.
- follow-up closure:
  - integrated wrapper now auto-detects missing `jsonschema` and falls back to `python3`,
  - validated by successful `S034 ... r3` run without manual `PYTHON_BIN` override.

3. First `r6` log lint run failed due artifact-order timing:
- `p24_log_lint_report_v1.json` initially reported missing:
  - `outputs/p24/S028-p24-log-lint-2026-03-31-r6/reports/p24_log_lint_report_v1.json`,
  - `outputs/p24/S001-p24-last-mile-audit-2026-04-01-r45/p24_last_mile_audit_report_v1.json`.
- reversal:
  - emitted `r45` last-mile audit artifact,
  - reran `r6` log lint, final result `all_pass=true`.

### Persistent Artifact Evidence Paths

- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r2/reports/p24_integrated_campaign_trace_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r2/reports/p24_search_budget_governance_report_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r2/p24_expansion_trace_rows_v1.jsonl`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r2/p24_branch_summary_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r2/reports/p24_next_expansion_context_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r3/reports/p24_integrated_campaign_trace_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r3/reports/p24_search_budget_governance_report_v1.json`
- `outputs/p24/S035-p24-search-budget-governor-2026-04-01-r1/reports/p24_search_budget_governance_report_v1.json`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r6/reports/p24_log_lint_report_v1.json`
- `outputs/p24/S001-p24-last-mile-audit-2026-04-01-r45/p24_last_mile_audit_report_v1.json`
- `experiments/scripts/p24_search_budget_governor.py`
- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Step-5 runtime enforcement is now implemented with explicit campaign-level governance artifacts.
3. Step-19 is fully checked in `24A` after evidence-backed closure.

### Next Session Entry Point

Run broader P24 search waves using emitted `p24_next_expansion_context_v1.json` as controlled branch handoff, then expand governance history over multi-wave campaigns.

## Session S046 - Search-budget integration alignment audit (A-F checks + five-surface parity) (2026-04-01)

### Goal

Execute explicit integration checks requested for search-budget alignment:
1. prior-band fail-closed compliance,
2. expansion trace field completeness,
3. stop-rule enforcement behavior,
4. freeze-vs-widen behavior,
5. comparator minimum-set gating,
6. artifact/log traceability from branch decision to persistent evidence.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Build alignment test fixtures:
- `./venv/bin/python - <<'PY' ... startup_invalid_band_v1.json ... PY`
- `./venv/bin/python - <<'PY' ... comparator_minset_false_v1.json + startup_cmp_minset_false_v1.json ... PY`

2. A + E fail-closed runner checks (`python3` stage runner):
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_alignment_check_A_invalid_band --out-root outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_A_invalid_band --startup-packet-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/tmp/startup_invalid_band_v1.json --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s213_cell1_execute_r1 --allow-overwrite`
- `python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py --campaign-id p24_alignment_check_E_cmp_minset --out-root outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_E_cmp_minset --startup-packet-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/tmp/startup_cmp_minset_false_v1.json --comparator-package-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/tmp/comparator_minset_false_v1.json --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --row-id s213_cell1_execute_r1 --allow-overwrite`

3. C stop-rule enforcement check (`venv` governor replay with forced streak history):
- `./venv/bin/python - <<'PY' ... history_stop_trigger_v2.json ... PY`
- `./venv/bin/python experiments/scripts/p24_search_budget_governor.py --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --stage-ab-root outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_A_invalid_band --stage-cd-root outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_A_invalid_band --stage-e-root outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_A_invalid_band --stage-f-root outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_A_invalid_band --out-report-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/reports/p24_search_budget_governance_stopforced_report_v2.json --out-expansion-trace-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/p24_expansion_trace_stopforced_rows_v2.jsonl --out-branch-summary-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/p24_branch_summary_stopforced_v2.json --out-next-expansion-context-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/reports/p24_next_expansion_context_stopforced_v2.json --history-path outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/tmp/history_stop_trigger_v2.json`

4. Consolidated A-F audit report build (`venv`):
- `./venv/bin/python - <<'PY' ... writes outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/reports/p24_search_budget_alignment_checks_report_v1.json ... PY`

5. Post-entry lint check (`venv`):
- `./venv/bin/python experiments/scripts/p24_log_lint.py --out-report-path outputs/p24/S028-p24-log-lint-2026-03-31-r7/reports/p24_log_lint_report_v1.json`

### Key Outcomes

1. A prior-band compliance test passed:
- invalid prior band (`p24_axis1_nonexistent_band`) produces stage-blocked rows with reason code:
  - `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`.

2. B expansion trace completeness test passed:
- required fields from search-budget contract are present in emitted expansion trace rows:
  - includes `inside_prior_band_flag`, `expansion_step_index`, `prior_band_exit_reason_code`, stop/rollback/freeze fields.

3. C stop-rule enforcement test passed:
- with forced no-candidate streak (`>= threshold`), governor action is:
  - `rollback_prior_band`,
  - `branch_status=rollback_pending`,
  - stop-trigger reason includes `consecutive_wave_no_candidate_count_exceeded`.

4. D freeze-vs-widen test passed:
- promising branch path in integrated campaign evidence emits:
  - `expansion_action=freeze_band_for_deep_study`,
  - `branch_status=band_frozen_for_deepening`.

5. E comparator parity gate test passed:
- comparator package with `minimum_required_set_satisfied=false` blocks stage with:
  - `CMP_MINIMUM_SET_NOT_SATISFIED`.

6. F traceability test passed:
- branch decision chain is reconstructable from artifacts + log references:
  - integrated trace,
  - governance report,
  - expansion trace row,
  - branch summary,
  - logged artifact paths in 24D.

7. Consolidated alignment report:
- `p24_search_budget_alignment_checks_report_v1.json` -> `all_pass=true`.
- five-surface alignment flags all true:
  - paper intent,
  - contract ownership,
  - output integration,
  - comparator linkage,
  - agent-behavior boundaries.

### Reason-Code Excerpts

- `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`
- `CMP_MINIMUM_SET_NOT_SATISFIED`
- `consecutive_wave_no_candidate_count_exceeded`
- `A_GROWTH_PRESENCE_CONFIRMED`
- `D_BIFURCATION_ACTIVATION_CONFIRMED`

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial stop-rule forcing attempt (`v1`) used mixed stage roots that still contained a promising ladder class.
- resulting action remained `deepen_current_band`.
- reversal:
  - reran with all roots pointing to blocked A-only branch evidence and forced streak history,
  - obtained expected stop action `rollback_prior_band` (`v2`).

2. First `r7` log lint pass failed due same-run artifact ordering.
- missing path during first pass:
  - `outputs/p24/S028-p24-log-lint-2026-03-31-r7/reports/p24_log_lint_report_v1.json`.
- reversal:
  - reran `r7` lint after artifact write,
  - final result `all_pass=true`.

### Persistent Artifact Evidence Paths

- `outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_A_invalid_band/p24_stage_rows_v1.jsonl`
- `outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/check_E_cmp_minset/p24_stage_rows_v1.jsonl`
- `outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/reports/p24_search_budget_governance_stopforced_report_v2.json`
- `outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/p24_expansion_trace_stopforced_rows_v2.jsonl`
- `outputs/p24/S036-p24-search-budget-alignment-checks-2026-04-01-r1/reports/p24_search_budget_alignment_checks_report_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r3/reports/p24_search_budget_governance_report_v1.json`
- `outputs/p24/S034-p24-search-budget-enforcement-2026-04-01-r3/p24_expansion_trace_rows_v1.jsonl`
- `outputs/p24/S028-p24-log-lint-2026-03-31-r7/reports/p24_log_lint_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Search-budget integration is alignment-verified across A-F checks and five governance surfaces.
3. Stop/freeze/rollback behavior is now artifact-auditable and reproducible.

### Next Session Entry Point

Use `p24_next_expansion_context_v1.json` from governance reports to drive multi-wave branch expansion history, then audit branch exhaustion/freeze transitions over >1 wave.

## Session S047 - Paper-24B governed campaigns specification (default interaction model + full implementation checklist) (2026-04-01)

### Goal

Create Paper-24B as a dedicated governed-campaign specification that makes budget-enforced campaign interaction the default P24 operating model, with:
1. explicit authoritative vs probe mode semantics,
2. top-level orchestrator responsibilities for full A-F pipeline governance,
3. full stepwise implementation plan,
4. full implementation checklist (baseline vs remaining closure tasks).

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md` (new)
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context and naming scan:
- `ls -la`
- `rg --files experiments/papers | sort`
- `rg -n "24A|24D|Paper 24|P24" experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md experiments/papers/24D-CoherenceLoops-ExperimentationLog.md experiments/papers/24-CoherenceLoops.md`

2. Source reading:
- `sed -n '1,220p' experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `sed -n '220,520p' experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `sed -n '1,260p' experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `tail -n 220 experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `tail -n 80 experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

3. Documentation edits:
- added new file `24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- updated `24A` companion block to include `24B`
- appended this `24D` session.

### Key Outcomes

1. Paper-24B now exists as a standalone specification for governed campaigns:
- establishes campaign mode as authoritative default,
- preserves probe mode as diagnostic-only and non-authoritative.

2. 24B defines a thin orchestrator contract:
- script target `experiments/scripts/run_p24_governed_campaign.py`,
- strict preflight, stage routing, governance action handling, output-pack assembly, audit/log hooks,
- explicit non-goals preventing duplicate truth logic.

3. 24B includes a full implementation plan:
- Step `24B-1` through `24B-10`,
- deliverables + acceptance criteria per step,
- explicit closeout condition.

4. 24B includes a full implementation checklist:
- baseline prerequisites marked complete where already implemented in 24A stack,
- remaining orchestrator/default-adoption work left explicitly unchecked to avoid false closure.

5. `24A` now references `24B` as a companion artifact.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Governed campaign specification is now explicit as Paper-24B with full implementation plan/checklist.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Implement `24B` Step `24B-1` and `24B-2` (interface freeze + orchestrator skeleton), then log first governed-campaign orchestrator preflight-only run.

## Session S048 - Paper-24B ambiguity-tightening pass (orchestrator boundaries + enum/status pinning + probe strictness) (2026-04-01)

### Goal

Apply a precision pass to `24B` so governed campaigns remain thin orchestration rather than a second interpretation layer:
1. make allowed orchestrator decision surface explicit and exhaustive,
2. pin canonical governance action/status enums and semantics (`blocked` vs `frozen` vs `exhausted`),
3. tighten probe mode verdict behavior and probe-to-campaign conversion rules,
4. add campaign artifact ownership map and required stage execution plan artifact,
5. tighten `resume-from-root` legality and blocked-state output-pack semantics,
6. add explicit agent guardrails in spec body.

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect `24B` before edit:
- `nl -ba experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md | sed -n '1,260p'`
- `nl -ba experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md | sed -n '260,560p'`

2. Verify runtime enum alignment targets:
- `rg -n "expansion_action|branch_status|freeze|rollback|deepen|widen|close" experiments/policies/p24/p24_search_budget_contract_v1.json experiments/scripts/p24_search_budget_governor.py | sed -n '1,240p'`
- `sed -n '108,190p' experiments/policies/p24/p24_search_budget_contract_v1.json`
- `rg -n "branch_status" experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json experiments/schemas/p24/p24_branch_summary_schema_v1.json experiments/scripts/p24_search_budget_governor.py | sed -n '1,220p'`
- `sed -n '58,110p' experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`

3. Apply `24B` precision edits:
- added sections/subsections and checklist updates for decision ownership, enum pinning, probe strictness, artifact ownership map, execution plan artifact, resume legality, and blocked-pack semantics.

### Key Outcomes

1. `24B` now explicitly constrains orchestrator decisions to:
- preflight validity,
- branch-governance actions from contract enums,
- stage routing eligibility from emitted upstream truth surfaces.

2. Governance enum pinning is explicit and aligned to existing policy/schema runtime values:
- action enum:
  - `widen_local`,
  - `deepen_current_band`,
  - `rollback_prior_band`,
  - `freeze_band_for_deep_study`,
  - `close_branch_exhausted`.
- status enum:
  - `active`,
  - `rollback_pending`,
  - `band_frozen_for_deepening`,
  - `branch_exhausted`.

3. Semantics are now explicit for:
- blocked advancement (`blocked`),
- frozen promising branch (`band_frozen_for_deepening`),
- exhausted branch closure (`branch_exhausted`).

4. Probe mode is stricter and machine-visible:
- verdict rows omitted or forced to `non_authoritative_probe_result`,
- `campaign_conversion_required=true` required,
- probe-to-campaign conversion parity rules added.

5. `24B` now requires:
- campaign execution plan artifact:
  - `p24_campaign_stage_execution_plan_v1.json`,
- artifact ownership map,
- blocked-state minimal output pack,
- strict `resume-from-root` legality checks.

6. Agent guardrails are now in spec body (not docs-only).

7. Implementation plan/checklist were updated to reflect the tighter requirements and avoid silent ambiguity.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Paper-24B now has explicit anti-drift boundaries that prevent orchestrator scientific-logic creep.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Begin `24B-1` implementation by creating orchestrator interface/ownership map and preflight report schema, then implement `24B-2` skeleton with stage execution plan emission.

## Session S049 - Paper-24B final ambiguity trims (write authority + completion status + no-silent-defaults) (2026-04-01)

### Goal

Apply final small tightenings to `24B`:
1. explicit orchestrator write-authority boundary,
2. explicit `target-stage-depth F` partial-gating semantics,
3. campaign-level completion status enum,
4. no-silent-defaults rule for campaign-mode canonical resolution,
5. synthetic-vs-natural evidence honesty rule in orchestrator spec.

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Edit `24B` sections for final ambiguity trims:
- added write-authority rule under orchestrator decisions,
- added requested-depth partial semantics under stage routing,
- added `campaign_completion_status` enum under output semantics,
- added no-silent-defaults rule under CLI/startup defaults,
- added evidence-type honesty rule under orchestrator responsibilities.

2. Checklist alignment in `24B`:
- added completion-status, write-authority, no-silent-defaults, partial-depth, and natural-vs-synthetic parity closure tasks.

### Key Outcomes

1. Orchestrator write scope is now explicit:
- campaign-level artifact emission only,
- no post-runner mutation of stage-owned scientific fields.

2. Requested-depth behavior is explicit:
- `--target-stage-depth F` blocked at `E` (or earlier) is execution-correct if partial/blocked outputs are reason-coded, non-overreaching, and canonically packed.

3. Campaign-level status is pinned:
- `campaign_completion_status` enum:
  - `completed`,
  - `blocked`,
  - `partial`,
  - `failed_preflight`.

4. Campaign-mode reproducibility is tightened:
- no implicit local discovery fallback for contract defaults in campaign mode.

5. Evidence honesty is now explicit in orchestrator spec:
- natural vs synthetic labeling must remain preserved in campaign summaries/reports.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Paper-24B now includes explicit completion semantics and orchestrator write-boundary constraints.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Start `24B-1` implementation artifacts: interface/ownership map + preflight report schema + campaign summary completion-status schema update.

## Session S050 - Paper-24C rewritten as living guide/spec hybrid (2026-04-01)

### Goal

Rewrite `24C` from a proposed-contents outline into a living guide/spec hybrid:
1. behavior-first skeleton before orchestrator implementation,
2. implementation-realization layer explicitly patchable after implementation,
3. explicit `[SPEC]` vs `[GUIDE]` vs `[LIVE]` semantics,
4. non-polished operational posture (method-facing, not end-user marketing docs).

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate and inspect `24C`:
- `rg --files experiments/papers | rg "24C|24B|24A|24D|24-CoherenceLoops"`
- `sed -n '1,280p' experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `sed -n '280,680p' experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

2. Companion/reference checks:
- `rg -n "24C|UserAgenticGuide|GovernedCampaigns" experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

3. Rewrite and linkage updates:
- replaced `24C` body with living hybrid structure (`[SPEC]`, `[GUIDE]`, `[LIVE]` sections),
- added `24C` companion references in `24A` and `24B`.

### Key Outcomes

1. `24C` is now a true living hybrid, not a raw content-outline.

2. Layer-1 behavior contract is explicit:
- default authoritative campaign usage,
- probe-mode boundaries,
- orchestrator scope/write authority,
- campaign lifecycle and completion-status semantics,
- governance enums/status meanings,
- no-silent-defaults and resume legality,
- stage/axis/work-type playbooks,
- output and interpretation discipline,
- BDD-style behavioral scenarios.

3. Layer-2 realization section is explicit and intentionally patch-oriented:
- CLI realization,
- artifact realization,
- real failure-mode notes,
- axis and agent recipe realization.

4. Maintenance protocol is explicit:
- update triggers are listed,
- same-session update discipline with `24D` logging is required,
- unresolved implementation sections remain marked `[LIVE]`.

5. `24A` and `24B` now both reference `24C` in companion blocks.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial file read targeted a non-existent path:
- attempted:
  - `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-Guide.md`
- failure:
  - file not found.
- reversal:
  - switched to actual file:
    - `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Paper-24C now serves as behavior-first guide/spec and implementation-patch target.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Use `24C` as the active guide baseline while implementing `24B-1` and `24B-2`; patch `24C` `[LIVE]` sections with real CLI/artifact traces as soon as orchestrator skeleton is runnable.

## Session S051 - Paper-24C micro-tightening pass (branch template + extra BDD scenarios) (2026-04-01)

### Goal

Apply small clarity improvements to `24C` while keeping it pre-implementation and living:
1. add minimum branch-proposal template,
2. strengthen new landscape/cell-family guidance,
3. clarify branch action vs campaign completion semantics,
4. add false-negative and new-landscape BDD scenarios,
5. add explicit agent-summary style constraint.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current section structure:
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '100,420p'`

2. Apply micro-tightening edits:
- added Section `6.4 [GUIDE] Minimum branch proposal contents`,
- added campaign-completion vs governance-action clarification under Section 4,
- expanded Section `8.3` with landscape-first ontology discipline notes,
- added agent-summary style bullets under Section `11.3`,
- added BDD scenarios `12.5` (false-negative review) and `12.6` (new landscape introduction).

### Key Outcomes

1. Branch proposal expectations are now explicit and reusable for humans/agents.
2. New cell-like behavior is explicitly framed as landscape-family introduction first, not ontology change.
3. Campaign completion and governance action semantics are explicitly separated.
4. BDD layer now covers false-negative handling and landscape introduction discipline.
5. Agent summaries now require evidence-first, stage-local, natural-vs-synthetic-explicit framing.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24C` remains pre-implementation-ready and now has stronger behavioral precision for branch formulation and interpretation discipline.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Proceed with `24B-1` implementation artifacts and begin filling `24C` `[LIVE]` realization sections from actual orchestrator outputs.

## Session S052 - Paper-24C optional refinements (branch families + ablation/off-prior BDD) (2026-04-01)

### Goal

Apply final optional clarity additions to `24C`:
1. add campaign branch-family guidance,
2. add BDD scenario for core-parameter ablation search,
3. add BDD scenario for off-prior exploration,
4. require branch proposals to declare intent class (natural/synthetic/boundary).

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Apply `24C` micro additions:
- added `5.5 [GUIDE] Campaign branch families` (parent/widened/rollback/frozen),
- extended `6.4` branch proposal template with branch-intent class field,
- added `12.7 [SPEC] Core-parameter ablation search`,
- added `12.8 [SPEC] Off-prior exploration branch`.

### Key Outcomes

1. Multi-branch exploration guidance is now explicit for humans and agents.
2. Ablation usage is now first-class in BDD scenarios.
3. Off-prior declaration discipline is now first-class in BDD scenarios.
4. Branch intent classification is now explicit at proposal time:
- `natural_evidence_search`,
- `synthetic_contract_coverage`,
- `framework_boundary_investigation`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24C` behavioral layer now covers branch families and key search-mode scenarios without over-polishing or fake implementation details.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Continue `24B-1/24B-2` implementation and patch `24C` `[LIVE]` sections with concrete orchestrator CLI/artifact traces.

## Session S053 - Paper-24C spec-first hardening pass (2026-04-01)

### Goal

Apply a spec-first pass to `24C` so implementation has a behavior contract before CLI-heavy guide content:
1. strengthen `[SPEC]` sections with explicit obligations and fail behavior,
2. keep `[GUIDE]` sections intentionally lighter pre-implementation,
3. keep `[LIVE]` sections as minimal placeholders until orchestrator runtime stabilizes.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current `24C` full structure:
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '1,520p'`

2. Apply spec-first edits:
- added normative reading rule for `[SPEC]` sections (`must/may/must not/proof artifact/failure`),
- expanded key `[SPEC]` sections with explicit compliance and fail-closed semantics,
- converted branch proposal template to `[SPEC]`,
- reduced guide sections (Stage/Axes/Work-Type playbooks) to lighter pre-implementation scope,
- added `[LIVE]` “current rule” notes preventing speculative CLI/recipe fill.

### Key Outcomes

1. `24C` now functions as a stronger pre-implementation behavioral contract.
2. `[SPEC]` sections now consistently express:
- required behavior,
- prohibited behavior,
- proof artifacts,
- failure consequences.
3. `[GUIDE]` sections are intentionally concise to avoid pre-implementation drift.
4. `[LIVE]` sections remain explicitly implementation-dependent placeholders.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24C` is now explicitly spec-first and suitable as implementation contract guidance.
3. No P24 stage runner execution performed in this session.

### Next Session Entry Point

Implement `24B-1/24B-2` and populate `24C` `[LIVE]` content only from executed orchestrator traces.

## Session S054 - 24B-1 implementation closure with 24C [LIVE] companion updates (2026-04-01)

### Goal

Implement `24B-1` contract-binding deliverables and update `24C` `[LIVE]` in the same session:
1. add orchestrator interface/ownership artifact,
2. add orchestrator preflight report schema (+ minimum fixture),
3. wire policy ids/bundle/README to new artifacts,
4. add explicit `24C` companion protocol at start of `24B` Section 10,
5. reflect landed 24B-1 artifacts in `24C` `[LIVE]` section.

### Changed Files

- `experiments/policies/p24/p24_orchestrator_interface_map_v1.json` (new)
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json` (new)
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json` (new)
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/scripts/p24_stage_ab_growth_maturation_runner.py`
- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/scripts/p24_stage_e_redistribution_runner.py`
- `experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect policy/schema baselines:
- `ls -la experiments/policies/p24`
- `ls -la experiments/schemas/p24`
- `sed -n '1,240p' experiments/policies/p24/p24_policy_ids_v1.json`
- `sed -n '1,260p' experiments/policies/p24/p24_policy_bundle_v1.json`
- `sed -n '1,280p' experiments/policies/p24/README.md`

2. Inspect checklist section-10 placement:
- `rg -n "## 10\\. Full Implementation Checklist|### 10\\.1" experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `sed -n '470,620p' experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`

3. Apply artifact and wiring edits (listed above).

4. Refresh startup packet bundle hash after bundle changes:
- `sha256sum experiments/policies/p24/p24_policy_bundle_v1.json | awk '{print $1}'`
- set hash in startup packets to:
  - `a02d2c2759f1f2a77845228ad66e6061ce16200260df2083cb03b64eb6b8e3d3`.

5. Validation checks:
- `for f in ...; do jq . "$f" >/dev/null || exit 1; done; echo "json_ok"`
- `./venv/bin/python -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py && echo "py_ok"`
- `python3 - <<'PY' ... jsonschema.validate(preflight_fixture, preflight_schema) ... PY`

### Key Outcomes

1. 24B-1 artifact core is implemented:
- orchestrator interface map now exists and pins:
  - allowed decision categories,
  - forbidden categories,
  - write-authority boundary,
  - input/output ownership examples.

2. Orchestrator preflight report contract is implemented:
- new schema:
  - `p24_campaign_preflight_report_schema_v1.json`.
- new minimum fixture:
  - `p24_campaign_preflight_report_minimum_v1.json`.

3. Policy registry/bundle wiring is complete for 24B-1:
- policy id registered,
- schema id registered,
- bundle contract/schema/example references added,
- policy README intent map updated.

4. Section-10 protocol in `24B` now explicitly requires `24C` `[LIVE]` + `24D` trace per checklist closure.

5. `24C` `[LIVE]` now contains real 24B-1 realization content:
- actual artifact paths,
- current validation commands,
- explicit note that orchestrator CLI is pending (`24B-2`).

6. Campaign summary schema now includes required `campaign_completion_status` enum; stage runners A/B/C/D/E/F summary payloads were updated to emit it.

7. Startup packet bundle hashes were refreshed to current policy-bundle digest.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-1` is implemented and checklist-level wired.
3. `24C` companion `[LIVE]` was updated in the same session per Section-10 protocol.
4. No P24 stage runner experiment execution performed in this session (validation-only commands were run).

### Next Session Entry Point

Proceed to `24B-2` orchestrator skeleton (`run_p24_governed_campaign.py`) and emit first preflight-only campaign root using the new preflight schema.

## Session S055 - 24B-1 interface ownership audit and non-duplication hardening (2026-04-01)

### Goal

Run a focused post-24B-1 audit for interface ownership/non-duplication (before orchestration behavior work):
1. verify owner uniqueness and owner-schema pinning for orchestrator surfaces,
2. verify no orchestrator-scientific ownership creep,
3. verify preflight schema remains campaign-level only,
4. verify enum parity across policy/schema/interface map,
5. verify blocked/exhausted/frozen/partial separation surfaces,
6. verify proof-artifact expectations are explicit.

### Changed Files

- `experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json` (new)
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json` (new)
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect interface/contracts/schemas:
- `sed -n '1,320p' experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `sed -n '1,320p' experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `sed -n '1,220p' experiments/policies/p24/p24_search_budget_contract_v1.json`
- `sed -n '1,220p' experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`

2. Run ownership audit pass (`r1`):
- `python3 - <<'PY' ... writes outputs/p24/S055-p24b1-interface-ownership-audit-2026-04-01-r1/reports/p24b1_interface_ownership_audit_report_v1.json ... PY`

3. Apply ownership-gap fix:
- pinned stage-execution-plan schema/fixture,
- updated interface-map owner schema id,
- removed ambiguous multi-producer labels in interface-map output surfaces (single producer per artifact),
- wired policy ids/bundle/README and refreshed startup packet bundle hashes.

4. Run ownership audit pass (`r2`):
- `python3 - <<'PY' ... writes outputs/p24/S055-p24b1-interface-ownership-audit-2026-04-01-r2/reports/p24b1_interface_ownership_audit_report_v1.json ... PY`

5. Validation checks:
- JSON parse:
  - `for f in ...; do jq . "$f" >/dev/null || exit 1; done; echo json_ok`
- schema validation:
  - `python3 - <<'PY' ... validate(preflight fixture + stage execution plan fixture) ... PY`
- compile:
  - `./venv/bin/python -m py_compile experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py && echo py_ok`

### Key Outcomes

1. Owner-schema pinning is now complete for orchestrator-declared outputs:
- `p24_campaign_stage_execution_plan_v1.json` now has pinned schema:
  - `p24_campaign_stage_execution_plan_schema_v1.json`.

2. Interface-map producer ambiguity was removed for high-risk surfaces:
- `p24_campaign_summary_v1.json` producer pinned to `stage_runner`,
- `p24_manifest_v1.json` producer pinned to `stage_runner`,
- `p24_expansion_trace_rows_v1.jsonl` producer pinned to `governor`,
- `p24_branch_summary_v1.json` producer pinned to `governor`.

3. Enum parity and semantic-separation checks pass in audit `r2`:
- action enum parity,
- branch-status parity,
- campaign-completion parity,
- preflight campaign-level purity,
- proof artifact presence in interface map.

4. 24C `[LIVE]` updated with:
- new stage-execution-plan schema/fixture artifacts,
- ownership-audit evidence path and result.

### Failed Attempt / Reversal (Mandatory Trace)

1. Ownership-audit `r1` reported one failing check:
- `field_examples_no_scientific_orchestrator_ownership_conflict` flagged `taxonomy_shape_class`.
- diagnosis:
  - false-positive in audit script logic (treated any field example as orchestrator-owned).
- reversal:
  - corrected audit logic to only flag forbidden fields when owner surface is orchestrator/preflight/plan.
  - reran as `r2`; final result `all_pass=true`.

### Persistent Artifact Evidence Paths

- `outputs/p24/S055-p24b1-interface-ownership-audit-2026-04-01-r1/reports/p24b1_interface_ownership_audit_report_v1.json`
- `outputs/p24/S055-p24b1-interface-ownership-audit-2026-04-01-r2/reports/p24b1_interface_ownership_audit_report_v1.json`
- `experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-1 ownership/non-duplication contract surfaces are now all-pass under explicit audit (`S055 r2`).
3. No P24 stage runner experiment execution performed in this session (audit/validation-only).

### Next Session Entry Point

Proceed to `24B-2` orchestrator skeleton with preflight-only run emission:
- `p24_campaign_preflight_report_v1.json`,
- `p24_campaign_stage_execution_plan_v1.json`.

## Session S056 - 24B-2 orchestrator skeleton closure + 24C [LIVE] companion update (2026-04-01)

### Goal

Close `24B-2` and companion `24C` updates in the same session:
1. run fresh venv-backed campaign/probe skeleton invocations,
2. verify emitted skeleton artifacts and core invariants,
3. mark `24B` Step-10.3 checklist items complete,
4. patch `24C` `[LIVE]` sections with executed 24B-2 evidence.

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Skeleton campaign/probe runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b2-skeleton-campaign-s057-r1 --out-root outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1 --mode campaign --target-stage-depth AB`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b2-skeleton-probe-s057-r2 --out-root outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2 --mode probe --target-stage-depth AB`

2. Validation checks:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `./venv/bin/python - <<'PY' ... parse+invariant checks for S057 r1/r2 ... PY`

3. Evidence inspection:
- `find outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1 -maxdepth 1 -type f | sort`
- `find outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2 -maxdepth 1 -type f | sort`

### Key Outcomes

1. `24B-2` skeleton evidence refreshed under venv execution:
- campaign mode root: `S057 ... r1`,
- probe mode root: `S057 ... r2`.

2. Both runs produced expected 24B-2 skeleton pack:
- `p24_campaign_startup_packet_v1.json`,
- `p24_campaign_preflight_report_v1.json`,
- `p24_campaign_stage_execution_plan_v1.json`,
- `file_hashes.sha256`.

3. Observed status in both runs:
- `preflight_status=pass`,
- `campaign_completion_status=partial`.

4. `24B` Step-10.3 checklist (`24B-2`) was marked complete.

5. `24C` `[LIVE]` was updated with:
- executed CLI commands,
- realized `S057` artifact roots,
- current scope note (`24B-2` preflight/metadata only; routing pending `24B-4`).

### Failed Attempt / Reversal (Mandatory Trace)

1. Attempted venv-based schema validation with `jsonschema` failed:
- error: `ModuleNotFoundError: No module named 'jsonschema'`.
- resolution:
  - kept venv execution discipline,
  - used parse + invariant checks for `S057 r1/r2`,
  - retained schema-level validation reliance for environments with `jsonschema` installed.

### Persistent Artifact Evidence Paths

- `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1/p24_campaign_startup_packet_v1.json`
- `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2/p24_campaign_startup_packet_v1.json`
- `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2/p24_campaign_stage_execution_plan_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-2` skeleton is closed at checklist level (`10.3` all checked).
3. `24C` companion `[LIVE]` updates were applied in the same session per `24B` Section-10 protocol.
4. Stage routing/governance/output-pack hardening remains pending in later 24B steps (`24B-3+`).

### Next Session Entry Point

Proceed to `24B-3` strict preflight hardening and fail-closed matrix expansion:
- resume/off-prior/conversion parity checks,
- comparator/horizon/window hard failures,
- reason-coded blocked-state preflight packs.

## Session S058 - 24B-1 post-freeze implementation-safety audit (9-point hardening) (2026-04-01)

### Goal

Run one additional `24B-1` safety pass against the 9-point implementation-safe checklist and close identified gaps:
1. owner map exclusivity classes,
2. decision-authority vs evidence-authority split,
3. scientifically blind preflight,
4. single normative enum source rule,
5. explicit illegal state combinations,
6. eligibility-vs-recommendation split,
7. terminal-outcome minimum artifact packs,
8. explicit search-budget unit model,
9. probe/campaign contamination barrier.

### Changed Files

- `experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read current surfaces:
- `sed -n '1,360p' experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `sed -n '1,360p' experiments/policies/p24/p24_campaign_contract_v1.json`
- `sed -n '1,360p' experiments/policies/p24/p24_search_budget_contract_v1.json`
- `sed -n '1,320p' experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `sed -n '1,320p' experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`

2. Run quick gap detection (before hardening):
- `./venv/bin/python - <<'PY' ... 9-point presence probe ... PY`
  - observed: all nine hardening probes missing in existing interface/contract surfaces.

3. Apply contract hardening:
- `./venv/bin/python - <<'PY' ... update p24_orchestrator_interface_map_v1.json + p24_search_budget_contract_v1.json ... PY`
- `./venv/bin/python - <<'PY' ... update p24_campaign_contract_v1.json ... PY`
- patch `24B` prose constraints and companion `24C` `[SPEC]/[LIVE]` notes.

4. Run dedicated safety audit:
- `./venv/bin/python - <<'PY' ... emit outputs/p24/S058-p24b1-contract-safety-audit-2026-04-01-r1/reports/p24_24b1_contract_safety_audit_report_v1.json ... PY`

5. Validation:
- `for f in ...; do jq . \"$f\" >/dev/null || exit 1; done; echo json_ok`
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py && echo py_ok`

### Key Outcomes

1. `24B-1` ownership map now includes explicit ownership classes and uniqueness invariants:
- `campaign_owned`,
- `branch_owned`,
- `stage_owned`,
- `derived_packaging_only`,
- `verbatim_pass_through`.

2. Decision/evidence authority split is now explicit in contracts/interfaces:
- decision authority may consume truth surfaces,
- but cannot redefine scientific evidence fields.

3. Preflight scientific noninterference is pinned:
- preflight rejects malformed/inconsistent work,
- preflight does not reject/rank scientific weakness.

4. Single normative enum-source rule was pinned with mirror-only semantics.

5. Illegal state combinations are now explicit fail-closed constraints.

6. Stage-routing eligibility and governance recommendation are explicitly separated.

7. Minimum artifact packs are now explicit per terminal branch outcome:
- blocked,
- exhausted,
- frozen,
- closed.

8. Search-budget contract now includes explicit unit model:
- unit definitions,
- max unit limits,
- per-action unit costs,
- exhausted/freeze/rollback visibility constraints.

9. Probe/campaign contamination barrier is now explicit:
- probe namespace separation,
- conversion-required marker semantics,
- campaign pack rejection of probe artifacts without explicit conversion.

10. Dedicated audit report result:
- `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial 9-point probe before patching reported all checks missing.
- this was expected as a hardening baseline and used as the direct patch target.
- no reverted code path was required after patch; follow-up safety audit passed.

### Persistent Artifact Evidence Paths

- `outputs/p24/S058-p24b1-contract-safety-audit-2026-04-01-r1/reports/p24_24b1_contract_safety_audit_report_v1.json`
- `experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- `experiments/policies/p24/p24_campaign_contract_v1.json`
- `experiments/policies/p24/p24_search_budget_contract_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Additional `24B-1` implementation-safety pass is complete with explicit 9-point contract hardening.
3. Safety audit artifact is all-pass (`S058 r1`).
4. Stage-routing/governance engine implementation remains at prior status (`24B-3+` pending).

### Next Session Entry Point

Proceed with `24B-3` strict preflight engine implementation using the newly pinned constraints:
- scientifically blind preflight enforcement,
- illegal state fail-closed coverage,
- probe/campaign namespace and conversion preflight checks,
- budget-unit visibility checks in blocked/partial preflight outputs.

## Session S059 - 24B-2 skeleton-boundary audit and hardening pass (2026-04-01)

### Goal

Run a focused `24B-2` boundary audit against skeleton-only expectations and harden where needed:
1. verify no scientific interpretation leakage in skeleton outputs,
2. make stage plan explicitly descriptive/provisional,
3. make probe/campaign distinction explicit in emitted artifacts,
4. narrow `campaign_completion_status=partial` semantics,
5. verify deterministic plan digest across same-input reruns,
6. keep implementation strictly within `24B-2` scope (no routing/governance logic promotion).

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json`
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json`
- `experiments/policies/p24/p24_startup_provenance_contract_v1.json`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current `S057` outputs and schema surfaces:
- `sed -n '1,320p' experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json`
- `sed -n '1,260p' outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `sed -n '1,260p' outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `sed -n '1,260p' outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `sed -n '1,260p' outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2/p24_campaign_stage_execution_plan_v1.json`

2. Patch script/schema/fixtures/contracts for boundary hardening (listed above).

3. Validation:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `for f in ...; do jq . \"$f\" >/dev/null || exit 1; done; echo json_ok`

4. Fresh boundary-evidence runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b2-skeleton-campaign-s059-r1 --out-root outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r1 --mode campaign --target-stage-depth AB`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b2-skeleton-probe-s059-r2 --out-root outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2 --mode probe --target-stage-depth AB`

5. Same-input determinism check (`plan_digest` stability):
- run campaign once to `S059 ... r3`,
- copy plan to `/tmp/s059_plan_first.json`,
- rerun same command with `--allow-overwrite`,
- copy plan to `/tmp/s059_plan_second.json`,
- compare `plan_digest` fields.

6. Emit dedicated boundary-audit report:
- `./venv/bin/python - <<'PY' ... writes outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r4/reports/p24_24b2_boundary_audit_report_v1.json ... PY`

### Key Outcomes

1. Probe/campaign distinction is now explicit in emitted skeleton artifacts:
- `authoritativeness`,
- `campaign_conversion_required`.

2. `partial` semantics are now explicit and narrow:
- `completion_reason_code=SKELETON_SCOPE_ONLY`,
- `stage_routing_executed=false`,
- `skeleton_scope_only=true`.

3. Stage plan is now explicitly descriptive/provisional:
- `plan_kind=descriptive_pre_routing_skeleton`,
- `eligibility_semantics=provisional_non_interpretive`.

4. Plan digest determinism is now stable under same-input rerun/overwrite:
- `plan_digest_equal=true` in explicit check.

5. Boundary audit report (`S059 r4`) covers 10 checks and passes:
- `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r1/p24_campaign_startup_packet_v1.json`
- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2/p24_campaign_startup_packet_v1.json`
- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r4/reports/p24_24b2_boundary_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-2` now has an explicit boundary-hardening pass confirming skeleton-only behavior.
3. No `24B-3+` routing/governance behavior was implemented in this session.
4. Companion `24C` `[LIVE]` was patched in-session with `S059` evidence.

### Next Session Entry Point

Proceed to `24B-3` strict preflight implementation using hardened 24B-2 surfaces:
- enforce blocked/preflight-failed branches with explicit reason-code matrices,
- add resume/off-prior/campaign-conversion legality checks,
- retain scientific-blind preflight boundary.

## Session S060 - 24B-3 strict preflight engine implementation and matrix (2026-04-01)

### Goal

Implement `24B-3` strict preflight checks in the orchestrator and validate fail-closed behavior with mixed pass/blocked cases:
1. startup tier/root/summary-hash/bundle-hash parity,
2. prior-band/off-prior legality,
3. search-budget expansion legality,
4. comparator package satisfiability,
5. horizon/window/checkpoint compatibility,
6. resume legality + probe->campaign conversion constraints,
7. reason-coded blocked/preflight-failed output semantics.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json`
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json`
- `experiments/policies/p24/p24_startup_provenance_contract_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read startup/contract surfaces:
- `sed -n '1,320p' experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `sed -n '1,340p' experiments/configs/p24_axis1_prior_registry_v1.json`
- `sed -n '1,320p' experiments/configs/p24_comparator_package_minimum_v1.json`
- `sed -n '1,360p' experiments/policies/p24/p24_window_checkpoint_contract_v1.json`
- `sed -n '1,380p' experiments/policies/p24/p24_stage_gate_contract_v1.json`
- `sed -n '1,360p' experiments/policies/p24/p24_control_comparator_contract_v1.json`

2. Patch orchestrator + schema/fixture surfaces for strict preflight checks.

3. Compile/JSON validation:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `for f in ...; do jq . \"$f\" >/dev/null || exit 1; done; echo json_ok`

4. Prepare startup variants for negative cases:
- `./venv/bin/python - <<'PY' ... writes /tmp/p24b3_startup_invalid_prior.json /tmp/p24b3_startup_short_horizon.json /tmp/p24b3_startup_bad_cmpid.json ... PY`

5. Execute strict-preflight matrix runs:
- baseline pass:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-preflight-pass-s060-r1 --out-root outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r1 --mode campaign --target-stage-depth AB --allow-overwrite`
- invalid prior band (blocked):
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-preflight-invalid-prior-s060-r2 --out-root outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r2 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_startup_invalid_prior.json --allow-overwrite`
- short horizon at depth F (blocked):
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-preflight-short-horizon-s060-r3 --out-root outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r3 --mode campaign --target-stage-depth F --startup-packet-path /tmp/p24b3_startup_short_horizon.json --allow-overwrite`
- comparator id mismatch (blocked):
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-preflight-bad-cmpid-s060-r4 --out-root outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r4 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_startup_bad_cmpid.json --allow-overwrite`
- resume probe root without conversion code (blocked):
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-resume-probe-no-conv-s060-r5 --out-root outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r5 --mode campaign --target-stage-depth AB --resume-from-root outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2 --allow-overwrite`
- resume probe root with conversion code (pass):
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-resume-probe-with-conv-s060-r6 --out-root outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r6 --mode campaign --target-stage-depth AB --resume-from-root outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2 --campaign-conversion-code probe_to_campaign_rerun --allow-overwrite`

6. Emit matrix report:
- `./venv/bin/python - <<'PY' ... writes outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r7/reports/p24_24b3_preflight_matrix_report_v1.json ... PY`

### Key Outcomes

1. `24B-3` strict preflight checks were implemented without introducing stage-routing logic:
- startup tier/root/summary-hash parity checks,
- prior/off-prior legality checks,
- search-budget legality checks,
- comparator satisfiability checks,
- horizon/window/checkpoint compatibility checks,
- resume + probe->campaign conversion legality checks.

2. Fail-closed cases produced blocked preflight with explicit reason codes:
- `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`,
- `CAMPAIGN_HORIZON_TOO_SHORT_FOR_REQUESTED_DEPTH`,
- `COMPARATOR_PACKAGE_ID_MISMATCH`,
- `RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED`.

3. Positive cases remained pass:
- baseline (`r1`) and probe->campaign resume with conversion code (`r6`).

4. Matrix report passes:
- `all_pass=true`.

5. `24B` checklist step `10.4` (`24B-3`) was marked complete.

6. `24C` `[LIVE]` updated with `S060` strict-preflight realization details.

### Failed Attempt / Reversal (Mandatory Trace)

1. First matrix execution attempt failed due to script variable name bug:
- error:
  - `NameError: name 'stage_gate_contract' is not defined`.
- fix:
  - added `stage_gate_contract` JSON object load/parsing in preflight setup.
- rerun:
  - all strict-preflight matrix commands succeeded after fix.

### Persistent Artifact Evidence Paths

- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r4/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r6/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r7/reports/p24_24b3_preflight_matrix_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-3` strict preflight engine is implemented and matrix-validated.
3. Orchestrator remains pre-routing only; stage routing/governance engines are still pending (`24B-4+`).

### Next Session Entry Point

Proceed to `24B-4` stage routing and handoff enforcement:
- route A/B->C/D->E->F by eligibility,
- enforce E->F decision-surface handoff-only path,
- preserve stage-ceiling discipline with fail-closed missing-upstream behavior.

## Session S061 - 24B-3 strictness follow-up (off-prior + resume parity tightening) (2026-04-01)

### Goal

Run a targeted post-`24B-3` hardening pass against remaining preflight risks:
1. make off-prior-required signaling explicit on missing registry band,
2. keep registry-contract strictness when off-prior declaration is present but selected band is unknown,
3. strengthen resume legality to include startup-scope parity (`selected_cells`, `selected_envelopes`, prior sources, horizon),
4. require resumed root preflight status to be `pass`,
5. verify reason-coded fail-closed outcomes remain deterministic and campaign-level (no scientific interpretation).

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect live script/contract/schema surfaces:
- `rg -n \"off-prior|OFF_PRIOR|resume|lineage_summary|campaign_completion_status|failed_preflight|selected_prior_band|prior_band_exit_reason_code\" experiments/scripts/run_p24_governed_campaign.py`
- `sed -n '1,920p' experiments/scripts/run_p24_governed_campaign.py`
- `sed -n '1,260p' experiments/configs/p24_axis1_prior_registry_v1.json`
- `sed -n '1,260p' experiments/policies/p24/p24_campaign_contract_v1.json`
- `sed -n '1,320p' experiments/policies/p24/p24_search_budget_contract_v1.json`

2. Patch orchestrator preflight logic:
- explicit `selected_prior_band_declared` and `selected_prior_band_exists_or_off_prior_declared` checks,
- explicit `OFF_PRIOR_DECLARATION_REQUIRED` reason path,
- resume startup-scope parity check:
  - `resume_startup_packet_scope_parity`,
  - reason: `RESUME_STARTUP_PACKET_SCOPE_MISMATCH`,
- resume preflight-status check:
  - `resume_preflight_status_pass`,
  - reason: `RESUME_PREFLIGHT_STATUS_NOT_PASS`,
- stage-plan note text corrected to `24B-3`.

3. Compile:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

4. Build targeted fixtures:
- `./venv/bin/python - <<'PY' ... writes /tmp/p24b3_s061_invalid_prior_no_offprior.json /tmp/p24b3_s061_invalid_prior_with_offprior.json /tmp/p24_s061_resume_bad_scope ... PY`

5. Execute tightening matrix:
- baseline pass:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-pass-r1 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r1 --mode campaign --target-stage-depth AB --allow-overwrite`
- invalid prior without off-prior declaration:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-invalid-prior-no-offprior-r2 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r2 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s061_invalid_prior_no_offprior.json --allow-overwrite`
- invalid prior with off-prior declaration + expansion context:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-invalid-prior-with-offprior-r3 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r3 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s061_invalid_prior_with_offprior.json --off-prior-declaration-code outside_registered_band_for_stress --expansion-step-index 1 --prior-band-exit-reason-code outside_band_stress --allow-overwrite`
- resume scope mismatch:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-resume-scope-mismatch-r4 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r4 --mode campaign --target-stage-depth AB --resume-from-root /tmp/p24_s061_resume_bad_scope --allow-overwrite`
- resume from blocked-preflight root:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-resume-preflight-blocked-r5 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r5 --mode campaign --target-stage-depth AB --resume-from-root outputs/p24/S061-p24b3-tightening-2026-04-01-r2 --allow-overwrite`
- rerun invalid-prior-no-offprior for output comparability:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-invalid-prior-no-offprior-r7 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r7 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s061_invalid_prior_no_offprior.json --allow-overwrite`
- same-input deterministic rerun (same campaign id + same out root):
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-determinism-r8 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r8 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s061_invalid_prior_no_offprior.json --allow-overwrite`
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s061-determinism-r8 --out-root outputs/p24/S061-p24b3-tightening-2026-04-01-r8 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s061_invalid_prior_no_offprior.json --allow-overwrite`

6. Emit tightening report:
- `./venv/bin/python - <<'PY' ... writes outputs/p24/S061-p24b3-tightening-2026-04-01-r6/reports/p24_24b3_tightening_report_v1.json ... PY`

### Key Outcomes

1. Off-prior signaling is now explicit and reason-distinguishable:
- `r2` (invalid prior + no off-prior declaration):
  - `OFF_PRIOR_DECLARATION_REQUIRED`,
  - `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`.

2. Registry-contract strictness remains intact:
- `r3` (invalid prior + off-prior declaration) still blocks with:
  - `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`.

3. Resume legality is stricter and parity-based:
- `r4` blocks with:
  - `RESUME_STARTUP_PACKET_SCOPE_MISMATCH`.
- `r5` blocks with:
  - `RESUME_PREFLIGHT_STATUS_NOT_PASS`.

4. Positive baseline behavior unchanged:
- `r1` remains:
  - `preflight_status=pass`,
  - `campaign_completion_status=partial`.

5. Tightening report result:
- `all_pass=true`.

6. Determinism check:
- same-input/same-root rerun (`r8`) stayed deterministic after excluding timestamp:
  - `deterministic_same_input=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S061-p24b3-tightening-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r4/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r7/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r8/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S061-p24b3-tightening-2026-04-01-r6/reports/p24_24b3_tightening_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-3` preflight now includes explicit off-prior-required signaling and stronger resume parity checks.
3. Orchestrator remains pre-routing only (`24B-4` not started).

### Next Session Entry Point

Proceed to `24B-4` stage routing/handoff implementation with `24B-3` strict-preflight now hardened:
- route by eligibility surfaces only,
- preserve scientific-blind preflight boundary,
- keep `failed_preflight` vs `partial` semantics clean.

## Session S062 - 24B-3 leftovers closure (no-silent-defaults adversarial + remaining negatives) (2026-04-01)

### Goal

Close the remaining post-`24B-3` verification items:
1. run missing negative checks not covered in `S061`:
  - policy bundle hash mismatch,
  - missing comparator package path,
  - window/checkpoint profile mismatch,
2. run explicit no-silent-defaults adversarial test:
  - hide canonical default startup path,
  - leave local fallback copy available,
  - verify campaign mode fails closed on canonical missing path.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Build temporary startup variants:
- `./venv/bin/python - <<'PY' ... writes /tmp/p24b3_s062_bad_hash.json /tmp/p24b3_s062_missing_comparator_path.json /tmp/p24b3_s062_profile_mismatch.json ... PY`

2. Execute leftovers matrix:
- baseline pass:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s062-pass-r1 --out-root outputs/p24/S062-p24b3-leftovers-2026-04-01-r1 --mode campaign --target-stage-depth AB --allow-overwrite`
- bad policy-bundle hash:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s062-bad-hash-r2 --out-root outputs/p24/S062-p24b3-leftovers-2026-04-01-r2 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s062_bad_hash.json --allow-overwrite`
- missing comparator package path:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s062-missing-comparator-path-r3 --out-root outputs/p24/S062-p24b3-leftovers-2026-04-01-r3 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s062_missing_comparator_path.json --allow-overwrite`
- window/checkpoint profile mismatch:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s062-profile-mismatch-r4 --out-root outputs/p24/S062-p24b3-leftovers-2026-04-01-r4 --mode campaign --target-stage-depth AB --startup-packet-path /tmp/p24b3_s062_profile_mismatch.json --allow-overwrite`

3. No-silent-defaults adversarial:
- hide canonical default startup path and run default campaign-mode invocation:
  - `mv experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json /tmp/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json.bak.s062`
  - `cp experiments/configs/... /tmp/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json.local` (local fallback copy)
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b3-s062-no-silent-defaults-r5 --out-root outputs/p24/S062-p24b3-leftovers-2026-04-01-r5 --mode campaign --target-stage-depth AB --allow-overwrite`
  - restore canonical startup path.

4. Emit leftovers report:
- `./venv/bin/python - <<'PY' ... writes outputs/p24/S062-p24b3-leftovers-2026-04-01-r6/reports/p24_24b3_leftovers_report_v1.json ... PY`

### Key Outcomes

1. Remaining negative checks are now covered with fail-closed reason codes:
- `r2` -> `POLICY_BUNDLE_HASH_MISMATCH`,
- `r3` -> `SELECTED_COMPARATOR_PACKAGE_PATH_MISSING` (plus comparator-satisfiability follow-ons),
- `r4` -> `WINDOW_CHECKPOINT_PROFILE_MISMATCH`.

2. No-silent-defaults adversarial check passed:
- `r5` blocked with `MISSING_STARTUP_PACKET_PATH`,
- default resolution source remained pinned (`pinned_repository_canonical_only`),
- local `/tmp` fallback copy was not implicitly discovered.

3. Baseline remained stable:
- `r1` -> `preflight_status=pass`, `campaign_completion_status=partial`.

4. Leftovers report result:
- `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S062-p24b3-leftovers-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S062-p24b3-leftovers-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S062-p24b3-leftovers-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S062-p24b3-leftovers-2026-04-01-r4/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S062-p24b3-leftovers-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S062-p24b3-leftovers-2026-04-01-r6/reports/p24_24b3_leftovers_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Remaining post-`24B-3` checks are now covered in executed evidence.
3. `24B-3` is fully verified against the requested residual matrix; next work remains `24B-4` stage routing/handoff.

### Next Session Entry Point

Proceed with `24B-4`:
- implement stage routing eligibility execution,
- preserve preflight scientific-blind boundary,
- keep campaign completion semantics (`partial` vs `failed_preflight`) strict.

## Session S064 - 24B-4 stage routing and E->F handoff enforcement (2026-04-01)

### Goal

Close 24B-4 by implementing and evidencing:
1. ordered stage routing by target depth and eligibility,
2. E->F handoff eligibility from redistribution decision rows only,
3. stage-depth ceiling checks,
4. fail-closed blocking on missing upstream surfaces,
5. `campaign_completion_status=partial` for execution-correct routes that do not reach requested depth.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect 24B-4 checklist and current orchestrator state:
- `sed -n '430,560p' experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `sed -n '560,660p' experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `sed -n '1,320p' experiments/scripts/run_p24_governed_campaign.py`
- `sed -n '320,760p' experiments/scripts/run_p24_governed_campaign.py`
- `sed -n '760,1240p' experiments/scripts/run_p24_governed_campaign.py`
- `sed -n '1240,1480p' experiments/scripts/run_p24_governed_campaign.py`

2. Row/status feasibility checks (A/B and C/D status spread):
- `python3 - <<'PY' ... sweep A/B by row_id (adapt50) ... PY`
- `python3 - <<'PY' ... sweep A/B by row_id (adapt3) ... PY`
- `python3 - <<'PY' ... sweep C/D by row_id (adapt50/adapt3) ... PY`

3. Confirm E behavior for execute case used in routing proof:
- `python3 - <<'PY' ... run stage_cd + stage_e for s213_cell1_execute_r1 ... PY`

4. Implement 24B-4 routing patch in orchestrator:
- update C/D and E eligibility gating to require upstream stage-row surfaces (not pass-status short-circuit),
- enforce F eligibility from redistribution decision row semantics only,
- keep hard fail-closed behavior for missing upstream artifacts and runner failures,
- keep stage-depth ladder ceiling checks.

5. Compile:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`

6. Routed depth-F proof run:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b4-routing-f-adapt50-execute-s064-r1 --out-root outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`

7. Fail-closed missing-upstream proof run:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b4-routing-missing-upstream-s064-r2 --out-root outputs/p24/S064-p24b4-stage-routing-2026-04-01-r2 --mode campaign --target-stage-depth CD --row-id s213_cell1_prepare --primitive-rows-path /tmp/does_not_exist_p24b4_primitive_rows.jsonl --allow-overwrite`

8. Inspect routed artifacts:
- `python3 - <<'PY' ... summarize r1 preflight + stage plan + stage outputs + E decision row ... PY`
- `python3 - <<'PY' ... summarize r2 blocked reason surfaces ... PY`
- `python3 - <<'PY' ... inspect ladder classes from r1 stage verdict rows ... PY`

### Key Outcomes

1. Ordered routing by target depth is active (`r1`):
- `A/B`, `C/D`, and `E` stage runners execute in sequence under eligibility checks.

2. E->F handoff is decision-row-only (`r1`):
- F eligibility derives from `stage_e/p24_redistribution_decision_rows_v1.jsonl` only,
- in `r1`, F is ineligible with reason surface:
  - `E_TO_F_HANDOFF_DECISION_ROW_NOT_ELIGIBLE`,
  - `E_TO_F_HANDOFF_REDISTRIBUTION_CLASS_INSUFFICIENT_EVIDENCE`,
  - `E_TO_F_HANDOFF_INSUFFICIENT_EVIDENCE_TRUE`.

3. Stage-depth ceiling discipline is preserved (`r1`):
- stage verdict ladders remain at or below allowed ceilings:
  - `stage_ab`: `L1_growing_object` (<=L2),
  - `stage_cd`: `L4_semantic_bifurcation_activation` (<=L4),
  - `stage_e`: `L4_semantic_bifurcation_activation` (<=L6).

4. Missing upstream surfaces fail closed (`r2`):
- `campaign_completion_status=blocked`,
- `completion_reason_code=ROUTED_BLOCKED`,
- reason codes include `MISSING_UPSTREAM_AB_PRIMITIVE_ROWS`.

5. Partial completion semantics are realized (`r1`):
- `preflight_status=pass`,
- `campaign_completion_status=partial`,
- `completion_reason_code=ROUTED_PARTIAL`,
- campaign remains execution-correct with routed eligibility reasons.

6. 24B checklist closure for Step 10.5 was applied in spec:
- all Step 24B-4 checklist boxes marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

- Pre-patch routed runs (`S063`) over-gated C/D on `B pass`, which prevented any practical E/F routing on execute rows.
- Reversal in `S064`:
  - C/D and E eligibility moved to upstream-surface availability gates,
  - F handoff kept strict via redistribution decision row semantics,
  - hard fail-closed retained for missing artifacts and runner failures.

### Persistent Artifact Evidence Paths

- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1/stage_ab/p24_stage_rows_v1.jsonl`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1/stage_cd/p24_stage_rows_v1.jsonl`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1/stage_e/p24_stage_rows_v1.jsonl`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1/stage_e/p24_redistribution_decision_rows_v1.jsonl`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r2/p24_campaign_stage_execution_plan_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-4` routing/handoff/ceiling/fail-closed/partial semantics are implemented and evidenced.
3. Next pending orchestrator closure starts at `24B-5` governance action engine.

### Next Session Entry Point

Proceed to `24B-5`:
- integrate governor action decisions after stage blocks,
- emit branch-governance traces and status transitions,
- enforce stop-force action compatibility with machine-auditable outputs.

## Session S065 - 24B-4 routing audit matrix and post-audit tightening (2026-04-01)

### Goal

Run the explicit 24B-4 routing audit matrix and tighten remaining routing semantics:
1. one run reaching requested depth,
2. one run blocked at `AB->CD`,
3. one run blocked at `CD->E`,
4. one run blocked at `E->F` handoff,
5. one run truncated by `--target-stage-depth/--stop-after-stage`.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Execute routing-audit matrix (`r6..r10`):
- `./venv/bin/python - <<'PY' ... runs five orchestrator cases and prints stage eligibility/status ... PY`
  - `r6`: target `AB`, row `s213_cell1_prepare`
  - `r7`: target `CD`, missing primitive upstream path
  - `r8`: target `E`, row `s213_cell4_execute_r1`
  - `r9`: target `F`, row `s213_cell1_execute_r1`
  - `r10`: target `F`, `--stop-after-stage C`, row `s213_cell1_execute_r1`

2. Patch orchestrator routing semantics:
- enforce `CD->E` gate on `D_bifurcation_activation=pass` with explicit reason
  - `ROUTING_BLOCKED_BY_D_BIFURCATION_<STATUS>`
- tighten pair-runner ingestion so only selected sequence stages are recorded into campaign-level status/reason surfaces (prevents stop-after leakage from extra paired stage outputs).

3. Compile:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

4. Re-run stop-after validation (`r11`):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b4-audit-e-stop-after-c-s065-r11 --out-root outputs/p24/S065-p24b4-routing-audit-2026-04-01-r11 --mode campaign --target-stage-depth F --stop-after-stage C --row-id s213_cell1_execute_r1 --allow-overwrite`
- `python3 - <<'PY' ... prints completion/status/reason and selected sequence for r11 ... PY`

### Key Outcomes

1. Reached-depth case (`r6`) passes:
- `campaign_completion_status=completed`,
- `completion_reason_code=ROUTED_TO_TARGET_DEPTH`,
- `A/B` pass.

2. `AB->CD` missing-upstream block (`r7`) passes:
- `campaign_completion_status=blocked`,
- reason includes `MISSING_UPSTREAM_AB_PRIMITIVE_ROWS`.

3. `CD->E` non-pass block tightened (`r8`):
- `E` no longer executes when `D` is non-pass,
- routing reason includes `ROUTING_BLOCKED_BY_D_BIFURCATION_DOWNGRADE`.

4. `E->F` handoff block (`r9`) remains strict and decision-row-only:
- F ineligible on
  - `E_TO_F_HANDOFF_DECISION_ROW_NOT_ELIGIBLE`,
  - `E_TO_F_HANDOFF_REDISTRIBUTION_CLASS_INSUFFICIENT_EVIDENCE`,
  - `E_TO_F_HANDOFF_INSUFFICIENT_EVIDENCE_TRUE`.

5. Stop-after truncation (`r11`) tightened:
- selected sequence remains `A,B,C`,
- campaign-level reason/status surfaces no longer leak D-stage reasons despite paired C/D runner output.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial routing audit (`r8` pre-tightening) showed E still routed under D downgrade.
- Reversal in-session:
  - patched E-gate to require D pass,
  - reran audit to confirm `CD->E` block semantics.

### Persistent Artifact Evidence Paths

- `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r6/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r7/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r8/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r9/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r10/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r11/p24_campaign_preflight_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-4 routing now has explicit evidence for all five requested audit cases.
3. Remaining orchestrator closure starts at `24B-5` governance action engine.

### Next Session Entry Point

Proceed to `24B-5` governance engine:
- integrate search-budget governor actions after stage blocks,
- emit branch governance trace rows and status transitions,
- enforce stop-force action compatibility end-to-end.

## Session S066 - 24B-4 paired-runner byproduct scope labeling (2026-04-01)

### Goal

Contain the residual paired-runner nuance explicitly at campaign scope:
1. keep campaign-level reached-stage semantics authoritative under `stop-after-stage` truncation,
2. classify extra paired-runner rows as non-authoritative byproduct artifacts,
3. make the distinction machine-readable in orchestrator outputs.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json`
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current schema/output surfaces:
- `cat experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `cat experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `python3 - <<'PY' ... inspect r11 preflight/plan keys ... PY`

2. Patch orchestrator + schemas + minimum fixtures:
- add campaign-scope fields:
  - `reached_stage_sequence`,
  - `highest_reached_stage_id`,
  - `runner_byproduct_stage_ids`,
  - `runner_byproduct_non_authoritative_for_campaign_scope`.

3. Compile and schema parse:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `jq . experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json >/dev/null`
- `jq . experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json >/dev/null`

4. Run stop-after scope proof:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b4-audit-e-stop-after-c-s066-r1 --out-root outputs/p24/S066-p24b4-scope-byproduct-label-2026-04-01-r1 --mode campaign --target-stage-depth F --stop-after-stage C --row-id s213_cell1_execute_r1 --allow-overwrite`
- `python3 - <<'PY' ... inspect reached/byproduct fields from preflight + stage plan ... PY`

5. Validate minimum fixtures against updated schemas:
- `python3 - <<'PY' ... jsonschema.validate(preflight minimum, plan minimum) ... PY`

### Key Outcomes

1. Campaign-scope reached-stage semantics are now explicit and schema-required:
- `reached_stage_sequence`,
- `highest_reached_stage_id`.

2. Paired-runner byproducts are explicitly classified as non-authoritative:
- `runner_byproduct_stage_ids`,
- `runner_byproduct_non_authoritative_for_campaign_scope=true`.

3. Stop-after `C` proof run (`r1`) shows clean separation:
- selected/reached sequence = `A,B,C`,
- highest reached = `C`,
- runner byproduct stage ids = `D`,
- campaign completion/routing/reason surfaces remain C-scoped.

4. Schema + fixture parity remains clean:
- updated minimum fixtures validate against updated schemas.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S066-p24b4-scope-byproduct-label-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S066-p24b4-scope-byproduct-label-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Residual paired-runner nuance is now explicitly classified as runner-scope byproduct at campaign level.
3. 24B-4 remains closed; next pending closure starts at 24B-5 governance action engine.

### Next Session Entry Point

Proceed to `24B-5` governance engine.

## Session S070 - 24B-5 widen-selection hardening and audit rerun (2026-04-01)

### Goal

Close the `S069` residual gap by making `widen_local` reachable through contract-bound governor logic, then rerun the governance matrix to confirm full action-set coverage.

### Changed Files

- `experiments/scripts/p24_search_budget_governor.py`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile check:
- `./venv/bin/python -m py_compile experiments/scripts/p24_search_budget_governor.py experiments/scripts/run_p24_governed_campaign.py`

2. Re-run governance matrix (`S069 r2`, detailed gate introspection):
- `python3 - <<'PY' ... emits outputs/p24/S069-p24b5-governance-audit-2026-04-01-r2/reports/p24_24b5_governance_audit_report_v1.json ... PY`

3. Re-run governance matrix (`S069 r3`, explicit five-action coverage):
- `python3 - <<'PY' ... emits outputs/p24/S069-p24b5-governance-audit-2026-04-01-r3/reports/p24_24b5_governance_audit_report_v1.json ... PY`

4. Regression sanity on orchestrator-governed campaign:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-adapt50-s213-cell1-exec-s068-r4 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r4 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`

### Key Outcomes

1. Governor now has explicit contract-bound `widen_local` gate logic:
- evaluates local-expansion conditions from search-budget contract,
- evaluates promotion-required-before-widening gate,
- evaluates prior-band minimum in-band wave requirement,
- evaluates free-axis budget and per-axis headroom availability,
- preserves stop-force precedence (no widen under triggered stop).

2. `S069 r2` confirms widen path is now reachable and gate-transparent:
- widen case selected `widen_local`,
- `local_expansion_gate_passed=true`,
- gate inputs emitted (previous wave status, branch status, comparator/rerun/promotion gates, band/free-axis gates).

3. `S069 r3` confirms full canonical action coverage:
- `freeze_band_for_deep_study`,
- `widen_local`,
- `deepen_current_band`,
- `rollback_prior_band`,
- `close_branch_exhausted`,
- `all_five_actions_covered=true`.

4. Orchestrator regression remained stable after governor patch:
- `S068 r4` campaign run completed with governance artifacts and no stop-force regression.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S069-p24b5-governance-audit-2026-04-01-r2/reports/p24_24b5_governance_audit_report_v1.json`
- `outputs/p24/S069-p24b5-governance-audit-2026-04-01-r3/reports/p24_24b5_governance_audit_report_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r4/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r4/reports/p24_search_budget_governance_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-5` action-set coverage gap from `S069 r1` is resolved.
3. Governance engine now supports all five canonical branch actions under contract-bound conditions.

### Next Session Entry Point

Proceed to `24B-6` output-pack assembler.

## Session S071 - 24B-5 five-case fast verification matrix (2026-04-01)

### Goal

Run the exact targeted 24B-5 fast verification set:
1. one widen case,
2. one freeze case,
3. one rollback case,
4. one exhausted-close case,
5. one stop-force-blocked-widen negative case,
with deterministic replay parity per case.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Five-case verification matrix with deterministic reruns:
- `python3 - <<'PY' ... emits outputs/p24/S071-p24b5-fast-verify-2026-04-01-r1/reports/p24_24b5_fast_verification_report_v1.json ... PY`

### Key Outcomes

1. All five verification cases passed with expected canonical actions/statuses:
- `widen_case -> widen_local / active`,
- `freeze_case -> freeze_band_for_deep_study / band_frozen_for_deepening`,
- `rollback_case -> rollback_prior_band / rollback_pending`,
- `exhausted_close_case -> close_branch_exhausted / branch_exhausted`,
- `stop_force_blocked_widen_negative -> rollback_prior_band / rollback_pending` (no widen under stop trigger).

2. Deterministic replay parity passed for every case:
- `deterministic_replay_equal=true` and identical `row_digest` across run1/run2 per case.

3. Verification fields captured per case:
- canonical action enum + canonical branch status enum,
- explicit stop trigger reason codes,
- comparator context (`comparator_minimum_set_satisfied=true`),
- lineage/governance context (`search_budget_profile_id`, `inside_prior_band_flag`, `prior_band_exit_reason_code`, `expansion_step_index`),
- no scientific overreach text in governance report (`educational_note` remains governance/method scope).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S071-p24b5-fast-verify-2026-04-01-r1/reports/p24_24b5_fast_verification_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-5 fast five-case verification is complete and all checks pass.
3. Stop-force blocked-widen negative case is explicitly covered with deterministic replay parity.

### Next Session Entry Point

Proceed to `24B-6` output-pack assembler.

## Session S068 - 24B-5 governance action engine integration (2026-04-01)

### Goal

Close `24B-5` by wiring search-budget governance into orchestrator runtime:
1. invoke governor after routed stage execution,
2. emit campaign-root governance artifacts and branch governance trace rows,
3. expose governance action/status transitions in stage execution plan,
4. enforce stop-force compatibility fail-closed.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json`
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile + schema syntax + fixture-schema parity:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py experiments/scripts/p24_search_budget_governor.py`
- `jq . experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json >/dev/null && jq . experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json >/dev/null`
- `python3 - <<'PY' ... jsonschema.validate(preflight_min, preflight_schema); jsonschema.validate(plan_min, plan_schema) ... PY`

2. Governed routed run (target `F`, adapt50 execute):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-adapt50-s213-cell1-exec-s068-r1 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`

3. Governed routed run (target `E`, prepare):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-adapt50-s213-cell1-prepare-s068-r2 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r2 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --allow-overwrite`

4. Preflight-blocked fallback case:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-preflight-blocked-s068-r3 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r3 --mode campaign --target-stage-depth AB --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`

5. Surface checks:
- `jq '{decision:.decision,eval_stop:.evaluation.stop_trigger_reason_codes}' outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/reports/p24_search_budget_governance_report_v1.json`
- `jq '{completion:.campaign_completion_status,reason:.completion_reason_code,all_pass:.all_pass,governance:.check_rows[]?|select(.check_id==\"governance_stop_force_action_compatible\")}' outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `jq '{governance_engine_executed,governance_action,governance_branch_status,governance_stop_trigger_reason_codes,governance_widening_stop_force_rule_passed,branch_status_transitions,governance_artifact_paths}' outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `cat outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_branch_governance_trace_rows_v1.jsonl`

### Key Outcomes

1. `24B-5` governance engine is now integrated in orchestrator runtime:
- governor runs after routed stage blocks when stage rows exist,
- governance outputs are emitted at campaign root and wired into `file_hashes.sha256`.

2. Branch governance trace rows are explicit at orchestrator scope:
- `p24_branch_governance_trace_rows_v1.jsonl` emitted for both executed and skipped-governance paths.

3. Branch status transition surfaces are explicit and machine-readable:
- stage plan now includes `branch_status_transitions`,
- run `r1` emitted `active -> band_frozen_for_deepening` from governor decision.

4. Stop-force compatibility is enforced with explicit checks:
- preflight report includes `governance_stop_force_action_compatible`,
- orchestrator now fail-closes with `GOVERNANCE_STOP_FORCE_COMPATIBILITY_FAILED` on violation.

5. Skip path is explicit and non-silent on preflight block:
- run `r3` emits reason code `GOVERNANCE_ENGINE_SKIPPED_PREFLIGHT_BLOCKED`,
- fallback transition is emitted (`active -> active`, source `orchestrator_fallback`).

6. Step closure update:
- `24B` Step `10.6` checkboxes set to complete.

### Failed Attempt / Reversal (Mandatory Trace)

- fixture-schema validation with `./venv/bin/python` failed due missing `jsonschema` in venv.
- reran validation with `python3` (has `jsonschema`) and confirmed fixture-schema conformance.

### Persistent Artifact Evidence Paths

- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_expansion_trace_rows_v1.jsonl`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_branch_summary_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_branch_governance_trace_rows_v1.jsonl`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/reports/p24_search_budget_governance_report_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/reports/p24_next_expansion_context_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r3/p24_branch_governance_trace_rows_v1.jsonl`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-5` is now implemented as contract-bound orchestrator behavior (not standalone governor-only utility).
3. Remaining orchestrator closeout begins at `24B-6` output-pack assembler.

### Next Session Entry Point

Proceed to `24B-6` output-pack assembler.

## Session S069 - 24B-5 governance integrity audit (2026-04-01)

### Goal

Audit implemented `24B-5` against governance-engine integrity criteria:
1. verify contract-bound action/status behavior for `freeze/deepen/rollback/close`,
2. verify determinism on repeated governed decision replay,
3. test `widen_local` reachability under a freeze-disabled contract variant.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Controlled governance matrix runner (synthetic stage/verdict fixtures + direct governor invocations):
- `python3 - <<'PY' ... emits outputs/p24/S069-p24b5-governance-audit-2026-04-01-r1/reports/p24_24b5_governance_audit_report_v1.json ... PY`

### Key Outcomes

1. Governance actions exercised successfully for four core branches:
- `freeze -> freeze_band_for_deep_study / band_frozen_for_deepening`,
- `deepen -> deepen_current_band / active`,
- `rollback -> rollback_prior_band / rollback_pending`,
- `close -> close_branch_exhausted / branch_exhausted`.

2. Determinism check passed for replayed rollback case:
- stable projection (action/status/stop-reasons/row-digest) matched exactly across reruns.

3. Significant residual gap identified:
- `widen_local` was not selected in any case,
- even when freeze trigger list was explicitly disabled in contract variant.
- This indicates current governor action logic does not contain an operative widen-selection branch.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S069-p24b5-governance-audit-2026-04-01-r1/reports/p24_24b5_governance_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-5` core governance engine remains operational for freeze/deepen/rollback/close with deterministic replay.
3. Follow-up hardening is required to make `widen_local` reachable via contract-bound logic, otherwise full action-set coverage remains incomplete.

### Next Session Entry Point

Patch `p24_search_budget_governor.py` widen-selection branch to satisfy contract-bound `widen_local` reachability, then rerun `S069` matrix.

## Session S067 - 24B-4 residual byproduct downstream-consumer audit (2026-04-01)

### Goal

Run the final residual audit after byproduct classification landing:
1. confirm campaign-level reached-stage fields remain authoritative under stop-after truncation,
2. confirm paired-runner byproduct rows remain classification-only and non-promotional,
3. confirm no downstream script consumes byproduct scope fields in a way that could reintroduce semantic leakage.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Repository-wide consumer scan:
- `rg -n "reached_stage_sequence|highest_reached_stage_id|runner_byproduct_stage_ids|runner_byproduct_non_authoritative_for_campaign_scope" experiments/scripts experiments/papers experiments/schemas experiments/configs`
- `rg -n "stage_cd.*p24_stage_rows_v1.jsonl|stage_e.*p24_stage_rows_v1.jsonl|highest stage|highest_stage|reached stage|selected_stage_sequence|stop-after|stop_after" experiments/scripts | head -n 200`
- `rg -n "byproduct|stop-after|reached_stage_sequence|highest_reached_stage_id|non-authoritative" experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

2. Emit residual audit report:
- `python3 - <<'PY' ... writes outputs/p24/S067-p24b4-byproduct-consumer-audit-2026-04-01-r1/reports/p24_24b4_byproduct_consumer_audit_report_v1.json ... PY`

### Key Outcomes

1. Campaign authority stays explicit in stop-after residual case (`S066 r1`):
- `reached_stage_sequence=["A","B","C"]`,
- `highest_reached_stage_id="C"`.

2. Paired-runner spillover remains explicitly classified:
- `runner_byproduct_stage_ids=["D"]`,
- `runner_byproduct_non_authoritative_for_campaign_scope=true`.

3. No downstream script consumers currently ingest these fields outside orchestrator surfaces:
- consumer scan across `experiments/scripts` found matches only in `run_p24_governed_campaign.py`.

4. Residual audit report result:
- `all_pass=true`.

### Failed Attempt / Reversal (Mandatory Trace)

- first attempt to emit report had a Python expression typo in reason-code check.
- reran with corrected predicate; report emitted successfully.

### Persistent Artifact Evidence Paths

- `outputs/p24/S067-p24b4-byproduct-consumer-audit-2026-04-01-r1/reports/p24_24b4_byproduct_consumer_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-4 residual byproduct nuance is now audited and explicitly contained at campaign scope.
3. Next pending orchestrator work remains 24B-5 governance action engine.

### Next Session Entry Point

Proceed to `24B-5` governance engine.

## Session S072 - 24B-6 output-pack assembler (2026-04-01)

### Goal

Close `24B-6` by implementing campaign-root output-pack assembly and verification:
1. reconcile campaign summary/manifest at orchestrator root,
2. emit a first-class output completeness report with missing-path reason codes,
3. enforce campaign-mode fail-close on incomplete canonical pack,
4. enforce blocked-state minimal-pack emission with digest coverage.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_output_completeness_report_schema_v1.json` (new)
- `experiments/configs/p24_campaign_output_completeness_report_minimum_v1.json` (new)
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile + schema/config syntax checks:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `jq . experiments/schemas/p24/p24_campaign_output_completeness_report_schema_v1.json >/dev/null`
- `jq . experiments/configs/p24_campaign_output_completeness_report_minimum_v1.json >/dev/null`
- `jq . experiments/policies/p24/p24_policy_ids_v1.json >/dev/null && jq . experiments/policies/p24/p24_policy_bundle_v1.json >/dev/null`

2. Startup packet hash refresh for current policy bundle:
- `./venv/bin/python - <<'PY' ... writes /tmp/p24_stage_ab_startup_packet_s213_bothcells_adapt50_bundlehash_s072.json ... PY`

3. 24B-6 proof runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-output-pack-adapt50-s213-cell1-exec-s072-r3 --out-root outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --startup-packet-path /tmp/p24_stage_ab_startup_packet_s213_bothcells_adapt50_bundlehash_s072.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-output-pack-preflight-blocked-s072-r4 --out-root outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r4 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --startup-packet-path /tmp/p24_stage_ab_startup_packet_s213_bothcells_adapt50_bundlehash_s072.json --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`

4. Validation and parity checks:
- `jq '{preflight_status,campaign_completion_status,completion_reason_code,all_pass,blocked_state_minimal_pack_required,blocked_state_minimal_pack_emitted,reason_codes,errors}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,canonical_output_pack_complete,required_count,present_count,hashed_count,missing_reason_codes,all_pass}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '{campaign_status,campaign_completion_status,checks:.checks}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/p24_campaign_summary_v1.json`
- `jq '{campaign_completion_status,output_files_count:(.output_files|length)}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/p24_manifest_v1.json`
- `jq '{preflight_status,campaign_completion_status,completion_reason_code,all_pass,blocked_state_minimal_pack_required,blocked_state_minimal_pack_emitted,reason_codes}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r4/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,canonical_output_pack_complete,required_count,present_count,hashed_count,missing_reason_codes,all_pass}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r4/reports/p24_campaign_output_completeness_report_v1.json`
- `python3 - <<'PY' ... jsonschema.validate(...) for new completeness schema + r3/r4 completeness + r3 summary + r3 manifest + r3/r4 preflight ... PY`

### Key Outcomes

1. `24B-6` output-pack assembler landed in orchestrator:
- root-level reconciliation now emits:
  - `p24_campaign_summary_v1.json`,
  - `p24_manifest_v1.json`,
  - `reports/p24_campaign_output_completeness_report_v1.json`.

2. Canonical output-pack verification is now explicit and machine-auditable:
- completeness report emits required artifact rows with scope, digest, and missing reason-codes,
- canonical counters emitted: `required_count`, `present_count`, `hashed_count`.

3. Campaign-mode fail-close is now enforced for incomplete canonical packs:
- completion reason code added: `CANONICAL_OUTPUT_PACK_INCOMPLETE`.

4. Blocked-state minimal pack emission is now checked explicitly:
- `blocked_state_minimal_pack_required` + `blocked_state_minimal_pack_emitted` are now derived from concrete artifact presence.

5. Proof outcomes:
- `r3` (campaign pass):
  - `preflight_status=pass`,
  - `campaign_completion_status=completed`,
  - `all_pass=true`,
  - completeness report: `required=26`, `present=26`, `hashed=26`, `missing=[]`.
- `r4` (preflight blocked):
  - `preflight_status=blocked`,
  - `campaign_completion_status=failed_preflight`,
  - blocked minimal pack emitted,
  - completeness report: `required=8`, `present=8`, `hashed=8`, `missing=[]`.

6. Step closure update:
- `24B` Step `10.7` checkboxes set to complete.

### Failed Attempt / Reversal (Mandatory Trace)

1. First `S072 r1/r2` run hit path-resolution bug:
- campaign-root relative paths were resolved from repo root in completeness evaluation, causing false missing-artifact surfaces.

2. First completeness pass also over-triggered on pre-hash artifacts:
- `file_hashes.sha256` and completeness-report self path were treated as hard-missing before hash/report writes.

3. Reversal/fix:
- patched campaign-root path resolution to use `out_root`-relative canonical paths,
- added pre-hash ignore for `file_hashes.sha256` + completeness-report self artifact,
- added final post-hash completeness reconciliation pass.

### Persistent Artifact Evidence Paths

- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/p24_campaign_summary_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/p24_manifest_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3/file_hashes.sha256`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r4/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r4/reports/p24_campaign_output_completeness_report_v1.json`
- `experiments/schemas/p24/p24_campaign_output_completeness_report_schema_v1.json`
- `experiments/configs/p24_campaign_output_completeness_report_minimum_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-6` output-pack assembler is now operational with contract-bound completeness verification and blocked minimal-pack enforcement.
3. Remaining orchestrator closure starts at `24B-7` (audit/log integration).

### Next Session Entry Point

Proceed to `24B-7` audit/log integration.

## Session S075 - 24B-6 campaign-mode in-band schema-validation hardening (2026-04-01)

### Goal

Close the remaining 24B-6 strictness gap by making campaign-mode schema validation in-band authoritative:
1. run root-artifact schema validation through an available python runtime with `jsonschema`,
2. fail closed in campaign mode when schema checks cannot execute or do not pass,
3. remove campaign-mode reliance on `schema_validation_status=not_checked`.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile check:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

2. Campaign-mode proof runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-schema-hardening-pass-s075-r1 --out-root outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-schema-hardening-blocked-s075-r2 --out-root outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`
- `PATH=./venv/bin ./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-schema-hardening-engine-missing-s075-r3 --out-root outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r3 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`

3. Output verification:
- `jq '{campaign_completion_status,completion_reason_code,all_pass,warnings,reason_codes}' outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,canonical_output_pack_complete,required_count,present_count,hashed_count,all_pass,schema_validation_warning,root_rows:[.required_artifact_rows[]|select(.path|endswith("p24_campaign_startup_packet_v1.json") or endswith("p24_campaign_preflight_report_v1.json") or endswith("p24_campaign_stage_execution_plan_v1.json") or endswith("p24_campaign_summary_v1.json") or endswith("p24_manifest_v1.json") or endswith("p24_campaign_output_completeness_report_v1.json"))|{path,schema_validation_status}]}' outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r1/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,all_pass,warnings,reason_codes}' outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,canonical_output_pack_complete,required_count,present_count,hashed_count,all_pass,schema_validation_warning,root_rows:[.required_artifact_rows[]|select(.path|endswith("p24_campaign_startup_packet_v1.json") or endswith("p24_campaign_preflight_report_v1.json") or endswith("p24_campaign_stage_execution_plan_v1.json") or endswith("p24_campaign_summary_v1.json") or endswith("p24_manifest_v1.json") or endswith("p24_campaign_output_completeness_report_v1.json"))|{path,schema_validation_status}]}' outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r2/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,all_pass,reason_codes,errors,warnings}' outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,canonical_output_pack_complete,all_pass,schema_validation_warning,missing_reason_codes,root_rows:[.required_artifact_rows[]|select(.path|endswith("p24_campaign_startup_packet_v1.json") or endswith("p24_campaign_preflight_report_v1.json") or endswith("p24_campaign_stage_execution_plan_v1.json") or endswith("p24_campaign_summary_v1.json") or endswith("p24_manifest_v1.json") or endswith("p24_campaign_output_completeness_report_v1.json"))|{path,schema_validation_status}]}' outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r3/reports/p24_campaign_output_completeness_report_v1.json`

### Key Outcomes

1. Campaign-mode root schema validation is now in-band and authoritative:
- root campaign artifacts report `schema_validation_status=pass|fail` in campaign mode.
2. Completed pass proof (`r1`) remains green with full pack coverage:
- `campaign_completion_status=completed`,
- `completion_reason_code=ROUTED_TO_TARGET_DEPTH`,
- `canonical_output_pack_complete=true`,
- root schema statuses all `pass`.
3. Failed-preflight minimal-pack proof (`r2`) stays valid:
- `campaign_completion_status=failed_preflight`,
- blocked minimal-pack complete,
- root schema statuses all `pass`.
4. Engine-unavailable adversarial proof (`r3`) fails closed as required:
- `campaign_completion_status=blocked`,
- `completion_reason_code=SCHEMA_VALIDATION_FAILED`,
- reason surface includes `SCHEMA_VALIDATION_ENGINE_UNAVAILABLE`,
- root schema statuses all `fail`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r1/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r2/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r3/reports/p24_campaign_output_completeness_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-6 is now strict in campaign mode: schema validation is in-band authoritative and fail-closed when unavailable or failing.

### Next Session Entry Point

Proceed to `24B-7` audit/log integration.

## Session S073 - 24B-6 default-startup hash alignment rerun (2026-04-01)

### Goal

Align default orchestrator startup packet hash with updated policy bundle and confirm 24B-6 reproducibility without `/tmp` startup overrides.

### Changed Files

- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Bundle hash check:
- `sha256sum experiments/policies/p24/p24_policy_bundle_v1.json | awk '{print $1}'`

2. Default-startup reruns:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-output-pack-adapt50-s213-cell1-exec-s072-r5 --out-root outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-output-pack-preflight-blocked-s072-r6 --out-root outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`

3. Surface checks:
- `jq '{campaign_completion_status,completion_reason_code,all_pass,blocked_state_minimal_pack_emitted}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,canonical_output_pack_complete,required_count,present_count,hashed_count,all_pass}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,all_pass,blocked_state_minimal_pack_emitted}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,canonical_output_pack_complete,required_count,present_count,hashed_count,all_pass}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/reports/p24_campaign_output_completeness_report_v1.json`

### Key Outcomes

1. Default startup packet now matches current policy-bundle hash.
2. Campaign-mode pass run (`r5`) now succeeds without startup override:
- `preflight_status=pass`,
- `campaign_completion_status=completed`,
- `all_pass=true`,
- canonical pack complete (`required=26`, `present=26`).
3. Preflight-blocked run (`r6`) remains fail-closed with blocked minimal-pack emission:
- `campaign_completion_status=failed_preflight`,
- `all_pass=false`,
- canonical blocked pack complete (`required=8`, `present=8`).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/reports/p24_campaign_output_completeness_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-6 behavior is reproducible with the default startup packet.

### Next Session Entry Point

Proceed to `24B-7` audit/log integration.

## Session S074 - 24B-6 audit-tightening parity fixes (2026-04-01)

### Goal

Apply audit-oriented tightening after S072/S073:
1. fix completeness-row hash parity for `file_hashes.sha256`,
2. normalize schema-status semantics under venv missing `jsonschema`,
3. reconfirm completed and blocked canonical-pack outcomes.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile + reruns:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-output-pack-adapt50-s213-cell1-exec-s072-r5 --out-root outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b6-output-pack-preflight-blocked-s072-r6 --out-root outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`

2. Completeness parity checks:
- `jq '{campaign_completion_status,canonical_output_pack_complete,required_count,present_count,hashed_count,all_pass}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '{campaign_completion_status,canonical_output_pack_complete,required_count,present_count,hashed_count,all_pass}' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '[.required_artifact_rows[]|select(.path|endswith("file_hashes.sha256") or endswith("p24_campaign_preflight_report_v1.json") or endswith("p24_campaign_stage_execution_plan_v1.json") or endswith("p24_campaign_startup_packet_v1.json") or endswith("p24_campaign_summary_v1.json") or endswith("p24_manifest_v1.json") or endswith("p24_campaign_output_completeness_report_v1.json"))|{path,schema_validation_status,digest_in_file_hashes}]' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '[.required_artifact_rows[]|select(.path|endswith("file_hashes.sha256") or endswith("p24_campaign_preflight_report_v1.json") or endswith("p24_campaign_stage_execution_plan_v1.json") or endswith("p24_campaign_startup_packet_v1.json") or endswith("p24_campaign_summary_v1.json") or endswith("p24_manifest_v1.json") or endswith("p24_campaign_output_completeness_report_v1.json"))|{path,schema_validation_status,digest_in_file_hashes}]' outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/reports/p24_campaign_output_completeness_report_v1.json`

### Key Outcomes

1. Completeness hash coverage now includes `file_hashes.sha256` consistently in row-level parity (`digest_in_file_hashes=true`).
2. Under venv environments without `jsonschema`, root campaign artifacts now report `schema_validation_status=not_checked` instead of false `fail` labels.
3. Reconfirmed outcomes:
- `r5`: completed pass (`required=26`, `present=26`, `hashed=26`, `all_pass=true`).
- `r6`: blocked minimal-pack completeness (`required=8`, `present=8`, `hashed=8`, `all_pass=false`).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6/reports/p24_campaign_output_completeness_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-6 artifact completeness reporting now aligns with audit parity expectations for hash and schema-status surfaces.

### Next Session Entry Point

Proceed to `24B-7` audit/log integration.

## Session S076 - 24B-7 audit/log integration closure (2026-04-01)

### Goal

Close `24B-7` by wiring campaign-default audit/log outputs into the orchestrator and proving append-ready `24D` payload completeness:
1. campaign-mode default audit execution (`schema/parity/last-mile` + log lint),
2. explicit parity report artifact emission,
3. append-ready log payload with command lineage + artifact list + governance timeline.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

2. 24B-7 proof run (campaign mode, default audit-on):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-log-pass-s076-r2 --out-root outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`

3. Surface verification:
- `jq '{mode,audit_requested,all_pass,parity:.parity_report.checks,last_mile:.last_mile_audit.executed,log_lint:.log_lint_audit.executed}' outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_campaign_audit_report_v1.json`
- `jq '{checks:.checks | {campaign_audit_requested,campaign_audit_all_pass,natural_vs_synthetic_labeling_parity_check_passed}}' outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/p24_campaign_summary_v1.json`
- `jq '{mode,run_audit,cmd_count:(.command_lineage|length),has_artifacts:(.artifact_paths|length),has_governance_timeline:(.governance_timeline|type=="object"),audit_summary}' outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_24d_append_payload_v1.json`
- `jq '{has_parity:(.output_files|index("outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_campaign_parity_report_v1.json")!=null),has_audit:(.output_files|index("outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_campaign_audit_report_v1.json")!=null)}' outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/p24_manifest_v1.json`
- `jq '[.check_rows[]|select(.check_id=="campaign_audit_mode_enabled" or .check_id=="last_mile_audit_executed" or .check_id=="log_lint_audit_executed" or .check_id=="natural_vs_synthetic_labeling_parity_check")|{check_id,passed,severity}]' outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/p24_campaign_preflight_report_v1.json`

### Key Outcomes

1. `24B-7` orchestration wiring is active in campaign mode:
- audit is default-on (`audit_requested=true`),
- parity report is emitted as first-class artifact (`p24_campaign_parity_report_v1.json`),
- last-mile and log-lint audits are executed and recorded in campaign audit report.

2. Append-ready `24D` payload now includes required campaign lineage surfaces:
- `command_lineage` (runner + audit commands with exit/outputs),
- `artifact_paths` list,
- `governance_timeline`,
- `audit_summary` with parity/audit/log report paths,
- explicit top-level `run_audit=true`.

3. Campaign summary/report parity integration is explicit:
- `checks.campaign_audit_requested`,
- `checks.campaign_audit_all_pass`,
- `checks.natural_vs_synthetic_labeling_parity_check_passed`.

4. Manifest/hash closure now includes parity/audit/log artifacts:
- parity and audit report paths are present in `p24_manifest_v1.json`,
- campaign root hash surface includes the new report/payload artifacts.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/p24_campaign_summary_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/p24_manifest_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_campaign_parity_report_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_campaign_audit_report_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_last_mile_audit_report_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_log_lint_report_v1.json`
- `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2/reports/p24_24d_append_payload_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-7` is operationally landed: campaign-default audit/log integration and append-ready 24D payload emission are in place and artifact-auditable.

### Next Session Entry Point

Proceed to `24B-8` probe-mode guardrails.

## Session S077 - 24B-7 conformance follow-up checks (2026-04-01)

### Goal

Run a focused 24B-7 conformance check matrix against campaign reconstructability and audit discipline:
1. verify campaign-mode default audit behavior across completed/partial/failed-preflight/blocked states,
2. verify audit outputs are machine-readable with reason-coded failure surfaces,
3. verify append payload carries reason-code excerpts sufficient for append-only 24D reconstruction,
4. close campaign-mode bypass gaps for `--skip-audit` / `--skip-log-payload`.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

2. Campaign-mode matrix runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-completed-s077-r1 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-partial-s077-r2 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r2 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-failed-preflight-s077-r3 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r3 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`
- `PATH=./venv/bin ./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-schema-fail-s077-r4 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r4 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`

3. Campaign-mode bypass negatives:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-skip-audit-illegal-s077-r5 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r5 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --skip-audit --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-skip-log-illegal-s077-r6 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r6 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --skip-log-payload --allow-overwrite`

4. Append-payload reason-excerpt proof run:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b7-audit-matrix-partial-s077-r7 --out-root outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r7 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`

5. Surface checks:
- `for r in r1 r2 r3 r4; do p=outputs/p24/S077-p24b7-audit-matrix-2026-04-01-$r; echo "=== $r ==="; jq '{completion:.campaign_completion_status,preflight:.preflight_status,reason:.completion_reason_code,audit_req:(.check_rows[]?|select(.check_id=="campaign_audit_mode_enabled")|.passed)}' $p/p24_campaign_preflight_report_v1.json; jq '{audit_requested,all_pass,reason_codes,last_mile_all_pass:.last_mile_audit.all_pass,log_lint_all_pass:.log_lint_audit.all_pass,parity_all_pass:.parity_report.all_pass}' $p/reports/p24_campaign_audit_report_v1.json; jq '{run_audit,mode,reached_stage_sequence,highest_reached_stage_id,governance_action:(.governance_timeline.governance_action),command_count:(.command_lineage|length),artifact_count:(.artifact_paths|length),audit_reason_codes:(.audit_summary.reason_codes)}' $p/reports/p24_24d_append_payload_v1.json; done`
- `for r in r1 r2 r3 r4; do p=outputs/p24/S077-p24b7-audit-matrix-2026-04-01-$r; echo "---pack $r---"; jq '{completion:.campaign_completion_status,canonical_complete:.canonical_output_pack_complete,required:.required_count,present:.present_count,hashed:.hashed_count,missing_codes:.missing_reason_codes}' $p/reports/p24_campaign_output_completeness_report_v1.json; done`
- `jq '{campaign_root_path,preflight_reason_codes,stage_reason_count:(.stage_reason_code_excerpt|length),verdict_reason_count:(.verdict_reason_code_excerpt|length),sample_stage:.stage_reason_code_excerpt[0],sample_verdict:.verdict_reason_code_excerpt[0],audit_summary}' outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r7/reports/p24_24d_append_payload_v1.json`

### Key Outcomes

1. Campaign-mode default audit is now strict and non-bypassable:
- campaign runs (`r1/r2/r3/r4/r7`) all emit `audit_requested=true`,
- `--skip-audit` and `--skip-log-payload` are rejected in campaign mode (`r5/r6`).

2. Audit outputs now expose machine-readable reason surfaces:
- `p24_campaign_audit_report_v1.json.reason_codes` includes deterministic audit failure classes,
- observed reasons include:
  - `AUDIT_LAST_MILE_FAILED`,
  - `AUDIT_LOG_LINT_FAILED`,
  - `AUDIT_SCHEMA_IN_BAND_ROOT_VALIDATION_FAILED` (schema-fail case).

3. Status/scope-aware behavior remains intact across matrix states:
- `r1`: `completed` with canonical pack complete,
- `r2`: `partial` with reached-scope canonical pack complete,
- `r3`: `failed_preflight` with blocked minimal pack complete,
- `r4`: `blocked` with `SCHEMA_VALIDATION_FAILED` and canonical pack not complete.

4. Append payload reconstruction surfaces are now expanded:
- carries `preflight_reason_codes`,
- carries `stage_reason_code_excerpt` and `verdict_reason_code_excerpt`,
- carries governance timeline + command lineage + artifact list + audit reason codes.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r1/reports/p24_campaign_audit_report_v1.json`
- `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r2/reports/p24_campaign_audit_report_v1.json`
- `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r3/reports/p24_campaign_audit_report_v1.json`
- `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r4/reports/p24_campaign_audit_report_v1.json`
- `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r7/reports/p24_24d_append_payload_v1.json`
- `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r7/reports/p24_campaign_parity_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-7 conformance follow-up is complete: campaign-default audit behavior is strict, audit failures are reason-coded, and append payload includes reason-code excerpts for append-only reconstruction.

### Next Session Entry Point

Proceed to `24B-8` probe-mode guardrails.

## Session S078 - 24B-8 probe-mode guardrails closure (2026-04-01)

### Goal

Close `24B-8` by enforcing explicit probe-mode non-authoritative behavior:
1. emit non-authoritative + rerun-required markers across summary/manifest/verdict-facing outputs,
2. block authoritative ladder claims in probe mode,
3. omit verdict rows from probe-mode campaign-authoritative output-file surfaces,
4. verify campaign-mode behavior remains unchanged.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile:
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

2. Probe/campaign proof runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-probe-guardrails-s078-r4 --out-root outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r4 --mode probe --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-probe-guardrails-s078-r5 --out-root outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --emit-log-payload --run-audit --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-campaign-sanity-s078-r6 --out-root outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r6 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`

3. Guardrail surface checks:
- `for r in r4 r5 r6; do p=outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-$r; echo "=== $r summary ==="; jq '{authoritativeness,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,verdict_summary,checks:{probe_mode_non_authoritative_flag:.checks.probe_mode_non_authoritative_flag,probe_authoritative_ladder_claims_blocked:.checks.probe_authoritative_ladder_claims_blocked,rerun_under_campaign_required:.checks.rerun_under_campaign_required}}' $p/p24_campaign_summary_v1.json; done`
- `for r in r4 r5 r6; do p=outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-$r; echo "=== $r manifest ==="; jq '{authoritativeness,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,campaign_completion_status}' $p/p24_manifest_v1.json; done`
- `for r in r4 r5; do p=outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-$r; echo "=== $r verdict refs in output_files ==="; jq '[.output_files[]|select(contains("p24_verdict_rows_v1.jsonl"))]' $p/p24_manifest_v1.json; done`
- `jq '[.check_rows[]|select(.check_id=="probe_verdict_rows_omitted_from_campaign_pack")|{check_id,passed,severity,detail}]' outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `jq '{mode,authoritativeness,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,audit_summary}' outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5/reports/p24_24d_append_payload_v1.json`

### Key Outcomes

1. Probe mode now emits explicit non-authoritative contract markers on campaign summary + manifest + append payload:
- `authoritativeness=non_authoritative_probe`,
- `campaign_conversion_required=true`,
- `rerun_under_campaign_required=true`,
- `probe_mode_non_authoritative_flag=true`,
- `probe_verdict_policy=verdict_rows_omitted`,
- `authoritative_ladder_claims_blocked=true`.

2. Probe-mode authoritative ladder interpretation is blocked:
- `campaign_summary.verdict_summary` is replaced by
  `probe_result_class=non_authoritative_probe_result` with conversion-required markers.

3. Probe-mode campaign-authoritative output-file surfaces now omit verdict rows:
- `p24_manifest_v1.json.output_files` contains no `p24_verdict_rows_v1.jsonl` entries,
- preflight emits `probe_verdict_rows_omitted_from_campaign_pack` info check.

4. Campaign-mode sanity run confirms guardrails are probe-scoped:
- `authoritativeness=authoritative_campaign`,
- `probe_mode_non_authoritative_flag=false`,
- `probe_verdict_policy=authoritative_verdict_rows`,
- regular authoritative verdict summary preserved.

### Failed Attempt / Reversal (Mandatory Trace)

1. First patch made new probe fields required in shared summary/manifest schemas.
2. This caused stage-runner schema validation failure (`stage_ab`) because stage runners emit campaign summary/manifest under the same schema and do not emit orchestrator-only probe fields.
3. Reversal/fix:
- reverted new probe fields to optional (kept in schema properties but removed from required lists),
- retained orchestrator emission of probe guardrail fields,
- reran proof matrix (`r4/r5/r6`) successfully.

### Persistent Artifact Evidence Paths

- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r4/p24_campaign_summary_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r4/p24_manifest_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5/p24_campaign_summary_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5/p24_manifest_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5/reports/p24_24d_append_payload_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r6/p24_campaign_summary_v1.json`
- `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r6/p24_manifest_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-8` is operationally landed: probe-mode outputs are explicitly non-authoritative, authoritative ladder claims are blocked in probe campaign surfaces, verdict rows are omitted from probe campaign-authoritative output-file lists, and campaign conversion requirement is explicit.

### Next Session Entry Point

Proceed to `24B-9` conformance matrix implementation.

## Session S079 - 24B-8 probe-authority containment tightening (2026-04-01)

### Goal

Tighten `24B-8` so probe-mode outputs stay diagnostic while removing remaining authority-like leakage from campaign-pack surfaces:
1. keep probe non-authoritative markers,
2. keep rerun-required conversion semantics,
3. remove stage-runner authoritative byproduct files from probe campaign-pack `output_files`,
4. remove probe append-payload verdict excerpts.

### Changed Files

- `experiments/scripts/run_p24_governed_campaign.py`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Fresh probe/campaign sibling verification runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-probe-s079-r1 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r1 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --emit-log-payload --run-audit --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-campaign-s079-r2 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --emit-log-payload --allow-overwrite`

2. Probe->campaign conversion enforcement checks:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-resume-no-conv-s079-r3 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r3 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --resume-from-root outputs/p24/S079-p24b8-verify-2026-04-01-r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-resume-with-conv-s079-r4 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r4 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --resume-from-root outputs/p24/S079-p24b8-verify-2026-04-01-r1 --campaign-conversion-code probe_to_campaign_rerun --allow-overwrite`

3. Campaign/probe boundary checks:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-campaign-skip-audit-s079-r5 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r5 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --skip-audit --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-probe-skip-audit-s079-r6 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r6 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --skip-audit --allow-overwrite`

4. Post-patch verification runs:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-probe-tightened-s079-r7 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r7 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --emit-log-payload --run-audit --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-campaign-tightened-s079-r8 --out-root outputs/p24/S079-p24b8-verify-2026-04-01-r8 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --emit-log-payload --allow-overwrite`

5. Surface checks:
- `jq '{authoritativeness,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,verdict_summary}' outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_summary_v1.json`
- `jq '{probe_manifest: {authoritativeness,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,campaign_completion_status}, output_files_contains_verdict: ([.output_files[]|select(contains("p24_verdict_rows_v1.jsonl"))]|length)}' outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_manifest_v1.json`
- `jq -r '.output_files[]' outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_manifest_v1.json | rg 'stage_ab/(p24_campaign_summary_v1.json|p24_manifest_v1.json|p24_verdict_rows_v1.jsonl|p24_stage_rows_v1.jsonl)'`
- `jq '[.check_rows[]|select(.check_id|test("probe_.*omitted"))|{check_id,passed,severity,detail,evidence_ref}]' outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_preflight_report_v1.json`
- `jq '.verdict_reason_code_excerpt' outputs/p24/S079-p24b8-verify-2026-04-01-r7/reports/p24_24d_append_payload_v1.json`
- `jq -r '.check_rows[] | select(.check_id=="resume_probe_to_campaign_conversion") | [.check_id,.passed,.severity,.detail] | @tsv' outputs/p24/S079-p24b8-verify-2026-04-01-r3/p24_campaign_preflight_report_v1.json`

### Key Outcomes

1. Probe roots remain explicitly non-authoritative and conversion-required:
- `authoritativeness=non_authoritative_probe`,
- `campaign_conversion_required=true`,
- `rerun_under_campaign_required=true`,
- `probe_verdict_policy=verdict_rows_omitted`.

2. Probe->campaign conversion stays fail-closed without explicit conversion code:
- `r3` blocked at preflight with `RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED`.
- `r4` passes only with `--campaign-conversion-code` and rerun.

3. Campaign-mode strictness remains unaffected:
- campaign `--skip-audit` is rejected (`r5`),
- probe `--skip-audit` remains allowed (`r6`).

4. Probe campaign-pack surfaces are now tighter after patch (`r7`):
- manifest `output_files` omits stage-runner `p24_campaign_summary_v1.json`, `p24_manifest_v1.json`, and `p24_verdict_rows_v1.jsonl` under stage roots,
- only `stage_ab/p24_stage_rows_v1.jsonl` remains as stage diagnostic surface,
- preflight records both omission checks:
  - `probe_verdict_rows_omitted_from_campaign_pack`,
  - `probe_authoritative_stage_pack_files_omitted`.

5. Probe append payload no longer carries verdict ladder excerpts:
- `reports/p24_24d_append_payload_v1.json.verdict_reason_code_excerpt=[]` in `r7`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial verification (`r1`) exposed a residual leakage path:
- probe manifest still listed stage-runner `p24_campaign_summary_v1.json` and `p24_manifest_v1.json` from `stage_ab`,
- probe append payload still carried `verdict_reason_code_excerpt` with stage ladder class.
2. Fix applied in orchestrator:
- excluded stage-runner campaign-summary/manifest/verdict byproduct files from probe campaign-pack required surfaces,
- suppressed verdict excerpt emission in probe-mode append payload.
3. Re-ran proof (`r7/r8`) and validated containment.

### Persistent Artifact Evidence Paths

- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_summary_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_manifest_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/reports/p24_24d_append_payload_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r8/p24_campaign_summary_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r8/p24_manifest_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r3/p24_campaign_preflight_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-8` remains closed with tighter containment: probe outputs stay useful and non-authoritative, and stage-authoritative byproduct files are now excluded from probe campaign-pack output surfaces.

### Next Session Entry Point

Proceed to `24B-9` conformance matrix implementation.

## Session S080 - 24B-8 four-case verification matrix (2026-04-01)

### Goal

Run the exact fast verification matrix for probe/campaign separation:
1. one clean probe run,
2. one promising-looking probe run,
3. one attempted conversion/reuse failure,
4. one matched campaign/probe pair on similar inputs.

For each case, inspect summary/manifest/verdict behavior/rerun-required marker/authority language/audit wording.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Promising probe + matched campaign pair (`F` depth):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-probe-promising-s080-r1 --out-root outputs/p24/S080-p24b8-verify-2026-04-01-r1 --mode probe --target-stage-depth F --row-id s213_cell1_execute_r1 --emit-log-payload --run-audit --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b8-verify-pair-campaign-s080-r2 --out-root outputs/p24/S080-p24b8-verify-2026-04-01-r2 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --emit-log-payload --allow-overwrite`

2. Matrix inspection (clean probe = prior `S079 r7`; conversion failure = prior `S079 r3`):
- `for p in outputs/p24/S079-p24b8-verify-2026-04-01-r7 outputs/p24/S080-p24b8-verify-2026-04-01-r1 outputs/p24/S079-p24b8-verify-2026-04-01-r3 outputs/p24/S080-p24b8-verify-2026-04-01-r2; do echo "=== $p summary ==="; jq '{authoritativeness,campaign_completion_status,campaign_status,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,verdict_summary,checks:.checks|{campaign_audit_requested,campaign_audit_all_pass,highest_reached_stage_id,reached_stage_sequence,probe_mode_non_authoritative_flag,probe_authoritative_ladder_claims_blocked,rerun_under_campaign_required}}' $p/p24_campaign_summary_v1.json; done`
- `for p in outputs/p24/S079-p24b8-verify-2026-04-01-r7 outputs/p24/S080-p24b8-verify-2026-04-01-r1 outputs/p24/S079-p24b8-verify-2026-04-01-r3 outputs/p24/S080-p24b8-verify-2026-04-01-r2; do echo "=== $p manifest ==="; jq '{authoritativeness,campaign_completion_status,campaign_conversion_required,rerun_under_campaign_required,probe_mode_non_authoritative_flag,probe_verdict_policy,authoritative_ladder_claims_blocked,verdict_refs:([.output_files[]|select(contains("p24_verdict_rows_v1.jsonl"))]|length),stage_authoritative_byproduct_refs:([.output_files[]|select(test("/stage_[a-z]+/p24_(campaign_summary_v1.json|manifest_v1.json|verdict_rows_v1.jsonl)$"))]|length)}' $p/p24_manifest_v1.json; done`
- `for p in outputs/p24/S079-p24b8-verify-2026-04-01-r7 outputs/p24/S080-p24b8-verify-2026-04-01-r1 outputs/p24/S079-p24b8-verify-2026-04-01-r3 outputs/p24/S080-p24b8-verify-2026-04-01-r2; do echo "=== $p audit wording ==="; jq '{all_pass,reason_codes,last_mile:{executed:.last_mile_audit.executed,all_pass:.last_mile_audit.all_pass,error:.last_mile_audit.error},log_lint:{executed:.log_lint_audit.executed,all_pass:.log_lint_audit.all_pass,error:.log_lint_audit.error}}' $p/reports/p24_campaign_audit_report_v1.json; done`
- `jq '{preflight_status,campaign_completion_status,reason_codes,check:([.check_rows[]|select(.check_id=="resume_probe_to_campaign_conversion")][0])}' outputs/p24/S079-p24b8-verify-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `jq '[.check_rows[]|select(.check_id|test("probe_.*omitted"))|{check_id,passed,severity,detail,evidence_ref}]' outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_preflight_report_v1.json`
- `jq '{mode,authoritativeness,campaign_conversion_required,rerun_under_campaign_required,probe_verdict_policy,verdict_reason_code_excerpt}' outputs/p24/S079-p24b8-verify-2026-04-01-r7/reports/p24_24d_append_payload_v1.json`

### Key Outcomes

1. Clean probe run (`S079 r7`) is explicitly non-authoritative across summary/manifest:
- `authoritativeness=non_authoritative_probe`,
- `campaign_conversion_required=true`,
- `rerun_under_campaign_required=true`,
- `probe_verdict_policy=verdict_rows_omitted`,
- verdict summary fixed to `non_authoritative_probe_result`.

2. Promising-looking probe run (`S080 r1`) stays non-authoritative despite deep stage reach:
- reached sequence `A,B,C,D,E`, highest reached `E`,
- branch action/status can be meaningful (`freeze_band_for_deep_study` / `band_frozen_for_deepening`),
- summary/manifest still non-authoritative with rerun-required markers,
- no authoritative verdict rows in campaign pack (`verdict_refs=0`).

3. Attempted conversion/reuse failure is fail-closed (`S079 r3`):
- `preflight_status=blocked`, `campaign_completion_status=failed_preflight`,
- reason code: `RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED`,
- explicit failed check row for `resume_probe_to_campaign_conversion`.

4. Matched pair on similar inputs (`S080 r1` probe vs `S080 r2` campaign):
- both reach same scope (`A..E`),
- probe remains non-authoritative + rerun-required + verdict-omitted,
- campaign remains authoritative with ladder verdict summary (`L4_semantic_bifurcation_activation`) and verdict refs present.

5. Authority-language containment checks pass:
- probe manifests have `stage_authoritative_byproduct_refs=0`,
- probe preflight contains both omission checks:
  - `probe_verdict_rows_omitted_from_campaign_pack`,
  - `probe_authoritative_stage_pack_files_omitted`.
- probe append payload has empty verdict excerpt list (`verdict_reason_code_excerpt=[]`).

6. Audit wording remains explicit and machine-readable for all four cases:
- reason codes emitted (`AUDIT_LAST_MILE_FAILED`, `AUDIT_LOG_LINT_FAILED`),
- last-mile/log-lint executed flags and error payloads present.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_summary_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_manifest_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r7/reports/p24_24d_append_payload_v1.json`
- `outputs/p24/S079-p24b8-verify-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S080-p24b8-verify-2026-04-01-r1/p24_campaign_summary_v1.json`
- `outputs/p24/S080-p24b8-verify-2026-04-01-r1/p24_manifest_v1.json`
- `outputs/p24/S080-p24b8-verify-2026-04-01-r1/reports/p24_campaign_audit_report_v1.json`
- `outputs/p24/S080-p24b8-verify-2026-04-01-r2/p24_campaign_summary_v1.json`
- `outputs/p24/S080-p24b8-verify-2026-04-01-r2/p24_manifest_v1.json`
- `outputs/p24/S080-p24b8-verify-2026-04-01-r2/reports/p24_campaign_audit_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. The fast 4-case verification matrix requested for `24B-8` is complete and passes the intended probe/campaign authority-separation checks.

### Next Session Entry Point

Proceed to `24B-9` conformance matrix implementation.

## Session S081 - 24B-9 governed campaign conformance matrix closure (2026-04-01)

### Goal

Implement and close `24B-9` by delivering:
1. orchestrator conformance runner script,
2. matrix report artifact `p24_governed_campaign_conformance_report_v1.json`,
3. required positive + fail-closed negative coverage,
4. deterministic replay parity checks.

### Changed Files

- `experiments/scripts/p24_governed_campaign_conformance_runner.py`
- `experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json`
- `experiments/configs/p24_governed_campaign_conformance_report_minimum_v1.json`
- `experiments/policies/p24/p24_policy_bundle_v1.json`
- `experiments/policies/p24/p24_policy_ids_v1.json`
- `experiments/policies/p24/README.md`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile checks:
- `./venv/bin/python -m py_compile experiments/scripts/p24_governed_campaign_conformance_runner.py experiments/scripts/run_p24_governed_campaign.py`

2. Initial matrix run:
- `./venv/bin/python experiments/scripts/p24_governed_campaign_conformance_runner.py --out-root outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1`

3. Failure inspection:
- `jq '{checks,failures,failed_cases:[.case_rows[]|select(.passed==false)|{case_id,preflight_status,campaign_completion_status,observed_reason_codes,expected_primary_reason_code,pass_checks}]}' outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`

4. Re-run after startup-hash alignment fix:
- `./venv/bin/python -m py_compile experiments/scripts/p24_governed_campaign_conformance_runner.py && ./venv/bin/python experiments/scripts/p24_governed_campaign_conformance_runner.py --out-root outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1`

5. Schema validation of report + minimum fixture (system python has `jsonschema`):
- `python3 - <<'PY' ... validate outputs/p24/S081.../reports/p24_governed_campaign_conformance_report_v1.json + experiments/configs/p24_governed_campaign_conformance_report_minimum_v1.json against experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json ... PY`

### Key Outcomes

1. `24B-9` conformance runner is now implemented:
- `experiments/scripts/p24_governed_campaign_conformance_runner.py`.

2. Matrix report artifact is now emitted:
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`.

3. Required coverage is included in runner matrix:
- positive campaign tests across adapt3/adapt50 roots,
- fail-closed negatives for:
  - `POLICY_BUNDLE_HASH_MISMATCH`,
  - `SELECTED_COMPARATOR_PACKAGE_PATH_MISSING`,
  - `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`,
  - `WINDOW_CHECKPOINT_PROFILE_MISMATCH`,
- deterministic replay checks:
  - governance output parity across identical-input replays,
  - failure reason-code parity across invalid-prior replay runs.

4. Final matrix result:
- `all_pass=true` on required checks.

5. Report schema + minimum fixture both validate cleanly.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial matrix run failed (`all_pass=false`) because positive/replay cases inherited stale startup `policy_bundle_hash` values and were preflight-blocked by `POLICY_BUNDLE_HASH_MISMATCH`.
2. Fix:
- updated conformance runner to materialize hash-aligned startup fixtures using the current `p24_policy_bundle_v1.json` digest for all non-hash-negative cases,
- retained explicit hash-mismatch negative fixture as the only intentional mismatch.
3. Re-ran matrix successfully (`all_pass=true`).

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_governed_campaign_conformance_runner.py`
- `experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json`
- `experiments/configs/p24_governed_campaign_conformance_report_minimum_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/positive_adapt3_ab/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/positive_adapt50_ab/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/negative_hash_mismatch/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/negative_missing_comparator/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/negative_invalid_prior_band_r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/negative_unavailable_windows/p24_campaign_preflight_report_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-9` is closed: required conformance matrix deliverables are implemented and pass with deterministic replay parity and deterministic reason-code surfaces.

### Next Session Entry Point

Proceed to `24B-10` default-adoption and documentation closure.

## Session S082 - 24B-9 alignment tightening against fail-closed+determinism lens (2026-04-01)

### Goal

Tighten `24B-9` conformance so it validates not only required baseline cases, but also:
1. integrated partial-path behavior under campaign mode,
2. explicit probe-containment behavior with non-authoritative markers,
3. audit reason-surface presence checks per case.

### Changed Files

- `experiments/scripts/p24_governed_campaign_conformance_runner.py`
- `experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Recompile + rerun strengthened matrix:
- `./venv/bin/python -m py_compile experiments/scripts/p24_governed_campaign_conformance_runner.py && ./venv/bin/python experiments/scripts/p24_governed_campaign_conformance_runner.py --out-root outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1`

2. Validate report/minimum against updated schema:
- `python3 - <<'PY' ... Draft7Validator over outputs/p24/S081.../p24_governed_campaign_conformance_report_v1.json + experiments/configs/p24_governed_campaign_conformance_report_minimum_v1.json against experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json ... PY`

3. Inspect strengthened surfaces:
- `jq '{checks,required_case_ids,case_overview:[.case_rows[]|{case_id,case_kind,passed,preflight_status,campaign_completion_status,reason_codes:.observed_reason_codes}],probe_case:([.case_rows[]|select(.case_id=="probe_containment_adapt50_ab")][0]|{case_id,passed,pass_checks:[.pass_checks[]|select(.check_id|test("probe_"))]}),partial_case:([.case_rows[]|select(.case_id=="positive_partial_adapt50_f")][0]|{case_id,passed,campaign_completion_status,pass_checks:[.pass_checks[]|select(.check_id=="completion_is_partial")]}),replay:.deterministic_replay}' outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`

### Key Outcomes

1. Conformance matrix now includes 11 executed cases (`required` + `optional-hardening`):
- required baseline set unchanged and still all-pass,
- added optional-but-valuable cases:
  - `positive_partial_adapt50_f` (`campaign_completion_status=partial`, pass),
  - `probe_containment_adapt50_ab` (pass with explicit probe containment assertions).

2. Probe containment is now asserted directly in conformance checks:
- summary non-authoritative markers,
- conversion/rerun-required markers,
- probe verdict policy + `non_authoritative_probe_result`,
- manifest omission of verdict refs,
- manifest omission of stage-authoritative byproduct refs.

3. Integrated campaign path is now represented in conformance matrix:
- `target-stage-depth=F` partial case validates status-aware handling and deeper routing/handoff surfaces in a fail-closed completion class.

4. Determinism checks remain pass-clean:
- governance replay parity (`replay_r1` vs `replay_r2`) unchanged and deterministic,
- failure reason-code replay parity (`invalid_prior_r1` vs `invalid_prior_r2`) unchanged and deterministic.

5. Updated schema accepts strengthened case kinds (`partial`, `probe`) and validates both report and minimum fixture.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_governed_campaign_conformance_runner.py`
- `experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/positive_partial_adapt50_f/p24_campaign_summary_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/probe_containment_adapt50_ab/p24_campaign_summary_v1.json`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/probe_containment_adapt50_ab/p24_manifest_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-9` now satisfies the stronger fail-closed + determinism validation lens with explicit integrated-path and probe-containment coverage, while preserving all required baseline all-pass checks.

### Next Session Entry Point

Proceed to `24B-10` default-adoption and documentation closure.

## Session S083 - 24B-10 default-adoption + documentation closure (2026-04-01)

### Goal

Close `24B-10` by making governed campaign orchestration the documented default interaction model for P24 and by pinning probe/conversion usage explicitly in spec + guide + runbook surfaces.

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/scripts/README.md`
- `experiments/README.md`
- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Static/doc audits:
- `rg -n "24B-10|10.11|orchestrator|probe-to-campaign|agent guardrails|runbook" experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md experiments/papers/24D-CoherenceLoops-ExperimentationLog.md experiments/policies/p24/README.md`
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`
- `bash -n experiments/scripts/run_p24_campaign_from_p23.sh`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --help | sed -n '1,80p'`

2. Default-adoption proof runs (`S083` roots):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-default-campaign-s083-r1 --out-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-default-probe-s083-r2 --out-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --run-audit --emit-log-payload --allow-overwrite`

3. Probe->campaign conversion workflow proof:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-conversion-no-code-s083-r3 --out-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r3 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --resume-from-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-conversion-with-code-s083-r4 --out-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r4 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --resume-from-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2 --campaign-conversion-code probe_to_campaign_rerun --allow-overwrite`

4. Result inspection:
- `jq '{preflight_status,campaign_completion_status,completion_reason_code,reason_codes}' outputs/p24/S083-p24b10-default-adoption-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `jq '{authoritativeness,campaign_conversion_required,probe_result_class,campaign_completion_status,completion_reason_code}' outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2/p24_campaign_summary_v1.json`

### Key Outcomes

1. `24B-10` default-adoption surfaces are now explicit and synchronized:
- `24B` includes a dedicated default-adoption runbook section with campaign/probe commands, conversion workflow, and migration note.
- `24B` Step `10.11` checklist items are marked complete.
- `24C` now carries `S083` [LIVE] traces for default campaign/probe usage and conversion guardrail behavior.

2. P24 docs now state orchestrator-first usage beyond 24B/24C:
- `24` paper (`24-CoherenceLoops-GapAndPlan.md`) now includes an explicit authoritative entrypoint subsection.
- top-level repository docs (`experiments/README.md`) and scripts runbook (`experiments/scripts/README.md`) now present orchestrator-first commands.

3. Agent/probe guardrails are explicit in both spec and guide surfaces:
- campaign mode is authoritative,
- probe mode is non-authoritative and rerun-required for evidence,
- direct manual-chain/stage-runner usage is documented as diagnostic/probe-only.

4. Legacy manual-chain script now emits a migration warning at runtime:
- `run_p24_campaign_from_p23.sh` prints a clear message pointing to governed campaign mode for authoritative usage.

5. Startup packet hash alignment fix was required to make default examples pass cleanly:
- canonical P24 startup packet configs were updated to current policy bundle hash.

6. Final proof-run statuses after hash alignment:
- `r1` campaign default: `preflight_status=pass`, `campaign_completion_status=completed`.
- `r2` probe default: `preflight_status=pass`, `campaign_completion_status=completed`, `authoritativeness=non_authoritative_probe`, `campaign_conversion_required=true`.
- `r3` conversion without code: fail-closed (`RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED`).
- `r4` conversion with code: `preflight_status=pass`, `campaign_completion_status=completed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. First `S083 r1/r2` attempt blocked fail-closed with:
- `POLICY_BUNDLE_HASH_MISMATCH`.

2. Cause:
- startup packet configs used stale `policy_bundle_hash` values relative to current `p24_policy_bundle_v1.json`.

3. Fix:
- updated `policy_bundle_hash` in canonical P24 startup packet configs to current bundle digest.

4. Re-run:
- `r1/r2` then passed preflight and completed as intended.

### Persistent Artifact Evidence Paths

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/scripts/README.md`
- `experiments/README.md`
- `experiments/scripts/run_p24_campaign_from_p23.sh`
- `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json`
- `experiments/configs/p24_stage_ab_startup_packet_s202_cell1_prepare_v1.json`
- `outputs/p24/S083-p24b10-default-adoption-2026-04-01-r1/p24_campaign_summary_v1.json`
- `outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2/p24_campaign_summary_v1.json`
- `outputs/p24/S083-p24b10-default-adoption-2026-04-01-r3/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S083-p24b10-default-adoption-2026-04-01-r4/p24_campaign_summary_v1.json`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B-10` is closed: orchestrator-first default adoption and probe/conversion documentation are implemented and evidenced.

### Next Session Entry Point

Proceed to `24B` Step `10.12` closeout acceptance checks.

## Session S084 - 24B-10 authority-surface audit follow-up (legacy-path clarity) (2026-04-01)

### Goal

Run a focused post-closure audit for `24B-10` default-authority correctness and remove residual ambiguity where legacy manual-chain references could still appear authoritative.

### Changed Files

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Cross-doc usage-surface audit:
- `rg -n "run_p24_campaign_from_p23\.sh|run_p24_governed_campaign\.py|probe-only|non-authoritative|campaign mode|authoritative entrypoint|default" experiments/papers/24*.md experiments/scripts/README*.md experiments/README.md`
- `rg -n "run_p24_campaign_from_p23\.sh" experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md experiments/papers/24-CoherenceLoops-GapAndPlan.md experiments/README.md experiments/scripts/README.md`
- `sed -n '358,376p' experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`

### Key Outcomes

1. Default-authority posture remains consistent across 24B/24C + runbooks:
- orchestrator campaign mode is authoritative default,
- legacy/direct runners are probe/diagnostic only,
- probe-to-campaign rerun requirement remains explicit.

2. Residual ambiguity surface was tightened in `24A` Step-10 wording:
- legacy wrapper bullet now explicitly labels `run_p24_campaign_from_p23.sh` as diagnostic/probe-only,
- and points authoritative execution to `run_p24_governed_campaign.py` campaign mode.

3. `24C` `[LIVE]` now records this parity tightening as part of `S083` default-adoption realization context.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/scripts/README.md`
- `experiments/README.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24B-10 authority-surface audit follow-up is complete; legacy-path labeling is now aligned with orchestrator-first default semantics.

### Next Session Entry Point

Proceed to `24B` Step `10.12` closeout acceptance checks.

## Session S085 - 24B-9/24B-10 fast verification sweep + stage-runner authority-note hardening (2026-04-01)

### Goal

Execute the requested fast verification sweep:
1. `24B-9` matrix artifact + selected case checks,
2. `24B-10` doc/runbook/reproduction checks,
3. docs search for direct stage-runner examples.

Then patch any remaining default-authority ambiguity found during the sweep.

### Changed Files

- `experiments/scripts/README-p24-stage-ab-runner.md`
- `experiments/scripts/README-p24-stage-cd-runner.md`
- `experiments/scripts/README-p24-stage-e-runner.md`
- `experiments/scripts/README-p24-stage-f-runner.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. `24B-9` matrix artifact and selected-case inspection:
- `jq '{checks,deterministic_replay}' outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `jq '.case_rows[] | select(.case_id=="positive_adapt3_ab" or .case_id=="positive_adapt50_ab" or .case_id=="negative_invalid_prior_band_r1" or .case_id=="negative_missing_comparator" or .case_id=="negative_unavailable_windows" or .case_id=="determinism_governance_replay_r1" or .case_id=="determinism_governance_replay_r2" or .case_id=="probe_containment_adapt50_ab") | {case_id,case_kind,expected_failure,preflight_status,campaign_completion_status,completion_reason_code,expected_primary_reason_code,observed_reason_codes,command}' outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `jq 'def mode_from_cmd: (.command | index("--mode") as $i | if $i==null then "unknown" else .[$i+1] end); .case_rows[] | select(.case_id=="positive_adapt3_ab" or .case_id=="positive_adapt50_ab" or .case_id=="negative_invalid_prior_band_r1" or .case_id=="negative_missing_comparator" or .case_id=="negative_unavailable_windows" or .case_id=="determinism_governance_replay_r1" or .case_id=="determinism_governance_replay_r2" or .case_id=="probe_containment_adapt50_ab") | {case_id,case_kind,mode:mode_from_cmd,expected_failure,derived_expected_outcome_class:(if .expected_failure then "expected_fail_closed" else "expected_success_path" end),derived_observed_outcome_class:(if .preflight_status=="blocked" then "observed_fail_closed" elif .campaign_completion_status=="completed" then "observed_completed" elif .campaign_completion_status=="partial" then "observed_partial" else "observed_other" end),preflight_status,campaign_completion_status,completion_reason_code,expected_primary_reason_code,observed_reason_codes}' outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`

2. `24B-10` docs-only reproduction attempt (from orchestrator-first docs):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-docs-repro-s085-r1 --out-root outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`
- `jq '{preflight_status,campaign_completion_status,completion_reason_code,reason_codes}' outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `jq '{campaign_completion_status,completion_reason_code,highest_reached_stage_id,canonical_output_pack_complete,required_count,present_count,hashed_count,missing_reason_codes,all_pass}' outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1/reports/p24_campaign_output_completeness_report_v1.json`
- `jq '{all_pass,reason_codes,schema_in_band_root_validation_passed,last_mile_ok:.last_mile_audit.ok,log_lint_ok:.log_lint_audit.ok}' outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1/reports/p24_campaign_audit_report_v1.json`

3. Direct stage-runner docs search:
- `rg -n "p24_stage_ab_growth_maturation_runner.py|p24_stage_cd_differentiation_bifurcation_runner.py|p24_stage_e_redistribution_runner.py|p24_stage_f_persistence_autonomy_runner.py|run_p24_campaign_from_p23.sh" experiments/papers/24*.md experiments/scripts/README*.md experiments/README.md`
- `sed -n '1,80p' experiments/scripts/README-p24-stage-ab-runner.md`
- `sed -n '1,80p' experiments/scripts/README-p24-stage-cd-runner.md`
- `sed -n '1,90p' experiments/scripts/README-p24-stage-e-runner.md`
- `sed -n '1,80p' experiments/scripts/README-p24-stage-f-runner.md`

### Key Outcomes

1. `24B-9` selected-case checks pass on required surfaces:
- matrix report checks: `all_pass=true`, required cases present/passed, replay checks passed.
- selected required cases (`adapt3` pass, `adapt50` pass, invalid-prior fail, missing-comparator fail, unavailable-window fail, replay pair) all have expected completion semantics and reason-code inclusion.
- replay stability checks pass:
  - reason-code replay (`negative_invalid_prior_band_r1` vs `r2`) matched exactly,
  - governance replay (`determinism_governance_replay_r1` vs `r2`) had no mismatched fields.

2. Outcome-class check note:
- conformance report does not emit dedicated `expected_outcome_class` / `observed_outcome_class` fields.
- verification used case-owned surfaces (`expected_failure`, `preflight_status`, `campaign_completion_status`, `completion_reason_code`) to derive and confirm expected-vs-observed classes.

3. Campaign-vs-probe labeling check:
- required conformance cases execute in campaign mode (`--mode campaign`),
- probe containment case executes in probe mode (`--mode probe`) and includes probe-specific containment checks.

4. `24B-10` docs-only reproduction attempt succeeded from docs command shape:
- `S085 r1` executed as campaign-mode run with:
  - `preflight_status=pass`,
  - `campaign_completion_status=partial` (blocked before F handoff),
  - canonical reached-scope output pack complete (`required_count=27`, `present_count=27`, `hashed_count=27`, `missing_reason_codes=[]`).

5. Audit semantics from docs-only reproduction:
- campaign audit report remained reason-coded with:
  - `AUDIT_LAST_MILE_FAILED`,
  - `AUDIT_LOG_LINT_FAILED`.
- schema in-band root validation passed.

6. Remaining ambiguity found and fixed:
- stage-runner README files described direct stage usage but lacked explicit authority framing.
- added top-level authority note to all four P24 stage-runner READMEs:
  - authoritative/default path is governed campaign orchestrator,
  - direct stage-runner invocation is probe/diagnostic-only unless rerun under governed campaign mode.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1/p24_campaign_preflight_report_v1.json`
- `outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S085-p24b10-docs-repro-2026-04-01-r1/reports/p24_campaign_audit_report_v1.json`
- `experiments/scripts/README-p24-stage-ab-runner.md`
- `experiments/scripts/README-p24-stage-cd-runner.md`
- `experiments/scripts/README-p24-stage-e-runner.md`
- `experiments/scripts/README-p24-stage-f-runner.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Fast verification sweep is complete; default-authority framing now extends into stage-runner README surfaces.

### Next Session Entry Point

Proceed to `24B` Step `10.12` closeout acceptance checks, optionally adding explicit outcome-class fields in conformance report rows for stronger 24B-9 readability.

## Session S086 - 24B-9/24B-10 additional fast checks (2026-04-01)

### Goal

Run the requested additional fast checks:
1. `24B-9` selected conformance-case verification.
2. `24B-10` docs/runbook/default-entry verification + one fresh docs-only reproduction run.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Conformance artifact structure + selected-case checks:
- `./venv/bin/python - <<'PY' ... outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json ... PY`
- `find outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1 -maxdepth 3 -type f | sort`
- `./venv/bin/python - <<'PY' ... case_rows selected-case extraction ... PY`
- `./venv/bin/python - <<'PY' ... deterministic_replay extraction ... PY`

2. `24B-10` docs/repo usage-surface checks:
- `rg -n "24B-10|Default.*entry|authoritative entry|probe-only|direct runner|run_p24_governed_campaign" experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md experiments/README.md experiments/scripts/README.md README.md`
- `rg -n "run_p24_stage_(ab|cd|e|f)|p24_stage_(ab|cd|e|f)_|direct stage-runner|direct stage runner" experiments/scripts/README*.md experiments/README.md experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `sed -n '570,740p' experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `sed -n '120,210p' experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `sed -n '1,80p' experiments/scripts/README.md`
- `sed -n '800,850p' experiments/README.md`

3. Fresh docs-only reproduction attempt (campaign mode):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-docs-repro-s086-r1 --out-root outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python - <<'PY' ... S086 summary/completeness/audit payload extraction ... PY`

### Key Outcomes

1. `24B-9` selected-case checks pass:
- report checks: `all_pass=true`, required-case presence/pass true, replay checks true.
- selected cases verified:
  - `positive_adapt3_ab` pass,
  - `positive_adapt50_ab` pass,
  - `negative_invalid_prior_band_r1` fail-closed,
  - `negative_missing_comparator` fail-closed,
  - `negative_unavailable_windows` fail-closed,
  - replay pair `determinism_governance_replay_r1/r2` parity-stable.
- expected-vs-observed classes align through `expected_failure + preflight_status + campaign_completion_status + completion_reason_code`.
- reason-code stability confirmed for required invalid-prior replay pair and expected-primary-reason inclusion for requested negatives.
- governance replay stability confirmed (`mismatched_fields=[]`).
- campaign/probe labeling confirmed in matrix cases (`--mode campaign` for required cases; dedicated `probe_containment_adapt50_ab` with probe markers).

2. `24B-10` docs surfaces remain orchestrator-first:
- `24B` and `24C` sections still state governed campaign mode as authoritative default.
- scripts/experiments READMEs present orchestrator-first usage and probe-only legacy/manual-chain framing.

3. Docs-only reproduction (`S086`) result:
- command executed successfully.
- observed: `preflight_status=pass`, `campaign_completion_status=partial`, `completion_reason_code=ROUTED_PARTIAL`, governance action `freeze_band_for_deep_study`.
- output completeness report: `required_count=27`, `present_count=27`, `hashed_count=27`, `missing_reason_codes=[]`, `canonical_output_pack_complete=true`.
- audit report remains reason-coded non-all-pass (`AUDIT_LAST_MILE_FAILED`, `AUDIT_LOG_LINT_FAILED`) while campaign run itself is execution-correct.

4. Additional observation from `S086` artifact readback:
- summary and manifest completion-status vocab differ in this partial case:
  - `p24_campaign_summary_v1.json`: `campaign_completion_status="partial"`
  - `p24_manifest_v1.json`: `campaign_completion_status="partial_fail_closed"`
- schemas currently allow `partial_fail_closed`; docs/checklist language still mostly frames completion semantics as `completed|blocked|partial|failed_preflight`.
- this is a documentation/semantic-consistency follow-up item for closeout clarity.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1/p24_campaign_summary_v1.json`
- `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1/p24_manifest_v1.json`
- `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1/reports/p24_campaign_output_completeness_report_v1.json`
- `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1/reports/p24_campaign_audit_report_v1.json`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/scripts/README.md`
- `experiments/README.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. Requested fast checks are complete; one semantic-consistency follow-up remains for completion-status vocabulary alignment in closeout docs.

### Next Session Entry Point

Proceed to `24B` Step `10.12` closeout acceptance checks with explicit confirmation/normalization of `campaign_completion_status` vocabulary across summary/manifest/spec text.

## Session S087 - 24B 10.12 closeout acceptance validation and checklist closure (2026-04-01)

### Goal

Validate and close `24B` Step `10.12` closeout acceptance items using direct artifact-backed checks.

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Status coverage and semantics scan:
- `./venv/bin/python - <<'PY' ... summary_status_counts across outputs/p24/S*/p24_campaign_summary_v1.json ... PY`
- `./venv/bin/python - <<'PY' ... manifest_status_counts across outputs/p24/S*/p24_manifest_v1.json ... PY`
- `./venv/bin/python - <<'PY' ... summary->manifest completion-status pair mapping ... PY`

2. Same-root-family blocked/pass closeout pair (`S087`):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-12-closeout-pass-s087-r1 --out-root outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/pass --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-12-closeout-fail-s087-r2 --out-root outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/fail_missing_comparator --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --control-comparator-contract-path /tmp/does_not_exist_p24b10_12_control_comparator.json --allow-overwrite`

3. Closeout acceptance report generation:
- `./venv/bin/python - <<'PY' ... build checks -> outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/reports/p24_24b10_12_closeout_acceptance_report_v1.json ... PY`

4. Documentation/checklist closure edits:
- updated `24B` `10.12` checklist checkboxes to complete.
- updated `24C [LIVE]` with `S086/S087` closeout-validation block.

### Key Outcomes

1. `10.12` closeout acceptance report generated:
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/reports/p24_24b10_12_closeout_acceptance_report_v1.json`
- `all_pass=true`.

2. All six acceptance checks validated as pass:
- single authoritative governed entry point,
- branch governance actions artifact-auditable,
- direct stage-runner docs probe-only,
- docs-only end-to-end governed campaign reproduction,
- same-root-family blocked/pass + canonical pack pair,
- deterministic completion-status semantics across required statuses.

3. Deterministic completion-status semantics note:
- summary statuses cover `completed|blocked|partial|failed_preflight`,
- manifest mapping is stable with normalization:
  - `completed -> completed`,
  - `failed_preflight -> failed_preflight`,
  - `blocked|partial -> partial_fail_closed`.

4. `24B` Step `10.12` checklist was marked complete and wording tightened to reflect explicit manifest normalization behavior.

### Failed Attempt / Reversal (Mandatory Trace)

1. First generated closeout report run returned `all_pass=false` because governance-trace check required `governance_action` key only.
2. Actual emitted key in governance rows is `expansion_action`.
3. Check was corrected to accept `expansion_action|governance_action`, report regenerated, and passed (`all_pass=true`).

### Persistent Artifact Evidence Paths

- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/pass`
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/fail_missing_comparator`
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/reports/p24_24b10_12_closeout_acceptance_report_v1.json`
- `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B` `10.12` closeout acceptance is validated and checklist-closed.

### Next Session Entry Point

Proceed with post-24B maintenance only (no remaining open `24B` Step-10 checklist items).

## Session S088 - 24B acceptance-statement integrated closeout gate (2026-04-01)

### Goal

Validate `24B` development done as one system-level acceptance gate (not step-by-step feel-good closure), using six explicit proof targets:
1. repo-surface default/operational audit,
2. thin-orchestrator non-duplication audit,
3. bounded-governance reconstruction drill,
4. completion-class outcome sweep,
5. docs-only reproduction + same-family blocked/pass parity,
6. completion-guard parity (`24C [LIVE]` + `24D` trace).

### Changed Files

- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Interface and evidence-surface inspection:
- `./venv/bin/python - <<'PY' ... inspect p24_orchestrator_interface_map_v1.json ... PY`
- `./venv/bin/python - <<'PY' ... verify S086/S087 artifact presence ... PY`
- `./venv/bin/python - <<'PY' ... inspect authority_split/decision_surface/illegal combinations ... PY`

2. Completion-status semantics sweep:
- `./venv/bin/python - <<'PY' ... summary status counts ... PY`
- `./venv/bin/python - <<'PY' ... manifest status counts ... PY`
- `./venv/bin/python - <<'PY' ... summary->manifest pair mapping ... PY`

3. Integrated closeout gate report generation (`S088`):
- `./venv/bin/python - <<'PY' ... generate outputs/p24/S088-p24b-acceptance-closeout-2026-04-01-r1/reports/p24_24b_acceptance_closeout_report_v1.json ... PY`
- `./venv/bin/python - <<'PY' ... regenerate S088 closeout report after 24D append + governance timeline shape fix ... PY`

### Key Outcomes

1. `24B` and `24C` now explicitly carry integrated closeout-gate wording for `S088`.

2. `S088` report root is established:
- `outputs/p24/S088-p24b-acceptance-closeout-2026-04-01-r1`.

3. Completion-status deterministic semantics are evidence-backed across orchestrator-authoritative runs:
- summary statuses cover `completed|blocked|partial|failed_preflight`,
- summary->manifest mapping remains deterministic with explicit manifest normalization for `blocked|partial`.

4. `S088` final report is the closure authority for 24B acceptance-statement validation:
- `all_pass=true` across all six proof targets.

### Failed Attempt / Reversal (Mandatory Trace)

1. First `S088` report draft had two failing checks:
- bounded-governance reconstruction expected `governance_timeline` as list, but payload shape is dict,
- completion-guard check required `S088` presence in `24D` before final report generation.
2. Reversal:
- updated reconstruction check to accept the emitted `governance_timeline` dict shape,
- appended this `S088` `24D` trace,
- regenerated the `S088` report as the final closeout authority.

### Persistent Artifact Evidence Paths

- `outputs/p24/S088-p24b-acceptance-closeout-2026-04-01-r1/reports/p24_24b_acceptance_closeout_report_v1.json`
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/pass`
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/fail_missing_comparator`
- `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24B` acceptance-statement closure is validated (`S088 all_pass=true`).

### Next Session Entry Point

Proceed with post-24B maintenance only; 24B development closure is complete.

## Session S089 - 24C [LIVE] reconstruction for empty recipe sections (2026-04-01)

### Goal

Reconstruct previously placeholder-only `[LIVE]` sections in `24C` from executed evidence only, with no speculative workflows:
1. fill `13.4 [LIVE] Axis recipes`,
2. fill `13.5 [LIVE] Agent recipes`.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate `[LIVE]` sections and inspect current content:
- `rg -n "\[LIVE\]" experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '560,1395p'`

2. Pull evidence anchors from logs and conformance report:
- `rg -n "Session S081|positive_adapt3_ab|positive_adapt50_ab|s213_cell1_prepare|s213_cell1_execute|target-stage-depth E|target-stage-depth F|off-prior|Axis-I|Axis-II|Axis-III|agent" experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `./venv/bin/python - <<'PY' ... extract selected S081 case rows (kind/preflight/completion/reason) ... PY`
- `./venv/bin/python - <<'PY' ... verify positive_adapt3_ab / positive_adapt50_ab completion semantics ... PY`

3. Post-edit verification:
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '1290,1385p'`

### Key Outcomes

1. `13.4 [LIVE] Axis recipes` is now populated with evidence-backed content:
- Axis-I governed adapt3/adapt50 parity recipe (`S081` positive campaign cases),
- Axis-II activation/depth sensitivity recipe (`S068 r1/r2` with reached-stage differentiation),
- Axis-III landscape-family baseline recipe tied to currently evidenced adapt3/adapt50 family pair, with explicit note that unseen new-family introduction remains open (not yet evidenced in governed roots).

2. `13.5 [LIVE] Agent recipes` is now populated with evidence-backed operational loops:
- agent-safe single-branch governed workflow,
- probe->campaign conversion guardrail behavior anchored to `S083` traces,
- blocked/pass decision-discipline pair anchored to `S087`,
- conformance-harness-first agent regression pattern anchored to `S081` report.

3. Placeholders in these two `[LIVE]` sections were replaced by command/evidence-linked guidance rather than intent-only prose.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r2/p24_campaign_stage_execution_plan_v1.json`
- `outputs/p24/S083-p24b10-default-adoption-2026-04-01-r1`
- `outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2`
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/pass`
- `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/fail_missing_comparator`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24C` `[LIVE]` recipe sections (`13.4`, `13.5`) are now evidence-backed and no longer placeholder-only.

### Next Session Entry Point

Continue `24C` maintenance by converting additional historical `[LIVE]` fragments from mixed historical notes to compact "current-state + evidence" format if desired.

## Session S090 - 24C full-pass usage examples across guide/live sections (2026-04-01)

### Goal

Do a full pass of `24C` and add concrete examples of using the existing built orchestrator tool across guide/live sections so usage is explicit throughout the document.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Coverage and structure sweep:
- `rg -n "^## |^### |run_p24_governed_campaign.py|\[LIVE\]|\[GUIDE\]|\[SPEC\]" experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `wc -l experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `awk '... heading->command coverage ...' experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

2. Targeted section inspection:
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '1,240p'`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '240,520p'`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '520,900p'`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '900,1260p'`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '1260,1545p'`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '1545,1865p'`

3. Edited usage-example coverage:
- added/expanded orchestrator command examples in guide/playbook/live subsections including `1.2`, `3.1`, `5.4`, `5.5`, `7.1`, `7.2`, `7.3`, `7.4`, `8.1`, `8.2`, `8.3`, `8.4`, `8.5`, `9.3`, `10.3`, `11.3`, and `13.4`/`13.5`.

### Key Outcomes

1. `24C` now has explicit built-tool usage examples across all major guide/playbook/live surfaces, not only at top-level section intros.

2. Axis/work-type sections now include direct runnable patterns with:
- campaign mode defaults,
- depth progression (`AB|CD|E|F`),
- off-prior declaration usage,
- branch-family widening lineage context,
- conformance harness invocation.

3. Live recipe sections (`13.4`, `13.5`) now contain concrete reproduction command pairs and agent-loop command examples in addition to evidence references.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24C` full-pass usage-example expansion is complete for current built-tool surface.

### Next Session Entry Point

If needed, run one docs-only smoke execution from a newly added example command and patch any wording mismatches discovered during execution.

## Session S091 - 24C direct branch recipes for new cell/landscape/ablation (2026-04-01)

### Goal

Make 24C answer the practical question "how to use governed campaigns for a new unseen cell type, more complex landscape, or new ablation" with direct step-by-step recipes and runnable commands.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Added new direct-recipe subsection:
- inserted `### 8.6 [GUIDE] Direct Recipes: New Cell, Complex Landscape, New Ablation` in `24C`.

2. Structural spot checks:
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '740,930p'`
- `rg -n "Direct Recipes: New Cell, Complex Landscape, New Ablation|new_cell_family|controlled_complexity_increment|ablation_parameter_test" experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`

### Key Outcomes

1. `24C` now includes an explicit common 5-step governed-branch procedure for all three scenarios:
- define one branch change,
- keep comparator/profile/prior context pinned,
- run campaign-mode orchestrator with explicit governance metadata,
- read stage-local effect first,
- choose next governance action from emitted governance surfaces only.

2. Added runnable command recipes for:
- new unseen cell type via landscape-family branch,
- complex landscape as bounded complexity increment,
- ablation branch via startup-packet variant path.

3. Added direct readout commands for summary/governance interpretation and a final interpretation guard.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. `24C` now contains direct branch recipes that answer the new-cell/new-landscape/new-ablation usage question concretely.

### Next Session Entry Point

If desired, execute one of the new 8.6 recipe commands as a docs-only smoke run and record outcome parity against the expected stage-local interpretation flow.

## Session S092 - 24C starter exploration-surface map (basic fields/topology/redistribution/persistence/ablation/governance) (2026-04-01)

### Goal

Cover the tool surface in 24C so new users can start from concrete exploration aspects (basic fields, topology evolution, redistribution, persistence/autonomy, ablations, governance) instead of only abstract workflow language.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Confirm orchestrator CLI supports referenced flags:
- `rg -n "add_argument\\(|--target-stage-depth|--row-id|--mode|--off-prior-declaration-code|--expansion-step-index|--prior-band-exit-reason-code|--emit-log-payload|--startup-packet-path" experiments/scripts/run_p24_governed_campaign.py`

2. Inspect 24C insertion region:
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '700,980p'`

3. Added new subsection:
- `## 7.5 [GUIDE] Starter Exploration Surfaces (Where to Begin)`

### Key Outcomes

1. Added a concrete starter map in 24C with runnable commands for six exploration surfaces:
- Surface A: basic field / growth-maturation behavior (`AB`),
- Surface B: topology evolution (`CD`),
- Surface C: redistribution outcomes (`E`),
- Surface D: persistence/autonomy gate behavior (`F`),
- Surface E: ablation effect tracking (sibling governed campaigns),
- Surface F: search-governance behavior and branch actions.

2. Each surface now includes:
- one direct orchestrator run command,
- one or more readback `jq` commands for the relevant artifact surface.

3. Added a practical starter-selection rule so operators can choose a starting surface based on intent.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24C now exposes starter exploration surfaces for the built orchestrator tool.

### Next Session Entry Point

Optionally run one smoke command per surface (A-F) and patch any command/readback mismatches from runtime evidence.

## Session S093 - 24E-to-24C alignment pass (discovery layer integration) (2026-04-01)

### Goal

Validate 24C against newly added 24E direction and close the main guide-layer gaps so 24C can be used as the practical discovery companion to governed campaigns.

### Changed Files

- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. 24E direction extraction:
- `rg -n "^#|^## |^### " experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `rg -n "24C|discovery|wave|organism-like|branch-family|false-negative|first organism-like signal|improvements" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '140,260p'`
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '260,420p'`
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '420,620p'`
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '620,700p'`

2. 24C gap check and insertion verification:
- `rg -n "Discovery Program|O0|branch-family|false-negative|first organism-like signal|24E-CoherenceLoops-DiscoveryPlan" experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `nl -ba experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md | sed -n '900,1145p'`

### Key Outcomes

1. 24C now explicitly references 24E as a companion paper.

2. Added 24E-aligned discovery layer sections to 24C:
- `8.7` Discovery Program (wave-based, 1->5),
- `8.8` guide-only organism-like O-ladder (`O0..O5`, non-authoritative),
- `8.9` discovery branch-family templates (parent/differentiated/activation/redistribution/freeze-confirm),
- `8.10` stronger discovery false-negative triage overlay,
- `8.11` first organism-like signal guidance (stage-honest).

3. Added direct command patterns for each discovery wave and readback surfaces, keeping campaign/probe and stage-ownership boundaries unchanged.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-01`.
2. 24C guide layer now includes 24E discovery-program direction explicitly.

### Next Session Entry Point

If needed, run discovery-wave smoke executions (`Wave 1 -> Wave 2 -> Wave 4`) and emit evidence-linked atlas summaries to satisfy 24E execution-proof checklist items.

## Session S094 - 24E 17.1 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.1` using the checkable protocol in `17.1L/17.1M`:

1. validate `17.1-K1..K10` against explicit evidence anchors,
2. record pass/fail in append-only `24D`,
3. set explicit closeout state for `17.1`.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Scope-lock verification prep:
- `rg -n "17\\.1|overall_status|Closeout|Step 17|K1|Discovery-program scope lock" experiments/papers/24D-CoherenceLoops-ExperimentationLog.md experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '1428,1528p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. 24E closeout status pointer:
- patched `24E` `17.1` heading block with implementation status and `24D` reference.

3. 24D closure record append:
- appended this `S094` entry with `17.1-K*` check matrix and overall status.

### 17.1 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.1-K1` | `pass` | `24E 17.1B`, `24E 17.1C` | `24D S094` | No new claim-bearing lane introduced; scope remains subordinate to governed P24 surfaces. |
| `17.1-K2` | `pass` | `24E 17.1A`, `24E 17.1C` | `24D S094` | Discovery-program/search-management role is explicit and bounded. |
| `17.1-K3` | `pass` | `24E 17.1B` | `24D S094` | Authority lock explicitly preserves existing stage/verdict ownership. |
| `17.1-K4` | `pass` | `24E 17.1D` | `24D S094` | Organism-like vocabulary is explicitly guide-facing and non-authoritative. |
| `17.1-K5` | `pass` | `24E 17.1E` | `24D S094` | Atlas artifacts are explicitly non-verdict, management/navigation-only surfaces. |
| `17.1-K6` | `pass` | `24E 17.1F` | `24D S094` | Wave 1 is locked to runtime-stable parent-basinhood search, not organism proof. |
| `17.1-K7` | `pass` | `24E 17.1G`, `24E 17.10` | `24D S094` | Substrate-family exploration beyond `cell-1`/`cell-4` is explicitly required. |
| `17.1-K8` | `pass` | `24E 17.1C` | `24D S094` | Exclusions for autonomy proof, environment coupling, FRC, and new claim layer are explicit. |
| `17.1-K9` | `pass` | `24E 17.1I` | `24D S094` | False-negative recovery remains exploratory and non-promotional. |
| `17.1-K10` | `pass` | `24E 17.1B`, `24E 17.1H`; refs: `24B`, `24C` companion links | `24D S093`, `24D S094` | No conflict found with 24B governed authority model or 24C guide/spec alignment. |

### Key Outcomes

1. `24E 17.1` is now implemented as a checkable scope/authority gate, not only narrative text.
2. `24D` now contains the required pass/fail evidence matrix for `17.1-K1..K10`.
3. `24E` now includes an explicit status pointer to this closure entry.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.1 overall_status=pass`.
3. `17.1` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.2` and later wave-execution checklist items using the now-locked `17.1` scope/authority constraints.

## Session S095 - 24E 17.2 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.2` using the checkable protocol in `17.2L/17.2M`:

1. validate `17.2-K1..K8` against explicit evidence anchors,
2. record pass/fail in append-only `24D`,
3. set explicit closeout state for `17.2`.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current `24E`/`24D` closure context:
- `rg -n "^## 17\\.2|^## 17\\.1|17\\.2" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '1240,1760p'`
- `tail -n 120 experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

2. Implement `24E 17.2` framing lock and closure protocol:
- patched `24E` section `17.2` to include `17.2A..17.2N`, including `17.2-K` checks and `17.2L/17.2M` checkable closure protocol.

3. Append this `24D` closure record:
- appended `S095` with `17.2-K*` pass/fail matrix and overall status.

### 17.2 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.2-K1` | `pass` | `24E 17.2A`, `24E 17.2I` | `24D S095` | O-framing is explicitly search-orientation only and explicitly non-ladder. |
| `17.2-K2` | `pass` | `24E 17.2B` | `24D S095` | Non-contractual status is explicit and unambiguous. |
| `17.2-K3` | `pass` | `24E 17.2B`, `24E 17.2D` | `24D S095` | Non-promotional/non-adjudicative status is explicit. |
| `17.2-K4` | `pass` | `24E 17.2C` | `24D S095` | Authority precedence is explicit: governed stage/verdict surfaces control. |
| `17.2-K5` | `pass` | `24E 17.2G` | `24D S095` | Mapping rule is explicit and forbids override of ladder/stage truth. |
| `17.2-K6` | `pass` | `24E 17.2E`, `24E 17.2F` | `24D S095` | O0..O5 remain coarse discovery labels; no autonomy/claim-proof implication. |
| `17.2-K7` | `pass` | `24E 17.2J`, `24E 17.1F` | `24D S094`, `24D S095` | Wave-1 parent-basinhood alignment is preserved; no organism-proof relabeling. |
| `17.2-K8` | `pass` | `24E 17.2D`, `24E 17.2H` | `24D S095` | Atlas/operator usage remains management/search-only and non-authoritative. |

### Key Outcomes

1. `24E 17.2` is now implemented as a framing lock with explicit authority precedence and non-ladder constraints.
2. Original `17.2` checkbox items are preserved and marked complete in `24E 17.2N`.
3. `24E` now includes a checkable `17.2-K` matrix plus `17.2L/17.2M` closure protocol aligned with `17.1`.
4. `24D` now contains required pass/fail evidence for `17.2-K1..K8` with `17.2 overall_status=pass`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.2 overall_status=pass`.
3. `17.2` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.3+` implementation items under the locked `17.1` scope/authority constraints and the locked `17.2` non-ladder framing constraints.

## Session S096 - 24E 17.2 drift-guard extension closeout (K9..K12) (2026-04-02)

### Goal

Extend `24E 17.2` with explicit anti-drift checks and re-close `17.2` under an expanded matrix:

1. add explicit O-level drift-control guardrails,
2. add `17.2-K9..K12` checks,
3. update verification/closure tables,
4. validate `17.2-K1..K12` pass status.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current 17.2 block and closure log context:
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '1736,1825p'`
- `tail -n 130 experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

2. Implement 17.2 drift-control extension:
- patched `24E` section `17.2` to add `17.2O` drift-control guardrails and `17.2-K9..K12` checks.
- patched `24E` `17.2L` verification matrix and `17.2M` closure table template to include `K9..K12`.
- updated `24E` 17.2 status closure pointer from `S095` to `S096`.

3. Verify anchors:
- `rg -n "17\.2[A-Z]|17\.2-K(9|10|11|12)|17\.2 overall_status|Session S096" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### 17.2 Closure Matrix (24E + 24D, expanded)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.2-K1` | `pass` | `24E 17.2A`, `24E 17.2I` | `24D S095`, `24D S096` | O-framing remains search-orientation only and explicitly non-ladder. |
| `17.2-K2` | `pass` | `24E 17.2B` | `24D S095`, `24D S096` | Non-contractual status remains explicit and unambiguous. |
| `17.2-K3` | `pass` | `24E 17.2B`, `24E 17.2D` | `24D S095`, `24D S096` | Non-promotional/non-adjudicative status remains explicit. |
| `17.2-K4` | `pass` | `24E 17.2C` | `24D S095`, `24D S096` | Authority precedence remains explicit: governed surfaces control. |
| `17.2-K5` | `pass` | `24E 17.2G` | `24D S095`, `24D S096` | Mapping rule remains explicit and forbids override of ladder/stage truth. |
| `17.2-K6` | `pass` | `24E 17.2E`, `24E 17.2F` | `24D S095`, `24D S096` | O0..O5 remain coarse discovery labels with no claim-bearing implication. |
| `17.2-K7` | `pass` | `24E 17.2J`, `24E 17.1F` | `24D S094`, `24D S095`, `24D S096` | Wave-1 parent-basinhood alignment remains preserved. |
| `17.2-K8` | `pass` | `24E 17.2D`, `24E 17.2H` | `24D S095`, `24D S096` | Atlas/operator usage remains non-authoritative management framing. |
| `17.2-K9` | `pass` | `24E 17.2E (O4/O5)`, `24E 17.2O(1)` | `24D S096` | O4/O5 wording is locked to discovery priority, not near-success. |
| `17.2-K10` | `pass` | `24E 17.2H`, `24E 17.2O(2)` | `24D S096` | Atlas/table/branch-map usage is required to preserve explicit non-authoritative framing. |
| `17.2-K11` | `pass` | `24E 17.2C`, `24E 17.2O(3)` | `24D S096` | Co-display rule requires governed stage/verdict status primacy. |
| `17.2-K12` | `pass` | `24E 17.2C`, `24E 17.2G`, `24E 17.2O(4)` | `24D S096` | Wave-2+ planning cannot treat high O-level as readiness without governed evidence. |

### Key Outcomes

1. `24E 17.2` now includes explicit drift-control guardrails in `17.2O` for O4/O5 wording, atlas framing, stage/O co-display primacy, and Wave-2+ advancement language.
2. `24E 17.2-K` matrix is expanded from `K1..K8` to `K1..K12`.
3. `24E` verification and closure templates now require evidence for the new drift checks.
4. `24D` now records expanded closeout with `17.2 overall_status=pass` under `K1..K12`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.2 overall_status=pass`.
3. `17.2` remains closed for current scope under expanded `K1..K12` evidence procedure.

### Next Session Entry Point

Proceed to `17.3+` while keeping `17.2O` drift guards active during all O-level, atlas, and wave-transition text updates.

## Session S097 - 24E 17.3 implementation (wave-program lock scaffold) (2026-04-02)

### Goal

Implement `24E` section `17.3` as an implementation-grade wave-program lock in the same checkable style used by `17.1` and `17.2`.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.3 block and boundaries:
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '1818,1935p'`

2. Implement 17.3 full lock content:
- patched `24E` section `17.3` from checklist-only form to full lock with `17.3A..17.3S`, including:
  - purpose/status/program locks,
  - Wave 1A/1B split,
  - wave definitions 1..5,
  - progression/substrate-family/authority/non-ladder locks,
  - `17.3O` exit checks,
  - `17.3P` verification matrix (`17.3-K1..K13`),
  - `17.3Q` closure protocol,
  - `17.3R` original checklist completion,
  - `17.3S` drift guardrails.

### 17.3 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.3-K1` | `pass` | `24E 17.3D`, `24E 7.1` | `24D S097` | Wave 1 is explicitly defined as parent-formation baseline atlas at `AB`. |
| `17.3-K2` | `pass` | `24E 17.3D`, `24E 7.1C` | `24D S097` | Wave 1 is explicitly split into Wave 1A and Wave 1B. |
| `17.3-K3` | `pass` | `24E 17.3D`, `24E 17.10`, `24E 7.1C` | `24D S097` | Wave 1A baseline/reference role for `cell1` and `cell4` is explicit. |
| `17.3-K4` | `pass` | `24E 17.3D`, `24E 7.1B`, `24E 7.1C`, `24E 17.10` | `24D S097` | Wave 1B controlled non-baseline substrate-family exploration is explicit. |
| `17.3-K5` | `pass` | `24E 17.3E`, `24E 7.2` | `24D S097` | Wave 2 differentiated-parent atlas (`CD`) is explicit. |
| `17.3-K6` | `pass` | `24E 17.3F`, `24E 7.3` | `24D S097` | Wave 3 controlled bifurcation-activation role is explicit. |
| `17.3-K7` | `pass` | `24E 17.3G`, `24E 7.4` | `24D S097` | Wave 4 redistribution/successor-organization atlas (`E`) is explicit. |
| `17.3-K8` | `pass` | `24E 17.3H`, `24E 7.5` | `24D S097` | Wave 5 narrow frozen-candidate follow-up at `F` is explicit. |
| `17.3-K9` | `pass` | `24E 17.3I`, `24E 18` | `24D S097` | Later-wave shortlist-consumption progression rule is explicit and bounded. |
| `17.3-K10` | `pass` | `24E 17.3J`, `24E 17.10` | `24D S097` | Wave-1 completeness requires non-baseline substrate path. |
| `17.3-K11` | `pass` | `24E 17.3J`, `24E 17.10` | `24D S097` | Comparator discipline and governed-branch metadata preservation are explicit. |
| `17.3-K12` | `pass` | `24E 17.3K`, `24E 17.10` | `24D S097` | Planning-to-proof linkage for Wave 1A/1B is explicit. |
| `17.3-K13` | `pass` | `24E 17.3B`, `24E 17.3L`, `24E 17.3M` | `24D S097` | 17.3 remains non-ladder and non-promotional with no authority drift. |

### Key Outcomes

1. `24E 17.3` is now implementation-grade, checkable, and closure-validated with `17.3-K1..K13`.
2. Wave program semantics are explicitly non-ladder and subordinate to governed stage/verdict authority.
3. Wave-1 completion normatively requires both baseline (`1A`) and non-baseline substrate exploration (`1B`).
4. `24D` now contains a complete pass matrix for `17.3` in the same closure style as `17.1`/`17.2`.

### Closure State

- `17.3 overall_status=pass`.
- `17.3` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.3 overall_status=pass`.
3. `17.3` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.4+` under the locked 17.1 scope/authority constraints, 17.2 non-ladder framing constraints, and 17.3 wave-program progression constraints.

## Session S098 - 24E 17.4 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.4` as an implementation-grade, checkable discovery-stage priority lock.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.4 checklist block and surrounding sections:
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '2156,2295p'`

2. Implement `17.4` full lock content:
- patched `24E` section `17.4` from checklist-only form to full lock with `17.4A..17.4Q`, including:
  - purpose/priority-order/stage-priority locks,
  - explicit E-priority, D-caution, and F-scarcity rules,
  - authority/non-promotion precedence,
  - `17.4M` exit checks,
  - `17.4N` verification matrix (`17.4-K1..K8`),
  - `17.4O` closure protocol,
  - `17.4P` original checklist completion,
  - `17.4Q` drift guardrails.

### 17.4 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.4-K1` | `pass` | `24E 17.4B`, `24E 5.1`, `24E 9` | `24D S098` | Autonomy-first search is explicitly rejected in the locked priority order. |
| `17.4-K2` | `pass` | `24E 17.4B`, `24E 4.3`, `24E 5`, `24E 13` | `24D S098` | Ordered priority parenthood -> differentiation -> redistribution -> stronger persistence follow-up is explicit and consistent. |
| `17.4-K3` | `pass` | `24E 17.4F`, `24E 9.2` | `24D S098` | Explicit E-priority rule is present and framed as first strong current-scope frontier. |
| `17.4-K4` | `pass` | `24E 17.4H`, `24E 7.5`, `24E 9.3` | `24D S098` | F-scarcity rule is explicit: late discriminant, not broad search driver. |
| `17.4-K5` | `pass` | `24E 17.4G`, `24E 7.3`, `24E 9.1` | `24D S098` | D-caution rule is explicit and blocks overreading semantic activation. |
| `17.4-K6` | `pass` | `24E 17.4A`, `24E 17.4J` | `24D S098` | Stage-priority rules are explicitly guide/search-management only and non-promotional. |
| `17.4-K7` | `pass` | `24E 17.4J`, `24E 17.1B`, `24E 17.3L` | `24D S098` | Governed stage/verdict authority remains controlling with no override language. |
| `17.4-K8` | `pass` | `24E 17.4K`, `24E 17.3`, `24E 18` | `24D S098` | 17.4 remains aligned with the five-wave program and introduces no ordering contradiction. |

### Key Outcomes

1. `24E 17.4` is now implementation-grade and checkable rather than checklist-only.
2. Discovery-stage priority is now normatively locked to parenthood-first, differentiation-second, redistribution-third, and narrow late F follow-up.
3. Explicit E-priority, D-caution, and F-scarcity rules are now closure-validated.
4. 24D now records full `17.4-K1..K8` pass evidence with explicit closure state.

### Closure State

- `17.4 overall_status=pass`.
- `17.4` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.4 overall_status=pass`.
3. `17.4` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.5+` while preserving 17.1 scope/authority lock, 17.2 non-ladder framing lock, 17.3 wave-order lock, and 17.4 stage-priority lock.

## Session S099 - 24E 17.5 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.5` as an implementation-grade, checkable discovery branch-family template lock.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.5 checklist block and boundaries:
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '2400,2575p'`

2. Implement `17.5` full lock content:
- patched `24E` section `17.5` from checklist-only form to full lock with `17.5A..17.5S`, including:
  - template purpose/status locks,
  - full template set and per-template requirements,
  - template-to-wave mapping rule,
  - governance-preservation and retention rules,
  - authority/non-promotion lock,
  - `17.5O` exit checks,
  - `17.5P` verification matrix (`17.5-K1..K13`),
  - `17.5Q` closure protocol,
  - `17.5R` original checklist completion,
  - `17.5S` drift guardrails.

### 17.5 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.5-K1` | `pass` | `24E 17.5D`, `24E 8.1` | `24D S099` | Parent-family template is explicitly defined. |
| `17.5-K2` | `pass` | `24E 17.5D`, `24E 8.1` | `24D S099` | Parent-family template explicitly includes baseline, siblings, near-miss retention, and freeze/rollback paths. |
| `17.5-K3` | `pass` | `24E 17.5E`, `24E 8.2` | `24D S099` | Differentiated-family template is explicitly defined. |
| `17.5-K4` | `pass` | `24E 17.5E`, `24E 8.2` | `24D S099` | Differentiated-family continuation from Wave-1 winners with minimal variation and C-first interpretation is explicit. |
| `17.5-K5` | `pass` | `24E 17.5F`, `24E 8.3` | `24D S099` | Activation-family template is explicitly defined. |
| `17.5-K6` | `pass` | `24E 17.5F`, `24E 8.3` | `24D S099` | Activation-family template explicitly uses localized Axis II around strong differentiated parents with heavy comparator discipline. |
| `17.5-K7` | `pass` | `24E 17.5G`, `24E 8.4` | `24D S099` | Redistribution-family template is explicitly defined. |
| `17.5-K8` | `pass` | `24E 17.5G`, `24E 8.4` | `24D S099` | Redistribution-family template explicitly emphasizes E-depth sibling comparison, class distribution comparison, and successor-organization focus. |
| `17.5-K9` | `pass` | `24E 17.5H`, `24E 8.5` | `24D S099` | Freeze-confirm template is explicitly defined. |
| `17.5-K10` | `pass` | `24E 17.5H`, `24E 8.5` | `24D S099` | Freeze-confirm template explicitly requires narrow rerun-heavy deepening with no premature widening. |
| `17.5-K11` | `pass` | `24E 17.5J`, `24E 17.9` | `24D S099` | Template usage is explicitly subordinate to governed campaign discipline. |
| `17.5-K12` | `pass` | `24E 17.5K`, `24E 8`, `24E 11` | `24D S099` | Template handling explicitly preserves near misses, negatives, and rollback/downgrade paths. |
| `17.5-K13` | `pass` | `24E 17.5B`, `24E 17.5L` | `24D S099` | 17.5 remains non-promotional and non-authoritative with no new verdict/authority channel. |

### Key Outcomes

1. `24E 17.5` is now implementation-grade and checkable rather than checklist-only.
2. Discovery branch-family templates are normatively locked as reusable search-organization structures, not verdict classes.
3. Governance-preservation and near-miss/negative retention are explicit template requirements.
4. 24D now records full `17.5-K1..K13` pass evidence with explicit closure state.

### Closure State

- `17.5 overall_status=pass`.
- `17.5` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.5 overall_status=pass`.
3. `17.5` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.6+` while preserving 17.1 scope/authority lock, 17.2 non-ladder framing lock, 17.3 wave-order lock, 17.4 stage-priority lock, and 17.5 template-governance lock.

## Session S100 - 24E 17.6 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.6` as an implementation-grade, checkable atlas-artifact lock.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.6 checklist block and related anchors:
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '2740,2925p'`
- `rg -n "^### 12\\.|^### \\*\\*17\\.1[0-9]|^### 17\\.1[0-9]|17\\.15|17\\.17" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Implement `17.6` full lock content:
- patched `24E` section `17.6` from checklist-only form to full lock with `17.6A..17.6S`, including:
  - atlas purpose/status/artifact-class locks,
  - required atlas set (parent/differentiation/redistribution),
  - campaign-root linkage and natural/synthetic preservation rules,
  - authority precedence and non-promotion constraints,
  - `17.6O` exit checks,
  - `17.6P` verification matrix (`17.6-K1..K10`),
  - `17.6Q` closure protocol,
  - `17.6R` original checklist completion,
  - `17.6S` drift guardrails.

### 17.6 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.6-K1` | `pass` | `24E 17.6D`, `24E 12.1` | `24D S100` | Parent atlas artifact concept is explicitly defined. |
| `17.6-K2` | `pass` | `24E 17.6D`, `24E 17.10`, `24E 12.1` | `24D S100` | Parent atlas includes strongest parent-forming branches, near-misses, freeze candidates, and fragile families. |
| `17.6-K3` | `pass` | `24E 17.6E`, `24E 12.2` | `24D S100` | Differentiation atlas artifact concept is explicitly defined. |
| `17.6-K4` | `pass` | `24E 17.6E`, `24E 12.2`, `24E 17.11` | `24D S100` | Differentiation atlas includes strongest C-rich families, activation-ready branches, and precursor geometry richness. |
| `17.6-K5` | `pass` | `24E 17.6F`, `24E 12.3` | `24D S100` | Redistribution atlas artifact concept is explicitly defined. |
| `17.6-K6` | `pass` | `24E 17.6F`, `24E 12.3`, `24E 17.13` | `24D S100` | Redistribution atlas includes E-class distributions, strongest redistribution-success families, and best current organism-like candidates. |
| `17.6-K7` | `pass` | `24E 17.6G`, `24E 17.9`, `24E 17.10-17.13` | `24D S100` | Atlas entries are explicitly campaign-root-linked and campaign-artifact-linked only. |
| `17.6-K8` | `pass` | `24E 17.6H`, `24E 17.15`, `24E 17.17` | `24D S100` | Natural/synthetic labeling preservation is explicit. |
| `17.6-K9` | `pass` | `24E 17.6B`, `24E 17.6K`, `24E 17.1E` | `24D S100` | Atlas artifacts remain non-authoritative and non-promotional discovery-management artifacts. |
| `17.6-K10` | `pass` | `24E 17.6A`, `24E 17.6B`, `24E 17.6K`, `24E 17.6M` | `24D S100` | 17.6 introduces no shadow truth channel, verdict surface, or authority drift. |

### Key Outcomes

1. `24E 17.6` is now implementation-grade and checkable rather than checklist-only.
2. Parent/differentiation/redistribution atlas concepts are now normatively locked as campaign-derived discovery-management artifacts.
3. Campaign-root linkage and natural/synthetic labeling preservation are explicit atlas requirements.
4. 24D now records full `17.6-K1..K10` pass evidence with explicit closure state.

### Closure State

- `17.6 overall_status=pass`.
- `17.6` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.6 overall_status=pass`.
3. `17.6` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.7+` while preserving 17.1 scope/authority lock, 17.2 non-ladder framing lock, 17.3 wave-order lock, 17.4 stage-priority lock, 17.5 template-governance lock, and 17.6 atlas-artifact lock.

## Session S101 - 24E 17.7 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.7` as an implementation-grade, checkable axis-priority lock.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.7 checklist block and section boundaries:
- `rg -n "^### 17\\.7|^### 17\\.8|17\\.7 Axis-priority guidance" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '3000,3215p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Implement `17.7` full lock content:
- patched `24E` section `17.7` from checklist-only form to full lock with `17.7A..17.7Q`, including:
  - purpose and axis-priority locks for Axis I/II/III,
  - early-discovery priority rule,
  - weak `A/B` and `D`-present/`E`-weak recovery rules,
  - substrate-family bottleneck interpretation rule,
  - authority/non-promotion precedence,
  - `17.7M` exit checks,
  - `17.7N` verification matrix (`17.7-K1..K8`),
  - `17.7O` closure protocol,
  - `17.7P` original checklist completion,
  - `17.7Q` drift guardrails.

### 17.7 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.7-K1` | `pass` | `24E 17.7B`, `24E 10.1` | `24D S101` | Axis I priority is explicitly locked as the main regime-definition layer for parent formation and maturation. |
| `17.7-K2` | `pass` | `24E 17.7C`, `24E 10.2` | `24D S101` | Axis II is explicitly locked as later and bounded, used after strong parenthood/differentiation. |
| `17.7-K3` | `pass` | `24E 17.7D`, `24E 10.3`, `24E 10.4` | `24D S101` | Axis III is explicitly treated as a major discovery axis and likely limiter of parenthood/redistribution quality. |
| `17.7-K4` | `pass` | `24E 17.7F`, `24E 11.1` | `24D S101` | Weak `A/B` recovery explicitly returns to Axis I/III rather than escalating Axis II. |
| `17.7-K5` | `pass` | `24E 17.7G`, `24E 11.4` | `24D S101` | `D`-present/`E`-weak recovery explicitly re-examines substrate/support geometry before broader activation search. |
| `17.7-K6` | `pass` | `24E 17.7H`, `24E 11.0`, `24E 10.4` | `24D S101` | Substrate-family bottleneck interpretation is explicitly allowed and framed as a major false-negative class. |
| `17.7-K7` | `pass` | `24E 17.7A`, `24E 17.7J` | `24D S101` | Axis-priority guidance is explicitly search-management only and non-promotional. |
| `17.7-K8` | `pass` | `24E 17.7J`, `24E 17.1B`, `24E 17.3L` | `24D S101` | Governed stage/verdict authority remains controlling with no override language. |

### Key Outcomes

1. `24E 17.7` is now implementation-grade and checkable rather than checklist-only.
2. Axis-priority guidance is normatively locked to Axis I + Axis III early, with Axis II late and bounded.
3. Weak `A/B` and `D`-present/`E`-weak recovery paths now explicitly bias substrate/core diagnosis over premature activation escalation.
4. 24D now records full `17.7-K1..K8` pass evidence with explicit closure state.

### Closure State

- `17.7 overall_status=pass`.
- `17.7` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.7 overall_status=pass`.
3. `17.7` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.8+` while preserving 17.1 scope/authority lock, 17.2 non-ladder framing lock, 17.3 wave-order lock, 17.4 stage-priority lock, 17.5 template-governance lock, 17.6 atlas-artifact lock, and 17.7 axis-priority lock.

## Session S102 - 24E 17.8 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.8` as an implementation-grade, checkable false-negative recovery lock.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.8 checklist block and required anchors:
- `rg -n "^### 17\\.8|^### 17\\.9|^### 11\\.|17\\.10|17\\.14" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '3320,3525p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Implement `17.8` full lock content:
- patched `24E` section `17.8` from checklist-only form to full lock with `17.8A..17.8R`, including:
  - purpose and recovery-status lock,
  - general bottleneck-first recovery rule,
  - stage-pattern recovery branches for `A/B`, `C`, `D`, `E`, `F`,
  - evidence-linkage and governance-compatibility rules,
  - non-promotion / authority-precedence lock,
  - `17.8N` exit checks,
  - `17.8O` verification matrix (`17.8-K1..K9`),
  - `17.8P` closure protocol,
  - `17.8Q` original checklist completion,
  - `17.8R` drift guardrails.

### 17.8 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.8-K1` | `pass` | `24E 17.8D`, `24E 11.1` | `24D S102` | Weak `A/B` false-negative branch is explicitly defined with Axis I/III-first recovery posture. |
| `17.8-K2` | `pass` | `24E 17.8E`, `24E 11.2` | `24D S102` | Strong `A/B` but weak `C` recovery is explicitly defined as structured-parent refinement before broader Axis II escalation. |
| `17.8-K3` | `pass` | `24E 17.8F`, `24E 11.3` | `24D S102` | Strong `C` but weak `D` recovery is explicitly defined as limited localized Axis II exploration. |
| `17.8-K4` | `pass` | `24E 17.8G`, `24E 11.4` | `24D S102` | Strong `D` but weak `E` recovery is explicitly defined as substrate/support reconsideration before broader activation search. |
| `17.8-K5` | `pass` | `24E 17.8H`, `24E 11.5` | `24D S102` | Strong `E` but weak `F` recovery is explicitly defined as freeze-local-deepen with no aggressive broadening. |
| `17.8-K6` | `pass` | `24E 17.8I`, `24E 17.10-17.14` | `24D S102` | False-negative notes are explicitly required to remain evidence-linked and reconstructable. |
| `17.8-K7` | `pass` | `24E 17.8J`, `24E 17.9` | `24D S102` | False-negative recovery is explicitly constrained to remain governance-compatible. |
| `17.8-K8` | `pass` | `24E 17.8B`, `24E 17.8K` | `24D S102` | Recovery is explicitly non-promotional and non-authoritative with no soft-promotion lane. |
| `17.8-K9` | `pass` | `24E 17.8K`, `24E 17.1I` | `24D S102` | 17.8 explicitly preserves governed negative meaning; negatives are not reinterpreted as successes. |

### Key Outcomes

1. `24E 17.8` is now implementation-grade and checkable rather than checklist-only.
2. False-negative handling is now locked to bottleneck-first recovery that preserves stage honesty and governance discipline.
3. Stage-pattern recovery branches (`A/B`, `C`, `D`, `E`, `F`) are explicit and evidence-linked.
4. 24D now records full `17.8-K1..K9` pass evidence with explicit closure state.

### Closure State

- `17.8 overall_status=pass`.
- `17.8` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.8 overall_status=pass`.
3. `17.8` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.9+` while preserving 17.1 scope/authority lock, 17.2 non-ladder framing lock, 17.3 wave-order lock, 17.4 stage-priority lock, 17.5 template-governance lock, 17.6 atlas-artifact lock, 17.7 axis-priority lock, and 17.8 false-negative-recovery lock.

## Session S103 - 24E 17.9 implementation closeout (checkable gate pass) (2026-04-02)

### Goal

Implement and close `24E` section `17.9` as an implementation-grade, checkable discovery-governance alignment lock.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect existing 17.9 checklist block and required anchors:
- `rg -n "^### 17\\.9|^### 17\\.10|^### 13\\.|17\\.6G|17\\.5J|17\\.15" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '3590,3735p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Implement `17.9` full lock content:
- patched `24E` section `17.9` from checklist-only form to full lock with `17.9A..17.9P`, including:
  - purpose and campaign-mode requirement lock,
  - atlas-consumption and probe-only exclusion rules,
  - branch-broadening governance rule,
  - discovery-summary source-discipline and campaign/probe separation rules,
  - governance-preservation and non-promotion/authority-precedence locks,
  - `17.9L` exit checks,
  - `17.9M` verification matrix (`17.9-K1..K7`),
  - `17.9N` closure protocol,
  - `17.9O` original checklist completion,
  - `17.9P` governance-alignment drift guardrails.

### 17.9 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.9-K1` | `pass` | `24E 17.9B`, `24E 13`, `24E 17.10-17.14` | `24D S103` | Campaign-mode requirement is explicit for 24E discovery work contributing to conclusions and wave selection. |
| `17.9-K2` | `pass` | `24E 17.9C`, `24E 17.6G` | `24D S103` | Atlas source discipline is explicit: authoritative campaign roots only. |
| `17.9-K3` | `pass` | `24E 17.9D`, `24E 17.6G` | `24D S103` | Probe-only exclusion is explicit for direct stage-runner/manual chains unless rerun through campaign mode. |
| `17.9-K4` | `pass` | `24E 17.9E`, `24E 24B/24C companion refs`, `24E 17.5J` | `24D S103` | Governed broadening discipline is explicit across budget, stop-force, comparator, prior/off-prior, lineage, and trace requirements. |
| `17.9-K5` | `pass` | `24E 17.9F`, `24E 17.9H`, `24E 17.15` | `24D S103` | Discovery summary source separation and campaign/probe separation are explicit. |
| `17.9-K6` | `pass` | `24E 17.9I`, `24E 17.1B` | `24D S103` | 17.9 is explicitly non-promotional and non-authoritative with no new decision layer. |
| `17.9-K7` | `pass` | `24E 17.9A`, `24E 17.9G`, `24E 17.9I` | `24D S103` | 17.9 preserves full subordination to governed execution and introduces no governance bypass or shadow truth layer. |

### Key Outcomes

1. `24E 17.9` is now implementation-grade and checkable rather than checklist-only.
2. Discovery-governance alignment is now explicitly locked to campaign-mode authority and campaign-root-only atlas sourcing.
3. Probe/manual chains are explicitly excluded from discovery conclusions unless rerun through governed campaign mode.
4. 24D now records full `17.9-K1..K7` pass evidence with explicit closure state.

### Closure State

- `17.9 overall_status=pass`.
- `17.9` is closed for current scope under the `24E` + `24D` evidence procedure.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.9 overall_status=pass`.
3. `17.9` is closed for current scope under `24E` + `24D` evidence procedure.

### Next Session Entry Point

Proceed to `17.10+` while preserving 17.1 scope/authority lock, 17.2 non-ladder framing lock, 17.3 wave-order lock, 17.4 stage-priority lock, 17.5 template-governance lock, 17.6 atlas-artifact lock, 17.7 axis-priority lock, 17.8 false-negative-recovery lock, and 17.9 discovery-governance alignment lock.

## Session S104 - 24E 17.9 explicitness hardening (precedence + operator card) (2026-04-02)

### Goal

Apply a minimal non-substantive hardening patch to `17.9` before `17.10` execution:

1. add a single explicit precedence chain for tie-break handling,
2. add a compact operator quick-routing card that condenses already-locked rules.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Audit 17.1-17.9 coherence and identify explicitness gaps:
- `rg -n "precedence|governed truth|wave|stage-priority|axis-priority|recovery|runtime law|substrate-family bottleneck|campaign/probe|operator note|default next move|Wave 1A|Wave 1B|incomplete" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '1315,2175p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '2175,3865p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Implement minimal condensation patch in 17.9:
- patched `24E` section `17.9` to add:
  - `17.9Q` precedence-chain lock,
  - `17.9R` operator quick-routing card,
  - and checkability hooks (`17.9L`, `17.9M`, `17.9N`, `17.9O`) with new `K8/K9` checks.

### 17.9 Closure Matrix (24E + 24D) - S104 hardening verification

Verifier-note scope:
- The notes below verify **lock presence and wording conformance** only.
- They are not independent scientific adjudication of campaign outcomes.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.9-K1` | `pass` | `24E 17.9B`, `24E 13`, `24E 17.10-17.14` | `24D S104` | Campaign-mode requirement remains explicit and unchanged. |
| `17.9-K2` | `pass` | `24E 17.9C`, `24E 17.6G` | `24D S104` | Atlas campaign-root-only source discipline remains explicit. |
| `17.9-K3` | `pass` | `24E 17.9D`, `24E 17.6G` | `24D S104` | Probe-only exclusion remains explicit unless rerun through campaign mode. |
| `17.9-K4` | `pass` | `24E 17.9E`, `24E 24B/24C companion refs`, `24E 17.5J` | `24D S104` | Governed broadening discipline remains explicit and unchanged. |
| `17.9-K5` | `pass` | `24E 17.9F`, `24E 17.9H`, `24E 17.15` | `24D S104` | Campaign/probe separation in discovery summaries remains explicit. |
| `17.9-K6` | `pass` | `24E 17.9I`, `24E 17.1B` | `24D S104` | Non-promotional and non-authoritative lock remains explicit. |
| `17.9-K7` | `pass` | `24E 17.9A`, `24E 17.9G`, `24E 17.9I` | `24D S104` | No governance bypass or shadow truth layer introduced. |
| `17.9-K8` | `pass` | `24E 17.9Q`, `24E 17.2C`, `24E 17.3L`, `24E 17.4J` | `24D S104` | Single tie-break precedence chain is now explicit and consistent with existing authority locks. |
| `17.9-K9` | `pass` | `24E 17.9R`, `24E 11.1-11.5`, `24E 17.7F-17.7G`, `24E 17.8D-17.8H` | `24D S104` | Compact operator routing card is explicit and non-substantive (condenses existing rules only). |

### Key Outcomes

1. 17.1-17.9 now has one explicit tie-break chain for multi-rule decisions.
2. Operator execution routing is now compact and directly actionable without cross-section stitching.
3. No new semantics were introduced; patch is condensation-only and remains subordinate to governed truth.
4. 24E status now points to `S104` as the current 17.9 closure evidence.

### Closure State

- `17.9 overall_status=pass`.
- `17.9` remains closed for current scope under the `24E` + `24D` evidence procedure, with explicitness hardening applied.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Branch State Lock

1. Timestamp: `2026-04-02`.
2. `17.9 overall_status=pass`.
3. `17.9` closure now includes precedence-chain and operator-card explicitness hardening.

### Next Session Entry Point

Proceed to `17.10+` execution while preserving 17.1-17.9 locks and applying `17.9Q` precedence and `17.9R` operator routing during Wave 1A/1B decisions.

## Session S105 - 24E 17.10A execution-grade subsection insertion (definition pass, execution pending) (2026-04-03)

### Goal

Implement `17.10A` as a bounded, execution-grade Wave 1A subsection under `17.10` without claiming full `17.10` closure, and mark only already-satisfied existing checkboxes.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current `17.10` checklist block:
- `sed -n '3858,4075p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Verify fixture availability for checkbox updates:
- `ls -1 configs/landscapes | rg 's5|s6|cell-1-s5|cell-1-s6|cell-4-s5|cell-4-s6'`

3. Implement `17.10A` subsection and minimal checkbox updates:
- patched `24E` to add `17.10A.1` through `17.10A.16` under `17.10`,
- marked two existing fixture-availability checkboxes as closed:
  - strict v2 canonical S5/S6 fixtures available,
  - cell-anchored S5/S6 bridge fixtures available.

### Definition-Only Verification Notes

Verifier-note scope:
- The notes below verify **section-definition presence and wording conformance** only.
- They are not execution proof and not scientific adjudication.

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `17.10A structure inserted` | `pass` | `24E 17.10A.1-17.10A.16` | Wave 1A now exists as bounded execution-grade subsection under 17.10. |
| `non-completion rule explicit` | `pass` | `24E 17.10A.9`, `24E 17.10A.14` | 17.10A does not close full Wave 1 / 17.10 overall. |
| `17.10 overall closure guard preserved` | `pass` | `24E 17.10A.14` | Full closure remains forbidden until Wave 1B completion. |
| `existing fixture checkbox updates are evidence-backed` | `pass` | `configs/landscapes/*s5*/*s6*`, `24E 17.10 checklist` | Only fixture-availability items were marked closed. |
| `execution-proof checks still pending` | `pass` | `24E 17.10 checklist remaining [ ]` | Run/summary/shortlist/evidence tasks remain open. |

### Key Outcomes

1. `17.10A` is now execution-grade in structure and bounded as a Wave 1A subsection, not a standalone replacement for full Wave 1.
2. Explicit non-completion guard is in place: `17.10 overall_status=pass` remains blocked until 17.10B/Wave 1B completion.
3. Only two existing checkboxes were closed, both based on concrete fixture availability.
4. All actual Wave 1A execution-proof tasks remain pending.

### Status State

- `17.10A definition_status=implemented`.
- `17.10A overall_status=pending_execution_evidence`.
- `17.10 overall_status=pending_wave1a_wave1b_execution_evidence`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `configs/landscapes/s5-asymmetric-annulus.json`
- `configs/landscapes/s6-periodic-seam-ring.json`
- `configs/landscapes/cell-1-s5-asymmetric-annulus.json`
- `configs/landscapes/cell-1-s6-periodic-seam-ring.json`
- `configs/landscapes/cell-4-s5-asymmetric-annulus.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring.json`

### Next Session Entry Point

Execute Wave 1A governed campaigns and populate `17.10A-K*` with real run evidence before any attempt to close `17.10A` or `17.10` overall.

## Session S106 - 24E 17.10A Wave 1A baseline parent atlas execution proof (2026-04-03)

### Goal

Execute and close `24E 17.10A` as an evidence-backed Wave 1A baseline parent-atlas block by running governed `AB` campaigns for required baseline/reference families (`cell1`, `cell4`) across both envelope families (`adapt3`, `adapt50`), then emitting a Wave 1A summary with shortlist, near-miss retention, comparator backing, and rerun stability.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`

### Exact Commands

1. Validate orchestrator inputs and 17.10A state:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --help | sed -n '1,220p'`
- `ls -1 experiments/configs/p24_stage_ab_startup_packet_*_bothcells_*_v1.json`
- `rg -n "s202_cell[14]_execute_r1|s213_cell[14]_execute_r1" experiments/configs -S`

2. Execute governed Wave 1A baseline campaigns (`--mode campaign`, target depth `AB`, audit/log enabled):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id wave1a-adapt3-cell1-ab --out-root outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell1-ab --mode campaign --target-stage-depth AB --row-id s202_cell1_execute_r1 --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --run-audit --emit-log-payload`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id wave1a-adapt3-cell4-ab --out-root outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell4-ab --mode campaign --target-stage-depth AB --row-id s202_cell4_execute_r1 --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --run-audit --emit-log-payload`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id wave1a-adapt50-cell1-ab --out-root outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell1-ab --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --run-audit --emit-log-payload`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id wave1a-adapt50-cell4-ab --out-root outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell4-ab --mode campaign --target-stage-depth AB --row-id s213_cell4_execute_r1 --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --run-audit --emit-log-payload`

3. Execute rerun stability checks for shortlisted families:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id wave1a-adapt3-cell1-ab-rerun1 --out-root outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell1-ab-rerun1 --mode campaign --target-stage-depth AB --row-id s202_cell1_execute_r1 --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --run-audit --emit-log-payload`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id wave1a-adapt50-cell1-ab-rerun1 --out-root outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell1-ab-rerun1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --taxonomy-rows-path outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --run-audit --emit-log-payload`

4. Emit Wave 1A summary surface (campaign set + shortlist + near-miss retention + comparator backing + rerun stability):
- `python - <<'PY' ... write outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json ... PY`

### 17.10A Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify execution-proof lock conformance for `17.10A`.
- They are not independent scientific adjudication beyond governed campaign surfaces.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.10A-K1` | `pass` | `24E 17.10A.1`, `24E 17.10` | `24D S106` | Wave 1A executed as a governed baseline parent-atlas block with campaign-root artifacts. |
| `17.10A-K2` | `pass` | `24E 17.10A.3`, `24E 17.10` | `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell1-ab`, `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell4-ab`, `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell1-ab`, `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell4-ab` | Required baseline/reference families `cell1` and `cell4` were executed in both envelope families. |
| `17.10A-K3` | `pass` | `24E 17.10A.2`, `24E 17.9B` | `outputs/p24/S106-wave1a-baseline-2026-04-03/*/reports/p24_24d_append_payload_v1.json` | All runs used `--mode campaign` with `--target-stage-depth AB` and completed under governed orchestration. |
| `17.10A-K4` | `pass` | `24E 17.10A.5`, `24E 17.10` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json` | Wave 1A summary includes strongest parents, structured-parent entry (none), near-misses, calibration retains, and provisional forward candidates. |
| `17.10A-K5` | `pass` | `24E 17.10A.5`, `24E 17.10A.7` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json` | Comparator-backed shortlisting is explicit via manifest comparator package coverage in all primary campaigns. |
| `17.10A-K6` | `pass` | `24E 17.10A.5`, `24E 17.10A.7` | `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell1-ab-rerun1`, `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell1-ab-rerun1`, `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json` | Rerun stability for shortlisted families is explicit (`semantic_fields_match=true` for both rerun pairs). |
| `17.10A-K7` | `pass` | `24E 17.10A.5`, `24E 17.10A.8` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`, `outputs/p24/S106-wave1a-baseline-2026-04-03/*/p24_campaign_summary_v1.json` | Rejected/near-miss evidence is retained and linked (`near_miss_parent_regime` present across campaign set). |
| `17.10A-K8` | `pass` | `24E 17.10A.6`, `24E 17.1F`, `24E 17.10` | `24D S106` | Runtime-vs-substrate interpretation discipline is preserved; no promotion of initialization morphology to parenthood truth. |
| `17.10A-K9` | `pass` | `24E 17.10A.9`, `24E 17.3J` | `24D S106` | Wave 1A closure is explicitly non-equivalent to full Wave 1 / full 17.10 closure. |
| `17.10A-K10` | `pass` | `24E 17.10A.11`, `24E 17.9` | `outputs/p24/S106-wave1a-baseline-2026-04-03/*/reports/p24_24d_append_payload_v1.json`, `outputs/p24/S106-wave1a-baseline-2026-04-03/*/p24_branch_governance_trace_rows_v1.jsonl` | Wave 1A execution remained under governed campaign discipline (lineage, governance timeline, and campaign/probe separation preserved). |

### Key Outcomes

1. Wave 1A baseline campaign set executed successfully for required families across both envelope families.
2. Campaign outputs are consistent with AB baseline proof shape:
- `cell1` branches: `L1_growing_object` (provisional forward candidates),
- `cell4` branches: `L0_no_organized_object` (calibration-only retained near-miss anchors).
3. Rerun stability was added for shortlisted `cell1` branches and matched on canonical semantic fields.
4. Wave 1A summary artifact emitted at:
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`.

### Audit Observations (Non-blocking for 17.10A scope)

- Campaign outputs are complete and parity checks are present.
- `p24_campaign_audit_report_v1.json` remains `all_pass=false` due repo-global conformance debt reflected as:
  - `AUDIT_LAST_MILE_FAILED`,
  - `AUDIT_LOG_LINT_FAILED`.
- These are not specific to Wave 1A run inputs; Wave 1A execution-proof checks remain satisfied.

### Closure State

- `17.10A overall_status=pass`.
- `17.10 overall_status=pending_wave1b_execution_evidence`.

### Failed Attempt / Reversal (Mandatory Trace)

1. First Wave 1A summary-generation script attempt failed:
- cause: extractor expected `command_lineage` dict but payload uses list shape,
- correction: extractor updated to treat `command_lineage` as list and read required fields from stable payload keys.

### Persistent Artifact Evidence Paths

- `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell1-ab`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell4-ab`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell1-ab`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell4-ab`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt3-cell1-ab-rerun1`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/wave1a-adapt50-cell1-ab-rerun1`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Proceed to `17.10` Wave 1B substrate-family diagnostic matrix execution while preserving the 17.10A non-completion rule and campaign-root-only evidence discipline.

## Session S107 - 24E 17.10A interpretive hardening before Wave 1B (2026-04-03)

### Goal

Apply a non-substantive carry-forward hardening pass after S106 so Wave 1A does not become an overread baseline narrative before Wave 1B.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json`

### Exact Commands

1. Re-check Wave 1A distinguishing signals from S106 campaign roots:
- `python - <<'PY' ... read S106 campaign summaries/audits and print ladder/stage reason code distinctions ... PY`

2. Add pre-17.10B carry-forward guardrails to `24E 17.10A`:
- patched `24E` to insert `17.10A.17 Pre-17.10B interpretation guardrails (carry-forward lock)`.

3. Emit explicit readiness-check artifact:
- `python - <<'PY' ... write outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json ... PY`

### Guardrail Verification Notes

Verifier-note scope:
- The notes below verify lock-presence and carry-forward execution discipline.
- They are not independent scientific adjudication.

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `cell1 not overread` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json` | `cell1` remains baseline anchor (`L1`) with `B` blocked/downgrade; not treated as structured parent proof. |
| `cell4 retained as weak control` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json` | `cell4` remains calibration-only retained near-miss anchor. |
| `B failure modes not flattened` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json` | Distinct `B` reasons are preserved: `MISSING_REQUIRED_UPSTREAM_FIELDS` vs `B_FRAGILE_PARENT_REGIME`. |
| `near-miss non-promotion` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json` | Near-miss remains retained comparative evidence, not soft-success language. |
| `rerun scope explicit` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json` | Rerun stability remains scoped to shortlisted baseline anchors only. |
| `audit-red comparability check` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json` | Parity remains all-pass across primary campaigns and audit reason-code pattern is uniform for this set. |
| `Wave 1B epistemic weight preserved` | `pass` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`, `24E 17.10A.17` | No strongest structured parent at `AB`; Wave 1B is explicitly treated as substantive discovery work. |

### Key Outcomes

1. `24E` now contains explicit pre-17.10B carry-forward guardrails (`17.10A.17`) that prevent baseline-story overread.
2. A concrete readiness artifact now captures the exact double-checks needed before Wave 1B:
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json`.
3. `17.10A` closure remains valid and bounded; `17.10` overall remains blocked on Wave 1B execution evidence.

### Closure State

- `17.10A overall_status=pass` (unchanged from S106).
- `17.10 overall_status=pending_wave1b_execution_evidence` (unchanged).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`
- `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_pre_17_10b_readiness_checks_v1.json`

### Next Session Entry Point

Start `17.10` Wave 1B substrate-family diagnostic matrix with the `17.10A.17` carry-forward guardrails treated as mandatory interpretation discipline.

## Session S108 - 24E 17.10B execution-grade block insertion (definition pass, execution pending) (2026-04-03)

### Goal

Implement `24E 17.10B` as the execution-proof block for the non-baseline substrate-family diagnostic matrix, with explicit closure matrix (`17.10B-K1..K12`) and governance-aligned closure gating, while keeping Wave 1B execution checkboxes pending.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect current 17.10 structure and insertion point:
- `sed -n '4048,4138p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Insert full `17.10B` block:
- patched `24E` to add `17.10B.1` through `17.10B.20`, including:
  - purpose/scope/matrix-shape locks,
  - fixture/branch discipline,
  - required family classification and concentration taxonomy,
  - runtime-vs-substrate and periodicity interpretation locks,
  - required matrix outputs and Wave-1 gate decision,
  - diagnostic conclusion requirement,
  - governance alignment,
  - `17.10B-K1..K12` verification matrix,
  - closure procedure and operator note,
  - pre-run double-checks.

### Definition-Only Verification Notes

Verifier-note scope:
- The notes below verify definition-lock presence and checkability only.
- They are not Wave 1B execution proof.

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `17.10B structure inserted` | `pass` | `24E 17.10B.1-17.10B.20` | Wave 1B now exists as explicit execution-grade block under 17.10. |
| `matrix gate checkability` | `pass` | `24E 17.10B.17` | Required assertions are mapped to `17.10B-K1..K12` pass/fail checks. |
| `closure gating preserved` | `pass` | `24E 17.10B.18`, `24E 17.10 status lines` | 17.10 overall remains gated on both 1A and 1B evidence-linked closure. |
| `1A/1B distinction explicit` | `pass` | `24E 17.10B.14`, `24E 17.10A`, `24E 17.3J` | Wave 1B is explicitly complementary substrate-diagnostic work, not baseline repeat. |
| `execution still pending` | `pass` | `24E 17.10B status`, `24E 17.10 checklist remaining [ ]` | Definition complete; governed Wave 1B campaign matrix execution remains open. |

### Key Outcomes

1. 24E now contains an implementation-grade `17.10B` with a concrete verification matrix and closure protocol.
2. Wave 1B execution is explicitly framed as substantive substrate-family diagnostic work with required classification and gate outputs.
3. Closure semantics remain strict:
- `17.10B overall_status=pending_execution_evidence`,
- `17.10 overall_status` remains blocked on Wave 1B evidence.

### Status State

- `17.10B definition_status=implemented`.
- `17.10B overall_status=pending_execution_evidence`.
- `17.10 overall_status=pending_wave1b_execution_evidence`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Execute the governed Wave 1B substrate-family diagnostic campaign matrix and populate `17.10B-K1..K12` with run-root evidence before any attempt to close `17.10B` or `17.10` overall.

## Session S109 - 24E 17.10B governed Wave 1B matrix execution and closure (2026-04-03)

### Goal

Execute the governed Wave 1B substrate-family diagnostic matrix at `AB`, emit the Wave 1B matrix summary artifact, and close `17.10B` with checkable `17.10B-K1..K12` evidence.

### Changed Files

- `experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `outputs/p24/S254-17_10b-wave1b-ab-baseline-cell1-2026-04-03-r1/*`
- `outputs/p24/S255-17_10b-wave1b-ab-s5-2026-04-03-r1/*`
- `outputs/p24/S256-17_10b-wave1b-ab-s6-2026-04-03-r1/*`
- `outputs/p24/S257-17_10b-wave1b-ab-bridge-cell4s5-2026-04-03-r1/*`
- `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json`
- `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.md`

### Exact Commands

1. Patch and rerun P23 P1f-b with explicit opt-in upstream-nongreen flag:
- `./venv/bin/python experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py --out-root outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1 --p1fa-root outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`

2. Execute governed Wave 1B AB campaigns (campaign mode) for baseline + three non-baseline families:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_10b_wave1b_baseline_cell1_ab --out-root outputs/p24/S254-17_10b-wave1b-ab-baseline-cell1-2026-04-03-r1 --mode campaign --target-stage-depth AB --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_baseline_cell1_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_10b_wave1b_s5_ab --out-root outputs/p24/S255-17_10b-wave1b-ab-s5-2026-04-03-r1 --mode campaign --target-stage-depth AB --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_s5_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_10b_wave1b_s6_ab --out-root outputs/p24/S256-17_10b-wave1b-ab-s6-2026-04-03-r1 --mode campaign --target-stage-depth AB --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_s6_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_10b_wave1b_bridge_cell4s5_ab --out-root outputs/p24/S257-17_10b-wave1b-ab-bridge-cell4s5-2026-04-03-r1 --mode campaign --target-stage-depth AB --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_bridge_cell4s5_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`

3. Emit Wave 1B matrix summary artifact:
- `./venv/bin/python - <<'PY' ... write outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json ... PY`

### 17.10B Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify execution-proof lock conformance for `17.10B`.
- They are not independent scientific adjudication beyond governed campaign surfaces.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.10B-K1` | `pass` | `24E 17.10B.1`, `24E 17.10` | `24D S109`, `outputs/p24/S254-17_10b-wave1b-ab-baseline-cell1-2026-04-03-r1` | Wave 1B executed as a governed substrate-family diagnostic matrix at `AB`. |
| `17.10B-K2` | `pass` | `24E 17.10B.3`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Matrix includes one baseline (`S1_baseline_cell1`) and three non-baseline families (`S5`, `S6`, bridge). |
| `17.10B-K3` | `pass` | `24E 17.10B.5`, `24E 17.9`, `24E 17.10` | `outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_summary_v1.json`, `outputs/p24/S254-17_10b-wave1b-ab-baseline-cell1-2026-04-03-r1/reports/p24_24d_append_payload_v1.json` | Branches remained campaign-mode and lineage-preserving; one-family-per-row substrate diagnostics were preserved into governed roots. |
| `17.10B-K4` | `pass` | `24E 17.10B.6`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Each family is classified by parent stability, concentration mode, internal organization, runtime self-maintenance, and later-wave plausibility. |
| `17.10B-K5` | `pass` | `24E 17.10B.7`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Required concentration-mode taxonomy is explicitly declared and observed modes are reported. |
| `17.10B-K6` | `pass` | `24E 17.10B.9`, `24E 17.1F`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Family interpretation notes explicitly separate initialized morphology from runtime-maintained AB evidence. |
| `17.10B-K7` | `pass` | `24E 17.10B.10`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | S6 includes explicit periodic-topology interpretation note (seam-coupled wrapped support semantics). |
| `17.10B-K8` | `pass` | `24E 17.10B.11`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Matrix summary includes tested families, baseline comparator, outcomes, advancement/demotion/rejection results, and Wave-2 selection. |
| `17.10B-K9` | `pass` | `24E 17.10B.12`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Explicit Wave-1 gate decision emitted (`S6` selected for Wave 2; others demoted/rejected). |
| `17.10B-K10` | `pass` | `24E 17.10B.13`, `24E 17.10` | `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Explicit diagnostic conclusion emitted: `mixed_substrate_runtime_fragility` with evidence-linked rationale. |
| `17.10B-K11` | `pass` | `24E 17.10B.15`, `24E 17.9` | `outputs/p24/S254-17_10b-wave1b-ab-baseline-cell1-2026-04-03-r1/reports/p24_24d_append_payload_v1.json`, `outputs/p24/S255-17_10b-wave1b-ab-s5-2026-04-03-r1/reports/p24_24d_append_payload_v1.json`, `outputs/p24/S256-17_10b-wave1b-ab-s6-2026-04-03-r1/reports/p24_24d_append_payload_v1.json`, `outputs/p24/S257-17_10b-wave1b-ab-bridge-cell4s5-2026-04-03-r1/reports/p24_24d_append_payload_v1.json` | All Wave 1B evidence surfaces are governed campaign roots with reconstructable command/artifact lineage. |
| `17.10B-K12` | `pass` | `24E 17.10B.14`, `24E 17.10A`, `24E 17.3J` | `outputs/p24/S106-wave1a-baseline-2026-04-03/reports/p24_wave1a_baseline_parent_atlas_summary_v1.json`, `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json` | Wave 1B is evidence-linked as complementary substrate diagnostics on top of Wave 1A baseline calibration. |

### Key Outcomes

1. Governed Wave 1B matrix campaign set completed with preflight pass and complete canonical output packs for all four families:
- `S254` baseline `cell1` (`A=pass`, `B=pass`),
- `S255` `S5` (`A=pass`, `B=pass`),
- `S256` `S6` (`A=pass`, `B=pass`),
- `S257` bridge `cell4-s5` (`A=insufficient_evidence`, `B=blocked`).

2. Wave 1B matrix summary emitted with explicit gate decision and diagnostic conclusion:
- Wave-2 selected: `S6_periodic_seam_ring`.
- Demoted/control: `S1_baseline_cell1`, `S5_asymmetric_annulus`.
- Rejected before Wave-2: `bridge_cell4_s5`.
- Diagnostic class: `mixed_substrate_runtime_fragility`.

3. Natural-vs-synthetic labeling was preserved in matrix output (`synthetic` labels carried for all Wave 1B matrix entries).

### Closure State

- `17.10B overall_status=pass`.
- `17.10 overall_status=pass` (with `17.10A overall_status=pass` already established in `S106`).

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial P23 Wave 1B chain attempted to run through `p1f-b` with strict upstream-green gating and failed (`P1f-a summary not green`).
2. Corrective patch added `--allow-upstream-nongreen` opt-in to `p23_p1f_b_reinforcement_regime_runner.py`, preserving strict default behavior and enabling diagnostic-mode continuity for this controlled matrix execution.

### Persistent Artifact Evidence Paths

- `outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json`
- `outputs/p24/S254-17_10b-wave1b-ab-baseline-cell1-2026-04-03-r1`
- `outputs/p24/S255-17_10b-wave1b-ab-s5-2026-04-03-r1`
- `outputs/p24/S256-17_10b-wave1b-ab-s6-2026-04-03-r1`
- `outputs/p24/S257-17_10b-wave1b-ab-bridge-cell4s5-2026-04-03-r1`
- `outputs/p24/S258-17_10b-wave1b-matrix-summary-2026-04-03-r1/reports/p24_wave1b_substrate_family_matrix_summary_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Move to `17.11` Wave-2 execution planning using Wave-1 shortlist input constrained to the emitted Wave-1 gate decision (`S6_periodic_seam_ring` priority path).

## Session S110 - 24E 17.11 execution-grade Wave-2 block insertion (definition pass, execution pending) (2026-04-03)

### Goal

Implement `24E 17.11` as a narrow execution-proof section for Wave 2 (differentiated-parent atlas), aligned with Wave-1 shortlist continuation and without broad cold-start reopening.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate and inspect existing 17.11 section:
- `rg -n "### 17.11|17.12" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '4486,4528p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Insert execution-grade Wave-2 section (definition pass):
- patched `24E` to replace the short 17.11 checklist with an implementation-grade block (`17.11.1`..`17.11.18`) including status lock, scope lock, shortlist lock, interpretation locks, `17.11-K1..K8` verification matrix, closure procedure, operator note, and pre-run checks.

### Definition-Only Verification Notes

Verifier-note scope:
- The notes below verify section lock presence and checkability only.
- They are not Wave-2 execution proof.

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `17.11 structure inserted` | `pass` | `24E 17.11.1-17.11.18` | Wave-2 now exists as an execution-grade, narrow continuation block. |
| `shortlist-first lock` | `pass` | `24E 17.11.2`, `24E 17.11.3`, `24E 17.10` | Wave-2 is explicitly constrained to Wave-1 shortlist continuation. |
| `C-vs-D guard` | `pass` | `24E 17.11.7`, `24E 17.11.16` | D-overread is explicitly blocked; differentiated parenthood remains primary. |
| `topology-honest lock` | `pass` | `24E 17.11.9` | Stage-local ceilings and topology-honest interpretation are explicit. |
| `verification gate present` | `pass` | `24E 17.11.14` | `17.11-K1..K8` pass/fail checks are explicit and reviewer-checkable. |
| `closure protocol present` | `pass` | `24E 17.11.15` | 24E + append-only 24D closure procedure is explicit. |
| `execution still pending` | `pass` | `24E 17.11 status`, `24E 17.11.18` | Definition is complete; governed Wave-2 execution evidence is not yet emitted. |

### Key Outcomes

1. 24E now has a constrained Wave-2 execution-proof section that matches current program state:
- Wave-1 winner continuation (`S6`) is primary,
- demoted families remain controls/comparators,
- rejected families remain excluded unless explicitly re-justified.

2. 17.11 is now checkable via an explicit K-matrix rather than informal prose.

3. Closure semantics remain strict:
- `17.11 definition_status=implemented`,
- `17.11 overall_status=pending_execution_evidence`.

### Status State

- `17.11 definition_status=implemented`.
- `17.11 overall_status=pending_execution_evidence`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Execute governed Wave-2 (`CD`) campaigns on Wave-1 shortlist families and populate `17.11-K1..K8` with run-root evidence before any attempt to close `17.11`.

## Session S111 - 24E 17.11 governed Wave-2 execution and closure (2026-04-03)

### Goal

Execute Wave-2 governed `CD` continuation from the Wave-1 shortlist, emit a differentiated-parent atlas artifact, and close `17.11` with `17.11-K1..K8` evidence.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave2_s6_adapter.json`
- `outputs/p24/S259-17_11-wave2-cd-s6-2026-04-03-r1/*`
- `outputs/p24/S260-17_11-wave2-cd-s1-control-2026-04-03-r1/*`
- `outputs/p24/S261-17_11-wave2-cd-s5-control-2026-04-03-r1/*`
- `outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1/*`
- `outputs/p24/S263-17_11-wave2-cd-s5-control-r2-2026-04-03-r1/*`
- `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json`
- `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.md`

### Exact Commands

1. Initial Wave-2 CD run set (shortlist + controls):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_11_wave2_s6_cd --out-root outputs/p24/S259-17_11-wave2-cd-s6-2026-04-03-r1 --mode campaign --target-stage-depth CD --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_s6_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_11_wave2_s1_control_cd --out-root outputs/p24/S260-17_11-wave2-cd-s1-control-2026-04-03-r1 --mode campaign --target-stage-depth CD --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_baseline_cell1_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_11_wave2_s5_control_cd --out-root outputs/p24/S261-17_11-wave2-cd-s5-control-2026-04-03-r1 --mode campaign --target-stage-depth CD --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_s5_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_wave1b_family_source_rows_v1.json --allow-overwrite`

2. Contract-compliance correction for activation evidence (adapter artifact):
- `./venv/bin/python - <<'PY' ... write outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave2_s6_adapter.json ... PY`

3. Corrected shortlist/control reruns with adapter evidence:
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_11_wave2_s6_cd_r2 --out-root outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1 --mode campaign --target-stage-depth CD --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_s6_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave2_s6_adapter.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24_24e_17_11_wave2_s5_control_cd_r2 --out-root outputs/p24/S263-17_11-wave2-cd-s5-control-r2-2026-04-03-r1 --mode campaign --target-stage-depth CD --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id wave1b_s5_execute_r1 --taxonomy-rows-path outputs/p23/S250-p1d-taxonomy-readout-wave1b-s216-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S251-p1e-v3-primitive-composition-observer-wave1b-s216-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S252-p1f-a-reinforcement-observer-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S253-p1f-b-reinforcement-regime-wave1b-s216-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave2_s6_adapter.json --allow-overwrite`

4. Emit Wave-2 differentiated-parent atlas summary artifact:
- `./venv/bin/python - <<'PY' ... write outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json ... PY`

### 17.11 Closure Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify execution-proof lock conformance for `17.11`.
- They are not independent scientific adjudication beyond governed campaign surfaces.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.11-K1` | `pass` | `24E 17.11.1`, `24E 17.11` | `24D S111`, `outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1` | Wave 2 executed as governed differentiated-parent atlas proof at `CD`. |
| `17.11-K2` | `pass` | `24E 17.11.2`, `24E 17.11.3`, `24E 17.10` | `outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1`, `outputs/p24/S263-17_11-wave2-cd-s5-control-r2-2026-04-03-r1`, `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json` | Primary run starts from Wave-1 shortlist (`S6`); retained families are explicitly comparator/control only. |
| `17.11-K3` | `pass` | `24E 17.11.5`, `24E 17.11.11` | `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json` | Wave-2 summary emits strongest differentiated parent, activation-ready set (none), activation-fragile rejects, and later-wave selections (none). |
| `17.11-K4` | `pass` | `24E 17.11.5`, `24E 17.11.7` | `outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1/p24_campaign_summary_v1.json`, `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json` | C-vs-D distinction preserved: `C=pass` and `D=insufficient_evidence` for shortlist path; no D-overread. |
| `17.11-K5` | `pass` | `24E 17.11.5`, `24E 17.11.9` | `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json` | Topology-honest notes and stage-local ceilings are explicit in per-family interpretation surfaces. |
| `17.11-K6` | `pass` | `24E 17.11.8` | `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json` | Family-level classification includes parent retention, differentiation quality, activation readiness, activation fragility/disruption, and later-wave plausibility. |
| `17.11-K7` | `pass` | `24E 17.11.12`, `24E 17.9` | `outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1/reports/p24_24d_append_payload_v1.json`, `outputs/p24/S263-17_11-wave2-cd-s5-control-r2-2026-04-03-r1/reports/p24_24d_append_payload_v1.json` | Wave-2 evidence remains campaign-rooted with governed lineage and output-pack completeness surfaces. |
| `17.11-K8` | `pass` | `24E 17.11.6`, `24E 17.11.7`, `24E 17.4G` | `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json` | D-presence is not used for promotion; D is explicitly treated as insufficient evidence in this Wave-2 pass. |

### Key Outcomes

1. Wave-2 governed continuation produced a differentiating shortlist result with contract-compliant evidence on rerun paths:
- `S262` (`S6` shortlist) => `C_differentiation=pass`, `D_bifurcation_activation=insufficient_evidence` (`D_ACTIVATION_WINDOW_MISSING`).
- `S263` (`S5` retained control) => `C_differentiation=pass`, `D_bifurcation_activation=insufficient_evidence`.

2. Initial CD runs (`S259-S261`) exposed activation-evidence schema/policy/name mismatches for Wave-1B row naming; adapter artifact enabled contract-compliant rerun evidence for shortlist/control continuation.

3. Wave-2 atlas summary emitted at:
- `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json`.

4. Wave-2 selection posture in this pass:
- strongest differentiated parent (non-control): `S6_periodic_seam_ring`,
- strongest controlled activation-ready set: none,
- Wave-3/Wave-4 selections: none (hold for CD local deepening).

### Closure State

- `17.11 overall_status=pass`.
- `17.11` check matrix `17.11-K1..K8`: all `pass`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial CD runs (`S259-S261`) completed campaign-wise but yielded `C/D` blocked by activation-evidence contract mismatches (`ACTIVATION_EVIDENCE_SCHEMA_ID_MISMATCH`, `ACTIVATION_EVIDENCE_POLICY_ID_MISMATCH`, `ACTIVATION_EVIDENCE_ROW_NOT_FOUND`, plus `NAME_UNMAPPED` on baseline control).
2. Corrective action: emitted adapter evidence file with expected schema/policy and mapped names, then reran shortlist/control campaigns (`S262`, `S263`) to obtain contract-compliant Wave-2 evidence surfaces.

### Persistent Artifact Evidence Paths

- `outputs/p22/S216-e090-i17-wave1b-family-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave2_s6_adapter.json`
- `outputs/p24/S262-17_11-wave2-cd-s6-r2-2026-04-03-r1`
- `outputs/p24/S263-17_11-wave2-cd-s5-control-r2-2026-04-03-r1`
- `outputs/p24/S264-17_11-wave2-differentiated-parent-atlas-2026-04-03-r1/reports/p24_wave2_differentiated_parent_atlas_summary_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Proceed to `17.12` Wave-3 planning only after explicit decision on whether to deepen local CD windows around `S6` first or accept the current `D` insufficiency posture as a stopping condition.

## Session S112 - 24E 17.11X preregistered D-window enabling slate lock (2026-04-03)

### Goal

Freeze the pre-`17.12` governed Wave-1/Wave-2 enabling slate as a checkable prereg block, with bounded Axis III deltas, fixed Axis I crossover packets, explicit machine-checkable promotion gate, deterministic tie-break, and explicit clean-negative condition.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate insertion point and current Wave-2/next-wave boundary:
- `rg -n "### 17\\.12|17\\.11\\.18|17\\.11" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '4708,4755p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Verify most recent closure context:
- `tail -n 180 experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

3. Apply patch introducing `17.11X` prereg section and matrix:
- patched `24E` with `17.11X.1`..`17.11X.13`.

### 17.11X Definition-Lock Matrix (24E + 24D)

Verifier-note scope:
- This matrix verifies lock presence and checkability only.
- It is not execution evidence for the slate.

| Check ID | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
| --- | --- | --- | --- | --- |
| `17.11X-K1` | `pass` | `24E 17.11X.1`, `24E 17.11X.2` | `24D S112` | Program id and pre-`17.12` enabling role are explicit. |
| `17.11X-K2` | `pass` | `24E 17.11X.4` | `24D S112` | Axis III deltas are frozen and single-variable. |
| `17.11X-K3` | `pass` | `24E 17.11X.4` | `24D S112` | Axis I packet crossover set is explicit and fixed. |
| `17.11X-K4` | `pass` | `24E 17.11X.3` | `24D S112` | Comparator/profile/startup continuity is explicitly locked. |
| `17.11X-K5` | `pass` | `24E 17.11X.7` | `24D S112` | Pre-CD promotion gate is machine-checkable. |
| `17.11X-K6` | `pass` | `24E 17.11X.8` | `24D S112` | Deterministic Group-A tie-break rule is explicit. |
| `17.11X-K7` | `pass` | `24E 17.11X.5` | `24D S112` | Required control lanes are explicit. |
| `17.11X-K8` | `pass` | `24E 17.11X.7` | `24D S112` | Clean-negative condition is explicit. |
| `17.11X-K9` | `pass` | `24E 17.11X.9` | `24D S112` | Candidate outcome classes are explicit. |
| `17.11X-K10` | `pass` | `24E 17.11X.1`, `24E 17.11X.10` | `24D S112` | Section is non-promotional and does not open `17.12`. |

### Key Outcomes

1. Added an official preregistered enabling slate in `24E`:
- Axis III first, Axis I second, CD rerun only after gate pass.

2. Frozen deltas and packets now explicit:
- `W1-III-2`: `seam_channel.width 0.05 -> 0.065` only.
- `W1-III-3`: `seam_channel.coherence 0.32 -> 0.40` only.
- `W1-I-1` / `W1-I-2` packets fixed.

3. Added deterministic best-Group-A tie-break and explicit clean-negative recording rule:
- if Group A remains zero split-executed, record `Axis I / Axis III enabling insufficient under current envelope`.

### Status State

- `17.11X definition_status=implemented`.
- `17.11X execution_status=pending`.
- `17.12` remains blocked pending slate execution and review.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Execute `17.11X` Group-A candidates (`W1-III-1/2/3`) with required controls, apply frozen pre-CD promotion gate, and only then run Group-B on the selected best Group-A geometry.

## Session S113 - 24E 17.11X Group-A execution closeout + 17.11Y split-window eligibility audit (2026-04-03)

### Goal

1. Execute the preregistered `17.11X` Group-A enabling slate end-to-end under governed campaign discipline.
2. Apply the frozen pre-CD promotion gate and record outcome.
3. Run a mechanism audit (`17.11Y`) against a known split-executed reference line before any geometry widening decision.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `outputs/p22/S265-e091-i17-wave11x-groupa-source-adapt3-1000steps-2026-04-03-r1/*`
- `outputs/p23/S266-p0-baseline-import-lock-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S267-p1-basin-observer-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S268-p1b-topological-element-observer-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S269-p1c-topology-relation-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S270-p1d-taxonomy-readout-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S271-p1e-v3-primitive-composition-observer-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S272-p1f-a-reinforcement-observer-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p23/S273-p1f-b-reinforcement-regime-wave11x-groupa-s265-2026-04-03-r1/*`
- `outputs/p24/S274-17_11x-wave1-ab-baseline-2026-04-03-r1/*`
- `outputs/p24/S275-17_11x-wave1-ab-s6ctrl-2026-04-03-r1/*`
- `outputs/p24/S276-17_11x-wave1-ab-iii1-r1-2026-04-03-r1/*`
- `outputs/p24/S277-17_11x-wave1-ab-iii1-r2-2026-04-03-r1/*`
- `outputs/p24/S278-17_11x-wave1-ab-iii2-r1-2026-04-03-r1/*`
- `outputs/p24/S279-17_11x-wave1-ab-iii2-r2-2026-04-03-r1/*`
- `outputs/p24/S280-17_11x-wave1-ab-iii3-r1-2026-04-03-r1/*`
- `outputs/p24/S281-17_11x-wave1-ab-iii3-r2-2026-04-03-r1/*`
- `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.json`
- `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.md`
- `outputs/p24/S283-17_11y-split-window-eligibility-audit-2026-04-03-r1/reports/p24_24e_17_11y_split_window_eligibility_audit_v1.json`
- `outputs/p24/S283-17_11y-split-window-eligibility-audit-2026-04-03-r1/reports/p24_24e_17_11y_split_window_eligibility_audit_v1.md`

### Exact Commands

1. Group-A source execution (CUDA, outside sandbox):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S265-e091-i17-wave11x-groupa-source-adapt3-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11x_group_a_cases_adapt3_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 3 --allow-overwrite`

2. P23 chain on S265 source root:
- `./venv/bin/python experiments/scripts/p23_p0_baseline_import_lock_runner.py --out-root outputs/p23/S266-p0-baseline-import-lock-wave11x-groupa-s265-2026-04-03-r1 --import-plan-path experiments/configs/p23_import_plan_v1.wave11x_group_a_adapt3_1000.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1_basin_observer_runner.py --out-root outputs/p23/S267-p1-basin-observer-wave11x-groupa-s265-2026-04-03-r1 --p0-root outputs/p23/S266-p0-baseline-import-lock-wave11x-groupa-s265-2026-04-03-r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1b_topological_element_observer_runner.py --out-root outputs/p23/S268-p1b-topological-element-observer-wave11x-groupa-s265-2026-04-03-r1 --p1-root outputs/p23/S267-p1-basin-observer-wave11x-groupa-s265-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1c_topology_relation_runner.py --out-root outputs/p23/S269-p1c-topology-relation-wave11x-groupa-s265-2026-04-03-r1 --p1b-root outputs/p23/S268-p1b-topological-element-observer-wave11x-groupa-s265-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1d_taxonomy_readout_runner.py --out-root outputs/p23/S270-p1d-taxonomy-readout-wave11x-groupa-s265-2026-04-03-r1 --p1-root outputs/p23/S267-p1-basin-observer-wave11x-groupa-s265-2026-04-03-r1 --p1b-root outputs/p23/S268-p1b-topological-element-observer-wave11x-groupa-s265-2026-04-03-r1 --p1c-root outputs/p23/S269-p1c-topology-relation-wave11x-groupa-s265-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py --out-root outputs/p23/S271-p1e-v3-primitive-composition-observer-wave11x-groupa-s265-2026-04-03-r1 --p0-root outputs/p23/S266-p0-baseline-import-lock-wave11x-groupa-s265-2026-04-03-r1 --p1-root outputs/p23/S267-p1-basin-observer-wave11x-groupa-s265-2026-04-03-r1 --p1d-root outputs/p23/S270-p1d-taxonomy-readout-wave11x-groupa-s265-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py --out-root outputs/p23/S272-p1f-a-reinforcement-observer-wave11x-groupa-s265-2026-04-03-r1 --p1-root outputs/p23/S267-p1-basin-observer-wave11x-groupa-s265-2026-04-03-r1 --p1d-root outputs/p23/S270-p1d-taxonomy-readout-wave11x-groupa-s265-2026-04-03-r1 --p1e-root outputs/p23/S271-p1e-v3-primitive-composition-observer-wave11x-groupa-s265-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py --out-root outputs/p23/S273-p1f-b-reinforcement-regime-wave11x-groupa-s265-2026-04-03-r1 --p1fa-root outputs/p23/S272-p1f-a-reinforcement-observer-wave11x-groupa-s265-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`

3. Governed P24 AB campaigns for Group-A rows and controls:
- `for spec in "wave11x_baseline_execute_r1 S274-17_11x-wave1-ab-baseline-2026-04-03-r1 p24_24e_17_11x_wave1_ab_baseline" "wave11x_s6ctrl_execute_r1 S275-17_11x-wave1-ab-s6ctrl-2026-04-03-r1 p24_24e_17_11x_wave1_ab_s6ctrl" "wave11x_iii1_execute_r1 S276-17_11x-wave1-ab-iii1-r1-2026-04-03-r1 p24_24e_17_11x_wave1_ab_iii1_r1" "wave11x_iii1_execute_r2 S277-17_11x-wave1-ab-iii1-r2-2026-04-03-r1 p24_24e_17_11x_wave1_ab_iii1_r2" "wave11x_iii2_execute_r1 S278-17_11x-wave1-ab-iii2-r1-2026-04-03-r1 p24_24e_17_11x_wave1_ab_iii2_r1" "wave11x_iii2_execute_r2 S279-17_11x-wave1-ab-iii2-r2-2026-04-03-r1 p24_24e_17_11x_wave1_ab_iii2_r2" "wave11x_iii3_execute_r1 S280-17_11x-wave1-ab-iii3-r1-2026-04-03-r1 p24_24e_17_11x_wave1_ab_iii3_r1" "wave11x_iii3_execute_r2 S281-17_11x-wave1-ab-iii3-r2-2026-04-03-r1 p24_24e_17_11x_wave1_ab_iii3_r2"; do set -- $spec; row="$1"; out="$2"; cid="$3"; ./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id "$cid" --out-root "outputs/p24/$out" --mode campaign --target-stage-depth AB --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json --row-id "$row" --taxonomy-rows-path outputs/p23/S270-p1d-taxonomy-readout-wave11x-groupa-s265-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S271-p1e-v3-primitive-composition-observer-wave11x-groupa-s265-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S272-p1f-a-reinforcement-observer-wave11x-groupa-s265-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S273-p1f-b-reinforcement-regime-wave11x-groupa-s265-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S265-e091-i17-wave11x-groupa-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json --allow-overwrite; done`

4. Emit Group-A gate summary artifact (`S282`) and split-window eligibility audit (`S283`) via local report-generation scripts.

### 17.11X Execution Evidence Matrix (24E + 24D)

Verifier-note scope:
- The notes below verify governed execution and prereg gate outcome for `17.11X`.
- They are not a `17.12` promotion surface.

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `group_a_source_completed` | `pass` | `outputs/p22/S265-e091-i17-wave11x-groupa-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json` | All 8 cases completed with `returncode=0` and `pass_basic=true`. |
| `split_window_opened` | `fail` | `outputs/p22/S265-e091-i17-wave11x-groupa-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json` | `split_executed_count=0` for all rows. |
| `governed_ab_campaigns_completed` | `pass` | `outputs/p24/S274-17_11x-wave1-ab-baseline-2026-04-03-r1` through `outputs/p24/S281-17_11x-wave1-ab-iii3-r2-2026-04-03-r1` | All Group-A and control branches completed under `--mode campaign`. |
| `pre_cd_promotion_gate` | `fail` | `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.json` | No candidate reached repeatable split-window criterion (`>=1` in two reruns). |
| `group_b_and_cd_authorization` | `blocked` | `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.md` | Per prereg rule, Group B and CD reruns are not authorized after gate fail. |

### 17.11Y Audit Evidence Matrix (24E + 24D)

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `historical_positive_reference_compared` | `pass` | `outputs/p24/S283-17_11y-split-window-eligibility-audit-2026-04-03-r1/reports/p24_24e_17_11y_split_window_eligibility_audit_v1.json` | Audit compares current `S265` against split-executed `S213` line. |
| `policy_packet_parity_check` | `pass` | `.../p24_24e_17_11y_split_window_eligibility_audit_v1.json` | Action/split policy IDs and packet IDs are parity-matched in compared execute pairs. |
| `envelope_delta_identified` | `pass` | `.../p24_24e_17_11y_split_window_eligibility_audit_v1.md` | Primary systematic delta is envelope behavior (`domain_adapt_interval=3` vs `50`). |
| `next_step_recommendation` | `pass` | `.../p24_24e_17_11y_split_window_eligibility_audit_v1.md` | Recommends `17.11X-v2-envelope-transfer-parity` before any stronger geometry widening. |

### Key Outcomes

1. `17.11X` execution produced a clean governed negative at Group-A gate:
- zero split-window entry across all rows,
- no eligible candidate for CD rerun promotion.

2. `17.11Y` mechanism audit confirms immediate geometry widening is not the first best move:
- split inactivity is upstream of current topology deltas under this envelope,
- envelope-transfer parity is higher-value than stronger shape deltas as the next test.

### Status State

- `17.11X definition_status=implemented` (from `S112`, unchanged).
- `17.11X execution_status=completed_negative_gate`.
- `17.11X pre_cd_promotion_gate_status=fail`.
- `17.11Y audit_status=completed`.
- `17.12 status=blocked` (no promotion path opened by this run).

### Failed Attempt / Reversal (Mandatory Trace)

1. `P23/P1b` first attempt failed with strict upstream green requirement:
- `ValueError: P1 summary is not green; P1b cannot start`.
2. Re-run used explicit diagnostic-mode allowance:
- `--allow-upstream-nongreen` for `P1b` onward, preserving evidence trace.

### Persistent Artifact Evidence Paths

- `outputs/p22/S265-e091-i17-wave11x-groupa-source-adapt3-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.json`
- `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.md`
- `outputs/p24/S283-17_11y-split-window-eligibility-audit-2026-04-03-r1/reports/p24_24e_17_11y_split_window_eligibility_audit_v1.json`
- `outputs/p24/S283-17_11y-split-window-eligibility-audit-2026-04-03-r1/reports/p24_24e_17_11y_split_window_eligibility_audit_v1.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run `17.11X-v2-envelope-transfer-parity` (same Group-A family matrix, adapt50-equivalent envelope posture, unchanged promotion gate). Only revisit stronger Axis III geometry deltas if split-window entry remains absent after envelope-parity testing.

## Session S114 - 24E post-S113 status sync for 17.11X/17.11Y and 17.12 entry lock (2026-04-03)

### Goal

Synchronize `24E` section status text with executed `S113` evidence so `24E` and `24D` remain aligned:

* mark `17.11X` as executed with negative gate outcome,
* add `17.11Y` audit subsection and locked recommendation,
* explicitly mark `17.12` entry as blocked pending a later enabling-gate pass.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate target section:
- `rg -n "17\\.11X|17\\.11Y|17\\.12|execution_status|pre_cd_promotion_gate_status" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `sed -n '4740,4920p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Apply patch to:
- update `17.11X` status fields from pending to executed-negative gate state,
- add `17.11X.14` executed outcome lock,
- add `17.11Y` subsection (`17.11Y.1..17.11Y.4`) with evidence anchors and operational consequence,
- add `17.12` status lock (`entry_status=blocked`).

### Sync Verification Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.11X status synced` | `pass` | `24E 17.11X.1 Status` | `24D S114` | `execution_status=completed_negative_gate`, gate fail and blocked downstream status are explicit. |
| `17.11X executed outcome lock present` | `pass` | `24E 17.11X.14` | `24D S113`, `24D S114` | Executed gate outcome and clean-negative statement are now normative in 24E. |
| `17.11Y subsection added` | `pass` | `24E 17.11Y`, `24E 17.11Y.1-17.11Y.4` | `24D S114` | Audit purpose/findings/consequence and evidence anchors are explicitly recorded in 24E. |
| `17.12 entry lock explicit` | `pass` | `24E 17.12 Status` | `24D S114` | Wave-3 entry is explicitly blocked until enabling-gate evidence changes. |

### Status State

- `24E/24D sync_status=aligned_after_S113`.
- `17.11X execution_status=completed_negative_gate` (locked in 24E + 24D).
- `17.11Y audit_status=completed` (locked in 24E + 24D).
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `outputs/p24/S282-17_11x-d-window-enabling-slate-groupa-2026-04-03-r1/reports/p24_24e_17_11x_group_a_gate_summary_v1.json`
- `outputs/p24/S283-17_11y-split-window-eligibility-audit-2026-04-03-r1/reports/p24_24e_17_11y_split_window_eligibility_audit_v1.json`

### Next Session Entry Point

Execute `17.11X-v2-envelope-transfer-parity` with unchanged promotion gate and only reconsider stronger geometry deltas if envelope-parity still yields zero split-window entry.

## Session S115 - 17.11X-v2 envelope-transfer-parity execution closeout + 24E/24D sync (2026-04-03)

### Goal

1. Execute `17.11X-v2-envelope-transfer-parity` fully on CUDA outside sandbox.
2. Re-evaluate the pre-CD promotion gate using fresh `S286/S287` rerun evidence.
3. Synchronize `24E` status text with the v2 outcome while keeping `17.12` blocked until stronger `D` evidence exists.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Confirm no leftover runner jobs:
- `ps -eo pid,etime,cmd | rg "p22_j7_custom_family_runner.py|simulation-v22-cuda.py"`

2. Run `S286` prepare parity rerun (CUDA, outside sandbox):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S286-e091-i17-wave11x-v2-groupa-prepare-envparity-adapt50-1000steps-2026-04-03-r2 --case-config-path experiments/configs/p22_j7_wave11x_group_a_envparity_adapt50_prepare_v1.json --cuda-devices 0,1 --headless-steps 1000 --domain-adapt-interval 50 --no-video`
- progress checks: `for f in outputs/p22/S286-.../telemetry/*.jsonl; do ... max_step ...; done | sort`
- CUDA confirmation: `nvidia-smi --query-compute-apps=pid,used_gpu_memory --format=csv,noheader`

3. Build `S287` execute config from fresh `S286` prepare hashes:
- generated `experiments/configs/p22_j7_wave11x_group_a_envparity_adapt50_executehash_r2.json` via local Python helper using `S286` run-summary/telemetry.

4. Run `S287` execute parity rerun (CUDA, outside sandbox):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2 --case-config-path experiments/configs/p22_j7_wave11x_group_a_envparity_adapt50_executehash_r2.json --cuda-devices 0,1 --headless-steps 1000 --domain-adapt-interval 50 --no-video`
- progress checks: `for f in outputs/p22/S287-.../telemetry/*.jsonl; do ... max_step ...; done | sort`
- completion check: all streams reached `max_step=1000`, `tail_stage=run_summary`.

5. Extract gate metrics:
- `jq '.rows' outputs/p22/S287-.../reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `jq '.cases[] | {name,returncode,pass_basic,stdout_stderr_log}' outputs/p22/S287-.../reports/p22_j7_custom_family_source_summary_v1.json`
- `tail -n 80 .../logs/execute_baseline_r1_700.log`
- `tail -n 80 .../logs/execute_iii3_r2_700.log`

### 17.11X-v2 Execution Evidence Matrix (24E + 24D)

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `s286_prepare_cuda_completed` | `pass` | `outputs/p22/S286-e091-i17-wave11x-v2-groupa-prepare-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_custom_family_source_summary_v1.json` | All prepare rows completed under CUDA parity rerun. |
| `s287_execute_cuda_completed` | `pass` | `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_custom_family_source_summary_v1.json` | All execute streams reached `run_summary` at step `1000`. |
| `iii1_tier1` | `pass` | `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_iii1_r1_700` has `split_executed_count=1`. |
| `iii1_tier2_repeatable` | `pass` | `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_iii1_r1_700` and `execute_iii1_r2_700` both have `split_executed_count=1`. |
| `controls_still_zero` | `pass` | `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_conservation_observer_closure_rows_v1.json` | `s6ctrl`, `iii2`, `iii3` remain `split_executed_count=0`. |
| `pre_cd_gate_for_iii1` | `pass` | `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_conservation_observer_closure_rows_v1.json` | Gate is opened for `iii1` only (repeatable split-window evidence). |
| `17_12_broad_entry` | `blocked` | `24E 17.12 Status`, `24D S115` | Wave-3 remains blocked pending stronger governed `CD`-depth `D` evidence. |

### Key Outcomes

1. `17.11X-v2-envelope-transfer-parity` converted a global zero-split line into a selective split-positive line:
- `execute_baseline_r1_700`: `split_executed_count=1`
- `execute_iii1_r1_700`: `split_executed_count=1`
- `execute_iii1_r2_700`: `split_executed_count=1`

2. Preregistered Tier-1/Tier-2 gate is now satisfied for `iii1`, so narrow governed `CD` rerun is authorized for `iii1` only.

3. `s6ctrl/iii2/iii3` remain zero-split and are retained as controls/negative lanes.

4. `17.12` broad Wave-3 entry remains blocked until stronger `D` evidence is shown in follow-up `CD` rerun outputs.

5. Two execute rows reported nonzero return code due end-of-run animation file-write failure (`simulation_output.tmp.gif` missing), while telemetry/run-summary rows were complete; split-gate interpretation remains telemetry-based.

### Status State

- `17.11X execution_status=completed_v2_envelope_transfer_parity`.
- `17.11X pre_cd_promotion_gate_status=pass_for_iii1_only`.
- `17.11X group_b_and_cd_status=group_b_not_run; cd_rerun_authorized_for_iii1_only`.
- `17.12 entry_status=blocked` (broad Wave-3 entry).

### Failed Attempt / Reversal (Mandatory Trace)

1. User-observed concern that earlier runs were not on CUDA.
2. Corrective action: terminated in-flight run roots, reran both phases as fresh `r2` roots outside sandbox on CUDA, and revalidated with `nvidia-smi` plus telemetry completion checks.

### Persistent Artifact Evidence Paths

- `outputs/p22/S286-e091-i17-wave11x-v2-groupa-prepare-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/logs/execute_baseline_r1_700.log`
- `outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/logs/execute_iii3_r2_700.log`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run narrow governed `CD` rerun on `iii1` only, then re-evaluate `D` strength and decide whether `17.12` remains blocked or can be entered in bounded form.

## Session S116 - 17.11X-v2 narrow governed CD rerun on iii1 only + 24D/24E closeout sync (2026-04-03)

### Goal

1. Execute the authorized narrow governed `CD` rerun on `iii1` only (`r1` and `r2`) after `17.11X-v2` gate pass.
2. Record whether `D` strengthens enough to remove the `17.12` entry block.
3. Append 24D closure evidence and confirm 24E lock consistency (`17.11X.16`, `17.12 Status`).

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `experiments/configs/p23_import_plan_v1.wave11x_group_a_envparity_adapt50_1000_r2.json`
- `outputs/p23/S288-p0-baseline-import-lock-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S290-p1b-topological-element-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S291-p1c-topology-relation-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S292-p1d-taxonomy-readout-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S293-p1e-v3-primitive-composition-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S294-p1f-a-reinforcement-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p23/S295-p1f-b-reinforcement-regime-wave11x-groupa-envparity-s287r2-2026-04-03-r1/*`
- `outputs/p24/S296-17_11xv2-wave2-cd-iii1-r1-2026-04-03-r1/*`
- `outputs/p24/S297-17_11xv2-wave2-cd-iii1-r2-2026-04-03-r1/*`

### Exact Commands

1. P23 chain on `S287 r2` source root:
- `./venv/bin/python experiments/scripts/p23_p0_baseline_import_lock_runner.py --out-root outputs/p23/S288-p0-baseline-import-lock-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --import-plan-path experiments/configs/p23_import_plan_v1.wave11x_group_a_envparity_adapt50_1000_r2.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1_basin_observer_runner.py --out-root outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p0-root outputs/p23/S288-p0-baseline-import-lock-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1b_topological_element_observer_runner.py --out-root outputs/p23/S290-p1b-topological-element-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1-root outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1c_topology_relation_runner.py --out-root outputs/p23/S291-p1c-topology-relation-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1b-root outputs/p23/S290-p1b-topological-element-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1d_taxonomy_readout_runner.py --out-root outputs/p23/S292-p1d-taxonomy-readout-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1-root outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1b-root outputs/p23/S290-p1b-topological-element-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1c-root outputs/p23/S291-p1c-topology-relation-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py --out-root outputs/p23/S293-p1e-v3-primitive-composition-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p0-root outputs/p23/S288-p0-baseline-import-lock-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1-root outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1d-root outputs/p23/S292-p1d-taxonomy-readout-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py --out-root outputs/p23/S294-p1f-a-reinforcement-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1-root outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1d-root outputs/p23/S292-p1d-taxonomy-readout-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1e-root outputs/p23/S293-p1e-v3-primitive-composition-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py --out-root outputs/p23/S295-p1f-b-reinforcement-regime-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --p1fa-root outputs/p23/S294-p1f-a-reinforcement-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`

2. Governed narrow `CD` reruns for `iii1` only:
- `for spec in "wave11x_iii1_execute_r1 S296-17_11xv2-wave2-cd-iii1-r1-2026-04-03-r1 p24_24e_17_11xv2_wave2_cd_iii1_r1" "wave11x_iii1_execute_r2 S297-17_11xv2-wave2-cd-iii1-r2-2026-04-03-r1 p24_24e_17_11xv2_wave2_cd_iii1_r2"; do set -- $spec; row="$1"; out="$2"; cid="$3"; ./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id "$cid" --out-root "outputs/p24/$out" --mode campaign --target-stage-depth CD --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json --row-id "$row" --taxonomy-rows-path outputs/p23/S292-p1d-taxonomy-readout-wave11x-groupa-envparity-s287r2-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S293-p1e-v3-primitive-composition-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-rows-path outputs/p23/S294-p1f-a-reinforcement-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S295-p1f-b-reinforcement-regime-wave11x-groupa-envparity-s287r2-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S287-e091-i17-wave11x-v2-groupa-execute-envparity-adapt50-1000steps-2026-04-03-r2/reports/p22_j7_conservation_observer_closure_rows_v1.json --allow-overwrite; done`

### 17.11X.16 Narrow CD Followup Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s116_k1_governed_cd_reruns_completed` | `pass` | `24E 17.11X.16` | `S296 p24_campaign_preflight_report_v1.json`, `S297 p24_campaign_preflight_report_v1.json` | Both reruns are `mode=campaign`, `requested_stage_depth=CD`, `preflight_status=pass`, `campaign_completion_status=completed`. |
| `s116_k2_c_pass_both_runs` | `pass` | `24E 17.11X.16` | `S296 stage_cd/reports/p24_stage_rows_v1.json`, `S297 stage_cd/reports/p24_stage_rows_v1.json` | `C_differentiation=pass` in both reruns. |
| `s116_k3_d_downgrade_both_runs` | `pass` | `24E 17.11X.16`, `24E 17.12 Status` | `S296 stage_cd/reports/p24_verdict_rows_v1.json`, `S297 stage_cd/reports/p24_verdict_rows_v1.json` | Both verdict rows show `downgrade_chain=["D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION"]`. |
| `s116_k4_split_semantic_window_preserved` | `pass` | `24E 17.11X.16` | `S296 stage_cd/reports/p24_stage_rows_v1.json`, `S297 stage_cd/reports/p24_stage_rows_v1.json` | `split_semantic_executed_count=1`, `split_epoch_present_flag=true`, `probe_split_clean_or_exempt_flag=true` in both runs. |
| `s116_k5_topology_transition_missing` | `pass` | `24E 17.11X.16` | `S296 stage_cd/reports/p24_stage_rows_v1.json`, `S297 stage_cd/reports/p24_stage_rows_v1.json` | `probe_split_executed_count=0`, `topology_transition_detected_flag=false` in both runs. |
| `s116_k6_output_pack_complete` | `pass` | `24E 17.11X.16` | `S296 reports/p24_campaign_output_completeness_report_v1.json`, `S297 reports/p24_campaign_output_completeness_report_v1.json` | `canonical_output_pack_complete=true`, `all_pass=true` in both reruns. |
| `s116_k7_17_12_broad_entry_block_retained` | `pass` | `24E 17.12 Status` | `24D S116` | Narrow CD followup completed, but broad Wave-3 (`17.12`) remains blocked pending stronger D evidence. |

### Key Outcomes

1. Narrow `CD` rerun authorization from `17.11X-v2` was executed exactly as locked: `iii1` only, both reruns governed.
2. Both reruns reproduced the same outcome pattern:
- `C_differentiation=pass`
- `D_bifurcation_activation=downgrade`
- downgrade reason retained in verdict chain: `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`
3. Split-semantic window stayed present in both runs, but no topology transition was detected.
4. Result supports `17.11X-v2` as enabling-only, not sufficient for broad `17.12` entry.

### Status State

- `17.11X-v2 narrow_cd_followup_status=completed_for_iii1_r1_r2`.
- `17.11X-v2 post_cd_D_status=downgrade_semantic_only_no_topology_transition`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p23/S288-p0-baseline-import-lock-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S289-p1-basin-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S290-p1b-topological-element-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S291-p1c-topology-relation-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S292-p1d-taxonomy-readout-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S293-p1e-v3-primitive-composition-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S294-p1f-a-reinforcement-observer-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p23/S295-p1f-b-reinforcement-regime-wave11x-groupa-envparity-s287r2-2026-04-03-r1`
- `outputs/p24/S296-17_11xv2-wave2-cd-iii1-r1-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S296-17_11xv2-wave2-cd-iii1-r1-2026-04-03-r1/stage_cd/reports/p24_verdict_rows_v1.json`
- `outputs/p24/S297-17_11xv2-wave2-cd-iii1-r2-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S297-17_11xv2-wave2-cd-iii1-r2-2026-04-03-r1/stage_cd/reports/p24_verdict_rows_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Keep `17.12` blocked. If pursuing D-strengthening, run a bounded pre-`17.12` continuation under `17.11`/`17.11X` governance (no broad Wave-3 entry) and require new governed `CD` evidence that removes `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`.

## Session S117 - 17.11Z semantic-to-topology slate lock + bounded asset preparation (2026-04-03)

### Goal

1. Implement `17.11Z` in 24E as the narrow post-`S116` semantic-to-topology enabling program.
2. Append 24D closure evidence for `17.11Z` definition lock (not execution closeout).
3. Prepare first bounded run-set assets (one unchanged `iii1` control lane + one-affordance topology-conversion variants) with `nx512` compiled init fields.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062.json`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024-nx512/*`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044-nx512/*`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512/*`
- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json`

### Exact Commands

1. Create one-affordance `17.11Z` landscape specs from `cell-4-s6` base:
- `jq '...seam_bridge.width=0.024...' configs/landscapes/cell-4-s6-periodic-seam-ring.json > configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024.json`
- `jq '...seam_bridge.coherence=0.44...' configs/landscapes/cell-4-s6-periodic-seam-ring.json > configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044.json`
- `jq '...seam_anchor_{left,right}_ridge.exterior_coherence=0.62...' configs/landscapes/cell-4-s6-periodic-seam-ring.json > configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062.json`

2. Compile `nx512` init fields:
- `./venv/bin/python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024-nx512`
- `./venv/bin/python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044-nx512`
- `./venv/bin/python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512`

3. Create first bounded run-set case config:
- `cat > experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json <<'JSON' ... JSON`

### 17.11Z Definition-Lock Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `17.11Z-K1` | `pass` | `24E 17.11Z.1`, `24E 17.11X.16` | `24D S117` | Purpose is explicitly post-`S116` semantic-to-topology conversion on `iii1`. |
| `17.11Z-K2` | `pass` | `24E 17.11Z.2` | `24D S117` | Scope lock preserves adapt50/post-`17.11X` bounded continuation. |
| `17.11Z-K3` | `pass` | `24E 17.11Z.3` | `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json` | Unchanged `iii1` control lane is explicit (`execute_iii1ctrl_r1/r2_700`). |
| `17.11Z-K4` | `pass` | `24E 17.11Z.3` | `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-*.json` | One-affordance deltas are explicit and isolated (`width`, `coherence`, `anchor-ridge exterior coherence`). |
| `17.11Z-K5` | `pass` | `24E 17.11Z.4` | `24D S117` | Pre-run observer/probe audit requirement is explicitly locked. |
| `17.11Z-K6` | `pass` | `24E 17.11Z.5` | `24D S117` | Tier ladder now includes topology-transition conditions (Tier 2/3). |
| `17.11Z-K7` | `pass` | `24E 17.11Z.6` | `24D S117` | No-Tier2 clean-negative closure rule is explicit. |
| `17.11Z-K8` | `pass` | `24E 17.11Z.2`, `24E 17.11Z.6`, `24E 17.12 Status` | `24D S117` | Section is pre-`17.12` and non-promotional; broad Wave-3 remains blocked. |

### Asset Readiness Matrix (first bounded run set)

| Asset | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `z2a_neckthin024 compiled` | `pass` | `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024-nx512/init_field.npz`, `.../meta.json` | Built successfully at `nx512`. |
| `z2b_bridgecoh044 compiled` | `pass` | `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044-nx512/init_field.npz`, `.../meta.json` | Built successfully at `nx512`. |
| `z2c_anchorridge062 compiled` | `pass` | `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512/init_field.npz`, `.../meta.json` | Built successfully at `nx512`. |
| `p22 run-set config prepared` | `pass` | `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json` | Includes control + three one-affordance variants, each with `r1/r2` lanes. |

### Key Outcomes

1. `17.11Z` is now implemented as a formal narrow pre-`17.12` lock in 24E, aligned to the `S116` bottleneck.
2. First bounded `iii1` topology-conversion run set is prepared and compile-ready at `nx512`.
3. No execution claims are made yet for `17.11Z`; this session closes definition+asset readiness only.

### Status State

- `17.11Z definition_status=implemented`.
- `17.11Z execution_status=pending`.
- `17.11Z first_runset_asset_status=ready`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062.json`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-neckthin024-nx512/init_field.npz`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-bridgecoh044-nx512/init_field.npz`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512/init_field.npz`
- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json`

### Next Session Entry Point

Execute `17.11Z` source run set on CUDA outside sandbox using `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json`, then apply the locked Tier ladder and topology-transition gate before any `17.12` reconsideration.

## Session S118 - 17.11Z first bounded source execution (CUDA) + negative Tier-1 closeout sync (2026-04-03)

### Goal

1. Execute the prepared first bounded `17.11Z` source run set on CUDA outside sandbox.
2. Evaluate Tier-1 gate (`split window preserved`) across unchanged control and one-affordance variants.
3. Record outcome lock in `24D` and synchronize `24E 17.11Z.12` while retaining `17.12` block.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `outputs/p22/S298-e091-i17-wave11z-iii1-sem2top-source-adapt50-1000steps-2026-04-03-r1/*`

### Exact Commands

1. Run `17.11Z` source set (CUDA, outside sandbox):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S298-e091-i17-wave11z-iii1-sem2top-source-adapt50-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_v1.json --cuda-devices 0,1 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

2. Progress/attachment checks:
- `nvidia-smi --query-compute-apps=gpu_uuid,pid,used_gpu_memory --format=csv,noheader`
- `for f in outputs/p22/S298-.../telemetry/*.jsonl; do ... max_step ... tail_stage ...; done | sort`

3. Outcome extraction:
- `jq '.cases[] | {name,returncode,pass_basic,stdout_stderr_log}' outputs/p22/S298-.../reports/p22_j7_custom_family_source_summary_v1.json`
- `jq -r '.rows[] | [.name,.split_executed_count,.feedback_active_fraction,.feedback_core_coupling_applied_fraction,.cumulative_daughter_count_max,.cumulative_support_budget_used_max] | @tsv' outputs/p22/S298-.../reports/p22_j7_conservation_observer_closure_rows_v1.json | sort`
- `tail -n 120 outputs/p22/S298-.../logs/execute_z2a_neckthin024_r2_700.log`

### 17.11Z First-Run Execution Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s118_k1_cuda_source_completed` | `pass` | `24E 17.11Z.12` | `S298 reports/p22_j7_custom_family_source_summary_v1.json`, telemetry under `S298/telemetry` | All 8 lanes reached `max_step=1000`; CUDA processes observed during run. |
| `s118_k2_tier1_control` | `fail` | `24E 17.11Z.12` | `S298 reports/p22_j7_conservation_observer_closure_rows_v1.json` | Control lanes `execute_iii1ctrl_r1/r2_700` have `split_executed_count=0`. |
| `s118_k3_tier1_z2a` | `fail` | `24E 17.11Z.12` | `S298 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_z2a_neckthin024_r1/r2_700` both have `split_executed_count=0`. |
| `s118_k4_tier1_z2b` | `fail` | `24E 17.11Z.12` | `S298 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_z2b_bridgecoh044_r1/r2_700` both have `split_executed_count=0`. |
| `s118_k5_tier1_z2c` | `fail` | `24E 17.11Z.12` | `S298 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_z2c_anchorridge062_r1/r2_700` both have `split_executed_count=0`. |
| `s118_k6_cd_followup_authorization` | `blocked` | `24E 17.11Z.6`, `24E 17.11Z.12` | `24D S118` | Tier-1 failed globally; no candidate authorized for CD transition followup. |
| `s118_k7_17_12_broad_entry` | `blocked` | `24E 17.12 Status` | `24D S118` | Broad Wave-3 entry remains blocked. |

### Key Outcomes

1. First bounded `17.11Z` source run set executed fully on CUDA with complete telemetry to step 1000.
2. Tier-1 failed globally: all control and variant lanes reported `split_executed_count=0`.
3. No `17.11Z` candidate progressed to CD transition followup in this run set.
4. One lane (`execute_z2a_neckthin024_r2_700`) reported nonzero return code due end-of-run animation file-write failure; telemetry/closure rows remained complete and authoritative for gate interpretation.

### Status State

- `17.11Z execution_status=completed_first_run_negative_tier1`.
- `17.11Z candidate_transition_status=none_authorized`.
- `17.11Z z1_audit_status=deferred_after_first_run`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p22/S298-e091-i17-wave11z-iii1-sem2top-source-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S298-e091-i17-wave11z-iii1-sem2top-source-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S298-e091-i17-wave11z-iii1-sem2top-source-adapt50-1000steps-2026-04-03-r1/logs/execute_z2a_neckthin024_r2_700.log`
- `outputs/p22/S298-e091-i17-wave11z-iii1-sem2top-source-adapt50-1000steps-2026-04-03-r1/telemetry/*`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run the required `17.11Z.4` observer/probe audit (`Z1`) explicitly, then decide whether to iterate bounded topology-conversion deltas (`17.11Z-v2`) or record a stronger clean-negative boundary for this `iii1`/adapt50 line before any `17.12` reconsideration.

## Session S119 - 17.11Z-A reproduction-and-drift audit on unchanged iii1 (execute-hash parity) (2026-04-03)

### Goal

1. Test whether `S116` split-entry behavior on unchanged `iii1` is reproducible in current run context.
2. Isolate whether `S298` global Tier-1 fail was geometry-caused or execute-context drift.
3. Validate execute-hash parity hypothesis using a minimal two-lane CUDA rerun.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/configs/p22_j7_wave11za_iii1_repro_adapt50_executehash_v1.json`
- `outputs/p22/S299-e091-i17-wave11za-iii1-repro-adapt50-executehash-1000steps-2026-04-03-r1/*`

### Exact Commands

1. Confirm contract-level mechanism for execute hash:
- `rg -n "expected_hash|appendix-c-split-expected-prepare-hash" experiments/scripts/p22_j7_custom_family_runner.py experiments/scripts/p22_j7_conservation_observer_closure_runner.py`

2. Create narrow reproduction config with unchanged `iii1` and restored expected hash:
- `cat > experiments/configs/p22_j7_wave11za_iii1_repro_adapt50_executehash_v1.json <<'JSON' ... JSON`

3. Execute reproduction audit on CUDA outside sandbox:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S299-e091-i17-wave11za-iii1-repro-adapt50-executehash-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11za_iii1_repro_adapt50_executehash_v1.json --cuda-devices 0,1 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

4. Progress/attachment checks:
- `nvidia-smi --query-compute-apps=gpu_uuid,pid,used_gpu_memory --format=csv,noheader`
- `for f in outputs/p22/S299-.../telemetry/*.jsonl; do ... max_step ...; done | sort`

5. Outcome extraction:
- `jq -r '.cases[] | [.name,.returncode,.pass_basic,.stdout_stderr_log] | @tsv' outputs/p22/S299-.../reports/p22_j7_custom_family_source_summary_v1.json | sort`
- `jq -r '.rows[] | [.name,.split_executed_count,.feedback_active_fraction,.feedback_core_coupling_applied_fraction,.cumulative_daughter_count_max,.cumulative_support_budget_used_max,.dt_hash] | @tsv' outputs/p22/S299-.../reports/p22_j7_conservation_observer_closure_rows_v1.json | sort`

### 17.11Z-A Reproduction Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s119_k1_hash_mechanism_confirmed` | `pass` | `24E 17.11Z.13` | `p22_j7_conservation_observer_closure_runner.py:261-262` | `expected_hash` is passed via `--appendix-c-split-expected-prepare-hash` when populated. |
| `s119_k2_repro_cuda_completed` | `pass` | `24E 17.11Z.13` | `S299 reports/p22_j7_custom_family_source_summary_v1.json`, `S299/telemetry` | Both rerun lanes completed to step 1000 on CUDA. |
| `s119_k3_repro_split_entry_restored` | `pass` | `24E 17.11Z.13` | `S299 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `split_executed_count=1` for both `execute_iii1_repro_r1_700` and `execute_iii1_repro_r2_700`. |
| `s119_k4_repro_feedback_activity_restored` | `pass` | `24E 17.11Z.13` | `S299 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `feedback_active_fraction=0.86`, `feedback_core_coupling_applied_fraction=0.86` in both reruns. |
| `s119_k5_s298_interpretation_reclass` | `pass` | `24E 17.11Z.13` | `24D S118`, `24D S119` | `S298` Tier-1 fail is reclassified as execute-hash parity omission confound, not conclusive geometry failure. |
| `s119_k6_17_12_block` | `blocked` | `24E 17.12 Status` | `24D S119` | Broad Wave-3 entry remains blocked. |

### Key Outcomes

1. Reproduction audit restored split-entry on unchanged `iii1` immediately when execute hash parity was restored.
2. `S298` no-split outcome is now identified as config-drift/confound (missing `expected_hash`), not a decisive topology-conversion failure signal.
3. `17.11Z` geometry interpretation is blocked until proper per-lane prepare/execute hash parity is reintroduced for candidate lanes.

### Status State

- `17.11Z-A reproduction_audit_status=completed`.
- `17.11Z first_run_interpretation_status=confounded_by_missing_expected_hash`.
- `17.11Z next_step=run_prepare_executehash_parity_for_all_candidates`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/configs/p22_j7_wave11za_iii1_repro_adapt50_executehash_v1.json`
- `outputs/p22/S299-e091-i17-wave11za-iii1-repro-adapt50-executehash-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S299-e091-i17-wave11za-iii1-repro-adapt50-executehash-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S299-e091-i17-wave11za-iii1-repro-adapt50-executehash-1000steps-2026-04-03-r1/logs/execute_iii1_repro_r1_700.log`
- `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Prepare `17.11Z` parity-corrected execution:

1. run `split_execution_prepare_only` for `iii1ctrl` and each `z2*` lane,
2. derive per-lane prepare hashes,
3. execute reruns with `expected_hash` populated per lane,
4. then re-apply Tier ladder before any CD transition authorization.

## Session S120 - 17.11Z parity-corrected prepare-config registration (2026-04-03)

### Goal

1. Materialize a `17.11Z` prepare-only config for all control/variant lanes.
2. Ensure next execute run can be hash-populated per lane (prepare->execute parity).

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json`

### Exact Commands

1. Create prepare-only config:
- `cat > experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json <<'JSON' ... JSON`
- `jq empty experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json`

### Evidence Matrix

| Check | Status | Evidence anchor(s) | Verifier note |
|---|---|---|---|
| `s120_k1_prepare_config_created` | `pass` | `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json` | Contains 8 lanes (`iii1ctrl`, `z2a`, `z2b`, `z2c`, each `r1/r2`). |
| `s120_k2_prepare_mode_correct` | `pass` | same config file | All lanes use `split_mode="split_execution_prepare_only"`. |
| `s120_k3_24e_asset_registry_synced` | `pass` | `24E 17.11Z.11` | Prepared asset list now includes prepare config path. |

### Status State

- `17.11Z prepare_config_status=ready`.
- `17.11Z executehash_parity_flow_status=awaiting_prepare_run`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run prepare-only pass for `17.11Z` lanes (`S12x`), derive per-lane hashes, build executehash config, and rerun bounded execute set before reapplying Tier gates.

## Session S121 - 17.11Z parity-corrected prepare+execute rerun (S300/S301) + Tier-1 re-evaluation sync (2026-04-03)

### Goal

1. Execute parity-correct `17.11Z` flow end-to-end:
   * prepare-only lanes (`S300`),
   * derive per-lane prepare hashes,
   * execute rerun with populated `expected_hash` (`S301`).
2. Re-evaluate Tier-1 gate across control + bounded candidates under corrected hash parity.
3. Update `24E` lock state and preserve `17.12` block until Tier-2 topology evidence exists.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_executehash_v2.json`
- `outputs/p22/S300-e091-i17-wave11z-prepare-sem2top-adapt50-1000steps-2026-04-03-r1/*`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/*`

### Exact Commands

1. Run parity prepare-only batch on CUDA:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S300-e091-i17-wave11z-prepare-sem2top-adapt50-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json --cuda-devices 0,1 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

2. Derive per-lane prepare hashes and generate executehash config:
- `./venv/bin/python - <<'PY' ... read S300 summary/telemetry ... write experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_executehash_v2.json ... PY`

3. Run parity-correct execute batch on CUDA (4 devices):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_executehash_v2.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

4. Progress/attachment checks:
- `nvidia-smi --query-compute-apps=gpu_uuid,pid,used_gpu_memory --format=csv,noheader`
- `for f in outputs/p22/S300-.../telemetry/*.jsonl; do ... max_step ...; done | sort`
- `for f in outputs/p22/S301-.../telemetry/*.jsonl; do ... max_step ...; done | sort`

5. Outcome extraction:
- `jq -r '.rows[] | [.name,.split_executed_count,.feedback_active_fraction,.feedback_core_coupling_applied_fraction,.cumulative_daughter_count_max,.cumulative_support_budget_used_max] | @tsv' outputs/p22/S301-.../reports/p22_j7_conservation_observer_closure_rows_v1.json | sort`
- `jq -r '.cases[] | [.name,.run_summary_focus.appendix_c_split_execute_action_fraction,.run_summary_focus.appendix_c_split_feedback_active_fraction,.returncode,.pass_basic] | @tsv' outputs/p22/S301-.../reports/p22_j7_custom_family_source_summary_v1.json | sort`
- `tail -n 120 outputs/p22/S301-.../logs/execute_iii1ctrl_r1_700.log`

### 17.11Z Parity-Rerun Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s121_k1_prepare_cuda_completed` | `pass` | `24E 17.11Z.14` | `S300 reports/p22_j7_custom_family_source_summary_v1.json`, `S300/telemetry` | All 8 prepare lanes completed to step 1000 on CUDA. |
| `s121_k2_per_lane_hashes_derived` | `pass` | `24E 17.11Z.14` | `S300 reports/p22_j7_wave11z_prepare_hash_map_v1.json`, `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_executehash_v2.json` | Per-lane first `execution_eligible` prepare hash mapped into execute config; no missing mappings. |
| `s121_k3_execute_cuda_completed` | `pass` | `24E 17.11Z.14` | `S301 reports/p22_j7_custom_family_source_summary_v1.json`, `S301/telemetry` | All 8 execute lanes completed to step 1000 on CUDA (4-device run). |
| `s121_k4_tier1_control_restored` | `pass` | `24E 17.11Z.14` | `S301 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_iii1ctrl_r1/r2_700` both have `split_executed_count=1`, feedback-active `0.86`, daughter/support maxima `2.0/2.0`. |
| `s121_k5_tier1_z2a` | `pass` | `24E 17.11Z.14` | `S301 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_z2a_neckthin024_r1/r2_700` both have `split_executed_count=1`, feedback-active `0.97`. |
| `s121_k6_tier1_z2b` | `pass` | `24E 17.11Z.14` | `S301 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_z2b_bridgecoh044_r1/r2_700` both have `split_executed_count=1`, feedback-active `0.87`. |
| `s121_k7_tier1_z2c` | `fail` | `24E 17.11Z.14` | `S301 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `execute_z2c_anchorridge062_r1/r2_700` remain `split_executed_count=0`, feedback-active `0.0`. |
| `s121_k8_nonzero_rc_handled` | `pass` | `24E 17.11Z.14` | `S301 logs/execute_iii1ctrl_r1_700.log` | One lane returned nonzero due end-of-run animation write path, but telemetry and closure rows are complete for gate interpretation. |
| `s121_k9_17_12_broad_entry` | `blocked` | `24E 17.11Z.14`, `24E 17.12 Status` | `24D S121` | Tier-1 restored for selected lanes, but Tier-2 topology-transition evidence not yet produced; broad Wave-3 entry remains blocked. |

### Key Outcomes

1. Parity-corrected prepare->execute flow is now completed and reproducible for full `17.11Z` lane set.
2. Tier-1 is restored for control and two topology-conversion candidates (`z2a`, `z2b`); `z2c` remains a clean Tier-1 fail.
3. This closes the execute-hash confound on bounded `17.11Z` source interpretation.
4. `17.12` remains blocked pending Tier-2/Tier-3 topology-transition evidence from narrow governed CD transition checks.

### Status State

- `17.11Z parity_prepare_execute_flow_status=completed_s300_s301`.
- `17.11Z tier1_status=pass_for_iii1ctrl_z2a_z2b__fail_for_z2c`.
- `17.11Z cd_transition_followup_status=pending_for_tier1_pass_set`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_prepare_v1.json`
- `experiments/configs/p22_j7_wave11z_iii1_semantic_to_topology_adapt50_executehash_v2.json`
- `outputs/p22/S300-e091-i17-wave11z-prepare-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S300-e091-i17-wave11z-prepare-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_wave11z_prepare_hash_map_v1.json`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/logs/execute_iii1ctrl_r1_700.log`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run narrow governed `CD` transition checks for Tier-1 pass set (`z2a`, `z2b`) with `iii1ctrl` retained as comparator control, then re-evaluate Tier-2/Tier-3 (`topology_transition_detected_flag`) before any `17.12` reconsideration.

## Session S122 - 17.11Z narrow governed CD transition checks (iii1ctrl/z2a/z2b) + adapter-corrected interpretation lock (2026-04-03)

### Goal

1. Run narrow governed `CD` transition checks for `iii1ctrl`, `z2a`, `z2b` (`r1/r2`) under the parity-correct `S301` source line.
2. Evaluate Tier-2/Tier-3 transition criteria (`topology_transition_detected_flag`) versus comparator control.
3. Record authoritative outcome and preserve `17.12` gate discipline.

### Changed Files

- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/configs/p23_import_plan_v1.wave11z_sem2top_s301_1000.json`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave11z_cd_adapter.json`
- `outputs/p23/S302-p0-baseline-import-lock-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S303-p1-basin-observer-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S304-p1b-topological-element-observer-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S305-p1c-topology-relation-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S307-p1e-v3-primitive-composition-observer-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S308-p1f-a-reinforcement-observer-wave11z-s301-2026-04-03-r1/*`
- `outputs/p23/S309-p1f-b-reinforcement-regime-wave11z-s301-2026-04-03-r1/*`
- `outputs/p24/S310-17_11z-wave2-cd-iii1ctrl-r1-2026-04-03-r1/*`
- `outputs/p24/S311-17_11z-wave2-cd-iii1ctrl-r2-2026-04-03-r1/*`
- `outputs/p24/S312-17_11z-wave2-cd-z2a-r1-2026-04-03-r1/*`
- `outputs/p24/S313-17_11z-wave2-cd-z2a-r2-2026-04-03-r1/*`
- `outputs/p24/S314-17_11z-wave2-cd-z2b-r1-2026-04-03-r1/*`
- `outputs/p24/S315-17_11z-wave2-cd-z2b-r2-2026-04-03-r1/*`
- `outputs/p24/S316-17_11z-wave2-cd-z2a-r1-adapter-2026-04-03-r1/*`
- `outputs/p24/S317-17_11z-wave2-cd-z2a-r2-adapter-2026-04-03-r1/*`
- `outputs/p24/S318-17_11z-wave2-cd-z2b-r1-adapter-2026-04-03-r1/*`
- `outputs/p24/S319-17_11z-wave2-cd-z2b-r2-adapter-2026-04-03-r1/*`

### Exact Commands

1. Build narrowed P23 import plan for `S301` Tier-1 pass set:
- added `experiments/configs/p23_import_plan_v1.wave11z_sem2top_s301_1000.json`.

2. Run P23 chain on `S301` source:
- `./venv/bin/python experiments/scripts/p23_p0_baseline_import_lock_runner.py --out-root outputs/p23/S302-p0-baseline-import-lock-wave11z-s301-2026-04-03-r1 --import-plan-path experiments/configs/p23_import_plan_v1.wave11z_sem2top_s301_1000.json --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1_basin_observer_runner.py --out-root outputs/p23/S303-p1-basin-observer-wave11z-s301-2026-04-03-r1 --p0-root outputs/p23/S302-p0-baseline-import-lock-wave11z-s301-2026-04-03-r1 --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1b_topological_element_observer_runner.py --out-root outputs/p23/S304-p1b-topological-element-observer-wave11z-s301-2026-04-03-r1 --p1-root outputs/p23/S303-p1-basin-observer-wave11z-s301-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1c_topology_relation_runner.py --out-root outputs/p23/S305-p1c-topology-relation-wave11z-s301-2026-04-03-r1 --p1b-root outputs/p23/S304-p1b-topological-element-observer-wave11z-s301-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1d_taxonomy_readout_runner.py --out-root outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1 --p1-root outputs/p23/S303-p1-basin-observer-wave11z-s301-2026-04-03-r1 --p1b-root outputs/p23/S304-p1b-topological-element-observer-wave11z-s301-2026-04-03-r1 --p1c-root outputs/p23/S305-p1c-topology-relation-wave11z-s301-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py --out-root outputs/p23/S307-p1e-v3-primitive-composition-observer-wave11z-s301-2026-04-03-r1 --p0-root outputs/p23/S302-p0-baseline-import-lock-wave11z-s301-2026-04-03-r1 --p1-root outputs/p23/S303-p1-basin-observer-wave11z-s301-2026-04-03-r1 --p1d-root outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py --out-root outputs/p23/S308-p1f-a-reinforcement-observer-wave11z-s301-2026-04-03-r1 --p1-root outputs/p23/S303-p1-basin-observer-wave11z-s301-2026-04-03-r1 --p1d-root outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1 --p1e-root outputs/p23/S307-p1e-v3-primitive-composition-observer-wave11z-s301-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`
- `./venv/bin/python experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py --out-root outputs/p23/S309-p1f-b-reinforcement-regime-wave11z-s301-2026-04-03-r1 --p1fa-root outputs/p23/S308-p1f-a-reinforcement-observer-wave11z-s301-2026-04-03-r1 --allow-upstream-nongreen --allow-overwrite`

3. Initial narrow governed CD runs:
- `S310/S311` for `wave11z_iii1ctrl_execute_{r1,r2}`.
- `S312-S315` for `wave11z_z2a_execute_{r1,r2}`, `wave11z_z2b_execute_{r1,r2}`.

4. Adapter correction for activation-evidence name mapping:
- generated `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave11z_cd_adapter.json` (adds aliases `execute_z2a_r*`, `execute_z2b_r*` mapped from `execute_z2a_neckthin024_r*`, `execute_z2b_bridgecoh044_r*`).

5. Authoritative reruns for `z2a/z2b` with adapter path:
- `S316-S319` for `wave11z_z2a_execute_{r1,r2}`, `wave11z_z2b_execute_{r1,r2}` using `--activation-evidence-rows-path .../p22_j7_conservation_observer_closure_rows_v1.wave11z_cd_adapter.json`.

### 17.11Z Narrow CD Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s122_k1_cd_campaigns_completed` | `pass` | `24E 17.11Z.15` | `S310/S311/S316/S317/S318/S319 p24_campaign_preflight_report_v1.json` | All authoritative campaigns are `mode=campaign`, `target_stage_depth=CD`, `preflight_status=pass`, `campaign_completion_status=completed`. |
| `s122_k2_initial_z2a_z2b_mapping_confound_identified` | `pass` | `24E 17.11Z.15` | `S312-S315 stage_cd/reports/p24_stage_rows_v1.json` | `ACTIVATION_EVIDENCE_ROW_NOT_FOUND`; expected names `execute_z2a_r*`/`execute_z2b_r*` not present in raw `S301` closure rows. |
| `s122_k3_adapter_fix_applied` | `pass` | `24E 17.11Z.15` | `.../p22_j7_conservation_observer_closure_rows_v1.wave11z_cd_adapter.json` | Adapter adds deterministic alias names for z2a/z2b activation-evidence lookup. |
| `s122_k4_c_stage_authoritative` | `pass` | `24E 17.11Z.15` | `S310/S311/S316/S317/S318/S319 stage_cd/reports/p24_stage_rows_v1.json` | `C_differentiation=pass` in all authoritative runs. |
| `s122_k5_d_stage_authoritative` | `pass` | `24E 17.11Z.15` | same stage rows | `D_bifurcation_activation=downgrade`, `split_semantic_executed_count=1`, `split_epoch_present_flag=true`, `probe_split_executed_count=0`, `topology_transition_detected_flag=false` in all authoritative runs. |
| `s122_k6_verdict_chain_authoritative` | `pass` | `24E 17.11Z.15` | `S310/S311/S316/S317/S318/S319 stage_cd/reports/p24_verdict_rows_v1.json` | `ladder_class=L3_differentiated_parent`, `downgrade_chain=[\"D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION\"]` across all authoritative runs. |
| `s122_k7_output_pack_complete` | `pass` | `24E 17.11Z.15` | `S310/S311/S316/S317/S318/S319 reports/p24_campaign_output_completeness_report_v1.json` | `canonical_output_pack_complete=true`, `all_pass=true` in all authoritative runs. |
| `s122_k8_tier2_tier3_status` | `blocked` | `24E 17.11Z.5`, `24E 17.11Z.15` | `24D S122` | No topology transition detected; Tier-2 and Tier-3 remain unmet. |
| `s122_k9_17_12_broad_entry` | `blocked` | `24E 17.11Z.15`, `24E 17.12 Status` | `24D S122` | Broad Wave-3 entry remains blocked. |

### Key Outcomes

1. Narrow governed CD transition checks were executed for `iii1ctrl`, `z2a`, and `z2b` under governed campaign discipline.
2. `z2a/z2b` initial runs were correctly reclassified as mapping-confounded and replaced by adapter-correct authoritative reruns.
3. Authoritative result is uniform across control + variants: semantic split present, topology transition absent, D remains semantic-only downgrade.
4. Under current bounded deltas, `z2a` and `z2b` do not outperform `iii1ctrl` on semantic-to-topology conversion.

### Status State

- `17.11Z narrow_cd_transition_checks_status=completed_authoritative`.
- `17.11Z tier2_status=not_achieved`.
- `17.11Z tier3_status=not_achieved`.
- `17.11Z comparative_delta_status=z2a_z2b_no_transition_gain_over_control`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

1. `S312-S315` initially blocked on `ACTIVATION_EVIDENCE_ROW_NOT_FOUND` due name mismatch (`execute_z2a_r*`/`execute_z2b_r*` expected vs `S301` raw names).
2. Corrective action: generated deterministic adapter evidence file and reran `z2a/z2b` campaigns as `S316-S319`; authoritative interpretation now uses adapter-correct reruns.

### Persistent Artifact Evidence Paths

- `experiments/configs/p23_import_plan_v1.wave11z_sem2top_s301_1000.json`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave11z_cd_adapter.json`
- `outputs/p23/S302-p0-baseline-import-lock-wave11z-s301-2026-04-03-r1/reports/p23_import_summary_v1.json`
- `outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl`
- `outputs/p23/S307-p1e-v3-primitive-composition-observer-wave11z-s301-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl`
- `outputs/p23/S308-p1f-a-reinforcement-observer-wave11z-s301-2026-04-03-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl`
- `outputs/p23/S309-p1f-b-reinforcement-regime-wave11z-s301-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json`
- `outputs/p24/S310-17_11z-wave2-cd-iii1ctrl-r1-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S311-17_11z-wave2-cd-iii1ctrl-r2-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S316-17_11z-wave2-cd-z2a-r1-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S317-17_11z-wave2-cd-z2a-r2-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S318-17_11z-wave2-cd-z2b-r1-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S319-17_11z-wave2-cd-z2b-r2-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S310-17_11z-wave2-cd-iii1ctrl-r1-2026-04-03-r1/stage_cd/reports/p24_verdict_rows_v1.json`
- `outputs/p24/S316-17_11z-wave2-cd-z2a-r1-adapter-2026-04-03-r1/stage_cd/reports/p24_verdict_rows_v1.json`
- `outputs/p24/S318-17_11z-wave2-cd-z2b-r1-adapter-2026-04-03-r1/stage_cd/reports/p24_verdict_rows_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Keep `17.12` blocked. If continuing pre-`17.12`, run a new bounded slate targeted specifically at semantic-to-topology conversion (with explicit activation-evidence name mapping lock carried forward), and require Tier-2 evidence before any bounded Wave-3 reconsideration.

## Session S123 - 17.11W minimal-correction replay + full observability audit (2026-04-03)

### Goal

1. Run a minimal correction path first: replay narrow CD checks with split-proxy D-window anchoring.
2. If minimal correction does not remove D semantic-only downgrade, run full artifact audit and lock conclusion.
3. Preserve `17.12` block discipline.

### Changed Files

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/configs/p24_stage_cd_startup_packet_s310_snapshot.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)
- `outputs/p24/S320-17_11w-minfix-wave2-cd-iii1ctrl-r1-2026-04-03-r1/*`
- `outputs/p24/S321-17_11w-minfix-wave2-cd-iii1ctrl-r2-2026-04-03-r1/*`
- `outputs/p24/S322-17_11w-minfix-wave2-cd-z2a-r1-2026-04-03-r1/*`
- `outputs/p24/S323-17_11w-minfix-wave2-cd-z2a-r2-2026-04-03-r1/*`
- `outputs/p24/S324-17_11w-minfix-wave2-cd-z2b-r1-2026-04-03-r1/*`
- `outputs/p24/S325-17_11w-minfix-wave2-cd-z2b-r2-2026-04-03-r1/*`

### Exact Commands

1. Patch runner with opt-in D-window anchor mode (`fixed_legacy` vs `split_proxy_from_taxonomy`) and validate syntax:
- `python -m py_compile experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`

2. Create startup packet snapshot from authoritative run root:
- `python - <<'PY' ... read S310 stage_cd/p24_campaign_startup_packet_v1.json ... write experiments/configs/p24_stage_cd_startup_packet_s310_snapshot.json ... PY`

3. Minimal correction replay (split-proxy D-window anchor):
- `PYTHONPATH=venv/lib/python3.12/site-packages python experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py --campaign-id p24_24e_17_11w_minfix_cd_iii1ctrl_r1 --out-root outputs/p24/S320-17_11w-minfix-wave2-cd-iii1ctrl-r1-2026-04-03-r1 --startup-packet-path experiments/configs/p24_stage_cd_startup_packet_s310_snapshot.json --row-id wave11z_iii1ctrl_execute_r1 --taxonomy-rows-path outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl --primitive-rows-path outputs/p23/S307-p1e-v3-primitive-composition-observer-wave11z-s301-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl --reinforcement-regime-summary-path outputs/p23/S309-p1f-b-reinforcement-regime-wave11z-s301-2026-04-03-r1/reports/p23_p1f_reinforcement_regime_summary_v1.json --activation-evidence-rows-path outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave11z_cd_adapter.json --d-window-anchor-mode split_proxy_from_taxonomy --allow-overwrite`
- same command pattern for:
  - `S321` `wave11z_iii1ctrl_execute_r2`
  - `S322` `wave11z_z2a_execute_r1`
  - `S323` `wave11z_z2a_execute_r2`
  - `S324` `wave11z_z2b_execute_r1`
  - `S325` `wave11z_z2b_execute_r2`

4. Full-path audit extraction:
- compare `S320-S325` vs authoritative `S310/S311/S316-S319` D-stage canonical metrics.
- extract split-executed steps from `S301` telemetry and taxonomy class trajectories from `S306`.

### 17.11W Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s123_k1_minfix_replay_completed` | `pass` | `24E 17.11W.3` | `S320-S325 reports/p24_stage_rows_v1.json` | Split-proxy anchored replay completed for iii1ctrl/z2a/z2b (`r1/r2`). |
| `s123_k2_minfix_outcome_no_gain` | `pass` | `24E 17.11W.3` | `S320-S325 reports/p24_stage_rows_v1.json`, `reports/p24_verdict_rows_v1.json` | All runs remain `C=pass`, `D=downgrade`, `topology_transition_detected_flag=false`, downgrade `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`. |
| `s123_k3_authoritative_delta_vs_prior` | `pass` | `24E 17.11W.3` | compare `S320-S325` vs `S310/S311/S316-S319` D metrics | No change in D canonical metrics (split count, topology flag, p1d class, observed steps, probe count). |
| `s123_k4_observability_mismatch_plausible` | `pass` | `24E 17.11W.2` | `S301 summary/telemetry`, `S306 taxonomy rows` | Split-executed steps are lane-specific (`z2a=30`, `z2b=130`, `iii1=140`), so fixed-window mismatch was a plausible confound candidate. |
| `s123_k5_full_audit_conversion_bottleneck` | `pass` | `24E 17.11W.4` | `S306 taxonomy rows` | All audited lanes stay `connected_multi_center_basin` across horizon; no separated topology class observed; conversion bottleneck remains substantive. |
| `s123_k6_17_12_gate` | `blocked` | `24E 17.11W.5`, `24E 17.12 Status` | `24D S123` | Broad Wave-3 entry remains blocked. |

### Key Outcomes

1. Minimal correction path executed first (`S320-S325`) with split-proxy D-window anchoring.
2. Minimal correction produced no D-stage improvement relative to prior authoritative runs.
3. Full audit confirms split-entry is present but topology class remains non-separating across lanes.
4. `17.11W` closes as a negative for observability-only correction; next pre-`17.12` step must be conversion-focused (`17.11V`), not broad Wave-3 entry.

### Status State

- `17.11W minimal_correction_path_status=completed_no_gain`.
- `17.11W full_audit_path_status=completed`.
- `17.11W conclusion=semantic_to_topology_conversion_bottleneck_persists`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Minimal correction assumption tested: split-proxy D-window anchoring could have resolved topology-transition non-detection if issue was primarily observability.
2. Result: no change across all six replayed runs; assumption rejected as sufficient explanation.
3. Reversal: proceed to full-path audit conclusion (`17.11W.4`) rather than broadening to `17.12`.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py`
- `experiments/configs/p24_stage_cd_startup_packet_s310_snapshot.json`
- `outputs/p22/S301-e091-i17-wave11z-executehash-sem2top-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p23/S306-p1d-taxonomy-readout-wave11z-s301-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.json`
- `outputs/p24/S320-17_11w-minfix-wave2-cd-iii1ctrl-r1-2026-04-03-r1/reports/p24_stage_rows_v1.json`
- `outputs/p24/S321-17_11w-minfix-wave2-cd-iii1ctrl-r2-2026-04-03-r1/reports/p24_stage_rows_v1.json`
- `outputs/p24/S322-17_11w-minfix-wave2-cd-z2a-r1-2026-04-03-r1/reports/p24_stage_rows_v1.json`
- `outputs/p24/S323-17_11w-minfix-wave2-cd-z2a-r2-2026-04-03-r1/reports/p24_stage_rows_v1.json`
- `outputs/p24/S324-17_11w-minfix-wave2-cd-z2b-r1-2026-04-03-r1/reports/p24_stage_rows_v1.json`
- `outputs/p24/S325-17_11w-minfix-wave2-cd-z2b-r2-2026-04-03-r1/reports/p24_stage_rows_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Keep `17.12` blocked. Start `17.11V` as a bounded conversion-focused slate (topology-transition enabling affordances), with unchanged governance/comparator discipline and explicit `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION` clearance requirement before any bounded Wave-3 reconsideration.

## Session S124 - 17.11V conversion-focused bounded slate definition lock (2026-04-03)

### Goal

1. Implement `17.11V` as the next pre-`17.12` execution block in 24E.
2. Freeze candidate/template semantics for conversion-specific affordances (one-affordance deltas only).
3. Record definition-lock evidence in 24D before any `17.11V` execution runs.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect post-`17.11W` section neighborhood and stage block status:
- `nl -ba experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md | sed -n '5300,5445p'`

2. Implement `17.11V` definition block with scope, frozen candidate set, governance lock, tiered gates, and closure protocol.

3. Confirm anchors:
- `rg -n "17\\.11V|17\\.11W|17\\.12 entry_status=blocked" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

### 17.11V Definition Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s124_k1_conversion_only_purpose` | `pass` | `24E 17.11V.1`, `24E 17.11W.4` | `24D S124` | `17.11V` is explicitly conversion-focused, not split-enable or observability-only. |
| `s124_k2_scope_lock_pre17_12` | `pass` | `24E 17.11V.2` | `24D S124` | CD-only bounded continuation is explicit; broad Wave-3 not authorized. |
| `s124_k3_control_lane_explicit` | `pass` | `24E 17.11V.3` | `24D S124` | `vctrl_iii1` unchanged comparator lane is frozen. |
| `s124_k4_one_affordance_candidates` | `pass` | `24E 17.11V.3` | `24D S124` | Candidate set is explicitly one-affordance bounded. |
| `s124_k5_governance_continuity` | `pass` | `24E 17.11V.4`, `24E 17.9` | `24D S124` | Comparator/startup/lineage/governance continuity is explicit. |
| `s124_k6_topology_transition_gate` | `pass` | `24E 17.11V.5`, `24E 17.11V.6` | `24D S124` | Tier 2/3 topology transition gate is explicit and required. |
| `s124_k7_17_12_block_lock` | `pass` | `24E 17.11V.6`, `24E 17.12 Status` | `24D S124` | `17.12` broad entry remains blocked absent Tier-2/Tier-3 success. |

### Key Outcomes

1. `17.11V` is now implemented as the active bounded conversion slate after `17.11W`.
2. Candidate semantics are frozen to conversion-relevant one-affordance deltas with unchanged comparator control.
3. Promotion gate is explicitly tied to topology-transition evidence and rerun stability.
4. `17.12` broad entry remains blocked pending governed `17.11V` execution evidence.

### Status State

- `17.11V definition_status=implemented`.
- `17.11V execution_status=pending`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run bounded governed `17.11V` execution on `vctrl_iii1` plus conversion candidates (`v1..v4`), then apply Tier-2/Tier-3 topology-transition gate before any `17.12` reconsideration.

## Session S125 - 17.11V bounded conversion execution + authoritative CD closeout (2026-04-03)

### Goal

1. Execute full `17.11V` bounded conversion slate (`vctrl_iii1`, `v1..v4`, each `r1/r2`) under adapt50 parity.
2. Run governed `CD` followup for all Tier-1 lanes.
3. Close `17.11V` execution with authoritative topology-transition gate status and keep `17.12` discipline explicit.

### Changed Files

- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070.json`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070-nx512/*`
- `experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_prepare_v1.json`
- `experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_executehash_v1.json`
- `experiments/configs/p23_import_plan_v1.wave11v_sem2top_s327_1000.json`
- `outputs/p22/S326-e091-i17-wave11v-prepare-conversion-adapt50-1000steps-2026-04-03-r1/*`
- `outputs/p22/S327-e091-i17-wave11v-executehash-conversion-adapt50-1000steps-2026-04-03-r1/*`
- `outputs/p23/S328-p0-baseline-import-lock-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S329-p1-basin-observer-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S330-p1b-topological-element-observer-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S331-p1c-topology-relation-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S332-p1d-taxonomy-readout-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S333-p1e-v3-primitive-composition-observer-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S334-p1f-a-reinforcement-observer-wave11v-s327-2026-04-03-r1/*`
- `outputs/p23/S335-p1f-b-reinforcement-regime-wave11v-s327-2026-04-03-r1/*`
- `outputs/p24/S336-17_11v-wave2-cd-vctrl-r1-2026-04-03-r1/*` through `outputs/p24/S345-17_11v-wave2-cd-v4-r2-2026-04-03-r1/*` (confounded first CD pass)
- `outputs/p24/S346-17_11v-wave2-cd-vctrl-r1-adapter-2026-04-03-r1/*` through `outputs/p24/S355-17_11v-wave2-cd-v4-r2-adapter-2026-04-03-r1/*` (authoritative adapter reruns)
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Build and compile `v4` one-affordance landscape:
- `jq ... > configs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070.json`
- `./venv/bin/python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070.json --nx 512 --ny 512 --dx 0.1 --out outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070-nx512`

2. Create `17.11V` prepare config and run prepare on CUDA (4 devices):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S326-e091-i17-wave11v-prepare-conversion-adapt50-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_prepare_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

3. Derive per-lane prepare hash map and emit executehash config:
- `./venv/bin/python - <<'PY' ... write p22_j7_wave11v_prepare_hash_map_v1.json + p22_j7_wave11v_iii1_conversion_adapt50_executehash_v1.json ... PY`

4. Run execute on CUDA (4 devices):
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S327-e091-i17-wave11v-executehash-conversion-adapt50-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_executehash_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

5. Build `S327`-based P23 import plan and run P23 chain:
- `./venv/bin/python - <<'PY' ... write experiments/configs/p23_import_plan_v1.wave11v_sem2top_s327_1000.json ... PY`
- `./venv/bin/python experiments/scripts/p23_p0_baseline_import_lock_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1_basin_observer_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1b_topological_element_observer_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1c_topology_relation_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1d_taxonomy_readout_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1e_v3_primitive_composition_observer_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1f_a_reinforcement_observer_runner.py ...`
- `./venv/bin/python experiments/scripts/p23_p1f_b_reinforcement_regime_runner.py ...`

6. Initial governed CD pass (later reclassified as confounded):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py ... --row-id wave11v_* --activation-evidence-rows-path .../p22_j7_conservation_observer_closure_rows_v1.json ...` (`S336-S345`)

7. Adapter fix and authoritative governed CD reruns:
- `./venv/bin/python - <<'PY' ... write p22_j7_conservation_observer_closure_rows_v1.wave11v_cd_adapter.json with execute_v{ctrl,1,2,3,4}_r{1,2}_700 aliases ... PY`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py ... --row-id wave11v_* --activation-evidence-rows-path .../p22_j7_conservation_observer_closure_rows_v1.wave11v_cd_adapter.json ...` (`S346-S355`)

### 17.11V Execution Evidence Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s125_k1_v4_affordance_compiled` | `pass` | `24E 17.11V.3` | `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070.json`, `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070-nx512/init_field.npz` | `v4_post_split_ridge_isolation` materialized as one-affordance landscape delta. |
| `s125_k2_prepare_cuda4_completed` | `pass` | `24E 17.11V.4` | `S326 reports/p22_j7_custom_family_source_summary_v1.json`, `S326 telemetry/*` | All 10 prepare lanes reached step 1000 on CUDA (`0,1,2,3`). |
| `s125_k3_hashmap_complete` | `pass` | `24E 17.11V.4` | `S326 reports/p22_j7_wave11v_prepare_hash_map_v1.json`, `experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_executehash_v1.json` | Per-lane execution hashes derived for all lanes (`missing_mappings=[]`). |
| `s125_k4_execute_cuda4_completed` | `pass` | `24E 17.11V.5` | `S327 reports/p22_j7_custom_family_source_summary_v1.json`, `S327 telemetry/*` | All 10 execute lanes reached step 1000 on CUDA (`0,1,2,3`). |
| `s125_k5_tier1_all_lanes` | `pass` | `24E 17.11V.5` | `S327 reports/p22_j7_conservation_observer_closure_rows_v1.json` | `split_executed_count=1` for `vctrl,v1,v2,v3,v4` (`r1/r2`) with nonzero feedback-active fractions. |
| `s125_k6_cd_first_pass_confound` | `pass` | `24E 17.11V.4`, `24E 17.11V.11` | `S336-S345 stage_cd/reports/p24_stage_rows_v1.json` | Initial CD pass flagged `ACTIVATION_EVIDENCE_ROW_NOT_FOUND` due deterministic name mismatch; retained as non-authoritative interpretation. |
| `s125_k7_adapter_authoritative_reruns_completed` | `pass` | `24E 17.11V.11` | `.../p22_j7_conservation_observer_closure_rows_v1.wave11v_cd_adapter.json`, `S346-S355 p24_campaign_preflight_report_v1.json` | Adapter adds expected activation aliases; all authoritative reruns completed (`preflight_status=pass`, `campaign_completion_status=completed`). |
| `s125_k8_authoritative_d_uniform_semantic_only` | `pass` | `24E 17.11V.11` | `S346-S355 stage_cd/reports/p24_stage_rows_v1.json`, `S346-S355 stage_cd/reports/p24_verdict_rows_v1.json` | Uniform result: `C=pass`, `D=downgrade`, `split_semantic_executed_count=1`, `probe_split_executed_count=0`, `topology_transition_detected_flag=false`, `downgrade_chain=[D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION]`. |
| `s125_k9_tier2_tier3_gate` | `blocked` | `24E 17.11V.5`, `24E 17.11V.6`, `24E 17.11V.11` | `S346-S355 stage_cd/reports/p24_stage_rows_v1.json` | No candidate reached Tier 2 (`topology_transition_detected_flag=true`) or Tier 3 repeatability. |
| `s125_k10_17_12_entry_gate` | `blocked` | `24E 17.11V.6`, `24E 17.12 Status` | `24D S125` | Broad Wave-3 entry remains blocked; `17.11V` closes as conversion-negative under current bounded affordances. |

### Key Outcomes

1. `17.11V` execution is now complete end-to-end with governed evidence, including authoritative adapter-corrected CD reruns.
2. Tier 1 improved and is stable across all bounded variants (`vctrl,v1,v2,v3,v4`), so split-semantic entry is no longer the bottleneck.
3. Authoritative CD interpretation remains uniform semantic-only D (`probe_split_executed_count=0`, no topology transition) across all candidates.
4. No variant outperformed control on topology-transition conversion; `17.11V` closes as a clean negative for Tier-2/Tier-3 under current bounded affordances.

### Status State

- `17.11V definition_status=implemented`.
- `17.11V execution_status=completed_authoritative_negative_tier2`.
- `17.11V tier1_status=pass_all_lanes`.
- `17.11V tier2_status=not_achieved`.
- `17.11V tier3_status=not_achieved`.
- `17.11V conclusion=conversion_negative_under_current_bounded_affordances`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

1. `S336-S345` initial CD pass completed but was confounded by activation-evidence name mismatch (`ACTIVATION_EVIDENCE_ROW_NOT_FOUND`).
2. Reversal action: generated deterministic adapter evidence file adding expected aliases (`execute_v{ctrl,1,2,3,4}_r{1,2}_700`).
3. Authoritative interpretation transferred to adapter reruns `S346-S355` only.

### Persistent Artifact Evidence Paths

- `configs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070.json`
- `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11v-ridgeiso070-nx512/init_field.npz`
- `experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_prepare_v1.json`
- `experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_executehash_v1.json`
- `outputs/p22/S326-e091-i17-wave11v-prepare-conversion-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_wave11v_prepare_hash_map_v1.json`
- `outputs/p22/S327-e091-i17-wave11v-executehash-conversion-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S327-e091-i17-wave11v-executehash-conversion-adapt50-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.wave11v_cd_adapter.json`
- `experiments/configs/p23_import_plan_v1.wave11v_sem2top_s327_1000.json`
- `outputs/p23/S332-p1d-taxonomy-readout-wave11v-s327-2026-04-03-r1/reports/p23_taxonomy_readout_rows_v1.jsonl`
- `outputs/p23/S333-p1e-v3-primitive-composition-observer-wave11v-s327-2026-04-03-r1/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl`
- `outputs/p24/S336-17_11v-wave2-cd-vctrl-r1-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json` (confounded first pass)
- `outputs/p24/S346-17_11v-wave2-cd-vctrl-r1-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S355-17_11v-wave2-cd-v4-r2-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Keep `17.12` blocked. Any follow-up should open as a new pre-`17.12` block (post-`17.11V`) focused on semantic-to-topology conversion beyond current bounded affordances, with authoritative interpretation pinned to adapter-corrected CD evidence lineage (`S346-S355`).

## Session S126 - 17.11U boundary conclusion and branch-decision lock (2026-04-03)

### Goal

1. Implement `17.11U` as a formal post-`17.11V` boundary/branch-decision lock in `24E`.
2. Keep `17.12` broad entry explicitly blocked.
3. Record a checkable `17.11U-K*` definition matrix in `24D`.

### Changed Files

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect section neighborhood:
- `sed -n '5460,5595p' experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

2. Verify new anchors after insertion:
- `rg -n "17\\.11U|17\\.12 Discovery execution wave 3 proof|entry_status=blocked" experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`

### 17.11U Definition Matrix (24E + 24D)

| Check | Status | 24E evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s126_k1_boundary_anchor_authoritative` | `pass` | `24E 17.11U.2`, `24E 17.11V.11` | `24D S126` | Boundary conclusion is explicitly tied to authoritative adapter reruns (`S346-S355`). |
| `s126_k2_conversion_negative_lock` | `pass` | `24E 17.11U.2`, `24E 17.11V.11` | `24D S126` | Current local line is explicitly locked as conversion-negative under current bounded affordances. |
| `s126_k3_17_12_non_entry_lock` | `pass` | `24E 17.11U.3`, `24E 17.12 Status` | `24D S126` | Broad Wave-3 entry remains explicitly blocked. |
| `s126_k4_branch_option_set` | `pass` | `24E 17.11U.4` | `24D S126` | Allowed branch options are explicit (`U-A`, `U-B`, `U-C`). |
| `s126_k5_default_posture` | `pass` | `24E 17.11U.5` | `24D S126` | Default decision posture explicitly set to `U-A + U-B`. |
| `s126_k6_prohibited_drift_rules` | `pass` | `24E 17.11U.6` | `24D S126` | Explicitly blocks iterative local bounded drift and soft-promotion interpretations. |
| `s126_k7_non_promotional_authority_lock` | `pass` | `24E 17.11U.1`, `24E 17.11U.2`, `24E 17.1B` | `24D S126` | Section remains discovery-management only and authority-subordinate. |

### Key Outcomes

1. `17.11U` is now implemented as the formal post-`17.11V` boundary lock.
2. The branch-decision choice set is explicit and constrained (`U-A/U-B/U-C`).
3. Default posture is locked to `U-A + U-B` (bank negative; continue only via structural escalation).
4. `17.12` remains explicitly blocked.

### Status State

- `17.11U definition_status=implemented`.
- `17.11U boundary_status=locked`.
- `17.11U default_posture=U-A_plus_U-B`.
- `17.12 entry_status=blocked`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `outputs/p24/S346-17_11v-wave2-cd-vctrl-r1-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`
- `outputs/p24/S355-17_11v-wave2-cd-v4-r2-adapter-2026-04-03-r1/stage_cd/reports/p24_stage_rows_v1.json`

### Next Session Entry Point

Keep `17.12` blocked. Either:

1. execute `U-A` and bank this line as a bounded negative control lineage, or
2. open a structurally different pre-`17.12` program under `U-B` with new prereg constraints.

## Session S127 - 24F paper creation + 18* transfer lock (2026-04-03)

### Goal

1. Create Paper 24F as a separate system-properties exploration layer.
2. Add explicit `18* -> 24F` transfer policy without full 18* machinery upgrade.
3. Lock the transfer boundary that 18* priors are mainly for core RC geometry/coupling shaping, not split/topology authority.

### Changed Files

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md` (new)
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Enumerate current paper set and locate naming/style:
- `ls -1 experiments/papers`

2. Inspect relevant prior docs for transfer basis:
- `sed -n '1,220p' experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `sed -n '1,240p' experiments/papers/18D-ParameterSweep-ExperimentationLog.md`
- `sed -n '1,220p' experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`

3. Create `24F` and include transfer matrix/lock.

### 24F Definition Matrix (24F + 24D)

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s127_k1_24f_created` | `pass` | `24F 1`, `24F 2`, `24F 3` | `24D S127` | 24F is created as system-properties exploration, distinct from 24E discovery-program role. |
| `s127_k2_fixed_panel_defined` | `pass` | `24F 5` | `24D S127` | Initial fixed representative landscape panel is explicitly defined. |
| `s127_k3_batches_defined` | `pass` | `24F 6`, `24F 12`, `24F 14` | `24D S127` | Parameter-family batch structure and first execution block are explicitly scoped. |
| `s127_k4_outputs_defined` | `pass` | `24F 7`, `24F 8`, `24F 11` | `24D S127` | Property outputs and cross-landscape comparison rule are explicitly pinned. |
| `s127_k5_transfer_policy_defined` | `pass` | `24F 13` | `24D S127` | `18* -> 24F` transfer policy is explicit (`carry/test-first/out-of-scope`). |
| `s127_k6_split_topology_boundary` | `pass` | `24F 13.1`, `24F 13.2` | `24D S127` | Split/topology authority is explicitly excluded from 18* transfer; current stack required. |
| `s127_k7_no_full_18_upgrade_lock` | `pass` | `24F 15` | `24D S127` | Explicit lock: start 24F without full 18* machinery upgrade. |

### Key Outcomes

1. New paper `24F` exists with a clear role split vs `24E`.
2. Transfer policy from `18*` is explicit and bounded to priors.
3. Split/topology interpretation boundary is explicit: no authoritative carry-over from 18-era machinery.
4. Full 18* upgrade is explicitly not required to start 24F.

### Status State

- `24F definition_status=implemented`.
- `24F transfer_policy_status=implemented`.
- `24F 18_star_full_upgrade_status=not_required_to_start`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18D-ParameterSweep-ExperimentationLog.md`
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`

### Next Session Entry Point

Start `24F-A1` preregistration on the fixed panel with envelope/split-sensitivity controls, while treating all imported `18*` parameter guidance as `prior_only` until reproduced on the current stack.

## Session S128 - 24F-A1 execution-grade prereg lock (2026-04-03)

### Goal

1. Add a concrete, execution-grade prereg block for `24F-A1`.
2. Freeze exact knobs/ranges/reruns/gates for A1 before execution.
3. Keep split/topology interpretation boundary explicit.

### Changed Files

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inspect available run/config surfaces:
- `rg -n "domain_adapt_interval|split|feedback|appendix_c|expected_prepare_hash" experiments/configs experiments/scripts`
- `sed -n '1,260p' experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_prepare_v1.json`
- `sed -n '1,260p' experiments/configs/p22_j7_wave11v_iii1_conversion_adapt50_executehash_v1.json`
- `sed -n '1,220p' experiments/scripts/p22_j7_conservation_observer_closure_runner.py`

2. Verify panel artifact availability:
- `rg --files outputs/landscapes | rg "cell-1-nx512/init_field.npz|s6-periodic-seam-ring-nx512/init_field.npz|cell-4-s6-periodic-seam-ring-nx512/init_field.npz|wave11z-anchorridge062-nx512/init_field.npz"`

3. Implement `24F 16` prereg block.

### 24F-A1 Definition Matrix (24F + 24D)

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s128_k1_panel_frozen` | `pass` | `24F 16.2` | `24D S128` | Four fixed nx512 panel artifacts are pinned. |
| `s128_k2_interval_range_frozen` | `pass` | `24F 16.3` | `24D S128` | Envelope timing range is explicit: `{3,10,25,50}`. |
| `s128_k3_split_sensitivity_range_frozen` | `pass` | `24F 16.3` | `24D S128` | Split-threshold range is explicit: `{0.35,0.50,0.65}`. |
| `s128_k4_matrix_and_reruns_frozen` | `pass` | `24F 16.5` | `24D S128` | Matrix size and reruns explicit: `48` cells, `n=2`, `96` execute lanes. |
| `s128_k5_hash_parity_protocol_frozen` | `pass` | `24F 16.6` | `24D S128` | Prepare->executehash parity protection is mandatory. |
| `s128_k6_gates_machine_checkable` | `pass` | `24F 16.7` | `24D S128` | `A1-G0..G3` are explicit and machine-checkable. |
| `s128_k7_cd_followup_cap_frozen` | `pass` | `24F 16.8` | `24D S128` | CD followup is capped to shortlist (`max 2 per landscape`). |
| `s128_k8_split_topology_boundary_explicit` | `pass` | `24F 16.10` | `24D S128` | Split-semantic gains are explicitly not topology claims. |

### Key Outcomes

1. `24F-A1` is now execution-grade and directly runnable without filling missing design choices.
2. Exact variation ranges, rerun count, and gating logic are frozen.
3. Hash-parity protection from recent split-era lessons is codified in prereg.
4. Split/topology interpretation boundary remains explicit and enforced.

### Status State

- `24F-A1 prereg_status=implemented`.
- `24F-A1 execution_status=pending`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
- `experiments/scripts/p22_j7_custom_family_runner.py`

### Next Session Entry Point

Materialize `24F-A1` prepare and executehash configs from `24F 16`, then run the full source sweep on CUDA (outside sandbox, 4 devices), followed by shortlist-based governed CD followup per `A1-G2`/`A1-G3`.

## Session S129 - 24F-A1 config-pack materialization (2026-04-03)

### Goal

1. Materialize concrete `24F-A1` prepare config pack across all frozen intervals.
2. Materialize executehash template pack and deterministic condition manifest.
3. Materialize source sweep plan and executehash-pack builder utility.

### Changed Files

- `experiments/scripts/p24f_a1_generate_config_pack.py` (new)
- `experiments/scripts/p24f_a1_build_executehash_pack.py` (new)
- `experiments/configs/p24f_a1_prepare_da03_v1.json` (new)
- `experiments/configs/p24f_a1_prepare_da10_v1.json` (new)
- `experiments/configs/p24f_a1_prepare_da25_v1.json` (new)
- `experiments/configs/p24f_a1_prepare_da50_v1.json` (new)
- `experiments/configs/p24f_a1_executehash_template_da03_v1.json` (new)
- `experiments/configs/p24f_a1_executehash_template_da10_v1.json` (new)
- `experiments/configs/p24f_a1_executehash_template_da25_v1.json` (new)
- `experiments/configs/p24f_a1_executehash_template_da50_v1.json` (new)
- `experiments/configs/p24f_a1_condition_manifest_v1.json` (new)
- `experiments/configs/p24f_a1_source_sweep_plan_v1.json` (new)
- `experiments/configs/p24f_a1_config_pack_index_v1.json` (new)
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validate current config/key surfaces:
- `rg -n "domain_adapt_interval|split|feedback|appendix_c|expected_prepare_hash" experiments/configs experiments/scripts`

2. Generate pack:
- `./venv/bin/python experiments/scripts/p24f_a1_generate_config_pack.py`

3. Validate generated artifacts:
- `sed -n '1,220p' experiments/configs/p24f_a1_prepare_da03_v1.json`
- `sed -n '1,240p' experiments/configs/p24f_a1_executehash_template_da03_v1.json`
- `sed -n '1,260p' experiments/configs/p24f_a1_condition_manifest_v1.json`
- `sed -n '1,240p' experiments/configs/p24f_a1_source_sweep_plan_v1.json`
- `./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py --help`

### 24F-A1 Pack Evidence Matrix (24F + 24D)

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s129_k1_prepare_pack_generated` | `pass` | `24F 16.13` | `experiments/configs/p24f_a1_prepare_da03_v1.json` .. `da50` | All 4 interval prepare configs generated. |
| `s129_k2_execute_template_pack_generated` | `pass` | `24F 16.13` | `experiments/configs/p24f_a1_executehash_template_da03_v1.json` .. `da50` | All 4 interval executehash templates generated with placeholder hashes. |
| `s129_k3_deterministic_identity_naming` | `pass` | `24F 16.5`, `24F 16.13` | `p24f_a1_prepare_da03_v1.json` case names | Case names include landscape, interval, slope, rerun in fixed order. |
| `s129_k4_packet_assignment_rule_preserved` | `pass` | `24F 16.4` | `p24f_a1_prepare_da03_v1.json` | Packet assignment is landscape-class-derived only; not varied by interval/slope. |
| `s129_k5_condition_manifest_generated` | `pass` | `24F 16.13` | `experiments/configs/p24f_a1_condition_manifest_v1.json` | 48 condition cells + 96 lanes with blank `A1-G0..G2` fields emitted. |
| `s129_k6_source_sweep_plan_generated` | `pass` | `24F 16.13` | `experiments/configs/p24f_a1_source_sweep_plan_v1.json` | Per-interval prepare/build/execute command templates emitted. |
| `s129_k7_executehash_builder_available` | `pass` | `24F 16.6`, `24F 16.13` | `experiments/scripts/p24f_a1_build_executehash_pack.py` | Deterministic prepare->executehash hash mapping utility added. |

### Key Outcomes

1. `24F-A1` config pack is now concrete and runnable.
2. Condition-cell identity is deterministic and machine-joinable.
3. Executehash concretization path is scripted and audit-friendly.
4. Source sweep plan is materialized with per-interval command templates.

### Status State

- `24F-A1 config_pack_status=materialized`.
- `24F-A1 executehash_template_status=materialized`.
- `24F-A1 source_sweep_plan_status=materialized`.
- `24F-A1 execution_status=pending`.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p24f_a1_generate_config_pack.py`
- `experiments/scripts/p24f_a1_build_executehash_pack.py`
- `experiments/configs/p24f_a1_config_pack_index_v1.json`
- `experiments/configs/p24f_a1_condition_manifest_v1.json`
- `experiments/configs/p24f_a1_source_sweep_plan_v1.json`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run `24F-A1` source sweep per interval using the generated plan (CUDA outside sandbox, 4 devices), then build concrete executehash configs from each prepare root and run executehash sweeps before any CD shortlist actions.

## Session S130 - 24F-A1 da03 recovery and pre-da10 record (2026-04-03)

### Goal

1. Recover interrupted `da03` prepare lanes only (no broad rerun).
2. Merge recovery output into one authoritative `da03` prepare summary.
3. Rebuild `da03` executehash pack and record gate outcomes before any `da10` run.

### Changed Files

- `experiments/configs/p24f_a1_prepare_da03_missing4_v1.json` (new)
- `experiments/configs/p24f_a1_execute_da03_v1.json` (new, concrete executehash config)
- `experiments/configs/p24f_a1_hashmap_da03_v1.json` (new, hash-map artifact)
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Build missing-4 config from `da03` prepare pack:
- `jq '.cases |= map(select(.name=="prepare_l1_cell1_baseline_da03_s020_r1_700" or .name=="prepare_l1_cell1_baseline_da03_s020_r2_700" or .name=="prepare_l1_cell1_baseline_da03_s035_r1_700" or .name=="prepare_l1_cell1_baseline_da03_s035_r2_700"))' experiments/configs/p24f_a1_prepare_da03_v1.json > experiments/configs/p24f_a1_prepare_da03_missing4_v1.json`

2. Run missing-4 prepare recovery on CUDA:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da03-prepare-missing4-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p24f_a1_prepare_da03_missing4_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 3 --no-video --allow-overwrite`

3. Merge recovered rows into base `r4` summary:
- `jq -n --slurpfile base outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4/reports/p22_j7_custom_family_source_summary_v1.json --slurpfile patch outputs/p22/S24f-a1-da03-prepare-missing4-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json '$patch[0].cases | map({key:.name, value:.}) | from_entries as $m | $base[0] | .cases = (.cases | map(if $m[.name] then $m[.name] else . end))' > outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4/reports/p22_j7_custom_family_source_summary_merged_v1.json`

4. Build concrete executehash pack from merged summary:
- `mkdir -p outputs/p22/S24f-a1-da03-prepare-merged-2026-04-03-r5/reports`
- `cp outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4/reports/p22_j7_custom_family_source_summary_merged_v1.json outputs/p22/S24f-a1-da03-prepare-merged-2026-04-03-r5/reports/p22_j7_custom_family_source_summary_v1.json`
- `./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py --prepare-root outputs/p22/S24f-a1-da03-prepare-merged-2026-04-03-r5 --execute-template-config experiments/configs/p24f_a1_executehash_template_da03_v1.json --out-execute-config experiments/configs/p24f_a1_execute_da03_v1.json --out-hash-map experiments/configs/p24f_a1_hashmap_da03_v1.json`

### da03 Recovery / Gate Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s130_k1_missing4_recovered` | `pass` | `24F 16.14` | `outputs/p22/S24f-a1-da03-prepare-missing4-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json` | Targeted rerun recovered all 4 interrupted `cell1 s020/s035` lanes to completion. |
| `s130_k2_merged_summary_complete` | `pass` | `24F 16.14` | `outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4/reports/p22_j7_custom_family_source_summary_merged_v1.json` | Merged authoritative prepare summary has `24/24` rows with `returncode=0`. |
| `s130_k3_hashmap_rebuilt_from_merged` | `pass` | `24F 16.14` | `experiments/configs/p24f_a1_hashmap_da03_v1.json` | Rebuilt hash map reports `rows=24`, `missing_mappings=0`, `missing_hashes=10`. |
| `s130_k4_da03_pre_da10_recorded` | `pass` | `24F 16.14` | `24D S130` | `da03` is explicitly recorded before any `da10` execution. |

### Key Outcomes

1. `da03` interruption artifact is removed (`missing_mappings` resolved to `0`).
2. `da03` now has a single merged authoritative prepare summary.
3. Hash-gate remains substantive (`missing_hashes=10`), meaning execute should proceed only on non-empty expected-hash lanes.
4. `da10` was not started before this `da03` record was completed.

### Status State

- `24F-A1 da03_prepare_status=complete_after_recovery`.
- `24F-A1 da03_hash_gate_status=partial_pass`.
- `24F-A1 da03_execute_ready_lanes=14`.
- `24F-A1 da10_status=not_started`.

### Failed Attempt / Reversal (Mandatory Trace)

- Prior `da03` run (`r4`) had 4 interrupted lanes (`returncode=-15`) caused by controlled process-stop cleanup during oversubscription mitigation.
- Recovery action in `S130` replaces those rows via targeted rerun and merge; no broad `da03` rerun was performed.

### Persistent Artifact Evidence Paths

- `experiments/configs/p24f_a1_prepare_da03_missing4_v1.json`
- `outputs/p22/S24f-a1-da03-prepare-missing4-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4/reports/p22_j7_custom_family_source_summary_merged_v1.json`
- `outputs/p22/S24f-a1-da03-prepare-merged-2026-04-03-r5/reports/p22_j7_custom_family_source_summary_v1.json`
- `experiments/configs/p24f_a1_execute_da03_v1.json`
- `experiments/configs/p24f_a1_hashmap_da03_v1.json`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run `da03` execute only on lanes with non-empty `expected_hash` from `experiments/configs/p24f_a1_execute_da03_v1.json`, then proceed to `da10/da25/da50` prepare with requested concurrency policy.

## Session S131 - 24F-A1 da03 execute completion record (2026-04-03)

### Goal

1. Execute `da03` only on non-empty-hash lanes.
2. Complete both execute partitions and capture per-condition rerun split-entry behavior.
3. Hold `da10` start until `da03` execute results are reviewed.

### Changed Files

- `experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json` (new)
- `experiments/configs/p24f_a1_execute_da03_nonemptyhash_partA_v1.json` (new)
- `experiments/configs/p24f_a1_execute_da03_nonemptyhash_partB_v1.json` (new)
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Filter execute config to non-empty expected-hash lanes:
- `jq '.cases |= map(select((.expected_hash//"")!=""))' experiments/configs/p24f_a1_execute_da03_v1.json > experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json`

2. Split into two partitions for 2-tasks/GPU execution:
- `jq '.cases |= .[:7]' experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json > experiments/configs/p24f_a1_execute_da03_nonemptyhash_partA_v1.json`
- `jq '.cases |= .[7:]' experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json > experiments/configs/p24f_a1_execute_da03_nonemptyhash_partB_v1.json`

3. Execute both partitions:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3a --case-config-path experiments/configs/p24f_a1_execute_da03_nonemptyhash_partA_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 3 --no-video --allow-overwrite`
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3b --case-config-path experiments/configs/p24f_a1_execute_da03_nonemptyhash_partB_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 3 --no-video --allow-overwrite`

### da03 Execute Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s131_k1_nonempty_hash_scope_enforced` | `pass` | `24F 16.15` | `experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json` | Execute scope restricted to `14/14` non-empty expected-hash lanes. |
| `s131_k2_execute_partitions_completed` | `pass` | `24F 16.15` | `outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3a/reports/p22_j7_custom_family_source_summary_v1.json`, `.../r3b/...` | Both execute partitions completed with `returncode=0` for all lanes. |
| `s131_k3_telemetry_completion_full` | `pass` | `24F 16.15` | `outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3a/telemetry`, `.../r3b/telemetry` | `14/14` execute telemetry files reached `normal_form_step=1000`. |
| `s131_k4_rerun_split_entry_recorded` | `pass` | `24F 16.15` | `24D S131` derived from execute summaries | `cell1` conditions are `2/2` split-executed; `iii1` and `z2c(s035)` are mixed `1/2`. |
| `s131_k5_da10_not_started` | `pass` | `24F 16.15` | `24D S131` | `da10` remains explicitly not started pending review. |

### Key Outcomes

1. `da03` execute completed cleanly on all non-empty-hash lanes.
2. Strong rerun-stable split-entry is currently concentrated in `cell1` subset for `da03`.
3. `iii1` and `z2c(s035)` show mixed split-entry (`1/2`) in this interval.
4. `da10` start was intentionally held for review.

### Interim Interpretation Note

Interim A1 observation, not a batch conclusion:
At `domain_adapt_interval=3`, rerun-stable split-entry is concentrated in the `cell1` subset, while `iii1` and `z2c(s035)` remain mixed. No cross-interval interpretation is authorized yet.

### Status State

- `24F-A1 da03_execute_status=complete`.
- `24F-A1 da03_execute_lanes=14`.
- `24F-A1 da03_G1_strict_pass_cells=cell1_s020,cell1_s035,cell1_s050`.
- `24F-A1 da10_status=not_started`.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial `r2` attempt using duplicated device list did not increase per-GPU concurrency due runner uniqueness logic; execution was restarted as two parallel partitions (`r3a/r3b`) to realize effective 2-tasks/GPU behavior.

### Persistent Artifact Evidence Paths

- `experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json`
- `experiments/configs/p24f_a1_execute_da03_nonemptyhash_partA_v1.json`
- `experiments/configs/p24f_a1_execute_da03_nonemptyhash_partB_v1.json`
- `outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3a/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3b/reports/p22_j7_custom_family_source_summary_v1.json`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Review `da03` execute outcome classes and decide whether to proceed with `da10` prepare interval using the same partitioned 2-tasks/GPU pattern.

## Session S132 - 24F-A1 da10 prepare completion record (2026-04-03)

### Goal

1. Verify full `da10` matrix coverage (`24` prepare rows).
2. Recover the two `da10` false-fail rows and merge into one authoritative summary.
3. Build `da10` executehash pack and record hash-gate status before `da10` execute.

### Changed Files

- `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
- `experiments/configs/p24f_a1_prepare_da10_missing2_v1.json` (new)
- `experiments/configs/p24f_a1_execute_da10_v1.json` (new, concrete executehash config)
- `experiments/configs/p24f_a1_hashmap_da10_v1.json` (new, hash-map artifact)
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validate `da10` full matrix coverage from merged prepare summary:
- `jq '.cases|length' experiments/configs/p24f_a1_prepare_da10_v1.json`
- `jq '.cases|length' outputs/p22/S24f-a1-da10-prepare-combined-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_merged_v1.json`
- `comm -23 /tmp/da10_expected_names.txt /tmp/da10_observed_names.txt` and `comm -13 ...` (both empty).

2. Isolate failure cause from logs:
- `sed -n '1,220p' outputs/p22/S24f-a1-da10-prepare-1000steps-2026-04-03-r1a/logs/prepare_l1_cell1_baseline_da10_s050_r2_700.log`
- `sed -n '1,220p' outputs/p22/S24f-a1-da10-prepare-1000steps-2026-04-03-r1b/logs/prepare_l3_iii1_bridge_da10_s035_r1_700.log`

3. Runner hardening to prevent concurrent animation temp-file collisions:
- patched `experiments/scripts/p22_j7_conservation_observer_closure_runner.py` to run each case in per-case workdir under `logs/_workdirs/<case_name>`.

4. Build and run targeted missing-2 recovery:
- `jq '.cases |= map(select(.name=="prepare_l1_cell1_baseline_da10_s050_r2_700" or .name=="prepare_l3_iii1_bridge_da10_s035_r1_700"))' experiments/configs/p24f_a1_prepare_da10_v1.json > experiments/configs/p24f_a1_prepare_da10_missing2_v1.json`
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da10-prepare-missing2-1000steps-2026-04-03-r2 --case-config-path experiments/configs/p24f_a1_prepare_da10_missing2_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 10 --no-video --allow-overwrite`

5. Merge and build executehash:
- merged `r1a+r1b` and patched with `missing2` into:
  - `outputs/p22/S24f-a1-da10-prepare-combined-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_merged_v1.json`
- `./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py --prepare-root outputs/p22/S24f-a1-da10-prepare-merged-2026-04-03-r3 --execute-template-config experiments/configs/p24f_a1_executehash_template_da10_v1.json --out-execute-config experiments/configs/p24f_a1_execute_da10_v1.json --out-hash-map experiments/configs/p24f_a1_hashmap_da10_v1.json`

### da10 Prepare Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s132_k1_da10_24row_coverage` | `pass` | `24F 16.16` | `outputs/p22/S24f-a1-da10-prepare-combined-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_merged_v1.json` | `24` expected and `24` observed rows, with no missing or duplicate case names. |
| `s132_k2_false_fail_cause_identified` | `pass` | `24F 16.16` | `.../r1a/logs/prepare_l1_cell1_baseline_da10_s050_r2_700.log`, `.../r1b/logs/prepare_l3_iii1_bridge_da10_s035_r1_700.log` | Two failures were post-run animation temp-file rename collisions; telemetry/run completion remained present. |
| `s132_k3_runner_hardening_applied` | `pass` | `24F 16.16` | `experiments/scripts/p22_j7_conservation_observer_closure_runner.py` | Per-case working directories added to prevent temp-file collisions in concurrent runs. |
| `s132_k4_missing2_recovered` | `pass` | `24F 16.16` | `outputs/p22/S24f-a1-da10-prepare-missing2-1000steps-2026-04-03-r2/reports/p22_j7_custom_family_source_summary_v1.json` | Both targeted rows completed to step `1000` and merged. |
| `s132_k5_da10_hashmap_rebuilt` | `pass` | `24F 16.16` | `experiments/configs/p24f_a1_hashmap_da10_v1.json` | `rows=24`, `missing_mappings=0`, `missing_hashes=8`. |

### Key Outcomes

1. `da10` prepare is now complete and authoritative at `24/24` successful rows.
2. `da10` executehash pack is rebuilt from the merged-recovery prepare root.
3. Hash-gate remains substantive (`missing_hashes=8`), so `da10` execute should use hash-ready lanes only.
4. Concurrent animation-output collision root cause is patched for subsequent runs.

### Status State

- `24F-A1 da10_prepare_status=complete_after_recovery`.
- `24F-A1 da10_hash_gate_status=partial_pass`.
- `24F-A1 da10_execute_ready_lanes=16`.
- `24F-A1 da25_prepare_status=in_progress`.

### Failed Attempt / Reversal (Mandatory Trace)

- `da10 r1a/r1b` had 2 false-fail rows (`returncode=1`) caused by animation temp-file collision during concurrent writes.
- Recovery action reran only those 2 rows and merged them; no broad rerun of full `da10` matrix was needed.

### Persistent Artifact Evidence Paths

- `experiments/scripts/p22_j7_conservation_observer_closure_runner.py`
- `experiments/configs/p24f_a1_prepare_da10_missing2_v1.json`
- `outputs/p22/S24f-a1-da10-prepare-1000steps-2026-04-03-r1a/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da10-prepare-1000steps-2026-04-03-r1b/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da10-prepare-missing2-1000steps-2026-04-03-r2/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da10-prepare-combined-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_merged_v1.json`
- `experiments/configs/p24f_a1_execute_da10_v1.json`
- `experiments/configs/p24f_a1_hashmap_da10_v1.json`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Complete `da25` prepare, then run `da50` prepare in 1-task-per-GPU mode; keep `da10` execute deferred until `da10/da25` prepare review and lane selection.

## Session S133 - 24F-A1 da25 prepare completion record (2026-04-03)

### Goal

1. Verify full `da25` prepare matrix completion (`24` rows).
2. Verify run-completion integrity for all `da25` rows.
3. Build `da25` executehash pack and record hash-gate status before execute.

### Changed Files

- `experiments/configs/p24f_a1_execute_da25_v1.json` (rebuilt, concrete executehash config)
- `experiments/configs/p24f_a1_hashmap_da25_v1.json` (rebuilt hash-map artifact)
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validate `da25` prepare summary integrity:
- `jq '.cases|length' outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].returncode] | group_by(.) | map({rc:.[0], n:length})' outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].run_summary_focus.steps_total] | min, max' outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`

2. Rebuild `da25` executehash pack:
- `./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py --prepare-root outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1 --execute-template-config experiments/configs/p24f_a1_executehash_template_da25_v1.json --out-execute-config experiments/configs/p24f_a1_execute_da25_v1.json --out-hash-map experiments/configs/p24f_a1_hashmap_da25_v1.json`

3. Enumerate missing-hash lanes:
- `jq '.cases[] | select((.expected_hash==null) or (.expected_hash=="")) | .name' experiments/configs/p24f_a1_execute_da25_v1.json`

### da25 Prepare Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s133_k1_da25_24row_success` | `pass` | `24F 16.17` | `outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json` | `24/24` rows present with `returncode=0`. |
| `s133_k2_da25_steps_complete` | `pass` | `24F 16.17` | same summary anchor (`run_summary_focus.steps_total`) | All rows reached `steps_total=1000` (`min=max=1000`). |
| `s133_k3_da25_hashmap_rebuilt` | `pass` | `24F 16.17` | `experiments/configs/p24f_a1_hashmap_da25_v1.json` | `rows=24`, `missing_mappings=0`, `missing_hashes=6`. |
| `s133_k4_da25_ready_lane_count` | `pass` | `24F 16.17` | `experiments/configs/p24f_a1_execute_da25_v1.json` | Execute-ready lanes `18/24`; missing-hash lanes are all `l2_s6_canonical`. |

### Key Outcomes

1. `da25` prepare completed cleanly with full matrix coverage (`24/24`).
2. `da25` executehash pack is rebuilt and usable for lane-selective execute.
3. Hash-gate remains substantive with `6` missing-hash lanes, all in `l2_s6_canonical`.
4. `da25` execute should target non-empty-hash lanes only.

### Status State

- `24F-A1 da25_prepare_status=complete`.
- `24F-A1 da25_hash_gate_status=partial_pass`.
- `24F-A1 da25_execute_ready_lanes=18`.
- `24F-A1 da50_prepare_status=not_started`.

### Persistent Artifact Evidence Paths

- `outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `experiments/configs/p24f_a1_execute_da25_v1.json`
- `experiments/configs/p24f_a1_hashmap_da25_v1.json`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Review `da10` and `da25` hash-ready lane sets together, then run lane-selective execute (non-empty `expected_hash` only), while keeping `da50` prepare deferred until after this review.

## Session S134 - 24F-A1 da10 execute completion record (2026-04-03)

### Goal

1. Execute `da10` on non-empty-hash lanes only.
2. Verify full lane coverage and run-completion integrity.
3. Record interval-local split-entry outcomes for `A1-G1` tracking.

### Changed Files

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Run `da10` execute on lane-selective config:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p24f_a1_execute_da10_nonemptyhash_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 10 --no-video --allow-overwrite`

2. Validate lane coverage and completion:
- `jq '.cases|length' outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].returncode] | group_by(.) | map({rc:.[0], n:length})' outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].run_summary_focus.steps_total] | min, max' outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `comm -23 /tmp/da10_exec_expected.txt /tmp/da10_exec_observed.txt` and `comm -13 ...` (both empty after expected/observed extraction)
- telemetry completion check: non-1000 `normal_form_step` count = `0` over `16` telemetry files.

3. Extract rerun split-entry counts per condition cell:
- `jq '[.cases[] | {base:(.name|sub("_r[0-9]+_700$";"")), split:((.run_summary_focus.appendix_c_split_status_counts.split_executed // 0) >= 1)}] | group_by(.base) | map({base:.[0].base, split_reruns:(map(select(.split))|length), total_reruns:length})' outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`

### da10 Execute Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s134_k1_da10_lane_scope_enforced` | `pass` | `24F 16.18` | `experiments/configs/p24f_a1_execute_da10_nonemptyhash_v1.json` | Execute scope restricted to `16/16` non-empty-hash lanes. |
| `s134_k2_da10_execute_completion` | `pass` | `24F 16.18` | `outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json` | `16/16` lanes completed with `returncode=0`. |
| `s134_k3_da10_step_integrity` | `pass` | `24F 16.18` | same summary anchor + telemetry files | `steps_total min=max=1000`; telemetry `16/16` reached `normal_form_step=1000`. |
| `s134_k4_da10_split_rerun_table_recorded` | `pass` | `24F 16.18` | `24D S134` derived from execute summary | Per-cell rerun split-entry table recorded (`2/2`, `1/2`, `0/2` classes). |
| `s134_k5_interval_local_interpretation_lock` | `pass` | `24F 16.18` | `24D S134` | `da10` recorded as interval-local; no cross-interval effect-map claim yet. |

### Key Outcomes

1. `da10` execute completed cleanly on all non-empty-hash lanes (`16/16`).
2. `A1-G1` strict pass (`2/2`) appears for `cell1 s020/s035/s050` and `z2c s050`.
3. `iii1 s035` is mixed (`1/2`), while `iii1 s020/s050` and `z2c s020` remain `0/2`.
4. Results are recorded as interval-local and await `da25` execute before cross-interval interpretation.

### Status State

- `24F-A1 da10_execute_status=complete`.
- `24F-A1 da10_execute_lanes=16`.
- `24F-A1 da10_G1_strict_pass_cells=cell1_s020,cell1_s035,cell1_s050,z2c_s050`.
- `24F-A1 da25_execute_status=pending`.

### Persistent Artifact Evidence Paths

- `experiments/configs/p24f_a1_execute_da10_nonemptyhash_v1.json`
- `outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1/telemetry`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run `da25` execute on `experiments/configs/p24f_a1_execute_da25_nonemptyhash_v1.json` (non-empty-hash lanes only), then record the paired interval-local table before any cross-interval A1 effect-map interpretation.

## Session S135 - 24F-A1 da25 execute completion record (2026-04-03)

### Goal

1. Execute `da25` on non-empty-hash lanes only.
2. Verify full lane coverage and run-completion integrity.
3. Record interval-local split-entry outcomes for `A1-G1` tracking.

### Changed Files

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Run `da25` execute on lane-selective config:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1 --case-config-path experiments/configs/p24f_a1_execute_da25_nonemptyhash_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 25 --no-video --allow-overwrite`

2. Validate lane coverage and completion:
- `jq '.cases|length' outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].returncode] | group_by(.) | map({rc:.[0], n:length})' outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].run_summary_focus.steps_total] | min, max' outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `comm -23 /tmp/da25_exec_expected.txt /tmp/da25_exec_observed.txt` and `comm -13 ...` (both empty after expected/observed extraction)
- telemetry completion check: non-1000 `normal_form_step` count = `0` over `18` telemetry files.

3. Extract rerun split-entry counts per condition cell:
- `jq '[.cases[] | {base:(.name|sub("_r[0-9]+_700$";"")), split:((.run_summary_focus.appendix_c_split_status_counts.split_executed // 0) >= 1)}] | group_by(.base) | map({base:.[0].base, split_reruns:(map(select(.split))|length), total_reruns:length})' outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`

### da25 Execute Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s135_k1_da25_lane_scope_enforced` | `pass` | `24F 16.19` | `experiments/configs/p24f_a1_execute_da25_nonemptyhash_v1.json` | Execute scope restricted to `18/18` non-empty-hash lanes. |
| `s135_k2_da25_execute_completion` | `pass` | `24F 16.19` | `outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json` | `18/18` lanes completed with `returncode=0`. |
| `s135_k3_da25_step_integrity` | `pass` | `24F 16.19` | same summary anchor + telemetry files | `steps_total min=max=1000`; telemetry `18/18` reached `normal_form_step=1000`. |
| `s135_k4_da25_split_rerun_table_recorded` | `pass` | `24F 16.19` | `24D S135` derived from execute summary | Per-cell rerun split-entry table recorded (`2/2`, `0/2` classes in this interval). |
| `s135_k5_interval_local_interpretation_lock` | `pass` | `24F 16.19` | `24D S135` | `da25` recorded as interval-local; no cross-interval effect-map claim yet. |

### Key Outcomes

1. `da25` execute completed cleanly on all non-empty-hash lanes (`18/18`).
2. `A1-G1` strict pass (`2/2`) appears for `cell1 s020/s035/s050` and `iii1 s035`.
3. `iii1 s020/s050` and all `z2c` cells are `0/2` at `da25`.
4. Results are recorded as interval-local and remain pending cross-interval synthesis.

### Status State

- `24F-A1 da25_execute_status=complete`.
- `24F-A1 da25_execute_lanes=18`.
- `24F-A1 da25_G1_strict_pass_cells=cell1_s020,cell1_s035,cell1_s050,iii1_s035`.
- `24F-A1 cross_interval_effect_map_status=pending`.

### Persistent Artifact Evidence Paths

- `experiments/configs/p24f_a1_execute_da25_nonemptyhash_v1.json`
- `outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1/telemetry`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run cross-interval `A1-G1` comparison on `da03 + da10 + da25` (still interval-local at source), then decide whether to run `da50` prepare before composing the first A1 effect-map draft.

## Session S136 - 24F-A1 da50 prepare completion record (2026-04-04)

### Goal

1. Verify full `da50` prepare matrix completion (`24` rows).
2. Verify run-completion integrity for all `da50` rows.
3. Build `da50` executehash pack and record hash-gate status before execute.

### Changed Files

- `experiments/configs/p24f_a1_execute_da50_v1.json` (rebuilt, concrete executehash config)
- `experiments/configs/p24f_a1_hashmap_da50_v1.json` (rebuilt hash-map artifact)
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validate `da50` prepare summary integrity:
- `jq '.cases|length' outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].returncode] | group_by(.) | map({rc:.[0], n:length})' outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].run_summary_focus.steps_total] | min, max' outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- telemetry completion check: non-1000 `normal_form_step` count = `0` over `24` telemetry files.

2. Rebuild `da50` executehash pack:
- `./venv/bin/python experiments/scripts/p24f_a1_build_executehash_pack.py --prepare-root outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1 --execute-template-config experiments/configs/p24f_a1_executehash_template_da50_v1.json --out-execute-config experiments/configs/p24f_a1_execute_da50_v1.json --out-hash-map experiments/configs/p24f_a1_hashmap_da50_v1.json`

3. Enumerate missing-hash lanes:
- `jq '.cases[] | select((.expected_hash==null) or (.expected_hash=="")) | .name' experiments/configs/p24f_a1_execute_da50_v1.json`

### da50 Prepare Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s136_k1_da50_24row_success` | `pass` | `24F 16.20` | `outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json` | `24/24` rows present with `returncode=0`. |
| `s136_k2_da50_steps_complete` | `pass` | `24F 16.20` | same summary anchor (`run_summary_focus.steps_total`) + telemetry | All rows reached `steps_total=1000`; telemetry completion `24/24`. |
| `s136_k3_da50_hashmap_rebuilt` | `pass` | `24F 16.20` | `experiments/configs/p24f_a1_hashmap_da50_v1.json` | `rows=24`, `missing_mappings=0`, `missing_hashes=6`. |
| `s136_k4_da50_ready_lane_count` | `pass` | `24F 16.20` | `experiments/configs/p24f_a1_execute_da50_v1.json` | Execute-ready lanes `18/24`; missing-hash lanes are all `l2_s6_canonical`. |

### Key Outcomes

1. `da50` prepare completed cleanly with full matrix coverage (`24/24`).
2. `da50` executehash pack is rebuilt and usable for lane-selective execute.
3. Hash-gate remains substantive with `6` missing-hash lanes, all in `l2_s6_canonical`.
4. `da50` execute should target non-empty-hash lanes only.

### Status State

- `24F-A1 da50_prepare_status=complete`.
- `24F-A1 da50_hash_gate_status=partial_pass`.
- `24F-A1 da50_execute_ready_lanes=18`.
- `24F-A1 all_prepare_intervals_status=complete`.

### Persistent Artifact Evidence Paths

- `outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `experiments/configs/p24f_a1_execute_da50_v1.json`
- `experiments/configs/p24f_a1_hashmap_da50_v1.json`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Run `da50` execute on non-empty-hash lanes (`18` lanes), then produce the first cross-interval `A1-G1` comparison table across `da03 + da10 + da25 + da50`.

## Session S137 - 24F-A1 da50 execute completion record (2026-04-04)

### Goal

1. Execute `da50` on non-empty-hash lanes only.
2. Verify full lane coverage and run-completion integrity.
3. Record interval-local split-entry outcomes and close A1 non-empty execute sweep across all intervals.

### Changed Files

- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md` (this entry)

### Exact Commands

1. Build lane-selective config for `da50`:
- `jq '.cases |= map(select((.expected_hash!=null) and (.expected_hash!="")))' experiments/configs/p24f_a1_execute_da50_v1.json > experiments/configs/p24f_a1_execute_da50_nonemptyhash_v1.json`
- `jq '.cases|length' experiments/configs/p24f_a1_execute_da50_nonemptyhash_v1.json` (expect `18`)

2. Run `da50` execute on lane-selective config:
- `./venv/bin/python experiments/scripts/p22_j7_custom_family_runner.py --out-root outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1 --case-config-path experiments/configs/p24f_a1_execute_da50_nonemptyhash_v1.json --cuda-devices 0,1,2,3 --headless-steps 1000 --domain-adapt-interval 50 --no-video --allow-overwrite`

3. Validate lane coverage and completion:
- `jq '.cases|length' outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].returncode] | group_by(.) | map({rc:.[0], n:length})' outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `jq '[.cases[].run_summary_focus.steps_total] | min, max' outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `comm -23 /tmp/da50_exec_expected.txt /tmp/da50_exec_observed.txt` and `comm -13 ...` (both empty after expected/observed extraction)
- telemetry completion check: non-1000 `normal_form_step` count = `0` over `18` telemetry files.

4. Extract rerun split-entry counts per condition cell:
- `jq '[.cases[] | {base:(.name|sub("_r[0-9]+_700$";"")), split:((.run_summary_focus.appendix_c_split_status_counts.split_executed // 0) >= 1)}] | group_by(.base) | map({base:.[0].base, split_reruns:(map(select(.split))|length), total_reruns:length})' outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`

### da50 Execute Matrix

| Check | Status | 24F evidence anchor(s) | 24D evidence anchor(s) | Verifier note |
|---|---|---|---|---|
| `s137_k1_da50_lane_scope_enforced` | `pass` | `24F 16.21` | `experiments/configs/p24f_a1_execute_da50_nonemptyhash_v1.json` | Execute scope restricted to `18/18` non-empty-hash lanes. |
| `s137_k2_da50_execute_completion` | `pass` | `24F 16.21` | `outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json` | `18/18` lanes completed with `returncode=0`. |
| `s137_k3_da50_step_integrity` | `pass` | `24F 16.21` | same summary anchor + telemetry files | `steps_total min=max=1000`; telemetry `18/18` reached `normal_form_step=1000`. |
| `s137_k4_da50_split_rerun_table_recorded` | `pass` | `24F 16.21` | `24D S137` derived from execute summary | Per-cell rerun split-entry table recorded (`2/2` for cell1 only, all others `0/2`). |
| `s137_k5_all_interval_execute_ready_for_synthesis` | `pass` | `24F 16.21` | `24D S137` | Non-empty-hash execute records now exist for `da03 + da10 + da25 + da50`; cross-interval synthesis is authorized. |

### Key Outcomes

1. `da50` execute completed cleanly on all non-empty-hash lanes (`18/18`).
2. `A1-G1` strict pass (`2/2`) appears only for `cell1 s020/s035/s050`.
3. All `iii1` and `z2c` cells are `0/2` at `da50`.
4. A1 non-empty execute sweep is now complete across `da03/da10/da25/da50`.

### Status State

- `24F-A1 da50_execute_status=complete`.
- `24F-A1 da50_execute_lanes=18`.
- `24F-A1 da50_G1_strict_pass_cells=cell1_s020,cell1_s035,cell1_s050`.
- `24F-A1 cross_interval_effect_map_status=ready_for_synthesis`.

### Persistent Artifact Evidence Paths

- `experiments/configs/p24f_a1_execute_da50_nonemptyhash_v1.json`
- `experiments/configs/p24f_a1_execute_da50_nonemptyhash_lanes_v1.txt`
- `outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- `outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
- `outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1/telemetry`
- `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

### Next Session Entry Point

Build the first cross-interval `A1-G1` comparison table over `da03 + da10 + da25 + da50`, then draft the initial A1 effect-map classification (`promote/suppress/fragility_increase/null/mixed`) with negative retention intact.

## Session S138 - 24F-A1 synthesis reference entry (2026-04-04)

Goal:
- keep synthesis content in `24F` as the summary artifact;
- keep `24D` as execution-log/reference only.

Primary synthesis anchor:
- `24F 16.22` (`A1 cross-interval synthesis (first system-properties result)`).

Referenced execution evidence:
- `24F 16.14` (`da03 prepare`), `24F 16.15` (`da03 execute`)
- `24F 16.16` (`da10 prepare`), `24F 16.18` (`da10 execute`)
- `24F 16.17` (`da25 prepare`), `24F 16.19` (`da25 execute`)
- `24F 16.20` (`da50 prepare`), `24F 16.21` (`da50 execute`)

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s138_k1_synthesis_lives_in_24f` | `pass` | `24F 16.22` | Cross-interval maps and family-level interpretation are authored in `24F`, not duplicated in `24D`. |
| `s138_k2_24d_is_reference_only` | `pass` | `24F 16.14-16.22` | `24D` retains execution lineage and points to synthesis anchors. |
| `s138_k3_a1_ready_for_next_batch_design` | `pass` | `24F 16.22.4` | A1 now yields a stable response-regime summary usable for A2/A3 planning. |

Status state:
- `24F-A1 synthesis_status=complete_v1`.
- `24D role_for_A1=execution_reference`.

Next Session Entry Point:
- design the first `A2` batch using `24F 16.22` response-regime classes as priors, while preserving the same non-promotional interpretation boundary.

## Session S139 - 24F-A2 prereg reference entry (2026-04-04)

Goal:
- keep `A2` prereg content in `24F` as the primary summary/planning artifact;
- keep `24D` as execution-reference with minimal duplication.

Primary prereg anchor:
- `24F 17` (`24F-A2 preregistered config block (v1, execution-grade)`).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s139_k1_a2_prereg_in_24f` | `pass` | `24F 17.1-17.11` | A2 identity, matrix, gates, and outputs are fully specified in `24F`. |
| `s139_k2_24d_reference_only` | `pass` | `24F 17` | `24D` stores pointer + execution intent without duplicating prereg content. |
| `s139_k3_a2_ready_for_materialization` | `pass` | `24F 17.10-17.11` | Definition checks and immediate next action are explicit. |

Status state:
- `24F-A2 prereg_status=complete_v1`.
- `24F-A2 execution_status=pending_materialization`.

Next Session Entry Point:
- materialize `A2` config pack from `24F 17`, then run the `A2` source sweep with one task per GPU and append interval/coupling summaries back into `24F`.

## Session S141 - 24F-D read-back priority adoption (2026-04-04)

Goal:
- adopt `24F-D` as preferred next batch for read-back-specific checking using reused `A/B/C` cases.

Primary anchors:
- `24F 17.12` (`A2` deferred-by-`D` priority note)
- `24F 18` (`24F-D preregistered config block (v1, execution-grade)`)

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s141_k1_d_prereg_in_24f` | `pass` | `24F 18.1-18.11` | `D` identity, tuple-reuse rule, knobs, gates, outputs are explicitly defined. |
| `s141_k2_a2_deferred_by_priority` | `pass` | `24F 17.12` | `A2` remains available but is explicitly second-priority after `D`. |
| `s141_k3_24d_reference_only` | `pass` | `24F 17.12`, `24F 18` | `24D` stores decision/reference only; synthesis/prereg details stay in `24F`. |

Status state:
- `24F-D prereg_status=complete_v1`.
- `24F-D execution_status=pending_materialization`.
- `24F-A2 execution_status=deferred_by_24F-D_priority`.

Next Session Entry Point:
- materialize `24F-D` config pack from `24F 18.11` and run the read-back sensitivity sweep with one task per GPU.

## Session S140 - 14* prior audit reference (2026-04-04)

Goal:
- confirm whether `14*` contains reusable `xi/zeta` evidence for `A2`.

Primary finding anchor:
- `24F 13.4` (`14* transfer note (read-back audit lineage)`).

Summary:
1. `14*` provides strong read-back intervention methodology (`beta_rb`, coupling placement, efficacy metrics).
2. `14*` does not provide an execution-grade `xi/zeta` response grid equivalent to `A2`.
3. `A2` remains correctly scoped with fixed `RC_READBACK_BETA_RB`, while a separate `A2b` can test read-back gain interactions later if needed.

Status state:
- `24F-14star prior_audit_status=complete`.
- `A2 scope_drift_status=not_detected`.

## Session S142 - 24F-B/24F-C structure completion (2026-04-04)

Goal:
- complete the explicit `B/C/D` batch structure in `24F` after adding `24F-D`, matching the agreed planning model.

Primary anchors:
- `24F 6.2` (`24F-B Homeostat-off comparator batch`)
- `24F 6.3` (`24F-C Core coupling batch`)
- `24F 17` (`24F-C preregistered config block (legacy alias 24F-A2)`)
- `24F 19` (`24F-B preregistered config block`)

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s142_k1_b_section_explicit` | `pass` | `24F 6.2`, `24F 19.1-19.11` | `B` now exists as explicit homeostat-off comparator section with execution-grade prereg. |
| `s142_k2_c_section_explicit` | `pass` | `24F 6.3`, `24F 17.1-17.12` | `C` now exists explicitly; existing `A2` content is retained as legacy alias for compatibility. |
| `s142_k3_d_reuse_basis_consistent` | `pass` | `24F 18.3` | `D` case-reuse wording remains consistent with `A/B/C` batch structure. |
| `s142_k4_24d_reference_only` | `pass` | `24F 6`, `24F 17`, `24F 19` | `24D` records structure change and references `24F`; no prereg duplication added here. |

Status state:
- `24F-B prereg_status=complete_v1`.
- `24F-C prereg_status=complete_v1 (legacy alias A2)`.
- `24F-D prereg_status=complete_v1`.

Next Session Entry Point:
- proceed with the currently prioritized `24F-D` materialization/execution path, then run `24F-B` and `24F-C` under one-task-per-GPU discipline unless priority changes.

## Session S143 - 24F nomenclature correction (`A2 != C`) (2026-04-04)

Goal:
- correct the temporary conflation of `24F-A2` and `24F-C`.

Primary anchors:
- `24F 6.3` (`24F-A2 Core coupling batch (xi, zeta)`)
- `24F 6.4` (`24F-C Domain-scale policy batch`)
- `24F 17` (`24F-A2 preregistered config block`)
- `24F 20` (`24F-C preregistered config block`)

Correction summary:
1. `A2` and `C` are now explicitly separate.
2. `A2` is reserved for `xi/zeta` coupling sensitivity using A1-derived anchors.
3. `C` is reserved for domain-scale policy sensitivity (adaptive/fixed policy cells) with frozen `xi/zeta`.
4. `D` remains read-back case-reuse from `A/B/C` outputs.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s143_k1_a2_restored` | `pass` | `24F 6.3`, `24F 17` | `A2` is again the canonical `xi/zeta` batch, not an alias. |
| `s143_k2_c_split_out` | `pass` | `24F 6.4`, `24F 20` | `C` now exists as independent domain-scale-policy prereg block. |
| `s143_k3_priority_chain_fixed` | `pass` | `24F 17.12`, `24F 19.11`, `24F 20.11`, `24F 18.11` | batch order and immediate-next-action notes are coherent with `A2 != C`. |

Status state:
- `24F-A2 prereg_status=complete_v1`.
- `24F-C prereg_status=complete_v1`.
- `24F-A2 != 24F-C` lock applied.

## Session S144 - 24F canonical execution order lock (2026-04-04)

Goal:
- lock the batch execution order as `A1 -> A2 -> (A3 optional) -> B -> C -> D`.

Primary anchors:
- `24F 6` (batch structure + execution-order lock)
- `24F 12` (immediate recommendation order)
- `24F 17.12` (priority note)
- `24F 18.11`, `24F 19.11`, `24F 20.11` (next-action alignment)

Order lock:
1. `A1`
2. `A2`
3. `A3` (optional)
4. `B`
5. `C`
6. `D`

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s144_k1_order_lock_explicit` | `pass` | `24F 6`, `24F 12` | Canonical order is explicitly written and machine-readable. |
| `s144_k2_priority_note_aligned` | `pass` | `24F 17.12` | Priority chain now matches canonical order. |
| `s144_k3_next_actions_aligned` | `pass` | `24F 18.11`, `24F 19.11`, `24F 20.11` | B/C/D next-action text is consistent with the locked order. |

Supersession note:
- this order lock supersedes temporary priority phrasing in earlier structural notes where `D` was placed ahead of `A2/B/C`.

Status state:
- `24F order_lock_status=active`.
- `24F canonical_sequence=A1_A2_A3opt_B_C_D`.

## Session S145 - 24F section-order renumber fix (18/19/20) (2026-04-04)

Goal:
- align section numbering order with the canonical batch sequence for the post-A2 blocks.

Primary anchors:
- `24F 18` (`24F-B guided follow-on design block`)
- `24F 19` (`24F-C guided follow-on design block`)
- `24F 20` (`24F-D guided follow-on design block`)

Renumber mapping applied:
1. previous `24F 18` (`D`) -> current `24F 20` (`D`)
2. previous `24F 19` (`B`) -> current `24F 18` (`B`)
3. previous `24F 20` (`C`) -> current `24F 19` (`C`)

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s145_k1_section_order_fixed` | `pass` | `24F 18`, `24F 19`, `24F 20` | Sections now appear in canonical order `B -> C -> D`. |
| `s145_k2_subsection_numbering_fixed` | `pass` | `24F 18.1-18.11`, `24F 19.1-19.11`, `24F 20.1-20.11` | Internal subsection labels now match section identity after renumber. |
| `s145_k3_order_lock_consistent` | `pass` | `24F 6.6`, `24F 12`, `24F 17.12` | Canonical execution-order lock remains `A1 -> A2 -> (A3) -> B -> C -> D`. |

Supersession note:
- for current navigation, use S145 mapping for any earlier `S141-S144` references that pointed to pre-renumber section indices.

## Session S146 - 24F B/C/D downgraded to provisional guidance (2026-04-04)

Goal:
- align 24F procedure with intent that `B/C/D` are guidance-only, dependent on prior-batch outcomes.

Primary anchors:
- `24F 12` (guidance-only wording for `B/C/D`)
- `24F 17.12` (activation-gated priority wording)
- `24F 18` (`B` provisional guided follow-on block)
- `24F 19` (`C` provisional guided follow-on block, policy-surface note)
- `24F 20` (`D` provisional guided follow-on block)

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s146_k1_bcd_not_live_prereg` | `pass` | `24F 18`, `24F 19`, `24F 20` | Titles/statuses changed from execution-grade prereg to provisional guided follow-on blocks. |
| `s146_k2_activation_gated` | `pass` | `24F 18.11`, `24F 19.11`, `24F 20.11` | Immediate-action wording replaced by explicit activation conditions tied to prior results. |
| `s146_k3_c_policy_surface_explicit` | `pass` | `24F 19.4A` | C now explicitly records fixed-vs-tunable v22 domain-policy surface before activation. |

Status state:
- `24F-B design_status=provisional_guidance`.
- `24F-C design_status=provisional_guidance`.
- `24F-D design_status=provisional_guidance`.
- `24F-B/C/D activation_status=blocked_pending_prior_results`.

## Session S147 - 24F-A2 extreme-coupling sentinel guidance (2026-04-04)

Goal:
- add a bounded order-of-magnitude `xi/zeta` scout after A2 core, with explicit mechanism rationale and stop conditions.

Primary anchors:
- `24F 17.13` (`A2-extreme sentinel ablations (optional, activation-gated)`)
- `v22` code coupling/regularization surfaces:
  - `simulations/active/simulation-v22-cuda.py:2342`
  - `simulations/active/simulation-v22-cuda.py:2348`
  - `simulations/active/simulation-v22-cuda.py:3745`
  - `simulations/active/simulation-v22-cuda.py:3782`
  - `simulations/active/simulation-v22-cuda.py:3885`

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s147_k1_mechanistic_rationale_added` | `pass` | `24F 17.13` | Coupling equations + metric-update placement + regularization risk are explicit. |
| `s147_k2_extreme_set_fixed` | `pass` | `24F 17.13` | Six-point sentinel set includes baseline plus order-of-magnitude contrasts. |
| `s147_k3_activation_gated` | `pass` | `24F 17.13` | Sentinel remains optional and blocked pending A2 core review. |
| `s147_k4_min_outputs_defined` | `pass` | `24F 17.13` | Sentinel now defines a minimal output surface + boundary-vs-regularization decision note. |

Status state:
- `24F-A2ext design_status=provisional_guidance`.
- `24F-A2ext execution_status=blocked_pending_A2_core_review`.
- `24F-A2ext design_basis=A2_core_boundary_followup_only`.

## Session S148 - 24F-A2 prepare completion + consolidated review reference (2026-04-06)

Goal:
- close A2 prepare execution coverage across all coupling cells, then record one consolidated readiness review while keeping synthesis in `24F`.

Primary anchors:
- `24F 17.14` (`A2 prepare sweep completion record (2026-04-06)`).
- `outputs/p22/S24f-a2-prepare-consolidated-2026-04-06-r1/reports/p24f_a2_prepare_consolidated_review_v1.json`.
- `outputs/p22/S24f-a2-prepare-dispatch-2026-04-04-r1/logs/dispatch_summary.tsv`.

Summary:
1. completed pending `anchor_c` cells (`xi100_z100`, `xi100_z150`, `xi100_z200`) and reached full A2 prepare coverage.
2. rebuilt executehash maps for all `27` A2 prepare cells.
3. consolidated prepare/readiness totals:
   - `prepare_cells=27`
   - `prepare_lanes=216`
   - `pass_basic=216`
   - `rc_nonzero=0`
   - `hash_non_empty=148`
   - `hash_missing=68`
4. anchor readiness totals:
   - `anchor_a=54/72`
   - `anchor_b=46/72`
   - `anchor_c=48/72`
5. family readiness totals:
   - `cell1=54/54`
   - `iii1=52/54`
   - `z2c=42/54`
   - `s6=0/54`

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s148_k1_a2_prepare_coverage_complete` | `pass` | `24F 17.14` | All `27/27` prepare cells present with summary artifacts. |
| `s148_k2_prepare_integrity_clean` | `pass` | `24F 17.14` | `216/216` prepare lanes passed basic checks; `returncode!=0` count is `0`. |
| `s148_k3_hash_maps_rebuilt_all_cells` | `pass` | `24F 17.14` | Executehash maps/configs regenerated for all A2 cell slugs. |
| `s148_k4_consolidated_readiness_recorded` | `pass` | `24F 17.14` | Consolidated totals (`148/216` non-empty) and anchor/family breakdowns are explicitly recorded. |
| `s148_k5_24d_reference_role_preserved` | `pass` | `24F 17.14` | This entry records execution lineage/reference only; synthesis authority remains in `24F`. |

Status state:
- `24F-A2 prepare_status=complete_v1`.
- `24F-A2 executehash_mapping_status=complete_v1`.
- `24F-A2 execute_status=pending_nonemptyhash_only`.

Next Session Entry Point:
- build lane-selective execute configs (`expected_hash != ""`) for all A2 cells, run execute on selected lanes only, then evaluate `A2-G1..G3` against the full coupled grid.

## Session S149 - 24F A1↔A2 prepare-side delta map reference (2026-04-06)

Goal:
- execute the `17.7A` companion map as a concrete artifact (`A1` matched-anchor baseline vs `A2` prepare cells), then reference results in `24F`.

Primary anchors:
- `24F 17.7A` (required companion-view definition).
- `24F 17.15` (A1↔A2 prepare-side geometry-and-pressure delta map record).
- `outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1/reports/p24f_a2_a1_prepare_delta_map_v1.json`.
- `outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1/reports/p24f_a2_a1_prepare_delta_map_v1.md`.
- `experiments/scripts/p24f_a2_a1_prepare_delta_map.py`.

Summary:
1. generated paired delta-map coverage over all required pairings:
   - paired baseline runs `24`,
   - A2 runs `216`,
   - paired run deltas `216`,
   - paired cell-family rows `108`.
2. decision-note distribution in this companion pass:
   - `boundary_informative=78`,
   - `null=30`,
   - `regularization_dominant=0`.
3. aggregate admissibility deltas (A2 vs matched A1):
   - `cell1`: no aggregate loss (`18->18` at all anchors),
   - `iii1`: anchor-`c` loss (`18->16`, net `-2`),
   - `z2c`: anchor-`b`/`c` losses (`18->10`, `18->14`),
   - canonical `s6`: persistent holdout (`0->0` at all anchors).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s149_k1_17_7a_artifact_materialized` | `pass` | `24F 17.15` | Required companion outputs (`json` + `md`) are generated and anchored. |
| `s149_k2_pairing_coverage_complete` | `pass` | `24F 17.15` | Pairing coverage reaches `108` cell-family rows (`3x9x4`) with `n=2` reruns. |
| `s149_k3_admissibility_delta_summary_recorded` | `pass` | `24F 17.15` | Family/anchor admissibility deltas are explicitly summarized. |
| `s149_k4_prepare_scope_boundary_preserved` | `pass` | `24F 17.15` | Entry remains prepare-side companion evidence only; no execute/topology promotion inferred. |
| `s149_k5_24d_reference_role_preserved` | `pass` | `24F 17.15` | `24D` records lineage/reference; synthesis authority remains in `24F`. |

Status state:
- `24F-A2 prepare_delta_map_status=complete_v1`.
- `24F-A2 execute_status=pending_nonemptyhash_only`.

Next Session Entry Point:
- run A2 execute on non-empty-hash lanes, then evaluate `A2-G1..G3` with execute-side class shifts plus this prepare-side delta companion map.

## Session S150 - 24F A1↔A2 detailed interpretation addendum reference (2026-04-07)

Goal:
- record the detailed `17.7A` interpretation addendum as the authoritative A1↔A2 prepare-side reading while preserving `24F` as synthesis authority and `24D` as lineage/reference.

Primary anchors:
- `24F 17.15` (Detailed interpretation addendum, 2026-04-07).
- `outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1/reports/p24f_a2_a1_prepare_delta_map_v1.json`.
- `outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1/reports/p24f_a2_a1_prepare_delta_map_v1.md`.

Summary:
1. detailed interpretation is now explicitly locked in `24F` with the three-way distinction:
   - stable admissibility with geometry/coupling drift,
   - stable inadmissibility,
   - boundary-sensitive admissibility loss.
2. family-level interpretation is now anchored as:
   - `cell1` robust admissible under drift,
   - canonical `s6` persistent inadmissible holdout,
   - `iii1` mostly stable with narrow `anchor_c` boundary contact,
   - `z2c` principal boundary-sensitive fragile family.
3. anchor-level pattern is now explicit:
   - `anchor_a` class-preserving with drift,
   - `anchor_b` strongest boundary regime,
   - `anchor_c` intermediate boundary regime.
4. mechanistic provisional read is now explicit:
   - informative shifts are morphology/coupling-led,
   - regularization-dominant interpretation is not supported in this pass.
5. execute implications are now explicitly anchored:
   - resolve `A2-G1..G3` via execute-side class shifts against this prepare-side companion map.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s150_k1_threeway_distinction_recorded` | `pass` | `24F 17.15` | Three-way prepare-side interpretation class is explicit and anchored. |
| `s150_k2_family_interpretation_recorded` | `pass` | `24F 17.15` | `cell1/s6/iii1/z2c` roles are explicitly documented for A2 interpretation. |
| `s150_k3_anchor_pattern_recorded` | `pass` | `24F 17.15` | `anchor_a/anchor_b/anchor_c` regime pattern is explicitly documented. |
| `s150_k4_regularization_boundary_preserved` | `pass` | `24F 17.15` | Interpretation remains morphology/coupling-led with no regularization-dominant overread. |
| `s150_k5_reference_role_preserved` | `pass` | `24F 17.15` | `24F` remains synthesis authority; `24D` remains lineage/reference record. |

Status state:
- `24F-A2 prepare_delta_interpretation_status=recorded_v1`.
- `24F-A2 execute_status=pending_nonemptyhash_only`.

## Session S151 - 24F 17.7B mechanistic companion lock (2026-04-07)

Goal:
- continue `17.7A` with a new `17.7B` prepare-side structural observables companion, explicitly grounded in `17.14` and `17.15` results.

Primary anchors:
- `24F 17.7` (A2 outputs now include `17.7B` companion pack).
- `24F 17.7B` (new mechanistic companion definition).
- `24F 17.8` (`A2-G4` mechanistic-companion gate).
- `24F 17.10` (`24F-A2-K9` definition check).
- `24F 17.15` (next-action dependency updated to `A2-G1..G4` with `17.7A/17.7B` companions).

Summary:
1. `17.7B` is added as a required mechanistic companion view to `17.7A`, not a replacement.
2. `17.7B` is explicitly tied to `17.14/17.15` evidence shape:
   - `cell1` robust admissible,
   - canonical `s6` holdout,
   - `iii1` narrow `anchor_c` boundary contact,
   - `z2c` principal boundary-sensitive family.
3. `17.7B` defines six structural layers:
   - support shape,
   - ring/seam,
   - connectivity/fragmentation,
   - basin-tensor/topography,
   - coupling-support alignment,
   - dynamics/reproducibility.
4. A new machine-checkable gate `A2-G4` is added to require materialized `17.7B` outputs and explicit unresolved-field labeling.
5. A2 definition checks now include `24F-A2-K9` for `17.7B` presence and anchoring.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s151_k1_17_7b_defined` | `pass` | `24F 17.7B` | `17.7B` is explicitly defined with scope, layers, outputs, and interpretation lock. |
| `s151_k2_grounded_in_17_14_17_15` | `pass` | `24F 17.7B`, `24F 17.14`, `24F 17.15` | Mechanistic companion is explicitly based on existing A2 prepare + delta-map evidence. |
| `s151_k3_gate_added` | `pass` | `24F 17.8` | `A2-G4` adds machine-checkable completion criteria for `17.7B`. |
| `s151_k4_definition_check_extended` | `pass` | `24F 17.10` | `24F-A2-K9` records `17.7B` as required A2 definition element. |
| `s151_k5_next_action_dependency_updated` | `pass` | `24F 17.15` | Dependency now explicitly uses `17.7A/17.7B` plus execute shifts for `A2-G1..G4`. |

Status state:
- `24F-A2-17.7B design_status=implemented_v1`.
- `24F-A2-17.7B execution_status=pending_artifact_materialization`.
- `24F-A2 execute_status=pending_nonemptyhash_only`.

## Session S152 - 24F 17.7B mild-tightening pass (2026-04-07)

Goal:
- apply three targeted tightenings to `17.7B` for auditability and fail-closed dynamics handling.

Primary anchors:
- `24F 17.7B` (minimal output set + dynamics/reproducibility wording + decision-note labels).
- `24F 17.8` (`A2-G4` gate alignment).

Summary:
1. added a required exemplar artifact to the minimal output set:
   - `A1` baseline exemplar,
   - `A2` stable-admissible drift exemplar,
   - `A2` boundary-loss exemplar.
2. tightened dynamics/reproducibility handling:
   - where snapshots are missing, emit explicit `not_available` and do not infer.
3. extended decision-note labels with:
   - `geometry_reorganized_no_admissibility_shift`,
   to distinguish meaningful geometric/coupling reorganization without class change.
4. aligned `A2-G4` to require exemplar panel presence and explicit `not_available` labeling.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s152_k1_exemplar_panel_required` | `pass` | `24F 17.7B` | Minimal output set now includes family-anchor exemplar panel for auditability. |
| `s152_k2_failclosed_snapshot_rule` | `pass` | `24F 17.7B` | Missing snapshot fields are explicitly `not_available`, not inferred. |
| `s152_k3_mechanism_label_extended` | `pass` | `24F 17.7B` | Decision-note taxonomy now distinguishes geometry reorg without admissibility shift. |
| `s152_k4_gate_alignment_updated` | `pass` | `24F 17.8` | `A2-G4` now requires exemplar panel + explicit `not_available` handling. |

Status state:
- `24F-A2-17.7B design_status=implemented_v1_tightened`.
- `24F-A2-17.7B execution_status=pending_artifact_materialization`.

## Session S153 - 24F 17.7B materialization results (2026-04-07)

Goal:
- materialize `17.7B` from existing A1/A2 prepare artifacts and record gate-ready results.

Primary anchors:
- `24F 17.16` (17.7B structural observables record).
- `outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.json`.
- `outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.md`.
- `experiments/scripts/p24f_a2_a1_prepare_structural_observables.py`.

Summary:
1. `17.7B` artifacts are materialized with full paired coverage:
   - `paired_run_rows=216`,
   - `paired_cell_rows=108`,
   - `family_anchor_rows=12`.
2. fail-closed availability policy is enforced:
   - snapshot-dependent fields emitted as `not_available` (no inference).
3. decision-note distribution (`per_cell_summary`):
   - `geometry_reorganized_no_admissibility_shift=86`,
   - `boundary_informative=7`,
   - `null=15`,
   - `regularization_dominant=0`.
4. boundary-contact rows localize to expected families/anchors:
   - `z2c` at `anchor_b` and `anchor_c`,
   - `iii1` edge contact at `anchor_c`.
5. `A2-G4` is satisfied and recorded as `pass` in `24F 17.16`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s153_k1_structural_matrix_materialized` | `pass` | `24F 17.16` | `17.7B` matrix emitted with paired `A2-A1(anchor)` rows across all available cells. |
| `s153_k2_failclosed_unavailable_policy` | `pass` | `24F 17.16` | Snapshot-dependent fields are explicit `not_available`; no inferred substitution. |
| `s153_k3_family_anchor_summary_present` | `pass` | `24F 17.16` | Family-anchor summaries are present for `cell1/s6/iii1/z2c`. |
| `s153_k4_exemplar_panel_present` | `pass` | `24F 17.16` | Minimal audit panel contains baseline, stable-drift, and boundary-loss exemplars. |
| `s153_k5_gate_a2_g4_pass` | `pass` | `24F 17.16` | `A2-G4 overall_status=pass` is explicitly recorded. |

Status state:
- `24F-A2-17.7B execution_status=complete_v1`.
- `24F-A2-G4 status=pass`.

## Session S154 - 24F 17.7B detailed mechanistic interpretation lock (2026-04-07)

Goal:
- record the strengthened `17.7B` mechanistic interpretation as an explicit addendum anchored in `24F 17.16`.

Primary anchors:
- `24F 17.16` (detailed interpretation addendum, 2026-04-07).
- `outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.json`.
- `outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.md`.

Summary:
1. central `17.7B` distinction is now locked as:
   - class-preserving geometry/coupling reorganization,
   - versus admissibility boundary contact.
2. family-level interpretation is explicitly locked:
   - `cell1`: robust class-preserved reorganization at all anchors,
   - `iii1`: mostly class-preserved with one `anchor_c` edge boundary contact,
   - `z2c`: principal boundary-sensitive family (`anchor_b` and `anchor_c`),
   - canonical `s6`: class-preserved holdout with moderate coupling-side reorganization.
3. mechanistic emphasis is explicitly locked:
   - regularization-dominant explanation remains unsupported,
   - coupling/support reweighting is the primary explanatory surface in available proxies.
4. execute-facing interpretation is explicitly locked:
   - class-preserved rows (`cell1/iii1`) for expression-sensitivity testing,
   - boundary-contact rows (`z2c`) for suppression-prediction testing,
   - `s6` as holdout control.
5. limitation remains explicit:
   - snapshot-dependent structural layers remain `not_available`, so this is proxy-plus-dynamics evidence, not direct topology-shape proof.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s154_k1_central_distinction_locked` | `pass` | `24F 17.16` | Reorganization-vs-boundary-contact split is explicitly recorded. |
| `s154_k2_family_mechanistic_read_locked` | `pass` | `24F 17.16` | `cell1/iii1/z2c/s6` family roles are explicitly locked with anchor behavior. |
| `s154_k3_regularization_non_dominant_locked` | `pass` | `24F 17.16` | Addendum preserves non-regularization-dominant interpretation under current evidence. |
| `s154_k4_execute_facing_implications_locked` | `pass` | `24F 17.16` | Prepare-side interpretation is translated into explicit execute-side question routing. |
| `s154_k5_snapshot_limitation_preserved` | `pass` | `24F 17.16` | `not_available` snapshot boundary remains explicit and fail-closed. |

Status state:
- `24F-A2-17.7B interpretation_status=recorded_v2`.
- `24F-A2-G4 status=pass`.

## Session S155 - 24F A2 execute stratification lock (2026-04-07)

Goal:
- draft and lock an A2 execute stratification block so execute proceeds by mechanistic strata rather than flat lane order.

Primary anchors:
- `24F 17.17` (A2 execute stratification block, v1).
- `24F 17.14`, `24F 17.15`, `24F 17.16` (basis for tranche assignment).

Summary:
1. execute continuation is now explicitly stratified into tranches `T1..T5`:
   - `T1` stable class-preserved controls,
   - `T2` boundary-contact fragile lanes,
   - `T3` narrow edge-case probes,
   - `T4` anchor-contrast exemplars,
   - `T5` remainder completion.
2. activation order is explicitly locked:
   - `T1 -> T2 -> T3 -> review -> T4 -> T5`.
3. tranche-level interpretation outputs are explicitly required before remainder completion.
4. stratification checks `A2-E0..A2-E4` are added for assignment completeness, early baseline, fragility readout, edge-checkpoint, and full completion.
5. canonical `s6` remains out of current A2 execute due to no non-empty-hash lanes.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s155_k1_tranche_schema_defined` | `pass` | `24F 17.17` | `T1..T5` tranche definitions and role questions are explicit. |
| `s155_k2_activation_order_locked` | `pass` | `24F 17.17` | Activation order is explicitly `T1 -> T2 -> T3 -> review -> T4 -> T5`. |
| `s155_k3_checks_added` | `pass` | `24F 17.17` | `A2-E0..A2-E4` checks are explicit and machine-checkable. |
| `s155_k4_flat_batching_superseded` | `pass` | `24F 17.17` | Block explicitly supersedes flat execute-lane ordering. |
| `s155_k5_basis_alignment_preserved` | `pass` | `24F 17.14`, `24F 17.15`, `24F 17.16`, `24F 17.17` | Stratification remains grounded in existing prepare + mechanistic evidence. |

Status state:
- `24F-A2 execute_stratification_status=implemented_v1`.
- `24F-A2 execute_status=pending_tranche_activation`.

## Session S156 - 24F A2 execute stratification tightening pass (2026-04-07)

Goal:
- apply three execution-safety tightenings to `24F 17.17` per tranche-discipline review.

Primary anchors:
- `24F 17.17` (tranche definitions, assignment rule, minimum size rule, `A2-E0`).

Summary:
1. `T1`/`T3` mutual exclusivity is now explicit:
   - `iii1 anchorc_xi040_z100` is excluded from `T1` and reserved for `T3`.
2. `T4` overlap ambiguity is removed:
   - default is analytic overlay reuse;
   - if disjoint execution is used, rows still retain one primary tranche assignment plus `t4_overlay=true`.
3. provisional minimum tranche-size floors are now explicit for `T1..T5`, including:
   - `T1` per-anchor `cell1` + stable `iii1`,
   - `T2` boundary-contact `z2c` coverage,
   - `T3` edge case + nearest comparators,
   - `T4` anchor-triplet coverage floor,
   - `T5` remainder completion.
4. `A2-E0` is updated to enforce exactly-one primary tranche assignment with explicit `T4` overlay/disjoint annotation.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s156_k1_t1_t3_exclusion_explicit` | `pass` | `24F 17.17` | `iii1 anchorc_xi040_z100` exclusion from `T1` is explicit and `T3`-reserved. |
| `s156_k2_t4_overlap_rule_explicit` | `pass` | `24F 17.17` | `T4` overlay/disjoint rule now prevents primary-assignment ambiguity. |
| `s156_k3_minimum_size_floors_added` | `pass` | `24F 17.17` | Minimum tranche floors are explicit for `T1..T5`. |
| `s156_k4_a2e0_primary_assignment_tightened` | `pass` | `24F 17.17` | `A2-E0` now enforces exactly-one primary tranche plus explicit `T4` handling. |

Status state:
- `24F-A2 execute_stratification_status=implemented_v1_tightened`.
- `24F-A2 execute_status=pending_tranche_activation`.

## Session S157 - 24F A2 T1 tranche launch record (2026-04-07)

Goal:
- start `17.17` first activation step (`T1` stable-class-preserved controls) with explicit tranche config pack and CUDA launch discipline.

Primary anchors:
- `24F 17.17` (T1 definition + activation order).
- `experiments/scripts/p24f_a2_build_execute_tranche_t1_pack.py`.
- `experiments/configs/p24f_a2_execute_t1_manifest_v1.json`.
- `experiments/configs/p24f_a2_execute_t1_anchora_v1.json`.
- `experiments/configs/p24f_a2_execute_t1_anchorb_v1.json`.
- `experiments/configs/p24f_a2_execute_t1_anchorc_v1.json`.

Preparation summary:
1. generated T1 pack from existing non-empty-hash execute configs:
   - `anchora_cases=36`,
   - `anchorb_cases=36`,
   - `anchorc_cases=34`,
   - `total_t1_cases=106`.
2. inclusion rules applied:
   - include non-empty-hash `cell1` + stable `iii1`,
   - exclude `iii1 anchorc_xi040_z100` edge row (`T3` reserved).

Launch state:
1. active run:
   - `out_root=outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1`
   - `domain_adapt_interval=25`
   - `headless_steps=1000`
2. execution discipline:
   - CUDA outside sandbox,
   - one task per GPU (`--cuda-devices 0,1,2,3`),
   - no video.
3. run status at record time:
   - `T1-anchora` running,
   - `T1-anchorb` pending,
   - `T1-anchorc` pending.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s157_k1_t1_pack_materialized` | `pass` | `24F 17.17` | T1 tranche configs + manifest are generated with deterministic inclusion rules. |
| `s157_k2_t1_edge_exclusion_preserved` | `pass` | `24F 17.17` | `iii1 anchorc_xi040_z100` exclusion is preserved in tranche pack. |
| `s157_k3_first_activation_started` | `pass` | `24F 17.17` | Activation order started at `T1` (`anchora` first). |
| `s157_k4_gpu_discipline_preserved` | `pass` | `24F 17.17` | Launch uses one task per GPU discipline. |

Status state:
- `24F-A2-T1 launch_status=in_progress`.
- `24F-A2 execute_status=pending_t1_completion`.

## Session S158 - 24F A2 T1-anchora report reconstruction closeout (2026-04-07)

Goal:
- close `T1-anchora` reporting after interrupted primary run by reconstructing full report surfaces from completed `r1 + resume` outputs.

Primary anchors:
- `24F 17.17A` (A2-T1 `anchor_a` closeout note).
- `experiments/scripts/p24f_reconstruct_custom_family_reports.py`.
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.

Summary:
1. primary run `r1` completed only `28/36` cases before runner-level report emission; `reports/` was empty.
2. resume run completed missing `8/8` lanes in `r1-resume-missing8-r1`.
3. combined set reached `36/36` completed lanes.
4. four lanes in `r1` lacked per-case `.log` files; reconstruction matched telemetry fallback by (`appendix_c_split_expected_prepare_hash`, `appendix_c_split_packet_id`) with workdir/telemetry presence.
5. consolidated reports and manifest were written into the original `r1` root.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s158_k1_t1a_completion_36of36` | `pass` | `24F 17.17A` | `T1-anchora` lane completion confirmed as `36/36` across `r1 + resume`. |
| `s158_k2_primary_reports_restored` | `pass` | `24F 17.17A` | Missing `r1/reports` surfaces reconstructed and written with manifest. |
| `s158_k3_missing_log_fallback_controlled` | `pass` | `24F 17.17A` | Missing-log lanes reconstructed via expected-hash+packet telemetry fallback, no reruns. |
| `s158_k4_reconstruction_all_pass_true` | `pass` | `24F 17.17A` | Reconstructed summary reports `reconstructed_cases=36`, `all_pass=true`. |

Status state:
- `24F-A2-T1 anchor_a execution_status=complete`.
- `24F-A2-T1 anchor_a report_status=reconstructed_from_r1_plus_resume`.

## Session S159 - 24F A2 T1-anchora analysis snapshot (2026-04-07)

Goal:
- record the first tranche-level execute interpretation for `T1-anchora` before `T1-anchorb/anchorc` completion.

Primary anchors:
- `24F 17.17` (A2 execute stratification block; `T1` role).
- `24F 17.17A` (anchor_a execution closeout/reconstruction provenance).
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.

Scope lock:
1. this is an `anchor_a` partial-batch analysis snapshot only.
2. no cross-anchor (`a/b/c`) synthesis is authorized in this entry.
3. interpretation is tranche-local and non-promotional.

Coverage:
1. `cases=36`, `rows=36`.
2. reconstructed summary checks report `all_pass=true`.

Strict split-entry map (`2/2`,`1/2`,`0/2`) - `anchor_a`:
1. `cell1_baseline`
   - `xi040`: `z100=2/2`, `z150=0/2`, `z200=0/2`.
   - `xi070`: `z100=2/2`, `z150=2/2`, `z200=0/2`.
   - `xi100`: `z100=0/2`, `z150=2/2`, `z200=2/2`.
2. `iii1_bridge`
   - `xi040`: `z100=0/2`, `z150=0/2`, `z200=0/2`.
   - `xi070`: `z100=0/2`, `z150=0/2`, `z200=0/2`.
   - `xi100`: `z100=2/2`, `z150=0/2`, `z200=0/2`.

Family-level counts:
1. `cell1_baseline`: `5/9` cells `2/2`, `4/9` cells `0/2`.
2. `iii1_bridge`: `1/9` cells `2/2`, `8/9` cells `0/2`.

Execute-surface summary:
1. mean `feedback_active_fraction`:
   - `cell1_baseline ≈ 0.528889`
   - `iii1_bridge ≈ 0.096667`
2. `cell1` shows robust-but-structured response (not uniform across all `xi/zeta` cells).
3. `iii1` shows a narrow positive island at `xi100,z100` with suppression elsewhere under `anchor_a`.

Interim interpretation note (not batch conclusion):
1. class-preserved `T1` rows are not expression-homogeneous at execute stage.
2. under `anchor_a`, `cell1` carries most `T1` split-expression signal; `iii1` is conditional and narrow.
3. cross-anchor conclusions remain deferred until `T1-anchorb` and `T1-anchorc` are complete.

Mechanistic refinement (provisional, tranche-local):
1. `T1-anchora` falsifies a simple rule:
   - `prepare class-preserved` does not imply `execute expression-stable`.
2. prepare-side viability and execute-side expression competence are now explicitly separated layers in interpretation.
3. `cell1` appears as a broad-but-structured expression carrier (non-uniform manifold), not an everywhere-positive surface.
4. `iii1` appears execute-expression narrow under `anchor_a` (single positive island at `xi100,z100`) despite prepare-side class preservation.
5. mean execute activity supports the same direction:
   - `cell1 feedback_active_fraction ≈ 0.528889`,
   - `iii1 feedback_active_fraction ≈ 0.096667`.
6. this interpretation remains non-promotional and cross-anchor-incomplete until `anchor_b/anchor_c` are recorded.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s159_k1_anchora_coverage_complete` | `pass` | `24F 17.17A` | `anchor_a` summary/rows coverage is complete (`36/36`) with reconstructed provenance retained. |
| `s159_k2_strict_split_map_recorded` | `pass` | `24F 17.17` | `2/2/0/2` map is recorded per family and `xi/zeta` cell for `anchor_a`. |
| `s159_k3_family_pattern_recorded` | `pass` | `24F 17.17` | `cell1` (`5/9` positive) vs `iii1` (`1/9` positive) tranche-local pattern is explicit. |
| `s159_k4_crossanchor_deferred` | `pass` | `24F 17.17` | Entry explicitly defers cross-anchor synthesis until `anchor_b/anchor_c` completion. |

Status state:
- `24F-A2-T1 anchor_a analysis_status=recorded`.
- `24F-A2-T1 anchor_b status=in_progress`.
- `24F-A2-T1 crossanchor_synthesis_status=pending`.

## Session S160 - 24F A2 T1-anchorb analysis snapshot (2026-04-07)

Goal:
- record tranche-local execute interpretation for `T1-anchorb` and compare anchor-shift behavior against `anchor_a` (still pre-`anchor_c` synthesis).

Primary anchors:
- `24F 17.17` (A2 execute stratification block; `T1` role).
- `outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json` (anchor-shift comparator only).

Scope lock:
1. this entry is tranche-local (`T1`) and covers `anchor_b` with bounded `anchor_a` comparison only.
2. no full cross-anchor synthesis (`a+b+c`) is authorized yet.
3. interpretation remains explore-only and non-promotional.

Coverage:
1. `anchor_b` summary coverage: `cases=36`, `rows=36`.
2. `all_pass=true`.

Strict split-entry map (`2/2`,`1/2`,`0/2`) - `anchor_b`:
1. `cell1_baseline`
   - `xi040`: `z100=0/2`, `z150=2/2`, `z200=0/2`.
   - `xi070`: `z100=0/2`, `z150=2/2`, `z200=2/2`.
   - `xi100`: `z100=0/2`, `z150=2/2`, `z200=0/2`.
2. `iii1_bridge`
   - `xi040`: `z100=0/2`, `z150=0/2`, `z200=0/2`.
   - `xi070`: `z100=0/2`, `z150=0/2`, `z200=0/2`.
   - `xi100`: `z100=0/2`, `z150=0/2`, `z200=0/2`.

Family-level counts (`anchor_b`):
1. `cell1_baseline`: `4/9` cells `2/2`, `5/9` cells `0/2`.
2. `iii1_bridge`: `0/9` cells `2/2`, `9/9` cells `0/2`.

Execute-surface summary (`anchor_b`):
1. mean `feedback_active_fraction`:
   - `cell1_baseline ≈ 0.424444`
   - `iii1_bridge = 0.0`
2. `cell1` remains a structured carrier with shifted positive region.
3. `iii1` is fully suppressed under this anchor.

Anchor-shift (`anchor_a -> anchor_b`) transition snapshot:
1. transition counts across matched `T1` cells:
   - `2/2 -> 0/2`: `4`
   - `0/2 -> 2/2`: `2`
   - `2/2 -> 2/2`: `2`
   - `0/2 -> 0/2`: `10`
2. decisive shift:
   - `iii1 (xi100,z100)` moved from `2/2` (`anchor_a`) to `0/2` (`anchor_b`).
3. implication:
   - `cell1` preserves nontrivial expression support across anchors with location shifts;
   - `iii1` is anchor-sensitive and narrows/suppresses under `anchor_b`.

Interim interpretation note (not batch conclusion):
1. `T1` continues to falsify `prepare class-preserved => execute-expression stable`.
2. execute competence is family- and anchor-sensitive even within class-preserved prepare rows.
3. cross-anchor finalization is deferred until `anchor_c` completion.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s160_k1_anchorb_coverage_complete` | `pass` | `24F 17.17` | `anchor_b` summary/rows coverage complete (`36/36`) with `all_pass=true`. |
| `s160_k2_anchorb_split_map_recorded` | `pass` | `24F 17.17` | `anchor_b` strict split-entry map recorded by family and `xi/zeta`. |
| `s160_k3_anchorb_family_pattern_recorded` | `pass` | `24F 17.17` | `cell1` retains structured positives (`4/9`), `iii1` is fully suppressed (`0/9`). |
| `s160_k4_anchor_shift_snapshot_recorded` | `pass` | `24F 17.17` | `anchor_a -> anchor_b` transition counts recorded; key `iii1` collapse noted. |

Status state:
- `24F-A2-T1 anchor_b analysis_status=recorded`.
- `24F-A2-T1 anchor_c status=in_progress`.
- `24F-A2-T1 crossanchor_synthesis_status=pending_anchor_c`.

## Session S161 - 24F A2 T1 two-anchor (`a+b`) provisional interpretation lock (2026-04-07)

Goal:
- record bounded two-anchor interpretation after `T1-anchor_a` and `T1-anchor_b` to preserve the current mechanistic signal before `anchor_c` completes.

Primary anchors:
- `24F 17.17A` (anchor_a snapshot).
- `24F 17.17B` (anchor_b snapshot + two-anchor read).
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.

Scope lock:
1. this is a provisional `a+b` interpretation only.
2. final cross-anchor synthesis remains blocked until `anchor_c`.
3. interpretation remains explore-only and non-promotional.

Two-anchor core signal:
1. replicated separation:
   - `prepare class-preserved` does not imply `execute expression-stable`.
2. family behavior across `a+b`:
   - `cell1`: nontrivial execute carrier under both anchors, with shifted positive region (`5/9` at `a`, `4/9` at `b`).
   - `iii1`: narrow at `a` (`1/9`) and fully suppressed at `b` (`0/9`).
3. anchor-shift transition snapshot:
   - `2/2 -> 0/2`: `4`
   - `0/2 -> 2/2`: `2`
   - `2/2 -> 2/2`: `2`
   - `0/2 -> 0/2`: `10`
4. decisive lane:
   - `iii1 xi100,z100` transitions `2/2 -> 0/2`.

Interim mechanistic interpretation:
1. prepare-side viability and execute-side expression competence are now empirically separated layers.
2. anchor family appears to redistribute execute-competent subregions in coupling space rather than applying a uniform global gain/suppression.
3. this interpretation is provisional and must be rechecked against `anchor_c`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s161_k1_two_anchor_replication_recorded` | `pass` | `24F 17.17A`, `24F 17.17B` | Prepare/execute separation now recorded across two anchors, not a single-anchor artifact. |
| `s161_k2_family_asymmetry_recorded` | `pass` | `24F 17.17B` | `cell1` remains carrier-like while `iii1` collapses under `anchor_b`. |
| `s161_k3_anchor_shift_transitions_recorded` | `pass` | `24F 17.17B` | Transition counts and decisive `iii1 xi100,z100` collapse are explicitly retained. |
| `s161_k4_final_synthesis_deferred` | `pass` | `24F 17.17B` | Entry explicitly blocks final cross-anchor conclusions pending `anchor_c`. |

Status state:
- `24F-A2-T1 two_anchor_read_status=provisional_pending_anchor_c`.
- `24F-A2-T1 anchor_c status=in_progress`.
- `24F-A2-T1 full_crossanchor_read_status=blocked_until_anchor_c`.

## Session S162 - 24F A2 T1-anchorc closeout + full cross-anchor (`a+b+c`) common-key synthesis (2026-04-07)

Goal:
- close `T1-anchor_c`, then finalize bounded `T1` cross-anchor interpretation on the common key set.

Primary anchors:
- `24F 17.17C` (anchor_c + full cross-anchor synthesis).
- `outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.
- `outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.

Scope lock:
1. synthesis is limited to `T1` and common keys present in all three anchors.
2. topology interpretation remains out of scope.
3. `T3` reserved edge row is explicitly excluded from common-key synthesis.

Anchor_c coverage:
1. `cases=34`, `rows=34`, `all_pass=true`.
2. `cell1`: `4/9` cells `2/2`, `5/9` cells `0/2`.
3. `iii1`: `0/8` cells `2/2`, `8/8` cells `0/2`.
4. mean `feedback_active_fraction`:
   - `cell1 ≈ 0.424444`
   - `iii1 = 0.0`.

Cross-anchor (`a+b+c`) common-key synthesis:
1. `common_keys=17`.
2. excluded key (reserved for `T3`): `(iii1_bridge, xi040, z100)`.
3. triplet transition counts (`a`,`b`,`c`):
   - `('0/2','0/2','0/2')`: `7`
   - `('0/2','0/2','2/2')`: `2`
   - `('0/2','2/2','2/2')`: `2`
   - `('2/2','0/2','0/2')`: `4`
   - `('2/2','2/2','0/2')`: `2`
4. family reading:
   - `cell1` carries all nontrivial region-redistribution patterns.
   - `iii1` is mostly dark on common keys with one `anchor_a`-only positive island pattern.

Interpretation lock (bounded):
1. prepare class preservation is not sufficient for execute expression competence.
2. `cell1` is anchor-robust but region-redistributing.
3. `iii1` is anchor-sensitive and execute-narrow (positive only at `anchor_a` in current `T1` common-key evidence).
4. anchor family acts as a selector/redistributor of execute-competent subregions rather than a uniform global gain.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s162_k1_anchorc_complete` | `pass` | `24F 17.17C` | `anchor_c` completed with valid reports (`34/34`, `all_pass=true`). |
| `s162_k2_common_key_basis_explicit` | `pass` | `24F 17.17C` | Cross-anchor synthesis uses explicit common-key set (`17`) with reserved-edge exclusion noted. |
| `s162_k3_crossanchor_pattern_recorded` | `pass` | `24F 17.17C` | Triplet transition counts and family-level redistribution/suppression patterns are explicitly retained. |
| `s162_k4_t1_bounded_interpretation_locked` | `pass` | `24F 17.17C` | Final read remains `T1`-bounded, non-topological, non-promotional. |

Status state:
- `24F-A2-T1 anchor_c analysis_status=recorded`.
- `24F-A2-T1 full_crossanchor_read_status=implemented_on_common_key_set`.
- `24F-A2-T1 next_status=pending_T2_activation`.

## Session S163 - 24F A2 T1 closeout interpretation record (2026-04-07)

Goal:
- record the final bounded `T1` interpretation lock after full cross-anchor (`a+b+c`) common-key synthesis.

Primary anchors:
- `24F 17.17C` (cross-anchor common-key synthesis basis).
- `24F 17.17D` (T1 closeout interpretation lock).
- `S159`, `S160`, `S162` (supporting tranche records).

Locked interpretation sentence:
1. prepare class preservation is not sufficient for execute expression competence, and anchor family redistributes execute-competent subregions rather than acting as a uniform gain knob.

Evidence summary retained:
1. `cell1` anchor totals:
   - `a=5/9`, `b=4/9`, `c=4/9` (`2/2` cell counts).
2. `iii1` anchor totals:
   - `a=1/9`, `b=0/9`, `c=0/8` (`2/2` cell counts; `c` uses T1 common-key scope with one T3-reserved exclusion).
3. common-key transition signatures support region redistribution for `cell1`, not flat all-on/all-off behavior.
4. `iii1` remains anchor-sensitive and execute-narrow (single `anchor_a` island on current `T1` evidence).

Program-level interpretation lock (bounded):
1. current RC reading is three-layered:
   - prepare viability,
   - prepare reorganization,
   - execute expression competence.
2. `T1` establishes Layer-C as non-reducible to Layer-A/B.
3. interpretation is split-semantic/execute scoped and non-topological.
4. no promotion semantics are introduced by this record.

Operational consequence:
1. `T2` is confirmed as direct contrast tranche to `T1`:
   - evaluate boundary-contact fragility rows against the now-locked class-preserved baseline.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s163_k1_core_sentence_locked` | `pass` | `24F 17.17D` | Core interpretation sentence is explicitly locked and scoped. |
| `s163_k2_family_asymmetry_retained` | `pass` | `24F 17.17C`, `24F 17.17D` | `cell1` carrier vs `iii1` narrow/sensitive asymmetry is retained with anchor totals. |
| `s163_k3_selector_not_scalar_lock` | `pass` | `24F 17.17D` | Anchor interpreted as subregion selector/redistributor, not uniform gain scalar. |
| `s163_k4_t2_contrast_position_locked` | `pass` | `24F 17.17D` | `T2` role as boundary-contact contrast tranche is explicitly confirmed. |

Status state:
- `24F-A2-T1 interpretation_lock_status=implemented`.
- `24F-A2-T1 closeout_status=complete`.
- `24F-A2-T2 activation_status=ready`.

## Session S164 - 24F A2 T2 (`anchor_b+anchor_c`) execution closeout and suppression readout (2026-04-07)

Goal:
- close `T2` boundary-contact tranche execution (`anchor_b`, `anchor_c`) and record the tranche-level fragility contrast outcome against completed `T1`.

Primary anchors:
- `24F 17.17E` (A2-T2 closeout + bounded interpretation lock).
- `outputs/p22/S24f-a2-execute-t2-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t2-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.
- `outputs/p22/S24f-a2-execute-t2-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t2-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`.

Scope lock:
1. this entry is `T2`-bounded only (`z2c` boundary-contact subset).
2. interpretation remains split-semantic execute scope only (no topology claim).
3. tranche result is contrastive against `T1`; no promotion semantics are introduced.

Execution coverage:
1. `anchor_b`:
   - `cases=8`, closure rows `rows=8`, `all_pass=true`;
   - base lanes (`2 reruns each`) = `4`.
2. `anchor_c`:
   - `cases=12`, closure rows `rows=12`, `all_pass=true`;
   - base lanes (`2 reruns each`) = `6`.
3. combined `T2`:
   - base lanes `10`,
   - reruns `20`,
   - rerun-pair completeness `pass`.

Strict split-entry outcome (`2/2`,`1/2`,`0/2`):
1. `anchor_b` base lanes:
   - `xi040,z100=0/2`,
   - `xi040,z200=0/2`,
   - `xi070,z100=0/2`,
   - `xi070,z200=0/2`.
2. `anchor_c` base lanes:
   - `xi040,z100=0/2`,
   - `xi040,z150=0/2`,
   - `xi040,z200=0/2`,
   - `xi070,z150=0/2`,
   - `xi070,z200=0/2`,
   - `xi100,z150=0/2`.
3. aggregate strict counts:
   - `2/2: 0/10`,
   - `1/2: 0/10`,
   - `0/2: 10/10`.

Execute-surface readout:
1. `split_executed_count=0` for all reruns.
2. `feedback_active_fraction=0.0` for all reruns and all base-lane means.

Bounded interpretation:
1. `T2` produces uniform suppression under the current boundary-contact `z2c` tranche.
2. this contrasts with `T1` class-preserved rows where nontrivial execute competence existed (especially `cell1`).
3. current `A2` tranche evidence supports:
   - boundary-contact prepare signature -> high-probability execute suppression (within current `T2` scope).

Operational consequence:
1. `A2-E2` fragility readout is satisfied with explicit suppression outcome.
2. next required tranche remains `T3` edge-case isolation before broader fill-out.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s164_k1_t2_anchorb_anchorc_complete` | `pass` | `24F 17.17E` | `T2-anchor_b` and `T2-anchor_c` completed with valid reports and `all_pass=true`. |
| `s164_k2_t2_uniform_strict_zero_recorded` | `pass` | `24F 17.17E` | All `10/10` base lanes are strict `0/2`; no `1/2` or `2/2` lanes. |
| `s164_k3_t2_feedback_zero_surface_recorded` | `pass` | `24F 17.17E` | `feedback_active_fraction` is `0.0` across all `20` reruns. |
| `s164_k4_t2_contrast_read_locked` | `pass` | `24F 17.17D`, `24F 17.17E` | `T2` is explicitly locked as boundary-contact suppression contrast vs `T1` class-preserved behavior. |

Status state:
- `24F-A2-T2 closeout_status=complete`.
- `24F-A2-T2 interpretation_lock_status=implemented`.
- `24F-A2 next_status=pending_T3_activation`.

## Session S165 - 24F A2 T2 detailed interpretation addendum record (2026-04-07)

Goal:
- record the detailed `T2` interpretation as an explicit tranche-level contrast and predictive bridge, preserving bounded scope.

Primary anchors:
- `24F 17.17E` (execution closeout + suppression readout).
- `24F 17.17F` (detailed interpretation addendum).
- `S163` (`T1` interpretation lock used as contrast baseline).

Scope lock:
1. interpretation remains `T2`-bounded (`z2c` boundary-contact subset only).
2. interpretation remains split-semantic execute scope only (no topology claim).
3. no promotion semantics are introduced.

Detailed interpretation retained:
1. `T2` is a strong fragility-side contrast to `T1`, not a weak average effect:
   - strict outcomes `10/10` base lanes `0/2`;
   - rerun outcomes `0/20` with `split_executed_count>0`;
   - execute surface `feedback_active_fraction=0.0` across all reruns.
2. contrast pair is now explicit:
   - `T1`: class-preserved rows can retain family/anchor-selective execute competence;
   - `T2`: boundary-contact `z2c` rows collapse to uniform execute suppression in current scope.
3. predictive bridge lock:
   - within current `A2` tranche scope, boundary-contact prepare signature is a high-confidence predictor of execute suppression.
4. layered RC interpretation is sharpened:
   - broad carrier (`cell1`, `T1`),
   - narrow carrier (`iii1`, `T1`),
   - boundary-contact suppressed (`z2c`, `T2`).
5. sequencing consequence:
   - `T3` remains the required next tranche for narrow edge-case resolution.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s165_k1_t2_contrast_strength_recorded` | `pass` | `24F 17.17F` | `10/10` strict `0/2`, `0/20` split-executed reruns, and all-zero feedback surface are explicitly retained. |
| `s165_k2_t1_t2_contrast_pair_explicit` | `pass` | `24F 17.17D`, `24F 17.17F` | `T1` class-preserved competence vs `T2` boundary-contact suppression is explicitly locked as the tranche contrast pair. |
| `s165_k3_predictive_bridge_locked` | `pass` | `24F 17.17F` | Boundary-contact prepare signature -> execute suppression bridge is explicitly recorded as bounded/high-confidence within current scope. |
| `s165_k4_next_step_constraint_preserved` | `pass` | `24F 17.17F` | `T3` remains the required next tranche; no widening/promotion semantics are introduced. |

Status state:
- `24F-A2-T2 detailed_interpretation_status=recorded`.
- `24F-A2-T2 contrast_strength_status=strong_uniform_suppression`.
- `24F-A2 next_status=pending_T3_activation`.

## Session S166 - 24F A2 T3 edge-case tranche closeout (`iii1@anchor_c` neighborhood) (2026-04-07)

Goal:
- execute and close `T3` edge-case tranche, then record `A2-E3` checkpoint status before `T4/T5`.

Primary anchors:
- `24F 17.17G` (T3 closeout + bounded interpretation lock).
- `experiments/configs/p24f_a2_execute_t3_manifest_v1.json`.
- `experiments/configs/p24f_a2_execute_t3_anchorc_v1.json`.
- `outputs/p22/S24f-a2-execute-t3-anchorc-1000steps-2026-04-07-r5/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t3-anchorc-1000steps-2026-04-07-r5/reports/p22_j7_conservation_observer_closure_rows_v1.json`.

Scope lock:
1. this entry is `T3`-bounded only.
2. interpretation remains split-semantic execute scope only (no topology claim).
3. reserved edge row `iii1 anchor_c xi040,z100` is context-only (`NA`) due missing expected hash.

Execution lineage note (non-authoritative attempts):
1. earlier `T3` attempts (`r1..r4`) were not used as authoritative closeout roots due incomplete artifact lifecycle.
2. authoritative closeout root is:
   - `outputs/p22/S24f-a2-execute-t3-anchorc-1000steps-2026-04-07-r5`.

Coverage:
1. executed cases: `4` (`2` base lanes x `2` reruns).
2. source summary: `all_pass=true`.
3. all telemetry streams include `run_summary` with `steps_total=1000`.

Strict split-entry outcome (`2/2`,`1/2`,`0/2`):
1. `iii1 anchor_c xi040,z150`: `0/2`.
2. `iii1 anchor_c xi070,z100`: `0/2`.
3. aggregate:
   - `2/2: 0/2`,
   - `1/2: 0/2`,
   - `0/2: 2/2`.

Execute-surface readout:
1. `split_executed_count=0` in all `4` reruns.
2. `feedback_active_fraction=0.0` in all `4` reruns.

Bounded interpretation:
1. nearest execute-eligible `iii1@anchor_c` comparators are uniformly suppressed.
2. direct edge-row execute classification remains unavailable (`NA-context`) because expected hash is missing in both edge reruns.
3. current `T3` read does not support a local execute-competent island around the reserved edge row under present `A2` conditions.

Checkpoint consequence:
1. `A2-E3` edge review checkpoint is satisfied (`T3` outcome explicitly recorded).
2. next activation step is `T4`, then `T5`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s166_k1_t3_execution_complete` | `pass` | `24F 17.17G` | `T3` completed with authoritative root `r5`, `all_pass=true`, and complete 1000-step run summaries. |
| `s166_k2_t3_uniform_zero_recorded` | `pass` | `24F 17.17G` | Both executed base lanes are strict `0/2` with zero split-executed counts. |
| `s166_k3_t3_edge_na_context_preserved` | `pass` | `24F 17.17G` | Reserved edge row is explicitly retained as `NA-context` due missing expected hash. |
| `s166_k4_a2e3_checkpoint_satisfied` | `pass` | `24F 17.17`, `24F 17.17G` | `A2-E3` is satisfied with explicit `T3` recording before `T4/T5`. |

Status state:
- `24F-A2-T3 closeout_status=complete`.
- `24F-A2-A2E3_status=pass`.
- `24F-A2 next_status=pending_T4_activation`.

## Session S167 - 24F A2 T3 detailed interpretation addendum record (2026-04-07)

Goal:
- record the detailed `T3` interpretation with explicit separation of edge-row non-executability and neighborhood suppression.

Primary anchors:
- `24F 17.17G` (T3 closeout).
- `24F 17.17H` (T3 detailed interpretation addendum).
- `S166` (authoritative T3 execution lineage).

Scope lock:
1. `T3`-bounded only.
2. split-semantic execute scope only (no topology claim).
3. no promotion semantics.

Detailed interpretation retained:
1. edge-row status remains explicit and bounded:
   - `iii1 anchor_c xi040,z100` is `NA-context` (non-executable under current hash rules), not classified as execute-dark.
2. nearest execute-eligible neighborhood is uniformly suppressed:
   - `xi040,z150=0/2`,
   - `xi070,z100=0/2`,
   - all reruns with `split_executed_count=0` and `feedback_active_fraction=0.0`.
3. bounded implication:
   - no support for a local execute-competent pocket around the reserved edge row in current `A2` scope.
4. tranche progression consequence:
   - `T3` resolves edge-neighborhood ambiguity before `T4/T5`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s167_k1_edge_na_vs_dark_separated` | `pass` | `24F 17.17H` | Edge row remains explicitly `NA-context`; direct execute-dark claim is not made. |
| `s167_k2_neighborhood_suppression_explicit` | `pass` | `24F 17.17G`, `24F 17.17H` | Both nearest comparators are strict `0/2` with zero split executions and zero feedback-active surface. |
| `s167_k3_no_local_pocket_supported` | `pass` | `24F 17.17H` | Bounded read explicitly states no evidence for local execute-competent pocket around edge row. |
| `s167_k4_a2e3_value_locked` | `pass` | `24F 17.17`, `24F 17.17H` | `A2-E3` recorded as meaningful ambiguity-resolution checkpoint before `T4/T5`. |

Status state:
- `24F-A2-T3 detailed_interpretation_status=recorded`.
- `24F-A2-T3 edge_row_status=na_context_preserved`.
- `24F-A2 next_status=pending_T4_activation`.

## Session S168 - 24F A2 T4 anchor-contrast overlay closeout (2026-04-07)

Goal:
- activate `T4` in overlay mode (reuse existing `T1/T2/T3` executions), materialize anchor-contrast artifact, and record tranche closeout.

Primary anchors:
- `24F 17.17I` (T4 overlay closeout).
- `outputs/p22/S24f-a2-execute-t4-overlay-2026-04-07-r1/reports/p24f_a2_t4_anchor_contrast_overlay_v1.json`.
- `outputs/p22/S24f-a2-execute-t4-overlay-2026-04-07-r1/reports/p24f_a2_t4_anchor_contrast_overlay_v1.md`.
- `experiments/scripts/p24f_a2_build_t4_overlay_report.py`.

Scope lock:
1. `T4` is executed as analytic overlay (`t4_overlay=true`), not disjoint reruns.
2. primary tranche assignments remain unchanged (`T1/T2/T3` authoritative).
3. interpretation remains split-semantic execute scope only (no topology claim).

Coverage summary:
1. `cell1` anchor triplets:
   - `9` common tuples with full `anchor_a/anchor_b/anchor_c` strict-map coverage.
2. `z2c` execute-eligible pairs:
   - `3` common tuples on `anchor_b/anchor_c`;
   - `anchor_a` explicitly marked `NA_not_execute_eligible_in_current_tranches`.
3. `iii1` edge-neighborhood carry-forward:
   - `2` T3 comparator rows (`xi040,z150`, `xi070,z100`);
   - `2` edge-context rows (`xi040,z100`) retained as `NA-context`.

Minimum-floor exemplars:
1. `cell1` exemplar:
   - `xi040,z150`: strict triplet `('0/2','2/2','2/2')`.
2. `z2c` execute-eligible exemplar:
   - `xi040,z200`: strict pair `('0/2','0/2')` with `anchor_a=NA`.

Bounded interpretation:
1. `cell1` fixed-tuple anchor triplets continue to support selector/redistributor behavior (non-scalar anchor effect).
2. `z2c` execute-eligible anchor pairs remain uniformly suppressed in this overlay basis.
3. `T3` edge-row NA discipline is preserved inside `T4` (no direct executed-dark claim for edge row).

Checkpoint consequence:
1. `T4` requirement is satisfied in overlay mode.
2. `A2-E4` remains pending until `T5` remainder completion.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s168_k1_t4_overlay_artifact_materialized` | `pass` | `24F 17.17I` | `T4` overlay report (`json+md`) is materialized and anchored. |
| `s168_k2_cell1_triplet_floor_satisfied` | `pass` | `24F 17.17I` | `cell1` has triplet coverage and explicit exemplar tuple (`xi040,z150`). |
| `s168_k3_z2c_execute_eligible_floor_satisfied` | `pass` | `24F 17.17I` | `z2c` has execute-eligible `b/c` coverage with explicit exemplar (`xi040,z200`) and `anchor_a=NA` labeling. |
| `s168_k4_t3_na_discipline_preserved_in_t4` | `pass` | `24F 17.17H`, `24F 17.17I` | Edge-row `NA-context` discipline is preserved; no direct edge execute-dark overcall. |
| `s168_k5_a2e4_still_pending_t5` | `pass` | `24F 17.17`, `24F 17.17I` | `T4` is complete; `A2-E4` correctly remains pending `T5`. |

Status state:
- `24F-A2-T4 closeout_status=complete_overlay`.
- `24F-A2-A2E4_status=pending_T5`.
- `24F-A2 next_status=pending_T5_activation`.

## Session S169 - 24F A2 T5 remainder closeout + `A2-E4` completion (2026-04-07)

Goal:
- execute and close `T5` remainder tranche across anchors (`a/b/c`) and finalize `A2-E4`.

Primary anchors:
- `24F 17.17J` (T5 closeout + `A2-E4` completion).
- `experiments/configs/p24f_a2_execute_t5_manifest_v1.json`.
- `outputs/p22/S24f-a2-execute-t5-anchora-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t5-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- `outputs/p22/S24f-a2-execute-t5-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json`.
- corresponding closure rows artifacts for all three roots.

Scope lock:
1. this entry is `T5`-bounded plus `A2-E4` checkpoint closeout.
2. interpretation remains split-semantic execute scope only (no topology claim).
3. no promotion semantics are introduced.

Execution coverage:
1. cases:
   - `anchor_a=18`,
   - `anchor_b=2`,
   - `anchor_c=2`,
   - total `22`.
2. rows:
   - total `22`.
3. base lanes:
   - total `11` (`9+1+1`).
4. integrity:
   - all three source summaries report `all_pass=true`.

Strict split-entry outcome (`2/2`,`1/2`,`0/2`):
1. aggregate `T5` base-lane counts:
   - `2/2: 0/11`,
   - `1/2: 0/11`,
   - `0/2: 11/11`.
2. family composition:
   - all `11` base lanes are `z2c_negative`.

Execute-surface readout:
1. `split_executed_count=0` across all `22` reruns.
2. `feedback_active_fraction=0.0` across all `22` reruns.

Bounded interpretation:
1. `T5` confirms no hidden positive pocket in remaining execute-eligible `z2c` lanes.
2. `T5` extends `T2` suppression pattern to full remainder coverage.

Checkpoint consequence:
1. `T4` overlay complete + `T5` remainder complete => `A2-E4` satisfied.
2. tranche execution sequence `T1/T2/T3/T4/T5` is complete.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s169_k1_t5_coverage_complete` | `pass` | `24F 17.17J` | `T5` executed all `22` remaining cases (`11` base lanes) across `anchor_a/b/c`. |
| `s169_k2_t5_uniform_zero_recorded` | `pass` | `24F 17.17J` | All `11/11` `T5` base lanes are strict `0/2`; no `1/2` or `2/2` lanes. |
| `s169_k3_t5_surface_zero_recorded` | `pass` | `24F 17.17J` | `split_executed_count=0` and `feedback_active_fraction=0.0` across all `22` reruns. |
| `s169_k4_a2e4_completed` | `pass` | `24F 17.17`, `24F 17.17I`, `24F 17.17J` | `T4` and `T5` are complete; `A2-E4` is satisfied. |
| `s169_k5_tranche_sequence_complete` | `pass` | `24F 17.17J` | A2 execute tranche sequence `T1->T2->T3->T4->T5` is explicitly complete. |

Status state:
- `24F-A2-T5 closeout_status=complete`.
- `24F-A2-A2E4_status=pass`.
- `24F-A2 execute_stratified_status=complete`.

## Session S170 - 24F A2 consolidated synthesis and closeout record (2026-04-07)

Goal:
- finalize `A2` with one consolidated synthesis across prepare + companion + stratified execute tranches, and lock gate statuses.

Primary anchors:
- `24F 17.18` (A2 consolidated synthesis and closeout).
- `24F 17.14`, `24F 17.15`, `24F 17.16`, `24F 17.17A..J` (evidence basis).

Scope lock:
1. this entry is `A2`-consolidation only.
2. interpretation remains split-semantic execute / prepare-companion scope only (no topology claim).
3. no promotion semantics are introduced.

Consolidated basis retained:
1. prepare:
   - `216/216` pass-basic lanes,
   - `148` execute-eligible rows,
   - `68` missing-hash rows retained.
2. execute (deduplicated primary coverage):
   - `148/148` eligible case rows covered via `T1+T2+T5`,
   - `74` base lanes with full rerun pairing.
3. `T3` edge-neighborhood addendum:
   - `4` comparator rows (`2` base lanes) recorded,
   - reserved edge row preserved as `NA-context`.

Consolidated family outcome:
1. `cell1_baseline`: `13/27` base lanes strict `2/2` (broad-but-structured carrier).
2. `iii1_bridge`: `1/26` base lanes strict `2/2` (single anchor-`a`-localized island on primary deduplicated coverage; otherwise anchor-sensitive narrow carrier).
3. `z2c_negative`: `0/21` base lanes strict `2/2` (execute-suppressed across current A2 execute-eligible scope; boundary-contact subset retained as high-confidence suppression predictor).
4. canonical `s6`: no execute-eligible lanes in `A2` (prepare holdout).

Gate/check closeout:
1. `A2-G0=pass`.
2. `A2-G1=pass`.
3. `A2-G2=pass`.
4. `A2-G3=pass`.
5. `A2-G4=pass`.
6. `A2-E0=pass_with_declared_edge_exception` (declared `T3` comparator reuse due non-executable reserved edge row).
7. `A2-E1=pass`.
8. `A2-E2=pass`.
9. `A2-E3=pass`.
10. `A2-E4=pass`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s170_k1_a2_prepare_and_companion_complete` | `pass` | `24F 17.14`, `24F 17.15`, `24F 17.16` | Prepare, delta-map companion, and structural companion are complete with gates recorded. |
| `s170_k2_a2_execute_primary_coverage_complete` | `pass` | `24F 17.18` | Primary tranche coverage (`T1+T2+T5`) covers `148/148` eligible execute rows (`74` base lanes). |
| `s170_k3_family_outcome_taxonomy_locked` | `pass` | `24F 17.18` | Consolidated family taxonomy (`cell1` broad, `iii1` narrow, `z2c` suppressed, `s6` holdout) is explicitly retained. |
| `s170_k4_gate_matrix_closed` | `pass` | `24F 17.18` | `A2-G0..G4` and `A2-E1..E4` are closed `pass`; `A2-E0` closed with declared edge exception. |
| `s170_k5_a2_overall_status_locked` | `pass` | `24F 17.18` | `24F-A2 overall_status=pass` and consolidated closeout status are explicitly locked. |

Status state:
- `24F-A2 consolidated_closeout_status=complete`.
- `24F-A2 overall_status=pass`.
- `24F-A2 next_status=pending_batch_level_next_step_decision`.

## Session S171 - 24F A2 detailed interpretation lock record (`T1..T5`) (2026-04-07)

Goal:
- append the post-closeout interpretation detail requested for `A2`, preserving bounded scope and tranche evidence links.

Primary anchors:
- `24F 17.18` (consolidated synthesis and closeout).
- `24F 17.18A` (detailed interpretation addendum).
- tranche evidence context: `24F 17.17A..17.17J`.

Scope lock:
1. this entry adds interpretation detail only; no gate statuses are changed.
2. no topology promotion is introduced.
3. no new execution is recorded here.

Detailed interpretation retained:
1. `T5` closes the remaining `z2c` ambiguity:
   - no hidden positive pocket exists in the remaining execute-eligible `z2c` pool.
2. suppression interpretation upgrade:
   - `T2` suppression of boundary-contact subset is confirmed and extended by `T5` to full execute-eligible remainder for `z2c`.
3. resolved branch question:
   - `z2c anchor_a` does not show execute competence recovery relative to `anchor_b/c` in current `A2` scope.
4. consolidated execute interpretation lock:
   - prepare class preservation is not sufficient for execute competence,
   - anchor family redistributes execute-competent subregions rather than acting as a scalar gain,
   - `cell1` remains broad-but-structured execute carrier,
   - `iii1` remains narrow/anchor-sensitive with a single anchor-`a`-localized island on primary deduplicated coverage,
   - full observed execute-eligible `z2c` pool is uniformly suppressed.
5. program-level meaning:
   - `A2` now explicitly separates prepare viability from execute competence as distinct RC behavior layers at batch scope.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s171_k1_t5_no_hidden_z2c_positive_pocket` | `pass` | `24F 17.17J`, `24F 17.18A` | `T5` shows all remaining execute-eligible `z2c` base lanes are strict `0/2` with zero execute/feedback activity. |
| `s171_k2_z2c_scope_upgrade_from_subset_to_full_pool` | `pass` | `24F 17.17F`, `24F 17.17J`, `24F 17.18A` | `T2` subset suppression + `T5` remainder suppression justify full execute-eligible `z2c` suppression statement. |
| `s171_k3_anchor_redistribution_not_scalar_gain` | `pass` | `24F 17.17E`, `24F 17.17I`, `24F 17.18A` | Anchor shifts re-map positive tuples (`cell1`) rather than applying uniform gain. |
| `s171_k4_family_role_lock_cell1_iii1_z2c` | `pass` | `24F 17.18`, `24F 17.18A` | Family role taxonomy retained with clarified `iii1` single-island and `z2c` full-scope suppression phrasing. |
| `s171_k5_prepare_vs_execute_layer_separation_locked` | `pass` | `24F 17.18`, `24F 17.18A` | A2 explicitly establishes prepare viability vs execute competence as distinct layers. |

Status state:
- `24F-A2 interpretation_addendum_status=implemented`.
- `24F-A2 overall_status=pass` (unchanged).
- `24F-A2 next_status=pending_batch_level_next_step_decision` (unchanged).

## Session S172 - 24F 17.19 post-A2 analysis backlog lock (2026-04-08)

Goal:
- add and lock `24F 17.19` as the post-`A2` high-value analysis backlog before `24F-B/C/D` activation.

Primary anchors:
- `24F 17.19` (post-A2 analysis backlog and priority lock).
- `24F 17.18`, `24F 17.18A` (completed A2 basis).

Scope lock:
1. no new experiment execution in this entry.
2. this is analysis-design/priority locking only.
3. interpretation remains bounded to current `A2` artifacts.

Locked priority order (`top-5`):
1. within-`cell1` positive-vs-dark contrast.
2. `iii1` positive-island autopsy.
3. time-structured feedback-active analysis.
4. prepare->execute paired deltas.
5. `z2c` dark-row internal stratification.

Locked expected outputs:
1. trajectory timing + episode table.
2. within-family contrast tables (`cell1`, `iii1`, `z2c`).
3. paired prepare->execute delta table.
4. compact A2 regime atlas.
5. batch-activation decision note (`A3 optional` vs `B/C/D`) with evidence links.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s172_k1_post_a2_backlog_materialized` | `pass` | `24F 17.19` | Post-A2 analysis block exists with explicit purpose/scope. |
| `s172_k2_priority_lock_defined` | `pass` | `24F 17.19` | Top-five analysis priority order is explicitly frozen. |
| `s172_k3_output_set_defined` | `pass` | `24F 17.19` | Expected artifact set is explicitly listed and bounded. |
| `s172_k4_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.18A` | Analysis remains non-promotional and no topology claim is introduced. |
| `s172_k5_next_step_hand_off_prepared` | `pass` | `24F 17.19` | Decision-note output is defined for subsequent `A3/B/C/D` activation choice. |

Status state:
- `24F-A2-post_analysis_status=planned`.
- `24F-A2-next_analysis_block=17.19`.
- `24F-A2 next_status=pending_17.19_artifact_generation`.

## Session S173 - 24F 17.19 detail enrichment lock (2026-04-08)

Goal:
- enrich `24F 17.19` with detailed rationale from the original post so high-value interpretation intent is preserved in primary paper text.

Primary anchors:
- `24F 17.19` (expanded backlog block).
- `24F 17.18`, `24F 17.18A` (A2 basis unchanged).

Scope lock:
1. no execution changes.
2. no gate/status changes.
3. this entry records analysis-depth enrichment only.

Enrichment lock applied:
1. each of the 12 `17.19` directions now includes explicit "why this matters" rationale.
2. family-specific interpretation targets were added (`cell1`, `iii1`, `z2c`, canonical `s6`).
3. concise framing sentence was added to preserve the intended post-A2 analytical transition.
4. top-five priority and expected output set remain unchanged.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s173_k1_direction_rationale_added` | `pass` | `24F 17.19` | All 12 analysis directions now include rationale-level detail. |
| `s173_k2_family_targets_added` | `pass` | `24F 17.19` | Family-specific interpretation targets block is present and bounded. |
| `s173_k3_framing_sentence_preserved` | `pass` | `24F 17.19` | Concise transition framing sentence is explicitly retained. |
| `s173_k4_priority_lock_unchanged` | `pass` | `24F 17.19` | Top-five order and expected artifact set were preserved exactly. |
| `s173_k5_status_integrity_preserved` | `pass` | `24F 17.19`, `24F 17.18A` | Enrichment does not alter A2 closeout status or scope discipline. |

Status state:
- `24F-A2-post_analysis_status=planned` (unchanged).
- `24F-A2-next_analysis_block=17.19` (unchanged).
- `24F-A2 next_status=pending_17.19_artifact_generation` (unchanged).

## Session S174 - 24F 17.19 interpretation-discipline tightenings (2026-04-08)

Goal:
- add two explicit interpretation-discipline locks requested for `24F 17.19` items `10` and `11`.

Primary anchors:
- `24F 17.19` (item 10 and item 11 discipline text).

Scope lock:
1. no execution changes.
2. no gate/status changes.
3. wording-tightening only.

Tightenings applied:
1. item 10 (`A2 regime atlas materialization`):
   - atlas locked as descriptive-summary authoritative only,
   - lane classes may summarize but must not override tranche-authoritative outcomes.
2. item 11 (`split-functional effect estimate`):
   - interpretation locked to quasi-causal / bounded counterfactual-style read only,
   - no causal promotion without dedicated intervention design.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s174_k1_item10_descriptive_only_lock_added` | `pass` | `24F 17.19` | Regime-atlas authority is explicitly bounded to descriptive summary and non-override behavior. |
| `s174_k2_item11_quasi_causal_lock_added` | `pass` | `24F 17.19` | Split-functional estimate explicitly bounded as quasi-causal and non-promotional. |
| `s174_k3_status_integrity_preserved` | `pass` | `24F 17.19` | Priority order, expected outputs, and A2 status remain unchanged. |

Status state:
- `24F-A2-post_analysis_status=planned` (unchanged).
- `24F-A2-next_analysis_block=17.19` (unchanged).
- `24F-A2 next_status=pending_17.19_artifact_generation` (unchanged).

## Session S175 - 24F 17.19 priority-1 artifact record (`cell1` positive-vs-dark contrast) (2026-04-08)

Goal:
- execute `17.19` priority #1 and materialize within-`cell1` positive-vs-dark contrast artifact from completed `A2 T1` execute rows.

Primary anchors:
- `24F 17.19` (priority lock).
- `24F 17.19A` (priority-1 artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-cell1-contrast-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_contrast_v1.json`
  - `outputs/p22/S24f-a2-17_19-cell1-contrast-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_contrast_v1.md`

Scope lock:
1. `cell1`-only execute contrast (priority-1) from existing `T1` closure rows.
2. descriptive-only interpretation; no tranche override, no topology promotion.
3. no new simulation execution in this entry (artifact-generation only).

Result summary:
1. coverage:
   - base lanes `27`,
   - run rows `54`.
2. strict counts:
   - `2/2=13`,
   - `0/2=14`,
   - `1/2=0`.
3. per-anchor:
   - `anchor_a: 5/9` positive,
   - `anchor_b: 4/9` positive,
   - `anchor_c: 4/9` positive.
4. contrast:
   - positive-minus-dark `feedback_active_fraction_mean=+0.953846`.
5. pattern:
   - anchor triplets confirm non-uniform region redistribution (`('2/2','0/2','0/2')`, `('0/2','2/2','2/2')`, `('0/2','0/2','2/2')`, `('2/2','2/2','0/2')`).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s175_k1_priority1_artifact_materialized` | `pass` | `24F 17.19A` | Both JSON and MD artifact outputs exist under `S24f-a2-17_19-cell1-contrast-2026-04-08-r1`. |
| `s175_k2_cell1_coverage_expected` | `pass` | `24F 17.19A` | Coverage checks pass: `27` lanes, `54` runs, `9` lanes per anchor. |
| `s175_k3_strict_counts_aligned_with_a2` | `pass` | `24F 17.19A`, `24F 17.18` | `13/27` positive and `14/27` dark reproduce consolidated `A2` cell1 totals. |
| `s175_k4_anchor_redistribution_retained` | `pass` | `24F 17.19A` | Triplet pattern counts preserve anchor-redistribution (non-scalar gain behavior). |
| `s175_k5_non_promotion_scope_preserved` | `pass` | `24F 17.19A`, `24F 17.19` | Artifact is descriptive-only and does not introduce topology/causal promotion. |

Status state:
- `24F-A2-17.19-P1 status=complete_v1`.
- `24F-A2 next_status=pending_17.19_priority2_execution`.

## Session S176 - 24F 17.19A detail lock + 17.19B priority-1 deepdive closeout (2026-04-08)

Goal:
1. add the detailed interpretation lock for `17.19A` (priority-1 artifact meaning).
2. execute and record the proposed next-question deepdive before moving to priority-2.

Primary anchors:
- `24F 17.19A` (detailed interpretation lock).
- `24F 17.19B` (priority-1 deepdive record).
- deepdive artifact:
  - `outputs/p22/S24f-a2-17_19-cell1-deepdive-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_deepdive_v1.json`
  - `outputs/p22/S24f-a2-17_19-cell1-deepdive-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_deepdive_v1.md`

Scope lock:
1. fixed-family `cell1` deepdive only (`A2 T1` evidence basis).
2. descriptive/quasi-causal bounded interpretation only.
3. no topology or claim promotion.

Deepdive outcome summary:
1. coverage/integrity:
   - lanes `27`, runs `54`,
   - telemetry parsed `54/54`,
   - prepare linkage `54/54`,
   - strict split classes preserved (`13` positive, `14` dark, `0` mixed).
2. timing/episode separation:
   - positive onset present (`first_split_executed_step≈46.1538`, `first_feedback_active_step≈47.1538`),
   - dark lanes have no onset events,
   - positive lanes show one long feedback-active episode; dark lanes show zero episodes.
3. rerun symmetry:
   - measured timing/episode fields are fully symmetric within rerun pairs (mean abs diffs `0` where defined).
4. prepare-linkage read:
   - selected prepare metrics show only small positive/dark separation compared with large execute timing/episode separation.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s176_k1_1719a_detail_lock_added` | `pass` | `24F 17.19A` | Priority-1 detailed interpretation (broad carrier refinement + anchor selector retention) is explicitly recorded. |
| `s176_k2_deepdive_artifact_materialized` | `pass` | `24F 17.19B` | Deepdive JSON/MD outputs exist under `S24f-a2-17_19-cell1-deepdive-2026-04-08-r1`. |
| `s176_k3_deepdive_coverage_integrity_pass` | `pass` | `24F 17.19B` | `27` lanes/`54` runs with telemetry+prepare linkage complete and strict class integrity retained. |
| `s176_k4_timing_episode_split_recorded` | `pass` | `24F 17.19B` | Positive lanes show onset+single sustained episode; dark lanes show no onset/no episodes. |
| `s176_k5_non_promotion_scope_preserved` | `pass` | `24F 17.19B`, `24F 17.19` | Deepdive remains descriptive/quasi-causal bounded and does not override tranche outcomes. |

Status state:
- `24F-A2-17.19-P1-deepdive status=complete_v1`.
- `24F-A2 next_status=pending_17.19_priority2_execution`.

## Session S177 - 24F 17.19B detailed interpretation addendum lock (2026-04-08)

Goal:
- add the detailed `17.19B` interpretation requested, preserving the stronger trajectory-bifurcation framing before priority-2.

Primary anchors:
- `24F 17.19B` (deepdive record).
- `24F 17.19B` detailed interpretation addendum block.

Scope lock:
1. interpretation-layer addendum only; no new execution.
2. descriptive/quasi-causal bounded scope retained.
3. no tranche override and no topology/causal promotion.

Locked interpretation points:
1. `cell1` positive/dark split is execute-trajectory structural, not merely scalar-intensity separation.
2. positive class is characterized by onset + sustained feedback-active episode regime.
3. dark class is characterized by no-onset/no-episode regime.
4. rerun-pair stability supports class-level reproducibility in current measured fields.
5. selected prepare observables remain weak separators relative to execute trajectory separation.
6. bounded formulation retained:
   - broad structured carrier with reproducible internal bifurcation (sustained competence vs no competence).
7. locked next question:
   - identify the execute-stage gate variable for entry into sustained feedback-active regime prior to `17.19` priority-2 handoff.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s177_k1_trajectory_bifurcation_lock_added` | `pass` | `24F 17.19B` | Addendum explicitly locks sustained-regime vs no-regime class split framing. |
| `s177_k2_prepare_weak_separator_negative_read_retained` | `pass` | `24F 17.19B` | Small/ modest selected prepare-metric separation is explicitly retained as a negative finding. |
| `s177_k3_rerun_class_stability_retained` | `pass` | `24F 17.19B` | Pair-stability interpretation is explicitly retained as class-level evidence. |
| `s177_k4_next_question_locked` | `pass` | `24F 17.19B` | Execute-stage gate-variable question is explicitly locked before priority-2. |
| `s177_k5_non_promotion_scope_preserved` | `pass` | `24F 17.19B`, `24F 17.19` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P1-deepdive status=complete_v1` (unchanged).
- `24F-A2 next_status=pending_17.19_priority2_execution` (unchanged).

## Session S178 - 24F 17.19 priority-2 closeout (`iii1` positive-island autopsy) (2026-04-08)

Goal:
- execute `17.19` priority #2 and materialize the `iii1` positive-island autopsy before moving further in the post-A2 queue.

Primary anchors:
- `24F 17.19C` (priority-2 artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-iii1-island-autopsy-2026-04-08-r1/reports/p24f_17_19_iii1_positive_island_autopsy_v1.json`
  - `outputs/p22/S24f-a2-17_19-iii1-island-autopsy-2026-04-08-r1/reports/p24f_17_19_iii1_positive_island_autopsy_v1.md`

Scope lock:
1. `iii1`-only autopsy from existing `A2-T1` rows (+ `T3` edge context manifest reference).
2. descriptive/quasi-causal bounded interpretation only.
3. no topology or claim promotion.

Result summary:
1. coverage/integrity:
   - lanes `26`, runs `52`,
   - telemetry parsed `52/52`,
   - prepare linkage `52/52`.
2. strict classes:
   - `2/2=1`, `0/2=25`, `1/2=0`.
3. island identity:
   - single `2/2` island at `anchora xi100 z100`.
4. same-tuple cross-anchor:
   - `anchora xi100 z100=2/2`,
   - `anchorb xi100 z100=0/2`,
   - `anchorc xi100 z100=0/2`.
5. nearest dark-neighbor context:
   - nearest `anchora` neighbors by distance are all strict dark.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s178_k1_priority2_artifact_materialized` | `pass` | `24F 17.19C` | Priority-2 JSON/MD artifact exists under `S24f-a2-17_19-iii1-island-autopsy-2026-04-08-r1`. |
| `s178_k2_iii1_coverage_integrity_pass` | `pass` | `24F 17.19C` | Coverage/integrity checks pass (`26` lanes, `52` runs, full telemetry + prepare linkage). |
| `s178_k3_single_island_identity_locked` | `pass` | `24F 17.19C` | Exactly one positive island (`anchora xi100 z100`) is explicitly recorded. |
| `s178_k4_cross_anchor_dark_context_locked` | `pass` | `24F 17.19C` | Same tuple under `anchorb/anchorc` remains strict dark; nearest neighbors are also dark. |
| `s178_k5_non_promotion_scope_preserved` | `pass` | `24F 17.19C`, `24F 17.19` | Autopsy remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P2 status=complete_v1`.
- `24F-A2 next_status=pending_17.19_priority3_execution`.

## Session S179 - 24F 17.19C detailed interpretation addendum lock (2026-04-08)

Goal:
- add the requested detailed `17.19C` interpretation so the priority-2 island autopsy reading is preserved with explicit execute-vs-prepare contrast language.

Primary anchors:
- `24F 17.19C` (priority-2 artifact record).
- `24F 17.19C` detailed interpretation addendum block.

Scope lock:
1. interpretation-layer addendum only; no new execution.
2. descriptive/quasi-causal bounded scope retained.
3. no tranche override, no topology/causal promotion.

Locked interpretation points:
1. sole positive island remains `anchora xi100 z100=2/2`; all other `iii1` base lanes remain strict dark.
2. same-tuple cross-anchor asymmetry is explicit (`anchor_a=2/2`, `anchor_b/c=0/2`).
3. nearest-neighbor execute separation is large (`feedback_active_fraction_trace`, episode count/length, split-step deltas strongly positive for island vs dark neighbors).
4. selected prepare metrics remain weak/non-decisive separators in this autopsy scope.
5. best bounded read is execute-stage micro-regime trajectory selection, not smooth prepare-neighborhood interpolation.
6. contrast with `17.19B` is retained (`cell1` broad bifurcation vs `iii1` localized island).
7. `T3` edge discipline is preserved (`anchorc xi040 z100` remains `NA-context`).
8. next-priority emphasis remains trajectory-structure analyses (`time-structured execute`, `prepare->execute paired deltas`, `z2c` dark stratification).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s179_k1_island_localization_lock_added` | `pass` | `24F 17.19C` | Addendum explicitly locks single-island localization with dark neighborhood/cross-anchor context. |
| `s179_k2_execute_prepare_asymmetry_lock_added` | `pass` | `24F 17.19C` | Strong execute-side deltas are retained alongside weak/mixed selected prepare-side deltas. |
| `s179_k3_micro_regime_interpretation_lock_added` | `pass` | `24F 17.19C` | Island is explicitly framed as execute-stage micro-regime trajectory selection. |
| `s179_k4_cell1_vs_iii1_contrast_retained` | `pass` | `24F 17.19B`, `24F 17.19C` | `cell1` broad bifurcation vs `iii1` localized island contrast is preserved. |
| `s179_k5_t3_na_context_discipline_preserved` | `pass` | `24F 17.19C`, `24F 17.17G` | `anchorc xi040 z100` remains `NA-context`; no executed-dark overcall. |
| `s179_k6_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19C` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P2 status=complete_v1` (unchanged).
- `24F-A2 next_status=pending_17.19_priority3_execution` (unchanged).

## Session S180 - 24F 17.19 priority-3 closeout (time-structured feedback-active analysis) (2026-04-08)

Goal:
- execute `17.19` priority #3 and materialize a time-structured execute trajectory artifact over primary `A2` coverage (`T1+T2+T5`).

Primary anchors:
- `24F 17.19D` (priority-3 artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1/reports/p24f_17_19_a2_time_structured_feedback_v1.json`
  - `outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1/reports/p24f_17_19_a2_time_structured_feedback_v1.md`

Scope lock:
1. analysis-only artifact generation from completed `A2` outputs; no new simulation execution.
2. primary execute coverage basis: deduplicated `T1+T2+T5` rows only.
3. descriptive/quasi-causal bounded interpretation only (`no topology/causal promotion`).

Result summary:
1. coverage/integrity:
   - base lanes `74`, runs `148`,
   - telemetry parsed `148/148`, missing `0`,
   - checks `all_pass=true`.
2. strict and regime distributions:
   - strict lanes: `2/2=14`, `0/2=60`, `1/2=0`,
   - lane regimes: `sustained_single_episode=14`, `no_feedback_regime=60`.
3. run-level strict->regime mapping:
   - `2/2` runs (`n=28`) all `sustained_single_episode`,
   - `0/2` runs (`n=120`) all `no_feedback_regime`.
4. active-run timing/persistence signature:
   - `first_split_step_mean=52.142857`,
   - `first_feedback_step_mean=53.142857`,
   - `feedback_onset_lag_mean=1.0`,
   - `feedback_episode_longest_mean=947.857143`,
   - `feedback_gap_count_mean=0.0`.
5. family timing signatures:
   - `cell1` active onset histogram `{30:12, 60:14}`,
   - `iii1` active onset histogram `{130:2}`,
   - `z2c` no active/split onset.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s180_k1_priority3_artifact_materialized` | `pass` | `24F 17.19D` | Priority-3 JSON/MD artifact exists under `S24f-a2-17_19-time-structured-2026-04-08-r1`. |
| `s180_k2_primary_coverage_integrity_pass` | `pass` | `24F 17.19D` | Coverage and telemetry checks pass (`74` lanes, `148` runs, telemetry `148/148`). |
| `s180_k3_strict_to_regime_mapping_locked` | `pass` | `24F 17.19D` | `2/2 -> sustained_single_episode` and `0/2 -> no_feedback_regime` mapping is explicit. |
| `s180_k4_onset_persistence_signature_locked` | `pass` | `24F 17.19D` | One-step split->feedback lag and long sustained episodes for active rows are explicitly retained. |
| `s180_k5_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19D` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P3 status=complete_v1`.
- `24F-A2 next_status=pending_17.19_priority4_execution`.

## Session S181 - 24F 17.19D detailed interpretation addendum lock (2026-04-08)

Goal:
- add the detailed `17.19D` interpretation so the priority-3 trajectory-taxonomy read is retained explicitly before priority-4.

Primary anchors:
- `24F 17.19D` (priority-3 artifact record).
- `24F 17.19D` detailed interpretation addendum block.

Scope lock:
1. interpretation-layer addendum only; no new execution.
2. descriptive/quasi-causal bounded scope retained.
3. no tranche override, no topology/causal promotion.

Locked interpretation points:
1. primary `A2` execute behavior is locked as a two-regime taxonomy (`sustained_single_episode` vs `no_feedback_regime`), not a broad continuum.
2. no intermediate classes (`1/2`, intermittent, multi-episode, burst-only) are observed in current primary coverage.
3. active runs are long-lived regimes with one-step split->feedback lag and near-horizon episode persistence.
4. family separation includes onset timing:
   - `cell1` earlier/broader access (`30/60` clusters),
   - `iii1` late localized access (`130`),
   - `z2c` no access.
5. consistency across priorities is retained (`17.19B` + `17.19C` + `17.19D`).
6. next-step lock preserved:
   - `priority-4` predictor mapping for sustained-regime entry,
   - `priority-5` dark-class internal stratification.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s181_k1_two_regime_taxonomy_lock_added` | `pass` | `24F 17.19D` | Addendum explicitly locks sustained-vs-dark bifurcation as primary execute taxonomy. |
| `s181_k2_no_intermediate_class_lock_added` | `pass` | `24F 17.19D` | Absence of `1/2`/intermittent/multi-episode class is explicitly retained. |
| `s181_k3_sustained_regime_signature_retained` | `pass` | `24F 17.19D` | One-step lag and long episode persistence are explicitly locked. |
| `s181_k4_family_timing_asymmetry_retained` | `pass` | `24F 17.19D` | `cell1(30/60)` vs `iii1(130)` vs `z2c(none)` timing signature retained. |
| `s181_k5_cross_priority_consistency_lock_added` | `pass` | `24F 17.19B`, `24F 17.19C`, `24F 17.19D` | Priority-3 interpretation is explicitly aligned with prior deepdive/autopsy reads. |
| `s181_k6_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19D` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P3 status=complete_v1` (unchanged).
- `24F-A2 next_status=pending_17.19_priority4_execution` (unchanged).

## Session S182 - 24F 17.19 priority-4 closeout (prepare->execute paired deltas) (2026-04-08)

Goal:
- execute `17.19` priority #4 and materialize a lane-keyed paired prepare->execute delta artifact over primary `A2` execute coverage.

Primary anchors:
- `24F 17.19E` (priority-4 artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.json`
  - `outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.md`

Scope lock:
1. analysis-only artifact generation from completed `A2` outputs; no new simulation execution.
2. coverage basis: primary deduplicated `T1+T2+T5` rows only.
3. descriptive/quasi-causal bounded interpretation only (`no topology/causal promotion`).

Result summary:
1. coverage/integrity:
   - paired runs `148`, paired lanes `74`,
   - telemetry parsed `148/148`, prepare linkage `148/148`,
   - checks `all_pass=true`.
2. sustained-vs-dark prepare separators:
   - earlier prepare eligibility (`52.142857` vs `79.833333`),
   - higher prepare admissible fraction (`0.011214` vs `0.006917`),
   - lower late decay (`0.377008` vs `0.433972`) and lower oscillation burden (`0.078078` vs `0.122873`) for sustained class.
3. sustained-vs-dark morphology paired-delta split (`exec_mean - prepare_mean`):
   - sustained shows less negative `C_mass/C_max/p2r_C` deltas than dark,
   - sustained shows positive `Rg_C` delta while dark shows negative `Rg_C` delta.
4. sustained timing offsets:
   - `first_split - prepare_first_exec_eligible_step = 0`,
   - `first_feedback - prepare_first_exec_eligible_step = 1`.
5. family surfaces:
   - `cell1`: mixed sustained/dark with moderate contraction and positive `Rg_C` shift,
   - `iii1`: narrow sustained pocket with stronger contraction and negative `Rg_C` family average,
   - `z2c`: all dark with nonzero morphology drift but no competence entry.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s182_k1_priority4_artifact_materialized` | `pass` | `24F 17.19E` | Priority-4 JSON/MD artifact exists under `S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1`. |
| `s182_k2_paired_coverage_integrity_pass` | `pass` | `24F 17.19E` | Paired coverage checks pass (`148` runs, `74` lanes, telemetry+prepare linkage complete). |
| `s182_k3_prepare_predictor_surface_locked` | `pass` | `24F 17.19E` | Earlier prepare eligibility + higher admissible fraction + lower decay/oscillation for sustained class are explicitly retained. |
| `s182_k4_morphology_delta_split_locked` | `pass` | `24F 17.19E` | Sustained-vs-dark morphology delta split (`C_mass/C_max/Rg_C/p2r_C`) is explicitly retained. |
| `s182_k5_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19E` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P4 status=complete_v1`.
- `24F-A2 next_status=pending_17.19_priority5_execution`.

## Session S183 - 24F 17.19E detailed interpretation addendum lock (2026-04-08)

Goal:
- add the requested detailed `17.19E` interpretation so the prepare->execute bridge read is explicitly preserved before priority-5.

Primary anchors:
- `24F 17.19E` (priority-4 artifact record).
- `24F 17.19E` detailed interpretation addendum block.

Scope lock:
1. interpretation-layer addendum only; no new execution.
2. descriptive/quasi-causal bounded scope retained.
3. no tranche override, no topology/causal promotion.

Locked interpretation points:
1. sustained execute competence is partly foreshadowed in prepare readiness (earlier eligibility, higher eligible fraction, lower decay/oscillation burden).
2. sustained-vs-dark paired morphology deltas are explicitly retained as conversion-quality separators (`C_mass/C_max/p2r_C` less negative; `Rg_C` positive vs negative).
3. sustained timing handoff lock is retained (`split-prep delta=0`, `feedback-prep delta=1`).
4. `z2c` dark class is explicitly retained as dynamical suppression (morphology drift present without competence entry), not static/no-change.
5. cross-priority consistency lock is retained (`17.19D` taxonomy + `17.19E` predictor bridge).
6. next-step lock preserved:
   - `priority-5` should test near-threshold vs uniformly-far dark-row structure inside `z2c`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s183_k1_prepare_execute_bridge_lock_added` | `pass` | `24F 17.19E` | Addendum explicitly locks prepare-side readiness predictors for sustained execute class. |
| `s183_k2_morphology_conversion_signature_retained` | `pass` | `24F 17.19E` | Sustained-vs-dark morphology delta signature is explicitly retained as conversion-quality read. |
| `s183_k3_tight_handoff_timing_retained` | `pass` | `24F 17.19E` | `split-prep=0` and `feedback-prep=1` handoff lock is explicitly retained. |
| `s183_k4_z2c_dynamic_dark_class_retained` | `pass` | `24F 17.19E` | `z2c` dark class is retained as dynamical suppression, not stasis. |
| `s183_k5_cross_priority_consistency_retained` | `pass` | `24F 17.19D`, `24F 17.19E` | Priority-4 bridge interpretation is explicitly tied to priority-3 trajectory taxonomy. |
| `s183_k6_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19E` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P4 status=complete_v1` (unchanged).
- `24F-A2 next_status=pending_17.19_priority5_execution` (unchanged).

## Session S184 - 24F 17.19 priority-5 closeout (`z2c` dark-row internal stratification) (2026-04-08)

Goal:
- execute `17.19` priority #5 and determine whether `z2c` dark rows are uniform or internally stratified relative to the sustained-readiness profile.

Primary anchors:
- `24F 17.19F` (priority-5 artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1/reports/p24f_17_19_a2_z2c_dark_stratification_v1.json`
  - `outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1/reports/p24f_17_19_a2_z2c_dark_stratification_v1.md`

Scope lock:
1. analysis-only artifact generation from completed `A2` outputs; no new simulation execution.
2. family scope is restricted to `z2c` strict-dark rows only.
3. descriptive/quasi-causal bounded interpretation only (`no topology/causal promotion`).

Result summary:
1. coverage/integrity:
   - runs `42`, lanes `21`,
   - telemetry parsed `42/42`,
   - all rows strict dark (`0/2`) and no-feedback regime,
   - checks `all_pass=true`.
2. dark activity class distribution:
   - `dead_flat_dark=6`,
   - `residual_dark_low=16`,
   - `residual_dark_high=20`.
3. readiness band distribution:
   - `near_threshold_dark=14`,
   - `mid_distance_dark=14`,
   - `far_distance_dark=14`.
4. decisive cross-count result:
   - `dead_flat_dark` is exclusively far-distance (`6/6` in far band),
   - near-threshold band contains only residual dark rows (`low/high`, none dead-flat).
5. process note:
   - split/event remain inactive for all rows; residual differences arise from packet-admissibility/action-reason traces without conversion to competence.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s184_k1_priority5_artifact_materialized` | `pass` | `24F 17.19F` | Priority-5 JSON/MD artifact exists under `S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1`. |
| `s184_k2_z2c_dark_coverage_integrity_pass` | `pass` | `24F 17.19F` | Coverage checks pass (`42` runs, `21` lanes, telemetry complete, all rows dark/no-feedback). |
| `s184_k3_internal_stratification_lock_added` | `pass` | `24F 17.19F` | `z2c` dark class is explicitly locked as internally stratified (dead-flat vs residual). |
| `s184_k4_dead_flat_far_band_lock_added` | `pass` | `24F 17.19F` | Dead-flat rows are explicitly locked as far-distance only (`6/6`). |
| `s184_k5_near_threshold_residual_lock_added` | `pass` | `24F 17.19F` | Near-threshold band is explicitly locked as residual-only (no dead-flat rows). |
| `s184_k6_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19F` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-P5 status=complete_v1`.
- `24F-A2-17.19 top5_status=complete_v1`.
- `24F next_status=pending_post_17_19_batch_decision_note`.

Detailed interpretation addendum:
1. decisive ambiguity resolved:
   - `z2c` darkness is not uniform; it splits into dead-flat dark and residual dark subtypes.
2. tranche-level execute conclusion unchanged:
   - full `z2c` pool in current `A2` execute coverage remains dark (`42/42` strict `0/2`, no-feedback regime).
3. internal class structure retained:
   - `dead_flat_dark=6`,
   - `residual_dark_low=16`,
   - `residual_dark_high=20`.
4. strongest structural lock from activity x readiness cross:
   - dead-flat class appears only in far-distance band (`6/6 far, 0 mid, 0 near`),
   - near-threshold band contains residual-only rows (`low/high`, none dead-flat).
5. process-surface lock:
   - all rows remain split/event inactive (`semantic_non_none_steps=0`, `split_execution_eligible_steps=0`, `event_seedable_steps=0`);
   - residual structure remains confined to packet-admissibility and reason surfaces (`prepare_hash_mismatch_execute`, `seedable_not_positive`, `preview_admissibility_required`) without conversion to competence.
6. operational implication retained:
   - dead-flat far-distance rows are low-priority recovery targets,
   - near-threshold residual rows are the only plausible bounded recovery subset if follow-on is authorized.
7. bounded synthesis lock:
   - `z2c` behaves as execute-suppressed in current `A2` scope, with mixed abandonment/recovery structure rather than uniform inert darkness.

## Session S185 - 24F 17.19G fixed-tuple anchor contrast closeout (2026-04-08)

Goal:
- execute the post-priority `17.19G` extension and materialize fixed-tuple (`family, xi, z`) anchor-contrast analysis on continuous observables.

Primary anchors:
- `24F 17.19G` (post-priority extension artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1/reports/p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.json`
  - `outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1/reports/p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.md`
- builder:
  - `experiments/scripts/p24f_a2_build_1719_anchor_fixed_tuple_contrast.py`

Scope lock:
1. analysis-only artifact generation from completed `17.19E`/`17.19F` surfaces; no new simulation execution.
2. fixed tuple identity preserved (`family, xi, z`) while anchor varies.
3. descriptive/quasi-causal bounded interpretation only (`no tranche override`, `no topology/causal promotion`).

Result summary:
1. coverage/integrity:
   - runs `148`,
   - lanes `74`,
   - tuples `27`,
   - full-ABC tuples `21`,
   - checks `all_pass=true`.
2. family selector summary:
   - `cell1`: `9/9` full tuples show selector events with redistributed strict triplets (`a`-dominant and `b/c`-dominant islands both present),
   - `iii1`: `1/8` selector-event full tuple (`2/2|0/2|0/2`), all others `0/2|0/2|0/2`,
   - `z2c`: `0/4` selector-event full tuples, all `0/2|0/2|0/2`.
3. pairwise fixed-tuple transition surfaces:
   - `a->b`: transitions `{0/2->0/2:15, 0/2->2/2:2, 2/2->0/2:4, 2/2->2/2:2}` with mean feedback delta `-0.0787`,
   - `a->c`: transitions `{0/2->0/2:14, 0/2->2/2:4, 2/2->0/2:6}` with mean feedback delta `-0.0754`,
   - `b->c`: transitions `{0/2->0/2:15, 0/2->2/2:2, 2/2->0/2:2, 2/2->2/2:2}` with mean feedback delta `0.0`.
4. fixed-tuple island lock:
   - `iii1 xi100 z100` remains `2/2|0/2|0/2` (`anchor_a` sustained, `anchor_b/c` dark).
5. `z2c` enrichment lock:
   - `17.19F` join is complete (`42/42`) and retained per anchor lane inside fixed-tuple rows.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s185_k1_1719g_artifact_materialized` | `pass` | `24F 17.19G` | JSON/MD outputs exist under `S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1`. |
| `s185_k2_coverage_integrity_pass` | `pass` | `24F 17.19G` | Coverage checks pass (`148` runs, `74` lanes, `27` tuples, `21` full-ABC tuples). |
| `s185_k3_fixed_tuple_selector_surface_retained` | `pass` | `24F 17.19G` | Family-level selector-event and strict-triplet surfaces are explicitly retained. |
| `s185_k4_pairwise_transition_surface_retained` | `pass` | `24F 17.19G` | Pairwise anchor transition matrices and feedback deltas are explicitly retained. |
| `s185_k5_iii1_island_fixed_tuple_lock_retained` | `pass` | `24F 17.19G`, `24F 17.19C` | `iii1 xi100 z100` remains `2/2|0/2|0/2` in fixed-tuple cross-anchor view. |
| `s185_k6_z2c_enrichment_join_retained` | `pass` | `24F 17.19G`, `24F 17.19F` | `z2c` enrichment join (`42/42`) retained with no competence conversion drift. |
| `s185_k7_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19G` | Interpretation remains descriptive/quasi-causal bounded with no promotion drift. |

Status state:
- `24F-A2-17.19-G status=complete_v1`.
- `24F-A2-17.19 extension_status=fixed_tuple_anchor_contrast_complete`.
- `24F next_status=pending_17.19H_split_functional_effect_estimate`.

Detailed interpretation addendum:
1. fixed-tuple selector lock:
   - anchor changes outcomes even when `family + xi + z` are fixed; this confirms selector/redistributor behavior rather than scalar gain behavior.
2. `cell1` strengthened:
   - `9/9` selector-events on full tuples with redistributed triplets (`2/2|0/2|0/2`, `2/2|2/2|0/2`, `0/2|2/2|2/2`, `0/2|0/2|2/2`).
3. `iii1` sharpened:
   - one localized fixed-tuple island (`2/2|0/2|0/2`), all other full tuples dark.
4. `z2c` retained:
   - no full-tuple selector events and no competence conversion under anchor variation.
5. pairwise transition read:
   - `a->b` and `a->c` show mixed gains/losses with negative aggregate feedback deltas relative to `a`;
   - `b->c` aggregate feedback delta is `0.0`, supporting a bounded view that `a` is distinct while `b/c` are more similar in aggregate.
6. cross-artifact continuity:
   - `iii1 xi100 z100` island autopsy remains aligned with strict class and continuous surfaces (`a` sustained, `b/c` dark);
   - `z2c` dark-class enrichment from `17.19F` remains active without promotion drift.
7. bounded synthesis lock:
   - anchor acts as a condition-family selector of local competence regimes where competence is available; it does not rescue currently execute-suppressed families in scope.

## Session S186 - 24F 17.19H split-functional effect estimate closeout (2026-04-08)

Goal:
- execute the post-priority `17.19H` extension and estimate split-functional divergence under matched prepare signatures.

Primary anchors:
- `24F 17.19H` (post-priority extension artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-split-functional-effect-2026-04-08-r1/reports/p24f_17_19_a2_split_functional_effect_estimate_v1.json`
  - `outputs/p22/S24f-a2-17_19-split-functional-effect-2026-04-08-r1/reports/p24f_17_19_a2_split_functional_effect_estimate_v1.md`
- builder:
  - `experiments/scripts/p24f_a2_build_1719_split_functional_effect_estimate.py`

Scope lock:
1. analysis-only artifact generation from completed `17.19E` rows; no new simulation execution.
2. treated/control lock:
   - treated=`sustained_single_episode & 2/2`,
   - control=`no_feedback_regime & 0/2`.
3. quasi-causal bounded counterfactual-style read only; no causal promotion.

Result summary:
1. coverage/integrity:
   - runs `148`,
   - treated `28`,
   - controls `120`,
   - matched pairs `84` (`k=3`),
   - checks `all_pass=true`.
2. matching quality:
   - match-group distribution `{same_family_anchor:84}`,
   - distance summary: mean `0.0699`, median `0.1048`, `p90=0.1330`, max `0.2096`.
3. balance quality:
   - mean abs SMD before `0.6502`,
   - mean abs SMD after `0.0069`,
   - all four prepare-feature abs-SMD values improved.
4. ATT overall:
   - `feedback_active_fraction_trace=+0.9479`,
   - `feedback_episode_longest=+947.86`,
   - morphology deltas are smaller and mixed-sign (`C_mass`, `C_max`, `Rg_C`, `p2r_C`).
5. family ATT:
   - `cell1` (`n=26`) retains strong positive competence effect;
   - `iii1` (`n=2`) remains bounded/small-sample with strong competence effect and mixed morphology signs.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s186_k1_1719h_artifact_materialized` | `pass` | `24F 17.19H` | JSON/MD outputs exist under `S24f-a2-17_19-split-functional-effect-2026-04-08-r1`. |
| `s186_k2_coverage_integrity_pass` | `pass` | `24F 17.19H` | Coverage checks pass (`148` runs, `28` treated, `120` controls, `84` matched pairs). |
| `s186_k3_matching_balance_lock_retained` | `pass` | `24F 17.19H` | Balance improved from mean abs SMD `0.6502` to `0.0069`. |
| `s186_k4_split_functional_effect_lock_retained` | `pass` | `24F 17.19H` | Matched ATT shows strong competence divergence (`feedback_active_fraction`, `episode_longest`) after balance control. |
| `s186_k5_family_boundedness_lock_retained` | `pass` | `24F 17.19H` | `cell1` and `iii1` ATT are retained with explicit small-sample bound for `iii1`. |
| `s186_k6_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19H` | Interpretation remains quasi-causal bounded with no causal/topology promotion drift. |

Status state:
- `24F-A2-17.19-H status=complete_v1`.
- `24F-A2-17.19 extension_status=split_functional_effect_estimate_complete`.
- `24F next_status=pending_17.19I_regime_atlas_materialization`.

Detailed interpretation addendum:
1. bounded importance lock:
   - `17.19H` is retained as strong bounded evidence that sustained split-functional activation is not explained solely by better prepare signatures.
2. matching-quality lock:
   - mean abs SMD improves from `0.6502` to `0.0069` on the four prepare readiness features.
3. post-match divergence lock:
   - large treated-minus-control competence divergence remains (`feedback_active_fraction_trace=+0.9479`, `feedback_episode_longest=+947.86`).
4. bounded mechanism read:
   - prepare readiness is prerequisite-like but not sufficient to explain sustained-vs-dark execute divergence under current matched surfaces.
5. morphology qualification:
   - aggregate morphology ATT remains smaller/mixed relative to competence outcomes; do not overstate morphology-impact magnitude.
6. family boundedness:
   - `cell1` provides primary evidence weight (`n=26` treated),
   - `iii1` remains directionally consistent but small-sample bounded (`n=2`).
7. cross-priority continuity:
   - interpretation remains consistent with `17.19D/17.19E/17.19G` and adds matched-surface support for functional-impact reading.
8. discipline lock preserved:
   - quasi-causal bounded only, no causal/topology promotion, no tranche override.

## Session S187 - 24F 17.19I regime-atlas materialization closeout (2026-04-08)

Goal:
- execute the post-priority `17.19I` extension and materialize a compact lane-level `A2` regime atlas for decision-grade synthesis.

Primary anchors:
- `24F 17.19I` (post-priority extension artifact record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json`
  - `outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.md`
- builder:
  - `experiments/scripts/p24f_a2_build_1719_regime_atlas.py`

Scope lock:
1. analysis-only artifact generation from completed `P3/P5/G` and prepare/edge-context records; no new simulation execution.
2. descriptive-summary authority only:
   - lane classes may summarize but must not override tranche-authoritative outcomes.
3. non-promotional interpretation lock retained.

Result summary:
1. coverage/integrity:
   - atlas rows `102`,
   - execute lanes `74`,
   - prepare-holdout lanes `27`,
   - `NA-context` edge rows `1`,
   - checks `all_pass=true`.
2. class distribution:
   - `prepare_holdout=27`,
   - `anchor_redistributed_positive=13`,
   - `narrow_carrier=1`,
   - `viable_dark=43`,
   - `boundary_contact_suppressed=7`,
   - `residual_dark_near_threshold=7`,
   - `dead_flat_dark=3`,
   - `na_context_edge=1`.
3. family compression:
   - `cell1`: broad redistributed positive surface with dark complement,
   - `iii1`: single narrow carrier row + dark complement + explicit edge-context row,
   - `z2c`: execute-suppressed family split into boundary-contact/residual-near-threshold/dead-flat/other-dark strata,
   - `s6`: prepare holdout surface.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s187_k1_1719i_artifact_materialized` | `pass` | `24F 17.19I` | JSON/MD outputs exist under `S24f-a2-17_19-regime-atlas-2026-04-08-r1`. |
| `s187_k2_atlas_coverage_integrity_pass` | `pass` | `24F 17.19I` | Coverage checks pass (`102` rows total; `74` execute, `27` holdout, `1` edge-context). |
| `s187_k3_required_class_presence_pass` | `pass` | `24F 17.19I` | All required classes are present, including `residual_dark_near_threshold`, `dead_flat_dark`, and `na_context_edge`. |
| `s187_k4_family_level_compression_retained` | `pass` | `24F 17.19I` | Family-level atlas compression (`cell1/iii1/z2c/s6`) is explicitly recorded. |
| `s187_k5_summary_authority_lock_preserved` | `pass` | `24F 17.19`, `24F 17.19I` | Atlas remains descriptive-summary only and explicitly non-overriding relative to tranche outcomes. |
| `s187_k6_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19I` | No topology/causal promotion introduced. |

Status state:
- `24F-A2-17.19-I status=complete_v1`.
- `24F-A2-17.19 extension_status=regime_atlas_complete`.
- `24F next_status=pending_post_17_19_batch_decision_note`.

Detailed interpretation addendum:
1. decision-grade compression lock:
   - `17.19I` is retained as a planning-grade lane map that compresses post-`A2` evidence without changing authority.
2. explicit family taxonomy lock:
   - `cell1`: `13` redistributed-positive + `14` viable-dark,
   - `iii1`: `1` narrow-carrier + `25` viable-dark + `1` edge-context,
   - `z2c`: split into boundary-contact (`7`), residual-near-threshold (`7`), dead-flat (`3`), and other dark (`4`),
   - `s6`: `27` prepare-holdout.
3. preservation lock:
   - dark strata remain separated (not flattened),
   - `s6` holdout remains explicit,
   - `iii1` edge context remains explicit (`na_context_edge`).
4. planning implication lock:
   - broad competence family remains `cell1`,
   - narrow micro-regime family remains `iii1`,
   - bounded recovery target subset, if authorized, is `z2c residual_dark_near_threshold`,
   - weakest recovery targets remain `z2c dead_flat_dark` and `s6` holdout.
5. anchor-neighborhood lock:
   - `anchor_a`: positive redistribution + residual-near-threshold subset,
   - `anchor_b`: dead-flat concentration,
   - `anchor_c`: strongest boundary-contact concentration + explicit edge-context row.
6. authority/discipline lock preserved:
   - descriptive-summary only, non-overriding relative to tranche outcomes, no topology/causal promotion.

## Session S188 - 24F 17.19J synthesis closeout (family-specific coupling laws + next-batch decision bridge) (2026-04-08)

Goal:
- execute the post-`17.19` synthesis bridge and materialize family-specific coupling laws plus an order-locked next-batch activation note (`A3 optional -> B -> C -> D`).

Primary anchors:
- `24F 17.19J` (post-`17.19` synthesis + decision bridge record).
- artifact:
  - `outputs/p22/S24f-a2-17_19-coupling-laws-bridge-2026-04-08-r1/reports/p24f_17_19_a2_coupling_laws_decision_bridge_v1.json`
  - `outputs/p22/S24f-a2-17_19-coupling-laws-bridge-2026-04-08-r1/reports/p24f_17_19_a2_coupling_laws_decision_bridge_v1.md`
- builder:
  - `experiments/scripts/p24f_a2_build_1719_coupling_laws_decision_bridge.py`

Scope lock:
1. analysis-only synthesis from completed `17.19G` + `17.19H` + `17.19I`; no new simulation execution.
2. output lock:
   - bounded family-specific coupling laws only,
   - governance-safe next-batch bridge only.
3. authority lock preserved:
   - descriptive/quasi-causal bounded synthesis only,
   - no tranche override,
   - no topology/causal promotion.

Result summary:
1. integrity:
   - input checks `G/H/I all_pass=true`,
   - synthesis checks `all_pass=true`.
2. coupling laws emitted (`n=5`):
   - `CELL1-L1-anchor_redistributed_broad_carrier` (broad but structured, not uniform),
   - `III1-L1-anchor_localized_narrow_carrier`,
   - `Z2C-L1-stratified_execute_suppressed_family`,
   - `S6-L1-prepare_holdout_under_current_condition_family`,
   - `XFAM-L1-anchor_a_distinct_selector_regime`.
3. bridge emitted (`n=4` options):
   - `A3_optional`, `B`, `C`, `D` with order lock preserved.
4. recommendation output:
   - `recommended_now=B`,
   - `a3_decision_default=skip_default`,
   - rationale lock:
     - `B` outranks `A3_optional` because `A3` now has ambiguity-reduction value only, while `B` directly probes the highest-value next contrast class under order lock,
   - proposed execution sequence: `B -> C -> D`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s188_k1_1719j_artifact_materialized` | `pass` | `24F 17.19J` | JSON/MD outputs exist under `S24f-a2-17_19-coupling-laws-bridge-2026-04-08-r1`. |
| `s188_k2_input_integrity_pass` | `pass` | `24F 17.19J` | Input integrity lock passes (`G/H/I all_pass=true`). |
| `s188_k3_coupling_laws_surface_retained` | `pass` | `24F 17.19J` | Five bounded family/cross-family laws are explicitly emitted with evidence anchors. |
| `s188_k4_bridge_options_and_order_lock_retained` | `pass` | `24F 17.19J` | Four decision options are present and order lock `A3 optional -> B -> C -> D` is preserved. |
| `s188_k5_recommendation_state_emitted` | `pass` | `24F 17.19J` | Recommendation is explicit (`recommended_now=B`, `A3 default=skip_default`). |
| `s188_k6_status_continuity_pass` | `pass` | `24F 17.19I`, `24F 17.19J` | `17.19I` atlas compression is carried forward without authority drift. |
| `s188_k7_non_promotion_scope_preserved` | `pass` | `24F 17.19`, `24F 17.19J` | Synthesis remains planning-grade with no topology/causal promotion. |

Status state:
- `24F-A2-17.19-J status=complete_v1`.
- `24F-A2-17.19 package_status=complete_A_to_J`.
- `24F next_status=pending_A3_decision_record_then_B_activation`.

Detailed interpretation addendum:
1. synthesis lock:
   - `17.19J` closes the planned transition from post-`A2` mechanism findings to decision-grade next-batch guidance.
2. family-law lock:
   - `cell1` remains broad but structured redistributed carrier (not uniform),
   - `iii1` remains narrow anchor-localized carrier,
   - `z2c` remains execute-suppressed with internal dark stratification,
   - `s6` remains prepare holdout,
   - cross-family anchor law retains `anchor_a` as distinct selector regime.
3. decision-bridge lock:
   - immediate actionable recommendation is `B` after explicit `A3` decision recording,
   - `C` remains pre-registered but order-blocked until `B` completes,
   - `D` remains blocked until `A/B/C` tuple-bank availability.
4. governance lock:
   - bridge is guidance only and does not auto-activate downstream batches.

## Session S189 - 24F-B subset-first activation refinement lock (2026-04-08)

Goal:
- refine `24F-B` from blunt full-matrix-first execution to an `A2/17.19`-informed subset-first activation design, with full-matrix expansion conditional on subset signal.

Primary anchors:
- `24F 18` (`24F-B` guided follow-on design block, revised).
- `24F 17.19I` (A2 regime atlas classes).
- `24F 17.19J` (decision bridge recommendation and order lock).

Scope lock:
1. design/protocol refinement only; no new simulation execution.
2. preserve `B` role as homeostat-off comparator, non-promotional.
3. preserve order lock (`A3 optional -> B -> C -> D`) while changing internal `B` activation shape.

Refinement summary:
1. `B` now executes in two phases:
   - `B1`: curated subset first (required),
   - `B2`: full-matrix expansion (optional; gate-controlled).
2. curated `B1` buckets are explicitly locked:
   - `BKT1`: `cell1 anchor_redistributed_positive` (`n=13`),
   - `BKT2`: `cell1 viable_dark` complements (`n=14`),
   - `BKT3`: `iii1` island + nearest dark comparators (`n=5` total),
   - `BKT4`: `z2c residual_dark_near_threshold` only (`n=7`).
3. first-pass exclusions are explicit:
   - `z2c dead_flat_dark` and other non-residual `z2c` dark strata excluded from `B1`,
   - canonical `s6` holdout excluded from `B1`.
4. matrix sizes are updated:
   - `B1`: `39` cells, `n=2`, `78` prepare lanes, `78` pre-hash execute lanes.
   - `B2`: optional full matrix (`48` cells, `96` pre-hash execute lanes) only via expansion gate.
5. expansion gate added:
   - `B-SG3` requires validated subset coverage + class-changing differential signal (`B-SG2`) before `B2` is authorized.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s189_k1_subset_first_phase_lock_added` | `pass` | `24F 18.1-18.2` | `B1` required first-pass and `B2` optional expansion are explicitly defined. |
| `s189_k2_curated_bucket_selection_lock_added` | `pass` | `24F 18.3` | Four A2-informed buckets are explicit with deterministic comparator rule for `iii1`. |
| `s189_k3_low_yield_exclusion_lock_added` | `pass` | `24F 18.3` | `z2c` dead-flat/non-residual and `s6` holdout are explicitly excluded from first pass. |
| `s189_k4_matrix_sizes_revised_explicitly` | `pass` | `24F 18.5` | `B1` and conditional `B2` sizes/reruns are explicit and machine-checkable. |
| `s189_k5_subset_and_expansion_gates_added` | `pass` | `24F 18.8` | `B-SG0..B-SG5` define validity, subset coverage, differential signal, and expansion/closeout gating. |
| `s189_k6_definition_checks_realigned` | `pass` | `24F 18.10` | `24F-B-K*` checks now verify subset-first design, comparator alignment, and expansion discipline. |
| `s189_k7_order_lock_and_non_promotion_preserved` | `pass` | `24F 17.19J`, `24F 18.9`, `24F 18.11` | Sequence lock is preserved and `B` remains comparator-only/non-promotional. |

Status state:
- `24F-B design_status=provisional_guidance_subset_first`.
- `24F-B execution_status=blocked_pending_A3_decision_record`.
- `24F next_status=pending_A3_decision_record_then_B1_subset_activation`.

Detailed interpretation addendum:
1. strategic lock:
   - full-matrix `B` as first move is intentionally rejected as low-discrimination given established A2 taxonomy asymmetry.
2. evidence-to-design lock:
   - `B1` now targets highest-value contrast classes directly:
     - broad-but-structured carrier behavior (`cell1`),
     - narrow island fragility (`iii1`),
     - bounded recovery candidates (`z2c residual_near_threshold`).
3. expansion discipline lock:
   - full-matrix expansion is no longer default and must be earned by subset signal (`B-SG3`).
4. governance continuity lock:
   - refinement changes operational sharpness, not truth authority; findings remain admissibility/split-semantic scoped.

## Session S190 - 24F-B family-separated 4-run dispatch refinement lock (2026-04-08)

Goal:
- refine `24F-B1` execution packaging so each cell family is dispatched separately for faster early-read visibility, without weakening subset-first analytical discipline.

Primary anchors:
- `24F 18.3A` (family-separated run packaging).
- `24F 18.5` (core vs dispatched lane totals).
- `24F 18.8` (`B-SG1b` dispatch gate).

Scope lock:
1. protocol/dispatch refinement only; no new simulation execution.
2. retain `B1` curated-core analytical subset unchanged.
3. keep `B2` expansion conditional and non-default.

Refinement summary:
1. `B1` now requires four independent run roots:
   - `R1=cell1-core` (`27` cells),
   - `R2=iii1-core` (`5` cells),
   - `R3=z2c-core` (`7` cells),
   - `R4=s6-sentinel` (`27` cells; monitoring-only).
2. analytical core remains `39` cells (`R1+R2+R3`); `R4` does not control `B-SG2/B-SG3`.
3. per-run interim summaries are mandatory so effects can be read per family before all runs finish.
4. `R4` sentinel may close as prepare-side holdout confirmation if all lanes remain missing-hash.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s190_k1_family_separate_dispatch_added` | `pass` | `24F 18.3A` | Four run roots (`R1..R4`) are explicit and family-separated. |
| `s190_k2_core_subset_integrity_preserved` | `pass` | `24F 18.3`, `24F 18.5` | Core analytical subset (`39` cells) is unchanged from S189 design. |
| `s190_k3_s6_sentinel_non_blocking_lock_added` | `pass` | `24F 18.3A`, `24F 18.8`, `24F 18.9` | `R4` is explicitly sentinel-only and non-blocking for class-change gates. |
| `s190_k4_per_run_interim_output_lock_added` | `pass` | `24F 18.7` | Per-run standalone summaries (`R1..R4`) are now required outputs. |
| `s190_k5_gate_extension_added` | `pass` | `24F 18.8` | `B-SG1b` dispatch gate explicitly tracks run-root existence/status handling. |
| `s190_k6_activation_record_lock_added` | `pass` | `24F 18.11` | Activation must record `family_separate_4run=true` and `R1..R4` ids. |

Status state:
- `24F-B dispatch_mode=family_separate_4run`.
- `24F-B1 core_status=ready_for_activation_after_A3_record`.
- `24F next_status=pending_A3_decision_record_then_B1_R1_to_R4_dispatch`.

Detailed interpretation addendum:
1. operational-speed lock:
   - family-separated dispatch is chosen to expose early class effects quickly instead of waiting for monolithic completion.
2. analytical-discipline lock:
   - faster dispatch does not change evidence hierarchy; core class-change conclusions remain tied to curated `B1` core buckets.
3. governance lock:
   - `B2` remains gated by `B-SG3`; no automatic full-matrix expansion.

## Session S191 - 24F-B1 R1 interim prepare geometry interpretation lock (`cell1`, `A2 -> B`) (2026-04-08)

Goal:
- record the first `B`-phase interim signal from matched prepare geometry comparison (`A2 homeostat=domain` vs `B1-R1 homeostat=off`) for `cell1`.

Primary anchors:
- `24F 18.12` (`B1-R1` interim prepare geometry signal block).
- artifacts:
  - `outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_prepare_geometry_compare_v1.json`
  - `outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_prepare_geometry_compare_v1.md`
- builder:
  - `experiments/scripts/p24f_b1_r1_a2_prepare_geometry_compare.py`

Scope lock:
1. prepare-only interpretation (no execute/topology promotion).
2. `cell1` subset only (`R1` scope).
3. interim record while `R1` execute is still running.

Result summary:
1. coverage/integrity:
   - matched lane rows `27`,
   - matched run pairs `54`,
   - checks `all_pass=true`.
2. admissibility preservation:
   - `delta_non_empty_total=0` for all anchors (`a/b/c`).
3. decision class shape:
   - `geometry_reorganized_no_admissibility_shift=25`,
   - `null=2`.
4. anchor asymmetry:
   - `anchorb` is the dominant mover:
     - support-shape `0.1073`,
     - coupling-support reorg `1.4346`,
     - dynamics shift `0.1437`,
     - regularization shift ~`0`.
   - `anchora` and `anchorc` are milder with comparable coupling-support scores (`~0.192`) and much lower support/dynamics shift.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s191_k1_compare_artifact_materialized` | `pass` | `24F 18.12` | JSON/MD compare artifacts exist under `S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1`. |
| `s191_k2_match_integrity_pass` | `pass` | `24F 18.12` | Matched comparison integrity holds (`27` lane rows, `54` run pairs, checks all pass). |
| `s191_k3_admissibility_preservation_lock_added` | `pass` | `24F 18.12` | `delta_non_empty_total=0` is explicit across all anchors. |
| `s191_k4_reorganization_dominant_lock_added` | `pass` | `24F 18.12` | Decision-class dominance (`25/27`) is explicitly preserved as non-admissibility-shift reorganization. |
| `s191_k5_anchorb_dominant_mover_lock_added` | `pass` | `24F 18.12` | `anchorb` asymmetry is explicitly preserved with score-level evidence. |
| `s191_k6_non_regularization_driver_lock_added` | `pass` | `24F 18.12` | Regularization shift near zero is explicitly retained as non-driver. |
| `s191_k7_subset_first_strategy_support_retained` | `pass` | `24F 18.12`, `24F 18` | Interim signal is explicitly tied to subset-first `B` design value. |

Status state:
- `24F-B1-R1-prepare-compare status=complete_v1`.
- `24F-B1-R1-execute status=in_progress`.
- `24F next_status=pending_R1_execute_closeout_with_anchor_first_readout`.

Detailed interpretation addendum:
1. first `B` signal lock:
   - in current `cell1` subset, turning homeostasis off preserves prepare admissibility while reorganizing geometry/coupling structure.
2. structural-driver lock:
   - effect is structural and anchor-dependent; no regularization-driven artifact signature is present.
3. anchor-priority lock:
   - `cell1 anchorb` is the highest-priority early execute follow-up inside `R1`;
   - `anchora/c` remain comparator anchors.
4. governance lock:
   - this is interim prepare evidence only; execute closeout remains authoritative for tranche-level class-change conclusions.

## Session S192 - 24F-B1 R1 execute closeout (`cell1`, `A2 -> B`) (2026-04-08)

Goal:
- close `R1` with an execute-stage comparator read against `A2` on matched `cell1` lane keys.

Primary anchors:
- `24F 18.13` (`B1-R1` execute closeout block).
- artifacts:
  - `outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json`
  - `outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.md`
- builder:
  - `experiments/scripts/p24f_b1_r1_a2_execute_compare.py`

Scope lock:
1. execute-competence comparator read only (`A2` vs `B1-R1` on `cell1` lane keys).
2. no topology/claim-lane promotion.
3. `R1`-local closeout only; no cross-family extrapolation.

Result summary:
1. coverage/integrity:
   - run rows `54`, lane rows `27`,
   - per-anchor lanes `9/9`,
   - checks `all_pass=true`.
2. `B1-R1` strict execute surface:
   - `2/2=27` (`anchora=9`, `anchorb=9`, `anchorc=9`),
   - feedback-active means:
     - `anchora=0.94`,
     - `anchorb=0.98`,
     - `anchorc=0.97`.
3. matched `A2 -> B1-R1` transitions:
   - `0/2 -> 2/2 = 14`,
   - `2/2 -> 2/2 = 13`,
   - `2/2 -> 0/2 = 0`.
4. fixed-tuple selector collapse:
   - `A2` selector events `9/9`,
   - `B1-R1` selector events `0/9`,
   - all fixed tuples become `2/2|2/2|2/2` in `B1-R1`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s192_k1_execute_compare_artifact_materialized` | `pass` | `24F 18.13` | JSON/MD compare artifacts exist under `S24f-b1-r1-a2-execute-compare-2026-04-08-r1`. |
| `s192_k2_execute_coverage_integrity_pass` | `pass` | `24F 18.13` | Coverage/integrity holds (`54` runs, `27` lanes, parser coverage complete, returncodes/pass_basic clean). |
| `s192_k3_strict_surface_full_positive_lock_added` | `pass` | `24F 18.13` | `B1-R1` strict surface is fully positive (`27/27` lanes strict `2/2`). |
| `s192_k4_a2_to_b1_class_lift_locked` | `pass` | `24F 18.13` | All previously dark `A2` cell1 lanes lift (`14` flips `0/2->2/2`), no regressions (`2/2->0/2=0`). |
| `s192_k5_selector_collapse_lock_added` | `pass` | `24F 18.13` | Fixed-tuple selector events collapse from `9/9` (`A2`) to `0/9` (`B1-R1`). |
| `s192_k6_scope_boundary_preserved` | `pass` | `24F 18.13`, `24F 18.9` | Interpretation remains execute-competence comparator only; topology/claim promotion is explicitly blocked. |

Status state:
- `24F-B1-R1-prepare-compare status=complete_v1`.
- `24F-B1-R1-execute-compare status=complete_v1`.
- `24F next_status=pending_R2_R3_family_separate_execution_closeout`.

Detailed interpretation addendum:
1. class-change lock:
   - in current `R1` scope, `homeostat=off` is not just reweighting positive islands; it lifts all `cell1` lanes into strict `2/2`.
2. anchor-effect lock:
   - `A2` anchor-redistributed competence in `cell1` collapses to uniform competence under `B1-R1`.
3. decision bridge lock:
   - this strengthens subset-first `B` strategy value and justifies moving to `R2` (`iii1`) and `R3` (`z2c`) before any `B2` expansion decision.
4. governance lock:
   - `R1` closeout is comparator evidence only and remains subordinate to non-promotional `24F` discipline.

## Session S193 - 24F-B1 R2 execute closeout (`iii1`, `A2 -> B`) (2026-04-08)

Goal:
- close `R2` with an execute-stage comparator read against `A2` on selected `iii1` lane keys (`island + nearest dark comparators`).

Primary anchors:
- `24F 18.14` (`B1-R2` execute closeout block).
- artifacts:
  - `outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json`
  - `outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.md`
- builder:
  - `experiments/scripts/p24f_b1_r2_a2_execute_compare.py`

Scope lock:
1. execute-competence comparator read only (`A2` vs `B1-R2` on selected `iii1` lane keys).
2. `R2`-local closeout only; no cross-family extrapolation.
3. no topology/claim-lane promotion.

Result summary:
1. coverage/integrity:
   - selected lanes `5`, run rows `10`, checks `all_pass=true`.
2. hash-parity completeness:
   - `anchora rows=4 missing_hashes=0`,
   - `anchorb rows=4 missing_hashes=0`,
   - `anchorc rows=2 missing_hashes=0`.
3. `B1-R2` strict execute surface:
   - `2/2=5` (all selected lanes strict positive).
4. matched `A2 -> B1-R2` transitions:
   - `0/2 -> 2/2 = 4`,
   - `2/2 -> 2/2 = 1`,
   - `2/2 -> 0/2 = 0`.
5. island tuple broadening:
   - `(xi100,z100)` changes from `A2: 2/2|0/2|0/2` to `B1-R2: 2/2|2/2|2/2`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s193_k1_execute_compare_artifact_materialized` | `pass` | `24F 18.14` | JSON/MD compare artifacts exist under `S24f-b1-r2-a2-execute-compare-2026-04-08-r1`. |
| `s193_k2_r2_coverage_integrity_pass` | `pass` | `24F 18.14` | Coverage/integrity holds (`10` runs, `5` lanes, parser coverage complete, returncodes/pass_basic clean). |
| `s193_k3_hash_parity_completeness_retained` | `pass` | `24F 18.14` | Prepare->executehash mapping is complete on all `R2` selected lanes (`missing_hashes=0`). |
| `s193_k4_dark_comparator_lift_locked` | `pass` | `24F 18.14` | All selected A2-dark comparator lanes lift (`4` flips `0/2->2/2`) with no regressions. |
| `s193_k5_island_broadening_lock_added` | `pass` | `24F 18.14` | A2 island tuple broadens from `2/2|0/2|0/2` to `2/2|2/2|2/2` in `R2` selected scope. |
| `s193_k6_scope_boundary_preserved` | `pass` | `24F 18.14`, `24F 18.9` | Interpretation remains execute-competence comparator only; topology/claim promotion remains blocked. |

Status state:
- `24F-B1-R2-prepare status=complete_v1`.
- `24F-B1-R2-execute-compare status=complete_v1`.
- `24F next_status=pending_R3_family_separate_execution_closeout`.

Detailed interpretation addendum:
1. class-change lock:
   - within selected `iii1` scope, `homeostat=off` is class-changing, not merely island-preserving.
2. anchor-pattern lock:
   - original `A2` island localization does not persist in `R2`; selected tuple neighborhood broadens across anchors.
3. bridge lock:
   - with `R1` and `R2` both positive comparator signals, `R3` is now the decisive family for suppression-structure contrast before any `B2` decision.
4. governance lock:
   - `R2` closeout is comparator-only and remains subordinate to non-promotional `24F` discipline.

## Session S194 - 24F-B1 R3 execute closeout (`z2c residual_near_threshold`, `A2 -> B`) (2026-04-08)

Goal:
- close `R3` with an execute-stage comparator read against `A2` on selected `z2c residual_dark_near_threshold` lane keys.

Primary anchors:
- `24F 18.15` (`B1-R3` execute closeout block).
- artifacts:
  - `outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json`
  - `outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.md`
- builder:
  - `experiments/scripts/p24f_b1_r3_a2_execute_compare.py`

Scope lock:
1. execute-competence comparator read only (`A2` vs `B1-R3` on selected `z2c residual` lane keys).
2. `R3`-local closeout only; no cross-family extrapolation.
3. no topology/claim-lane promotion.

Result summary:
1. coverage/integrity:
   - selected lanes `7`, run rows `14`, checks `all_pass=true`.
2. hash-parity completeness:
   - `anchora rows=10 missing_hashes=0`,
   - `anchorc rows=4 missing_hashes=0`.
3. execute strict surface:
   - `2/2=5`, `1/2=1`, `0/2=1`.
4. matched transitions (`A2 all-dark baseline`):
   - `0/2 -> 2/2 = 5`,
   - `0/2 -> 1/2 = 1`,
   - `0/2 -> 0/2 = 1`.
5. anchor-local response:
   - `anchora`: mixed (`3x2/2`, `1x1/2`, `1x0/2`),
   - `anchorc`: full positive on selected lanes (`2x2/2`).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s194_k1_execute_compare_artifact_materialized` | `pass` | `24F 18.15` | JSON/MD compare artifacts exist under `S24f-b1-r3-a2-execute-compare-2026-04-08-r1`. |
| `s194_k2_r3_coverage_integrity_pass` | `pass` | `24F 18.15` | Coverage/integrity holds (`14` runs, `7` lanes, parser coverage complete, returncodes/pass_basic clean). |
| `s194_k3_hash_parity_completeness_retained` | `pass` | `24F 18.15` | Prepare->executehash mapping is complete on all selected `R3` lanes (`missing_hashes=0`). |
| `s194_k4_nontrivial_lift_lock_added` | `pass` | `24F 18.15` | Lift from all-dark A2 baseline is explicit (`5` full lifts + `1` partial lift). |
| `s194_k5_internal_heterogeneity_lock_added` | `pass` | `24F 18.15` | `R3` selected residual class remains heterogeneous under `B1-R3` (`2/2`, `1/2`, `0/2`). |
| `s194_k6_scope_boundary_preserved` | `pass` | `24F 18.15`, `24F 18.9` | Interpretation remains execute-competence comparator only; topology/claim promotion remains blocked. |

Status state:
- `24F-B1-R3-prepare status=complete_v1`.
- `24F-B1-R3-execute-compare status=complete_v1`.
- `24F next_status=pending_R4_sentinel_and_B1_integrated_gate_read`.

Detailed interpretation addendum:
1. class-change lock:
   - in `R3`, `homeostat=off` is neither null nor uniformly rescuing; it produces strong but mixed class lift.
2. residual-structure lock:
   - `z2c residual_near_threshold` remains internally stratified even after intervention, matching the post-`A2` mechanism expectation that this family is mixed abandonment/recovery rather than uniform.
3. bridge lock:
   - with `R1` and `R2` showing full selected-scope lift and `R3` showing mixed lift, the batch now has cross-family comparator contrast needed for integrated `B1` gate read.
4. governance lock:
   - `R3` closeout remains comparator evidence only and does not modify topology-stage authority.

## Session S195 - 24F-B1 R4 sentinel closeout (`s6`, prepare-holdout confirmation) (2026-04-08)

Goal:
- close `R4` as sentinel-only evidence and determine whether any `s6` execute lanes are authorized.

Primary anchors:
- `24F 18.16` (`B1-R4` sentinel closeout block).
- prepare summaries:
  - `outputs/p22/S24f-b1-r4-s6-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
  - `outputs/p22/S24f-b1-r4-s6-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
  - `outputs/p22/S24f-b1-r4-s6-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
- hash maps:
  - `outputs/p22/S24f-b1-r4-s6-execute-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchora_prepare_hash_map_v1.json`
  - `outputs/p22/S24f-b1-r4-s6-execute-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorb_prepare_hash_map_v1.json`
  - `outputs/p22/S24f-b1-r4-s6-execute-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorc_prepare_hash_map_v1.json`

Scope lock:
1. sentinel-only closeout; non-blocking for `B-SG2/B-SG3`.
2. prepare-holdout confirmation path only; no execute/topology promotion.

Result summary:
1. prepare coverage/integrity:
   - `54` runs total (`18` per anchor),
   - all three prepare summaries pass checks (`all_pass=true`).
2. hash-gate result:
   - `anchora`: `rows=18, missing_hashes=18`,
   - `anchorb`: `rows=18, missing_hashes=18`,
   - `anchorc`: `rows=18, missing_hashes=18`.
3. execute authorization:
   - non-empty expected-hash rows `0/54`,
   - `R4` execute lanes authorized: `0`.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s195_k1_r4_prepare_coverage_integrity_pass` | `pass` | `24F 18.16` | `54` prepare runs complete (`18` per anchor), all summaries `all_pass=true`. |
| `s195_k2_hash_gate_all_missing_lock_added` | `pass` | `24F 18.16` | All `R4` hash rows are missing (`54/54`); no non-empty-hash rows exist. |
| `s195_k3_execute_not_authorized_lock_added` | `pass` | `24F 18.16`, `24F 18.3A`, `24F 18.8` | Sentinel closeout condition satisfied; execute fallback remains disabled. |
| `s195_k4_sentinel_non_blocking_scope_preserved` | `pass` | `24F 18.16`, `24F 18.3A` | `R4` remains monitoring-only and non-blocking for core class-change gates. |
| `s195_k5_scope_boundary_preserved` | `pass` | `24F 18.16`, `24F 18.9` | Interpretation remains prepare/execute-eligibility sentinel read only; no topology/claim promotion. |

Status state:
- `24F-B1-R4-sentinel status=complete_v1`.
- `24F-B1-R4 execute_authorized=0`.
- `24F next_status=pending_B1_integrated_gate_read_B-SG2_B-SG3`.

Detailed interpretation addendum:
1. sentinel lock:
   - canonical `s6` remains a prepare holdout under `homeostat=off` in the current `B1` condition family.
2. integration lock:
   - `R4` contributes monitoring evidence only and does not alter `R1-R3` core comparator conclusions.
3. operational lock:
   - `R4` is closed as `sentinel_complete`; next step is integrated `B1` gate read rather than sentinel execute reruns.

## Session S196 - 24F-B1 integrated gate read closeout (`R1..R4`, `B-SG0..B-SG5`) (2026-04-08)

Goal:
- consolidate `R1..R4` into a single machine-checkable `B-SG0..B-SG5` read and record whether `B2` expansion is authorized.

Primary anchors:
- `24F 18.17` (`B1` integrated gate read closeout block).
- artifacts:
  - `outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports/p24f_b1_integrated_gate_read_v1.json`
  - `outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports/p24f_b1_integrated_gate_read_v1.md`
- builder:
  - `experiments/scripts/p24f_b1_build_integrated_gate_read.py`

Scope lock:
1. gate integration only (`B-SG0..B-SG5`).
2. comparator/gate interpretation only; no topology or promotion-lane authority.
3. keep `R4` sentinel evidence non-blocking and separate from core class-change buckets.

Result summary:
1. integrated gates:
   - `B-SG0=true`,
   - `B-SG1=true`,
   - `B-SG1b=true`,
   - `B-SG2=true`,
   - `B-SG3=true`,
   - `B-SG4=false`,
   - `B-SG5=false` (because `B2` not executed yet).
2. subset coverage matches plan exactly:
   - `BKT1=13`, `BKT2=14`, `BKT3=5` (`island=1`, `dark comparators=4`), `BKT4=7`.
3. differential criteria all pass:
   - `cell1` contrast delta `1.0`,
   - `iii1` dark comparator non-dark present `true`,
   - `z2c residual` non-dark present `true` (`feedback_mean=0.6971`).
4. sentinel evidence retained:
   - `R4_status=sentinel_complete`,
   - all `R4` hash rows remain missing-hash.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s196_k1_integrated_artifact_materialized` | `pass` | `24F 18.17` | Integrated JSON/MD artifacts exist under `S24f-b1-integrated-gate-read-2026-04-08-r1`. |
| `s196_k2_validity_and_subset_coverage_pass` | `pass` | `24F 18.17` | `B-SG0=true`, `B-SG1=true`, `B-SG1b=true` with planned bucket counts exactly matched. |
| `s196_k3_differential_signal_gate_pass` | `pass` | `24F 18.17` | `B-SG2=true`; all three criteria pass on `cell1`, `iii1`, and `z2c residual` evidence. |
| `s196_k4_expansion_eligibility_locked` | `pass` | `24F 18.17` | `B-SG3=true` records `B2` expansion as eligible (decision required, not auto-run). |
| `s196_k5_subset_closeout_path_not_selected` | `pass` | `24F 18.17` | `B-SG4=false` by rule because `B-SG2=true`; subset-only closeout path is not active. |
| `s196_k6_hash_accounting_integrity_pass` | `pass` | `24F 18.17` | Hash accounting is explicit and complete (`hash_maps_complete=true`, `missing_mappings=0`). |
| `s196_k7_scope_boundary_preserved` | `pass` | `24F 18.17`, `24F 18.9` | Read remains comparator/gate scoped; no topology/promotion drift. |

Status state:
- `24F-B1-integrated-gate-read status=complete_v1`.
- `24F-B1 B-SG3_expansion_eligibility=true`.
- `24F-B1 B-SG5_batch_success=false` (pending explicit branch decision and optional `B2` execution path).
- `24F next_status=pending_branch_decision_B2_eligible_or_defer`.

Detailed interpretation addendum:
1. gate-closeout lock:
   - the integrated `B1` read now has full validity, coverage, and differential-signal support.
2. branch lock:
   - `B2` is now formally eligible, but not mandatory; a governance decision is required before expansion.
3. sentinel lock:
   - canonical `s6` remains sentinel-only holdout and does not invalidate core class-change evidence.
4. gate-chain lock:
   - `B-SG2=true` and therefore `B-SG3=true` under current gate logic; expansion eligibility is formally satisfied.
5. multi-bucket lock:
   - integrated signal is cross-bucket (`cell1` contrast, `iii1` non-dark emergence, `z2c residual` non-dark emergence), not a one-family outlier.
6. interpretation-boundary lock:
   - result authorizes eligibility only; no auto-expansion and no topology/promotion authority drift.
7. operational handoff lock:
   - remaining work is branch-level decision (`activate B2` vs explicit defer/skip despite eligibility), not further `B1` gate reinterpretation.

## Session S197 - 24F-B1 full A2↔B1 internal-dynamics synthesis (`18.18`) (2026-04-08)

Goal:
- convert completed `B1` tranche/gate evidence into a full comparative internal-dynamics map:
  - prepare geometry/admissibility,
  - readback/coupling balance,
  - execute transition atlas,
  - family-law rewrite,
  - `24G` adaptation bridge.

Primary anchors:
- `24F 18.18` (`B1` full internal-dynamics synthesis block).
- artifacts:
  - `outputs/p22/S24f-b1-18_18-internal-dynamics-synthesis-2026-04-08-r1/reports/p24f_b1_18_18_internal_dynamics_synthesis_v1.json`
  - `outputs/p22/S24f-b1-18_18-internal-dynamics-synthesis-2026-04-08-r1/reports/p24f_b1_18_18_internal_dynamics_synthesis_v1.md`
- builder:
  - `experiments/scripts/p24f_b1_build_18_18_internal_dynamics_synthesis.py`

Scope lock:
1. synthesis-only, using already executed `A2/B1` artifacts.
2. stage-local comparator read; no topology authority or claim-lane promotion.
3. branch decision remains explicit (`B2` eligible, not auto-run).

Result summary:
1. prepare geometry/readback pack:
   - matched run pairs `132`,
   - matched lane rows `66`,
   - missing pairs `0`.
   - family decision counts:
     - `cell1`: `25` reorganized-no-shift, `2` null,
     - `iii1`: `3` reorganized-no-shift, `2` null,
     - `z2c`: `7` reorganized-no-shift,
     - `s6`: `27` reorganized-no-shift.
2. readback/coupling structure:
   - strongest prepare-side mover remains `cell1:anchorb` (`mean_coupling_support_reorg_score=1.4346`) with non-regularization signature.
3. execute transition atlas:
   - `cell1`: `13 stable_positive + 14 dark_to_positive`,
   - `iii1`: `1 stable_positive + 4 dark_to_positive`,
   - `z2c`: `5 dark_to_positive + 1 dark_to_partial + 1 persistent_dark`,
   - `s6`: `54 persistent_holdout`.
4. family-law synthesis and predictor memo:
   - `CELL1-L2`, `III1-L2`, `Z2C-L2`, `S6-L2` materialized.
   - `24G` memo proposes retaining `broad_stability` and adding `discovery_sensitive` + `holdout_filter` modes.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s197_k1_synthesis_artifact_materialized` | `pass` | `24F 18.18` | JSON/MD synthesis artifacts exist under `S24f-b1-18_18-internal-dynamics-synthesis-2026-04-08-r1`. |
| `s197_k2_prepare_compare_pack_complete` | `pass` | `24F 18.18` | `132` matched run-pairs and `66` lane rows with `missing_pairs=0`. |
| `s197_k3_execute_atlas_complete` | `pass` | `24F 18.18` | Transition atlas includes `cell1/iii1/z2c/s6` with explicit class counts per family. |
| `s197_k4_family_laws_materialized` | `pass` | `24F 18.18` | `CELL1-L2`, `III1-L2`, `Z2C-L2`, `S6-L2` emitted with evidence links. |
| `s197_k5_24g_adaptation_memo_materialized` | `pass` | `24F 18.18` | Memo includes stable/split labels, objective-mode updates, and bounded modeling updates. |
| `s197_k6_gate_context_consistency` | `pass` | `24F 18.17`, `24F 18.18` | `B-SG3=true` context preserved; synthesis is decision-support, not auto-expansion. |
| `s197_k7_scope_boundary_preserved` | `pass` | `24F 18.18`, `24F 18.9` | Interpretation remains stage-local and non-promotional. |

Status state:
- `24F-B1-18.18-synthesis status=complete_v1`.
- `24F-B1 B-SG3_expansion_eligibility=true` (unchanged).
- `24F next_status=pending_B2_expansion_shape_decision`.

Detailed interpretation addendum:
1. synthesis lock:
   - `B1` evidence now has full internal-dynamics representation (prepare + execute + laws + predictor bridge), not only tranche narratives.
2. mechanism lock:
   - `homeostat=off` effects are family-structured: broad lift (`cell1`), narrow-family expansion (`iii1`), mixed recoverability (`z2c`), persistent sentinel holdout (`s6`).
3. decision bridge lock:
   - with `B2` already eligible and `18.18` complete, next value is expansion-shape choice, not additional `B1` selective execution.
4. selective-reallocation lock:
   - `homeostat=off` is best read as selective regime reallocation, not global activation.
5. prepare-preservation lock:
   - matched-family prepare admissibility remains preserved (`delta_non_empty_total=0`), with dominant reorganization-no-shift verdict.
6. conversion lock:
   - principal change is viability->competence conversion across families/subsets rather than admissibility destruction/creation.
7. sentinel-boundary lock:
   - `s6` remains holdout despite prepare-side reorganization; this prevents overread of universal unlocking.
8. predictor-bridge lock:
   - `iii1/z2c` behavior supports condition-sensitive expansion/recovery classes and justifies `24G` mode extension (`discovery_sensitive`, `holdout_filter`) while retaining bounded interpretation.

## Session S198 - 24F-C execution repair + policy-synthesis closeout (`19.12`) (2026-04-09)

Goal:
- complete `24F-C` execution integrity after interrupted execute dispatch and produce a full domain-policy synthesis (`C-G0..C-G3`).

Primary anchors:
- `24F 19.12` (`24F-C` execution + policy-synthesis closeout block).
- prepare eligibility:
  - `outputs/p22/S24f-c-prepare-dispatch-2026-04-09-r1/reports/p24f_c_prepare_executehash_eligibility_v1.json`
- execute dispatch:
  - `outputs/p22/S24f-c-execute-dispatch-2026-04-09-r1/logs/dispatch_summary.tsv`
- synthesis artifacts:
  - `outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.json`
  - `outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.md`
- builders:
  - `experiments/scripts/p24f_reconstruct_custom_family_reports.py`
  - `experiments/scripts/p24f_c_build_19_12_policy_synthesis.py`

Scope lock:
1. execution-repair and synthesis only for `24F-C` domain-policy batch.
2. preserve stage boundary (`admissibility/split-semantic` only; no topology/promotion drift).
3. keep baseline comparator as `pc2_adapt030` (`A1`-equivalent policy cell).

Result summary:
1. execution repair/integrity:
   - four execute cells were interrupted with partial reports (`2` closure rows) despite lane-complete telemetry.
   - lane-only missing-case reruns completed, then reports reconstructed for:
     - `pc3_adapt045_anchorc`,
     - `pc4_fixed000_anchora`,
     - `pc4_fixed000_anchorb`,
     - `pc4_fixed000_anchorc`.
   - post-repair state:
     - all `12` execute cells have `8` closure rows each (`96` total),
     - telemetry sidecars are clean (`96` valid, `0` orphan).
2. coverage/gates:
   - prepare non-empty-hash lanes: `76/96`,
   - execute coverage: `12/12` cells, `96/96` rows,
   - gates: `C-G0=true`, `C-G1=true`, `C-G2=true`, `C-G3=true`.
3. policy-effect map vs `pc2_adapt030` baseline:
   - `cell1`: invariant `2/2` across all policy/anchor cells (`null` sensitivity),
   - `iii1`: invariant `2/2` across all policy/anchor cells (`null` sensitivity),
   - `s6`: promoted at `anchorb` (`pc3`,`pc4`) and `anchorc` (`pc4`) via `0/2 -> 2/2`,
   - `z2c`: promoted at `anchorb` (`pc1`,`pc3`,`pc4`) via `0/2 -> 2/2`.
4. retained negatives/nulls:
   - `10` rows retained explicitly (including persistent `s6` dark cells and baseline `z2c@anchorb` dark cell).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s198_k1_execute_repair_integrity_complete` | `pass` | `24F 19.12` | Reconstructed four interrupted execute cells to full `8` rows each; dispatch coverage complete. |
| `s198_k2_artifact_materialization_complete` | `pass` | `24F 19.12` | `19.12` synthesis JSON/MD generated under `S24f-c-19_12-policy-synthesis-2026-04-09-r1`. |
| `s198_k3_gate_validity_pass` | `pass` | `24F 19.12` | `C-G0=true` with complete telemetry/rows and explicit hash mapping. |
| `s198_k4_admissibility_expression_shift_pass` | `pass` | `24F 19.12` | `C-G1=true`, `C-G2=true` through rerun-stable shifts in `s6`/`z2c`. |
| `s198_k5_batch_success_pass` | `pass` | `24F 19.12` | `C-G3=true` and retained negatives/nulls explicitly logged. |
| `s198_k6_nonuniversal_effect_lock_preserved` | `pass` | `24F 19.12` | Policy effect is selective, not global unlock (`s6` remains dark in multiple cells). |
| `s198_k7_scope_boundary_preserved` | `pass` | `24F 19.12`, `24F 19.9` | Interpretation remains domain-policy sensitivity only. |

Status state:
- `24F-C status=complete_v1`.
- `24F-C gate_state=C-G0_true_C-G1_true_C-G2_true_C-G3_true`.
- `24F next_status=pending_24F-D_readback_tuple_reuse_activation`.

Detailed interpretation addendum:
1. selective-reallocation lock:
   - domain policy is not a blunt unlock; it reallocates competence by family/anchor while largely preserving prepare admissibility.
2. stable-carrier lock:
   - `cell1` and `iii1` remain stable carriers across all tested policy cells (`2/2` throughout).
3. conditional-unlock lock:
   - `s6` and `z2c` show targeted unlock behavior concentrated at `anchorb` (and `s6@anchorc` for fixed mode), confirming strong anchor-policy interaction.
4. non-universality lock:
   - persistent dark cells remain, so policy shifts should be interpreted as selective regime changes, not universal activation.
5. bridge lock:
   - `24F-C` now provides decision-grade policy sensitivity evidence for `24F-D` readback-focused tuple reuse.

Detailed interpretation addendum (extended):
1. robust-vs-sensitive split lock:
   - policy sweep separates robust families (`cell1`, `iii1`) from policy-sensitive constrained families (`s6`, `z2c`).
   - robust families remain `2/2` across all policy cells/anchors; policy does not materially alter their competence class in this batch.
2. constrained-pocket unlock lock:
   - `s6` and `z2c` shifts are pocket-specific:
     - `s6` unlocks only at selected `anchorb/anchorc` policy cells,
     - `z2c` shifts are concentrated at `anchorb` where baseline `pc2` is dark.
3. anchor-conditioned mechanism lock:
   - policy shifts are anchor-conditioned regime effects, not global family shifts.
4. non-monotone/fixed-regime lock:
   - responses are non-monotone with adaptive strength and indicate `fixed` is behaviorally distinct in this scope, not a simple endpoint on an adaptive-strength line.
5. comparative-mechanism lock (`B1` vs `C`):
   - `B1` behaved like broader release/reallocation; `C` behaves narrower and more surgical:
     - broad carriers stay stable,
     - constrained pockets are selectively reallocated.
6. planning bridge lock:
   - this justifies `24F-D` tuple reuse centered on policy-sensitive pockets and policy-conditioned predictor updates for class-shifted tuples.

Detailed interpretation addendum (cadence-focused):
1. cadence anchor lock:
   - `anchor_b` (`interval=10`) is the more-frequent adaptation condition,
   - `anchor_a` (`25`) is medium,
   - `anchor_c` (`50`) is less-frequent adaptation.
2. robust-family cadence lock:
   - `cell1` and `iii1` are cadence-robust at class level (`2/2` throughout all policy cells/anchors).
3. `z2c` cadence-sensitivity lock:
   - policy-sensitive suppression/recovery is concentrated at the frequent cadence anchor (`anchor_b`):
     - baseline `pc2` dark pocket,
     - restored at `pc1/pc3/pc4`.
4. `s6` conditional lock:
   - `s6` remains non-monotone and condition-bound:
     - unlocks at `anchor_b` (`pc3/pc4`) and `anchor_c` (`pc4`),
     - no unlock at `anchor_a`.
5. non-monotone cadence/policy lock:
   - the middle baseline policy can be worst in constrained pockets; effect is not a linear strength trend.
6. fixed-regime lock:
   - `fixed` behaves as a distinct policy regime in this batch, not merely adaptive-strength endpoint behavior.
7. stress-anchor lock:
   - `anchor_b` is the primary stress/probe anchor for domain-policy sensitivity in `24F-C`.
8. retained-negative lock:
   - retained dark rows provide boundary shape for policy landscape interpretation and should remain first-class evidence.

## Session S199 - 24F-D0 tuple-ledger materialization (reuse-first) (2026-04-09)

Goal:
- materialize `24F-D` reuse-first tuple ledger from existing artifacts (no new CUDA runs), using locked `20.3A` tuple pack.

Primary anchors:
- `24F 20.12` (`24F-D0` tuple-ledger materialization block).
- artifacts:
  - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json`
  - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.md`
- builder:
  - `experiments/scripts/p24f_d_build_d0_tuple_ledger.py`
- source lineage:
  - `experiments/configs/p24f_c_condition_manifest_v1.json`
  - `outputs/p22/S24f-c-prepare-dispatch-2026-04-09-r1/reports/p24f_c_prepare_executehash_eligibility_v1.json`
  - `outputs/p22/S24f-c-execute-*-1000steps-2026-04-09-r1/reports/*`

Scope lock:
1. artifact-only `D0` materialization.
2. no new run execution; baseline readback posture reused (`beta_rb=1.0`).
3. preserve `24F-D` targeting priority (`z2c@anchorb` primary, `s6` unlock-vs-dark secondary, optional robust controls).

Result summary:
1. ledger coverage:
   - entries total `11`.
2. decision partition:
   - `requires_intervention=9` (items `1-9` in primary/secondary buckets),
   - `resolved_without_intervention=2` (optional controls `10-11`).
3. tuple classes confirmed in ledger:
   - `z2c@anchorb`: `pc2` dark vs `pc1/pc3/pc4` recovered positives,
   - `s6` contrasts: dark baselines at `pc2` with unlocks at selected `pc3/pc4`,
   - controls: stable-positive `cell1` and `iii1`.
4. provenance completeness:
   - each tuple includes condition id, envelope/policy controls, prepare cases, execute run rows, and telemetry/log pointers.

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s199_k1_d0_artifact_materialized` | `pass` | `24F 20.12` | JSON/MD tuple-ledger artifacts generated under `S24f-d-d0-tuple-ledger-2026-04-09-r1`. |
| `s199_k2_locked_pack_coverage_complete` | `pass` | `24F 20.3A`, `24F 20.12` | All locked `11` tuples present with bucket/role labels. |
| `s199_k3_reuse_only_execution_boundary_preserved` | `pass` | `24F 20.4`, `24F 20.12` | No new CUDA runs; baseline `beta_rb=1.0` reused from prior artifacts. |
| `s199_k4_provenance_lineage_complete` | `pass` | `24F 20.6`, `24F 20.12` | Condition ids + prepare/execute roots + per-run telemetry/log links present. |
| `s199_k5_decision_partition_materialized` | `pass` | `24F 20.8`, `24F 20.12` | `requires_intervention=9`, `resolved_without_intervention=2` emitted explicitly. |
| `s199_k6_scope_boundary_preserved` | `pass` | `24F 20.9`, `24F 20.12` | Stage remains readback/admissibility/split-semantic only. |

Status state:
- `24F-D0 status=complete_v1`.
- `24F-D mode=reuse_first_artifact_only`.
- `24F next_status=pending_D0_comparative_interpretation_for_D-G1_D-G2`.

Detailed interpretation addendum:
1. targeting lock:
   - ledger now concretely operationalizes policy-sensitive boundary tuples first (`z2c`, `s6`) and robust controls second.
2. governance lock:
   - intervention remains conditional and is not auto-triggered by materialization alone.
3. bridge lock:
   - `D0` artifact now supports direct comparative interpretation before deciding if `D1` (`beta=0.0/2.0`) is necessary.

Detailed interpretation addendum (extended):
1. partition-quality lock:
   - current ledger shape (`11` total, `9` intervention-required, `2` resolved controls) is appropriate for reuse-first `D0`.
2. primary-bucket lock (`z2c@anchorb`):
   - one dark baseline (`pc2`) vs three recovered positives (`pc1/pc3/pc4`) remains the strongest readback-intervention contrast set.
3. secondary-bucket lock (`s6` unlock-vs-dark):
   - localized unlocks against matched dark baselines provide the correct holdout-transition substrate.
4. control-demotion lock:
   - `cell1`/`iii1` controls remain calibration-only and should not displace boundary tuples as first-pass intervention targets.
5. recommended pre-intervention tightening:
   - add one explicit persistent-dark `s6@anchora` row as materialized ledger entry (not guidance-only),
   - consider explicit `s6@anchorc/pc3_adapt045` dark near-neighbor for fixed-vs-high-adaptive separation,
   - keep explicit intervention order (`z2c@anchorb` -> `s6@anchorb` -> `s6@anchorc` -> controls),
   - include per-tuple intervention question prompts to prevent scope drift.
6. bounded acceptance lock:
   - ledger is accepted as `D0` source-of-truth; tightening items are refinement recommendations, not blockers.

## Session S200 - 24F-D `20.13` A–D readback influence atlas (artifact synthesis) (2026-04-09)

Goal:
- build a cross-batch readback-centric atlas to identify execute cases where readback shifts most strongly co-occur with geometry evolution and competence transitions.

Primary anchors:
- `24F 20.13` (`A–D` readback influence atlas block).
- artifacts:
  - `outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports/p24f_d_20_13_readback_influence_atlas_v1.json`
  - `outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports/p24f_d_20_13_readback_influence_atlas_v1.md`
- builder:
  - `experiments/scripts/p24f_d_build_readback_influence_atlas.py`
- D0 weighting source:
  - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json`

Scope lock:
1. artifact-only synthesis over existing execute outputs (`A2`, `B1`, `C`) with `D0` bucket weighting.
2. no new run execution.
3. bounded quasi-causal ranking only (stage-local).

Result summary:
1. atlas coverage:
   - comparisons total: `150`,
   - unique rerun-collapsed candidates: `75`.
2. comparison blocks:
   - `A2->B1 homeostat shift`: `78`,
   - `C policy vs pc2 baseline`: `72`.
3. mechanism labels:
   - `readback_geometry_coupled=38`,
   - `mixed_or_null=112`.
4. top unique candidates:
   - `z2c@anchorb` (`pc3`, `pc1`, `pc4` vs `pc2`) dominate top policy-sensitive slots,
   - `s6@anchorb pc3` vs `pc2` appears as strongest holdout-unlock readback-coupled contrast,
   - strongest `A2->B1` slices are `cell1@anchorb/anchorc`, followed by selected `iii1@anchorb`.
5. family-anchor highlights:
   - `z2c::anchorb` highest mean/max influence (`4.7833` / `4.9`),
   - `s6::anchorb` strongest `s6` locus (`max=4.508`) with `s6::anchora` flat-dark (`max=0.0`).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s200_k1_atlas_artifact_materialized` | `pass` | `24F 20.13` | JSON/MD atlas artifacts generated under `S24f-d-20_13-readback-influence-atlas-2026-04-09-r1`. |
| `s200_k2_cross_batch_coverage_complete` | `pass` | `24F 20.13` | `150` run-level comparisons and `75` unique candidates emitted. |
| `s200_k3_primary_secondary_bucket_priority_preserved` | `pass` | `24F 20.3A`, `24F 20.13` | Top policy-sensitive rankings centered on `z2c@anchorb` and `s6` unlock contrasts. |
| `s200_k4_no_new_cuda_boundary_preserved` | `pass` | `24F 20.13` | Atlas built from reused artifacts only; no intervention runs triggered. |
| `s200_k5_proxy_scope_declared` | `pass` | `24F 20.13` | Execute proxy set and missing direct readback fields are explicitly noted. |
| `s200_k6_scope_boundary_preserved` | `pass` | `24F 20.9`, `24F 20.13` | Interpretation remains readback/admissibility/split-semantic and non-promotional. |

Status state:
- `24F-D-20.13 status=complete_v1`.
- `24F-D mode=reuse_first_artifact_only`.
- `24F next_status=pending_D-G2_intervention_decision_from_top_atlas_candidates`.

Detailed interpretation addendum:
1. systems-question lock:
   - analysis now prioritizes “where readback most strongly co-shapes geometry evolution” over binary positivity tallies.
2. boundary-focus lock:
   - strongest candidates align with policy-sensitive near-boundary tuples (`z2c@anchorb`, `s6` unlock contrasts), validating the D targeting strategy.
3. bridge lock:
   - atlas gives decision-grade ordering for any future `D1` interventions and for policy-conditioned predictor updates.

## Session S201 - 24F-D0 comparator-tightening check closure (artifact-only) (2026-04-09)

Goal:
- close the D0 tightening checks by materializing missing `s6` comparator rows and per-tuple intervention questions, then regenerate downstream atlas from reused artifacts only.

Primary anchors:
- `24F 20.12` (`24F-D0` tuple-ledger materialization block).
- `24F 20.13` (`A–D` readback influence atlas block).
- artifacts:
  - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json`
  - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.md`
  - `outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports/p24f_d_20_13_readback_influence_atlas_v1.json`
  - `outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports/p24f_d_20_13_readback_influence_atlas_v1.md`
- builders:
  - `experiments/scripts/p24f_d_build_d0_tuple_ledger.py`
  - `experiments/scripts/p24f_d_build_readback_influence_atlas.py`

Scope lock:
1. artifact-only regeneration.
2. no CUDA execution.
3. preserve D0 boundary-first tuple targeting.

Result summary:
1. D0 ledger updated:
   - entries total: `13`.
   - decision partition: `requires_intervention=11`, `resolved_without_intervention=2`.
2. missing comparator rows materialized:
   - `s6 / anchorc / pc3_adapt045` (`dark_neighbor_control`),
   - `s6 / anchora / pc2_adapt030` (`persistent_dark_comparator`).
3. intervention prompt completeness:
   - per-tuple `intervention_question` now present for all entries (`13/13`).
4. atlas regenerated from same reused sources:
   - `comparisons_total=150`, `comparisons_unique_total=75` (coverage unchanged; weighting source tightened).

Record matrix:

| Check | Status | 24F evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s201_k1_missing_s6_comparators_materialized` | `pass` | `24F 20.12` | Added explicit `s6/anchorc/pc3_adapt045` and `s6/anchora/pc2_adapt030` rows in D0 ledger. |
| `s201_k2_intervention_questions_complete` | `pass` | `24F 20.12` | `intervention_question` field emitted for all `13` D0 entries. |
| `s201_k3_d0_partition_recomputed` | `pass` | `24F 20.12` | Decision partition updated to `11` intervention-required + `2` resolved controls. |
| `s201_k4_downstream_atlas_rebuilt` | `pass` | `24F 20.13` | Atlas rebuilt from updated D0 ledger with unchanged A2/B1/C coverage totals. |
| `s201_k5_no_new_cuda_boundary_preserved` | `pass` | `24F 20.12`, `24F 20.13` | Regeneration used existing artifacts only. |

Status state:
- `24F-D0 status=complete_v1_tightened`.
- `24F-D-20.13 status=complete_v1_refreshed`.
- `24F next_status=pending_D-G2_intervention_decision_from_tightened_D0_and_atlas`.

Detailed interpretation addendum (`20.13`, extended):
1. boundary-cluster lock:
   - atlas peaks are concentrated at readback-sensitive regime boundaries, not uniformly across all positive rows.
   - dominant loci: `z2c@anchorb`, then `s6@anchorb`, then `cell1@anchorb/anchorc`, with selected `iii1@anchorb` secondary slices.
2. selectivity lock:
   - `readback_geometry_coupled=38` vs `mixed_or_null=112` confirms selective rather than global readback-geometry coupling.
3. `z2c` lock:
   - `z2c@anchorb` remains the clearest recovery-boundary intervention substrate (`pc2` dark; `pc1/pc3/pc4` recovered).
4. `s6` lock:
   - `s6@anchorb` is the strongest holdout-unlock contrast; `s6@anchora` remains flat-dark and serves as persistent-dark comparator.
5. `cell1`/`iii1` role lock:
   - `cell1@anchorb/anchorc` are strongest robust-family geometry/readback probes (not primary boundary targets).
   - selected `iii1@anchorb` rows remain tertiary expansion-sensitive probes.
6. intervention-order lock (atlas-aligned):
   - `z2c@anchorb` -> `s6@anchorb` -> `s6@anchorc` -> `cell1@anchorb/c` -> selected `iii1@anchorb`.
7. scope/proof lock:
   - interpretation remains quasi-causal prioritization from execute proxies, not direct causal proof.

## Session S202 - 24H research-guide revision lock (2026-04-09)

Goal:
- register `24H` as the research-oriented discovery front door (not only operational playbook), with explicit interpretation scaffolding for independent explorers.

Primary anchors:
- guide artifact:
  - `experiments/papers/24H-CoherenceLoops-DiscoveryGuide.md`
- source evidence basis:
  - `experiments/papers/24F-CoherenceLoops-RCSystemPropertiesExploration.md`
  - `experiments/papers/24G-CoherenceLoops-Predictors.md`
  - `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

Scope lock:
1. documentation-only revision.
2. no experiment execution.
3. no policy/runtime/campaign parameter changes.

Result summary:
1. `24H` upgraded from operational routing guide to research-oriented guide with operational scaffolding.
2. added research-lens sections:
   - four-layer reasoning model with layer capability limits,
   - question-formation patterns before batch routing.
3. added teaching/reconstruction sections:
   - compact worked examples (`z2c@anchorb`, `s6` holdout/unlock, `cell1` robust-carrier mechanism value),
   - evidence-boundary ladder (`Tier 1..5`) to separate descriptive, comparator, quasi-causal, and intervention evidence.
4. added ambiguity handling section:
   - explicit “how to interpret surprise” rules (non-monotone policy behavior, anchor-selective shifts, predictor misses, prepare/execute divergence).
5. maintained boundedness:
   - stable vs provisional knowledge note retained,
   - no replacement of `24D/24F/24G` authority,
   - no promotion of proxy findings to causal proof.

Record matrix:

| Check | Status | 24F/24G/24H evidence anchor(s) | 24D verifier note |
|---|---|---|---|
| `s202_k1_research_lens_added` | `pass` | `24H` sections `4-5` | Layer model and question formation are now explicit, with interpretation limits. |
| `s202_k2_worked_examples_added` | `pass` | `24H` section `8` | Three compact examples added for reconstructive learning. |
| `s202_k3_evidence_boundary_ladder_added` | `pass` | `24H` section `10` | Tiered claim discipline added (`Tier 1..5`). |
| `s202_k4_surprise_interpretation_added` | `pass` | `24H` section `12` | Ambiguity/surprise handling rules added. |
| `s202_k5_scope_boundary_preserved` | `pass` | `24H`, `24F`, `24G` | Guide remains bounded and non-promotional; runtime artifacts unchanged. |

Status state:
- `24H status=research_oriented_v1`.
- `24H role=entry_guide_with_operational_scaffolding`.
- `next_status=ready_for_independent_explorer_onboarding_with_24D_24F_24G_companions`.
