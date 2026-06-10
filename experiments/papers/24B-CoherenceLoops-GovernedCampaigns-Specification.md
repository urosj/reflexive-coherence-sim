# **Governed Campaigns Specification (Paper-24B)**

Date: 2026-04-01

Companion to:
- `experiments/papers/24-CoherenceLoops-GapAndPlan.md`
- `experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md`
- `experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`

Program intent:
- make governed campaigns the default and authoritative way to use P24 machinery,
- preserve P24 explore-only, fail-closed, topology-honest discipline,
- keep direct runner probes available but explicitly non-authoritative.

---

## 1. Default Interaction Model

### 1.1 Authoritative default

P24 must be used primarily through governed campaign branches.

Authoritative interaction means:
- select a prior band or explicitly declare off-prior start,
- select comparator package and canonical window/checkpoint profile,
- enforce search-budget and expansion-stop rules,
- execute stage surfaces in order (`A/B -> C/D -> E -> F`) with contract-owned truth,
- emit branch-governance artifacts and reason-coded outcomes,
- log branch evolution as reconstructable methodological evidence.

### 1.2 Allowed non-authoritative mode

Direct runner invocation remains allowed for debugging and local inspection only.

This mode is explicitly:
- non-campaign,
- non-promotional,
- non-comparable,
- and not scientific evidence unless rerun under governed campaign mode.

---

## 2. Scope and Non-Goals

### 2.1 In scope

- orchestration of the full P24 stage pipeline through one governed entry point,
- preflight contract enforcement before execution,
- branch governance decisions (continue, widen, deepen, rollback, freeze, close),
- campaign output-pack assembly and audit hooks,
- experiment-log integration and reconstruction support.

### 2.2 Out of scope

- replacing stage runners as scientific decision owners,
- creating new truth logic outside P24 contracts,
- overriding `P1d` authoritative topology truth,
- allowing visualization to promote claims,
- bypassing fail-closed or probe-exclusion discipline.

---

## 3. Governing Principles

1. **Contract ownership**: stage gates, truth gates, redistribution classes, and verdict ladders are contract-owned.
2. **Thin orchestrator**: orchestration script validates, routes, enforces, emits, and logs; it does not reinterpret science.
3. **Fail-closed**: missing inputs, enum drift, policy/hash mismatch, or window/profile mismatch block promotion.
4. **Bounded search**: widening is allowed only through explicit, logged, rule-governed expansion steps.
5. **Traceability first**: every branch decision must be reconstructable from emitted artifacts.
6. **Two-mode clarity**: campaign mode is authoritative, probe mode is diagnostic-only.

### 3.1 Allowed orchestrator decisions (exhaustive)

The orchestrator may only decide in three categories:
- preflight validity (`valid` or `blocked`) from contract checks,
- branch-governance action from search-budget contract enums,
- stage-routing eligibility based on already-emitted upstream truth surfaces.

The orchestrator may not:
- derive new scientific metrics,
- reinterpret stage evidence,
- synthesize new verdict logic outside `p24_search_verdict_contract_v1.json`.

Write-authority rule:
- the orchestrator may emit campaign-level artifacts only,
- and may not mutate stage-owned or contract-owned scientific fields after stage-runner emission.

Decision/evidence authority rule:
- decision authority may consume truth surfaces, but may not redefine them.
- governance decisions (`blocked`, `partial`, `freeze`, `rollback`, `exhausted`) are orchestrator/governor-owned.
- scientific evidence fields (topology/redistribution/persistence semantics) remain stage/decision-row owned.

---

## 4. Authoritative Entry Point

Primary script:
- `experiments/scripts/run_p24_governed_campaign.py`

Design role:
- top-level orchestrator for P24 campaign execution,
- default operator and agent entry point for real P24 search,
- adapter over existing stage runners and policy contracts.

Script must not:
- implement a second verdict engine,
- infer topology truth from visual outputs,
- silently loosen campaign contract requirements.

---

## 5. Orchestrator Responsibilities

### 5.1 Campaign initialization

- load startup packet, policy bundle, policy ids, prior registry, search budget, window/checkpoint contract, comparator contract,
- normalize campaign branch identity and output root,
- emit startup snapshot used by all stage surfaces.

### 5.2 Preflight enforcement

Before runner execution, verify:
- startup packet and selected tier validity,
- inherited root existence and summary hash parity,
- policy bundle hash parity,
- selected prior band existence or off-prior declaration presence,
- expansion step legality against budget contract,
- horizon compatibility with requested stage depth and canonical windows,
- comparator package satisfiability,
- `--resume-from-root` legality:
  - startup lineage parity,
  - policy bundle hash parity,
  - canonical profile parity,
  - branch lineage parity,
  - probe-root resume blocked unless explicit campaign conversion is requested.

Preflight scientific-blindness rule:
- preflight is allowed to reject malformed/inconsistent work only (schema/hash/lineage/policy/budget/profile legality).
- preflight must not reject or rank work by scientific promise.
- weak science must fail later via stage surfaces and governance rules, not preflight taste.

On failure:
- fail closed,
- emit preflight report with reason codes,
- emit campaign summary/manifest in blocked state,
- log blocked session.

### 5.3 Stage routing and handoff

- call `A/B`, then `C/D`, then `E`, then `F` only when eligibility surfaces allow,
- pass through canonical startup/provenance context to each runner,
- enforce handoff ownership:
  - `F` consumes `E` redistribution decision rows,
  - no ad hoc local reconstruction of upstream truth surfaces.

Requested-depth semantics:
- if `--target-stage-depth F` is requested and progression blocks at `E` (or earlier),
  the campaign is still execution-correct when it:
  - emits blocked/partial outcomes with reason codes,
  - does not overreach ladder claims,
  - and emits the canonical output pack for reached stages.

Eligibility vs recommendation split:
- eligibility decides whether next stage may execute under contract prerequisites.
- recommendation decides governed branch action (widen/deepen/rollback/freeze/close) after stage outcomes.
- eligibility may not include hidden scientific-confidence scoring.

### 5.4 Branch governance

After each stage block, apply search-budget governance to decide:
- continue current band (`deepen_current_band`),
- widen by controlled expansion (`widen_local`),
- rollback to prior band (`rollback_prior_band`),
- freeze band for confirmation (`freeze_band_for_deep_study`),
- close branch exhausted (`close_branch_exhausted`).

Canonical governance action enum is pinned to:
- `widen_local`,
- `deepen_current_band`,
- `rollback_prior_band`,
- `freeze_band_for_deep_study`,
- `close_branch_exhausted`.

Canonical branch status enum is pinned to:
- `active`,
- `rollback_pending`,
- `band_frozen_for_deepening`,
- `branch_exhausted`.

Status semantics:
- `blocked`:
  - preflight or advancement is invalid; campaign cannot start or cannot proceed.
- `branch_exhausted`:
  - branch was closed by search-budget stop rules; no epistemically justified widening remains.
- `band_frozen_for_deepening`:
  - branch is promising and paused for local confirmation; not a failure state.

Required emitted fields include:
- `inside_prior_band_flag`,
- `expansion_step_index`,
- `prior_band_exit_reason_code`,
- `expansion_action`,
- `branch_status`,
- stop/rollback/freeze reason codes.

Illegal state combinations are fail-closed:
- `branch_status=blocked` with `expansion_action=deepen_current_band`.
- `mode=campaign` with `campaign_completion_status=completed` and incomplete canonical pack.
- stage marked eligible when required upstream truth surface is missing.
- stage `F` executed when `E` is blocked/downgraded under handoff-gated policy.
- `branch_status=branch_exhausted` with remaining budget and no stop reason.
- probe mode emitting authoritative campaign verdict.

### 5.5 Output-pack assembly

Ensure canonical outputs are present and schema-valid:
- `p24_campaign_preflight_report_v1.json`,
- `p24_campaign_stage_execution_plan_v1.json`,
- `p24_stage_rows_v1.jsonl`,
- `p24_verdict_rows_v1.jsonl`,
- `p24_campaign_summary_v1.json`,
- `p24_manifest_v1.json`,
- `p24_campaign_startup_packet_v1.json`,
- `p24_rejected_regimes_v1.jsonl`,
- `p24_visualization_summary_v1.json`,
- comparator outputs,
- search-budget governance outputs,
- redistribution/persistence decision rows where applicable,
- `file_hashes.sha256`.

Campaign-mode success semantics:
- campaign mode must not return success if canonical output pack is incomplete.
- blocked campaigns must still emit minimal blocked-state pack:
  - `p24_campaign_startup_packet_v1.json`,
  - `p24_campaign_preflight_report_v1.json`,
  - `p24_campaign_summary_v1.json`,
  - `p24_manifest_v1.json`,
  - `file_hashes.sha256` for emitted files.

Terminal branch minimum-pack rule:
- `blocked`: blocked-state minimal pack above.
- `branch_exhausted`: expansion trace + branch summary + campaign summary + manifest + hashes.
- `band_frozen_for_deepening`: expansion trace + branch summary + campaign summary + manifest + hashes.
- `closed/completed`: stage rows + verdict rows + campaign summary + manifest + hashes.

Campaign-level completion field:
- `campaign_completion_status` must be emitted with enum:
  - `completed`,
  - `blocked`,
  - `partial`,
  - `failed_preflight`.
- `campaign_completion_status` is campaign-level and must not be conflated with branch status.

### 5.6 Logging and audit hooks

- emit structured log stub or append-ready payload for `24D`,
- run schema + parity + last-mile audit by default in campaign mode,
- emit machine-readable audit reason codes on audit failures/mismatches,
- keep probe mode auditable but explicitly non-authoritative.

### 5.7 Campaign artifact ownership map

- startup packet snapshot:
  - owner: campaign/startup contracts.
- preflight report:
  - owner: orchestrator preflight schema + campaign contract.
- stage rows:
  - owner: stage runners + stage-gate contract.
- verdict rows:
  - owner: verdict contract.
- redistribution decision rows:
  - owner: redistribution contract.
- governance trace + branch summary:
  - owner: search-budget contract.
- visualization summary:
  - owner: visualization contract (non-override).
- rejected regimes:
  - owner: negative-result retention/campaign contract surfaces.
- campaign summary + manifest + hashes:
  - owner: campaign contract + determinism/rerun contract.

### 5.8 Evidence-type honesty rule

When campaigns include synthetic contract-coverage runs:
- summaries/reports must preserve `natural` vs `synthetic` labeling,
- synthetic contract-coverage evidence must not be silently merged into natural-search evidence surfaces.

---

## 6. CLI Contract (v1 target)

### 6.1 Core one-shot command

```bash
python3 experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24_example_campaign_r1 \
  --out-root outputs/p24/S100-p24-example-campaign-2026-04-01-r1 \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --selected-prior-band axis1_baseline_mid \
  --comparator-package-id baseline_neutral_plus_neighbor_failure \
  --checkpoint-profile-id canonical_profile_v1 \
  --target-stage-depth F \
  --mode campaign
```

### 6.2 Required argument groups

Identity/output:
- `--campaign-id`
- `--out-root`
- `--mode {campaign,probe}`

Contracts/startup:
- `--startup-packet-path`
- `--policy-bundle-path` (default canonical)
- `--policy-ids-path` (default canonical)
- `--prior-registry-path` (default canonical)
- `--search-budget-contract-path` (default canonical)
- `--window-checkpoint-contract-path` (default canonical)
- `--comparator-contract-path` (default canonical)

Default resolution rule:
- campaign mode may resolve defaults only from pinned repository canonical locations,
- no implicit local discovery fallback is allowed in campaign mode.

Search branch:
- `--selected-prior-band`
- `--selected-prior-source-id` (repeatable)
- `--axis-override key=value` (repeatable)
- `--off-prior-declaration-code` (required when outside prior band)

Execution scope:
- `--target-stage-depth {AB,CD,E,F}`
- `--stop-after-stage {A,B,C,D,E,F}`
- `--resume-from-root` (legal only under preflight parity checks listed in §5.2)
- `--campaign-conversion-code` (required when converting prior probe root to campaign mode)

Governance:
- `--expansion-step-index`
- `--prior-band-exit-reason-code`
- `--branch-parent-root`
- `--freeze-on-pass`
- `--rollback-target-root`

Validation/logging:
- `--run-audit` (default in campaign mode)
- `--skip-audit` (probe mode only; forbidden in campaign mode)
- `--emit-log-payload` (default in campaign mode)
- `--skip-log-payload` (probe mode only; forbidden in campaign mode)

### 6.3 Optional v2 subcommands

- `start`
- `advance`
- `widen`
- `freeze`
- `rollback`
- `audit`

---

## 7. Mode Semantics

### 7.1 Campaign mode (authoritative)

- full contract enforcement,
- full output-pack emission,
- audit-on by default,
- comparator minimum-set enforcement,
- search-budget governance decisions required,
- verdict-bearing and reconstructable.

### 7.2 Probe mode (diagnostic)

- allows partial stage execution for local checks,
- may skip full packaging,
- must emit explicit non-authoritative flags,
- verdict behavior is strict:
  - verdict rows are omitted, or
  - verdict rows are forced to `non_authoritative_probe_result`.
- must emit `campaign_conversion_required=true`,
- cannot be cited as campaign evidence without rerun in campaign mode.

Structural contamination guard:
- probe artifacts must remain in probe namespace and cannot be assembled as campaign-authoritative pack directly.
- campaign pack assembly must reject probe artifacts unless explicit conversion flow is requested and passes parity checks.

### 7.3 Probe-to-campaign conversion rule

Probe outputs may be converted to campaign lineage only when:
- rerun under `--mode campaign`,
- startup lineage + policy bundle + profile parity checks pass,
- and emitted verdict surfaces are recomputed under campaign contracts.

---

## 8. Search-Governance Invariants

The orchestrator must enforce:
- no widening beyond configured radius,
- no widening when stop triggers require deepen/rollback/freeze/close,
- no candidate promotion without comparator minimum set,
- no stage promotion with missing canonical windows/checkpoints,
- no truth override by visualization/projection surfaces,
- no silent branch abandonment (must emit exhausted/rollback/freeze/close state).

### 8.1 Agent guardrails

Agents may:
- propose branch parameters within contract bounds,
- execute governed campaigns through orchestrator entry points,
- return emitted artifacts and reason-coded outcomes.

Agents may not:
- invent evaluation rules,
- suppress negative-result retention,
- bypass stop-force rules,
- promote outcomes beyond emitted campaign verdict surfaces.

### 8.2 Default-Adoption Runbook (24B-10 Closure Surface)

Companion rule:
- use `24C` as the operator/agent-facing companion guide for all default-adoption workflows in this section.
- whenever this section changes, update `24C [LIVE]` in the same session and append `24D` trace.

#### Authoritative default command (campaign mode)

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24_default_campaign_r1 \
  --out-root outputs/p24/S100-p24-default-campaign-2026-04-01-r1 \
  --mode campaign \
  --target-stage-depth F \
  --row-id s213_cell1_execute_r1 \
  --allow-overwrite
```

#### Probe diagnostics command (non-authoritative)

```bash
./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id p24_probe_diagnostic_r1 \
  --out-root outputs/p24/S100-p24-probe-diagnostic-2026-04-01-r1 \
  --mode probe \
  --target-stage-depth AB \
  --row-id s213_cell1_execute_r1 \
  --run-audit \
  --emit-log-payload \
  --allow-overwrite
```

#### Probe-to-campaign conversion workflow (required rerun)

Required sequence:
1. run probe branch (diagnostic only),
2. rerun under `--mode campaign`,
3. include `--resume-from-root <probe_root>` with `--campaign-conversion-code probe_to_campaign_rerun`,
4. require parity checks (`startup`, `policy-bundle hash`, `profile`, lineage) to pass,
5. treat only rerun campaign outputs as authoritative evidence.

Direct promotion is forbidden:
- probe outputs must not be relabeled as campaign evidence without rerun.

#### Migration note from manual runner chains

Legacy/manual chain runners remain available for diagnostics and local stage debugging:
- `experiments/scripts/run_p24_campaign_from_p23.sh`
- direct stage runners (`p24_stage_ab_*`, `p24_stage_cd_*`, `p24_stage_e_*`, `p24_stage_f_*`).

Authoritative usage requirement:
- default scientific usage must enter through `run_p24_governed_campaign.py` in campaign mode.
- manual chains are probe-only unless results are rerun under governed campaign mode.

---

## 9. Full Implementation Plan

## **Step 24B-1 — Contract Binding and Interface Freeze**

Deliverables:
- lock all orchestrator input/output surfaces to existing P24 contracts,
- define exact ownership map for startup, stage, verdict, governance, comparator, and logging fields,
- publish orchestrator schema map in this document.

Acceptance:
- no field required by orchestrator lacks contract owner,
- no orchestrator-derived field conflicts with existing stage/verdict schemas.

## **Step 24B-2 — Orchestrator Skeleton (One-Shot Campaign)**

Deliverables:
- create `run_p24_governed_campaign.py`,
- implement argument parsing and canonical path resolution,
- create campaign root and startup snapshot emission,
- emit `p24_campaign_stage_execution_plan_v1.json` before stage execution.

Acceptance:
- script runs with `--mode campaign` and `--mode probe`,
- emits preflight report stub and campaign metadata skeleton.

## **Step 24B-3 — Strict Preflight Engine**

Deliverables:
- startup/tier/root/hash parity checks,
- prior-band/off-prior legality checks,
- budget legality checks,
- comparator package satisfiability checks,
- canonical window/horizon checks,
- strict `resume-from-root` legality checks.

Acceptance:
- invalid inputs fail closed with reason-coded preflight report,
- blocked campaigns still emit summary + manifest in blocked state,
- campaign completion status is emitted as `failed_preflight` when preflight blocks execution.

## **Step 24B-4 — Stage Routing and Handoff Enforcement**

Deliverables:
- route A/B -> C/D -> E -> F in order with eligibility gates,
- enforce decision-surface handoffs (especially E->F),
- enforce ceiling discipline per stage depth,
- explicitly classify paired-runner out-of-scope byproduct rows at campaign scope (non-authoritative for progression/ladder semantics).

Acceptance:
- no stage executes without required upstream surfaces,
- no ladder overreach above permitted stage ceiling,
- stop/depth-truncated campaign semantics remain authoritative even when paired-runner local artifacts include extra stage rows.

## **Step 24B-5 — Governance Action Engine**

Deliverables:
- integrate search-budget governor decisions in orchestrator loop,
- emit expansion trace, branch summary, and next expansion context,
- enforce stop-force action compatibility.

Acceptance:
- widen/rollback/freeze/close are machine-auditable from artifacts,
- no silent continue under triggered stop conditions.

## **Step 24B-6 — Output-Pack Assembler**

Deliverables:
- canonical output verification (required files and digests),
- campaign summary/manifest reconciliation,
- missing-artifact fail-closed reporting,
- blocked-state minimal-pack emission,
- campaign-mode in-band schema validation with fail-closed block when schema checks cannot execute or do not pass.

Acceptance:
- campaign mode never exits green with incomplete canonical pack,
- campaign mode schema status is authoritative (`pass|fail`), not environment-dependent `not_checked`.

## **Step 24B-7 — Audit and Log Integration**

Deliverables:
- hook schema/parity/last-mile audits,
- emit `24D`-ready log payload with command lineage and artifact paths.

Acceptance:
- campaign mode defaults to audit-on,
- log payload is sufficient for append-only 24D entry.

## **Step 24B-8 — Probe Mode Guardrails**

Deliverables:
- explicit probe-only flags across summary/manifest,
- omit verdict rows or force `non_authoritative_probe_result` in probe mode,
- emit rerun-needed marker for campaign conversion.

Acceptance:
- probe outputs cannot be mistaken for authoritative campaign evidence.

## **Step 24B-9 — Conformance Test Matrix**

Deliverables:
- positive campaign tests across adapt3/adapt50 roots,
- negative tests for hash mismatch, missing comparators, invalid prior band, unavailable windows,
- replay tests for deterministic governance outputs.

Acceptance:
- matrix report all-pass on required tests,
- failures provide deterministic reason-code surfaces.

## **Step 24B-10 — Default Adoption and Documentation Closure**

Deliverables:
- update docs/runbooks so governed campaign orchestrator is default P24 entry point,
- keep direct runner calls documented as probe-only diagnostics,
- add migration notes from manual runner chains.

Acceptance:
- repository docs describe campaign orchestration as default P24 usage,
- operators/agents have one authoritative entry point.

---

## 10. Full Implementation Checklist

### 10.0 Implementation Protocol (24C Companion Required)

Before marking any Step-10 item complete:
- update `24C` `[LIVE]` sections with only executed/observed implementation facts from that step,
- keep `24C` `[GUIDE]` lightweight unless stabilized behavior is confirmed,
- append one `24D` session entry linking:
  - implemented files,
  - executed commands,
  - emitted artifact paths,
  - and `24C` `[LIVE]` delta.

Completion guard:
- no Step-10 checkbox may be closed without a matching `24C` `[LIVE]` update and `24D` trace.

### 10.1 Baseline Prerequisites (already present)

- [x] P24 contracts and policy bundle exist (`24A` Step 2 complete).
- [x] Stage runners A/B/C/D/E/F exist with contract-first baseline.
- [x] Search-budget governor exists and emits trace/summary/context artifacts.
- [x] Integrated shell wrapper exists (`run_p24_campaign_from_p23.sh`) and runs end-to-end baseline campaign.

### 10.2 Step 24B-1 Contract Binding

- [x] Create orchestrator interface map artifact:
  - inputs,
  - outputs,
  - owner contract per field.
- [x] Pin orchestrator-specific policy id in `p24_policy_ids_v1.json`.
- [x] Add schema for orchestrator preflight report (`p24_campaign_preflight_report_schema_v1.json`).
- [x] Add schema for stage execution plan artifact (`p24_campaign_stage_execution_plan_schema_v1.json`).
- [x] Pin canonical governance action + branch-status enums in orchestrator docs/schemas without synonyms.
- [x] Add explicit blocked/exhausted/frozen semantics to campaign schema docs.
- [x] Add orchestrator write-authority rule to campaign contract docs/schemas.
- [x] Add campaign completion status enum (`completed|blocked|partial|failed_preflight`) to campaign summary schema.

### 10.3 Step 24B-2 Skeleton

- [x] Add `experiments/scripts/run_p24_governed_campaign.py`.
- [x] Implement CLI parsing with campaign/probe modes.
- [x] Emit startup snapshot + normalized campaign metadata.
- [x] Emit `p24_campaign_stage_execution_plan_v1.json` before runner routing.

### 10.4 Step 24B-3 Preflight

- [x] Validate startup packet + tier + roots + bundle hash parity.
- [x] Validate prior-band/off-prior rules.
- [x] Validate search-budget expansion legality.
- [x] Validate comparator package satisfiability.
- [x] Validate horizon/window/checkpoint compatibility.
- [x] Validate `resume-from-root` legality and probe-to-campaign conversion constraints.
- [x] Enforce no-silent-defaults rule for canonical contract-path resolution in campaign mode.
- [x] Emit reason-coded fail-closed preflight output.

### 10.5 Step 24B-4 Stage Routing

- [x] Route stage execution by target depth and eligibility.
- [x] Enforce E->F handoff via redistribution decision rows only.
- [x] Enforce ladder ceiling by stage depth.
- [x] Fail closed on missing upstream surfaces.
- [x] Emit `campaign_completion_status=partial` when requested depth is not reached but campaign remains execution-correct.
- [x] Emit explicit campaign-scope reached-stage and paired-runner byproduct classification fields so out-of-scope local rows cannot be misread as reached-stage advancement.

### 10.6 Step 24B-5 Governance Engine

- [x] Integrate governor action decision after stage blocks.
- [x] Emit branch governance trace rows in orchestrator root.
- [x] Emit branch status transitions (`active`, `rollback_pending`, `band_frozen_for_deepening`, `branch_exhausted`).
- [x] Enforce stop-force action compatibility.

### 10.7 Step 24B-6 Output Pack

- [x] Verify canonical files exist and schema-validate.
- [x] Emit output completeness report with missing-path reason codes.
- [x] Emit deterministic `file_hashes.sha256` at campaign root.
- [x] Enforce blocked-state minimal output pack emission.
- [x] Enforce campaign-mode schema-validation fail-close (`SCHEMA_VALIDATION_FAILED`) when in-band schema checks are unavailable or fail.

### 10.8 Step 24B-7 Audit/Log

- [x] Default campaign mode to run schema/parity/last-mile audit.
- [x] Emit append-ready 24D session payload.
- [x] Include command lineage and artifact list in payload.
- [x] Include governance-action/status timeline in log payload.
- [x] Include natural-vs-synthetic evidence labeling parity check in campaign summary/report outputs.

### 10.9 Step 24B-8 Probe Mode

- [x] Emit probe-mode non-authoritative flag in summary/manifest/verdict.
- [x] Block authoritative ladder claims in probe mode.
- [x] Emit rerun-under-campaign required marker.
- [x] Omit verdict rows or force `non_authoritative_probe_result`.
- [x] Omit stage-authoritative campaign summary/manifest/verdict byproduct files from probe campaign-pack `output_files` surfaces.

### 10.10 Step 24B-9 Conformance Matrix

- [x] Add orchestrator conformance runner script.
- [x] Add matrix report artifact (`p24_governed_campaign_conformance_report_v1.json`).
- [x] Include positive and fail-closed negative cases.
- [x] Confirm deterministic replay parity.

### 10.11 Step 24B-10 Default Adoption

- [x] Update P24 docs to name orchestrator as default entry point.
- [x] Update runbook examples to use orchestrator first.
- [x] Add agent-usage guardrails referencing governed campaigns.
- [x] Document probe-to-campaign conversion workflow.

### 10.12 Closeout Acceptance

- [x] Authoritative P24 exploration can be run through a single governed entry point.
- [x] Branch widening/stop/rollback/freeze decisions are fully artifact-auditable.
- [x] Direct stage-runner usage is clearly documented as probe-only unless campaign-rerun.
- [x] New collaborator can reproduce one governed campaign end-to-end from docs only.
- [x] New collaborator reproduces the same blocked/pass outcome and canonical output pack on one referenced root family.
- [x] Campaign outputs include `campaign_completion_status` with deterministic semantics across completed/blocked/partial/preflight-failed runs (manifest-side normalization to `partial_fail_closed` for `blocked|partial` remains explicit and stable).

---

## 11. 24B Acceptance Statement

Paper-24B closes when:
- governed campaign orchestration is the documented and operational default for P24,
- orchestration remains thin (no duplicate scientific logic),
- campaign governance is bounded, logged, and reconstructable,
- campaign outputs stay explore-only, fail-closed, and non-promotional,
- and one docs-only reproduction run matches blocked/pass state + canonical pack on a referenced root family.

### 11.1 Integrated Closeout Gate (S088)

`24B` development closeout is validated by a single integrated acceptance bundle:

- root:
  - `outputs/p24/S088-p24b-acceptance-closeout-2026-04-01-r1`
- report:
  - `reports/p24_24b_acceptance_closeout_report_v1.json`
- required proof targets:
  - repo-surface default/operational audit,
  - thin-orchestrator closure audit,
  - bounded-governance reconstruction drill,
  - outcome-class completion sweep (`completed|blocked|partial|failed_preflight`),
  - docs-only reproduction + same-root-family blocked/pass canonical-pack parity,
  - completion-guard parity (`24C [LIVE]` + `24D` trace).

Closeout condition:
- report `all_pass=true`.
