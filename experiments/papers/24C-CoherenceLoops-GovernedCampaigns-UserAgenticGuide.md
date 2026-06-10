# **Governed Campaigns Living Guide/Spec Hybrid (Paper-24C)**

Date: 2026-04-01  
Status: living hybrid (`spec-first`, `guide-backed`, `implementation-patched`)

Companion to:
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md`
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

---

## 0. How to Read This Document

[GUIDE] Quick tool orientation (existing built tool):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-readme-campaign-r1 \
  --out-root outputs/p24/S100-p24c-readme-campaign-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-readme-probe-r1 \
  --out-root outputs/p24/S100-p24c-readme-probe-2026-04-01-r1 \
  --mode probe \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --run-audit \
  --emit-log-payload \
  --allow-overwrite
```

This file is intentionally not polished end-user documentation.

It is a hybrid:
- `[SPEC]` behavior and governance constraints that must hold,
- `[GUIDE]` operator/agent workflows and practical usage patterns,
- `[LIVE]` implementation-facing placeholders that are patched as the orchestrator evolves.

Normative reading rule for `[SPEC]` sections:
- `must`: required behavior,
- `may`: allowed behavior,
- `must not`: forbidden behavior,
- `proof artifact`: what must be emitted to prove compliance,
- `failure`: what fail-closed behavior is required when constraints are not met.

Maintenance rule:
- if runtime behavior changes, update this file in the same session as code/policy changes and log the delta in `24D`.

Paper-25-era vocabulary inheritance (forward-facing operator rule):
- keep operational/empirical semantics as-is for campaign execution,
- apply stronger conceptual language only via:
  - `experiments/papers/24H-CoherenceLoops-DiscoveryGuide.md` Sections `11.1` and `11.2`,
  - `experiments/papers/25C-ConservedIdentity-ClaimLanguageReference.md`,
  - `experiments/papers/25D-ConservedIdentity-AuthorityOrderAndClaimPrecedence.md`,
  - `experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md`,
  - `experiments/papers/25G-ConservedIdentity-FixedSubstrateProjectionBoundary.md`.
- for historical usage across older papers, annotate via:
  - `experiments/papers/25F-ConservedIdentity-ProgramVocabularyAndHistoricalAnnotations.md`
  instead of retrofitting prior documents.
- if an operator/theory summary interprets basin-bottom concentration or local pile-up as identity/closure/spark/commitment evidence, attach the fixed-substrate projection caution from `25G`.

---

## 1. Document Purpose and Audience

[GUIDE] Operator/auditor invocation baseline:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-purpose-audit-r1 \
  --out-root outputs/p24/S100-p24c-purpose-audit-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --emit-log-payload \
  --allow-overwrite
```

### 1.1 [SPEC] Purpose

Paper-24C defines how to use P24 as a governed search framework, not as ad hoc runner execution.

It specifies:
- default interaction model,
- branch governance behavior,
- stage interpretation discipline,
- output/trace expectations for users and agents.

Required compliance:
- must be consistent with `24A` and `24B`,
- must remain valid under minor CLI changes,
- must not encode speculative implementation details as if already landed.

### 1.2 [GUIDE] Audience

- human operators running campaigns,
- collaborators reviewing campaign outputs,
- agents executing bounded branch search,
- reviewers validating methodological discipline.

Example operator invocation:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-audience-operator-r1 \
  --out-root outputs/p24/S100-p24c-audience-operator-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --emit-log-payload \
  --allow-overwrite
```

### 1.3 [SPEC] Non-goals

- not a replacement for P24/24A/24B contracts,
- not a theory paper,
- not an invitation to freeform undocumented experimentation.
- proof artifact:
  - campaign outputs and `24D` entries must cite contract-owned surfaces.
- failure:
  - any workflow requiring undocumented freeform behavior is non-compliant and must be treated as probe-only.

---

## 2. Default Interaction Model

[GUIDE] Default-vs-probe command pair:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-default-authoritative-r1 \
  --out-root outputs/p24/S100-p24c-default-authoritative-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-default-probe-r1 \
  --out-root outputs/p24/S100-p24c-default-probe-2026-04-01-r1 \
  --mode probe \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --run-audit \
  --emit-log-payload \
  --allow-overwrite
```

### 2.1 [SPEC] Authoritative default

Authoritative P24 interaction uses governed campaigns:
- choose prior band or explicit off-prior declaration,
- choose comparator package,
- choose canonical window/checkpoint profile,
- run stage surfaces in contract order,
- apply search-budget governance actions,
- emit reconstructable output + logs.

- must:
  - run through governed campaign orchestration for scientific evidence.
- may:
  - run direct stage probes for debugging only.
- must not:
  - treat non-campaign outputs as authoritative.
- proof artifact:
  - campaign summary + manifest + governance trace.
- failure:
  - if campaign prerequisites fail, emit blocked/preflight-failed pack.

### 2.2 [SPEC] Probe mode

Probe mode exists for local diagnostics only.

Probe outputs are:
- non-authoritative,
- non-promotional,
- non-comparable,
- not scientific evidence unless rerun under campaign mode.

- must:
  - carry explicit non-authoritative markers.
- may:
  - omit parts of authoritative output surfaces.
- must not:
  - be promoted into campaign claims without conversion rerun.
- proof artifact:
  - probe-mode flags and conversion-required marker.
- failure:
  - if probe output is used as evidence directly, claim is invalid.

Structural separation:
- probe artifacts must remain probe-namespaced and non-authoritative.
- campaign pack assembly must reject probe artifacts unless explicit conversion rerun/parity checks succeed.

### 2.3 [SPEC] Orchestrator boundary

The orchestrator:
- may validate preflight, route stages, and apply governance actions from contracts,
- may emit campaign-level artifacts,
- may not mutate stage-owned scientific fields after runner emission,
- may not create a second interpretation/verdict layer.

Decision/evidence split:
- decision authority may consume truth surfaces,
- but must not redefine stage-owned scientific evidence fields.

- proof artifact:
  - stage rows/verdict rows must remain contract-owned and lineage-stable.
- failure:
  - any orchestrator-side reinterpretation/mutation is contract breach and must fail review.

### 2.4 [GUIDE] Default entrypoint and migration

Default authoritative entrypoint:
- `experiments/scripts/run_p24_governed_campaign.py` in `--mode campaign`.

Diagnostic entrypoint:
- `experiments/scripts/run_p24_governed_campaign.py` in `--mode probe`.

Legacy/manual chain scripts:
- remain available for diagnostics only (`run_p24_campaign_from_p23.sh`, direct stage runners),
- must be treated as probe-only unless rerun under governed campaign mode.

### 2.5 [SPEC] Probe-to-campaign conversion

Probe outputs are never directly promotable.

Conversion requires:
- rerun in `--mode campaign`,
- explicit resume root + conversion code (`--resume-from-root`, `--campaign-conversion-code`),
- preflight parity checks on startup/policy/profile/lineage.

- proof artifact:
  - campaign rerun preflight pass + campaign-mode summary/manifest/verdict surfaces.
- failure:
  - direct probe promotion is non-compliant and invalid evidence use.

---

## 3. Core Mental Model

[GUIDE] Stage-local-truth usage example (do not overread beyond reached depth):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-stage-local-r1 \
  --out-root outputs/p24/S100-p24c-stage-local-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth CD \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

Read only reached-stage surfaces from:
- `p24_campaign_summary_v1.json`
- `reports/p24_24d_append_payload_v1.json` (`reached_stage_sequence`, `highest_reached_stage_id`)

### 3.1 [GUIDE] What P24 is searching for

Organized coherent-loop regimes in one conserved RC domain:
- growth,
- structuring/maturation,
- differentiation,
- bifurcation activation,
- redistribution,
- stronger persistence/autonomy candidates.

Example search sweep (full target depth, fail-closed if blocked upstream):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-search-sweep-r1 \
  --out-root outputs/p24/S100-p24c-search-sweep-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

### 3.2 [SPEC] Ontology reminder

- one conserved RC domain with coupled channels,
- no external reservoir,
- redistribution is internal reallocation, not outside exchange.

- must not:
  - narrate outcomes as outside exchange dynamics.
- proof artifact:
  - stage/verdict language in summaries remains RC-internal.

### 3.3 [SPEC] Stage-local truth ownership

- stage runners and contracts own stage truth,
- governance layer owns branch actions,
- visualization cannot override topology/verdict truth.

- must:
  - preserve stage-local claim ceilings.
- must not:
  - promote from visualization-only agreement.
- proof artifact:
  - reason-coded stage/verdict rows with authoritative source references.

---

## 4. Campaign Lifecycle

[GUIDE] Lifecycle-through-artifacts run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-lifecycle-r1 \
  --out-root outputs/p24/S100-p24c-lifecycle-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --emit-log-payload \
  --allow-overwrite
```

Lifecycle readback order:
- `p24_campaign_preflight_report_v1.json`
- `p24_campaign_stage_execution_plan_v1.json`
- `p24_campaign_summary_v1.json`
- `p24_manifest_v1.json`
- `reports/p24_campaign_output_completeness_report_v1.json`
- `reports/p24_24d_append_payload_v1.json`

### 4.1 [SPEC] Campaign flow

`initialize -> preflight -> stage routing -> governance action -> output pack -> audit -> log`

- must:
  - preserve this order unless fail-closed termination occurs.
- proof artifact:
  - preflight report, stage outputs, audit/report, and `24D` log linkage.

### 4.2 [SPEC] Completion field

Campaign summaries must carry:
- `campaign_completion_status` in
  - `completed`,
  - `blocked`,
  - `partial`,
  - `failed_preflight`.

Branch status is separate and must not be conflated with campaign completion.

Clarification:
- governance action describes the next methodological move for the branch,
- campaign completion describes the state of the current execution attempt.

- proof artifact:
  - campaign summary with both completion and branch-governance fields.
- failure:
  - missing/ambiguous completion state is non-compliant.

### 4.3 [SPEC] Target-depth partial semantics

If requested depth is `F` and progression blocks earlier, campaign is still execution-correct when it:
- emits blocked/partial reason-coded outcomes,
- preserves ceiling discipline,
- emits canonical output pack for reached scope.

- must not:
  - report unreached-stage claims.
- proof artifact:
  - partial status + reason codes + reached-stage artifacts only.

---

## 5. Search Governance Semantics

[GUIDE] Governance-action inspection example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-governance-r1 \
  --out-root outputs/p24/S100-p24c-governance-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --emit-log-payload \
  --allow-overwrite
```

Inspect:
- `p24_branch_governance_trace_rows_v1.jsonl` (`expansion_action`, `branch_status`)
- `p24_branch_summary_v1.json`
- `reports/p24_search_budget_governance_report_v1.json`
- `reports/p24_next_expansion_context_v1.json`

### 5.1 [SPEC] Governance action enum (canonical)

- `widen_local`
- `deepen_current_band`
- `rollback_prior_band`
- `freeze_band_for_deep_study`
- `close_branch_exhausted`

- must not:
  - use action synonyms in authoritative outputs.
- proof artifact:
  - action value appears in canonical enum form in governance trace rows.

### 5.2 [SPEC] Branch status enum (canonical)

- `active`
- `rollback_pending`
- `band_frozen_for_deepening`
- `branch_exhausted`

- must not:
  - conflate status values with completion values.
- proof artifact:
  - branch status appears in governance trace/summary fields.

### 5.3 [SPEC] Status meaning

- `blocked`: preflight or advancement constraints prevent progression.
- `band_frozen_for_deepening`: promising branch paused for local confirmation.
- `branch_exhausted`: branch closed by budget/stop logic; no justified widening remains.

- failure:
  - ambiguous or missing status semantics invalidate governance interpretation.

Illegal-state rule:
- forbidden status/action combinations must fail closed with explicit reason codes and must never be silently normalized.

### 5.4 [GUIDE] Action selection intuition

- widen when comparator-backed improvement is plausible and budget allows,
- deepen when evidence is promising but insufficiently stable,
- rollback when repeated uninformative/downgrade behavior crosses stop thresholds,
- freeze when candidate quality is promising and should be confirmed before widening,
- close when branch is exhausted under contract stop rules.

Action-selection example run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-governance-actions-r1 \
  --out-root outputs/p24/S100-p24c-governance-actions-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --emit-log-payload \
  --allow-overwrite
```

### 5.5 [GUIDE] Campaign branch families

Treat related branches as a family with explicit lineage:
- parent branch:
  - baseline governed branch for a hypothesis.
- widened child branch:
  - controlled neighborhood expansion from parent branch.
- rollback branch:
  - return-to-prior-band branch when stop triggers require rollback.
- frozen confirmation branch:
  - paused branch used for local confirmation before further widening.

Parent and widened-child example pair:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-branch-parent-r1 \
  --out-root outputs/p24/S100-p24c-branch-parent-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite

./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-branch-child-r2 \
  --out-root outputs/p24/S100-p24c-branch-child-2026-04-01-r2 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --expansion-step-index 1 \
  --prior-band-exit-reason-code local_neighbor_widen \
  --off-prior-declaration-code controlled_local_expansion \
  --allow-overwrite
```

---

## 6. Input Surfaces and Preconditions

[GUIDE] Input override/preflight legality examples:

Minimal default-input run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-inputs-default-r1 \
  --out-root outputs/p24/S100-p24c-inputs-default-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --allow-overwrite
```

Explicit contract/startup override run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-inputs-override-r1 \
  --out-root outputs/p24/S100-p24c-inputs-override-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s202_cell1_execute_r1 \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --allow-overwrite
```

Off-prior declaration pattern:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-off-prior-r1 \
  --out-root outputs/p24/S100-p24c-off-prior-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --off-prior-declaration-code outside_registered_band_for_stress \
  --expansion-step-index 1 \
  --prior-band-exit-reason-code outside_band_stress \
  --allow-overwrite
```

### 6.1 [SPEC] Required campaign inputs

- startup packet,
- policy bundle + ids,
- prior registry + selected band/off-prior declaration,
- search-budget contract,
- comparator package/contract,
- canonical window/checkpoint profile,
- stage-specific upstream artifacts required by requested depth.

- must:
  - provide all required inputs for requested depth.
- may:
  - stop at lower depth with explicit partial/blocked status.
- must not:
  - silently infer missing inputs.
- proof artifact:
  - preflight report + startup snapshot with resolved input paths/ids.
- failure:
  - fail closed with reason-coded preflight output.

Preflight scientific blindness:
- preflight may reject malformed/inconsistent work only,
- and must not reject/rank work by scientific promisingness.

### 6.2 [SPEC] No-silent-defaults rule

Campaign mode may resolve defaults only from pinned canonical repository locations.  
No implicit local discovery fallback is allowed.

- proof artifact:
  - preflight report records canonical default resolutions.
- failure:
  - implicit discovery in campaign mode is non-compliant.

### 6.3 [SPEC] Resume legality

`resume-from-root` is legal only with parity checks:
- startup lineage,
- policy bundle hash,
- profile parity,
- branch lineage consistency,
- probe-root conversion constraints where applicable.

- proof artifact:
  - resume preflight parity checks and reason codes.
- failure:
  - parity mismatch blocks resume.

### 6.4 [SPEC] Minimum branch proposal contents

A governed branch proposal should include:
- axis being changed (`I`, `II`, or `III`),
- baseline/reference branch or root family for comparison,
- selected prior band or explicit off-prior declaration,
- comparator package id,
- target stage depth,
- canonical window/checkpoint profile id,
- expected next governance action if successful,
- useful-negative-result definition (what blocked/downgrade outcome still teaches).
- branch intent class:
  - `natural_evidence_search`,
  - `synthetic_contract_coverage`,
  - `framework_boundary_investigation`.

- must:
  - declare intent class before execution.
- must not:
  - mix synthetic and natural intent without explicit labeling.
- proof artifact:
  - campaign metadata + summary include branch intent class.
- failure:
  - missing intent class blocks authoritative interpretation.

---

## 7. Stage and Axis Usage Playbooks

[GUIDE] Stage-depth execution examples (same tool, different depth):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-depth-ab-r1 --out-root outputs/p24/S100-p24c-depth-ab-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-depth-cd-r1 --out-root outputs/p24/S100-p24c-depth-cd-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-depth-e-r1 --out-root outputs/p24/S100-p24c-depth-e-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-depth-f-r1 --out-root outputs/p24/S100-p24c-depth-f-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite
```

## 7.1 [GUIDE] Stage playbook (A-F)

Pre-implementation guide stance:
- keep stage guidance minimal and ceiling-aware,
- rely on `[SPEC]` constraints and stage contracts for authoritative behavior,
- expand this section after orchestrator implementation with real traces.

Minimal reminders:
- A/B: parent quality only.
- C/D: differentiation/activation only.
- E: redistribution interpretation only.
- F: strong persistence/autonomy candidate gate only.

Stage-depth progression example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-stage-ab-r1 --out-root outputs/p24/S100-p24c-stage-ab-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-stage-cd-r1 --out-root outputs/p24/S100-p24c-stage-cd-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-stage-e-r1 --out-root outputs/p24/S100-p24c-stage-e-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-stage-f-r1 --out-root outputs/p24/S100-p24c-stage-f-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite
```

## 7.2 [GUIDE] Axis-I playbook (core parameters)

- start in prior bands,
- keep changes small,
- use comparator-backed interpretation.

Axis-I example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis1-r1 --out-root outputs/p24/S100-p24c-axis1-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s202_cell1_execute_r1 --allow-overwrite
```

## 7.3 [GUIDE] Axis-II playbook (activation/split feedback)

- only after viable parent regime exists,
- preserve C/D evidence integrity.

Axis-II example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis2-r1 --out-root outputs/p24/S100-p24c-axis2-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --allow-overwrite
```

## 7.4 [GUIDE] Axis-III playbook (substrate/landscape)

- one landscape family shift per branch,
- explicit baseline comparison.

Axis-III example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis3-r1 --out-root outputs/p24/S100-p24c-axis3-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_prepare --off-prior-declaration-code landscape_family_shift --expansion-step-index 1 --prior-band-exit-reason-code landscape_shift_controlled --allow-overwrite
```

## 7.5 [GUIDE] Starter Exploration Surfaces (Where to Begin)

Use this when you want a concrete entry point by exploration surface.

Surface A: basic field / growth-maturation behavior (A/B)
- run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-ab-r1 --out-root outputs/p24/S100-p24c-surface-ab-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

- inspect:

```bash
jq -s '.[] | {stage_id,stage_status,window_id,triggered_reason_codes}' outputs/p24/S100-p24c-surface-ab-2026-04-01-r1/stage_ab/p24_stage_rows_v1.jsonl
```

Surface B: topological evolution / differentiation-activation behavior (C/D)
- run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-cd-r1 --out-root outputs/p24/S100-p24c-surface-cd-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --allow-overwrite
```

- inspect:

```bash
jq -s '.[] | {stage_id,stage_status,window_id,triggered_reason_codes}' outputs/p24/S100-p24c-surface-cd-2026-04-01-r1/stage_cd/p24_stage_rows_v1.jsonl
```

Surface C: redistribution outcomes (E)
- run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-e-r1 --out-root outputs/p24/S100-p24c-surface-e-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_execute_r1 --allow-overwrite
```

- inspect:

```bash
jq -s '.[] | {redistribution_class,insufficient_evidence_flag,reason_codes,derivation_rule_ids}' outputs/p24/S100-p24c-surface-e-2026-04-01-r1/stage_e/p24_redistribution_decision_rows_v1.jsonl
```

Surface D: persistence/autonomy gate behavior (F)
- run:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-f-r1 --out-root outputs/p24/S100-p24c-surface-f-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite
```

- inspect:

```bash
jq -s '.[] | {stage_id,stage_status,triggered_reason_codes}' outputs/p24/S100-p24c-surface-f-2026-04-01-r1/stage_f/p24_stage_rows_v1.jsonl
```

Surface E: ablation effect tracking (first stage where effect appears)
- run baseline and ablation branch as sibling governed campaigns:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-ablation-base-r1 --out-root outputs/p24/S100-p24c-surface-ablation-base-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-ablation-variant-r1 --out-root outputs/p24/S100-p24c-surface-ablation-variant-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --off-prior-declaration-code ablation_parameter_test --expansion-step-index 1 --prior-band-exit-reason-code ablation_step_1 --allow-overwrite
```

- compare:

```bash
jq '{highest_reached_stage_id,completion_reason_code,ladder_class}' outputs/p24/S100-p24c-surface-ablation-base-2026-04-01-r1/p24_campaign_summary_v1.json
jq '{highest_reached_stage_id,completion_reason_code,ladder_class}' outputs/p24/S100-p24c-surface-ablation-variant-2026-04-01-r1/p24_campaign_summary_v1.json
```

Surface F: search governance and branch decisions
- run with payload emission:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-surface-governance-r1 --out-root outputs/p24/S100-p24c-surface-governance-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --emit-log-payload --allow-overwrite
```

- inspect:

```bash
jq '{reached_stage_sequence,highest_reached_stage_id,governance_timeline}' outputs/p24/S100-p24c-surface-governance-2026-04-01-r1/reports/p24_24d_append_payload_v1.json
jq '{expansion_action,branch_status,stop_reason_codes}' outputs/p24/S100-p24c-surface-governance-2026-04-01-r1/p24_branch_summary_v1.json
```

Starter selection rule:
- if you care about raw growth/shape stability, start at Surface A,
- if you care about topology claims, start at Surface B,
- if you care about daughter redistribution claims, start at Surface C,
- if you care about persistence/autonomy gating, start at Surface D,
- if you care about intervention value, start at Surface E,
- if you care about search policy behavior itself, start at Surface F.

---

## 8. Work-Type Playbooks

[GUIDE] Work-type command patterns (orchestrator only):

Baseline search:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-work-baseline-r1 --out-root outputs/p24/S100-p24c-work-baseline-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

Ablation-style comparison (row/regime change):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-work-ablation-r1 --out-root outputs/p24/S100-p24c-work-ablation-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --allow-overwrite
```

Conformance/hardening harness entry:

```bash
./venv/bin/python experiments/scripts/p24_governed_campaign_conformance_runner.py \
  --out-root outputs/p24/S100-p24c-conformance-2026-04-01-r1
```

### 8.1 [GUIDE] Baseline search

- authoritative campaign mode,
- compact prior-band matrices.

Baseline search example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-baseline-r2 --out-root outputs/p24/S100-p24c-baseline-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

### 8.2 [GUIDE] Ablation search

- explicit parameter or envelope deltas,
- prior-provenance retention.

Ablation example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-ablation-r2 --out-root outputs/p24/S100-p24c-ablation-2026-04-01-r2 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --allow-overwrite
```

### 8.3 [GUIDE] New landscape families

- declare substrate family change explicitly,
- preserve ontology and comparator discipline,
- treat new cell-like behavior as landscape-family introduction first.

New landscape-family branch example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-new-landscape-r1 --out-root outputs/p24/S100-p24c-new-landscape-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_prepare --off-prior-declaration-code new_landscape_family_trial --expansion-step-index 1 --prior-band-exit-reason-code landscape_family_exploration --allow-overwrite
```

### 8.4 [GUIDE] Hardening/conformance runs

- synthetic fixtures are allowed for contract branch coverage,
- must remain labeled synthetic in summaries/reports.

Conformance harness example:

```bash
./venv/bin/python experiments/scripts/p24_governed_campaign_conformance_runner.py \
  --out-root outputs/p24/S100-p24c-hardening-2026-04-01-r1
```

### 8.5 [GUIDE] False-negative investigation

- inspect stage of failure,
- inspect reason codes + near-miss surfaces,
- decide whether to deepen, rollback, widen, or freeze.

False-negative review example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-false-negative-r1 --out-root outputs/p24/S100-p24c-false-negative-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_prepare --emit-log-payload --allow-overwrite
jq '{campaign_completion_status,completion_reason_code,governance_timeline,ladder_class}' outputs/p24/S100-p24c-false-negative-2026-04-01-r1/p24_campaign_summary_v1.json
```

### 8.6 [GUIDE] Direct Recipes: New Cell, Complex Landscape, New Ablation

Use all three as governed branch proposals through the same orchestrator path.

Direct execution pattern:

1. Define one branch change only:
- new landscape family, or
- one complexity increment, or
- one ablation variable.

2. Keep comparator/profile/prior context pinned unless expansion rules require change:
- same comparator package,
- same canonical profile,
- prior-band first when possible.

3. Run campaign mode with explicit branch/governance metadata:
- `--mode campaign`,
- `--target-stage-depth ...`,
- `--off-prior-declaration-code ...` when needed,
- `--expansion-step-index ...`,
- `--prior-band-exit-reason-code ...`.

4. Read stage-local effect first:
- first stage where effect appears,
- reason-code surface,
- governance action selected.

5. Choose next branch action from governance artifacts only:
- `widen_local`,
- `deepen_current_band`,
- `rollback_prior_band`,
- `freeze_band_for_deep_study`,
- `close_branch_exhausted`.

Recipe A: new unseen cell type (landscape-family branch, still landscape language)

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-new-cell-family-r1 \
  --out-root outputs/p24/S100-p24c-new-cell-family-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_prepare \
  --off-prior-declaration-code new_landscape_family_trial \
  --expansion-step-index 1 \
  --prior-band-exit-reason-code landscape_family_exploration \
  --allow-overwrite
```

Recipe B: more complex landscape (bounded expansion step)

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-complex-landscape-step1-r1 \
  --out-root outputs/p24/S100-p24c-complex-landscape-step1-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth CD \
  --row-id s213_cell1_execute_r1 \
  --off-prior-declaration-code controlled_complexity_increment \
  --expansion-step-index 1 \
  --prior-band-exit-reason-code complexity_step_1 \
  --allow-overwrite
```

Recipe C: new ablation (startup-packet variant branch)

```bash
cp experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json \
   experiments/configs/p24_stage_ab_startup_packet_s213_ablation_candidate_v1.json

./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-ablation-candidate-r1 \
  --out-root outputs/p24/S100-p24c-ablation-candidate-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth E \
  --row-id s213_cell1_execute_r1 \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s213_ablation_candidate_v1.json \
  --off-prior-declaration-code ablation_parameter_test \
  --expansion-step-index 1 \
  --prior-band-exit-reason-code ablation_step_1 \
  --allow-overwrite
```

Readout commands (use for all three recipes):

```bash
jq '{campaign_completion_status,completion_reason_code,highest_reached_stage_id,ladder_class}' outputs/p24/<ROOT>/p24_campaign_summary_v1.json
jq '{reached_stage_sequence,highest_reached_stage_id,governance_timeline}' outputs/p24/<ROOT>/reports/p24_24d_append_payload_v1.json
```

Interpretation guard:
- keep new-family/new-cell language stage-local until campaign evidence supports stronger claims,
- do not bypass campaign/probe separation or promotion ceilings.

### 8.7 [GUIDE] Discovery Program (24E-Aligned, Wave-Based)

Use this when the objective is discovery efficiency, not only campaign validity.

Wave priority:
1. Wave 1 (`AB`): parent-formation atlas.
2. Wave 2 (`CD`): differentiated-parent atlas from Wave-1 winners.
3. Wave 3 (`CD`, narrow `E` as needed): controlled activation families.
4. Wave 4 (`E`): redistribution/successor-organization atlas.
5. Wave 5 (`F`): sparse persistence/autonomy follow-up on best Wave-4 frozen families.

Rule:
- do not optimize for `F` first,
- treat `E` as the first main organism-like frontier,
- keep `D` as reorganization-capacity evidence, not daughter/autonomy proof.

Direct wave commands (minimal starter set):

```bash
# Wave 1: AB parent atlas pair (adapt3 + adapt50)
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-wave1-ab-adapt3-r1 --out-root outputs/p24/S100-p24c-wave1-ab-adapt3-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s202_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-wave1-ab-adapt50-r1 --out-root outputs/p24/S100-p24c-wave1-ab-adapt50-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite

# Wave 2: CD follow-up on a Wave-1 winner family
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-wave2-cd-r1 --out-root outputs/p24/S100-p24c-wave2-cd-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --allow-overwrite

# Wave 3: narrow activation family around Wave-2 winner
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-wave3-activation-r1 --out-root outputs/p24/S100-p24c-wave3-activation-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_prepare --off-prior-declaration-code localized_axis2_activation_probe --expansion-step-index 1 --prior-band-exit-reason-code axis2_local_activation_step1 --allow-overwrite

# Wave 4: E-depth redistribution atlas branch
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-wave4-redistribution-r1 --out-root outputs/p24/S100-p24c-wave4-redistribution-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_execute_r1 --allow-overwrite

# Wave 5: F-depth follow-up only on strongest frozen Wave-4 families
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-wave5-persistence-r1 --out-root outputs/p24/S100-p24c-wave5-persistence-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite
```

### 8.8 [GUIDE] Organism-Like Framing (Guide-Only, Non-Authoritative)

Use this as search orientation only; never as a replacement for stage/verdict outputs.

- `O0`:
  - non-organized field behavior.
- `O1`:
  - stable bounded parent (`AB` reliability).
- `O2`:
  - internally differentiated parent (`C` strength while parent quality holds).
- `O3`:
  - regulated reorganization candidate (controlled `D`-adjacent behavior without immediate disruption dominance).
- `O4`:
  - successor-preserving redistribution regime (`E` redistribution-success or daughter-supported redistribution).
- `O5`:
  - strong organism-like candidate for narrow `F` follow-up.

Interpretation guard:
- O-ladder labels are guide language only,
- campaign/stage/verdict contracts remain authoritative.

### 8.9 [GUIDE] Discovery Branch-Family Templates

Parent-family template (Wave 1):
- baseline branch + one/two local siblings,
- freeze if parent quality is strong,
- rollback if widening degrades parent quality.

Differentiated-family template (Wave 2):
- start from one Wave-1 winner,
- vary one factor at a time,
- prioritize stable `C` emergence before deeper `E/F` interpretation.

Activation-family template (Wave 3):
- localized Axis-II neighborhood only,
- heavy comparator discipline,
- freeze on controlled activation, rollback on disruption-heavy activation.

Redistribution-family template (Wave 4):
- sibling campaigns around one family,
- compare redistribution classes across branches,
- retain negatives and near-misses explicitly.

Freeze-confirm template (Waves 4-5):
- rerun-heavy local deepening,
- narrow neighborhood,
- no broad widening unless governance artifacts explicitly justify it.

### 8.10 [GUIDE] Discovery False-Negative Triage (24E Overlay)

If `A/B` is weak:
- likely weak parenthood/substrate fit,
- prioritize Axis I/III changes before deeper Axis II work.

If `A/B` is strong but `C` is weak:
- deepen parent-structure variants (Axis I/III) before strong Axis II probing.

If `C` is strong but `D` is weak:
- run limited localized Axis II exploration, comparator-backed and bounded.

If `D` is present but `E` is weak:
- treat as poor support-preserving reorganization,
- return to substrate/support design and family-structure tuning.

If `E` is strong but `F` is weak:
- treat as meaningful current-scope discovery,
- freeze/deepen locally; do not broaden aggressively.

### 8.11 [GUIDE] First Organism-Like Signal Guidance

When comparing branches, record the first stage where organism-like plausibility appears under stage-honest interpretation:

- common progression:
  - `AB` (parent quality) -> `CD` (differentiation/reorganization capacity) -> `E` (first main organism frontier) -> narrow `F` follow-up.
- anti-overreach rule:
  - do not treat raw `D` as strong organism-like signal by itself,
  - do not treat failed/weak `F` as negating strong `E`-level discovery value.

Suggested readback fields:

```bash
jq '{highest_reached_stage_id,ladder_class,completion_reason_code}' outputs/p24/<ROOT>/p24_campaign_summary_v1.json
jq '{reached_stage_sequence,governance_timeline,stage_reason_code_excerpt,verdict_reason_code_excerpt}' outputs/p24/<ROOT>/reports/p24_24d_append_payload_v1.json
```

---

## 9. Output Surfaces and Reading Discipline

[GUIDE] Post-run reading example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-readback-r1 \
  --out-root outputs/p24/S100-p24c-readback-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --emit-log-payload \
  --allow-overwrite
```

Then inspect:

```bash
jq '{campaign_completion_status,authoritativeness,checks}' outputs/p24/S100-p24c-readback-2026-04-01-r1/p24_campaign_summary_v1.json
jq '{canonical_output_pack_complete,required_count,present_count,hashed_count,missing_reason_codes}' outputs/p24/S100-p24c-readback-2026-04-01-r1/reports/p24_campaign_output_completeness_report_v1.json
jq '{preflight_status,campaign_completion_status,completion_reason_code,reached_stage_sequence,highest_reached_stage_id,governance_timeline}' outputs/p24/S100-p24c-readback-2026-04-01-r1/reports/p24_24d_append_payload_v1.json
```

### 9.1 [SPEC] Canonical campaign pack

- stage rows,
- verdict rows (campaign mode),
- campaign summary,
- manifest,
- hashes,
- startup snapshot,
- visualization summary (non-override),
- rejected regimes,
- governance traces and branch summary,
- decision artifacts required by reached stages.

- must:
  - emit canonical pack for reached scope.
- must not:
  - mark campaign successful with incomplete required pack.
- proof artifact:
  - manifest + file hashes + schema/audit reports.

### 9.2 [SPEC] Blocked-state minimal pack

Blocked campaigns must still emit:
- startup snapshot,
- preflight report,
- campaign summary,
- manifest,
- file hashes for emitted artifacts.

- failure:
  - blocked/preflight-failed runs without minimal pack are non-compliant.

### 9.3 [GUIDE] Traceability path

`startup -> preflight -> stage rows -> decision rows -> verdict -> summary -> manifest -> 24D`

Traceability extraction example:

```bash
jq '{startup_packet_path,preflight_report_path,summary_path,manifest_path}' outputs/p24/S100-p24c-readback-2026-04-01-r1/p24_manifest_v1.json
jq '{reached_stage_sequence,highest_reached_stage_id,governance_timeline,reason_code_excerpt}' outputs/p24/S100-p24c-readback-2026-04-01-r1/reports/p24_24d_append_payload_v1.json
```

---

## 10. Interpretation Discipline

[GUIDE] Campaign/probe interpretation pair:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-interpret-campaign-r1 --out-root outputs/p24/S100-p24c-interpret-campaign-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-interpret-probe-r1 --out-root outputs/p24/S100-p24c-interpret-probe-2026-04-01-r1 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

Interpretation guard:
- only campaign root may carry authoritative stage/verdict interpretation,
- probe root must remain `non_authoritative_probe` and `campaign_conversion_required=true`.

### 10.1 [SPEC] Ceiling discipline

- do not narrate beyond reached stages,
- do not infer E/F conclusions from C/D evidence,
- do not infer topology truth from visualization-only evidence.

- proof artifact:
  - reason-coded verdict/state surfaces constrained by reached stage.

### 10.2 [SPEC] Natural vs synthetic honesty

Campaign summaries/reports must preserve natural/synthetic labeling.  
Synthetic contract-coverage evidence must not be silently merged into natural-search evidence.

- failure:
  - unlabeled merge invalidates interpretation claims.

### 10.3 [GUIDE] Negative evidence value

Blocked/downgrade/insufficient results are methodological evidence and guide next governance action.

Negative-evidence run example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-negative-evidence-r1 --out-root outputs/p24/S100-p24c-negative-evidence-2026-04-01-r1 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --emit-log-payload --allow-overwrite
```

---

## 11. Agent Operating Rules

[GUIDE] Agent execution template (single branch):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id <agent_branch_id> \
  --out-root outputs/p24/<agent_branch_root> \
  --mode campaign \
  --target-stage-depth <AB|CD|E|F> \
  --row-id <row_id> \
  --emit-log-payload \
  --allow-overwrite
```

Agent readback minimum:
- `p24_campaign_summary_v1.json`
- `p24_manifest_v1.json`
- `reports/p24_24d_append_payload_v1.json`

### 11.1 [SPEC] Agents may

- propose bounded branches within contracts,
- run governed campaigns,
- return artifact-backed stage-local summaries,
- surface near-miss and false-negative candidates.

- proof artifact:
  - agent outputs cite artifact paths and stage-local reason codes.

### 11.2 [SPEC] Agents may not

- invent evaluation rules,
- bypass stop-force conditions,
- suppress rejected/negative outputs,
- promote outcomes beyond emitted verdict surfaces.

- failure:
  - violation requires campaign review and output de-authorization.

### 11.3 [GUIDE] Recommended agent loop

`propose branch -> run governed campaign -> read outputs -> propose next governance action`

Agent summary style must be:
- evidence-first,
- stage-local,
- explicit about natural vs synthetic evidence.

Agent loop command example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-agent-loop-r1 --out-root outputs/p24/S100-p24c-agent-loop-2026-04-01-r1 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --emit-log-payload --allow-overwrite
```

---

## 12. Behavioral Scenarios (BDD-style)

[GUIDE] Executable scenario snippets:

Invalid prior band (fail-closed):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-bdd-invalid-prior-r1 \
  --out-root outputs/p24/S100-p24c-bdd-invalid-prior-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --startup-packet-path outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/fixtures/startup_invalid_prior_band_v1.json \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

Missing comparator minimum set (fail-closed):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-bdd-missing-comparator-r1 \
  --out-root outputs/p24/S100-p24c-bdd-missing-comparator-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --control-comparator-contract-path /tmp/does_not_exist_p24c_bdd_comparator.json \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

Probe conversion guardrail:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-bdd-probe-r1 --out-root outputs/p24/S100-p24c-bdd-probe-2026-04-01-r1 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-bdd-probe-convert-r2 --out-root outputs/p24/S100-p24c-bdd-probe-convert-2026-04-01-r2 --mode campaign --resume-from-root outputs/p24/S100-p24c-bdd-probe-2026-04-01-r1 --campaign-conversion-code probe_to_campaign_rerun --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

### 12.1 [SPEC] Invalid prior band

Given selected prior band is not in registry,  
When campaign preflight runs,  
Then campaign is blocked fail-closed with reason codes and blocked-state minimal pack.

### 12.2 [SPEC] Missing comparator minimum set

Given comparator package does not satisfy minimum set,  
When stage requiring comparator gate is evaluated,  
Then promotion is blocked and reason code is emitted.

### 12.3 [SPEC] Stop trigger with widening request

Given stop triggers fire and widening stop-force applies,  
When governance action is selected,  
Then action must be in stop-force allowed set and cannot continue widening.

### 12.4 [SPEC] Probe result conversion

Given probe output appears promising,  
When operator attempts scientific interpretation,  
Then conversion must rerun under campaign mode with parity checks before evidence is authoritative.

### 12.5 [SPEC] Candidate false-negative review

Given a campaign is downgraded or blocked while near-miss/comparator evidence remains strong,  
When operator reviews rejected-regime outputs and stage reason-code surfaces,  
Then next action must be one of deepen, freeze, rollback, or framework-boundary review, and the candidate must not be silently promoted.

### 12.6 [SPEC] New landscape family introduction

Given a new landscape family is proposed,  
When it is launched under campaign mode,  
Then substrate-family identity must be declared explicitly, comparator alignment to baseline landscapes must be retained, and interpretation must remain stage-local until evidence supports stronger claims.

### 12.7 [SPEC] Core-parameter ablation search

Given a core-parameter ablation branch is proposed,  
When it runs under campaign mode,  
Then baseline comparator alignment must be preserved and campaign reporting must identify the first stage where a material effect appears.

### 12.8 [SPEC] Off-prior exploration branch

Given a branch starts outside registered prior bands,  
When it is launched under campaign mode,  
Then explicit off-prior declaration and governance trace emission are required before stage claims are considered interpretable.

---

## 13. Layer-B: Implementation Realization (Patch as Code Lands)

This section is intentionally patch-oriented.

## 13.1 [LIVE] CLI realization

24B-2 realization status:
- orchestrator top-level CLI skeleton is implemented:
  - `experiments/scripts/run_p24_governed_campaign.py`
- supported modes:
  - `--mode campaign`,
  - `--mode probe`.
- supported skeleton scope:
  - startup snapshot emission,
  - reason-coded preflight report emission,
  - stage-execution-plan emission before runner routing.

Executed commands (`S057`):
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b2-skeleton-campaign-s057-r1 --out-root outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1 --mode campaign --target-stage-depth AB`
- `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b2-skeleton-probe-s057-r2 --out-root outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2 --mode probe --target-stage-depth AB`
- `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py`

Observed run status (`S057 r1/r2`):
- `preflight_status=pass`
- `campaign_completion_status=partial`

Current rule (historical, `S057..S063`):
- pre-routing skeleton behavior was the only active orchestrator path before `24B-4` routing landed.

24B-2 boundary-hardening realization (`S059`):
- preflight now emits explicit scope/authority fields:
  - `authoritativeness`,
  - `campaign_conversion_required`,
  - `completion_reason_code`,
  - `stage_routing_executed`,
  - `skeleton_scope_only`.
- stage plan now emits explicit descriptive/provisional markers:
  - `plan_kind=descriptive_pre_routing_skeleton`,
  - `eligibility_semantics=provisional_non_interpretive`.
- plan digest generation is deterministic across same-input rerun/overwrite (timestamp excluded from digest basis).

24B-3 strict-preflight realization (`S060`):
- preflight now enforces:
  - startup tier/root/summary-hash parity,
  - prior-band and off-prior declaration constraints,
  - search-budget expansion legality,
  - comparator package satisfiability,
  - horizon/window/checkpoint compatibility,
  - resume legality including probe->campaign conversion code requirement.
- new CLI inputs active:
  - `--campaign-contract-path`,
  - `--off-prior-declaration-code`,
  - `--expansion-step-index`,
  - `--prior-band-exit-reason-code`.

24B-3 tightening realization (`S061`):
- off-prior signaling is now explicit and reason-coded:
  - `selected_prior_band_exists_or_off_prior_declared`,
  - `OFF_PRIOR_DECLARATION_REQUIRED`.
- resume legality now checks startup scope parity and resume preflight status:
  - `resume_startup_packet_scope_parity`,
  - `RESUME_STARTUP_PACKET_SCOPE_MISMATCH`,
  - `resume_preflight_status_pass`,
  - `RESUME_PREFLIGHT_STATUS_NOT_PASS`.
- stage plan note now tracks `24B-3` scope text (no scientific inference in pre-routing plan).

24B-3 leftovers closure realization (`S062`):
- additional negative preflight checks were executed for:
  - `POLICY_BUNDLE_HASH_MISMATCH`,
  - `SELECTED_COMPARATOR_PACKAGE_PATH_MISSING`,
  - `WINDOW_CHECKPOINT_PROFILE_MISMATCH`.
- no-silent-defaults adversarial check was executed:
  - canonical default startup path intentionally hidden,
  - local fallback copy present under `/tmp`,
  - campaign-mode preflight still failed on canonical missing path (`MISSING_STARTUP_PACKET_PATH`), with no implicit fallback discovery.

24B-4 stage-routing realization (`S064`):
- orchestrator now executes routed stage blocks by target depth:
  - `A/B -> C/D -> E -> F` with eligibility gates and upstream-surface checks.
- `C/D` and `E` routing eligibility is surface-driven (upstream stage rows + required artifacts), not pass-status short-circuit.
- `F` eligibility is enforced from `E` redistribution decision rows only:
  - requires decision row presence,
  - `redistribution_class in {redistribution_success, daughter_supported_redistribution}`,
  - `insufficient_evidence_flag=false`.
- stage-depth ceiling checks are enforced:
  - `AB<=L2`, `CD<=L4`, `E<=L6`, `F<=L7`.
- completion semantics now differentiate:
  - `ROUTED_TO_TARGET_DEPTH`,
  - `ROUTED_PARTIAL` (execution-correct, target depth not reached),
  - `ROUTED_BLOCKED` (hard fail-closed block, e.g., missing upstream surfaces).

Executed commands (`S064`):
- routed depth-`F` campaign:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b4-routing-f-adapt50-execute-s064-r1 --out-root outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`
- fail-closed missing-upstream campaign:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b4-routing-missing-upstream-s064-r2 --out-root outputs/p24/S064-p24b4-stage-routing-2026-04-01-r2 --mode campaign --target-stage-depth CD --row-id s213_cell1_prepare --primitive-rows-path /tmp/does_not_exist_p24b4_primitive_rows.jsonl --allow-overwrite`
- compile check:
  - `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py experiments/scripts/p24_stage_ab_growth_maturation_runner.py experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py experiments/scripts/p24_stage_e_redistribution_runner.py experiments/scripts/p24_stage_f_persistence_autonomy_runner.py`

Observed run status (`S064`):
- `r1`:
  - `preflight_status=pass`,
  - `campaign_completion_status=partial`,
  - `completion_reason_code=ROUTED_PARTIAL`,
  - `stage_routing_executed=true`,
  - `skeleton_scope_only=false`,
  - routed execution reached `stage_e`; `stage_f` was gate-blocked by decision-row semantics (`E_TO_F_HANDOFF_*` reasons).
- `r2`:
  - `preflight_status=pass`,
  - `campaign_completion_status=blocked`,
  - `completion_reason_code=ROUTED_BLOCKED`,
  - fail-closed reason surface includes `MISSING_UPSTREAM_AB_PRIMITIVE_ROWS`.

24B-4 post-implementation routing audit/tightening (`S065`):
- executed five explicit routing audit cases:
  - reached-target-depth (`AB`),
  - blocked `AB->CD` on missing upstream,
  - blocked `CD->E` on `D` non-pass,
  - blocked `E->F` by ineligible redistribution decision row,
  - truncated execution via `--stop-after-stage C`.
- tightened `CD->E` gate:
  - `E` now requires `D_bifurcation_activation=pass`,
  - non-pass emits `ROUTING_BLOCKED_BY_D_BIFURCATION_<STATUS>`.
- tightened stop-after ingestion:
  - orchestrator now records reason/status progression only for selected stage sequence,
  - paired-runner extra stage rows are not consumed into campaign-level routing reason surfaces.

24B-4 residual nuance containment (`S066`):
- added explicit campaign-scope routing fields in preflight + stage-plan artifacts:
  - `reached_stage_sequence`,
  - `highest_reached_stage_id`,
  - `runner_byproduct_stage_ids`,
  - `runner_byproduct_non_authoritative_for_campaign_scope`.
- stop-after `C` proof run now reports:
  - selected/reached sequence = `A,B,C`,
  - highest reached = `C`,
  - paired-runner byproduct = `D`,
  - byproduct rows marked non-authoritative for campaign progression/ladder semantics.

24B-5 governance-engine realization (`S068`):
- orchestrator now invokes `p24_search_budget_governor.py` after routed stage execution when stage rows exist.
- campaign-root governance artifacts are emitted:
  - `p24_expansion_trace_rows_v1.jsonl`,
  - `p24_branch_summary_v1.json`,
  - `reports/p24_next_expansion_context_v1.json`,
  - `reports/p24_search_budget_governance_report_v1.json`,
  - `reports/p24_search_budget_governor_history_v1.json`,
  - `p24_branch_governance_trace_rows_v1.jsonl`.
- stage-execution-plan now carries governance surfaces:
  - `governance_engine_executed`,
  - `governance_action`,
  - `governance_branch_status`,
  - `governance_stop_trigger_reason_codes`,
  - `governance_widening_stop_force_rule_passed`,
  - `branch_status_transitions`,
  - `governance_artifact_paths`.
- stop-force compatibility is checked in orchestrator after governor emission:
  - explicit preflight check row `governance_stop_force_action_compatible`,
  - fail-closed reason code `GOVERNANCE_STOP_FORCE_COMPATIBILITY_FAILED` if violated.
- governance skip path is explicit on preflight block/no reached stage rows:
  - reason codes `GOVERNANCE_ENGINE_SKIPPED_PREFLIGHT_BLOCKED` or `GOVERNANCE_ENGINE_SKIPPED_NO_REACHED_STAGE_ROWS`,
  - fallback transition emitted in governance trace (`active -> active`, source `orchestrator_fallback`).

Executed commands (`S068`):
- compile:
  - `./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py experiments/scripts/p24_search_budget_governor.py`
- schema syntax + fixture conformance:
  - `jq . experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json >/dev/null`
  - `jq . experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json >/dev/null`
  - `python3 - <<'PY' ... jsonschema.validate(preflight_min, preflight_schema); jsonschema.validate(plan_min, plan_schema) ... PY`
- routed campaign with governance:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-adapt50-s213-cell1-exec-s068-r1 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite`
- second routed sample:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-adapt50-s213-cell1-prepare-s068-r2 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r2 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --allow-overwrite`
- preflight-blocked fallback sample:
  - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b5-governance-preflight-blocked-s068-r3 --out-root outputs/p24/S068-p24b5-governance-engine-2026-04-01-r3 --mode campaign --target-stage-depth AB --control-comparator-contract-path /tmp/p24_missing_control_comparator_contract_v1.json --allow-overwrite`

24B-5 widen-reachability hardening (`S070`):
- patched `p24_search_budget_governor.py` with contract-bound local-expansion gate for `widen_local`:
  - honors `local_expansion_conditions`,
  - honors `promotion_required_before_widening`,
  - honors prior-band minimum in-band-wave requirement,
  - honors free-axis and per-axis headroom limits.
- `S069` rerun confirms all canonical governance actions are now reachable in controlled audit coverage:
  - `freeze_band_for_deep_study`,
  - `widen_local`,
  - `deepen_current_band`,
  - `rollback_prior_band`,
  - `close_branch_exhausted`.

24B-6 output-pack assembler realization (`S072`):
- orchestrator now emits campaign-root reconciled artifacts:
  - `p24_campaign_summary_v1.json`,
  - `p24_manifest_v1.json`,
  - `reports/p24_campaign_output_completeness_report_v1.json`.
- canonical output-pack verification is now explicit and reason-coded:
  - required artifact rows with scope (`campaign_root`, `governance_root`, `highest_stage_root`),
  - missing-path reason codes (`MISSING_REQUIRED_CANONICAL_OUTPUT::*`),
  - completeness booleans and required/present/hashed counters.
- campaign-mode fail-close now enforces:
  - `completion_reason_code=CANONICAL_OUTPUT_PACK_INCOMPLETE` when required canonical surfaces are missing,
  - blocked-state minimal-pack emission check wired to `blocked_state_minimal_pack_emitted`.
- deterministic digest surface widened:
  - campaign-root `file_hashes.sha256` now includes completeness/synthesis outputs and reached-scope artifact hashes.

24B-6 default-startup hash alignment (`S073`):
- updated default startup packet bundle-hash parity:
  - `experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json`.
- rerun with default startup now reproduces:
  - campaign pass/completed path (`r5`) and preflight-blocked minimal-pack path (`r6`) without `/tmp` startup overrides.

24B-6 audit-tightening follow-up (`S074`):
- completeness hash-coverage parity now treats `file_hashes.sha256` as digest-covered in completeness rows.
- default pass/blocked proofs (`S072 r5/r6`) rerun successfully with updated completeness-row semantics.

24B-6 in-band schema-validation hardening (`S075`):
- campaign mode now performs in-band root-artifact schema validation using a discovered python runtime with `jsonschema` support (prefers current interpreter, falls back to `python3`).
- campaign-mode fail-close now includes schema-gate enforcement:
  - `completion_reason_code=SCHEMA_VALIDATION_FAILED` when in-band schema checks cannot execute or fail,
  - root campaign rows carry authoritative `schema_validation_status=pass|fail` in campaign mode (no campaign-mode `not_checked` fallback).
- verified outcomes:
  - pass run (`r1`): `campaign_completion_status=completed`, canonical pack complete, root schema statuses all `pass`,
- failed-preflight run (`r2`): blocked minimal-pack still complete with root schema statuses `pass`,
- adversarial engine-unavailable run (`r3`, `PATH=./venv/bin`): fail-closed `campaign_completion_status=blocked`, `completion_reason_code=SCHEMA_VALIDATION_FAILED`, root schema statuses all `fail`.

24B-7 audit/log integration realization (`S076`):
- campaign mode now defaults to audit-on and emits integrated campaign audit surfaces:
  - `reports/p24_campaign_parity_report_v1.json`,
  - `reports/p24_campaign_audit_report_v1.json`,
  - `reports/p24_last_mile_audit_report_v1.json`,
  - `reports/p24_log_lint_report_v1.json`.
- append-ready `24D` payload now carries:
  - command lineage,
  - artifact list,
  - governance timeline,
  - audit summary (including parity report path),
  - `run_audit` top-level marker.
- campaign summary check surface now explicitly carries:
  - `campaign_audit_requested`,
  - `campaign_audit_all_pass`,
  - `natural_vs_synthetic_labeling_parity_check_passed`.
- parity integration is now first-class and persisted as its own report artifact (not nested-only under campaign audit report).

24B-7 conformance follow-up hardening (`S077`):
- campaign-mode bypasses are now blocked at CLI boundary:
  - `--skip-audit` is probe-only,
  - `--skip-log-payload` is probe-only.
- campaign audit report now carries machine-readable failure surfaces:
  - `reason_codes` (for schema/parity/last-mile/log-lint failures).
- append payload now carries reconstruction-facing reason excerpts:
  - `preflight_reason_codes`,
  - `stage_reason_code_excerpt`,
  - `verdict_reason_code_excerpt`,
  - `audit_summary.reason_codes`.
- audit/status matrix executed across campaign statuses:
  - completed (`r1`),
  - partial (`r2`),
  - failed-preflight (`r3`),
  - schema-fail blocked (`r4`),
  with campaign-default `audit_requested=true` in all campaign-mode runs.

24B-8 probe-mode guardrails realization (`S078`):
- probe-mode non-authoritative markers are now emitted on campaign summary + manifest + append payload:
  - `authoritativeness=non_authoritative_probe`,
  - `campaign_conversion_required=true`,
  - `rerun_under_campaign_required=true`,
  - `probe_mode_non_authoritative_flag=true`,
  - `probe_verdict_policy=verdict_rows_omitted`,
  - `authoritative_ladder_claims_blocked=true`.
- probe-mode verdict interpretation is now explicitly blocked:
  - `campaign_summary.verdict_summary` is replaced by
    `probe_result_class=non_authoritative_probe_result` with conversion markers.
- probe-mode campaign-pack verdict surfaces are now omitted from authoritative output-file lists:
  - `p24_manifest_v1.json.output_files` excludes `p24_verdict_rows_v1.jsonl`,
  - preflight records `probe_verdict_rows_omitted_from_campaign_pack=true`.
- campaign-mode sanity run confirms no regression:
  - authoritative verdict summary remains intact in campaign mode,
  - probe guardrail flags remain false in campaign outputs.

## 13.2 [LIVE] Artifact realization

24B-1 landed artifact set:
- policy/interface map:
  - `experiments/policies/p24/p24_orchestrator_interface_map_v1.json`
- preflight report schema:
  - `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- preflight report minimum fixture:
  - `experiments/configs/p24_campaign_preflight_report_minimum_v1.json`
- stage execution plan schema:
  - `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- stage execution plan minimum fixture:
  - `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json`
- policy registry/bundle wiring:
  - `experiments/policies/p24/p24_policy_ids_v1.json`
  - `experiments/policies/p24/p24_policy_bundle_v1.json`
- policy educational index update:
  - `experiments/policies/p24/README.md`
- ownership audit artifact:
  - `outputs/p24/S055-p24b1-interface-ownership-audit-2026-04-01-r2/reports/p24b1_interface_ownership_audit_report_v1.json`

24B-2 landed artifact set:
- orchestrator script:
  - `experiments/scripts/run_p24_governed_campaign.py`
- campaign-mode skeleton output root:
  - `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r1`
- probe-mode skeleton output root:
  - `outputs/p24/S057-p24-governed-campaign-skeleton-2026-04-01-r2`
- emitted files in each root:
  - `p24_campaign_startup_packet_v1.json`
  - `p24_campaign_preflight_report_v1.json`
  - `p24_campaign_stage_execution_plan_v1.json`
  - `file_hashes.sha256`

24B-2 boundary-audit artifact set:
- campaign/probe boundary roots:
  - `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r1`
  - `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r2`
- determinism check root:
  - `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r3`
- boundary audit report:
  - `outputs/p24/S059-p24b2-boundary-audit-2026-04-01-r4/reports/p24_24b2_boundary_audit_report_v1.json`

24B-3 strict-preflight artifact set:
- preflight matrix roots:
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r1`
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r2`
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r3`
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r4`
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r5`
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r6`
- preflight matrix report:
  - `outputs/p24/S060-p24b3-strict-preflight-2026-04-01-r7/reports/p24_24b3_preflight_matrix_report_v1.json`

24B-3 tightening artifact set:
- tightening roots:
  - `outputs/p24/S061-p24b3-tightening-2026-04-01-r1`
  - `outputs/p24/S061-p24b3-tightening-2026-04-01-r2`
  - `outputs/p24/S061-p24b3-tightening-2026-04-01-r3`
  - `outputs/p24/S061-p24b3-tightening-2026-04-01-r4`
  - `outputs/p24/S061-p24b3-tightening-2026-04-01-r5`
- tightening report:
  - `outputs/p24/S061-p24b3-tightening-2026-04-01-r6/reports/p24_24b3_tightening_report_v1.json`

24B-3 leftovers closure artifact set:
- leftovers roots:
  - `outputs/p24/S062-p24b3-leftovers-2026-04-01-r1`
  - `outputs/p24/S062-p24b3-leftovers-2026-04-01-r2`
  - `outputs/p24/S062-p24b3-leftovers-2026-04-01-r3`
  - `outputs/p24/S062-p24b3-leftovers-2026-04-01-r4`
  - `outputs/p24/S062-p24b3-leftovers-2026-04-01-r5`
- leftovers report:
  - `outputs/p24/S062-p24b3-leftovers-2026-04-01-r6/reports/p24_24b3_leftovers_report_v1.json`

24B-4 routing artifact set:
- routing roots:
  - `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r1`
  - `outputs/p24/S064-p24b4-stage-routing-2026-04-01-r2`
- routed stage outputs (`r1`):
  - `stage_ab/p24_stage_rows_v1.jsonl`
  - `stage_cd/p24_stage_rows_v1.jsonl`
  - `stage_e/p24_stage_rows_v1.jsonl`
  - `stage_e/p24_redistribution_decision_rows_v1.jsonl`
- fail-closed blocked-state output (`r2`):
  - canonical campaign pack emitted with blocked completion status and reason-coded missing-upstream surface.

24B-4 routing-audit artifact set (`S065`):
- routing-audit roots:
  - `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r6`
  - `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r7`
  - `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r8`
  - `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r9`
  - `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r10`
  - `outputs/p24/S065-p24b4-routing-audit-2026-04-01-r11`

24B-4 byproduct-classification artifact set (`S066`):
- scope-label root:
  - `outputs/p24/S066-p24b4-scope-byproduct-label-2026-04-01-r1`

24B-4 downstream-consumer audit artifact set (`S067`):
- byproduct-consumer audit root:
  - `outputs/p24/S067-p24b4-byproduct-consumer-audit-2026-04-01-r1/reports/p24_24b4_byproduct_consumer_audit_report_v1.json`

24B-5 governance-engine artifact set (`S068`):
- governed-routing roots:
  - `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1`
  - `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r2`
- preflight-blocked fallback root:
  - `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r3`
- campaign-root governance artifacts (`r1/r2`):
  - `p24_expansion_trace_rows_v1.jsonl`
  - `p24_branch_summary_v1.json`
  - `p24_branch_governance_trace_rows_v1.jsonl`
  - `reports/p24_search_budget_governance_report_v1.json`
  - `reports/p24_next_expansion_context_v1.json`
  - `reports/p24_search_budget_governor_history_v1.json`

24B-6 output-pack artifact set (`S072`):
- output-pack roots:
  - `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r3` (campaign pass/completed),
  - `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r4` (preflight-blocked minimal pack).
- default-startup parity reruns:
  - `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r5` (campaign pass/completed),
  - `outputs/p24/S072-p24b6-output-pack-assembler-2026-04-01-r6` (preflight-blocked minimal pack).
- in-band schema hardening proofs:
  - `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r1` (campaign pass with root schema `pass`),
  - `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r2` (failed-preflight minimal pack with root schema `pass`),
  - `outputs/p24/S075-p24b6-schema-hardening-2026-04-01-r3` (engine-unavailable fail-close with `SCHEMA_VALIDATION_FAILED`).
- new orchestrator surfaces:
  - `p24_campaign_summary_v1.json`,
  - `p24_manifest_v1.json`,
  - `reports/p24_campaign_output_completeness_report_v1.json`.
- policy/schema additions:
  - `experiments/schemas/p24/p24_campaign_output_completeness_report_schema_v1.json`,
  - `experiments/configs/p24_campaign_output_completeness_report_minimum_v1.json`,
  - `experiments/policies/p24/p24_policy_ids_v1.json` (schema id registry update),
  - `experiments/policies/p24/p24_policy_bundle_v1.json` (schema/example binding update).

24B-7 audit/log artifact set (`S076`):
- campaign root:
  - `outputs/p24/S076-p24b7-audit-log-integration-2026-04-01-r2`
- campaign-root reports:
  - `reports/p24_campaign_parity_report_v1.json`
  - `reports/p24_campaign_audit_report_v1.json`
  - `reports/p24_last_mile_audit_report_v1.json`
  - `reports/p24_log_lint_report_v1.json`
  - `reports/p24_24d_append_payload_v1.json`
- campaign summary/parity surfaces:
  - `p24_campaign_summary_v1.json` (`checks.campaign_audit_requested`, `checks.campaign_audit_all_pass`, `checks.natural_vs_synthetic_labeling_parity_check_passed`)
  - `p24_manifest_v1.json` (includes parity/audit/log payload outputs)

24B-7 conformance matrix artifact set (`S077`):
- matrix roots:
  - `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r1` (completed),
  - `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r2` (partial),
  - `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r3` (failed_preflight),
  - `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r4` (schema-fail blocked),
  - `outputs/p24/S077-p24b7-audit-matrix-2026-04-01-r7` (partial with payload reason-code excerpts).
- campaign-mode bypass guard negatives:
  - `--skip-audit` blocked (`r5`),
  - `--skip-log-payload` blocked (`r6`).

24B-8 probe-guardrail artifact set (`S078`):
- probe-mode roots:
  - `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r4` (probe depth `F`, partial),
  - `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r5` (probe depth `AB`, with audit+payload).
- campaign sanity root:
  - `outputs/p24/S078-p24b8-probe-guardrails-2026-04-01-r6`.
- key probe guardrail surfaces:
  - `p24_campaign_summary_v1.json` (non-authoritative markers + probe verdict summary),
  - `p24_manifest_v1.json` (non-authoritative markers + verdict omission policy),
  - `p24_campaign_preflight_report_v1.json` (`probe_verdict_rows_omitted_from_campaign_pack` check),
  - `reports/p24_24d_append_payload_v1.json` (probe markers + conversion requirement).

Current rule:
- populate only from executed runs, not intended names.

## 13.3 [LIVE] Failure modes from real runs

24B-1 ownership-audit trace:
- first ownership-audit pass (`r1`) reported one false-positive check due to test logic, not contract drift.
- corrected audit logic (`r2`) passes all checks:
  - `all_pass=true`.

24B-2 orchestrator skeleton trace:
- no preflight-blocked run observed yet in executed roots (`S057 r1/r2` both `preflight_status=pass`).
- superseded by `S075`: campaign mode now requires in-band root schema validation and fails closed with `SCHEMA_VALIDATION_FAILED` when schema checks cannot execute or pass.

24B-2 boundary audit trace (`S059`):
- audited 10 skeleton-boundary checks:
  - no scientific-logic leakage,
  - descriptive (non-interpretive) stage plan,
  - strict canonical path resolution,
  - startup snapshot ownership scope,
  - narrow `partial` semantics,
  - explicit probe non-authoritative distinction,
  - emitted-field ownership parity,
  - canonical enum values,
  - deterministic plan digest under same-input rerun,
  - no premature routing-model commitment.
- result:
  - `all_pass=true`.

24B-1 post-freeze safety audit trace (`S058`):
- contracts/spec were hardened for:
  - owner-class exclusivity,
  - decision-vs-evidence authority split,
  - preflight scientific blindness,
  - single normative enum source,
  - explicit illegal state combinations,
  - eligibility-vs-recommendation split,
  - per-terminal minimum artifact packs,
  - explicit search-budget unit model,
  - probe/campaign contamination barrier.
- audit artifact:
  - `outputs/p24/S058-p24b1-contract-safety-audit-2026-04-01-r1/reports/p24_24b1_contract_safety_audit_report_v1.json`
- result:
  - `all_pass=true`.

24B-3 strict-preflight trace (`S060`):
- positive cases:
  - baseline pass (`r1`),
  - probe->campaign resume pass with conversion code (`r6`).
- fail-closed cases:
  - invalid prior band (`r2`) -> `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`,
  - short horizon at depth `F` (`r3`) -> `CAMPAIGN_HORIZON_TOO_SHORT_FOR_REQUESTED_DEPTH`,
  - comparator id mismatch (`r4`) -> `COMPARATOR_PACKAGE_ID_MISMATCH`,
  - probe->campaign resume without conversion (`r5`) -> `RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED`.
- matrix report result:
  - `all_pass=true`.

24B-3 strictness follow-up (`S061`):
- fail-closed cases stayed reason-distinguishable:
  - invalid prior without off-prior declaration (`r2`) -> `OFF_PRIOR_DECLARATION_REQUIRED`, `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY`,
  - invalid prior with off-prior declaration (`r3`) -> `SELECTED_PRIOR_BAND_NOT_IN_REGISTRY` (registry-contract strictness preserved),
  - resume root with startup scope mismatch (`r4`) -> `RESUME_STARTUP_PACKET_SCOPE_MISMATCH`,
  - resume root with blocked preflight status (`r5`) -> `RESUME_PREFLIGHT_STATUS_NOT_PASS`.
- pass case remained unchanged:
  - baseline campaign-mode preflight (`r1`) -> `preflight_status=pass`, `campaign_completion_status=partial`.
- tightening report result:
  - `all_pass=true`.
- determinism follow-up:
  - same-input/same-root rerun (`r8`) stayed deterministic after timestamp exclusion.

24B-3 leftovers closure (`S062`):
- additional fail-closed negatives:
  - bad policy bundle hash (`r2`) -> `POLICY_BUNDLE_HASH_MISMATCH`,
  - missing comparator package path (`r3`) -> `SELECTED_COMPARATOR_PACKAGE_PATH_MISSING`,
  - window/checkpoint profile mismatch (`r4`) -> `WINDOW_CHECKPOINT_PROFILE_MISMATCH`.
- no-silent-defaults adversarial:
  - hidden canonical default startup path + local `/tmp` fallback copy (`r5`) ->
    `MISSING_STARTUP_PACKET_PATH` with blocked preflight (`failed_preflight`),
    confirming no implicit local fallback discovery in campaign mode.
- leftovers report result:
  - `all_pass=true`.

24B-4 stage-routing trace (`S064`):
- routed partial path (`r1`) confirms ordered execution and handoff semantics:
  - `A_growth=pass`,
  - `B_maturation=downgrade`,
  - `C_differentiation=pass`,
  - `D_bifurcation_activation=pass`,
  - `E_redistribution_outcome=insufficient_evidence`,
  - `F` not executed because `E` decision row was ineligible (`redistribution_class=insufficient_evidence`, `insufficient_evidence_flag=true`).
- fail-closed missing-upstream path (`r2`) confirms hard block:
  - `campaign_completion_status=blocked`,
  - reason surface includes `MISSING_UPSTREAM_AB_PRIMITIVE_ROWS`,
  - no stage execution occurs without required upstream surfaces.
- `all_pass` semantics remain strict:
  - `r1` (`partial`) -> `all_pass=true`,
  - `r2` (`blocked`) -> `all_pass=false`.

24B-4 audit-tightening trace (`S065`):
- reached-depth case (`r6`) confirms `ROUTED_TO_TARGET_DEPTH` with `A/B` pass.
- missing-upstream case (`r7`) confirms fail-closed block at `AB->CD`.
- `CD->E` non-pass case (`r8`) now blocks E eligibility with reason:
  - `ROUTING_BLOCKED_BY_D_BIFURCATION_DOWNGRADE`.
- `E->F` handoff case (`r9`) remains decision-row-only and blocks F on:
  - `E_TO_F_HANDOFF_DECISION_ROW_NOT_ELIGIBLE`,
  - `E_TO_F_HANDOFF_REDISTRIBUTION_CLASS_INSUFFICIENT_EVIDENCE`,
  - `E_TO_F_HANDOFF_INSUFFICIENT_EVIDENCE_TRUE`.
- stop-after case (`r11`) keeps campaign-level reason/status scope at selected sequence `A,B,C` without D reason-code leakage.

24B-4 byproduct-classification trace (`S066`):
- schema-required campaign-level scope fields now separate reached-stage semantics from paired-runner byproducts.
- in `stop-after-stage=C` proof case:
  - campaign outputs explicitly classify `D` as byproduct-only (`runner_byproduct_stage_ids=["D"]`),
  - no campaign completion/routing/reason surface treats `D` as reached-stage advancement.

24B-4 downstream-consumer audit trace (`S067`):
- explicit checks pass for the residual case:
  - reached/highest-stage fields remain authoritative under stop-after truncation,
  - byproduct stage ids remain classification-only and non-promotional,
  - no stage-E/F artifacts emitted under stop-after `C`,
  - no downstream script consumers currently ingest byproduct scope fields outside orchestrator surfaces.
- byproduct-consumer report result:
  - `all_pass=true`.

24B-6 output-pack assembler trace (`S072`):
- first `S072 r1/r2` attempt exposed two implementation gaps:
  - campaign-root relative paths were resolved against repo root in completeness checks,
  - pre-hash completeness pass treated `file_hashes.sha256` and completeness-report self-path as hard-missing.
- patch outcome:
  - required path resolution is now campaign-root aware,
  - pre-hash completeness ignores `file_hashes.sha256` + completeness-report self artifact,
  - final completeness reconciliation runs after hash emission.
- validation outcomes:
  - `r3`: `preflight_status=pass`, `campaign_completion_status=completed`, `all_pass=true`, canonical pack complete (`required=26`, `present=26`, `hashed=26`),
  - `r4`: preflight-blocked case remains fail-closed with blocked minimal-pack emitted and canonical blocked-pack completeness true (`required=8`, `present=8`, `hashed=8`).

24B-7 audit/log integration trace (`S076`):
- campaign-mode proof run (`r2`) confirms:
  - `audit_requested=true`,
  - parity checks emitted and surfaced in campaign summary/report outputs,
  - append payload includes command lineage + artifact list + governance timeline.
- observed audit aggregate:
  - `campaign_audit_all_pass=false` due current last-mile/log-lint report outcomes,
  - this does not block 24B-7 integration closure because 24B-7 acceptance is wiring/traceability (audit execution + payload completeness), not repository-wide audit cleanliness.

24B-7 conformance follow-up trace (`S077`):
- campaign-default audit behavior is now strict at boundary:
  - campaign mode rejects `--skip-audit` and `--skip-log-payload` immediately.
- audit outputs now expose machine-readable reason codes:
  - `AUDIT_LAST_MILE_FAILED`,
  - `AUDIT_LOG_LINT_FAILED`,
  - `AUDIT_SCHEMA_IN_BAND_ROOT_VALIDATION_FAILED` (schema-fail case).
- append payload now includes reason-code excerpts from emitted stage/verdict surfaces, supporting append-only 24D reconstruction without manual row digging.

24B-8 probe guardrails trace (`S078`):
- probe mode now emits explicit non-authoritative + rerun-required markers across summary/manifest/payload.
- probe-mode authoritative ladder interpretation is blocked at campaign summary surface:
  - verdict summary becomes `non_authoritative_probe_result`.
- probe-mode campaign output pack now omits verdict rows from authoritative output-file surfaces.

24B-8 probe-pack tightening follow-up (`S079`):
- probe-mode campaign output pack now also omits stage-runner campaign-summary/manifest byproduct files from authoritative `output_files` surfaces.
- probe append payload no longer carries verdict reason/ladder excerpts in probe mode.
- preflight emits explicit omission checks for probe authoritative-stage file exclusion:
  - `probe_verdict_rows_omitted_from_campaign_pack`,
  - `probe_authoritative_stage_pack_files_omitted`.

24B-9 conformance matrix realization (`S081`):
- new runner landed: `experiments/scripts/p24_governed_campaign_conformance_runner.py`.
- matrix report artifact landed:
  - `reports/p24_governed_campaign_conformance_report_v1.json`.
- required matrix coverage now includes:
  - positive campaign cases across adapt3/adapt50 roots,
  - fail-closed negatives for hash mismatch / missing comparator / invalid prior / unavailable windows,
  - deterministic governance replay parity,
  - deterministic failure reason-code replay parity.
- matrix proof root:
  - `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1`
  - report result: `all_pass=true`.

24B-9 alignment tightening follow-up (`S082`):
- conformance runner now includes optional hardening cases:
  - integrated `partial` campaign path (`target-stage-depth=F`),
  - explicit probe-containment case with non-authoritative marker assertions.
- conformance checks now verify probe-specific containment fields directly from summary/manifest surfaces.
- strengthened matrix remains all-pass (`executed_case_count=11`, `all_pass=true`).

24B-10 default-adoption documentation closure (`S083`):
- authoritative default usage is now explicitly documented as:
  - `run_p24_governed_campaign.py --mode campaign`.
- runbook-style orchestrator-first examples are now pinned in companion docs:
  - `24B` default-adoption runbook section,
  - `experiments/scripts/README.md` P24 section,
  - `experiments/README.md` P23->P24 transition note.
- probe-to-campaign conversion workflow is now explicit across spec/guide docs:
  - rerun required in campaign mode with conversion code + parity checks,
  - direct promotion from probe outputs remains forbidden.
- migration note is now explicit:
  - `run_p24_campaign_from_p23.sh` and direct stage runners are diagnostic/probe-only pathways.
- implementation-checklist parity note:
  - `24A` Step-10 legacy wrapper bullet now explicitly marks `run_p24_campaign_from_p23.sh` as diagnostic/probe-only and points authoritative usage to governed campaign mode.
- executed default-adoption traces (`S083`):
  - campaign default run:
    - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-default-campaign-s083-r1 --out-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite`
    - observed: `preflight_status=pass`, `campaign_completion_status=completed`.
  - probe default run:
    - `./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24b10-default-probe-s083-r2 --out-root outputs/p24/S083-p24b10-default-adoption-2026-04-01-r2 --mode probe --target-stage-depth AB --row-id s213_cell1_execute_r1 --run-audit --emit-log-payload --allow-overwrite`
    - observed summary markers: `authoritativeness=non_authoritative_probe`, `campaign_conversion_required=true`.
  - probe->campaign conversion guardrail:
    - without code (`r3`) blocks fail-closed on `RESUME_PROBE_TO_CAMPAIGN_CONVERSION_CODE_REQUIRED`,
    - with code (`r4`) passes preflight and completes in campaign mode.

24B-10.12 closeout acceptance validation (`S086`/`S087`):
- fast verification sweep (`S086`) re-confirmed:
  - `24B-9` matrix selected-case parity/replay surfaces,
  - `24B-10` orchestrator-first docs/runbook surfaces,
  - docs-only campaign reproduction at `outputs/p24/S086-p24b10-docs-repro-2026-04-01-r1`.
- dedicated closeout acceptance pair (`S087`) now provides same-root-family blocked/pass evidence:
  - pass root: `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/pass`,
  - fail-closed root: `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/fail_missing_comparator`.
- closeout acceptance report artifact:
  - `outputs/p24/S087-p24b10-12-closeout-validation-2026-04-01-r1/reports/p24_24b10_12_closeout_acceptance_report_v1.json`,
  - result: `all_pass=true`.
- completion-status semantics are deterministic across required summary statuses:
  - summary covers `completed|blocked|partial|failed_preflight`,
  - manifest normalization remains stable (`blocked|partial -> partial_fail_closed`).

24B integrated acceptance-statement closeout gate (`S088`):
- final system-level closeout bundle generated at:
  - `outputs/p24/S088-p24b-acceptance-closeout-2026-04-01-r1`.
- integrated report artifact:
  - `reports/p24_24b_acceptance_closeout_report_v1.json`.
- report validates six explicit proof targets:
  - repo-surface default/operational audit,
  - thin-orchestrator non-duplication audit,
  - bounded-governance reconstruction drill,
  - completion-class deterministic sweep,
  - docs-only reproduction + blocked/pass canonical-pack parity on referenced root family,
  - completion-guard parity (`24C [LIVE]` + `24D` trace).
- closeout result:
  - `all_pass=true`.

## 13.4 [LIVE] Axis recipes

[GUIDE] Axis-I recipe (envelope/comparator parity baseline)
- objective:
  - establish governed campaign comparability across adapt3/adapt50 A/B surfaces.
- evidence-backed command surface:
  - conformance proof root `S081` case rows:
    - `positive_adapt3_ab` (`mode=campaign`, `target-stage-depth=AB`, `row_id=s202_cell1_execute_r1`),
    - `positive_adapt50_ab` (`mode=campaign`, `target-stage-depth=AB`, `row_id=s213_cell1_execute_r1`).
- observed outcomes:
  - both preflight pass and complete at target depth (`ROUTED_TO_TARGET_DEPTH`),
  - both emit authoritative campaign markers and canonical pack surfaces.
- proof artifacts:
  - `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/positive_adapt3_ab`,
  - `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/cases/positive_adapt50_ab`,
  - matrix report `reports/p24_governed_campaign_conformance_report_v1.json`.

Reproduction command pair:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis1-adapt3-r2 --out-root outputs/p24/S100-p24c-axis1-adapt3-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s202_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis1-adapt50-r2 --out-root outputs/p24/S100-p24c-axis1-adapt50-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

[GUIDE] Axis-II recipe (activation/depth sensitivity)
- objective:
  - exercise governed routing/gating at deeper target depth and compare reached-stage outcomes under the same root family.
- evidence-backed command surface:
  - `S068 r1`: `--target-stage-depth F --row-id s213_cell1_execute_r1`,
  - `S068 r2`: `--target-stage-depth E --row-id s213_cell1_prepare`.
- observed outcomes:
  - both pass preflight and remain execution-correct `partial` with explicit governance action,
  - reached stage differs by regime (`r1` reached through `E`; `r2` reached through `D`) under the same governed flow.
- proof artifacts:
  - `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/p24_campaign_stage_execution_plan_v1.json`,
  - `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r2/p24_campaign_stage_execution_plan_v1.json`,
  - `outputs/p24/S068-p24b5-governance-engine-2026-04-01-r1/reports/p24_search_budget_governance_report_v1.json`.

Reproduction command pair:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis2-depthf-r2 --out-root outputs/p24/S100-p24c-axis2-depthf-2026-04-01-r2 --mode campaign --target-stage-depth F --row-id s213_cell1_execute_r1 --allow-overwrite
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis2-depthe-r2 --out-root outputs/p24/S100-p24c-axis2-depthe-2026-04-01-r2 --mode campaign --target-stage-depth E --row-id s213_cell1_prepare --allow-overwrite
```

[GUIDE] Axis-III recipe (landscape-family governed parity baseline)
- objective:
  - run cross-family governed campaigns while preserving profile/comparator discipline and report family-differentiated outcomes without ontology drift.
- current evidence-backed baseline:
  - adapt3/adapt50 governed pair in `S081` (above) is the active landscape-family parity recipe.
- open follow-on (not yet evidenced in governed campaign roots):
  - new unseen landscape-family introduction under campaign mode with explicit family identity declaration and retained comparator alignment.

Planned command pattern for new-family onboarding:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-axis3-newfamily-r2 --out-root outputs/p24/S100-p24c-axis3-newfamily-2026-04-01-r2 --mode campaign --target-stage-depth AB --row-id s213_cell1_prepare --off-prior-declaration-code new_landscape_family_trial --expansion-step-index 1 --prior-band-exit-reason-code landscape_family_exploration --allow-overwrite
```

## 13.5 [LIVE] Agent recipes

[GUIDE] Agent-safe single-branch loop (evidence-backed)
1. propose governed branch:
   - set `campaign-id`, `out-root`, `--mode campaign`, `target-stage-depth`, `row-id`, and (if needed) explicit startup/comparator paths.
2. execute only through orchestrator:
   - `experiments/scripts/run_p24_governed_campaign.py`.
3. classify from emitted artifacts (not narrative):
   - `p24_campaign_preflight_report_v1.json`,
   - `p24_campaign_summary_v1.json`,
   - `p24_manifest_v1.json`,
   - `reports/p24_24d_append_payload_v1.json`.
4. select next action from governance surfaces only:
   - `governance_timeline.governance_action`,
   - branch status transitions/reason codes.
5. if probe diagnostics were used, require conversion rerun before evidence use.

Concrete agent-branch command example:

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-agent-branch-r2 --out-root outputs/p24/S100-p24c-agent-branch-2026-04-01-r2 --mode campaign --target-stage-depth CD --row-id s213_cell1_execute_r1 --emit-log-payload --allow-overwrite
```

Executed evidence:
- default campaign/probe + conversion guardrail (`S083`):
  - campaign default run (`r1`),
  - probe default run (`r2`),
  - probe->campaign without code blocked (`r3`),
  - probe->campaign with code pass (`r4`).
- blocked/pass parity pair for decision discipline (`S087`):
  - pass: `.../S087.../pass`,
  - fail-closed comparator-missing: `.../S087.../fail_missing_comparator`.

[GUIDE] Agent conformance harness workflow
- use conformance runner/root as the authoritative regression harness before broadening branch families:
  - `outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1/reports/p24_governed_campaign_conformance_report_v1.json`.
- required behavior for agent-operated branches:
  - keep campaign/probe namespace separation,
  - preserve non-authoritative probe markers,
  - require rerun for promotion,
  - keep reason-code and governance replay stability surfaces intact.

24B-10 default guardrail baseline:
- agent authoritative execution path is now explicitly documented as campaign-mode orchestrator only.
- agent usage of legacy/manual runner chains must be labeled probe-only and converted by rerun before evidence use.

---

## 14. Guide Maintenance Protocol

[GUIDE] Maintenance verification command pair:

```bash
./venv/bin/python -m py_compile experiments/scripts/run_p24_governed_campaign.py
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py --campaign-id p24c-maintenance-smoke-r1 --out-root outputs/p24/S100-p24c-maintenance-smoke-2026-04-01-r1 --mode campaign --target-stage-depth AB --row-id s213_cell1_execute_r1 --allow-overwrite
```

Update triggers:
- orchestrator CLI change,
- campaign output-pack change,
- contract enum change,
- governance action/status semantics change,
- probe/campaign conversion rule change.

Update discipline:
- patch this file in same session as change,
- append corresponding `24D` entry with commands and artifact paths,
- keep unresolved sections explicitly marked `[LIVE]`.

---

## 15. Current Readiness Snapshot

[GUIDE] Current built-tool quickstart (authoritative):

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24c-quickstart-r1 \
  --out-root outputs/p24/S100-p24c-quickstart-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

Closeout verification reference:
- `outputs/p24/S088-p24b-acceptance-closeout-2026-04-01-r1/reports/p24_24b_acceptance_closeout_report_v1.json` (`all_pass=true`).

As of this revision:
- behavior/spec layer is defined for implementation guidance,
- realization layer now includes default-adoption closure through `24B-10` (`S055/S059/S060/S061/S062/S064/S065/S066/S067/S068/S072/S073/S074/S075/S076/S077/S078/S079/S081/S082/S083`),
- closeout acceptance validation is now evidenced through `S086/S087` (`24B` `10.12` checklist complete),
- acceptance-statement integrated closeout gate is now evidenced through `S088`,
- orchestrator-first docs/runbook + conversion workflow are now explicit,
- this document is authoritative for workflow semantics but not yet complete as finalized operator docs.
