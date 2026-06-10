# 21F - Phenomenology Experiments Log

Purpose:

* Canonical evidence log for P21E phenomenology experiments.
* Enforce ordered experiment discipline: proposal -> proposal validation -> execution + interpretation -> result validation.
* Preserve explore-only semantics and deterministic evidence packaging.

Scope:

* Applies to all Stage A/B/C experiment packets under `outputs/p21e/...`.
* Complements `21E-PehnomenonolgyExperiments.md` execution plan.

## Mandatory lifecycle (fail-closed)

For every experiment `E-###`, the following sequence is required:

1. **Proposal**
   - hypothesis/scope, fixed controls, target knobs, expected observables, stop/fail criteria.
2. **Proposal validation (or iteration)**
   - approval or required changes; if changed, log revised proposal before execution.
3. **Execution + basic interpretation + full evidence log**
   - exact commands, output roots, key outcomes, provisional interpretation, reversals/failures.
4. **Result validation log**
   - deterministic checks, artifact completeness checks, semantic/provenance checks, pass/fail verdict.
5. **Advance rule**
   - no next experiment starts until step 4 is logged for the current experiment.

## Entry format (required)

Use one top-level section per experiment:

`## Experiment E-### - <short title> (<YYYY-MM-DD>)`

Then include exactly these subsections:

### 1) Proposal

* Goal/hypothesis:
* Iteration context (`I*` from 21E):
* Envelope/cells/windows:
* Knob plan (defaults + deltas):
* Expected informative outcomes:
* Fail-closed boundaries:

### 2) Proposal Validation (or Iteration)

* Validation status: `approved | revision_required`
* Review notes:
* Revisions applied (if any):
* Execution authorization: `yes | no`

### 3) Execution + Basic Interpretation

* Exact commands:
* Output roots:
* Manifest paths:
* Key outcomes:
* Basic interpretation (explore-only wording):
* Failed attempt / reversal (mandatory if any):

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection):
* Artifact completeness check:
* Provenance/semantic guard check:
* Control/shift behavior check (when applicable):
* Validation verdict: `pass | fail`
* Validation notes:

### 5) Promotion / Next Step Decision

* Decision: `promote | hold | reject`
* Rationale:
* Next allowed action:

## Experiment index

| Experiment ID | Stage | Status | Decision | Primary root | Validation |
| --- | --- | --- | --- | --- | --- |
| E-000 | I0 governance | complete | promote | protocol-only | pass |
| E-001 | I0/I1 | complete | promote | `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1` | pass |
| E-002 | I2 | complete | promote | `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1` | pass |
| E-003 | I3 | complete | promote | `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1` | pass |
| E-004 | I4 | complete | promote | `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1` | pass |
| E-005 | I5 | complete | promote | `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1` | pass |
| E-006 | I6 | complete | promote | `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1` | pass |
| E-007 | I7 | complete | promote | `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1` | pass |
| E-008 | I8 | complete | promote | `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1` | pass |
| E-009 | I9 | complete | promote | `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1` | pass |
| E-010 | I9 follow-up | complete | hold | `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2` | pass |
| E-011 | I10 diagnostics | complete | promote | analysis-only (sources: `S71`, `S79`, `S84`) | pass |
| E-012 | I10 diagnostics follow-up | complete | promote | `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1` | pass |
| E-013 | I10 report addendum | complete | promote | `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1` | pass |
| E-014 | I11 instrumentation | complete | promote | `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1` | pass |
| E-015 | I12 interpretation audit | complete | promote | `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2` | pass |
| E-016 | I16 | complete | promote | `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1` | pass |
| E-017 | I17 | complete | promote | `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2` | pass |
| E-018 | I18 | complete | promote | `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1` | pass |

## Session bootstrap entry

## Experiment E-000 - 21F protocol bootstrap (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Establish canonical evidence log protocol for all P21E experiments.
* Iteration context (`I*` from 21E): `I0` preparatory governance.
* Envelope/cells/windows: Not applicable (protocol-only).
* Knob plan (defaults + deltas): Not applicable (protocol-only).
* Expected informative outcomes: A fail-closed logging workflow that prevents unvalidated progression.
* Fail-closed boundaries: No experiment advances without result-validation entry.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes: User requested 21F as canonical evidence tracker and explicit ordered lifecycle.
* Revisions applied (if any): None.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * create `experiments/papers/21F-PhenomenologyExperiments-Log.md`
  * update `experiments/papers/21E-PehnomenonolgyExperiments.md` to reference 21F protocol
* Output roots: Not applicable (documentation/protocol initialization).
* Manifest paths: Not applicable.
* Key outcomes: 21F created with mandatory lifecycle and required per-experiment template.
* Basic interpretation (explore-only wording): Governance hardening complete; runtime claims unchanged.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (no runtime packet).
* Artifact completeness check: `pass` (21F exists with full lifecycle/template and bootstrap entry).
* Provenance/semantic guard check: `pass` (explicit explore-only framing; no promotion language).
* Control/shift behavior check (when applicable): Not applicable.
* Validation verdict: `pass`
* Validation notes: Protocol is ready for `E-001` run proposals.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: Evidence protocol is now in place and can govern I0/I1 experiment execution.
* Next allowed action: Open `E-001` proposal entry before any runtime execution.

## Experiment E-001 - I0/I1 Contract Lock and Baseline Envelope Re-Anchor (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Re-anchor P21E on the locked dt-drop envelope and produce deterministic baseline packets (`cell1`, `cell4`) that satisfy Stage-A promotion prerequisites without changing semantics.
* Iteration context (`I*` from 21E): `I0` + `I1`.
* Envelope/cells/windows:
  * Authoritative dt source: hook-stream `post_core_pre_closure.dt`.
  * Envelope lock: `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * `cell1` windows: dip `[500,600]`, control `[300,400]`, shift `[600,700]`.
  * `cell4` windows: dip `[400,500]`, control `[250,350]`, shift `[500,600]`.
* Knob plan (defaults + deltas):
  * `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.05`
  * `--spark-softness 0.08`
  * `--spark-threshold-base 0.5`
  * `--spark-threshold-closure-slope 0.35`
  * No parameter sweeps in E-001.
* Expected informative outcomes:
  * Baseline dip behavior visible in dip windows for both cells.
  * Control and shift windows remain negative.
  * Required Stage-A minimum artifacts present per run: hook stream, dip/control/shift summaries, run summary with spark provenance, compact Section-5 Level-A summary, manifest.
  * Deterministic rerun projection `r1 -> r2` yields semantic no-diff.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No threshold/policy changes in this experiment.
  * CUDA-only for real simulation packets; no heavy CPU fallback.
  * CUDA execution is outside sandbox, so escalated execution approval is required before running heavy packets.
  * No next experiment starts before E-001 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes: Fresh-session lock check completed: envelope lock, window anchors, Stage-A minimum artifacts, and deterministic projection fields are explicitly encoded in I0 contract outputs.
* Revisions applied (if any): Added I0 contract artifacts requirement to execution preconditions (`sweep contract`, `triage/promotion policy`, `deterministic projection contract`) under immutable `outputs/p21e/Sxx-...-YYYY-MM-DD-rN` roots with per-root manifest.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * I0 contracts + local manifest:
    * create `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_stagea_sweep_contract_v1.{json,md}`
    * create `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_stagea_triage_promotion_policy_v1.{json,md}`
    * create `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_deterministic_projection_contract_v1.{json,md}`
    * write local root manifest `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/p21e_root_manifest_v1.json`
  * I1 baseline packets (escalated CUDA, locked envelope, single heavy packet at a time):
    * run `simulation-v21-cuda.py` for `cell1` + `cell4` under root `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1`
    * rerun identical packet under root `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2`
    * both runs used: `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.05`, `--spark-softness 0.08`, `--spark-threshold-base 0.5`, `--spark-threshold-closure-slope 0.35`, `--homeostat-mode domain`, `--homeostat-target A_active`, `--homeostat-setpoint VALUE`, `--homeostat-gain 0.0005`, `--homeostat-cap 0.02`, `--homeostat-ema-gamma 0.02`, `--homeostat-source-balance global`, `--homeostat-source-shape mask_high`, `--closure-mode soft`, `--domain-mode adaptive`, `--nonlocal-mode on`, `--domain-adapt-interval 3`
  * Per-run artifacts:
    * `v20_dt_collapse_lens.py analyze-range` for dip/control/shift windows on both cells
    * `v21_section5_levela_diagnostics.py build-report` on both hook streams
    * run-summary extraction to `v21_run_summary_with_spark_provenance_v1.{json,md}` for both cells
    * `v21_dt_collapse_routeb_evaluability.py build-report` per baseline root
    * baseline packet summary `p21e_stagea_baseline_packet_summary_v1.{json,md}` per baseline root
    * local root manifests `p21e_root_manifest_v1.json` for both baseline roots
  * Determinism audit:
    * `v21_final_determinism_audit.py` over 12 `r1/r2` pairs into `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1`
    * with declared projection `v21_determinism_projection_v1` and volatile-key drop list from the I0 projection contract
* Output roots:
  * `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1`
  * `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1`
  * `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2`
  * `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1`
* Per-cell packet identifiers (under shared I1 roots):
  * `r1/cell1`: run dir `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/cell1`, hook `simulation-v21-cuda-seed-1-1773219674-45946.jsonl`
  * `r1/cell4`: run dir `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/cell4`, hook `simulation-v21-cuda-seed-1-1773219720-46555.jsonl`
  * `r2/cell1`: run dir `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2/cell1`, hook `simulation-v21-cuda-seed-1-1773219922-48603.jsonl`
  * `r2/cell4`: run dir `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2/cell4`, hook `simulation-v21-cuda-seed-1-1773219966-49236.jsonl`
* Manifest paths:
  * `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2/p21e_root_manifest_v1.json`
  * `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1/p21e_root_manifest_v1.json`
* Key outcomes:
  * Baseline windows match anchors for both runs (`cell1 first_dip_step=549`, `cell4 first_dip_step=429`).
  * Control and shift windows remained negative for both cells in both runs.
  * Route-B evaluability key findings are all positive (`timeshift_falsification_pass=true`).
  * Required Stage-A minimum artifacts were emitted for both baseline roots (hook stream, dip/control/shift summaries, run summary with spark provenance, Section-5 Level-A report, root manifest).
  * Determinism audit passed (`all_pairs_semantic_no_volatile_diff_hard_check_pass=true`, `pair_count=12`).
* Basic interpretation (explore-only wording): E-001 re-anchors the locked dt-drop envelope and validates deterministic baseline packet reproducibility across `r1/r2`; this is operational envelope evidence only, not claim-lane promotion.
* Failed attempt / reversal (mandatory if any):
  * Initial manifest attempt with `v21_output_hygiene.py write-manifest` failed because tool enforces `outputs/v21-*` or `outputs/S*/v21-*` roots.
  * Reversal: switched to explicit local manifest schema `p21e_output_manifest_v1` for `outputs/p21e/...` roots; no runtime envelope/threshold/policy semantics were changed.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): `pass` via `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1/reports/v21_final_determinism_audit_v1.json` (`all_pass=true`, `failing_pairs=[]`, `pair_count=12`).
* Artifact completeness check: `pass` for both baseline roots (`r1`/`r2`) and I0/I1 manifests.
* Provenance/semantic guard check: `pass` (`sim_device=cuda`, locked envelope and spark knobs preserved, explore-only wording preserved).
* Control/shift behavior check (when applicable): `pass` (`cell1` control/shift negative; `cell4` control/shift negative; Route-B `timeshift_falsification_pass=true`).
* Validated contract/policy ids:
  * `promotion_policy_id = p21e_stagea_triage_promotion_policy_v1`
  * `projection_contract_id = p21e_deterministic_projection_contract_v1`
  * `projection_id = v21_determinism_projection_v1`
* Validation verdict: `pass`
* Validation notes: E-001 lifecycle is fully closed; deterministic baseline re-anchor completed under locked envelope with fail-closed evidence.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I0 contract lock and I1 deterministic baseline packet evidence are complete and validated.
* Next allowed action: Open next experiment (`E-002`) for `I2` Stage-A sweep (`cell1` 3x3 grid) under the locked envelope and mandatory 21F lifecycle.

## Experiment E-002 - I2 Stage-A Sweep 1 Grid (cell1) Under Locked Envelope (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Map `cell1` Stage-A sensitivity surface on the locked dt-drop envelope using the I2 3x3 grid and produce triage-ready, screening-grade explore-only evidence.
* Iteration context (`I*` from 21E): `I2`.
* Envelope/cells/windows:
  * Authoritative dt source: hook-stream `post_core_pre_closure.dt`.
  * Envelope lock: `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * Cell scope: `cell1` only (`outputs/landscapes/cell-1-nx512/init_field.npz`, key `C0`).
  * `cell1` windows: dip `[500,600]`, control `[300,400]`, shift `[600,700]`.
* Knob plan (defaults + deltas):
  * Sweep axis A (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`): `[0.0, 0.05, 0.10]`
  * Sweep axis B (`--spark-threshold-base`): `[0.45, 0.50, 0.55]`
  * Fixed knobs: `--spark-softness 0.08`, `--spark-threshold-closure-slope 0.35`
  * Total planned packets: `9` (single-run per grid point for E-002 scope).
* Packet/root structure:
  * Experiment root: `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1`.
  * Nine deterministic child packet roots (one per grid point), encoded by force-scale / threshold-base pair.
  * Row-id encoding lock:
    * `fs0p00` = `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.00`
    * `fs0p05` = `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.05`
    * `fs0p10` = `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.10`
    * `tb0p45` = `--spark-threshold-base 0.45`
    * `tb0p50` = `--spark-threshold-base 0.50`
    * `tb0p55` = `--spark-threshold-base 0.55`
  * Example child ids: `cell1-fs0p00-tb0p45`, `cell1-fs0p05-tb0p50`, `cell1-fs0p10-tb0p55`.
* Expected informative outcomes:
  * All 9 rows emit mandatory per-row Stage-A artifacts:
    * hook stream with authoritative `post_core_pre_closure.dt`,
    * dip/control/shift outputs for locked `cell1` windows,
    * `v21_run_summary_with_spark_provenance_v1.{json,md}`,
    * compact Section-5 Level-A report,
    * `stageA_summary.json`,
    * `matrix_row.json`,
    * per-row local manifest.
  * Experiment root emits mandatory experiment-level artifacts:
    * experiment-level root manifest,
    * assembled grid matrix report,
    * triage-ready row table,
    * artifact completeness report.
  * Each row emits locked-window dip/control/shift summaries directly comparable to E-001.
  * Each row emits `first_dip_step` and `dip_step_delta_vs_baseline` relative to E-001 `cell1` baseline anchor `549`.
  * Each row emits dip magnitude and dip-magnitude delta versus E-001 baseline anchor using canonical dt-collapse lens metric.
  * Rows with weak locked-window signal but displacement evidence are retained as potential `ambiguous` candidates (not auto-rejected).
  * E-002 output is sufficient to support later I4 label assignment (labels not assigned inside E-002): `dt-uninformative`, `spark-sensitive only`, `dt-informative only`, `joint-promising`, `ambiguous`, `unstable`.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No threshold/policy-id changes outside declared sweep axes.
  * CUDA-only for real simulation packets; no heavy CPU fallback.
  * Heavy packets run sequentially unless explicit safe isolation is declared.
  * E-002 is screening-only single-run Stage-A: no per-row `r1/r2` determinism certification is required in this experiment.
  * Determinism reruns are deferred to later experiments for promoted rows, ambiguous rows, or rows with suspicious artifact/semantic inconsistency.
  * No next experiment starts before E-002 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Grid scope and locked-envelope posture are accepted.
  * Locked baseline windows remain authoritative for Stage-A comparison.
  * Proposal is revised to add baseline-relative dip drift and dip-magnitude checks as secondary dt-screening outputs.
  * E-002 remains a single-run screening experiment and does not introduce adaptive-window semantics.
* Revisions applied (if any):
  * Added experiment root `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1` with deterministic child row ids encoded by force-scale / threshold-base pairs.
  * Added mandatory per-row Stage-A artifact set: hook stream, dip/control/shift summaries, run summary with spark provenance, compact Section-5 Level-A summary, `stageA_summary.json`, `matrix_row.json`, and per-row manifest.
  * Added per-row `first_dip_step` and `dip_step_delta_vs_baseline` relative to E-001 `cell1` baseline anchor `549`.
  * Added per-row dip-magnitude comparison against E-001 baseline using canonical dt-collapse lens metric `dt_collapse_ratio_baseline_over_min`.
  * Added validation requirement that dip localization presence/absence in locked window is explicitly recorded for every row (`missing_in_locked_window` marker).
  * Added explicit deferred rerun rule: no row-level `r1/r2` requirement in E-002; reruns reserved for promoted, ambiguous, or semantically suspect rows in later experiments.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * Execute 9-point grid sequentially on CUDA under root `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1` using fixed envelope and per-row knobs.
  * For each row:
    * run `simulation-v21-cuda.py` with fixed envelope and row-specific (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`, `--spark-threshold-base`) pair,
    * run `v20_dt_collapse_lens.py analyze-range` for dip/control/shift windows,
    * run `v21_section5_levela_diagnostics.py build-report`,
    * emit `v21_run_summary_with_spark_provenance_v1.{json,md}`,
    * emit `stageA_summary.json` (`dt_secondary_screening`) and `matrix_row.json` (`dt`) including:
      * `first_dip_step`,
      * `dip_step_delta_vs_baseline`,
      * `dip_magnitude`,
      * `dip_magnitude_delta_vs_baseline`,
      * optional `dip_magnitude_ratio_vs_baseline`,
      * explicit `missing_in_locked_window`,
      * `adaptive_window_semantics_used=false`,
    * emit per-row `p21e_row_manifest_v1.json`.
  * Assemble experiment-level artifacts:
    * `p21e_i2_cell1_grid_matrix_v1.{json,md}`,
    * `p21e_i2_cell1_triage_ready_table_v1.{json,csv}`,
    * `p21e_i2_cell1_artifact_completeness_v1.{json,md}`,
    * experiment root manifest `p21e_root_manifest_v1.json`.
* Output roots:
  * Experiment root: `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1`
  * Child row roots:
    * `cell1-fs0p00-tb0p45`
    * `cell1-fs0p00-tb0p50`
    * `cell1-fs0p00-tb0p55`
    * `cell1-fs0p05-tb0p45`
    * `cell1-fs0p05-tb0p50`
    * `cell1-fs0p05-tb0p55`
    * `cell1-fs0p10-tb0p45`
    * `cell1-fs0p10-tb0p50`
    * `cell1-fs0p10-tb0p55`
* Manifest paths:
  * Experiment root manifest: `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/p21e_root_manifest_v1.json`
  * Per-row manifests: `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/cell1-fs*/p21e_row_manifest_v1.json` (`9` rows).
* Key outcomes:
  * All `9/9` rows executed on CUDA and emitted mandatory per-row artifact sets.
  * Experiment-level completeness report passed (`all_pass=true`, `row_count_observed=9`, `row_count_expected=9`).
  * `9/9` rows are `windows_informative=true` under locked dip/control/shift checks.
  * Dip first-step pattern across force-scale groups:
    * `fs0p00`: first dip `546`,
    * `fs0p05`: first dip `549`,
    * `fs0p10`: first dip `552`.
  * Per-threshold-base effects were stable within each force-scale group in this screening pass.
  * Baseline-relative secondary screening fields are now present for all rows using canonical dt-collapse lens metric (`dt_collapse_ratio_baseline_over_min`).
* Basic interpretation (explore-only wording): E-002 successfully produced a complete Stage-A screening matrix for `cell1` under locked envelope semantics; this is triage-support evidence and not a claim-lane promotion or per-row determinism certification step.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Deferred by approved E-002 screening policy (single-run Stage-A); no per-row `r1/r2` certification required in this experiment.
* Artifact completeness check: `pass` via `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json` (`all_pass=true`, `9/9` rows complete).
* Provenance/semantic guard check: `pass` (`9/9` rows use authoritative hook stream source and Level-A hard checks pass; run-summary provenance reports `sim_device=cuda`).
* Control/shift behavior check (when applicable): `pass` (`9/9` rows keep control/shift windows negative while dip windows remain informative).
* Dip localization check: `pass` (`dip_localization_recorded_for_all_rows=true`).
* Dip-step drift recording check: `pass` (`dip_step_drift_recorded_for_all_rows=true`).
* Dip-magnitude baseline-comparison check: `pass` (`dip_magnitude_recorded_for_all_rows=true`).
* Missing-dip explicit-marking check: `pass` (`missing_in_locked_window_recorded_for_all_rows=true`).
* Interesting screening summary (explore-only, recorded from matrix rows):
  * Baseline anchors (`E-001 cell1`): `first_dip_step=549`, `dip_magnitude=12.056138515447504` (`dt_collapse_ratio_baseline_over_min`).
  * `force_scale=0.00` (`tb=0.45/0.50/0.55`): `first_dip_step=546` (`delta=-3`), `dip_magnitude=10.273248354572718`, `dip_magnitude_delta_vs_baseline=-1.7828901608747856`, `ratio=0.8521176445849248`.
  * `force_scale=0.05` (`tb=0.45/0.50/0.55`): `first_dip_step=549` (`delta=0`), `dip_magnitude=12.056138515447504`, `dip_magnitude_delta_vs_baseline=0.0`, `ratio=1.0`.
  * `force_scale=0.10` (`tb=0.45/0.50/0.55`): `first_dip_step=552` (`delta=+3`), `dip_magnitude=10.815035502093561`, `dip_magnitude_delta_vs_baseline=-1.2411030133539427`, `ratio=0.8970563409035389`.
  * `missing_in_locked_window=false` for all `9/9` rows.
* Validated contract/policy ids:
  * `grid_matrix_policy_id = p21e_i2_cell1_grid_matrix_policy_v1`
  * `triage_table_policy_id = p21e_i2_cell1_triage_ready_table_policy_v1`
  * `artifact_completeness_policy_id = p21e_i2_cell1_artifact_completeness_policy_v1`
  * `row_manifest_policy_id = p21e_row_manifest_policy_v1`
* Validation verdict: `pass`
* Validation notes:
  * E-002 screening contract is satisfied and lifecycle is closed; deferred rerun policy remains active for later promoted/ambiguous/suspect rows.
  * Validation interpretation (explore-only):
    * In this locked `cell1` Stage-A pass, separation is dominated by `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE` while `--spark-threshold-base` is minimally separating inside each force-scale band.
    * `force_scale=0.05` preserves baseline dip location and magnitude (`delta_step=0`, `delta_magnitude=0.0`), while `0.00` and `0.10` both weaken dip magnitude with opposite dip-step shifts (`-3` and `+3`).
    * This is a ranking signal for staged exploration, not claim-lane evidence; the same unchanged grid should be executed for `cell4` in E-003 before any axis optimization.
  * Practical interpretation rule for downstream triage (labels still deferred outside E-002):
    * same window + small shift + stronger magnitude -> potentially more promising,
    * same window + small shift + weaker magnitude -> still comparable, likely weaker,
    * large shift but still visible -> interesting with cautious handling,
    * no dip in locked window but compensating nearby evidence -> retain as `ambiguous` candidate,
    * no dip and no compensating evidence -> `dt-uninformative` candidate.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I2 screening grid execution and result validation are complete with full artifact coverage and pass status; `cell1` shows clean Stage-A separation across force-scale groups with minimal threshold-base separation in this pass.
* Next allowed action: Open `E-003` for `I3` Stage-A Sweep 1 grid (`cell4`) under the same locked envelope and lifecycle.

## Experiment E-003 - I3 Stage-A Sweep 1 Grid (cell4) Under Locked Envelope (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Repeat the I2 Stage-A screening protocol on `cell4` with unchanged grid semantics to test whether the force-scale-dominant pattern observed on `cell1` is cell-specific or general under the same locked envelope.
* Iteration context (`I*` from 21E): `I3`.
* Envelope/cells/windows:
  * Authoritative dt source: hook-stream `post_core_pre_closure.dt`.
  * Envelope lock: `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * Cell scope: `cell4` only (`outputs/landscapes/cell-4-nx512/init_field.npz`, key `C0`).
  * `cell4` windows: dip `[400,500]`, control `[250,350]`, shift `[500,600]`.
* Knob plan (defaults + deltas):
  * Sweep axis A (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`): `[0.0, 0.05, 0.10]`
  * Sweep axis B (`--spark-threshold-base`): `[0.45, 0.50, 0.55]`
  * Fixed knobs: `--spark-softness 0.08`, `--spark-threshold-closure-slope 0.35`
  * Total planned packets: `9` (single-run per grid point for E-003 scope).
* Packet/root structure:
  * Experiment root: `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1`.
  * Nine deterministic child packet roots (one per grid point), encoded by force-scale / threshold-base pair.
  * Row-id encoding lock:
    * `fs0p00` = `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.00`
    * `fs0p05` = `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.05`
    * `fs0p10` = `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.10`
    * `tb0p45` = `--spark-threshold-base 0.45`
    * `tb0p50` = `--spark-threshold-base 0.50`
    * `tb0p55` = `--spark-threshold-base 0.55`
  * Example child ids: `cell4-fs0p00-tb0p45`, `cell4-fs0p05-tb0p50`, `cell4-fs0p10-tb0p55`.
* Expected informative outcomes:
  * All 9 rows emit mandatory per-row Stage-A artifacts:
    * hook stream with authoritative `post_core_pre_closure.dt`,
    * dip/control/shift outputs for locked `cell4` windows,
    * `v21_run_summary_with_spark_provenance_v1.{json,md}`,
    * compact Section-5 Level-A report,
    * `stageA_summary.json`,
    * `matrix_row.json`,
    * per-row local manifest.
  * Experiment root emits mandatory experiment-level artifacts:
    * experiment-level root manifest,
    * assembled grid matrix report,
    * triage-ready row table,
    * artifact completeness report.
  * Each row emits locked-window dip/control/shift summaries directly comparable to E-001.
  * Each row emits `first_dip_step` and `dip_step_delta_vs_baseline` relative to E-001 `cell4` baseline anchor `429`.
  * Each row emits dip magnitude and dip-magnitude delta versus E-001 `cell4` baseline anchor using canonical dt-collapse lens metric.
  * Rows with weak locked-window signal but displacement evidence are retained as potential `ambiguous` candidates (not auto-rejected).
  * E-003 output is sufficient to support later I4 label assignment (labels not assigned inside E-003): `dt-uninformative`, `spark-sensitive only`, `dt-informative only`, `joint-promising`, `ambiguous`, `unstable`.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No threshold/policy-id changes outside declared sweep axes.
  * CUDA-only for real simulation packets; no heavy CPU fallback.
  * Heavy packets run sequentially unless explicit safe isolation is declared.
  * E-003 is screening-only single-run Stage-A: no per-row `r1/r2` determinism certification is required in this experiment.
  * Determinism reruns are deferred to later experiments for promoted rows, ambiguous rows, or rows with suspicious artifact/semantic inconsistency.
  * No next experiment starts before E-003 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Grid scope and locked-envelope posture are accepted.
  * Locked baseline windows remain authoritative for Stage-A comparison.
  * E-003 mirrors E-002 screening semantics on `cell4` with baseline-relative dip drift and dip-magnitude checks as secondary dt-screening outputs.
  * E-003 remains a single-run screening experiment and does not introduce adaptive-window semantics.
* Revisions applied (if any):
  * Added experiment root `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1` with deterministic child row ids encoded by force-scale / threshold-base pairs.
  * Added mandatory per-row Stage-A artifact set: hook stream, dip/control/shift summaries, run summary with spark provenance, compact Section-5 Level-A summary, `stageA_summary.json`, `matrix_row.json`, and per-row manifest.
  * Added per-row `first_dip_step` and `dip_step_delta_vs_baseline` relative to E-001 `cell4` baseline anchor `429`.
  * Added per-row dip-magnitude comparison against E-001 baseline using canonical dt-collapse lens metric `dt_collapse_ratio_baseline_over_min`.
  * Added validation requirement that dip localization presence/absence in locked window is explicitly recorded for every row (`missing_in_locked_window` marker).
  * Added explicit deferred rerun rule: no row-level `r1/r2` requirement in E-003; reruns reserved for promoted, ambiguous, or semantically suspect rows in later experiments.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * Initial runtime attempt (escalated CUDA, sequential 9 rows) with fixed envelope and row-specific (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`, `--spark-threshold-base`) pair.
  * Corrected runtime attempt under `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1` (escalated CUDA, sequential 9 rows) with E-002-aligned runtime flags explicitly pinned:
    * `--operator-diagnostics --operator-diagnostics-interval 10`
    * `--domain-adapt-strength 0.30`
    * `--metric-blend 0.05`
    * `--k-iso-eps 0.001`
  * For each `S61` row:
    * run `simulation-v21-cuda.py` with fixed envelope and row-specific (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`, `--spark-threshold-base`) pair,
    * run `v20_dt_collapse_lens.py analyze-range` for dip/control/shift windows,
    * run `v21_section5_levela_diagnostics.py build-report`,
    * emit `v21_run_summary_with_spark_provenance_v1.{json,md}`,
    * emit `stageA_summary.json` (`dt_secondary_screening`) and `matrix_row.json` (`dt`) including:
      * `first_dip_step`,
      * `dip_step_delta_vs_baseline`,
      * `dip_magnitude`,
      * `dip_magnitude_delta_vs_baseline`,
      * optional `dip_magnitude_ratio_vs_baseline`,
      * explicit `missing_in_locked_window`,
      * `adaptive_window_semantics_used=false`,
    * emit per-row `p21e_row_manifest_v1.json`.
  * Assemble `S61` experiment-level artifacts:
    * `p21e_i3_cell4_grid_matrix_v1.{json,md}`,
    * `p21e_i3_cell4_triage_ready_table_v1.{json,csv}`,
    * `p21e_i3_cell4_artifact_completeness_v1.{json,md}`,
    * experiment root manifest `p21e_root_manifest_v1.json`.
* Output roots:
  * Validated root: `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1`
  * Child row roots (`S61`):
    * `cell4-fs0p00-tb0p45`
    * `cell4-fs0p00-tb0p50`
    * `cell4-fs0p00-tb0p55`
    * `cell4-fs0p05-tb0p45`
    * `cell4-fs0p05-tb0p50`
    * `cell4-fs0p05-tb0p55`
    * `cell4-fs0p10-tb0p45`
    * `cell4-fs0p10-tb0p50`
    * `cell4-fs0p10-tb0p55`
* Manifest paths:
  * Experiment root manifest: `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/p21e_root_manifest_v1.json`
  * Per-row manifests: `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/cell4-fs*/p21e_row_manifest_v1.json` (`9` rows).
* Key outcomes:
  * Corrected `S61` execution produced complete per-row and root-level artifacts for `9/9` rows.
  * `S61` completeness report passed (`all_pass=true`, `row_count_observed=9`, `row_count_expected=9`).
  * `9/9` rows are `windows_informative=true` under locked dip/control/shift checks.
  * Dip-step localization remained anchored at baseline for all rows:
    * all rows `first_dip_step=429`, `dip_step_delta_vs_baseline=0`.
  * Dip-magnitude separation across force-scale groups (threshold-base flat within groups):
    * `fs0p00`: `dip_magnitude=8.307921091698395`, `delta=-0.3802450497937233`, `ratio=0.9562341415206386`,
    * `fs0p05`: `dip_magnitude=8.688166141492118`, `delta=0.0`, `ratio=1.0`,
    * `fs0p10`: `dip_magnitude=8.203362623833623`, `delta=-0.48480351765849505`, `ratio=0.9441995572180398`.
* Basic interpretation (explore-only wording): E-003 produced a complete Stage-A screening matrix for `cell4` under locked envelope semantics; in this pass the dip-step anchor is stable while dip magnitude separates by force-scale with minimal threshold-base separation.
* Failed attempt / reversal (mandatory if any):
  * Initial attempt was reversed because runtime flags drifted from E-002 comparability settings (`domain_adapt_strength/operator_diagnostics/metric_blend/k_iso_eps` mismatch); packets were discarded and re-run under authoritative root `S61`.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Deferred by approved E-003 screening policy (single-run Stage-A); no per-row `r1/r2` certification required in this experiment.
* Artifact completeness check: `pass` via `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/reports/p21e_i3_cell4_artifact_completeness_v1.json` (`all_pass=true`, `9/9` rows complete).
* Provenance/semantic guard check: `pass` (`9/9` rows use authoritative hook stream source and Level-A hard checks pass; run-summary provenance reports `sim_device=cuda`).
* Control/shift behavior check (when applicable): `pass` (`9/9` rows keep control/shift windows negative while dip windows remain informative).
* Dip localization check: `pass` (`dip_localization_recorded_for_all_rows=true`).
* Dip-step drift recording check: `pass` (`dip_step_drift_recorded_for_all_rows=true`).
* Dip-magnitude baseline-comparison check: `pass` (`dip_magnitude_recorded_for_all_rows=true`).
* Missing-dip explicit-marking check: `pass` (`missing_in_locked_window_recorded_for_all_rows=true`).
* Interesting screening summary (explore-only, recorded from matrix rows):
  * Baseline anchors (`E-001 cell4`): `first_dip_step=429`, `dip_magnitude=8.688166141492118` (`dt_collapse_ratio_baseline_over_min`).
  * `force_scale=0.00` (`tb=0.45/0.50/0.55`): `first_dip_step=429` (`delta=0`), `dip_magnitude=8.307921091698395`, `dip_magnitude_delta_vs_baseline=-0.3802450497937233`, `ratio=0.9562341415206386`.
  * `force_scale=0.05` (`tb=0.45/0.50/0.55`): `first_dip_step=429` (`delta=0`), `dip_magnitude=8.688166141492118`, `dip_magnitude_delta_vs_baseline=0.0`, `ratio=1.0`.
  * `force_scale=0.10` (`tb=0.45/0.50/0.55`): `first_dip_step=429` (`delta=0`), `dip_magnitude=8.203362623833623`, `dip_magnitude_delta_vs_baseline=-0.48480351765849505`, `ratio=0.9441995572180398`.
  * `missing_in_locked_window=false` for all `9/9` rows.
* Validated contract/policy ids:
  * `grid_matrix_policy_id = p21e_i3_cell4_grid_matrix_policy_v1`
  * `triage_table_policy_id = p21e_i3_cell4_triage_ready_table_policy_v1`
  * `artifact_completeness_policy_id = p21e_i3_cell4_artifact_completeness_policy_v1`
  * `row_manifest_policy_id = p21e_row_manifest_policy_v1`
* Validation verdict: `pass`
* Validation notes:
  * E-003 screening contract is satisfied and lifecycle is closed; deferred rerun policy remains active for later promoted/ambiguous/suspect rows.
  * Axis-flatness guard check (pre-I4) passed: row-level `spark_threshold_base` values are distinct per packet (`0.45/0.50/0.55`), hook-stream hashes differ across rows, and matrix fields are sourced from per-row dt summaries (no projection/rounding collapse detected).
  * Validation interpretation (explore-only):
    * In this locked `cell4` Stage-A pass, dip-step localization remained stable at baseline (`429`) across all rows.
    * Separation is primarily in dip magnitude across force-scale groups, while `--spark-threshold-base` is minimally separating within each force-scale band.
    * `force_scale=0.05` reproduces baseline magnitude; `0.00` and `0.10` are weaker in this pass.
  * Practical interpretation rule for downstream triage (labels still deferred outside E-003):
    * same window + small shift + stronger magnitude -> potentially more promising,
    * same window + small shift + weaker magnitude -> still comparable, likely weaker,
    * large shift but still visible -> interesting with cautious handling,
    * no dip in locked window but compensating nearby evidence -> retain as `ambiguous` candidate,
    * no dip and no compensating evidence -> `dt-uninformative` candidate.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I3 screening grid execution and validation are complete; corrected authoritative packet `S61` preserves E-002 comparability settings and shows stable dip localization with force-scale-dependent magnitude separation across all 9 rows.
* Next allowed action: Open `E-004` for `I4` cross-cell Stage-A triage assembly using E-002 (`cell1`) and E-003 (`cell4`) matrices under explore-only semantics.

## Experiment E-004 - I4 Cross-Cell Stage-A Matrix + Triage Labeling (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Build a cross-cell Stage-A matrix from authoritative E-002/E-003 roots, assign explicit regime labels per run/region, and select a promotion set by declared rule (not ad hoc ranking).
* Iteration context (`I*` from 21E): `I4`.
* Envelope/cells/windows:
  * Source roots are locked to prior authoritative runs:
    * `cell1`: `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1`
    * `cell4`: `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1`
  * Locked windows remain authoritative for both cells (as defined in E-002/E-003 and baseline E-001 anchors).
* Knob plan (defaults + deltas):
  * No new runtime sweeps in E-004.
  * Inputs are the existing `3x3` grids on (`force_scale`, `spark_threshold_base`) from E-002/E-003.
  * Labeling includes explicit spark-material delta rule against per-cell baseline key `force_scale=0.05`, `spark_threshold_base=0.50`.
* Expected informative outcomes:
  * One run-level matrix row per run (`18` total) with explicit evidence columns and one assigned label from:
    * `dt-uninformative`
    * `spark-sensitive only`
    * `dt-informative only`
    * `joint P20/P21 promising`
    * `unstable / ambiguous`
  * One region-level matrix row per (`force_scale`, `spark_threshold_base`) pair (`9` total) with cross-cell evidence and one assigned label.
  * Promotion set selected by explicit minimum condition rule:
    * dt window informative,
    * control and shift negative,
    * at least one spark-sensitive runtime observable changes materially vs baseline,
    * no fail-closed semantic/config issue.
  * Axis-flatness guard report emitted to verify threshold-base flatness is not projection/rounding collapse.
  * Deterministic immutable output root with root manifest.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No silent policy changes; policy ids for labeling/promotion must be explicit.
  * No heavy CPU substitution for simulation (not applicable here; E-004 is derived assembly only).
  * No next experiment starts before E-004 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I4 scope accepted: matrix + triage labeling over authoritative E-002/E-003 roots.
  * Labeling must include explicit evidence columns and explicit promotion rule.
  * Threshold-axis flatness must be guarded against projection collapse before interpretation.
* Revisions applied (if any):
  * Added run-level and region-level matrix outputs with explicit labeling policy ids.
  * Added spark-material delta rule with explicit relative threshold (`0.10`) and baseline key (`fs0p05/tb0p50`).
  * Added explicit promotion-set artifact with rule text and minimum condition mapping.
  * Added axis-flatness guard artifact.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `./venv/bin/python experiments/scripts/p21e_i4_matrix_triage_builder.py --out-root outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1`
* Output roots:
  * `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1`
* Manifest paths:
  * `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/p21e_root_manifest_v1.json`
* Key outcomes:
  * Run-level matrix emitted with `18` labeled rows (`cell1 + cell4`).
  * Region-level matrix emitted with `9` labeled rows.
  * Run-level label distribution:
    * `joint P20/P21 promising`: `12`
    * `dt-informative only`: `6`
  * Region-level label distribution:
    * `joint P20/P21 promising`: `6`
    * `dt-informative only`: `3`
  * Promotion set emitted by explicit rule (`promotion_count=6`):
    * `fs0p00-tb0p45`, `fs0p00-tb0p50`, `fs0p00-tb0p55`,
    * `fs0p10-tb0p45`, `fs0p10-tb0p50`, `fs0p10-tb0p55`.
  * Axis-flatness guard confirms threshold-base values are present and that dip timing/magnitude are flat within each force-scale group for both cells.
* Basic interpretation (explore-only wording): I4 matrix assembly confirms force-scale is the active separating axis at this Stage-A resolution across both cells; `cell1` and `cell4` remain distinguishable in how separation appears (timing+magnitude vs magnitude-dominant) while threshold-base is weak/flat in-band.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (derived matrix assembly only); source roots are fixed and hashed in root manifest.
* Artifact completeness check: `pass` (`10` declared report artifacts + root manifest present under `S62`).
* Provenance/semantic guard check: `pass` (source roots pinned to authoritative E-002/E-003; explore-only scope preserved).
* Control/shift behavior check (when applicable): `pass` (all source rows carry control/shift negative behavior; no fail-closed row detected in I4 assembly).
* Validation verdict: `pass`
* Validation notes:
  * Labeling uses explicit declared label set and explicit spark-material delta policy (`relative_delta_threshold=0.10`).
  * Promotion set is selected by explicit rule, not ad hoc ranking.
  * Minimum promotion condition is explicit and satisfied for all promoted regions.
  * Threshold-axis flatness guard check passes:
    * threshold-base values are distinct per packet (`0.45/0.50/0.55`),
    * hook-stream hashes differ across rows (verified pre-I4),
    * matrix evidence is sourced from per-row dt summaries.
  * Interpretation summary recorded for handoff:
    * Stage-A active separating axis is `force_scale`; `spark_threshold_base` is flat in the dt lens for both cells at this screening resolution.
    * `fs0p05/*` serves as baseline band (`dt-informative only`), while `fs0p00/*` and `fs0p10/*` satisfy both dt informativeness and spark-material delta rule.
    * Combined label bucket `unstable / ambiguous` was not activated in E-004; Stage-B can split these statuses explicitly without rewriting Stage-A labels.
* Validated contract/policy ids:
  * `run_matrix_policy_id = p21e_i4_crosscell_run_matrix_policy_v1`
  * `region_matrix_policy_id = p21e_i4_crosscell_region_matrix_policy_v1`
  * `spark_material_rule_id = p21e_i4_spark_material_delta_rule_v1`
  * `promotion_set_policy_id = p21e_i4_promotion_set_policy_v1`
  * `axis_flatness_guard_policy_id = p21e_i4_axis_flatness_guard_policy_v1`
  * `root_manifest_policy_id = p21e_output_manifest_policy_v1`

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I4 matrix + triage labeling is complete with explicit evidence columns, explicit promotion rule, verified axis-flatness guard, and a non-ad-hoc promoted region set.
* Next allowed action: Open `E-005` for `I5` Stage-B focused confirmation packets on promoted I4 regions.

## Experiment E-005 - I5 Stage-B Focused Confirmation Packets on Promoted I4 Regions (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Run Stage-B confirmation packets for all I4-promoted regions across both cells and emit full candidate dossiers with required comparator evidence while preserving locked-envelope semantics.
* Iteration context (`I*` from 21E): `I5`.
* Envelope/cells/windows:
  * Promoted regions are fixed from E-004 `S62`:
    * `fs0p00-tb0p45`, `fs0p00-tb0p50`, `fs0p00-tb0p55`,
    * `fs0p10-tb0p45`, `fs0p10-tb0p50`, `fs0p10-tb0p55`.
  * Cells: `cell1` and `cell4` for every promoted region.
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Locked envelope remains unchanged:
    * `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * Locked windows remain baseline-comparable:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`.
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`.
* Knob plan (defaults + deltas):
  * Evaluate only promoted grid points (`force_scale`/`spark_threshold_base` pairs from E-004).
  * Keep fixed spark-envelope knobs from E-002/E-003 runtime contract:
    * `--spark-softness 0.08`
    * `--spark-threshold-closure-slope 0.35`
  * Preserve single-run Stage-B confirmation posture in E-005; determinism reruns are deferred to I6.
  * Lock execution shape:
    * one experiment root,
    * six region roots (one per promoted region),
    * two cell packet roots per region (`cell1`, `cell4`).
  * Apply mandatory bounded comparator rule: P19 comparator required for every promoted-region dossier as interpretive support, not as a veto gate on healthy `v21` Stage-B evidence.
* Expected informative outcomes:
  * Per-cell packet artifact lock for each promoted region x cell:
    * Stage-B run manifest,
    * Route-B evaluability report,
    * local window stability report,
    * dt context report,
    * dt confidence report,
    * dt meta/coupling report,
    * full Section-6 Level-B report,
    * compact cell summary for dossier assembly.
  * Per-region dossier artifact lock:
    * region dossier JSON,
    * region dossier Markdown,
    * cross-cell comparison summary,
    * mandatory P19 comparator summary,
    * Stage-B status summary with explicit `status = stable | ambiguous | unstable`,
    * promotion carryover record from E-004,
    * region manifest.
  * Experiment-root artifact lock:
    * experiment/root manifest,
    * packet completeness report,
    * Stage-B status table,
    * dossier index.
  * Bounded comparator content lock (per cell):
    * nearest matching historical P19 anchor (same cell if available; otherwise closest envelope family),
    * comparator fields restricted to dt localization, dip magnitude, compact spark-sensitive indicator (if available), and compact comparable support-family rollup.
  * Controls remain non-gating and non-promoting in Stage-B interpretation.
  * Stage-B status split is operational:
    * `stable` = full Stage-B packet complete, no semantic/config failure, evidence internally coherent,
    * `ambiguous` = packet complete and semantically valid, but evidence mixed or insufficient for clean support reading,
    * `unstable` = packet incomplete, semantically drifted, or failed key evaluability/stability checks.
  * E-005 can promote to `candidate dossier complete` but does not certify replay robustness; promising but suspicious packets are retained for I6 rerun checks rather than downgraded solely for missing rerun evidence.
  * Deterministic immutable output root + per-region child roots + manifests.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No silent threshold/policy changes; any status split in Stage-B requires explicit new policy id.
  * Real packets must run on CUDA; no heavy CPU substitution.
  * No parallel heavy GPU jobs unless explicitly proven safe and isolated.
  * No next experiment starts before E-005 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I5 scope is accepted for the six E-004-promoted regions across both cells under locked-envelope semantics.
  * E-005 is confirmed as a single-run Stage-B confirmation experiment with mandatory per-region dossiers and deferred replay certification to I6.
  * Stage-B status fields separate `stable`, `ambiguous`, and `unstable` under explicit policy.
  * P19 comparator is required for every region dossier as a bounded comparator layer, not as a veto gate on healthy `v21` evidence.
* Revisions applied (if any):
  * Locked execution shape to one experiment root containing six region roots, each with two cell packet roots (`cell1`, `cell4`).
  * Added required per-cell packet artifacts: Route-B evaluability, local window stability, dt context/confidence/meta-coupling outputs, full Section-6 Level-B report, compact cell summary, and packet manifest.
  * Added required per-region dossier artifacts: dossier JSON/Markdown, cross-cell summary, bounded P19 comparator summary, Stage-B status summary, promotion carryover record, and region manifest.
  * Added experiment-level outputs: root manifest, completeness report, Stage-B status table, and dossier index.
  * Defined Stage-B status split under explicit policy:
    * `stable` = complete and semantically coherent,
    * `ambiguous` = complete but mixed/insufficient evidence,
    * `unstable` = incomplete, drifted, or failed key checks.
  * Clarified replay robustness is not decided in E-005 and is deferred to I6.
  * Locked policy identifiers:
    * `stageb_packet_policy_id = p21e_i5_stageb_packet_policy_v1`
    * `stageb_dossier_policy_id = p21e_i5_stageb_dossier_policy_v1`
    * `stageb_comparator_policy_id = p21e_i5_p19_bounded_comparator_policy_v1`
    * `stageb_status_split_policy_id = p21e_i5_unstable_ambiguous_split_policy_v1`
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i5_stageb_dossier_builder.py`
  * `./venv/bin/python experiments/scripts/p21e_i5_stageb_dossier_builder.py --out-root outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1`
  * validation probes with `jq`/`python` over:
    * `p21e_i5_packet_completeness_report_v1.json`
    * `p21e_i5_stageb_status_table_v1.json`
    * `p21e_i5_dossier_index_v1.json`
    * per-cell and per-region manifests
    * bounded comparator gate fields
    * source-row `sim_device=cuda` provenance checks.
* Output roots:
  * `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1`
* Manifest paths:
  * `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/fs*/p21e_region_manifest_v1.json`
  * `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/fs*/cell*/p21e_stageb_packet_manifest_v1.json`
* Key outcomes:
  * Stage-B execution shape is realized exactly as locked:
    * one experiment root,
    * six region roots,
    * two cell packet roots per region (`12` cell packets total).
  * Per-cell packet contract is complete for all `12/12` cell packets:
    * Route-B evaluability cell report,
    * local window-stability cell report,
    * dt context cell report,
    * dt confidence cell report,
    * dt meta/coupling cell report,
    * full Section-6 Level-B report,
    * compact cell summary,
    * Stage-B packet manifest.
  * Per-region dossier contract is complete for all `6/6` regions:
    * region dossier JSON/MD,
    * cross-cell summary,
    * bounded P19 comparator summary JSON/MD,
    * Stage-B status summary,
    * promotion carryover record,
    * region manifest.
  * Experiment-level contract is complete:
    * `p21e_i5_packet_completeness_report_v1.{json,md}`,
    * `p21e_i5_stageb_status_table_v1.{json,csv,md}`,
    * `p21e_i5_dossier_index_v1.{json,md}`,
    * root manifest.
  * Status table (`6` promoted regions):
    * `stable=6`, `ambiguous=0`, `unstable=0`.
  * Comparator contract is satisfied for every region:
    * `required=true`,
    * `role=interpretive_support_only`,
    * `veto_gate_on_healthy_v21_evidence=false`.
* Basic interpretation (explore-only wording): All I4-promoted regions remained Stage-B coherent under the locked consumer stack and bounded comparator layer in this single-run pass; no region required ambiguous/unstable fallback at I5 resolution.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not executed in E-005 by design (`I6` gate); single-run Stage-B scope preserved.
* Artifact completeness check: `pass`
  * `all_pass=true`
  * `region_count_observed=6/6`
  * `cell_packet_count_observed=12/12`
  * all cell and region manifests report `all_required_artifacts_present=true`.
* Provenance/semantic guard check: `pass`
  * Source packet provenance is pinned to authoritative E-002/E-003 promoted rows.
  * `12/12` source row run summaries confirm `sim_device=cuda`.
  * Explore-only lane and non-veto bounded comparator semantics are preserved.
* Control/shift behavior check (when applicable): `pass`
  * Route-B evaluability and local window-stability checks remain consistent with locked control/shift negativity expectations across all promoted regions.
* Validation verdict: `pass`
* Validation notes:
  * Stage-B status split is operational and explicit:
    * `stable=6`, `ambiguous=0`, `unstable=0`.
  * Comparator requirement is satisfied for each dossier and remains bounded interpretive support only.
  * Replay robustness is intentionally deferred to I6; no implicit determinism promotion is claimed in E-005.
* Validated contract/policy ids:
  * `stageb_packet_policy_id = p21e_i5_stageb_packet_policy_v1`
  * `stageb_dossier_policy_id = p21e_i5_stageb_dossier_policy_v1`
  * `stageb_comparator_policy_id = p21e_i5_p19_bounded_comparator_policy_v1`
  * `stageb_status_split_policy_id = p21e_i5_unstable_ambiguous_split_policy_v1`
  * `root_manifest_policy_id = p21e_output_manifest_policy_v1`

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I5 Stage-B packet/dossier contract is fully emitted and validated for all I4-promoted regions, with explicit bounded comparator semantics and stable status outcomes across all six regions.
* Next allowed action: Open `E-006` for `I6` rerun determinism (`r1/r2`) and consumer compatibility replay on the promoted Stage-B regions.

## Experiment E-006 - I6 Stage-B Determinism + Consumer Compatibility Replay (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Validate replay robustness on the E-005 promoted set by running deterministic reruns (`r1/r2`) on fresh packets and confirming selected Paper-20 consumer compatibility on those fresh outputs.
* Iteration context (`I*` from 21E): `I6`.
* Envelope/cells/windows:
  * Target regions are fixed to E-005 promoted/stable regions:
    * `fs0p00-tb0p45`, `fs0p00-tb0p50`, `fs0p00-tb0p55`,
    * `fs0p10-tb0p45`, `fs0p10-tb0p50`, `fs0p10-tb0p55`.
  * Cells per region: `cell1`, `cell4`.
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Locked envelope remains unchanged:
    * `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * Locked windows remain baseline-comparable:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`.
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`.
* Knob plan (defaults + deltas):
  * Region knobs are fixed to the promoted I4 grid points above (`force_scale`, `spark_threshold_base`).
  * Keep fixed runtime knobs from E-005/E-002/E-003 contract:
    * `--spark-softness 0.08`
    * `--spark-threshold-closure-slope 0.35`
  * Determinism posture:
    * run both reruns `r1` and `r2` for every region x cell,
    * no envelope/threshold changes between reruns.
  * Consumer replay scope:
    * selected P20-compatible consumer paths are replayed on fresh `v21` outputs for each rerun pair (no claim-lane consumers).
    * replay set is locked to:
      * Route-B evaluability report,
      * local window stability report,
      * dt context report,
      * dt confidence report,
      * dt meta/coupling report.
  * E-006 does not re-adjudicate Stage-B dossier completeness; it tests replay robustness and fresh-output consumer compatibility on the already promoted/stable E-005 set.
* Expected informative outcomes:
  * Execution shape lock:
    * one experiment root,
    * six region roots,
    * twelve rerun roots (`6 x r1/r2`),
    * twenty-four cell packet roots (`6 x 2 x 2`).
  * Per-rerun per-cell packet artifacts:
    * hook stream + dt dip/control/shift summaries,
    * run summary with spark provenance,
    * Section-5 Level-A report,
    * Section-6 Level-B report,
    * packet manifest.
  * Per-region I6 artifacts:
    * deterministic semantic projection report (`r1` vs `r2`),
    * selected consumer compatibility replay report on fresh outputs,
    * rerun comparison table (cell-local + cross-cell),
    * region manifest.
  * Experiment-level artifacts:
    * I6 completeness report,
    * determinism summary table,
    * consumer compatibility summary table,
    * root manifest.
  * Determinism rule:
    * semantic no-diff must be evaluated on declared projection fields only.
  * Determinism projection lock (included semantic fields):
    * dt window summary fields,
    * `first_dip_step`,
    * dip-magnitude fields,
    * `missing_in_locked_window`,
    * Route-B evaluability result,
    * compact Level-A summary fields,
    * compact Level-B family rollup fields,
    * explicit run-health / semantic-validity flags.
  * Determinism projection lock (excluded volatile fields):
    * timestamps,
    * absolute paths,
    * path/time-derived hashes,
    * manifest bookkeeping fields declared volatile by the projection contract.
  * Outcome semantics lock:
    * `determinism_pass` = all declared projection comparisons are semantic no-diff for both cells in a region,
    * `consumer_compatible` = all declared replay consumers run successfully on fresh outputs and produce semantically admissible results,
    * `ambiguous` = packets complete, but one or more replay outputs differ in a way not yet classified as volatile or substantive,
    * `unstable` = rerun packet incomplete, declared semantic drift, or replay consumer hard failure.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No silent threshold/policy changes; any projection/consumer rule change requires new policy id and rationale.
  * Real simulation packets must run on CUDA; no heavy CPU substitution.
  * Avoid parallel heavy GPU jobs unless explicitly proven safe and isolated.
  * No next experiment starts before E-006 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I6 scope is accepted for the six E-005 promoted/stable regions under locked-envelope semantics.
  * E-006 is confirmed as a replay-robustness and fresh-output consumer-compatibility experiment, not a re-adjudication of Stage-B dossier completeness.
  * Determinism is evaluated on an explicit semantic projection, and consumer replay is locked to a bounded declared set.
* Revisions applied (if any):
  * Locked execution shape counts:
    * `1` experiment root,
    * `6` region roots,
    * `12` rerun roots (`r1/r2`),
    * `24` cell packet roots (`cell1/cell4` under each rerun).
  * Locked determinism projection contents to declared semantic fields:
    * dt window summaries,
    * `first_dip_step`,
    * dip-magnitude comparison fields,
    * `missing_in_locked_window`,
    * Route-B evaluability result,
    * compact Level-A summary,
    * compact Level-B family rollup,
    * run-health/semantic-validity flags.
  * Locked volatile exclusions to:
    * timestamps,
    * absolute paths,
    * path/time-derived hashes,
    * manifest bookkeeping fields declared volatile by projection contract.
  * Locked consumer replay set to:
    * Route-B evaluability,
    * local window stability,
    * dt context,
    * dt confidence,
    * dt meta/coupling.
  * Defined outcome semantics:
    * `determinism_pass` = semantic no-diff on declared projection,
    * `consumer_compatible` = all declared replay consumers succeed on fresh outputs,
    * `ambiguous` = complete packets with unclassified replay differences,
    * `unstable` = incomplete packets, declared semantic drift, or hard consumer failure.
  * Locked I6 policy identifiers:
    * `i6_determinism_projection_policy_id = p21e_i6_determinism_projection_policy_v1`
    * `i6_consumer_replay_policy_id = p21e_i6_consumer_replay_policy_v1`
    * `i6_region_replay_policy_id = p21e_i6_region_replay_policy_v1`
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i6_replay_determinism_runner.py`
  * `./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py --out-root outputs/p21e/S68-e006-i6-stageb-replay-determinism-2026-03-11-r1` (escalated CUDA, failed early)
  * `apply_patch` fix: resolve hook stream paths relative to packet cwd before repo root.
  * `./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py --out-root outputs/p21e/S69-e006-i6-stageb-replay-determinism-2026-03-11-r1` (escalated CUDA, failed at Route-B stability input contract)
  * `apply_patch` fix: feed `v21-gic-dt-collapse-r6-*` window-summary roots for all offsets (including `0`) into `v21_dt_collapse_routeb_window_stability.py`.
  * `./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py --out-root outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1` (escalated CUDA, authoritative success).
* Output roots:
  * non-authoritative failed attempts:
    * `outputs/p21e/S68-e006-i6-stageb-replay-determinism-2026-03-11-r1`
    * `outputs/p21e/S69-e006-i6-stageb-replay-determinism-2026-03-11-r1`
  * authoritative root:
    * `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1`
* Manifest paths:
  * authoritative root manifest:
    * `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/p21e_root_manifest_v1.json`
  * authoritative completeness summary:
    * `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_packet_completeness_report_v1.json`
  * authoritative determinism summary:
    * `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_determinism_summary_table_v1.json`
  * authoritative consumer summary:
    * `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_consumer_compatibility_summary_table_v1.json`
* Key outcomes:
  * execution-shape lock satisfied exactly: `6` regions, `12` reruns, `24` cell packets.
  * completeness passed: `all_pass=true`, `region_count_observed=6/6`, `rerun_count_observed=12/12`, `cell_packet_count_observed=24/24`.
  * CUDA provenance passed: `sim_device_cuda_all_pass=true`.
  * determinism passed for every region: `determinism_pass_count=6`, `failing_cells=[]`.
  * consumer replay compatibility passed for every region: `consumer_compatible_count=6`, `ambiguous_replay_differences=[]`.
  * region outcomes under locked semantics: `stable=6`, `ambiguous=0`, `unstable=0`.
* Basic interpretation (explore-only wording): Under the locked I6 projection and replay contract, all six I5-promoted regions replayed cleanly with semantic `r1/r2` no-diff and admissible fresh-output consumer results; this is replay-robustness evidence only and not a claim-lane promotion.
* Failed attempt / reversal (mandatory if any):
  * Attempt-1 (`S68`) failed because hook-stream path resolution assumed repo-root-relative paths only; runtime emitted packet-cwd-relative hook paths.
  * Reversal: resolver hardened to accept packet-cwd-relative hook paths; retried in immutable `S69`.
  * Attempt-2 (`S69`) failed because Route-B stability requires `v21-gic-dt-collapse-r6-*` summary-root naming, while central `cell*/dt_*` paths were passed.
  * Reversal: stability input set locked to window-summary roots for all offsets including `0`; retried in immutable `S70` and sealed.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): `pass` via `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_determinism_summary_table_v1.json` (`determinism_pass_count=6/6`, no failing cells).
* Artifact completeness check: `pass` via `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_packet_completeness_report_v1.json` (`all_pass=true`, `6/6` regions, `12/12` reruns, `24/24` cell packets).
* Provenance/semantic guard check: `pass` (`sim_device_cuda_all_pass=true`; explore-only scope/manifests preserved).
* Control/shift behavior check (when applicable): `pass` (all rerun packets satisfied Route-B evaluability + local-window stability checks used by Section-6 and consumer replay contract).
* Validation verdict: `pass`
* Validation notes:
  * Validated contract/policy ids:
    * `i6_determinism_projection_policy_id = p21e_i6_determinism_projection_policy_v1`
    * `i6_consumer_replay_policy_id = p21e_i6_consumer_replay_policy_v1`
    * `i6_region_replay_policy_id = p21e_i6_region_replay_policy_v1`
    * `root_manifest_policy_id = p21e_output_manifest_policy_v1`
  * Interesting validated summary:
    * replay robustness was uniform across the full promoted set (`stable=6`, `ambiguous=0`, `unstable=0`),
    * no region-level projection drift and no consumer replay semantic deltas were observed under the declared I6 surface.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I6 replay robustness and bounded consumer compatibility are fully executed and validated on all six promoted regions under locked projection/replay/failure semantics; the promoted set is now confirmed as Stage-B coherent, replay-stable, and consumer-compatible within the explore-only lane.
* Next allowed action: Open `E-007` (`I7`) Stage-C Sweep-2 targeted softness/slope sweep on selected stable I6 region(s) under a new proposal-validation gate.

## Experiment E-007 - I7 Stage-C Sweep-2 Softness/Slope Targeted Grid (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Run targeted Stage-C Sweep-2 on an I6-stable subset to test whether softness/slope introduces additional runtime separation while preserving locked-window comparability, and to check whether threshold-base flatness and force-scale sensitivity patterns persist under this slice.
* Iteration context (`I*` from 21E): `I7`.
* Envelope/cells/windows:
  * Source set is constrained to I6-stable promoted regions with baseline threshold anchor:
    * `fs0p00-tb0p50`
    * `fs0p10-tb0p50`
  * Cells per region: `cell1`, `cell4`.
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Locked envelope remains unchanged:
    * `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * Locked windows remain authoritative:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`.
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`.
* Knob plan (defaults + deltas):
  * Fixed per-region anchors:
    * `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE ∈ {0.00, 0.10}` (by selected region),
    * `spark_threshold_base=0.50` (locked for I7 unless separately revised by policy).
  * Sweep-2 grid (per selected region):
    * `spark_softness ∈ {0.06, 0.08, 0.12}`
    * `spark_threshold_closure_slope ∈ {0.20, 0.35, 0.50}`
  * Deterministic row id encoding:
    * softness: `ss0p06`, `ss0p08`, `ss0p12`
    * slope: `sl0p20`, `sl0p35`, `sl0p50`
    * packet id form: `cell{1|4}-fsXpYY-tb0p50-ssXpYY-slXpYY`.
  * Stage posture:
    * single-run screening in I7,
    * no per-row `r1/r2` certification in E-007; reruns deferred to later promotion/ambiguity gates.
* Expected informative outcomes:
  * Execution shape lock:
    * one experiment root,
    * two region roots,
    * eighteen combo roots (`2 regions x 9 combos`),
    * thirty-six cell packet roots (`2 x 9 x 2`).
  * Per-cell packet minimum artifacts:
    * hook stream, dt dip/control/shift summaries, run summary with spark provenance, Section-5 Level-A, Section-6 Level-B, `stageC_summary.json`, `matrix_row.json`, packet manifest.
  * Per-region outputs:
    * Sweep-2 matrix report, triage-ready table, artifact-completeness report, region manifest.
  * Experiment-level outputs:
    * assembled cross-region Sweep-2 matrix,
    * axis-effect summary (softness/slope sensitivity witnesses),
    * root manifest.
  * Comparative diagnostics (mandatory per row):
    * locked-window dip/control/shift summaries comparable to E-006 anchors,
    * `first_dip_step`, `dip_step_delta_vs_i6_anchor`,
    * `dip_magnitude`, `dip_magnitude_delta_vs_i6_anchor`,
    * explicit `missing_in_locked_window` flag.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * No adaptive-window semantics in E-007; locked windows remain authoritative.
  * No silent threshold/policy changes; any scope change requires new policy id + rationale.
  * Real simulation packets must run on CUDA; no heavy CPU substitution.
  * Avoid parallel heavy GPU jobs unless explicitly proven safe and isolated.
  * No next experiment starts before E-007 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I7 scope is accepted as a targeted Stage-C refinement over the I6-stable subset `fs0p00-tb0p50` and `fs0p10-tb0p50`.
  * Subset selection is justified because these anchors are replay-stable, lie on opposite sides of the Stage-A baseline force-scale band, and keep `spark_threshold_base=0.50` fixed while Sweep-2 isolates softness/slope effects.
  * E-007 is confirmed as a single-run Stage-C screening experiment with no per-row `r1/r2` certification.
* Revisions applied (if any):
  * Locked per-cell packet artifact set:
    * hook stream, dt dip/control/shift summaries, run summary with spark provenance, Section-5 Level-A, Section-6 Level-B, `stageC_summary.json`, `matrix_row.json`, packet manifest.
  * Locked per-region artifact set:
    * Sweep-2 matrix report, triage-ready table, artifact completeness report, axis-effect summary, region manifest.
  * Locked experiment-level artifact set:
    * cross-region Sweep-2 matrix, cross-region axis-effect summary, overall completeness report, root manifest.
  * Added explicit Stage-C interpretation rule:
    * new softness/slope separation is informative only when locked-window validity and semantic health are preserved;
    * increased separation alone is not sufficient for promotion;
    * rows with displaced or weakened locked-window interpretability are retained for ambiguity handling rather than auto-promotion.
  * Added axis-effect witness policy for later handoff:
    * per-row and per-region outcomes must classify softness/slope influence as `no_visible_effect | weak_effect | clear_effect | mixed_effect` relative to the corresponding I6 anchor.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i7_stagec_sweep2_runner.py`
  * `./venv/bin/python experiments/scripts/p21e_i7_stagec_sweep2_runner.py --out-root outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1` (escalated CUDA, authoritative success).
  * Validation probes (`jq` + `python`) on:
    * `reports/p21e_i7_overall_completeness_report_v1.json`,
    * `reports/p21e_i7_cross_region_sweep2_matrix_v1.json`,
    * `reports/p21e_i7_cross_region_axis_effect_summary_v1.json`,
    * per-cell `stageC_summary.json` checks (`hook/Level-A/Section-6/windows`).
* Output roots:
  * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1`
* Manifest paths:
  * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/fs*/p21e_i7_region_manifest_v1.json` (`2` regions)
  * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/fs*/fs*/p21e_i7_combo_manifest_v1.json` (`18` combos)
  * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/fs*/fs*/cell*/p21e_i7_cell_packet_manifest_v1.json` (`36` cell packets)
* Key outcomes:
  * Execution-shape lock satisfied:
    * `2` region roots,
    * `18` combo roots,
    * `36` cell packet roots.
  * Completeness/provenance guard passed:
    * `all_pass=true`,
    * `region_count_observed=2/2`,
    * `combo_count_observed=18/18`,
    * `cell_packet_count_observed=36/36`,
    * `sim_device_cuda_all_pass=true`.
  * Cross-region axis-effect witness summary:
    * `clear_effect=12`,
    * `no_visible_effect=6`,
    * `weak_effect=0`,
    * `mixed_effect=0`.
  * Interpretation-status summary:
    * `admissible=17`,
    * `ambiguous=1`,
    * `unstable=0`.
  * Sweep-2 structure signal:
    * `spark_softness=0.08` rows were uniformly `no_visible_effect` across slope values (`0.20/0.35/0.50`) in both regions.
    * `spark_softness=0.06` and `0.12` rows were uniformly `clear_effect` across slope values in both regions.
  * Single ambiguous row (fail-closed retained, not promoted by novelty):
    * `fs0p00-tb0p50-ss0p06-sl0p50` had `cell1 windows_informative=false` with `shift_negative=false` and strong dip drift (`first_dip_step=585`, `dip_step_delta_vs_i6_anchor=+39`).
* Basic interpretation (explore-only wording): Under locked windows and I6-anchored comparison, Stage-C Sweep-2 exposed a consistent softness-driven separation pattern (`0.08` baseline band mostly no-visible-effect; `0.06/0.12` clear-effect), while one boundary row was explicitly retained as `ambiguous` due locked-window interpretability degradation.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not executed in E-007 by design (single-run Stage-C screening posture; reruns remain deferred).
* Artifact completeness check: `pass` via `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/reports/p21e_i7_overall_completeness_report_v1.json` (`all_pass=true`, `2/2` regions, `18/18` combos, `36/36` cell packets).
* Provenance/semantic guard check: `pass`
  * `hook_source_authoritative=36/36`,
  * `levela_all_pass=36/36`,
  * `section6_all_pass=36/36`,
  * `semantic_health_preserved=36/36`,
  * `sim_device_cuda_all_pass=true`.
* Control/shift behavior check (when applicable): `pass_with_explicit_ambiguity`
  * `control_negative=36/36`,
  * `shift_negative=35/36`,
  * single exception row is explicitly marked `ambiguous` (not silently collapsed).
* Validation verdict: `pass`
* Validation notes:
  * Cross-region axis-effect summary is internally consistent with the matrix table:
    * `clear_effect=12`,
    * `no_visible_effect=6`,
    * `admissible=17`,
    * `ambiguous=1`.
  * Interesting Stage-C summary (explore-only):
    * `spark_softness=0.08` remained near-anchor (`no_visible_effect`) across slopes in both regions.
    * `spark_softness=0.06/0.12` produced clear I6-relative deviations across slopes in both regions.
    * one boundary row (`fs0p00-tb0p50-ss0p06-sl0p50`) moved into ambiguity because locked-window shift behavior degraded while semantic health remained valid.
  * Stage-C interpretation guard remains enforced:
    * increased separation alone did not auto-promote ambiguity rows.
* Validated contract/policy ids:
  * `stagec_row_policy_id = p21e_i7_stagec_row_summary_policy_v1`
  * `matrix_row_policy_id = p21e_i7_matrix_row_policy_v1`
  * `stagec_packet_policy_id = p21e_i7_stagec_packet_policy_v1`
  * `stagec_combo_policy_id = p21e_i7_stagec_combo_policy_v1`
  * `region_matrix_policy_id = p21e_i7_region_matrix_policy_v1`
  * `triage_table_policy_id = p21e_i7_region_triage_ready_table_policy_v1`
  * `artifact_completeness_policy_id = p21e_i7_region_artifact_completeness_policy_v1`
  * `axis_effect_witness_policy_id = p21e_i7_axis_effect_witness_policy_v1`
  * `cross_region_matrix_policy_id = p21e_i7_cross_region_matrix_policy_v1`
  * `overall_completeness_policy_id = p21e_i7_overall_completeness_policy_v1`
  * `region_manifest_policy_id = p21e_i7_region_manifest_policy_v1`
  * `root_manifest_policy_id = p21e_output_manifest_policy_v1`

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I7 Stage-C Sweep-2 executed cleanly under locked contract with full artifact completeness, explicit axis-effect witness outputs, and fail-closed ambiguity handling (`17` admissible + `1` explicit ambiguous) without policy drift.
* Next allowed action: Open `E-008` (`I8`) local refinement around informative I7 neighborhoods, with explicit follow-up handling for the retained ambiguous boundary row `fs0p00-tb0p50-ss0p06-sl0p50`.

## Experiment E-008 - I8 Stage-C Sweep-3 Local Refinement Around Softness Boundary (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Resolve the I7 boundary ambiguity and produce a local stability map around the I6/I7 anchor neighborhood, testing whether the `ss0p06` boundary behavior is a stable transition edge, a narrow instability pocket, or a coarse-grid artifact.
* Iteration context (`I*` from 21E): `I8`.
* Envelope/cells/windows:
  * Input eligibility locked to I7 authoritative root:
    * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1`.
  * Follow-up focus set:
    * retained boundary candidate: `fs0p00-tb0p50-ss0p06-sl0p50`,
    * I7 anchor-near controls at `ss0p08` in both regions.
  * Regions/cells:
    * regions: `fs0p00-tb0p50`, `fs0p10-tb0p50`,
    * cells per region: `cell1`, `cell4`.
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Locked envelope remains unchanged:
    * `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`.
  * Locked windows remain authoritative:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`,
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`.
* Knob plan (defaults + deltas):
  * Region anchors locked:
    * `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE ∈ {0.00, 0.10}` (by selected region),
    * `spark_threshold_base=0.50`.
  * Local Sweep-3 micro-grid (proposal draft):
    * `spark_softness ∈ {0.05, 0.06, 0.07, 0.08}`,
    * `spark_threshold_closure_slope ∈ {0.35, 0.42, 0.50}`.
    * Axis intent lock:
      * softness is the local boundary-refinement axis (`below/at/above 0.06`),
      * slope is the supporting boundary-shape axis (`high-edge specific vs slope-relaxed persistence`).
  * Deterministic id tokens (2dp fixed):
    * `ss0p05|ss0p06|ss0p07|ss0p08`,
    * `sl0p35|sl0p42|sl0p50`.
  * Stage posture:
    * single-run Stage-C local refinement in I8,
    * no per-row `r1/r2` certification in E-008; replay checks remain deferred unless separately promoted.
* Expected informative outcomes:
  * Primary comparison remains locked-window dt behavior against I6/I7 anchors.
  * Per-row mandatory secondary diagnostics:
    * `first_dip_step`,
    * `dip_step_delta_vs_i6_anchor`,
    * `dip_magnitude`,
    * `dip_magnitude_delta_vs_i6_anchor`,
    * `missing_in_locked_window`.
  * Boundary-resolution outputs:
    * explicit classification of the I7 ambiguous locus as `resolved-stable | unresolved-ambiguous | unstable-pocket` (explore-only diagnostic label for I8 surface only).
    * operational definitions:
      * `resolved-stable`: locked-window interpretability preserved, semantic health preserved, no ambiguity trigger remains on local row.
      * `unresolved-ambiguous`: semantic health preserved, but locked-window evidence remains mixed/borderline.
      * `unstable-pocket`: clustered local rows lose locked-window admissibility or fail interpretation guard.
  * Stage-C axis witness outputs retained:
    * `no_visible_effect | weak_effect | clear_effect | mixed_effect`.
  * Artifact contracts:
    * per-cell packet: hook stream, dt dip/control/shift, run summary with spark provenance, Section-5 Level-A, Section-6 Level-B, `stageC_summary.json`, `matrix_row.json`, packet manifest.
    * per-region: Sweep-3 matrix report, triage-ready table, axis-effect summary, local stability map, artifact completeness report, region manifest.
    * experiment root: cross-region Sweep-3 matrix, boundary-resolution summary, overall completeness report, root manifest.
  * Multi-GPU throughput policy (new explicit lock for heavy sweeps):
    * scheduling policy id: `p21e_cuda_multigpu_scheduler_policy_v1`,
    * use `cuda_devices=[0,1,2,3]` and `max_workers=4` by default when available,
    * one combo worker per assigned device with isolated immutable output roots,
    * no shared snapshot/video/temp paths and no shared manifest writes,
    * emit deterministic assignment artifacts:
      * device-assignment table,
      * combo-to-root mapping,
      * worker-isolation confirmation,
      * retry/abandon policy with failed combos not reusing partial roots.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane or Level-C language.
  * Locked windows remain authoritative; no adaptive-window promotion semantics in E-008.
  * No silent threshold/policy changes; any change requires new policy id + rationale + trace.
  * Real simulation packets must run on CUDA; no heavy CPU substitutions.
  * No next experiment starts before E-008 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I8 scope is accepted as a local refinement around the I7 ambiguous boundary row `fs0p00-tb0p50-ss0p06-sl0p50` with anchor-near controls at `ss0p08`.
  * The micro-grid is accepted as a boundary probe:
    * `spark_softness ∈ {0.05, 0.06, 0.07, 0.08}` tests whether the transition sits below, at, or above the observed I7 ambiguity.
    * `spark_threshold_closure_slope ∈ {0.35, 0.42, 0.50}` tests whether the ambiguity is specific to the high-slope edge or persists as slope relaxes.
  * Multi-GPU execution is accepted only under explicit worker/root isolation and deterministic assignment logging.
* Revisions applied (if any):
  * Added operational boundary-resolution definitions:
    * `resolved-stable` = locked-window interpretability preserved and ambiguity trigger absent.
    * `unresolved-ambiguous` = semantic health preserved but locked-window interpretation remains mixed.
    * `unstable-pocket` = clustered local loss of admissibility or interpretation guard failure.
  * Added scheduler isolation requirements under `p21e_cuda_multigpu_scheduler_policy_v1`:
    * one worker per assigned device,
    * immutable per-combo output roots,
    * no shared snapshot/video/temp/manifests,
    * emitted device-assignment table and combo-to-root map,
    * failed combos do not reuse partial roots.
  * Confirmed E-008 remains a single-run local refinement experiment; replay certification remains deferred unless separately promoted.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i8_stagec_sweep3_runner.py`
  * `./venv/bin/python experiments/scripts/p21e_i8_stagec_sweep3_runner.py --help`
  * `./venv/bin/python experiments/scripts/p21e_i8_stagec_sweep3_runner.py --out-root outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1 --cuda-devices 0,1,2,3 --max-workers 4` (escalated CUDA, authoritative success)
  * validation probes (`jq` + `python`) on:
    * `reports/p21e_i8_overall_completeness_report_v1.json`,
    * `reports/p21e_i8_boundary_resolution_summary_v1.json`,
    * `reports/p21e_i8_cross_region_axis_effect_summary_v1.json`,
    * `reports/p21e_i8_scheduler_worker_isolation_confirmation_v1.json`,
    * per-cell `stageC_summary.json` aggregates.
* Output roots:
  * `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1`
* Manifest paths:
  * `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/fs*/p21e_i8_region_manifest_v1.json` (`2` regions)
  * `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/fs*/fs*/p21e_i8_combo_manifest_v1.json` (`24` combos)
  * `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/fs*/fs*/cell*/p21e_i8_cell_packet_manifest_v1.json` (`48` cell packets)
* Key outcomes:
  * execution-shape lock satisfied:
    * `2` region roots,
    * `24` combo roots,
    * `48` cell packet roots.
  * completeness/provenance guard passed:
    * `all_pass=true`,
    * `region_count_observed=2/2`,
    * `combo_count_observed=24/24`,
    * `cell_packet_count_observed=48/48`,
    * `sim_device_cuda_all_pass=true`.
  * scheduler contract artifacts emitted and validated:
    * assignment table rows=`24`,
    * per-device balance: `6/6/6/6` across `cuda_devices=[0,1,2,3]`,
    * worker-isolation confirmation `all_pass=true`.
  * boundary-resolution outputs:
    * cross-region counts:
      * `resolved-stable=15`,
      * `unresolved-ambiguous=9`,
      * `unstable-pocket=0`.
    * target probe row `fs0p00-tb0p50-ss0p06-sl0p50` classified:
      * `boundary_resolution_label=unresolved-ambiguous`.
* Basic interpretation (explore-only wording): I8 local refinement resolved the target neighborhood structurally (explicit local stability maps + boundary labels) while showing ambiguity concentration in low-softness rows (`0.05` dominant, `0.06` partial) without unstable-pocket formation.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not executed in E-008 by design (single-run local refinement posture; replay remains deferred unless separately promoted).
* Artifact completeness check: `pass` via `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/reports/p21e_i8_overall_completeness_report_v1.json` (`all_pass=true`, `2/2` regions, `24/24` combos, `48/48` cell packets).
* Provenance/semantic guard check: `pass`
  * `hook_source_authoritative=48/48`,
  * `levela_all_pass=48/48`,
  * `section6_all_pass=48/48`,
  * `semantic_health_preserved=48/48`,
  * `sim_device_cuda_all_pass=true`.
* Control/shift behavior check (when applicable): `pass_with_explicit_ambiguity`
  * `control_negative=48/48`,
  * `shift_negative=33/48`,
  * ambiguity rows retained fail-closed and explicitly mapped in `p21e_i8_region_local_stability_map_v1.json`.
* Validation verdict: `pass`
* Validation notes:
  * Validated contract/policy ids:
    * `stagec_row_policy_id = p21e_i8_stagec_row_summary_policy_v1`
    * `matrix_row_policy_id = p21e_i8_matrix_row_policy_v1`
    * `axis_effect_witness_policy_id = p21e_i8_axis_effect_witness_policy_v1`
    * `boundary_resolution_policy_id = p21e_i8_boundary_resolution_policy_v1`
    * `scheduler_policy_id = p21e_cuda_multigpu_scheduler_policy_v1`
    * `overall_completeness_policy_id = p21e_i8_overall_completeness_policy_v1`
    * `root_manifest_policy_id = p21e_output_manifest_policy_v1`
  * Interesting validated summary:
    * ambiguity concentration by softness:
      * `ss0p05 -> 6/6 ambiguous`,
      * `ss0p06 -> 3/6 ambiguous`,
      * `ss0p07|ss0p08 -> 0 ambiguous`,
    * ambiguity by slope was distributed (`0.35:4`, `0.42:2`, `0.50:3`), indicating softness was the stronger boundary axis in this local map.
  * Phenomenology interpretation addendum (explore-only):
    * I8 converted a single I7 ambiguity point into a mapped local boundary structure under unchanged locked-window semantics.
    * boundary behavior reads as a transition zone (below/at/above `ss0p06`) rather than a chaotic instability pocket:
      * clearly ambiguous at `ss0p05`,
      * partially mixed at `ss0p06`,
      * recovered at `ss0p07`,
      * stable at `ss0p08`.
    * negative-result significance:
      * `unstable-pocket=0` indicates the low-softness edge is primarily a boundary of locked-window interpretability, not broad semantic collapse.
    * campaign-level axis hierarchy (current evidence state):
      * coarse separators: `force_scale`,
      * local refinement separator: `softness`,
      * weaker/modulating axes in current resolution: `threshold_base` (earlier flatness) and `closure_slope` (secondary shaping here).
    * E-009 focus rationale:
      * unresolved subset is sharply localized (`ss0p05` band + retained `ss0p06` boundary rows), enabling targeted follow-up for reproducibly ambiguous vs recoverable/stable outcomes.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I8 executed cleanly under the approved boundary/scheduler contract with full artifact completeness and explicit local boundary mapping; ambiguity is localized and softness-driven (`ss0p05` dominant, `ss0p06` partial) with `unstable-pocket=0`, so follow-up can focus on a bounded interpretability boundary rather than broad instability.
* Next allowed action: Open `E-009` for targeted ambiguity resolution/replay gating on the unresolved low-softness subset (`ss0p05` band + retained `ss0p06` boundary rows) under the same locked envelope.

## Experiment E-009 - I9 Candidate Regime Report and Unresolved-Subset Replay-Gate Design (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Produce the I9 conservative candidate-regime report using the six-criteria standard from 21E, while explicitly separating unresolved low-softness boundary rows into a replay-gated follow-up set (not claim-lane promotion).
* Iteration context (`I*` from 21E): `I9`.
* Envelope/cells/windows:
  * No envelope/window changes; all evidence must be inherited from locked prior packets.
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Locked windows remain authoritative:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`,
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`.
  * Source evidence roots for I9 assembly:
    * `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1`,
    * `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1`,
    * `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1`,
    * `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1`.
* Knob plan (defaults + deltas):
  * No new sweep axes in E-009.
  * Candidate-report assembly only, with explicit unresolved-subset gate set:
    * unresolved `ss0p05` band rows from E-008,
    * retained unresolved `ss0p06` boundary rows from E-008.
  * Six candidate-regime criteria are evaluated as explicit report columns:
    * informative P20 dip behavior,
    * clean control/shift falsification,
    * stable local-window behavior,
    * strong Level-A spark/identity response,
    * multi-family Level-B joint support,
    * no fail-closed semantic/config issues.
* Expected informative outcomes:
  * One conservative I9 candidate-regime report root with deterministic manifest.
  * Per-row/region criteria matrix with explicit pass/fail flags for all six criteria.
  * Explicit separation surfaces in report:
    * spark-sensitive phenomenology,
    * effective-split support,
    * formal split certification (`not available`).
  * Candidate-set partition:
    * `candidate-split-inducing (explore-only)` set,
    * `unresolved-replay-gated` set with explicit rationale/fields.
  * Replay-gate design artifact for unresolved set:
    * required replay checks,
    * decision fields,
    * fail-closed outcomes.
* Fail-closed boundaries:
  * Explore-only semantics only; no Level-C or claim-lane wording.
  * Formal split certification remains unavailable in I9 output.
  * No silent policy changes; any scope change requires new policy id + rationale.
  * Deterministic immutable output root + manifest required.
  * No next experiment starts before E-009 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I9 scope is accepted as a conservative report-only experiment over authoritative evidence from E-004, E-005, E-006, and E-008.
  * E-009 does not execute fresh replay packets; it assembles the candidate-regime report and emits a separate replay-gate design artifact for the unresolved low-softness subset.
  * Primary candidate decision surface is locked at the region level; row-level unresolved boundary rows are handled as explicit carve-outs in a separate replay-gated subset.
* Revisions applied (if any):
  * Locked E-009 as report-only from existing evidence roots.
  * Locked candidate unit policy:
    * primary decision = region-level,
    * secondary unresolved carve-out = row-level.
  * Added required report partitions:
    * `candidate-split-inducing (explore-only)` region set,
    * `unresolved-replay-gated` row set,
    * explicit `not available` surface for formal split certification.
  * Added replay-gate design artifact requirement for unresolved rows:
    * required replay checks,
    * decision fields,
    * fail-closed outcomes,
    * no fresh execution inside E-009.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i9_candidate_regime_report_runner.py`
  * `./venv/bin/python experiments/scripts/p21e_i9_candidate_regime_report_runner.py --help`
  * `./venv/bin/python experiments/scripts/p21e_i9_candidate_regime_report_runner.py --out-root outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1`
  * validation probes (`jq`) on:
    * `reports/p21e_i9_candidate_criteria_matrix_v1.json`,
    * `reports/p21e_i9_candidate_regime_report_v1.json`,
    * `reports/p21e_i9_unresolved_replay_gate_design_v1.json`,
    * `p21e_root_manifest_v1.json`.
* Output roots:
  * `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1`
  * reports root:
    * `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports`
* Manifest paths:
  * `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/p21e_root_manifest_v1.json`
  * report index:
    * `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_report_index_v1.json`
* Key outcomes:
  * report schemas/policies emitted:
    * criteria matrix:
      * `schema_id=p21e_i9_candidate_criteria_matrix_v1`
      * `policy_id=p21e_i9_candidate_criteria_policy_v1`
    * candidate regime report:
      * `schema_id=p21e_i9_candidate_regime_report_v1`
      * `policy_id=p21e_i9_candidate_report_policy_v1`
    * unresolved replay-gate design:
      * `schema_id=p21e_i9_unresolved_replay_gate_design_v1`
      * `policy_id=p21e_i9_unresolved_replay_gate_design_policy_v1`
    * report index:
      * `schema_id=p21e_i9_report_index_v1`
      * `policy_id=p21e_i9_report_index_policy_v1`
  * report-only contract preserved:
    * `report_scope=report_only_from_authoritative_evidence`,
    * `fresh_execution_in_e009=false`.
  * criteria matrix emitted with region-primary surface:
    * `row_count=9`,
    * `candidate_count=6`,
    * `non_candidate_count=3`,
    * `primary_decision_unit=region`.
  * six-criteria pattern captured explicitly:
    * `all_six_criteria_pass=6`, `all_six_criteria_fail=3`,
    * failed regions were exactly `fs0p05-tb0p45`, `fs0p05-tb0p50`, `fs0p05-tb0p55`,
    * failing criteria on that band were `criterion_3/4/5/6` while `criterion_1/2` stayed true.
  * candidate-set partition emitted:
    * candidate region set (`explore-only`) count=`6`:
      * `fs0p00-tb0p45`, `fs0p00-tb0p50`, `fs0p00-tb0p55`, `fs0p10-tb0p45`, `fs0p10-tb0p50`, `fs0p10-tb0p55`.
    * non-candidate region set count=`3`:
      * `fs0p05-tb0p45`, `fs0p05-tb0p50`, `fs0p05-tb0p55`.
    * unresolved replay-gated row set count=`9` (low-softness subset from E-008):
      * by region: `fs0p00-tb0p50=5`, `fs0p10-tb0p50=4`,
      * by softness: `ss0p05=6`, `ss0p06=3`,
      * by slope: `sl0p35=4`, `sl0p42=2`, `sl0p50=3`,
      * by aggregate-axis-effect label: `mixed_effect=6`, `clear_effect=3`.
  * replay-gate design artifact emitted with locked decision surface:
    * required replay checks:
      * `determinism_projection_r1_r2_pass`
      * `routeb_window_stability_pass`
      * `section6_levelb_all_pass`
      * `locked_window_interpretability_recovered`
      * `consumer_compatibility_pass`
    * decision values:
      * `resolved-stable | unresolved-ambiguous | unstable`
    * fail-closed mappings:
      * `incomplete_artifacts -> unstable`
      * `semantic_or_config_drift -> unstable`
      * `hard_consumer_failure -> unstable`
      * `mixed_or_borderline_locked_window -> unresolved-ambiguous`
  * formal split certification explicitly marked:
    * `not available`.
* Basic interpretation (explore-only wording): I9 assembled a conservative candidate-regime report that keeps region-level candidate decisions stable while carving out unresolved low-softness boundary rows into an explicit replay-gated subset; no fresh evidence surface was introduced.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable in E-009 (report-only assembly from prior authoritative evidence; no new replay execution).
* Artifact completeness check: `pass`
  * required I9 report surfaces are present:
    * criteria matrix (`json/csv/md`),
    * candidate-regime report (`json/md`),
    * unresolved replay-gate design (`json/md`),
    * report index (`json/md`),
    * root manifest.
  * root manifest completeness:
    * `declared_artifacts=9`,
    * all declared artifacts have hashes in `artifact_hashes`,
    * `manifest_version_id=p21e_output_manifest_v1`.
* Provenance/semantic guard check: `pass`
  * source roots locked to E-004/E-005/E-006/E-008 only,
  * `report_scope=report_only_from_authoritative_evidence`,
  * `fresh_execution_in_e009=false`,
  * scope lock preserved across report artifacts:
    * `lane=explore_only`,
    * `non_promotion=true`,
    * `claim_surface_change_allowed=false`,
  * declared source list includes only runner + canonical upstream roots/docs:
    * `experiments/scripts/p21e_i9_candidate_regime_report_runner.py`
    * `S62`, `S65`, `S70`, `S74` authoritative roots
    * `21E`, `21F`,
  * formal split certification remains `not available`.
* Control/shift behavior check (when applicable): Not executed in E-009 (consumed from prior validated evidence roots).
* Validation verdict: `pass`
* Validation notes:
  * Validated contract/policy ids:
    * `candidate_criteria_policy_id = p21e_i9_candidate_criteria_policy_v1`
    * `candidate_report_policy_id = p21e_i9_candidate_report_policy_v1`
    * `unresolved_replay_gate_design_policy_id = p21e_i9_unresolved_replay_gate_design_policy_v1`
    * `report_index_policy_id = p21e_i9_report_index_policy_v1`
    * `root_manifest_policy_id = p21e_output_manifest_policy_v1`
    * `candidate_criteria_schema_id = p21e_i9_candidate_criteria_matrix_v1`
    * `candidate_report_schema_id = p21e_i9_candidate_regime_report_v1`
    * `unresolved_replay_gate_design_schema_id = p21e_i9_unresolved_replay_gate_design_v1`
    * `report_index_schema_id = p21e_i9_report_index_v1`
    * `root_manifest_schema_id = p21e_output_manifest_v1`
  * Decision-surface lock validated:
    * primary decision unit remained region-level (`9` rows, `6` candidates),
    * unresolved row-level carve-out emitted separately (`9` replay-gated rows).
  * Interesting validated summary:
    * all three `fs0p05/*` regions were non-candidate due to `criterion_3/4/5/6` failure while `criterion_1/2` remained true.
    * unresolved row carve-out stayed bounded to two `tb0p50` regions with softness concentration:
      * `ss0p05=6/9`,
      * `ss0p06=3/9`.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: I9 report-only assembly completed with full deterministic artifacts, preserved region-primary candidate decisions, and emitted an explicit unresolved replay-gated carve-out without mixing fresh execution surfaces.
* Next allowed action: Open follow-up replay experiment for unresolved low-softness rows (former E-009 carve-out surface) under a new execution experiment id.

## Experiment E-010 - I9 Follow-Up Unresolved-Subset Replay-Gate Execution (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Execute replay-gate evaluation for the unresolved low-softness carve-out from E-009 and classify each target row as `resolved-stable`, `unresolved-ambiguous`, or `unstable` under locked replay semantics.
* Iteration context (`I*` from 21E): `I9 follow-up`.
* Envelope/cells/windows:
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Envelope lock remains unchanged:
    * `homeostat_mode=domain`
    * `homeostat_target=A_active`
    * `homeostat_setpoint=VALUE`
    * `homeostat_gain=0.0005`
    * `homeostat_cap=0.02`
    * `homeostat_ema_gamma=0.02`
    * `homeostat_source_balance=global`
    * `homeostat_source_shape=mask_high`
    * `closure_mode=soft`
    * `domain_mode=adaptive`
    * `nonlocal_mode=on`
    * `domain-adapt-interval=3`
  * Locked windows remain authoritative:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`
  * Source design contract (authoritative):
    * `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_unresolved_replay_gate_design_v1.json`
  * Target unresolved rows (`9`):
    * `fs0p00-tb0p50-ss0p05-sl0p35`
    * `fs0p00-tb0p50-ss0p05-sl0p42`
    * `fs0p00-tb0p50-ss0p05-sl0p50`
    * `fs0p00-tb0p50-ss0p06-sl0p35`
    * `fs0p00-tb0p50-ss0p06-sl0p50`
    * `fs0p10-tb0p50-ss0p05-sl0p35`
    * `fs0p10-tb0p50-ss0p05-sl0p42`
    * `fs0p10-tb0p50-ss0p05-sl0p50`
    * `fs0p10-tb0p50-ss0p06-sl0p35`
* Knob plan (defaults + deltas):
  * Sweep set is fixed to E-009 unresolved rows only; no added combos.
  * Per combo, execute deterministic rerun pair (`r1`, `r2`) for both cells under same config.
  * Locked replay checks from E-009 design:
    * `determinism_projection_r1_r2_pass`
    * `routeb_window_stability_pass`
    * `section6_levelb_all_pass`
    * `locked_window_interpretability_recovered`
    * `consumer_compatibility_pass`
* Determinism projection contract (`r1/r2`) for this experiment:
  * Include fields:
    * dt window summaries
    * `first_dip_step`
    * dip-magnitude fields
    * `missing_in_locked_window`
    * Route-B evaluability result
    * compact Level-A summary
    * compact Level-B family rollup
    * run-health / semantic-validity flags
  * Exclude volatile fields:
    * timestamps
    * absolute paths
    * path/time-derived hashes
    * declared volatile manifest bookkeeping fields
* Consumer replay set (locked):
  * Route-B evaluability
  * local window stability
  * dt context
  * dt confidence
  * dt meta/coupling
* Execution shape (locked counts):
  * `1` experiment root
  * `2` region roots
  * `9` combo roots
  * `18` rerun roots (`r1/r2`)
  * `36` cell packet roots (`9 x 2 x 2`)
* Multi-GPU scheduler posture:
  * Use available CUDA devices with deterministic assignment and isolation:
    * one worker per device
    * immutable per-combo roots
    * no shared snapshot/video/temp/manifests across workers
    * emitted assignment table and combo-to-root map
    * failed combos do not reuse partial roots
* Expected informative outcomes:
  * Authoritative execution root:
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r1`
  * Replay decision table for all `9` rows using locked decision values:
    * `resolved-stable | unresolved-ambiguous | unstable`
  * Complete per-combo evidence for rerun determinism and consumer replay compatibility.
  * Experiment-level completeness report and deterministic root manifest.
* Fail-closed boundaries:
  * Explore-only semantics only; no claim-lane promotion language.
  * No parameter additions beyond unresolved-row target set.
  * No silent policy/surface changes; any change requires a new policy id + rationale + trace entry.
  * CUDA-only for real simulation packets; no heavy CPU substitution.
  * No next experiment starts before E-010 result-validation is logged.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * E-010 scope is accepted as the execution of the E-009 unresolved-subset replay gate over the fixed `9` low-softness rows.
  * Primary decision unit is locked to the **row level** for this experiment.
  * Projection contract, replay-check list, decision semantics, and multi-GPU isolation policy are explicitly confirmed for execution.
* Revisions applied (if any):
  * Locked decision semantics:
    * `resolved-stable` = all replay checks pass and locked-window interpretability is recovered.
    * `unresolved-ambiguous` = semantic health is preserved but locked-window interpretability remains mixed/borderline.
    * `unstable` = incomplete artifacts, semantic/config drift, hard consumer failure, or replay-check failure.
  * Locked replay-check list exactly to:
    * `determinism_projection_r1_r2_pass`
    * `routeb_window_stability_pass`
    * `section6_levelb_all_pass`
    * `locked_window_interpretability_recovered`
    * `consumer_compatibility_pass`
  * Locked decision surface to row-level replay-gate evaluation over the `9` unresolved rows only.
  * Locked validation policy ids:
    * `e010_replay_gate_policy_id = p21e_i10_unresolved_replay_gate_execution_policy_v1`
    * `e010_determinism_projection_policy_id = p21e_i10_determinism_projection_policy_v1`
    * `e010_consumer_replay_policy_id = p21e_i10_consumer_replay_policy_v1`
    * `e010_scheduler_policy_id = p21e_cuda_multigpu_scheduler_policy_v1`
  * Confirmed multi-GPU isolation requirements:
    * deterministic device assignment log,
    * combo-to-device mapping,
    * one worker per device,
    * immutable per-combo roots,
    * no reuse of partial roots on failure.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py`
  * `./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py --help`
  * failed preflight attempt:
    * `./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py --out-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r1 --cuda-devices 0,1,2,3 --max-workers 4`
  * patched rerun (authoritative):
    * `./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py --out-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2 --cuda-devices 0,1,2,3 --max-workers 4`
  * validation probes (`jq`) on:
    * `reports/p21e_i10_replay_gate_decision_table_v1.json`,
    * `reports/p21e_i10_packet_completeness_report_v1.json`,
    * `reports/p21e_i10_scheduler_device_assignment_table_v1.json`,
    * `reports/p21e_i10_scheduler_worker_isolation_confirmation_v1.json`,
    * `p21e_root_manifest_v1.json`.
* Output roots:
  * preflight failed root (non-authoritative, preserved):
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r1`
  * authoritative root:
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2`
* Manifest paths:
  * root manifest:
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/p21e_root_manifest_v1.json`
  * decision table:
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/reports/p21e_i10_replay_gate_decision_table_v1.json`
  * completeness:
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/reports/p21e_i10_packet_completeness_report_v1.json`
* Key outcomes:
  * execution-shape lock satisfied:
    * `2` region roots,
    * `9` row/combo roots,
    * `18` rerun roots,
    * `36` cell packet roots.
  * scheduler contract satisfied:
    * `cuda_devices=[0,1,2,3]`,
    * `max_workers=4`,
    * assignment table rows=`9`,
    * worker isolation confirmation `all_pass=true`.
  * completeness/provenance guard passed:
    * `all_artifacts_complete=true`,
    * `sim_device_cuda_all_pass=true`,
    * `region_count_observed=2/2`,
    * `row_count_observed=9/9`,
    * `rerun_count_observed=18/18`,
    * `cell_packet_count_observed=36/36`.
  * replay-gate decision outcomes:
    * `resolved-stable=0`,
    * `unresolved-ambiguous=0`,
    * `unstable=9`.
  * replay-check pattern:
    * `determinism_projection_r1_r2_pass=9/9`,
    * `routeb_window_stability_pass=9/9`,
    * `section6_levelb_all_pass=9/9`,
    * `locked_window_interpretability_recovered=1/9`,
    * `consumer_compatibility_pass=0/9`.
  * reason-code concentration:
    * all rows classified with `reason_code=hard_consumer_failure`.
* Basic interpretation (explore-only wording): E-010 executed the row-level replay-gate contract end-to-end on the fixed unresolved set with full deterministic artifacts and scheduler isolation; on this pass, the subset was replay-deterministic but consumer-incompatible (`0/9` consumer compatibility), producing `unstable` outcomes for all rows under the locked decision semantics.
* Failed attempt / reversal (mandatory if any):
  * `r1` preflight failed before packet execution due strict combo/region token match in new runner parsing.
  * parser check was corrected to numeric region/combo validation; rerun executed under new immutable root `r2`.
  * only `r2` is authoritative.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): `pass`
  * `determinism_projection_r1_r2_pass=9/9`,
  * no row-level semantic diff on declared projection fields.
* Artifact completeness check: `pass`
  * `all_pass=true` in `p21e_i10_packet_completeness_report_v1.json`,
  * observed counts match execution-shape lock: `2/2` regions, `9/9` rows, `18/18` reruns, `36/36` cell packets.
* Provenance/semantic guard check: `pass_with_unstable_outcome`
  * `sim_device_cuda_all_pass=true`,
  * scheduler isolation checks all pass,
  * replay decision semantics applied as locked (`row` primary decision unit),
  * outcome concentration was `unstable=9/9` due consumer incompatibility (`consumer_compatibility_pass=0/9`).
* Control/shift behavior check (when applicable): `recorded`
  * locked-window interpretability recovery recorded per row (`1/9` true, `8/9` false),
  * rows without recovered locked-window interpretability remained non-resolved under fail-closed semantics.
* Validation verdict: `pass`
* Validation notes:
  * Validated contract/policy ids:
    * `e010_replay_gate_policy_id = p21e_i10_unresolved_replay_gate_execution_policy_v1`
    * `e010_determinism_projection_policy_id = p21e_i10_determinism_projection_policy_v1`
    * `e010_consumer_replay_policy_id = p21e_i10_consumer_replay_policy_v1`
    * `e010_scheduler_policy_id = p21e_cuda_multigpu_scheduler_policy_v1`
    * `root_manifest_policy_id = p21e_output_manifest_policy_v1`
  * Interesting validated summary:
    * all rows passed determinism/routeb/section6 checks but failed consumer-compatibility gate.
    * representative row diagnostics show route-B informativeness and meta-branch support were absent in this unresolved subset (`routeb_informative=false`, `timeshift_falsification_pass=false`, meta branch-transition incomplete), driving `hard_consumer_failure` classification.

### 5) Promotion / Next Step Decision

* Decision: `hold`
* Rationale: E-010 execution and validation are complete with full artifact/scheduler integrity, but replay-gate outcomes were `unstable` for all `9` rows under locked semantics; unresolved subset did not recover into a stable or ambiguity-resolved set on this pass.
* Next allowed action: Open `E-011` for targeted consumer-failure diagnostics/remediation design on the E-010 unstable rows (without changing locked envelope semantics unless a new policy id is declared).

## Experiment E-011 - I10 Diagnostic Addendum: Split Predicate + Dip-Window Forensics (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Resolve where "split should happen" under current `v21` contracts by extracting the exact split predicate and comparing stable/unstable rows on per-step dip-window diagnostics without changing runtime semantics.
* Iteration context (`I*` from 21E): `I10` follow-up diagnostics (analysis-only, pre-remediation design).
* Envelope/cells/windows:
  * Authoritative dt source remains hook-stream `post_core_pre_closure.dt`.
  * Locked envelope unchanged from E-010 (`closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`, domain-homeostat lock set).
  * Locked windows remain authoritative:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`
  * Comparison packet families:
    * stable video rows from `S84`:
      * `fs0p00-tb0p50-ss0p08-sl0p35` (`stable_a`)
      * `fs0p10-tb0p50-ss0p08-sl0p50` (`stable_b`)
    * unstable video rows from `S84`:
      * `fs0p00-tb0p50-ss0p05-sl0p50` (`unstable_a`)
      * `fs0p10-tb0p50-ss0p05-sl0p35` (`unstable_b`)
    * split-verdict references from `S71` (stable) and `S79` (unstable).
* Knob plan (defaults + deltas):
  * No new runtime packets and no parameter changes.
  * Analysis-only extraction from existing authoritative artifacts (`S71`, `S79`, `S84`).
* Expected informative outcomes:
  * Exact split predicate recorded with code references.
  * Per-step dip-window diagnostics table for stable vs unstable rows:
    * `dt`,
    * `spark_proxy_interface_concentration`,
    * `closure_births`,
    * `closure_prunes`,
    * `n_active`.
  * Frame-step mapping for `snapshot_interval=10` packet videos.
  * Explicit availability map for requested metrics:
    * present vs absent in current per-step hook stream.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane promotion.
  * No CUDA execution and no new output roots.
  * No threshold/policy changes.
  * Use only authoritative existing roots and scripts.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Analysis-only scope accepted to answer split-predicate and dip-window evidence questions from existing artifacts.
  * No fresh packet execution is authorized or required in this experiment.
* Revisions applied (if any): None.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * code predicate extraction:
    * `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '110,145p'`
    * `nl -ba experiments/scripts/v21_section6_levelb_split_report.py | sed -n '892,980p'`
    * `nl -ba experiments/scripts/v21_dt_collapse_routeb_evaluability.py | sed -n '68,190p'`
    * `nl -ba experiments/scripts/v21_dt_collapse_routeb_window_stability.py | sed -n '146,170p'`
  * stable/unstable verdict extraction:
    * `jq` on:
      * `S71 .../section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
      * `S79 .../section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
  * per-step dip-window diagnostics extraction:
    * `python` one-shot aggregation over `S84` hook streams to compute:
      * `first_dip_step`,
      * `dt_dip_window_min`,
      * `spark_proxy_interface_concentration` mean/min,
      * window births/prunes, `n_active` mean,
      * per-step availability flags.
  * frame-step mapping extraction:
    * `python` one-shot mapping (`first_dip_step -> frame_index ~= step/10`) for `S84`.
* Output roots:
  * No new root (analysis-only).
  * Source roots consumed:
    * `outputs/p21e/S84-i10-video-examples-2026-03-11-r1`
    * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1`
    * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2`
* Manifest paths:
  * `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/reports/p21e_i10_video_examples_completeness_report_v1.json`
  * `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/fs0p00-tb0p50/fs0p00-tb0p50-ss0p08-sl0p35/cell1/section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
  * `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/fs0p00-tb0p50/fs0p00-tb0p50-ss0p05-sl0p50/r1/cell1/section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
* Key outcomes:
  * exact split semantics/predicate lock:
    * simulator runtime reports `split_semantics="none"` (no explicit split event operator in `v21` runtime contract),
    * Level-B split candidate is computed in analysis layer as:
      * `effective_split_candidate = routeb_support_ok && window_support_ok && identity_support_ok`,
      * with explicit fail-closed guard for `front_instability_only`.
  * stable vs unstable dip-window contrast from `S84`:
    * stable (`ss0p08`) rows:
      * locked-window dip detected (`cell1 first_dip_step~546/552`, `cell4 first_dip_step~429`),
      * dip-window `dt_min` collapsed (`~6e-4` to `~8e-4`),
      * interface concentration means lower (`~0.27-0.38`).
    * unstable (`ss0p05`) rows:
      * `first_dip_step=missing_in_locked_window` for both cells,
      * dip-window `dt_min` flat at baseline step size (`0.00625`),
      * interface concentration means high (`~0.88-0.94`).
  * frame-step mapping (`snapshot_interval=10`):
    * frame `k` corresponds to step `10*k`,
    * stable dip anchors align near:
      * cell1: frames `54-56`,
      * cell4: frames `42-43`,
    * unstable rows have no locked-window dip frame target.
  * requested per-step metric availability:
    * available in hook stream:
      * `dt`, `spark_proxy_interface_concentration`, `closure_births`, `closure_prunes`, `n_active`, `mask_churn`.
    * not present per-step in current hook stream:
      * `spark_score_mean/max`,
      * spark occupancy pixel counts,
      * neck/pinch metrics,
      * lobe/connected-component count,
      * explicit split-candidate/blocking flags.
* Basic interpretation (explore-only wording): The unstable videos are structured (not random collapse), but current split adjudication remains blocked because unstable rows fail Route-B informativeness/window-stability gates while identity-support remains present; current contracts therefore classify them as fail-closed front-instability-only rather than effective split behavior.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not executed in E-011 (analysis-only). Existing E-010 determinism results were consumed unchanged.
* Artifact completeness check: `pass`
  * all referenced artifacts resolved from authoritative roots (`S71`, `S79`, `S84`),
  * no missing source files in the diagnostic extraction path.
* Provenance/semantic guard check: `pass`
  * no runtime or policy mutation occurred,
  * all conclusions trace to existing artifacts and source code references,
  * explore-only semantics preserved.
* Control/shift behavior check (when applicable): `pass`
  * stable witness (`S71`) confirms full Route-B/window support in effective-split candidate rows,
  * unstable witness (`S79`) confirms routeb/window failures and `front_instability_only` fail-closed status.
* Validation verdict: `pass`
* Validation notes:
  * Validated policy/projection ids referenced in this diagnostic:
    * `levelb_split_report_policy_id = v21_section6_levelb_split_report_gate_v2`
    * `levelb_split_config_id = v21_level_b_split_config_default_explore_v1`
    * `routeb_policy_id = v21_dt_collapse_routeb_evaluability_packets_v1`
    * `routeb_window_stability_policy_id = v21_dt_collapse_routeb_window_stability_local_neighborhood_v1`
    * `split_semantics_lock = none` (runtime lineaged lock in `simulation-v21-cuda.py`)
  * Key validated asymmetry:
    * stable row example (`S71`) meets all three split-candidate supports,
    * unstable row examples (`S79`) preserve identity-support but fail routeb/window supports, which is sufficient to block split-candidate status under fail-closed semantics.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: Diagnostic objective is complete and mechanically logged: exact split predicate is now explicit, stable/unstable per-step dip-window contrast is evidenced, and missing per-step split-topology witnesses are enumerated.
* Next allowed action: Open `E-012` proposal for instrumentation-layer extension (per-step spark occupancy, neck/pinch, connected-component/lobe witnesses, explicit split-blocking flags) under a new policy id while preserving locked envelope semantics.

## Experiment E-012 - I10 Diagnostic Follow-Up: Time-Aligned Interface Sheet (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Build a time-aligned stable-vs-unstable comparison sheet around locked dip windows to test whether inward migration coincides with replacement of dt-collapse by persistent high interface concentration.
* Iteration context (`I*` from 21E): `I10` diagnostics follow-up.
* Envelope/cells/windows:
  * Source root lock: `outputs/p21e/S84-i10-video-examples-2026-03-11-r1`.
  * Locked windows:
    * `cell1`: dip `[500,600]`
    * `cell4`: dip `[400,500]`
  * Row set lock:
    * stable: `stable_a`, `stable_b`
    * unstable: `unstable_a`, `unstable_b`
  * Frame mapping lock:
    * `snapshot_interval=10`, `frame k -> step 10*k`
* Knob plan (defaults + deltas):
  * No runtime packet execution.
  * Analysis-only extraction from existing hook streams.
  * Metrics to emit:
    * `dt`
    * `spark_proxy_interface_concentration`
    * `closure_births`
    * `closure_prunes`
    * `mask_churn`
    * `n_active`
    * frame/step alignment fields.
* Expected informative outcomes:
  * Long-form per-step sheet for all 8 packets across locked dip windows.
  * Per-packet and regime-group summaries.
  * Explicit replacement-test verdict for:
    * "inward migration replaces dt-collapse with persistent high interface concentration."
* Fail-closed boundaries:
  * Explore-only semantics.
  * No policy/threshold changes to runtime contracts.
  * No CUDA execution.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Scope accepted as analysis-only follow-up from E-011 using authoritative `S84` evidence.
  * Output root and schema surfaces are deterministic and auditable.
* Revisions applied (if any): None.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `python -m py_compile experiments/scripts/p21e_i10_interface_sheet_builder.py`
  * `./venv/bin/python experiments/scripts/p21e_i10_interface_sheet_builder.py --out-root outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1`
  * `jq` validation probes on:
    * `reports/p21e_i10_interface_replacement_test_v1.json`
    * `reports/p21e_i10_interface_sheet_packet_summary_v1.json`
    * `p21e_root_manifest_v1.json`
* Output roots:
  * authoritative:
    * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1`
* Manifest paths:
  * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_sheet_rows_v1.json`
  * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_sheet_rows_v1.csv`
  * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_sheet_packet_summary_v1.json`
  * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_frame_alignment_table_v1.json`
  * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_replacement_test_v1.json`
* Key outcomes:
  * artifact counts:
    * per-step sheet rows: `808` (`8 packets * 101 steps`)
    * packet summaries: `8`
    * alignment rows: `8`
  * grouped summary (means):
    * `stable_cell1`: `dt_collapse_fraction_mean=0.341584`, `interface_concentration_mean=0.374554`, `interface_high_fraction_mean=0.0`
    * `stable_cell4`: `dt_collapse_fraction_mean=0.420792`, `interface_concentration_mean=0.273006`, `interface_high_fraction_mean=0.0`
    * `unstable_cell1`: `dt_collapse_fraction_mean=0.0`, `interface_concentration_mean=0.879617`, `interface_high_fraction_mean=1.0`
    * `unstable_cell4`: `dt_collapse_fraction_mean=0.0`, `interface_concentration_mean=0.930487`, `interface_high_fraction_mean=1.0`
  * replacement test verdict:
    * `yes` overall,
    * `cell1`: detected,
    * `cell4`: detected.
* Basic interpretation (explore-only wording): On this locked-window comparison, unstable rows are not random-noise failures; they systematically replace dt-collapse visibility with persistent high interface occupancy/concentration, while stable rows retain dt-collapse and low interface concentration in the same windows.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (analysis-only from fixed source root).
* Artifact completeness check: `pass`
  * `rows_count_observed=808` (expected `808`)
  * `packet_count_observed=8` (expected `8`)
  * `alignment_count_observed=8` (expected `8`)
  * root manifest present with artifact hashes.
* Provenance/semantic guard check: `pass`
  * source root fixed to authoritative `S84`,
  * no runtime/policy drift introduced,
  * explore-only semantics preserved.
* Control/shift behavior check (when applicable): Not directly re-adjudicated; this experiment is dip-window-aligned comparative diagnostics only.
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids:
    * `interface_sheet_policy_id = p21e_i10_interface_sheet_policy_v1`
    * `rows_schema_id = p21e_i10_interface_sheet_rows_v1`
    * `summary_schema_id = p21e_i10_interface_sheet_summary_v1`
    * `alignment_schema_id = p21e_i10_frame_alignment_table_v1`
    * `replacement_schema_id = p21e_i10_interface_replacement_test_v1`
    * `root_manifest_schema_id = p21e_output_manifest_v1`
  * tested question:
    * "does inward migration coincide with replacement of dt-collapse by persistent high interface concentration?"
    * verdict: `yes`.
  * interpretation partition (explore-only):
    * `stable candidate regime`: dt-collapse-legible in locked windows with low/moderate interface concentration and no sustained high-interface occupancy (`E-006` replay-stable and consumer-compatible support chain).
    * `interior-boundary failure regime`: replay-stable low-softness rows with locked-window dt-collapse absent and persistently high interface occupancy/concentration, but consumer-inadmissible under current Route-B/local-stability predicates (`E-010` unresolved subset).
    * formal split certification remains unavailable in this experiment.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: The targeted time-aligned diagnostic objective is complete with deterministic artifacts and a clear stable-vs-unstable separation pattern supporting the replacement hypothesis, and it now explicitly records two operationally distinct regimes (Route-B-legible stable candidate regime vs interior-boundary failure regime) without changing policy semantics.
* Next allowed action: Open report-addendum execution (`E-013`) to formalize the two-regime distinction (Route-B-legible split support vs interface-replacement boundary regime) from authoritative `E-012` metrics/video alignment.

## Experiment E-013 - I10 Report Addendum: Route-B-Legible vs Interface-Replacement Regime Distinction (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Materialize a short campaign addendum that formalizes two observational regimes from existing authoritative evidence without changing policies: (a) Route-B-legible split-support regime and (b) interface-replacement boundary regime.
* Iteration context (`I*` from 21E): `I10` report-only addendum follow-up.
* Envelope/cells/windows:
  * Source roots lock:
    * `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1`
    * `outputs/p21e/S84-i10-video-examples-2026-03-11-r1`
  * Locked windows remain those used in `E-012`:
    * `cell1` dip `[500,600]`
    * `cell4` dip `[400,500]`
* Knob plan (defaults + deltas):
  * No runtime packet execution.
  * No policy/threshold changes.
  * Emit report artifacts only (`json`, `md`, root manifest).
* Expected informative outcomes:
  * Regime-distinction addendum that records:
    * stable regime signatures (dt-collapse-legible + low/moderate interface concentration),
    * unstable regime signatures (dt-collapse-absent + persistent high interface concentration/occupancy),
    * replacement-test verdict and video-aligned anchors,
    * explicit note that formal split certification remains unavailable.
* Fail-closed boundaries:
  * Explore-only semantics.
  * Analysis-only from authoritative roots.
  * No new split semantics and no claim-lane promotion.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Scope accepted as report-only artifact assembly from validated E-012 evidence and fixed video-alignment context.
  * Primary output requirement is a self-contained addendum that preserves current policy semantics.
* Revisions applied (if any): None.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * one-shot builder:
    * `./venv/bin/python - <<'PY' ... writes outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1 ... PY`
  * validation probes:
    * `ls -R outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1`
    * `jq` on:
      * `reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.json`
      * `p21e_root_manifest_v1.json`
* Output roots:
  * authoritative:
    * `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1`
* Manifest paths:
  * `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1/reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.json`
  * `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1/reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.md`
* Key outcomes:
  * replacement verdict carried forward as `yes` (`cell1=true`, `cell4=true`).
  * regime-distinction metrics formalized:
    * stable:
      * `cell1 dt_collapse_fraction_mean=0.341584`, `interface_concentration_mean=0.374554`, `interface_high_fraction_mean=0.0`
      * `cell4 dt_collapse_fraction_mean=0.420792`, `interface_concentration_mean=0.273006`, `interface_high_fraction_mean=0.0`
    * unstable:
      * `cell1 dt_collapse_fraction_mean=0.0`, `interface_concentration_mean=0.879617`, `interface_high_fraction_mean=1.0`
      * `cell4 dt_collapse_fraction_mean=0.0`, `interface_concentration_mean=0.930487`, `interface_high_fraction_mean=1.0`
  * video-aligned anchors captured:
    * stable nearest dip frames: `cell1=[55]`, `cell4=[43]`
    * unstable missing-in-locked-window rows: `4/4`.
* Basic interpretation (explore-only wording): The addendum formalizes a bifurcated observational surface: Route-B-legible stable regime remains dt-collapse-visible and consumer-admissible, while low-softness unstable rows express a replay-stable interiorized high-interface regime that replaces locked-window dt-collapse visibility but remains consumer-inadmissible under current predicates.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (report-only from fixed evidence roots).
* Artifact completeness check: `pass`
  * addendum `json/md` present,
  * root manifest present with artifact hashes.
* Provenance/semantic guard check: `pass`
  * source roots locked to `S86` and `S84`,
  * no runtime or policy mutation,
  * formal split remains explicitly `not_available`.
* Control/shift behavior check (when applicable): Not re-adjudicated in E-013 (inherits E-012/E-010 validated evidence surfaces).
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids:
    * `addendum_policy_id = p21e_i10_routeb_vs_interface_addendum_policy_v1`
    * `addendum_schema_id = p21e_i10_routeb_vs_interface_regime_addendum_v1`
    * `manifest_schema_id = p21e_output_manifest_v1`
  * locked split-predicate references retained:
    * `levelb_split_report_policy_id = v21_section6_levelb_split_report_gate_v2`
    * `routeb_policy_id = v21_dt_collapse_routeb_evaluability_packets_v1`
    * `routeb_window_stability_policy_id = v21_dt_collapse_routeb_window_stability_local_neighborhood_v1`
    * `split_semantics_lock = none`.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: Requested report-only addendum is complete with deterministic artifacts and explicit regime-partition semantics anchored to validated metrics and video alignment, while preserving explore-only non-promotion discipline.
* Next allowed action: Open instrumentation proposal (`E-014`) for per-step spark occupancy/topology witnesses (neck/pinch + connected components + explicit split-blocking flags) under a new policy id.

## Experiment E-014 - I11 Instrumentation Extension Proposal: Split-Adjacent Topology Witnesses (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Add per-step topology witnesses needed to test the split-adjacent hypothesis directly, by extending v21 telemetry surfaces with explicit spark-occupancy/topology fields while preserving locked-envelope semantics.
* Iteration context (`I*` from 21E): `I11` post-E013 instrumentation extension.
* Envelope/cells/windows:
  * Envelope lock unchanged:
    * `homeostat_mode=domain`
    * `homeostat_target=A_active`
    * `homeostat_setpoint=VALUE`
    * `homeostat_gain=0.0005`
    * `homeostat_cap=0.02`
    * `homeostat_ema_gamma=0.02`
    * `homeostat_source_balance=global`
    * `homeostat_source_shape=mask_high`
    * `closure_mode=soft`
    * `domain_mode=adaptive`
    * `nonlocal_mode=on`
    * `domain-adapt-interval=3`
  * Locked windows remain authoritative:
    * `cell1`: control `[300,400]`, dip `[500,600]`, shift `[600,700]`
    * `cell4`: control `[250,350]`, dip `[400,500]`, shift `[500,600]`
  * Target row families for first instrumentation pass:
    * stable anchors (Route-B-legible):
      * `fs0p00-tb0p50-ss0p08-sl0p35`
      * `fs0p10-tb0p50-ss0p08-sl0p50`
    * unstable boundary anchors (interface-replacement):
      * `fs0p00-tb0p50-ss0p05-sl0p50`
      * `fs0p10-tb0p50-ss0p05-sl0p35`
* Knob plan (defaults + deltas):
  * Parameter semantics unchanged for the four anchor rows.
  * New instrumentation policy lock:
    * `instrumentation_policy_id = p21e_i11_split_topology_witness_policy_v1`
  * Per-step schema/projection lock:
    * `per_step_schema_id = p21e_i11_split_topology_per_step_v1`
    * `rerun_projection_policy_id = p21e_i11_split_topology_rerun_projection_v1`
  * Mechanical topology definitions (locked for E-014):
    * mask source:
      * binary interface mask derived from the per-step interface lens used for `spark_proxy_interface_concentration` (`mask_high` lineage).
    * binarization rule:
      * `interface_mask = (interface_signal > 0)` at the simulation grid step.
    * connected components:
      * connectivity fixed to `8-neighbor`,
      * border-touch components retained (not dropped),
      * `min_component_size_px = 1` (no area pruning in this first pass).
    * lobe count:
      * defined as connected-component count on the same `8-neighbor` interface mask after one fixed cleanup op:
      * cleanup = fill single-pixel holes only (no dilation/erosion sweep).
    * neck width:
      * measured in `px` on the dominant component as the minimum cross-section width along its skeletonized medial path.
    * pinch score:
      * normalized scalar `pinch_score = 1 - (neck_width_px / max_width_px_dominant_component)` clipped to `[0,1]`.
  * Witness layering (locked):
    * raw per-step witnesses:
      * `routeb_window_dip_present`
      * `window_shift_negative`
      * `spark_mask_active_px`
      * `spark_mask_interface_px`
      * `spark_mask_interface_fraction`
      * `spark_component_count`
      * `spark_largest_component_px`
      * `spark_largest_component_fraction`
      * `spark_lobe_count`
      * `spark_neck_width_px`
      * `spark_pinch_score`
    * derived split-block outputs:
      * `split_block_reason_codes[]`
      * `split_block_front_instability_only`
      * `split_block_routeb_missing`
      * `split_block_window_stability_missing`
    * precedence for derived flags:
      * `routeb_missing` and `window_stability_missing` asserted first from raw witnesses,
      * `front_instability_only` asserted only when instability witness is true and the first two flags are false.
* Expected informative outcomes:
  * Self-contained witness definitions with deterministic field semantics and declared units.
  * Instrumented packet surface that allows time-aligned comparison of:
    * dt-collapse visibility,
    * interface concentration/occupancy,
    * neck/pinch/component behaviors,
    * explicit split-blocking flags.
  * Explicit split of execution phases:
    * Phase A: non-CUDA schema/policy implementation + report-only validation.
    * Phase B: CUDA anchor-packet execution only after Phase A validation pass is logged.
  * Formal distinction remains explore-only:
    * Route-B-legible split support vs interface-replacement boundary regime.
* Fail-closed boundaries:
  * Explore-only semantics; no claim-lane promotion.
  * Existing adjudication semantics unchanged unless a new explicit policy id is introduced in a later experiment.
  * Phase B execution is blocked until Phase A validation closure is logged.
  * CUDA required for real simulation packets in Phase B.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * I11 scope accepted as an instrumentation-extension experiment focused on per-step topology witnesses for split-adjacent analysis.
  * Authorization is split into two locked phases:
    * Phase A = schema/policy/mechanical-definition lock and non-CUDA validation.
    * Phase B = CUDA execution on four anchor rows only after Phase A validation passes.
  * Existing adjudication semantics remain unchanged in E-014.
* Revisions applied (if any):
  * Locked topology mechanics:
    * connected-components fixed to `8-neighbor`,
    * lobe-count method fixed to cleaned-mask connected-component procedure,
    * neck/pinch witnesses fixed to explicit geometric definitions and units,
    * split-block reason-code taxonomy and precedence fixed.
  * Locked witness layering:
    * raw per-step witnesses emitted separately from derived split-block flags.
  * Locked schema/policy ids:
    * `instrumentation_policy_id = p21e_i11_split_topology_witness_policy_v1`
    * `per_step_schema_id = p21e_i11_split_topology_per_step_v1`
    * `rerun_projection_policy_id = p21e_i11_split_topology_rerun_projection_v1`
  * Locked execution minimums for Phase B:
    * `4` anchor packets total (`2 stable`, `2 unstable`),
    * per-packet artifacts required:
      * instrumented telemetry JSONL,
      * per-step witness sheet JSON/CSV,
      * packet summary JSON/MD,
      * packet manifest.
    * experiment-level artifacts required:
      * stable-vs-unstable comparison table,
      * witness completeness report,
      * schema/policy definition artifact,
      * root manifest.
  * Locked multi-GPU scheduler policy reuse when parallel execution is used:
    * `p21e_cuda_multigpu_scheduler_policy_v1` with deterministic device assignment log and worker isolation confirmation.
  * Phase-B execution approval recorded:
    * explicit user approval granted on `2026-03-11` after Phase-A validation closure.
* Execution authorization: `yes for Phase A only`; `Phase B` authorized only after Phase A validation is logged.

### 3) Execution + Basic Interpretation

* Exact commands:
  * Phase A (non-CUDA):
    * `./venv/bin/python -m py_compile experiments/scripts/p21e_i11_phasea_definition_builder.py`
    * `./venv/bin/python experiments/scripts/p21e_i11_phasea_definition_builder.py --out-root outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1`
  * Phase B preflight:
    * `./venv/bin/python -m py_compile simulations/active/simulation-v21-cuda.py`
    * `./venv/bin/python -m py_compile experiments/scripts/p21e_i11_phaseb_anchor_runner.py`
  * Phase B CUDA execution (escalated):
    * `/usr/bin/time -f 'wall_seconds=%e' ./venv/bin/python experiments/scripts/p21e_i11_phaseb_anchor_runner.py --out-root outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1 --headless-steps 1000 --snapshot-interval 10 --field-downsample 4 --field-interval 1 --cuda-devices 0,1,2,3 --max-workers 4`
  * validation probes (`jq`, `cat`) on Phase B root:
    * `p21e_root_manifest_v1.json`
    * `reports/p21e_i11_phaseb_witness_completeness_report_v1.json`
    * `reports/p21e_i11_phaseb_stable_vs_unstable_comparison_v1.json`
    * `reports/p21e_i11_phaseb_scheduler_table_v1.json`
* Output roots:
  * Phase A root:
    * `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1`
  * authoritative Phase B root:
    * `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1`
* Manifest paths:
  * Phase A:
    * `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/p21e_root_manifest_v1.json`
    * `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/reports/p21e_i11_split_topology_phasea_status_v1.json`
  * Phase B:
    * `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/p21e_root_manifest_v1.json`
    * `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_scheduler_table_v1.json`
    * `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_schema_policy_binding_v1.json`
    * `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_stable_vs_unstable_comparison_v1.json`
    * `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_witness_completeness_report_v1.json`
* Key outcomes:
  * Phase A gate results (locked):
    * `phase_a_pass=true`
    * `phase_b_ready=false`
  * Phase B execution results:
    * wall time: `338.77s`,
    * scheduler: `4` combos assigned deterministically to CUDA devices `0,1,2,3` (`max_workers=4`),
    * packet coverage: `8` cell packets (`4` combos × `2` cells),
    * per-step witness rows: `8000` total (`1000` per packet),
    * completeness: `all_required_artifacts_complete=true`,
    * CUDA provenance: `8/8` packet run summaries report `sim_device=cuda`.
  * Phase B comparison surface emitted and bound to Phase-A schema/policy artifacts.
* Basic interpretation (explore-only wording): E-014 now has a complete instrumentation surface over the four anchor packets under locked semantics. The packet set is mechanically complete and consumer-ready for next-step interpretation, while keeping explore-only boundaries and unchanged adjudication policies.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not executed in E-014 (single-run instrumentation experiment).
* Artifact completeness check: `pass`
  * Phase A definition/audit root present and complete.
  * Phase B completeness report confirms:
    * `all_required_artifacts_complete=true`,
    * `combo_count_observed=4`,
    * `cell_packet_count_observed=8`.
* Provenance/semantic guard check: `pass`
  * Phase A remained non-CUDA as required.
  * Phase B packet execution is CUDA-only (`sim_device=cuda` on all packet summaries).
  * Scheduler isolation/deterministic assignment is logged under `p21e_cuda_multigpu_scheduler_policy_v1`.
* Control/shift behavior check (when applicable): `pass`
  * packet-level witness sheets include `routeb_window_dip_present` and `window_shift_negative` raw fields for all rows.
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids validated:
    * `instrumentation_policy_id = p21e_i11_split_topology_witness_policy_v1`
    * `per_step_schema_id = p21e_i11_split_topology_per_step_v1`
    * `rerun_projection_policy_id = p21e_i11_split_topology_rerun_projection_v1`
    * `scheduler_policy_id = p21e_cuda_multigpu_scheduler_policy_v1`
  * Phase A and Phase B artifacts are hash-bound via:
    * `reports/p21e_i11_phaseb_schema_policy_binding_v1.json`.
  * interpretation update (explore-only):
    * stable anchors are Route-B-legible in the new witness surface:
      * `routeb_window_dip_present_fraction=1.0` for both cells,
      * `split_block_routeb_missing_fraction=0.0` and `split_block_window_stability_missing_fraction=0.0`,
      * wider-neck / lower-pinch tendency relative to unstable anchors.
    * unstable anchors are fail-closed in a structured way:
      * `routeb_window_dip_present_fraction=0.0` for both cells,
      * `split_block_routeb_missing_fraction=1.0` and `split_block_window_stability_missing_fraction=1.0`,
      * narrower-neck / higher-pinch tendency, with stronger topology fragmentation signal on `cell4` (`spark_component_count_mean` separation).
    * this indicates the new topology witness layer does not only restate prior labels; it adds mechanistic context for why the low-softness boundary regime remains split-adjacent yet operationally blocked.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: E-014 completed both locked phases with validated schema/policy semantics (Phase A) and complete CUDA anchor-packet instrumentation outputs (Phase B), including scheduler isolation logs and full artifact manifests; the resulting witness surface now shows a clean stable-vs-unstable split across routeb presence, split-block flags, and neck/pinch/component topology signatures.
* Next allowed action: Open `E-015` for interpretation-focused analysis that tests whether topology witnesses only mirror prior regime labels or provide a stronger mechanistic explanation for split-adjacent yet fail-closed unstable behavior.

## Experiment E-015 - I12 Interpretation Audit: Legacy Gates vs Topology Explanatory Value (2026-03-11)

### 1) Proposal

* Goal/hypothesis: Evaluate whether E-014 topology witnesses only restate legacy Route-B/block distinctions, or add explanatory mechanistic structure for stable vs unstable anchor regimes.
* Iteration context (`I*` from 21E): `I12` topology witness interpretation audit.
* Envelope/cells/windows:
  * Source root lock: `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1`.
  * No runtime envelope/window changes; interpretation-only analysis over emitted packet summaries and witness rows.
  * Anchor packet scope: `4` combos × `2` cells = `8` packets.
* Knob plan (defaults + deltas):
  * No runtime simulation execution.
  * Build deterministic analysis packet with:
    * packet feature table,
    * legacy-signature saturation check,
    * topology effect table by cell,
    * stepwise reason-code/topology context,
    * explanatory-value verdict artifact.
* Expected informative outcomes:
  * Explicit evidence on legacy signature saturation state.
  * Quantified topology deltas by cell and regime.
  * Verdict on explanatory value:
    * `topology_mostly_restates_legacy_split` or
    * `topology_adds_mechanistic_context`.
* Fail-closed boundaries:
  * Explore-only semantics.
  * No policy/threshold changes.
  * No CUDA execution.
  * Immutable output root + manifest with hashes.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Scope accepted as interpretation-only follow-up over authoritative E-014 outputs.
  * User authorization to proceed was provided explicitly in-session.
* Revisions applied (if any): None.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * `./venv/bin/python -m py_compile experiments/scripts/p21e_i11_e015_interpretation_builder.py`
  * initial run:
    * `./venv/bin/python experiments/scripts/p21e_i11_e015_interpretation_builder.py --source-root outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1 --out-root outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r1`
  * script wording correction + rerun:
    * `apply_patch` to adjust verdict interpretation string when `topology_cell_specific_asymmetry_present=false`
    * `./venv/bin/python -m py_compile experiments/scripts/p21e_i11_e015_interpretation_builder.py`
    * `./venv/bin/python experiments/scripts/p21e_i11_e015_interpretation_builder.py --source-root outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1 --out-root outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2`
  * validation probes (`jq`, `ls`) on:
    * `S92...r2/p21e_root_manifest_v1.json`
    * `S92...r2/reports/p21e_i11_e015_legacy_signature_saturation_v1.json`
    * `S92...r2/reports/p21e_i11_e015_topology_effects_by_cell_v1.json`
    * `S92...r2/reports/p21e_i11_e015_stepwise_context_v1.json`
    * `S92...r2/reports/p21e_i11_e015_explanatory_value_report_v1.json`
* Output roots:
  * exploratory attempt:
    * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r1`
  * authoritative:
    * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2`
* Manifest paths:
  * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2/p21e_root_manifest_v1.json`
  * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2/reports/p21e_i11_e015_packet_feature_table_v1.json`
  * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2/reports/p21e_i11_e015_legacy_signature_saturation_v1.json`
  * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2/reports/p21e_i11_e015_topology_effects_by_cell_v1.json`
  * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2/reports/p21e_i11_e015_stepwise_context_v1.json`
  * `outputs/p21e/S92-e015-i11-interpretation-audit-2026-03-11-r2/reports/p21e_i11_e015_explanatory_value_report_v1.json`
* Key outcomes:
  * packet count validated: `8/8`.
  * legacy signature state:
    * stable signature set: `[(true, 0.0, 0.0)]`
    * unstable signature set: `[(false, 1.0, 1.0)]`
    * `legacy_signature_saturated=true`.
  * explanatory verdict:
    * `verdict=topology_adds_mechanistic_context`
    * `topology_continuous_dynamic_range_present=true`
    * `topology_cell_specific_asymmetry_present=false`.
  * topology effect highlights (unstable minus stable means):
    * `spark_component_count_mean`: `cell1=-1.764`, `cell4=-40.26` (strong magnitude separation, larger on `cell4`),
    * `spark_neck_width_px_mean`: `cell1=+0.0156`, `cell4=+0.159`,
    * `spark_pinch_score_mean`: `cell1=-0.0519`, `cell4=-0.0215`.
  * stepwise reason-code context:
    * stable aggregate reason codes: `front_instability_only=2904`,
    * unstable aggregate reason codes: `routeb_missing=4000`, `window_stability_missing=4000`.
* Basic interpretation (explore-only wording): Legacy gates remain the primary fail-closed discriminator and are saturated at packet level, while topology witnesses add continuous descriptors and effect magnitudes (especially component-count separation on `cell4`) that provide additional mechanistic context for regime behavior.
* Failed attempt / reversal (mandatory if any):
  * `S92...r1` generated with an over-specific interpretation string ("cell-specific") even when asymmetry flag was false.
  * Reversed by patching wording logic and re-emitting authoritative `S92...r2` with corrected interpretation text.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (analysis-only report build).
* Artifact completeness check: `pass`
  * root manifest present,
  * all required report artifacts present under authoritative `r2`,
  * packet count observed `8` matches expected `8`.
* Provenance/semantic guard check: `pass`
  * source root fixed to `S91`,
  * no runtime/CUDA execution in E-015,
  * no policy mutations beyond interpretation artifacts.
* Control/shift behavior check (when applicable): `pass`
  * inherited Route-B/split-block witnesses remain consistent with E-014 packet summaries.
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids:
    * `e015_policy_id = p21e_i11_e015_topology_interpretation_policy_v1`
    * `manifest_schema_id = p21e_output_manifest_v1`
  * explanatory verdict source:
    * `reports/p21e_i11_e015_explanatory_value_report_v1.json`.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: E-015 completed the interpretation audit with deterministic artifacts, confirmed legacy gate saturation, and showed topology witnesses contribute additional continuous/mechanistic context beyond binary gate signatures while preserving explore-only semantics.
* Next allowed action: Open `E-016` for focused interpretation follow-up on reason-code behavior and topology feature directional consistency under the locked E-014 witness surface (still without policy mutation).

## Experiment E-016 - I16 Reason-Code Transition and Topology Directionality Audit (2026-03-13)

### 1) Proposal

* Goal/hypothesis: Evaluate whether topology witness dynamics are directionally consistent and interpretable relative to reason-code transitions, rather than being only static regime correlates.
* Iteration context (`I*` from 21E): `I16` interpretation follow-up under locked `E-014/E-015` witness surface.
* Envelope/cells/windows:
  * Source roots fixed to authoritative prior outputs:
    * `E-014` Phase B anchor packets (`S91`),
    * `E-015` interpretation artifacts (`S92`),
    * optional contextual support from `E-013` addendum and `E-012` interface sheet.
  * No runtime envelope/window mutation.
  * No fresh simulation packets in proposal scope.
* Knob plan (defaults + deltas):
  * report-only analysis over existing witness fields and reason-code traces.
  * no threshold/policy changes.
* Expected informative outcomes:
  * Reason-code behavior map over time:
    * `routeb_missing`,
    * `window_stability_missing`,
    * `front_instability_only`.
  * Directional consistency check across `cell1`/`cell4` for topology features when moving stable -> unstable.
  * Minimal explanatory bundle assessment:
    * `spark_component_count`,
    * `spark_neck_width_px`,
    * `spark_pinch_score`,
    * optional control: largest-component fraction.
* Fail-closed boundaries:
  * explore-only semantics; no claim-lane promotion.
  * no split-policy mutation.
  * no fresh runtime/CUDA execution in E-016 unless opened as a later experiment with new authorization.
  * deterministic immutable output root + manifest required.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Scope accepted as the correct next question after `E-015`: directional interpretability relative to reason-code transitions.
  * Legacy gate saturation and topology dynamic-range premises are accepted from prior validated artifacts.
  * Experiment remains interpretation/report-only at this stage.
* Revisions applied (if any):
  * Locked three analysis questions:
    * reason-code behavior over time,
    * cross-cell directional consistency,
    * minimal explanatory bundle extraction.
  * Locked witness bundle priority:
    * component count, neck width, pinch score (+ optional largest-component fraction control).
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * semantic parity checks (`S91/S92` vs reconstruction `S100`) on core JSON reports:
    * `./venv/bin/python - <<'PY' ... scrubbed JSON equivalence checks for E014/E015 ... PY`
  * E-016 report build from reconstruction roots:
    * `./venv/bin/python experiments/scripts/p21e_i16_reasoncode_directionality_builder.py --e014-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e014-phaseb-anchor-packets --e015-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit --out-root outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1`
  * artifact validation probes:
    * `find outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1 -maxdepth 2 -type f | sort`
    * `cat` on all emitted report JSON files + root manifest.
* Output roots:
  * authoritative:
    * `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1`
* Manifest paths:
  * `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_reasoncode_transition_behavior_v1.json`
  * `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_directional_consistency_matrix_v1.json`
  * `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_minimal_explanatory_bundle_v1.json`
  * `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_directionality_interpretation_report_v1.json`
* Key outcomes:
  * parity gate before execution:
    * `E015` report JSON set is semantically equivalent between `S92-r2` and `S100/e015` (after volatile path/time field exclusions),
    * `E014` core report semantics are equivalent; scheduler table differences are only generated timestamp and root-path strings.
  * transition behavior:
    * `row_count=8`, `reason_code_transition_consistent=true`,
    * stable profile: `routeb_window_dip_present` first-step presence `1.0`, `routeb_missing/window_stability_missing` first-step presence `0.0`,
    * unstable profile: `routeb_window_dip_present` first-step presence `0.0`, `routeb_missing/window_stability_missing` first-step presence `1.0`.
  * directional matrix:
    * `directional_consistency_supported=true`,
    * sign-consistent across both cells for all audited features (`component_count`, `neck_width_px`, `pinch_score`, `largest_component_fraction`).
  * minimal explanatory bundle:
    * recommended primary bundle:
      * `spark_neck_width_px_mean`,
      * `spark_component_count_mean`,
      * `spark_pinch_score_mean`,
    * recommended control:
      * `spark_largest_component_fraction_mean`.
  * interpretation verdict:
    * `verdict=directional_consistency_supported`.
* Basic interpretation (explore-only wording): On the locked anchor packet set, reason-code transitions and topology deltas move in a consistent direction between stable and unstable regimes, supporting a compact explanatory bundle that extends beyond binary gate saturation without mutating split semantics.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (report-only audit; no new packet reruns).
* Artifact completeness check: `pass`
  * root manifest and all required report artifacts are present:
    * transition behavior (`json/csv`),
    * directional consistency matrix (`json/csv`),
    * minimal explanatory bundle (`json`),
    * directionality interpretation report (`json/md`).
  * manifest checks:
    * `packet_rows_expected=8`,
    * `packet_rows_observed=8`,
    * `reason_code_transition_consistent=true`,
    * `directional_consistency_supported=true`.
* Provenance/semantic guard check: `pass`
  * no CUDA execution was performed in E-016,
  * source roots were explicitly pinned to `S100/e014` and `S100/e015`,
  * parity gate confirmed semantic equivalence against canonical `S91/S92` evidence for core report surfaces.
* Control/shift behavior check (when applicable): `pass`
  * stable rows remain Route-B-legible (`routeb_window_dip_present` present),
  * unstable rows remain fully blocked (`routeb_missing/window_stability_missing` present),
  * transition signatures align with E-014/E-015 regime split.
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids validated:
    * `policy_id = p21e_i16_reasoncode_directionality_policy_v1`
    * `schema_id = p21e_i16_reasoncode_transition_behavior_v1`
    * `schema_id = p21e_i16_directional_consistency_matrix_v1`
    * `schema_id = p21e_i16_minimal_explanatory_bundle_v1`
    * `schema_id = p21e_i16_directionality_interpretation_report_v1`
  * interpretation result source:
    * `reports/p21e_i16_directionality_interpretation_report_v1.json`.
  * interpretation closure (explore-only):
    * reason-code transitions are fully consistent over all `8` anchor packets (`stable`: first-step Route-B dip present and no missing-gate flags; `unstable`: exact opposite),
    * topology features are directionally sign-consistent across both `cell1` and `cell4`,
    * the minimal explanatory witness bundle is explicitly locked as:
      * `spark_neck_width_px_mean`,
      * `spark_component_count_mean`,
      * `spark_pinch_score_mean`,
      with `spark_largest_component_fraction_mean` retained as a control feature,
    * this bundle provides higher-resolution mechanistic context than the saturated binary legacy gate while preserving current split-policy semantics.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: E-016 executed and validated with complete deterministic report artifacts, preserved explore-only semantics, and closed the interpretation gap by showing a compact, cross-cell sign-consistent topology witness bundle aligned with reason-code transitions and richer than the saturated binary legacy gate.
* Next allowed action: Open `E-017` as a report-only shadow semantic partition proposal (`routeb_legible_split_support`, `interface_replacement_split_adjacent`, `blocked_split_adjacent`) using legacy gates + E-016 minimal bundle, then (after E-017 result validation) open `E-018` for report-only shadow adjudication testing on authoritative packets.

## Experiment E-017 - I17 Shadow Semantic Partition Proposal (Report-only) (2026-03-13)

### 1) Proposal

* Goal/hypothesis: Define an explore-only shadow semantic partition that preserves current fail-closed gates while giving higher-resolution interpretive labels over already authoritative evidence.
* Iteration context (`I*` from 21E): `I17`.
* Envelope/cells/windows:
  * no runtime simulation packets in scope,
  * source surfaces are locked to existing authoritative artifacts:
    * legacy gate surfaces from validated packet/report roots,
    * E-016 minimal explanatory bundle outputs.
* Knob plan (defaults + deltas):
  * report-only policy/label assembly; no simulator knobs touched,
  * proposed shadow labels:
    * `routeb_legible_split_support`,
    * `interface_replacement_split_adjacent`,
    * `blocked_split_adjacent`.
* Expected informative outcomes:
  * explicit shadow semantic policy artifact with fail-closed wording,
  * deterministic packet-level shadow label table over authoritative packets,
  * clear non-gating statement that shadow semantics do not mutate operational adjudication.
* Fail-closed boundaries:
  * explore-only semantics; no claim-lane promotion,
  * no runtime packet execution,
  * no split-policy mutation or threshold changes,
  * immutable output root + manifest.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Scope accepted as report-only and aligned with E-016 closure.
  * Shadow semantics are accepted only as interpretive overlays, not operational gate replacements.
* Revisions applied (if any):
  * locked shadow partition labels exactly to:
    * `routeb_legible_split_support`,
    * `interface_replacement_split_adjacent`,
    * `blocked_split_adjacent`.
  * locked evidence dependencies to legacy gates + E-016 minimal bundle fields.
  * locked fail-closed wording requirement that shadow labels are non-authoritative for promotion.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * script implementation:
    * `apply_patch` (new file):
      * `experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
  * script validation:
    * `./venv/bin/python -m py_compile experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
    * `./venv/bin/python experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py --help`
  * initial build (`r1`):
    * `./venv/bin/python experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py --e015-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit --e016-root outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1 --out-root outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r1`
  * policy tightening + rerun (`r2` authoritative):
    * `apply_patch` on `p21e_i17_shadow_semantic_partition_builder.py` to switch minimal-bundle anchor means from cross-cell aggregate to per-cell stable anchors
    * `./venv/bin/python -m py_compile experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
    * `./venv/bin/python experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py --e015-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit --e016-root outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1 --out-root outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2`
  * artifact validation probes:
    * `find outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2 -maxdepth 2 -type f | sort`
    * `cat` on policy/label-table/summary/manifest artifacts.
* Output roots:
  * exploratory:
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r1`
  * authoritative:
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2`
* Manifest paths:
  * authoritative root manifest:
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/p21e_root_manifest_v1.json`
  * report artifacts:
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_semantic_partition_policy_v1.json`
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_label_table_v1.json`
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_label_table_v1.csv`
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_partition_summary_v1.json`
    * `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_partition_summary_v1.md`
* Key outcomes:
  * packet rows processed: `8/8`.
  * shadow policy lock emitted with explicit non-gating fail-closed wording.
  * shadow label distribution (authoritative `r2`):
    * `routeb_legible_split_support=4`,
    * `interface_replacement_split_adjacent=3`,
    * `blocked_split_adjacent=1`.
  * regime split (`r2`):
    * stable rows: `4/4` -> `routeb_legible_split_support`,
    * unstable rows: `3/4` -> `interface_replacement_split_adjacent`, `1/4` -> `blocked_split_adjacent`.
  * summary checks (`r2`):
    * `stable_candidate_regime_preserved=true`,
    * `unstable_regime_isolated_from_routeb_legible=true`,
    * `boundary_blur_detected=false`,
    * `shadow_non_gating_confirmed=true`,
    * `verdict=shadow_partition_defined`.
* Basic interpretation (explore-only wording): E-017 defines a deterministic shadow partition that preserves stable candidate legibility while separating blocked low-softness behavior into strict interface-replacement vs residual blocked subsets, without mutating operational split adjudication.
* Failed attempt / reversal (mandatory if any):
  * `r1` used cross-cell aggregate stable anchors for minimal-bundle alignment, which could blur cell-specific thresholding semantics.
  * Reversed by switching to per-cell stable anchors and re-emitting authoritative `r2`.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (report-only policy/label build; no runtime packet reruns).
* Artifact completeness check: `pass`
  * policy artifact, label table (`json/csv`), summary report (`json/md`), and root manifest are present.
  * manifest checks pass with `packet_rows_expected=8` and `packet_rows_observed=8`.
* Provenance/semantic guard check: `pass`
  * source roots explicitly pinned:
    * `e015_root=outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit`
    * `e016_root=outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1`
  * no CUDA/runtime execution performed in E-017.
  * scope fields confirm `explore_only`, `non_promotion`, and `shadow_non_gating`.
* Control/shift behavior check (when applicable): `pass`
  * not a runtime window-control experiment; legacy-gate inputs are consumed from validated upstream artifacts only.
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids validated:
    * `policy_id = p21e_i17_shadow_semantic_partition_policy_v1`
    * `schema_id = p21e_i17_shadow_semantic_partition_policy_v1`
    * `schema_id = p21e_i17_shadow_label_table_v1`
    * `schema_id = p21e_i17_shadow_partition_summary_v1`
    * `manifest_schema_id = p21e_output_manifest_v1`
  * separation checks validated:
    * `stable_candidate_regime_preserved=true`
    * `unstable_regime_isolated_from_routeb_legible=true`
    * `boundary_blur_detected=false`
  * interpretive closure:
    * shadow semantics are now explicit, deterministic, and fail-closed while remaining non-authoritative for promotion gating.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: E-017 completed with validated report artifacts and a locked non-gating shadow policy that preserves stable-routeb legibility, isolates unstable blocked behavior from routeb-legible labels, and keeps boundary blur absent under explicit checks.
* Next allowed action: Open `E-018` for report-only shadow adjudication testing on authoritative packet sets (no simulator changes).

## Experiment E-018 - I18 Shadow Adjudication Test on Broader Authoritative Packet Set (Report-only) (2026-03-13)

### 1) Proposal

* Goal/hypothesis: Test whether the E-017 shadow semantic partition remains clean when replayed over a broader mixed-evidence authoritative packet set beyond the handpicked 8 anchors.
* Iteration context (`I*` from 21E): `I18`.
* Envelope/cells/windows:
  * no simulator execution in scope,
  * source roots:
    * full-surface anchor shadow labels from `E-017`,
    * broader unresolved low-softness row set from `E-010` authoritative replay-gate outputs.
* Knob plan (defaults + deltas):
  * report-only adjudication replay under locked E-017 shadow policy.
  * broader-set composition target:
    * stable candidate rows,
    * interface-replacement unstable rows,
    * boundary rows,
    * `fs0p05` non-candidate-band sample.
* Expected informative outcomes:
  * deterministic broader-set shadow adjudication table,
  * leakage checks verifying stable-set preservation and no routeb-legible leakage in low-softness broader rows,
  * explicit limitations note for partial-evidence rows lacking full topology bundle fields.
* Fail-closed boundaries:
  * explore-only semantics; non-gating shadow labels,
  * no simulator/runtime packets,
  * no operational split-policy mutation,
  * immutable output root + manifest.

### 2) Proposal Validation (or Iteration)

* Validation status: `approved`
* Review notes:
  * Scope accepted as the correct broader replay check for E-017 semantics.
  * Broader mixed-evidence adjudication is accepted with explicit partial-evidence fail-closed handling.
* Revisions applied (if any):
  * locked broader evidence inputs to `E-017` (full) + `E-010` (partial) authoritative roots.
  * locked leakage checks:
    * stable anchor preservation,
    * broader routeb-leakage detection,
    * `fs0p05` non-routeb guard.
* Execution authorization: `yes`

### 3) Execution + Basic Interpretation

* Exact commands:
  * script implementation:
    * `apply_patch` (new file):
      * `experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py`
  * script validation:
    * `./venv/bin/python -m py_compile experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py`
    * `./venv/bin/python experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py --help`
  * authoritative run:
    * `./venv/bin/python experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py --e017-root outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2 --e010-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2 --out-root outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1`
  * artifact validation probes:
    * `find outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1 -maxdepth 2 -type f | sort`
    * `cat` on adjudication table/summary + root manifest.
* Output roots:
  * authoritative:
    * `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1`
* Manifest paths:
  * `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/p21e_root_manifest_v1.json`
  * `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports/p21e_i18_shadow_adjudication_table_v1.json`
  * `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports/p21e_i18_shadow_adjudication_table_v1.csv`
  * `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports/p21e_i18_shadow_adjudication_summary_v1.json`
  * `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports/p21e_i18_shadow_adjudication_summary_v1.md`
* Key outcomes:
  * broader adjudication row count: `17` (`8` anchor full-surface rows + `9` broader partial-evidence rows).
  * label counts:
    * `routeb_legible_split_support=4`,
    * `interface_replacement_split_adjacent=3`,
    * `blocked_split_adjacent=10`.
  * by source:
    * `e017_anchor_full`: `routeb_legible=4`, `interface_replacement=3`, `blocked=1`,
    * `e010_unresolved_partial`: `blocked=9` (fail-closed partial-evidence handling).
  * summary checks:
    * `stable_anchor_preserved=true`,
    * `broader_routeb_leakage_detected=false`,
    * `fs0p05_band_non_routeb=true`,
    * `boundary_rows_observed=3`,
    * `verdict=shadow_adjudication_clean_on_broader_set`.
* Basic interpretation (explore-only wording): The E-017 shadow semantics remain clean under broader mixed-evidence replay. Stable anchor legibility is preserved and low-softness broader rows do not leak into routeb-legible support; partial-evidence rows are held fail-closed in `blocked_split_adjacent`.
* Failed attempt / reversal (mandatory if any): None.

### 4) Result Validation

* Determinism check (`r1/r2` semantic projection): Not applicable (report-only adjudication replay; no runtime reruns).
* Artifact completeness check: `pass`
  * required artifacts present:
    * adjudication table (`json/csv`),
    * adjudication summary (`json/md`),
    * root manifest.
  * manifest checks:
    * `rows_expected=17`,
    * `rows_observed=17`.
* Provenance/semantic guard check: `pass`
  * source roots are explicit and authoritative:
    * `e017_root=outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2`,
    * `e010_root=outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2`.
  * no simulator execution and no split-policy mutation occurred.
* Control/shift behavior check (when applicable): `pass`
  * not a runtime control/shift packet experiment; adjudication uses upstream validated surfaces only.
* Validation verdict: `pass`
* Validation notes:
  * policy/schema ids validated:
    * `policy_id = p21e_i18_shadow_adjudication_test_policy_v1`
    * `schema_id = p21e_i18_shadow_adjudication_table_v1`
    * `schema_id = p21e_i18_shadow_adjudication_summary_v1`
    * `manifest_schema_id = p21e_output_manifest_v1`
  * leakage checks validated:
    * `stable_anchor_preserved=true`
    * `broader_routeb_leakage_detected=false`
    * `fs0p05_band_non_routeb=true`
  * limitation lock:
    * broader E-010 rows are partial-evidence (no topology-bundle fields), so they remain fail-closed and non-promotive.

### 5) Promotion / Next Step Decision

* Decision: `promote`
* Rationale: E-018 confirms the shadow semantic layer remains clean on a broader authoritative mixed-evidence packet set, preserving stable-routeb legibility and preventing low-softness leakage into routeb-legible support under explicit fail-closed checks.
* Next allowed action: Open `E-019` for v22 design-pass scoping that formalizes how/when (if at all) shadow semantics could become candidate operational hypotheses while preserving explore-only safeguards.
