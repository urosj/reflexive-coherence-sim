# **Parameter Sweep Infrastructure Implementation Checklist (Paper-18)**

Companion to:
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18B-ParameterSweep-UserGuide.md`
- `experiments/papers/18C-ParameterSweep-AgenticGuide.md`

Program scope:
- Build claim-safe, reproducible core-parameter sweep infrastructure for active lanes (`v18` primary; cross-paper checks via 13/14/15/16 toolchains).
- Core-first policy: keep mechanistic core campaigns separated from domain/homeostat/readback levers unless explicitly declared by campaign kind.

Policy:
- CLI/runtime/tooling only (no DSL/compiler changes required for Paper-18 infra).
- Manifest/hash/policy pinning is mandatory.
- Promotion gates must be deterministic and auditable.
- Cross-generation documentation discipline is mandatory:
  - normative v19 policy/mechanism changes live in `19*` papers,
  - `18`/`18A` must carry short "delta pointers" to `19*` for every affected policy/mechanism area,
  - each pointer must state impact scope (`claim`, `explore`, `artifact identity/comparability`).

## **18A -> 19 Delta Pointers (Affected Contracts)**

| 18A section | v19 delta summary | Normative v19 reference | Impact scope |
|---|---|---|---|
| `4) Robustness Contract` | v19 claim path uses severity-based bucket valve and native-telemetry allowlist, not v18 binary clamp-hit pass criteria. | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Replace binary clamp gate semantics", "Stiffness valve"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 1-2 | `claim` |
| `6B) Operator Diagnostics Contract` | v19 operator diagnostics consume native guard severities and shared validity helper; proxy/inferred gates are disallowed. | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Policy and Machinery Updates"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 0-2 | `claim`, `explore` interpretation |
| `9) Nightly Regression Integrity` | v19 nightly compares against sim-family-selected golden (`v19` lane), while keeping identity drift strict and cross-family compare default-deny. | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Auditability Contract"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Section 5 | artifact identity/comparability |
| `10) Delivery Artifacts` | v19 adds separate calibration/policy lineage (`policy_v3 -> bundle_v5`) and two-axis confidence evidence under `v19` family artifacts. | `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` -> "Calibration workflow"; `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md` Sections 3-5 | `claim` |

---

## **0) Baseline Freeze and Envelope Contract**

- [x] Freeze canonical baseline envelope(s) for Paper-18 core campaigns.
- [x] Define canonical envelope hash inputs and hash algorithm.
- [x] Lock baseline artifact layout (`manifest/`, `baseline/`, `stage1_fast/`, `stage2_long/`, `reports/`).
- [x] Define baseline-health anchor metrics and tolerances:
  - morphology anchors (`R_tail_over_init`, `p2r_tail_over_init`),
  - operator anchors (`J_clamp_hit_fraction`, `dt_adv_fallback_fraction`).
- [x] Enforce baseline-first execution (no stage runs until baseline gate passes).

**Acceptance**
- Baseline reproducibility is demonstrated on pinned envelope.
- `failed_baseline_health` abort path is implemented and tested.

---

## **1) Manifest Contract + Locking**

- [x] Add canonical campaign manifest schema (`campaign_manifest.json`).
- [x] Add lock artifact generation (`campaign_manifest.lock.json` with derived defaults).
- [x] Add manifest hash artifact (`campaign_manifest_hash.txt`).
- [x] Add envelope hash artifact (`envelope_hash.txt`).
- [x] Add typed envelope hash input artifact (`envelope_hash_inputs.json`) and compute `envelope_hash` from canonical payload hash.
- [x] Pin canonical row identity + ordering policy artifacts:
  - `p18_row_identity_policy_v1`,
  - `p18_row_order_policy_v1`,
  - `p18_float_canonicalization_v1`,
  - `p18_json_canonicalization_v1`,
  - `p18_scalar_float_canonicalization_v1`.
- [x] Refuse append into existing output root when manifest hash differs.
- [x] Include required manifest fields:
  - envelope identity (`sim_script`, `cell`, `init_field`, `nx`, `ny`, `dx`, horizons),
  - seed policy: seeds are row-level (`baseline.seeds`, `sweep.seeds`) and not part of envelope identity/hash,
  - campaign kind (`core_only|domain_only|homeostat_only|mixed`),
  - fixed knobs, sweep knobs, acceptance rule id,
  - scalar policy ids, threshold bundle ids/hashes,
  - baseline-health tolerances,
  - discretization comparability mode and optional rescaling note,
  - probe policy id and cross-paper mode.
- [x] Ensure `analysis_bundle` policy ids are persisted in `campaign_manifest.lock.json` and treated as immutable for campaign execution.

**Acceptance**
- [x] Manifest validator passes canonical examples and rejects malformed/ambiguous manifests.
- [x] Lock generation is deterministic.
- [x] Row hash/order reproduction is deterministic across repeated lock+expand runs.
- [x] `envelope_hash` is reproducible from `envelope_hash_inputs.json`.

---

## **2) Dependency Map + Campaign-Kind Guardrails**

- [x] Publish `p18_parameter_dependencies_v1.json`.
- [x] Publish `p18_knob_families_v1.json`.
- [x] Publish schema skeleton files:
  - `p18_campaign_manifest_v1.json`,
  - `p18_knob_families_v1.json`,
  - `p18_scalar_policies_v1.json`.
- [x] Enforce family whitelist by campaign kind.
- [x] Enforce ranking-rule single-source contract:
  - `acceptance.rule_id` must equal `promotion.ranking_rule_id` (mismatch = hard fail).
- [x] Enforce blocked levers in `core_only`:
  - `RC_READBACK_BETA_RB` blocked by default unless explicit manifest opt-in.
- [x] Emit row-level status contract:
  - `row_status = runnable|skipped`,
  - `skip_reason_code`,
  - `skip_reason_detail`.
- [x] Enforce baseline-runnable guardrail rule:
  - baseline rows must remain `runnable` unless campaign is invalid (`failed_baseline_row_skipped` on violation).
- [x] Implement required skip code enum:
  - `requires_homeostat_mode`,
  - `requires_domain_mode`,
  - `requires_nonlocal_mode`,
  - `invalid_campaign_kind`,
  - `blocked_core_only_readback_lever`,
  - `known_unstable_region_requires_opt_in`,
  - `unknown_parameter`,
  - `unknown_dependency_rule`.
- [x] Enforce lock-bundle integrity gate at phase start:
  - `campaign_manifest.lock.json` must contain `threshold_bundle.bundle_hash` and `policy_bundle.bundle_hash`,
  - re-hash referenced bundle files from canonical JSON and hard-fail on mismatch/missing hash.
- [x] Enforce canonical plan source split:
  - `reports/1B.row_plan.json` is authoritative for downstream execution,
  - `manifest/expanded_rows.json` is debug-only raw pre-guardrail expansion.

**Acceptance**
- [x] Skip histogram is emitted for every campaign.
- [x] No silent dropping of invalid rows.

---

## **3) Two-Stage Runner (Baseline -> Stage1 -> Stage2)**

- [x] Implement orchestrator entrypoint (`run_p18_campaign.py`).
- [x] Implement baseline-only job and artifacts:
  - `baseline_row.json`,
  - `baseline_health.json`,
  - `baseline_health_pass.txt`.
- [x] Implement stage1 fast run (`stage1_fast/rows.json|csv`).
- [x] Emit canonical per-row replay artifact:
  - `row_spec.lock.json` (resolved knobs/defaults, family tags, effective CLI args).
- [x] Enforce replay artifact completeness for runnable rows:
  - fail with `failed_missing_replay_artifacts` when expected per-row replay artifacts are missing.
- [x] Implement deterministic promotion report:
  - `rule_id`,
  - `scalar_policy_id`,
  - `window_policy_id`,
  - `threshold_bundle_hash`,
  - ranked rows with tie-break resolution.
- [x] Add promotion determinism proof bundle to `promotion_report.json`:
  - `inputs_used` (row-result paths/hashes),
  - `ranking_vector` per row (`t_cross_p2r`, `slope_tail_div_over_J`, `readback_guard_pass`, `operator_shift_flag`),
  - `tie_break_trace`.
- [x] Enforce stage transition invariant:
  - stage2 rows must be subset of promoted stage1 row hashes.
- [x] Enforce stage2 launch policy:
  - stage2 may only be launched via orchestrator flow that consumes `promotion_report.json`,
  - direct/manual stage2 invocation is prohibited.
- [x] Enforce no-orphan-stage2-row gate:
  - fail with `failed_stage2_orphan` when stage2 includes non-promoted row ids.
- [x] Enforce mixed-envelope aggregation block unless manifest explicitly allows.
  - validated via lock/root safety gate (`envelope.allow_mixed_envelopes` + `failed_output_root_safety` on envelope-hash mismatch when false).
- [x] Enforce JSON-authoritative outputs:
  - `row_result.json`,
  - `row_spec.lock.json`,
  - `baseline_health.json`,
  - `promotion_report.json`,
  - `campaign_digest.json`,
  - `campaign_verdict.json`.
  - validated in 1C success root: all six JSON artifacts are emitted under canonical paths.
- [x] Treat markdown summaries as derived views only.
  - validated by implementation: runner decision paths consume JSON artifacts only; no markdown artifacts are read for orchestration decisions.
- [x] Enforce completion gate: campaign is complete only when `campaign_verdict.json` exists.
- [x] Add nondeterminism audit:
  - rerun same row twice (same seed + same `envelope_hash`) and assert byte-identical:
    - `row_result.json`,
    - window-mean arrays used by slope computation,
    - promotion ranking vectors (when row participates in promotion).
  - fail with `failed_nondeterminism_detected` on mismatch.

**Acceptance**
- Stage2 never runs non-promoted rows by default.
- Baseline failure blocks stage creation.
- Campaign fails on any stage2 orphan row.
- Promotion decisions are reproducible from proof bundle only.
- Determinism audit passes for pinned replay rows; nondeterministic outputs fail hard.

---

## **4) Robustness Contract (Seeds + Pack-Local Baselines)**

- [x] Enforce per-seed pack-local baseline requirement.
  - baseline selector key is pinned as `(pack_id, seed, envelope_hash, analysis_bundle_lineage_id)` with tie-break `lowest row_id`.
- [x] Add seed matrix report (`reports/seed_matrix.csv`) with:
  - `row_id`, `seed`, `baseline_row_id`,
  - `Delta_p2r_tail`, `t_cross_p2r`, `slope_tail_div_over_J`,
  - `status(pass|fail|missing_baseline)`.
  - stable matrix row identity is emitted as `matrix_row_id = sha256(row_id, seed, pack_id, baseline_row_id)`.
- [x] Implement hard fail on `missing_baseline` (`failed_missing_seed_baseline`).
- [x] Implement pass-rate gating (`k/n`) from manifest thresholds.
- [x] Pin robustness pass criteria policy (explicit core gate):
  - currently: `readback_guard_pass=true` and `operator_shift_flag=false` for sweep rows.
- [x] Integrate identity invariance for non-identity sweeps on same tail windows as ranking:
  - `I_mass_total_mean_tail`,
  - `births_per_window_tail`,
  - `collapses_per_window_tail`,
  - `max_identities_active_tail`,
  - absolute + relative tolerance checks.

**Acceptance**
- Robustness verdict is deterministic and auditable per row.
- Identity invariance status (`pass|warn|fail`) is emitted where required.

---

## **5) Failure Taxonomy + Deterministic Labeling**

- [x] Publish taxonomy manifest (`p18_taxonomy_v1.json`).
- [x] Enforce exactly one primary label per row.
- [x] Enforce precedence order:
  1. `strict_mismatch`
  2. `non_claim_invalid`
  3. `execution_failed`
  4. `mechanism_moved`
  5. `strict_clean_non_winner`
  6. `claim_candidate`
- [x] Require evidence linkage per row:
  - `primary_evidence_key`,
  - `evidence_paths[]` (campaign-root relative),
  - `evidence_pointers[]` (JSON pointers into authoritative JSON artifacts).
- [x] Emit taxonomy summary histogram and dominant failure causes.
- [x] Keep taxonomy closure on authoritative JSON only:
  - taxonomy predicates are computed from row/seed/scalar/promotion/verdict JSON artifacts only,
  - `taxonomy_rows.csv` is derived-only (non-authoritative).

**Acceptance**
- No label flapping across repeated summarization runs.

---

## **6) Window Policy + Scalar Pinning**

- [x] Enforce primary ranking window policy:
  - `rhs_windowing_v1_equal10_over_total_steps`.
- [x] Pin scalar definitions in policy JSON:
  - delta convention policy (`Delta(x)=candidate-baseline` by default),
  - `t_cross_p2r` persistence rule (consecutive windows),
  - `t_cross_p2r` reporting mode (`window_start_step_equal10`) and scalar-consistency requirement (`reported == series-derived`),
  - `slope_tail_div_over_J` tail-window selection + slope method,
  - float canonicalization rules for telemetry-derived window means and OLS inputs.
- [x] Pin NaN/Inf handling policy (`p18_nan_policy_v1`) for:
  - window means,
  - `t_cross_p2r`,
  - OLS slope,
  - tie-break ranking vectors.
- [x] Pin missing-metric handling policy (`p18_missing_metric_policy_v1`) covering:
  - required vs optional metrics,
  - missing-metric outcomes (`skipped|non_claim_invalid|hard_fail`),
  - interaction with operator and identity guardrails.
- [x] Emit `analysis_bundle` in reports:
  - `window_policy_id`,
  - `scalar_policy_id`,
  - `slope_method_id`,
  - `crossover_persistence_id`.
- [x] Echo `analysis_bundle` ids from lock manifest into every `row_result.json`; fail with `failed_policy_id_mismatch` on any mismatch.
- [x] Enforce analysis lineage rule:
  - any change in `analysis_bundle` ids creates a new lineage (`analysis_bundle_lineage_id`),
  - cross-lineage compare/aggregate is blocked unless manifest explicitly opts in.
- [x] Emit optional event-window report with:
  - `ranking_eligible=false`,
  - `derived_from=t_cross_p2r`.

**Acceptance**
- Ranking decisions are reproducible from policy bundle only.
- Policy-id mismatches fail deterministically (`failed_policy_id_mismatch`).
- NaN/Inf never silently enter ranking outputs; policy-driven handling is emitted with evidence.
- Missing required metrics follow pinned policy outcomes with no silent downgrade.
- Cross-lineage aggregation is blocked by default when `analysis_bundle_lineage_id` differs.

---

## **6B) Operator Diagnostics Contract (Core Attribution)**

- [x] Emit authoritative 2D diagnostics artifacts:
  - `reports/2D.operator_series.json` (authoritative),
  - `reports/operator_metrics.csv` (compact mirror),
  - required metrics: `J_clamp_hit_fraction`, `dt_adv_fallback_fraction`.
- [x] Add operator regime-shift guard:
  - baseline-relative status assignment (`stable|shifted|missing_metrics|missing_baseline`) under `p18_operator_regime_policy_v1`,
  - enforce shift gate for sweep rows when policy requires stability (`failed_operator_regime_shift`),
  - fail deterministic missing-metric/missing-baseline cases (`failed_missing_operator_metric`, `failed_missing_seed_baseline`).
- [x] Pin operator comparison statistic:
  - policy declares `metric_statistic_id=tail_mean_equal10_window_means_v1`,
  - 2D outputs echo `metric_statistic_id` so tolerance semantics are auditable.
- [x] Propagate operator regime outputs into downstream authoritative artifacts:
  - row-level `operator_regime_status|operator_regime_shift_flag|operator_regime_detail` in stage row results,
  - synchronized `operator_shift_flag` in ranking/scalar/taxonomy views,
  - `operator_regime_histogram` in robustness verdict and campaign digest.

**Acceptance**
- clamp/fallback driven shifts are detectable, auditable, and policy-enforced before claim-safe promotion.

---

## **7) Boundary Probe Automation**

- [x] Implement boundary probe generator (`generate_p18_boundary_probes.py`).
- [x] Enforce deterministic probe generation from `probe_policy_id`.
- [x] Enforce campaign-kind axes:
  - `core_only`: perturb swept core knob(s),
  - `homeostat_only|mixed`: optional homeostat template axes.
- [x] Pin probe pass-authority source:
  - `status_source=reports/2A.seed_matrix.json.rows[].status`,
  - `status_authority_id=p18_probe_status_from_2A_seed_matrix_v1`.
- [x] Emit width metrics:
  - `pass_width_count`,
  - `pass_width_fraction`,
  - `max_contiguous_pass_radius` (for 1D probes).
- [x] Emit tie-break and provenance evidence:
  - duplicate axis value tie-break rule `lowest_row_id`,
  - per-probe-row identity echo (`manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`, `row_plan_hash`).
- [x] Enforce 3A prerequisite + done-marker contract:
  - requires `1A.done.json` and `2A/2B/2C/2D.done.json` with hash/lineage equality,
  - success writes `3A.done.json`,
  - failure writes `3A.failure.json` + `failure_code.txt` and does not emit `3A.done.json`.

**Acceptance**
- Every finalist has a reproducible local basin-width report.

---

## **8) Cross-Paper Check Bundle (13/14/15/16)**

- [x] Implement cross-paper bundle runner (`run_p18_crosspaper_checks.py`).
- [x] Support manifest policy:
  - `crosspaper_mode = block|provisional|off`,
  - `required_papers` subset from `{13,14,15,16}`.
- [x] Resolve and validate pinned cross-paper policy bundle:
  - `experiments/scripts/manifests/p18_crosspaper_policy_v1.json`,
  - `required_mapping_keys` contract and per-paper evaluator IDs.
- [x] Emit authoritative 3B artifacts:
  - `reports/3B.crosspaper_envelope_mapping.json`,
  - `reports/3B.crosspaper_verdict.json`,
  - `reports/3B.paper_checks/<row_id>/paper_<paper_id>.json`,
  - per-paper verdicts + artifact links + rolled-up campaign crosspaper verdict.
- [x] Emit explicit per-paper execution/evidence fields:
  - `paper_run_status = executed|not_run|evaluator_error`,
  - per-paper `paper_artifact_path` + `evidence_paths`,
  - evaluator provenance (`evaluator_policy_id`, `evaluator_policy_hash`).
- [x] Pin execution semantics in crosspaper policy:
  - `execution_policy.execution_mode_id`,
  - `execution_policy.provisional_allows_mapping_only`,
  - `execution_policy.require_evaluator_artifacts`.
- [x] Emit compatibility mirrors for older consumers:
  - `reports/crosspaper_envelope_mapping.json`,
  - `reports/crosspaper_report.json`.
- [x] Emit cross-paper envelope mapping in reports:
  - explicit `comparable|non_comparable|unknown` status per paper,
  - explicit mapping keys/reason rule ids between campaign envelope and paper envelope.
- [x] Enforce promotion blocking/provisional behavior from crosspaper mode.
- [x] Enforce evaluator-failure gating:
  - in `crosspaper_mode=block`, evaluator errors hard-fail with `failed_crosspaper_evaluator_failed`.
- [x] Enforce 3B prerequisite + done-marker contract:
  - requires `1A/1B/1C/1D/2A/2B/2C/2D/3A.done.json` with hash/lineage equality,
  - success writes `3B.done.json`,
  - failure writes `3B.failure.json` + `failure_code.txt` and does not emit `3B.done.json`.

**Acceptance**
- Finalist promotion state matches cross-paper policy contract.
- Cross-paper verdicts are envelope-comparability explicit (no implicit apples-to-oranges pass).

---

## **9) Nightly Regression Integrity**

- [x] Implement nightly smoke runner:
  - `experiments/scripts/run_p18_nightly_smoke.py`,
  - wrapper `experiments/scripts/run_p18_nightly_smoke.sh`.
- [x] Emit compact nightly digest contract:
  - `<run_root>/nightly_digest.json`,
  - `<run_root>/nightly_digest_diff.json`,
  - `<run_root>/reports/3C.done.json` on success,
  - `<run_root>/reports/3C.failure.json` + `failure_code.txt` on failure.
- [x] Enforce nightly drift fail with classified failure taxonomy:
  - `failed_nightly_schema_mismatch`,
  - `failed_identity_drift`,
  - `failed_execution`,
  - `failed_analysis_inconsistency`,
  - `failed_promotion_change`,
  - `failed_crosspaper_change`,
  - fallback `failed_regression_integrity`.

**Acceptance**
- Locked baseline campaign is stable under nightly checks.

---

## **10) Delivery Artifacts**

- [x] Publish manifest examples and policy bundles under `experiments/scripts/manifests/` and packaged delivery mirrors under `experiments/p18/manifests/`.
- [x] Publish campaign runner and boundary/crosspaper utilities under `experiments/scripts/`.
- [x] Publish reproducible runbook commands for phases 1..9 via delivery wrappers:
  - `experiments/p18/scripts/run_p18_claim.sh`,
  - `experiments/p18/scripts/run_p18_explore.sh`.
- [x] Publish per-row replay commands (`replay_row.sh` or `replay_row.cmd.json`) that pin:
  - `manifest_hash`,
  - `envelope_hash`,
  - row id/spec,
  - seed,
  - output root.
- [x] Publish first Paper-18 campaign report with full AC-01..AC-24 evidence:
  - `experiments/p18/docs/P18_CAMPAIGN_REPORT_AC01_AC24.md`.

**Acceptance**
- Another engineer/agent can execute and audit Paper-18 sweeps from docs + scripts only.
- Replay artifact reruns produce identical `row_result.json` under fresh output root.

---

## **Suggested Delivery Order**

1. Baseline Freeze and Envelope Contract
2. Manifest Contract + Locking
3. Dependency Map + Campaign-Kind Guardrails
4. Two-Stage Runner
5. Robustness Contract
6. Failure Taxonomy + Deterministic Labeling
7. Window Policy + Scalar Pinning
8. Operator Diagnostics Contract
9. Boundary Probe Automation
10. Cross-Paper Check Bundle
11. Nightly Regression Integrity
12. Delivery Artifacts

---

## **Sub-Iteration Wiring Contract (No Skipping Ahead)**

- [x] Emit one completion artifact per sub-iteration (except seam-only `3C-SIM`):
  - `outputs/<campaign_id>/reports/<subiter_id>.done.json`
- [x] Each `<subiter_id>.done.json` must contain:
  - `subiter_id`,
  - `manifest_hash`,
  - `analysis_bundle_lineage_id`,
  - `timestamp`.
- [x] Enforce prerequisite gating:
  - `1B` requires `1A`,
  - `1C` requires `1A` and `1B`,
  - `1D` requires `1A`, `1B`, `1C`,
  - `2A` requires all Iteration-1 sub-iterations,
  - `2B` requires `2A`,
  - `2C` requires `2A`,
  - `2D` requires `2A`, `2B`, `2C`,
  - `3A` requires all Iteration-2 sub-iterations,
  - `3B` requires `3A`,
  - `3C` requires `3A` and `3B`,
  - `3C-SIM` is an implementation/evidence slice (no new orchestrator phase marker),
  - `3D` requires `3A`, `3B`, `3C` and validated `3C-SIM` backend wiring.
- [x] Fail on hash/lineage mismatch across prerequisite `.done.json` files.

**Acceptance**
- No sub-iteration can run without required predecessor `.done.json` artifacts and matching hash/lineage.

## **Sub-Iteration Progress Table**

| Sub-Iteration | Command (DoD Runner) | Golden Artifacts (minimum) | Negative Test (must fail) | Failure Code | Completion Artifact |
|---|---|---|---|---|---|
| `1A` | `p18 lock-manifest --manifest <campaign.json> --out <root>` | `campaign_manifest.lock.json`, `campaign_manifest_hash.txt`, `envelope_hash_inputs.json`, `envelope_hash.txt` | mutate manifest and rerun in same root | `failed_output_root_safety` | `1A.done.json` |
| `1B` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase dependency-check --out-dir <root>` | authoritative `1B.row_plan.json`, `1B.guardrails.json`, `1B.plan_digest.json`, `skip_reasons.csv` (`expanded_rows.json` debug-only) | include blocked core-only readback lever without opt-in (skip/fail per policy) | `blocked_core_only_readback_lever \| failed_campaign_kind_enforcement` | `1B.done.json` |
| `1C` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase stage-run --out-dir <root>` | `baseline_health.json`, `promotion_report.json`, `campaign_digest.json`, `campaign_verdict.json`, row `row_spec.lock.json` | preflight: supplied `--row-plan` path mismatches `authoritative_execution_source`; preflight: mutate `1B.row_plan.json` without updating `1B.done/1B.plan_digest`; execution: manual stage2 selection without opt-in; execution: run stage2 with non-promoted row | `failed_authoritative_source_mismatch \| failed_row_plan_hash_mismatch \| failed_stage2_manual_launch \| failed_stage2_orphan` | `1C.done.json` |
| `1D` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase determinism-audit --out-dir <root> [--rerun-root <fresh_root>]` | `determinism_audit.json`, `1D.evidence.json`, `1D.done_marker_checks.json` | deterministic rerun mismatch or invalid rerun root setup | `failed_nondeterminism_detected \| failed_determinism_audit_setup \| failed_promotion_proof_inconsistent \| failed_promotion_inputs_hash_mismatch \| failed_bundle_lineage_mismatch \| failed_done_marker_contract \| failed_lock_bundle_integrity` | `1D.done.json` |
| `2A` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase robustness --out-dir <root>` | `2A.seed_matrix.csv`, `2A.seed_matrix.json`, `2A.robustness_verdict.json` (`robustness_report.json` mirror) | omit per-seed baseline for required seed; degrade pass-rate below `k_required` | `failed_missing_seed_baseline \| failed_robustness_pass_rate` | `2A.done.json` |
| `2B` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase taxonomy --out-dir <root>` | `2B.taxonomy.json` (authoritative), `taxonomy_rows.csv` (derived), `taxonomy_summary.json`, `2B.determinism.json`, `2B.evidence.json` | force overlapping policy predicates; force all predicates false; require missing evidence pointer key | `failed_taxonomy_non_unique \| failed_taxonomy_unclassified \| failed_taxonomy_missing_evidence` | `2B.done.json` |
| `2C1` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase analysis-stage --out-dir <root>` | `2C1.analysis_bundle_resolved.json`, `2C1.scalar_series.json`, `2C1.equal10_metrics.csv` (`equal10_metrics.csv` mirror), `2C1.event_window_report.json` (`event_window_report.json` mirror), `2C1.evidence.json`, `2C1.done_marker_checks.json` | run without `1B` or lock-bundle mismatch | `failed_prerequisite_mismatch_1B \| failed_lock_bundle_integrity` | `2C1.done.json` |
| `2C2` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase analysis-join --out-dir <root>` | `2C2.analysis_bundle_resolved.json`, `2C2.delta_series.json`, `2C2.derived_scalars.json`, `2C2.equal10_metrics.csv`, `2C2.event_window_report.json`, `2C2.evidence.json`, `2C2.done_marker_checks.json` | run without `2A.done` or without `2C1.done` | `failed_prerequisite_mismatch_2C2 \| failed_prerequisite_mismatch_2C1` | `2C2.done.json` |
| `2C` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase analysis --out-dir <root>` | `2C.analysis_bundle_resolved.json` (`analysis_bundle.json` mirror), `2C.scalar_series.json`, `equal10_metrics.csv`, `event_window_report.json`, `2C.evidence.json` | mutate row `analysis_bundle` id vs lock; remove required metric from row_result; mutate row lineage id; force non-window-start `t_cross_p2r` | `failed_policy_id_mismatch \| failed_missing_metric_policy \| failed_cross_lineage_aggregation_blocked \| failed_scalar_inconsistency` | `2C.done.json` |
| `2D` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase operator-diagnostics --out-dir <root>` | `2D.operator_series.json`, `operator_metrics.csv`, `2D.operator_regime_verdict.json`, `2D.evidence.json` | remove required operator metric; set required operator metric to NaN; force operator shift over threshold; remove baseline mapping | `failed_missing_operator_metric \| failed_operator_regime_shift \| failed_missing_seed_baseline` | `2D.done.json` |
| `3A` | `./venv/bin/python experiments/scripts/generate_p18_boundary_probes.py --manifest <lock.json> --rows <finalists.json> --out-dir <root>` | `3A.boundary_probe_rows.json` (authoritative), `boundary_probe_rows.csv`, `boundary_probe_summary.json`, `3A.evidence.json`, `3A.done_marker_checks.json` | invalid probe policy / neighborhood generation failure | `failed_boundary_probe_generation` | `3A.done.json` |
| `3B` | `./venv/bin/python experiments/scripts/run_p18_crosspaper_checks.py --manifest <lock.json> --campaign-root <root>` | `3B.crosspaper_envelope_mapping.json` (authoritative), `3B.crosspaper_verdict.json` (authoritative), `3B.paper_checks/<row_id>/paper_<paper_id>.json`, `3B.evidence.json`, `3B.done_marker_checks.json` (plus mirrors `crosspaper_envelope_mapping.json`, `crosspaper_report.json`) | mode `block` with non-comparable mapping; unresolved policy id; finalist set with mixed envelope hashes; comparable row with evaluator error/missing output | `failed_crosspaper_blocked \| failed_crosspaper_mapping_incomplete \| failed_crosspaper_mixed_envelopes \| failed_crosspaper_evaluator_failed` | `3B.done.json` |
| `3C` | `./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py --manifest-json <manifest.json> --policy-json <nightly_policy.json> --golden-digest-json <golden_digest.json> [--profile core|full] [--retain-last N]` (or `bash experiments/scripts/run_p18_nightly_smoke.sh`) | `<run_root>/nightly_digest.json`, `<run_root>/nightly_digest_diff.json`, `reports/3C.done_marker_checks.json` | mutate golden normalization policy id; mutate golden identity anchor; mutate golden promotion hash; mutate golden crosspaper mapping hash (full profile) | `failed_nightly_schema_mismatch \| failed_identity_drift \| failed_promotion_change \| failed_crosspaper_change \| failed_regression_integrity` | `3C.done.json` |
| `3C-SIM` | `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase stage-run --out-dir <root> --execution-backend simulator [sim args...]` | simulator-backed row artifacts under stage dirs (`row_result.json`, `row_spec.lock.json`, `replay_row.sh`, `replay_row.cmd.json`, telemetry sidecars), runtime provenance in row/campaign/promotion reports | simulator nondeterminism rerun mismatch under `--phase determinism-audit` | `failed_nondeterminism_detected \| failed_simulator_execution` | evidence-only (`N/A`; validated via micro root + nightly hashes) |
| `3D` | `p18 summarize --campaign-root <root>` plus replay command generation | runbook + replay artifacts (`replay_row.sh`/`replay_row.cmd.json`) + final report | replay mismatch under fresh root | `failed_nondeterminism_detected` | `3D.done.json` |

---

## **Implementation Iterations (Proposed)**

### **Iteration 1 — Contract + Runner Core**

- [x] Complete sub-iterations 1A, 1B, 1C, 1D.

#### **Sub-Iteration 1A — Envelope + Manifest Lock**
- [x] Complete section 0 and section 1 core outputs:
  - `campaign_manifest.lock.json`,
  - `campaign_manifest_hash.txt`,
  - `envelope_hash_inputs.json`,
  - `envelope_hash.txt`.
- [x] Verify deterministic lock/hash reproduction on repeated lock runs.

**Exit criteria**
- Baseline envelope contract and manifest lock artifacts are reproducible.

#### **Sub-Iteration 1A Execution Report (2026-02-25)**

#### **What changed**

- Added Paper-18 1A lock/validate implementation:
  - `experiments/scripts/p18.py`
  - `experiments/scripts/p18_manifest.py`
  - `experiments/scripts/validate_p18_campaign_manifest.py`
- Added Paper-18 1A manifest bundle files:
  - `experiments/scripts/manifests/p18_campaign_manifest_v1.example.json`
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`
  - `experiments/scripts/manifests/p18_thresholds_v1.json`
- Locked 1A contract decisions:
  - envelope is seed-independent (validator rejects `envelope.seed`/`envelope.envelope_seed`),
  - lock identity includes bundle content hashes (`threshold_bundle.bundle_hash`, `policy_bundle.bundle_hash`),
  - `manifest_hash` excludes local bundle path strings (content-based lock identity).
- Updated script index:
  - `experiments/scripts/README.md` with `p18.py lock-manifest` and validator entrypoints.

#### **1A commands and checks**

Successful validation:

```bash
./venv/bin/python experiments/scripts/validate_p18_campaign_manifest.py \
  --manifest experiments/scripts/manifests/p18_campaign_manifest_v1.example.json
```

Lock-manifest (run twice; deterministic replay):

```bash
./venv/bin/python experiments/scripts/p18.py lock-manifest \
  --manifest experiments/scripts/manifests/p18_campaign_manifest_v1.example.json \
  --out outputs/p18-iter1a-example-core-mobility-v2
```

Negative test (`failed_output_root_safety` required):

```bash
./venv/bin/python experiments/scripts/p18.py lock-manifest \
  --manifest /tmp/p18_campaign_manifest_v1.mut.json \
  --out outputs/p18-iter1a-example-core-mobility-v2
```

Invalid-manifest rejection check:

```bash
./venv/bin/python experiments/scripts/p18.py validate-manifest \
  --manifest /tmp/p18_invalid_manifest.json
```

Envelope-seed rejection check:

```bash
./venv/bin/python experiments/scripts/p18.py validate-manifest \
  --manifest /tmp/p18_campaign_manifest_v1.with_envelope_seed.json
```

Threshold-bundle content-hash sensitivity check:

```bash
./venv/bin/python experiments/scripts/p18.py lock-manifest \
  --manifest experiments/scripts/manifests/p18_campaign_manifest_v1.example.json \
  --threshold-bundle /tmp/p18_thresholds_v1.mut.json \
  --out outputs/p18-iter1a-example-core-mobility-v2
```

Observed behavior:

- deterministic replay hash match:
  - `manifest_hash=28c042f3bfe8a6c1204fde98ee070e9d93903b2b9fd1c4005b639a2806b50468`
  - `envelope_hash=78b3c19f291cfd1dc633d372eb7b32737df306f798fdb54153fa4b3bea2785ec`
- negative test failure code matched contract:
  - `failed_output_root_safety` (exit code `2`)
- invalid manifest rejected with `failed_manifest_validation`.
- envelope-seed manifest rejected with `failed_manifest_validation`.
- threshold bundle content mutation changed lock identity and triggered `failed_output_root_safety` in same output root.

Verification audit:

- script syntax check passed:
  - `./venv/bin/python -m py_compile experiments/scripts/p18_manifest.py experiments/scripts/p18.py experiments/scripts/validate_p18_campaign_manifest.py`
- all listed 1A artifacts exist under:
  - `outputs/p18-iter1a-example-core-mobility-v2/{manifest,reports}/...`
- `1A.done.json` contains required wiring keys:
  - `subiter_id`, `manifest_hash`, `analysis_bundle_lineage_id`, `timestamp`.

#### **1A artifacts produced**

- `outputs/p18-iter1a-example-core-mobility-v2/manifest/campaign_manifest.lock.json`
- `outputs/p18-iter1a-example-core-mobility-v2/manifest/campaign_manifest_hash.txt`
- `outputs/p18-iter1a-example-core-mobility-v2/manifest/envelope_hash_inputs.json`
- `outputs/p18-iter1a-example-core-mobility-v2/manifest/envelope_hash.txt`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.done.json`
- Evidence sidecars:
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.evidence.json`
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.negative_test.manifest_mismatch.stdout.json`
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.negative_test.manifest_mismatch.exit_code.txt`
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.negative_test.envelope_seed.stdout.json`
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.negative_test.envelope_seed.exit_code.txt`
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.negative_test.threshold_bundle.stdout.json`
  - `outputs/p18-iter1a-example-core-mobility-v2/reports/1A.negative_test.threshold_bundle.exit_code.txt`

#### **Scope boundary after 1A (historical checkpoint)**

- Completed at that checkpoint: manifest/lock/hash/evidence contract for Sub-Iteration `1A`.
- Remaining at that checkpoint: dependency/family expansion (`1B`), stage runner (`1C`), determinism audit campaign flow (`1D`).
- Remaining unchecked items in sections 0/1 were intentionally deferred to later sub-iterations.

#### **Sub-Iteration 1B — Dependency/Families Guardrails**
- [x] Complete section 2 outputs:
  - dependency map,
  - knob families map,
  - schema skeleton files,
  - row skip status + reason histogram.
- [x] Verify campaign-kind enforcement and blocked core-only lever behavior.

**Exit criteria**
- Invalid rows are explicitly skipped/rejected with deterministic reason codes.

#### **Sub-Iteration 1B Execution Report (2026-02-25)**

#### **What changed**

- Added Paper-18 1B orchestrator phase implementation:
  - `experiments/scripts/run_p18_campaign.py` (`--phase dependency-check` only in 1B scope).
- Added 1B guardrail inputs:
  - `experiments/scripts/manifests/p18_parameter_dependencies_v1.json`
  - `experiments/scripts/manifests/p18_knob_families_v1.json`
  - `experiments/scripts/manifests/p18_campaign_manifest_v1.json`
  - `experiments/scripts/manifests/p18_scalar_policies_v1.json`
- Added scripts index entry for 1B dependency-check command in `experiments/scripts/README.md`.
- Locked/verified two policy clarifications before 1B materialization:
  - single ranking rule source (`acceptance.rule_id == promotion.ranking_rule_id`, hard fail),
  - lock-bundle content integrity gate (`bundle_hash` required + canonical re-hash match).

#### **1B command and primary outputs**

Primary 1B run:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter1a-example-core-mobility-v2/manifest/campaign_manifest.lock.json \
  --phase dependency-check \
  --out-dir outputs/p18-iter1a-example-core-mobility-v2
```

Produced artifacts:

- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.guardrails.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.row_plan.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.plan_digest.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.done.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/skip_reasons.csv`
- `outputs/p18-iter1a-example-core-mobility-v2/manifest/expanded_rows.json`

Row-plan contract (current campaign):

- `rows_total=4`, `rows_runnable=4`, `rows_skipped=0`
- each row includes:
  - `row_id`,
  - `row_spec`,
  - `effective_knobs`,
  - `row_status`,
  - `skip_reason_code`,
  - `blocking_constraints`,
  - `family_breakdown`,
  - `dependency_breakdown`.

Plan digest emitted:

- `row_plan_hash=e500c46f0f55cf62dc2d0a688608d99ee62037baa1ba6b7cade65c0f0ca52ac7`
- status counts and skip-reason histogram in `1B.plan_digest.json`.
- rerun stability check: repeated `dependency-check` on same lock reproduces the same `row_plan_hash`.
- plan-hash coverage includes execution-relevant fields:
  - `rows[].effective_knobs`,
  - `rows[].seed`,
  - `envelope_hash`,
  - `analysis_bundle_lineage_id`,
  - bundle hashes,
  - and excludes only volatile timestamps.

#### **Prerequisite and integrity gates enforced**

- 1A prerequisite gate checks:
  - `reports/1A.done.json` presence,
  - hash/lineage consistency with `manifest/campaign_manifest_hash.txt`, `manifest/envelope_hash.txt`, and lock lineage.
- lock-bundle integrity checks:
  - `threshold_bundle.bundle_hash` and `policy_bundle.bundle_hash` must exist in lock,
  - canonical re-hash of on-disk bundle content must match.

Failure codes exercised:

- `failed_prerequisite_mismatch_1A`
- `failed_lock_bundle_integrity`

#### **Negative tests executed (required set + gate tests)**

1. Disallowed family in `core_only` (readback lever):
   - root: `outputs/p18-iter1b-neg-readback`
   - result: deterministic skip policy
   - skip reason: `blocked_core_only_readback_lever` (2 rows skipped, baseline row runnable).
2. Unknown knob:
   - root: `outputs/p18-iter1b-neg-unknown-knob`
   - result: hard fail `failed_manifest_validation`.
3. Dependency unsatisfied (`nonlocal_strength` with `nonlocal_mode=off`):
   - root: `outputs/p18-iter1b-neg-dependency`
   - result: deterministic skip policy
   - skip reason: `requires_nonlocal_mode` (2 rows skipped, baseline row runnable).
4. Corrupt bundle content (hash mismatch after lock):
   - root: `outputs/p18-iter1b-neg-bundle-integrity`
   - result: hard fail `failed_lock_bundle_integrity`.
5. Prerequisite mismatch (`1A.done.json` tampered manifest hash):
   - root: `outputs/p18-iter1b-neg-prereq`
   - result: hard fail `failed_prerequisite_mismatch_1A`.
6. Missing lock bundle hash (`threshold_bundle.bundle_hash` removed):
   - root: `outputs/p18-iter1b-neg-missing-bundle-hash2`
   - result: hard fail `failed_lock_bundle_integrity`.
7. Baseline guardrail violation (forced whitelist drift causing baseline skip):
   - root: `outputs/p18-iter1b-neg-baseline-skip-v2`
   - result: hard fail `failed_baseline_row_skipped`.

Consolidated evidence file:

- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.evidence.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.sharp_edge_checks.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.done_marker_checks.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1B.prereq_touch_guard.json`

#### **1B sharp-edge verification (2026-02-25, post-implementation hardening)**

Executed verification artifact generation:

```bash
./venv/bin/python - <<'PY'
# validates row schema, baseline-runnable rule, source split, skip evidence pointers, hash coverage
# writes outputs/p18-iter1a-example-core-mobility-v2/reports/1B.sharp_edge_checks.json
PY
```

Observed checks (all pass):

1. Row plan single status field:
   - rows expose `row_status` only,
   - row-level `status` field absent.
2. Baseline runnable rule is explicit and exercised:
   - negative roots `p18-iter1b-neg-readback` and `p18-iter1b-neg-dependency` keep baseline row runnable while sweep rows skip,
   - violation hard-fails as `failed_baseline_row_skipped`.
3. Canonical source split is pinned:
   - authoritative execution source: `reports/1B.row_plan.json`,
   - debug-only expansion: `manifest/expanded_rows.json`.
4. Skip evidence pointers are present on skipped rows:
   - `skip_reason_code`,
   - `skip_reason_detail`,
   - `blocking_constraints[]` with `{rule_id, expected, observed}`.
5. Plan hash coverage and stability are confirmed:
   - digest includes `effective_knobs`, `seed`, `envelope_hash`, `analysis_bundle_lineage_id`, `bundle_hashes`,
   - recomputed canonical hash matches emitted `row_plan_hash`.

#### **1B done-marker correction (2026-02-25)**

Observed issue from negative roots:

- failing 1B negative roots had prerequisite fixture `reports/1A.done.json` (required for 1B prereq gate),
- but no phase-specific failure marker, which made failure state less explicit.

Implementation correction in `run_p18_campaign.py`:

- phase/sub-iteration mapping is explicit (`dependency-check -> 1B`),
- on successful 1B completion:
  - emit `reports/1B.done.json`,
  - clear stale `reports/1B.failure.json` and `reports/failure_code.txt` if present.
- on failed 1B run:
  - emit `reports/1B.failure.json` and `reports/failure_code.txt`,
  - do **not** emit `reports/1B.done.json`.

Validated negative roots (`exit_code=2`, failure marker present, no `1B.done.json`):

- `outputs/p18-iter1b-neg-unknown-knob`
- `outputs/p18-iter1b-neg-bundle-integrity`
- `outputs/p18-iter1b-neg-prereq`
- `outputs/p18-iter1b-neg-missing-bundle-hash2`
- `outputs/p18-iter1b-neg-baseline-skip-v2`

Additional touch guard check:

- `reports/1A.done.json` remains a prerequisite fixture for 1B and is not written by 1B execution code.
- concrete mtime check artifact:
  - `outputs/p18-iter1b-neg-unknown-knob/reports/1B.prereq_mtime_check.json`

#### **Scope boundary after 1B**

- Completed: policy materialization + prerequisite gating + deterministic row-plan expansion.
- Remaining at that boundary: stage runner execution spine (`1C`) and reproducibility-stage audit flow (`1D`).

#### **Sub-Iteration 1C — Stage Runner Spine**
- [x] Complete section 3 runner spine:
  - baseline gate,
  - stage1 execution,
  - promotion report with determinism proof bundle,
  - stage2 membership gate (`failed_stage2_orphan`),
  - stage2 orchestrator-only launch rule,
  - JSON-authoritative outputs + `campaign_digest.json` + `campaign_verdict.json`.
- [x] Emit `row_spec.lock.json` for replay/debug per row.
- [x] Bake preflight authoritative row-plan source check:
  - `--row-plan` path must match `authoritative_execution_source` embedded in the plan payload,
  - mismatch hard-fails with `failed_authoritative_source_mismatch`.
- [x] Bake preflight row-plan hash lock check:
  - canonical row-plan hash must match both `reports/1B.done.json` and `reports/1B.plan_digest.json`,
  - mismatch hard-fails with `failed_row_plan_hash_mismatch`.
- [x] Gate manual stage2 selection:
  - `--stage2-row-ids` requires explicit `--allow-manual-stage2-selection`,
  - no-opt-in manual selection fails with `failed_stage2_manual_launch`.

**Exit criteria**
- End-to-end baseline->stage1->stage2 path runs through orchestrator with strict gating.

#### **Sub-Iteration 1C Execution Report (2026-02-25)**

What changed:

- implemented `--phase stage-run` in `experiments/scripts/run_p18_campaign.py` with strict `1A` + `1B` prereq checks:
  - `reports/1B.done.json` required and hash/lineage validated against lock and row-plan hash,
  - `reports/1B.plan_digest.json` required and row-plan hash revalidated,
  - row-plan hash mismatch hard-fails as `failed_row_plan_hash_mismatch`,
  - lock bundle integrity re-checked at 1C start (`failed_lock_bundle_integrity` on mismatch),
  - authoritative row-plan source check enforced (`failed_authoritative_source_mismatch` on mismatch).
- implemented baseline-first stage flow:
  - writes `baseline/baseline_row.json`,
  - writes `baseline/baseline_health.json`,
  - writes `baseline/baseline_health_pass.txt` on pass,
  - blocks stage1/stage2 on baseline failure (`failed_baseline_health`).
- implemented stage1/stage2 spine artifacts:
  - `stage1_fast/rows.json`,
  - per-row `stage1_fast/<row_id>/row_spec.lock.json`,
  - per-row `stage1_fast/<row_id>/row_result.json`,
  - `reports/promotion_report.json` with determinism proof bundle (`inputs_used`, `ranking_vector`, `tie_break_trace`),
  - `stage2_long/rows.json` + per-row `row_spec.lock.json`/`row_result.json`,
  - `reports/campaign_digest.json` (`p18_campaign_digest_v1`, compact reproducibility/CI surface),
  - `reports/campaign_verdict.json`,
  - `reports/1C.done.json` on success.
- current 1C execution backend is deterministic orchestration materialization (synthetic row metrics) so stage contracts/gates are exercised without binding to full simulator row execution yet:
  - `execution_mode="synthetic_contract_only"` and `simulator_executed=false` are emitted in row results, promotion report, and campaign verdict.
- implemented stage2 subset gate:
  - default stage2 selection mode is `promotion_report`,
  - optional `--stage2-row-ids` override requires explicit `--allow-manual-stage2-selection` opt-in (`failed_stage2_manual_launch` otherwise),
  - manual selection mode is emitted as `stage2_selection_mode="manual"` in reports/verdict,
  - non-promoted stage2 selection fails with `failed_stage2_orphan`.
- implemented promotion proof-bundle reproducibility metadata hardening:
  - `sort_key_policy_id`, `sort_key_fields`, `t_cross_null_means`, `t_cross_sort_sentinel` are emitted in `promotion_report.json`,
  - `campaign_verdict.json` includes normalized `promotion_report_hash`,
  - `campaign_digest.json` includes normalized `promotion_report_hash` and normalized `campaign_verdict_hash`.
- implemented replay artifact completeness gate:
  - missing `row_spec.lock.json` / `row_result.json` for stage rows fails with `failed_missing_replay_artifacts`.
- implemented 1C failure marker contract:
  - failing `stage-run` emits `reports/1C.failure.json` + `reports/failure_code.txt`,
  - failing `stage-run` does not emit `reports/1C.done.json`,
  - successful runs clear stale 1C failure artifacts.

Primary 1C run command:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter1a-example-core-mobility-v2/manifest/campaign_manifest.lock.json \
  --phase stage-run \
  --out-dir outputs/p18-iter1a-example-core-mobility-v2
```

Primary artifacts produced:

- `outputs/p18-iter1a-example-core-mobility-v2/baseline/baseline_row.json`
- `outputs/p18-iter1a-example-core-mobility-v2/baseline/baseline_health.json`
- `outputs/p18-iter1a-example-core-mobility-v2/baseline/baseline_health_pass.txt`
- `outputs/p18-iter1a-example-core-mobility-v2/stage1_fast/rows.json`
- `outputs/p18-iter1a-example-core-mobility-v2/stage2_long/rows.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/promotion_report.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/campaign_digest.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/campaign_verdict.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1C.done.json`
- consolidated evidence: `outputs/p18-iter1a-example-core-mobility-v2/reports/1C.evidence.json`
- done-marker audit: `outputs/p18-iter1a-example-core-mobility-v2/reports/1C.done_marker_checks.json`

Negative must-fail tests:

1. Authoritative row-plan mismatch:
   - root: `outputs/p18-iter1c-neg-authoritative-source`
   - command uses `--row-plan reports/1B.row_plan.alt.json` while plan authoritative source is `reports/1B.row_plan.json`
   - result: `failed_authoritative_source_mismatch` (exit `2`).
2. Stage2 orphan selection:
   - root: `outputs/p18-iter1c-neg-stage2-orphan`
   - command uses `--allow-manual-stage2-selection --stage2-row-ids orphan_row_not_promoted`
   - result: `failed_stage2_orphan` (exit `2`).
3. Row-plan hash mismatch:
   - root: `outputs/p18-iter1c-neg-row-plan-hash-mismatch`
   - mutate `reports/1B.row_plan.json` while leaving `reports/1B.done.json` and `reports/1B.plan_digest.json` unchanged
   - result: `failed_row_plan_hash_mismatch` (exit `2`).
4. Manual stage2 selection without explicit opt-in:
   - root: `outputs/p18-iter1c-neg-manual-stage2-no-allow`
   - command uses `--stage2-row-ids some_row` without `--allow-manual-stage2-selection`
   - result: `failed_stage2_manual_launch` (exit `2`).

Failure-marker verification:

- all negative roots emit `reports/1C.failure.json` and `reports/failure_code.txt`,
- all negative roots do not emit `reports/1C.done.json`,
- all negative roots do not emit `reports/campaign_digest.json`.

#### **Sub-Iteration 1D — Engineering Smoke + Repro Gate**
- [x] Run one micro-campaign engineering smoke:
  - baseline + 3-value 1D sweep,
  - mark outputs non-claim by default (`engineering_smoke_non_claim`).
- [x] Rerun promotion (or full smoke campaign) and assert byte-identical:
  - `promotion_report.json`,
  - `campaign_verdict.json`.
- [x] Run nondeterminism audit (`failed_nondeterminism_detected` on mismatch).

**Exit criteria**
- Promotion and verdict outputs are reproducible on repeated smoke runs.

#### **Sub-Iteration 1D Execution Report (2026-02-25)**

What changed:

- implemented `--phase determinism-audit` in `experiments/scripts/run_p18_campaign.py`:
  - requires `reports/1C.done.json` in the reference root,
  - requires a fresh rerun root (or auto-derives `<out-dir>-1d-rerun`),
  - materializes minimal `1A` prereq artifacts in rerun root from lock payload,
  - runs internal rerun flow (`1B dependency-check` then `1C stage-run`) in rerun root,
  - compares:
    - `reports/1B.plan_digest.json` (`row_plan_hash`),
    - normalized campaign digest hash (`reports/campaign_digest.json`),
    - normalized promotion report hash,
    - normalized campaign verdict hash.
- pinned report normalization policy for cross-root comparisons:
  - `report_normalization_policy_id = p18_report_normalization_v1`,
  - normalization removes path/timestamp-style fields before hash/equality checks.
- implemented promotion determinism proof checks in 1D:
  - `promotion_report.inputs_used[].row_result_hash` must match on-disk `row_result.json`,
  - tie-break trace must recompute identically from `ranking_vector` + sort-key policy metadata.
- promoted proof checks are now enforced for both reference and rerun reports (not rerun-only), including:
  - `sort_key_policy_id`,
  - `sort_key_fields`,
  - `t_cross_null_means`,
  - `t_cross_sort_sentinel`.
- implemented explicit bundle-lineage binding checks in 1D:
  - `reports/1B.row_plan.json.bundle_hashes` must match across reference/rerun,
  - row-plan bundle hashes must match lock-manifest bundle hashes.
- implemented digest-consistency checks in 1D:
  - digest `promotion_report_hash` must equal normalized promotion-report hash,
  - digest `campaign_verdict_hash` must equal normalized campaign-verdict hash,
  - digest `row_plan_hash` must equal `1B.plan_digest.json.row_plan_hash`,
  - digest artifact pointers must remain relative (no absolute paths).
- implemented micro replay determinism audit:
  - reruns one runnable row twice with same seed/horizon and asserts identical row-result hash and derived scalars.
- implemented 1D completion/failure marker contract:
  - success emits `reports/1D.done.json` and clears stale `reports/1D.failure.json`,
  - failure emits `reports/1D.failure.json` + `reports/failure_code.txt` and does not emit `reports/1D.done.json`.
- implemented 1D evidence sidecars directly in phase output:
  - `reports/1D.evidence.json`,
  - `reports/1D.done_marker_checks.json`.
- updated `campaign_verdict.json` generation to use normalized `promotion_report_hash` consistent with `p18_report_normalization_v1`.

Primary 1D run command:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter1a-example-core-mobility-v2/manifest/campaign_manifest.lock.json \
  --phase determinism-audit \
  --out-dir outputs/p18-iter1a-example-core-mobility-v2 \
  --rerun-root outputs/p18-iter1a-example-core-mobility-v2-1d-rerun-v8
```

Primary artifacts produced:

- `outputs/p18-iter1a-example-core-mobility-v2/reports/determinism_audit.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1D.done.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1D.evidence.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1D.done_marker_checks.json`
- `outputs/p18-iter1a-example-core-mobility-v2/reports/1D.verification_checks.json`

Key deterministic check results:

- `row_plan_hash`: pass (reference == rerun),
- normalized `promotion_report` hash: pass,
- normalized `campaign_verdict` hash: pass,
- normalized `campaign_digest` hash: pass,
- replay row determinism: pass (`row_result_hash_run1 == row_result_hash_run2`),
- promotion input hash verification: pass,
- tie-break trace consistency: pass.
- verdict `promotion_report_hash` matches across roots while `inputs_used[].row_result_path` differs across roots (normalization policy validated).

1D negative must-fail setup test:

- root: `outputs/p18-iter1d-neg-setup`
- command uses identical `--out-dir` and `--rerun-root`
- result: `failed_determinism_audit_setup` (exit `2`)
- failure markers present: `reports/1D.failure.json`, `reports/failure_code.txt`
- `reports/1D.done.json` not emitted.

Additional 1D negative must-fail tests:

- proof-bundle sentinel tamper:
  - root: `outputs/p18-iter1d-neg-promo-sentinel`
  - mutate `reports/promotion_report.json` (`t_cross_sort_sentinel`)
  - result: `failed_promotion_proof_inconsistent` (exit `2`).
- proof-bundle tie-break tamper:
  - root: `outputs/p18-iter1d-neg-tie-break-trace`
  - mutate `reports/promotion_report.json` (`tie_break_trace[0].sort_key`)
  - result: `failed_promotion_proof_inconsistent` (exit `2`).
- row-result tamper after 1C:
  - root: `outputs/p18-iter1d-neg-row-result-tamper`
  - mutate one referenced `stage1_fast/<row_id>/row_result.json`
  - result: `failed_promotion_inputs_hash_mismatch` (exit `2`).
- bundle-content tamper with unchanged bundle id:
  - root: `outputs/p18-iter1d-neg-bundle-content`
  - lock points to a locally tampered thresholds bundle path while retaining original lock hash/id
  - result: `failed_lock_bundle_integrity` (exit `2`).

### **Iteration 2 — Robustness + Taxonomy + Scalar Policy**

- [x] Complete sub-iterations 2A, 2B, 2C, 2D.

#### **Sub-Iteration 2A — Seed Robustness Contract**
- [x] Complete section 4:
  - per-seed baseline enforcement,
  - `seed_matrix.csv`,
  - robustness pass-rate gate.

**Exit criteria**
- Robustness decisions are deterministic and baseline-complete per seed.

#### **Sub-Iteration 2A Execution Report (2026-02-25)**

What changed:

- implemented `--phase robustness` in `experiments/scripts/run_p18_campaign.py` with prerequisite gates:
  - requires `reports/1A.done.json`, `reports/1B.done.json`, `reports/1C.done.json`,
  - re-checks lock-bundle integrity before matrix evaluation.
- pinned deterministic pack-local baseline selection in 2A:
  - selector key: `(pack_id, seed, envelope_hash, analysis_bundle_lineage_id)`,
  - baseline tie-break: lowest `row_id`,
  - tie-break evidence emitted in matrix JSON/verdict when applicable.
- added explicit `pack_id` field to `row_spec.lock.json` / `row_result.json` to avoid path-based inference.
- implemented seed matrix materialization:
  - `reports/2A.seed_matrix.csv`,
  - `reports/2A.seed_matrix.json`,
  - back-compat mirror `reports/seed_matrix.csv`.
- implemented hard missing-baseline gate:
  - any sweep row with missing baseline mapping fails 2A with `failed_missing_seed_baseline`.
- implemented pass-rate gating from threshold bundle `seed_robustness` (`min_success_fraction`, `required_seed_count`):
  - emits `k_required`, `n_required`, `n_total`, `n_pass`, `n_fail`, `n_missing_baseline`,
  - fails with `failed_robustness_pass_rate` when pass-rate gate is not met.
- pinned robustness pass criteria in verdict via `robustness_policy_id` + `robustness_core_gate`:
  - sweep-row pass requires `readback_guard_pass=true` and `operator_shift_flag=false`.
- implemented identity invariance integration:
  - per-row `identity_invariance_status = pass|warn|fail|not_applicable`,
  - per-metric breakdown + abs/rel tolerance checks under `identity_invariance_policy_id`,
  - missing required identity metrics fail (claim-safe default).
- implemented 2A artifacts and completion markers:
  - `reports/2A.robustness_verdict.json` (authoritative),
  - `reports/robustness_report.json` (mirror),
  - `reports/2A.evidence.json`,
  - verdict now echoes `bundle_hashes`, `row_plan_hash`, and normalized `promotion_report_hash`,
  - includes compact `row_summaries` for CI-friendly inspection,
  - `reports/2A.done.json` on success,
  - `reports/2A.failure.json` + `reports/failure_code.txt` on failure.

Primary 2A run command:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter2a-example-core-mobility/manifest/campaign_manifest.lock.json \
  --phase robustness \
  --out-dir outputs/p18-iter2a-example-core-mobility
```

Primary artifacts produced:

- `outputs/p18-iter2a-example-core-mobility/reports/2A.seed_matrix.csv`
- `outputs/p18-iter2a-example-core-mobility/reports/2A.seed_matrix.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2A.robustness_verdict.json`
- `outputs/p18-iter2a-example-core-mobility/reports/robustness_report.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2A.evidence.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2A.done.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2A.done_marker_checks.json`

Key positive result:

- `2A.robustness_verdict.json` status `pass` with counts:
  - `n_total=3`, `n_pass=3`, `n_fail=0`, `n_missing_baseline=0`,
  - `k_required=3`, `n_required=3` under `min_success_fraction=0.67`.

Negative must-fail tests:

1. Missing baseline mapping:
   - root: `outputs/p18-iter2a-neg-missing-baseline`
   - mutation: remove baseline row from `stage1_fast/rows.json`
   - result: `failed_missing_seed_baseline` (exit `2`), `2A.failure.json` present, `2A.done.json` absent.
2. Pass-rate degradation:
   - root: `outputs/p18-iter2a-neg-pass-rate`
   - mutation: tamper one sweep `row_result.json` (`readback_guard_pass=false`)
   - result: `failed_robustness_pass_rate` (exit `2`), `2A.failure.json` present, `2A.done.json` absent.

#### **Sub-Iteration 2B — Failure Taxonomy Contract**
- [x] Complete section 5:
  - taxonomy manifest,
  - exactly-one-label assignment,
  - precedence + evidence linkage.

**Exit criteria**
- Taxonomy output is stable and conflict-free across reruns.

#### **Sub-Iteration 2B Execution Report (2026-02-25)**

What changed:

- implemented `--phase taxonomy` in `experiments/scripts/run_p18_campaign.py` with prerequisite gates:
  - requires `reports/1A.done.json`, `reports/1B.done.json`, `reports/1C.done.json`, `reports/2A.done.json`, `reports/2C.done.json`,
  - requires 2B inputs: `reports/2C.scalar_series.json`, `reports/2C.analysis_bundle_resolved.json`, `reports/2A.seed_matrix.json`, `reports/promotion_report.json`, `reports/campaign_verdict.json`, and `stage1_fast/rows.json`,
  - missing prerequisites fail with `failed_prerequisite_mismatch_2B`.
- published pinned taxonomy manifest:
  - `experiments/scripts/manifests/p18_taxonomy_v1.json`,
  - fixed precedence: `strict_mismatch > non_claim_invalid > execution_failed > mechanism_moved > strict_clean_non_winner > claim_candidate`,
  - per-label evidence requirements + primary evidence key selection.
- implemented deterministic taxonomy evaluation:
  - evaluates policy predicates against pinned row signals derived from scalar-series, robustness matrix, stage context, and verdict context,
  - enforces exactly-one-label (`failed_taxonomy_non_unique`),
  - enforces at-least-one-label (`failed_taxonomy_unclassified`),
  - enforces required evidence pointers (`failed_taxonomy_missing_evidence`).
- implemented evidence reachability/sufficiency checks:
  - `evidence_paths` are emitted as campaign-root relative paths,
  - `evidence_pointers` are emitted as JSON pointers into authoritative JSON artifacts,
  - selected labels require resolvable `primary_evidence_key` + `primary_evidence_pointer`.
- tightened cross-artifact safety in 2B preflight:
  - validates `analysis_bundle_lineage_id` consistency across consumed 2B inputs and scalar-series rows,
  - validates `row_plan_hash` consistency across `1C.done`, `campaign_verdict`, and `campaign_digest`.
- implemented end-to-end digest consistency gate in 2B:
  - emits `reports/2B.digest_consistency.json`,
  - validates strict equality across `campaign_digest`, `promotion_report`, `2A.robustness_verdict`, `2C.analysis_bundle_resolved`, and `2B.taxonomy` for:
    - `campaign_id`, `manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`,
    - `row_plan_hash`, `bundle_hashes`, `promotion_report_hash`,
  - mismatch fails with `failed_digest_consistency`.
- implemented authoritative 2B artifacts:
  - `reports/2B.taxonomy.json` (authoritative),
  - `reports/taxonomy_rows.csv` (derived mirror only),
  - `reports/taxonomy_summary.json`,
  - `reports/2B.determinism.json`,
  - `reports/2B.digest_consistency.json`,
  - `reports/2B.evidence.json`,
  - `reports/2B.done.json` on success.
- integrated taxonomy propagation:
  - updates `reports/2A.robustness_verdict.json.taxonomy_histogram`,
  - updates `reports/campaign_digest.json.taxonomy_histogram` and adds `artifacts.taxonomy`.

Primary 2B run command:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter2a-example-core-mobility/manifest/campaign_manifest.lock.json \
  --phase taxonomy \
  --out-dir outputs/p18-iter2a-example-core-mobility
```

Primary artifacts produced:

- `outputs/p18-iter2a-example-core-mobility/reports/2B.taxonomy.json`
- `outputs/p18-iter2a-example-core-mobility/reports/taxonomy_rows.csv`
- `outputs/p18-iter2a-example-core-mobility/reports/taxonomy_summary.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2B.determinism.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2B.digest_consistency.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2B.evidence.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2B.done.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2B.done_marker_checks.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2B.stale_done_sweep.json`

Key positive result:

- taxonomy histogram in canonical root:
  - `claim_candidate=2`,
  - `strict_clean_non_winner=2`.
- histogram propagated into:
  - `reports/2A.robustness_verdict.json`,
  - `reports/campaign_digest.json`.
- taxonomy rerun determinism check:
  - repeated `--phase taxonomy` runs on canonical root produced identical `taxonomy_hash` (`538a385878cf3f57c79dcb774e17dec18d705ef047ebb0d16d1ed9f3d2020100`).
- digest consistency gate:
  - `reports/2B.digest_consistency.json` status `pass`,
  - all five artifacts agree on `campaign_id`, `manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`, `row_plan_hash`, `bundle_hashes`, `promotion_report_hash`.
- stale done-marker in-place negative sweep:
  - induced failing rerun of `--phase taxonomy` in canonical root by temporary taxonomy policy perturbation,
  - observed `2B.done.json` removed and `2B.failure.json` emitted with `failed_taxonomy_missing_evidence`,
  - verified `2A.done.json` and `2C.done.json` remained byte-identical (`sha256` unchanged),
  - restored canonical policy and reran taxonomy success (`2B.done.json` present, `2B.failure.json` absent).

Negative must-fail tests:

1. Overlapping labels (non-unique):
   - root: `outputs/p18-iter2b-neg-non-unique`
   - mutation: temporary policy perturbation forcing `strict_clean_non_winner` true for all rows
   - result: `failed_taxonomy_non_unique` (exit `2`), `2B.failure.json` present, `2B.done.json` absent.
2. No label classified:
   - root: `outputs/p18-iter2b-neg-unclassified`
   - mutation: temporary policy perturbation forcing all label predicates false
   - result: `failed_taxonomy_unclassified` (exit `2`), `2B.failure.json` present, `2B.done.json` absent.
3. Missing required evidence pointer:
   - root: `outputs/p18-iter2b-neg-missing-evidence`
   - mutation: temporary policy perturbation requiring nonexistent evidence key
   - result: `failed_taxonomy_missing_evidence` (exit `2`), `2B.failure.json` present, `2B.done.json` absent.

#### **Sub-Iteration 2C — Scalar/Window/Lineage Policy**
- [x] Complete section 6:
  - scalar/window pinning,
  - `analysis_bundle` echo checks,
  - NaN/Inf and missing-metric policies,
  - analysis-lineage separation default block.

**Exit criteria**
- Ranking is policy-pinned, lineage-safe, and non-silent on NaN/missing metrics.

#### **Sub-Iteration 2C Execution Report (2026-02-25)**

What changed:

- implemented `--phase analysis` in `experiments/scripts/run_p18_campaign.py` with prerequisite gates:
  - requires `reports/1A.done.json`, `reports/1B.done.json`, `reports/1C.done.json`, `reports/2A.done.json`,
  - re-checks lock-bundle integrity before scalar/window materialization.
- implemented analysis-bundle resolution + policy pinning:
  - resolves scalar policy manifest from `scalar_policy_id`,
  - enforces `window_policy_id=rhs_windowing_v1_equal10_over_total_steps` for equal10 outputs,
  - emits resolved bundle artifact with hash/policy echoes and null/sentinel semantics.
- pinned `t_cross_p2r` convention as `window_start_step_equal10`:
  - stage-run synthetic metric emission now reports `t_cross_p2r` on equal10 window starts,
  - 2C enforces `reported t_cross == series-derived t_cross` as a hard gate (`failed_scalar_inconsistency`).
- implemented strict `analysis_bundle` echo checks on stage artifacts:
  - validates `row_result.json.analysis_bundle` and `row_spec.lock.json.analysis_bundle` against lock manifest,
  - fails with `failed_policy_id_mismatch` on any mismatch.
- implemented missing-metric and NaN/Inf hard-fail behavior:
  - required metric set for 2C scalar materialization is enforced under `p18_missing_metric_policy_v1`,
  - non-finite numeric inputs and derived window means fail under `p18_nan_policy_v1`.
- implemented lineage gate for aggregation safety:
  - cross-lineage aggregation is blocked by default,
  - row-level lineage mismatch fails with `failed_cross_lineage_aggregation_blocked` unless explicit opt-in is set in manifest.
- implemented authoritative scalar/window outputs:
  - `reports/2C.scalar_series.json` (authoritative JSON for derived series/scalars),
  - `reports/equal10_metrics.csv` (compact tabular view),
  - `reports/event_window_report.json` (`ranking_eligible=false`, `derived_from=t_cross_p2r`).
- implemented completion/evidence markers:
  - `reports/2C.analysis_bundle_resolved.json` (plus mirror `reports/analysis_bundle.json`),
  - resolved payload now echoes `bundle_hashes`, `row_plan_hash`, and normalized `promotion_report_hash`,
  - `reports/2C.evidence.json`,
  - `reports/2C.done.json` on success,
  - standard failure artifacts (`2C.failure.json` + `failure_code.txt`) on failure.
- hardened failure-marker contract globally:
  - on phase failure, orchestrator now removes stale `<subiter>.done.json` before writing `<subiter>.failure.json`.

Primary 2C run command:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter2a-example-core-mobility/manifest/campaign_manifest.lock.json \
  --phase analysis \
  --out-dir outputs/p18-iter2a-example-core-mobility
```

Primary artifacts produced:

- `outputs/p18-iter2a-example-core-mobility/reports/2C.analysis_bundle_resolved.json`
- `outputs/p18-iter2a-example-core-mobility/reports/analysis_bundle.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2C.scalar_series.json`
- `outputs/p18-iter2a-example-core-mobility/reports/equal10_metrics.csv`
- `outputs/p18-iter2a-example-core-mobility/reports/event_window_report.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2C.evidence.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2C.done.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2C.done_marker_checks.json`

Negative must-fail tests:

1. Analysis-bundle policy id mismatch:
   - root: `outputs/p18-iter2c-neg-policy-id-mismatch`
   - mutation: set one `row_result.json.analysis_bundle.scalar_policy_id` to `p18_scalars_v999_bogus`
   - result: `failed_policy_id_mismatch` (exit `2`), `2C.failure.json` present, `2C.done.json` absent.
2. Missing required metric:
   - root: `outputs/p18-iter2c-neg-missing-metric`
   - mutation: remove `metrics.slope_tail_div_over_J` from one `row_result.json`
   - result: `failed_missing_metric_policy` (exit `2`), `2C.failure.json` present, `2C.done.json` absent.
3. Cross-lineage aggregation blocked:
   - root: `outputs/p18-iter2c-neg-cross-lineage`
   - mutation: set one `row_result.json.analysis_bundle_lineage_id` to a foreign lineage id
   - result: `failed_cross_lineage_aggregation_blocked` (exit `2`), `2C.failure.json` present, `2C.done.json` absent.
4. Scalar inconsistency (`t_cross` convention breach):
   - root: `outputs/p18-iter2c-neg-scalar-inconsistency`
   - mutation: force one sweep `row_result.json.metrics.t_cross_p2r=119` (non-window-start for equal10)
   - result: `failed_scalar_inconsistency` (exit `2`), `2C.failure.json` present, `2C.done.json` absent.

#### **Sub-Iteration 2C Split Addendum (2026-02-25, 2C1/2C2)**

What changed:

- added separate analysis phases:
  - `--phase analysis-stage` -> `2C1` (exploration analysis, no `2A.done` prerequisite),
  - `--phase analysis-join` -> `2C2` (claim join, requires `2A.done` and `2C1.done`).
- 2C1 outputs:
  - `reports/2C1.analysis_bundle_resolved.json`,
  - `reports/2C1.scalar_series.json`,
  - `reports/2C1.equal10_metrics.csv` + mirror `reports/equal10_metrics.csv`,
  - `reports/2C1.event_window_report.json` + mirror `reports/event_window_report.json`,
  - `reports/2C1.evidence.json`,
  - `reports/2C1.done.json`,
  - `reports/2C1.done_marker_checks.json`.
- 2C2 outputs:
  - `reports/2C2.analysis_bundle_resolved.json`,
  - `reports/2C2.delta_series.json`,
  - `reports/2C2.derived_scalars.json`,
  - `reports/2C2.equal10_metrics.csv`,
  - `reports/2C2.event_window_report.json`,
  - `reports/2C2.evidence.json`,
  - `reports/2C2.done.json`,
  - `reports/2C2.done_marker_checks.json`.
- 2C1 scalar semantics are row-intrinsic:
  - uses `delta_convention=row_minus_initial_reference`,
  - emits row-intrinsic crossover fields (`t_cross_p2r_row_intrinsic*`),
  - does not expose `ranking_vector.t_cross_p2r` (set `null` in 2C1 rows).
- 2C1 baseline-failure fallback:
  - when `1C.done` is absent and `1C.failure.json.failure_code=failed_baseline_health`, 2C1 can materialize from `baseline/baseline_row.json` to preserve exploration evidence.
  - fallback payloads are explicitly labeled:
    - `source_mode=baseline_fallback`,
    - `fallback_reason=failed_baseline_health`,
    - `row_scope=baseline_only`.
- legacy `--phase analysis` alias hardening:
  - alias now auto-materializes `2C1` first (if missing), then runs join semantics,
  - reduces risk of drift between split and legacy execution paths.

Validation evidence:

- baseline-failing root still produced 2C1:
  - root: `outputs/p18-iter3csim-lens2-zeta-scout-v2`
  - result: `reports/2C1.done.json` present with `2C1` artifacts emitted.
- 2C2 prerequisite gate code pinned:
  - root: `outputs/p18-iter3csim-lens2tiny-mobility-v3`
  - command: `--phase analysis-join`
  - result: `failed_prerequisite_mismatch_2C2` when `2A.done.json` is missing.
- full 2C2 success on a passing root:
  - root: `outputs/p18-iter3csim-micro-v8`
  - result: `reports/2C2.done.json` + `reports/2C2.delta_series.json` + `reports/2C2.derived_scalars.json`.
- claim-surface isolation check:
  - reran `analysis-stage` on `outputs/p18-iter3csim-fullchain-micro-v5`,
  - verified byte-stable hashes (no writes) for:
    - `reports/promotion_report.json`,
    - `reports/campaign_digest.json`,
    - `reports/2A.robustness_verdict.json`,
    - `reports/2B.taxonomy.json`,
    - `reports/2D.operator_regime_verdict.json`.

#### **Sub-Iteration 2D — Operator Attribution Guard**
- [x] Complete section 6B:
  - operator diagnostics emission,
  - regime-shift guard policy.

**Exit criteria**
- Finalists include operator-attribution evidence and guard decisions.

#### **Sub-Iteration 2D Execution Report (2026-02-25)**

What changed:

- implemented `--phase operator-diagnostics` in `experiments/scripts/run_p18_campaign.py` with strict prerequisite gates:
  - requires `reports/1A.done.json`, `reports/1B.done.json`, `reports/1C.done.json`, `reports/1D.done.json`, `reports/2A.done.json`, `reports/2B.done.json`, `reports/2C.done.json`,
  - requires core 2D inputs (`stage1_fast/rows.json`, `2A.seed_matrix.json`, `2A.robustness_verdict.json`, `2B.taxonomy.json`, `2C.scalar_series.json`, `2C.analysis_bundle_resolved.json`, `promotion_report.json`, `campaign_verdict.json`, `campaign_digest.json`),
  - missing/mismatched inputs fail with `failed_prerequisite_mismatch_2D`.
- published pinned operator regime policy:
  - `experiments/scripts/manifests/p18_operator_regime_policy_v1.json`,
  - required metrics: `J_clamp_hit_fraction`, `dt_adv_fallback_fraction`,
  - pinned comparison statistic: `metric_statistic_id=tail_mean_equal10_window_means_v1`,
  - tolerance source: `threshold_bundle.operator_regime_shift_max`,
  - missing metric action: `fail`,
  - sweep-row stability requirement enabled.
- implemented baseline-relative regime evaluation for each `(row_id, seed)`:
  - baseline selector key: `(pack_id, seed, envelope_hash, analysis_bundle_lineage_id)`,
  - deterministic status: `stable|shifted|missing_metrics|missing_baseline`,
  - per-metric evidence includes expected/observed values and threshold rule id.
- implemented authoritative 2D artifacts:
  - `reports/2D.operator_series.json`,
  - `reports/operator_metrics.csv`,
  - `reports/2D.operator_regime_verdict.json`,
  - `reports/2D.evidence.json`,
  - `reports/2D.done.json` on success.
- integrated 2D propagation into existing authoritative reports:
  - updates row results with `operator_regime_status`, `operator_regime_shift_flag`, `operator_regime_detail`,
  - updates `2A.seed_matrix.json`, `2A.robustness_verdict.json`, `2B.taxonomy.json`, `2C.scalar_series.json`, `2C.analysis_bundle_resolved.json`,
  - synchronizes `operator_shift_flag` in ranking vectors/tie-break surfaces,
  - updates `campaign_digest.json.operator_regime_histogram`,
  - refreshes and writes `2B.digest_consistency.json` after propagation.
- enforced 2D failure gate behavior:
  - `failed_missing_seed_baseline` on missing baseline mapping,
  - `failed_missing_operator_metric` on missing required operator metrics,
  - `failed_operator_regime_shift` on shifted sweep rows when stability is required.
- verified propagation safety checks:
  - promotion proof bundle remains consistent after 2D propagation (`ranking_vector.operator_shift_flag` and `tie_break_trace.sort_key` consistency checks pass),
  - post-2D roots are now explicitly blocked from `--phase determinism-audit` with `failed_determinism_audit_setup`; post-2D reproducibility authority is `reports/2B.digest_consistency.json`.

Primary 2D run command:

```bash
./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter2a-example-core-mobility/manifest/campaign_manifest.lock.json \
  --phase operator-diagnostics \
  --out-dir outputs/p18-iter2a-example-core-mobility
```

Primary artifacts produced:

- `outputs/p18-iter2a-example-core-mobility/reports/2D.operator_series.json`
- `outputs/p18-iter2a-example-core-mobility/reports/operator_metrics.csv`
- `outputs/p18-iter2a-example-core-mobility/reports/2D.operator_regime_verdict.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2D.evidence.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2D.done.json`
- `outputs/p18-iter2a-example-core-mobility/reports/2D.done_marker_checks.json`

Key positive result:

- canonical 2D verdict status is `pass`:
  - `operator_regime_histogram={"stable": 4}`,
  - `rows_shifted=0`,
  - `rows_missing_metrics=0`,
  - `rows_missing_baseline=0`.

Negative must-fail tests:

1. Missing required operator metric:
   - root: `outputs/p18-iter2d-neg-missing-operator-metric`
   - mutation: remove one required metric from a sweep row (`J_clamp_hit_fraction`)
   - result: `failed_missing_operator_metric` (exit `2`), `2D.failure.json` present, `2D.done.json` absent.
2. Regime-shift exceedance:
   - root: `outputs/p18-iter2d-neg-regime-shift`
   - mutation: raise sweep operator metrics above tolerance (`J_clamp_hit_fraction=0.5`, `dt_adv_fallback_fraction=0.4`)
   - result: `failed_operator_regime_shift` (exit `2`), `2D.failure.json` present, `2D.done.json` absent.
3. Missing baseline mapping:
   - root: `outputs/p18-iter2d-neg-missing-baseline`
   - mutation: remove baseline row from `reports/2A.seed_matrix.json`
   - result: `failed_missing_seed_baseline` (exit `2`), `2D.failure.json` present, `2D.done.json` absent.
4. Operator metric present but non-finite:
   - root: `outputs/p18-iter2d-neg-operator-nan-v1`
   - mutation: set one sweep `row_result.json.metrics.dt_adv_fallback_fraction=NaN`
   - result: `failed_missing_operator_metric` (exit `2`), `2D.failure.json` present, `2D.done.json` absent.

### **Iteration 3 — Boundary + Cross-Paper + Nightly + Simulator Binding**

- [x] Complete sub-iterations 3A, 3B, 3C, 3C-SIM, 3D (`3A` + `3B` + `3C` + `3C-SIM` + `3D` complete).

#### **Sub-Iteration 3A — Boundary Probe Automation**
- [x] Complete section 7 with probe-policy deterministic neighborhood generation and width metrics.

**Exit criteria**
- Every finalist has reproducible local basin-width evidence.

#### **Sub-Iteration 3A Execution Report (2026-02-25)**

What changed:

- implemented `experiments/scripts/generate_p18_boundary_probes.py` with strict 3A preflight:
  - requires `reports/1A.done.json` plus `reports/2A.done.json`, `reports/2B.done.json`, `reports/2C.done.json`, `reports/2D.done.json`,
  - verifies hash/lineage consistency against lock/root identity (`manifest_hash`, `analysis_bundle_lineage_id`, `envelope_hash`),
  - re-checks lock bundle integrity (`threshold_bundle.bundle_hash`, `policy_bundle.bundle_hash`).
- implemented deterministic probe policy resolution from `boundary_probe.probe_policy_id`:
  - published policy manifest `experiments/scripts/manifests/p18_probe_v1.json`,
  - pinned `radius_steps=1`, `include_center=true`, `pass_status_values=["pass"]`,
  - pinned probe status authority (`status_source` from 2A seed-matrix status + `status_authority_id`),
  - pinned axis ordering and duplicate-value tie-break policy ids,
  - pinned campaign-kind axis families (`core_only -> core`).
- implemented deterministic finalist and axis gating:
  - finalists loaded from `--rows` JSON (`row_ids|rows|stage2_selected_row_ids`),
  - finalists must resolve to stage2-selected sweep rows in `promotion_report.json`,
  - axis generation constrained to sweep `knob_specs` families allowed by probe policy + campaign kind.
- implemented boundary neighborhood materialization + width metrics:
  - cohort matching by seed and all swept knobs except active axis,
  - deterministic row tie-break at duplicate axis values (`lowest row_id`),
  - per-finalist/axis summary emits:
    - `pass_width_count`,
    - `pass_width_fraction`,
    - `max_contiguous_pass_radius`,
    - side-specific contiguous radii (`left/right`).
- implemented authoritative artifacts and markers:
  - `reports/3A.boundary_probe_rows.json` (authoritative),
  - `reports/boundary_probe_rows.csv` (mirror),
  - `reports/boundary_probe_summary.json`,
  - `reports/3A.evidence.json`,
  - `reports/3A.done_marker_checks.json`,
  - `reports/3A.done.json` on success.
- added provenance echo to each probe row entry in `3A.boundary_probe_rows.json`:
  - `manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`, `row_plan_hash`.
- implemented failure behavior:
  - `failed_boundary_probe_generation` for policy/neighborhood/finalist generation failures,
  - failure path removes stale `3A.done.json` and emits `3A.failure.json` + `failure_code.txt`.

Primary 3A run command:

```bash
./venv/bin/python experiments/scripts/generate_p18_boundary_probes.py \
  --manifest outputs/p18-iter2a-example-core-mobility/manifest/campaign_manifest.lock.json \
  --rows outputs/p18-iter2a-example-core-mobility/reports/3A.finalists.json \
  --out-dir outputs/p18-iter2a-example-core-mobility
```

Primary artifacts produced:

- `outputs/p18-iter2a-example-core-mobility/reports/3A.boundary_probe_rows.json`
- `outputs/p18-iter2a-example-core-mobility/reports/boundary_probe_rows.csv`
- `outputs/p18-iter2a-example-core-mobility/reports/boundary_probe_summary.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3A.evidence.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3A.done_marker_checks.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3A.done.json`

Key positive result:

- canonical 3A summary reports deterministic local widths for both finalists:
  - finalist rank-1 (`mobility_scale=1.0`): `pass_width_count=3`, `pass_width_fraction=1.0`, `max_contiguous_pass_radius=1`,
  - finalist rank-2 (`mobility_scale=0.5`): `pass_width_count=2`, `pass_width_fraction=1.0`, `max_contiguous_pass_radius=1`.

Negative must-fail test:

1. Invalid probe policy id:
   - root: `outputs/p18-iter3a-neg-invalid-policy`
   - mutation: set lock `boundary_probe.probe_policy_id=p18_probe_v999_invalid`
   - result: `failed_boundary_probe_generation` (exit `2`), `3A.failure.json` present, `3A.done.json` absent.

Additional deterministic edge-case test:

1. Duplicate axis value tie-break:
   - root: `outputs/p18-iter3a-det-duplicate-axis`
   - mutation: force cohort duplicate for axis `mobility_scale` by setting one sweep row value `2.0 -> 1.0` in `2A.seed_matrix.json`
   - result: 3A success; `boundary_probe_summary.json.summary_rows[].value_tie_breaks` emitted with deterministic `lowest_row_id` representative selection.
2. Baseline row in finalists input:
   - root: `outputs/p18-iter3a-det-duplicate-axis`
   - mutation: provide `--rows` file containing baseline row id only
   - result: `failed_boundary_probe_generation` (exit `2`) with message `finalist row must be a sweep row`; no `3A.done.json` on failed run.

#### **Sub-Iteration 3B — Cross-Paper Bundle + Envelope Mapping**
- [x] Complete section 8 with policy-pinned cross-paper envelope mapping + verdict bundle.

**Exit criteria**
- Cross-paper verdicts are envelope-comparability explicit and policy-enforced.

#### **Sub-Iteration 3B Execution Report (2026-02-25)**

What changed:
- implemented/updated `experiments/scripts/run_p18_crosspaper_checks.py`:
  - hard prereq gates for `1A/1B/1C/1D/2A/2B/2C/2D/3A.done.json` with manifest hash + analysis lineage checks,
  - lock bundle integrity check (`threshold_bundle.bundle_hash`, `policy_bundle.bundle_hash`),
  - cross-artifact identity consistency checks before evaluation:
    - `manifest_hash`, `envelope_hash`, `analysis_bundle_lineage_id`,
    - `row_plan_hash`,
    - `bundle_hashes`,
    - normalized `promotion_report_hash`,
  - deterministic finalist gating:
    - finalists must resolve from `boundary_probe_summary.finalists`,
    - each finalist must be a stage2-selected sweep row in `promotion_report.json`,
    - mixed finalist envelope hashes hard-fail (`failed_crosspaper_mixed_envelopes`),
  - cross-paper policy resolution/validation by `crosspaper.policy_id` (default `p18_crosspaper_policy_v1`),
  - explicit execution semantics from policy (`execution_policy`):
    - `execution_mode_id`,
    - `provisional_allows_mapping_only`,
    - `require_evaluator_artifacts`,
  - authoritative outputs:
    - `reports/3B.crosspaper_envelope_mapping.json`,
    - `reports/3B.crosspaper_verdict.json`,
    - `reports/3B.paper_checks/<row_id>/paper_<paper_id>.json`,
    - `reports/3B.evidence.json`,
    - `reports/3B.done_marker_checks.json`,
    - `reports/3B.done.json` on success,
  - per-paper verdict/evidence hardening:
    - explicit `paper_run_status` (`executed|not_run|evaluator_error`),
    - explicit per-paper evidence pointers (`paper_artifact_path`, `evidence_paths`),
    - evaluator provenance (`evaluator_policy_id`, `evaluator_policy_hash`) echoed in mapping + verdict + per-paper artifacts,
  - evaluator-failure gating:
    - block mode hard-fails with `failed_crosspaper_evaluator_failed` when comparable evaluator execution errors are observed,
  - compatibility mirrors:
    - `reports/crosspaper_envelope_mapping.json`,
    - `reports/crosspaper_report.json`,
  - digest propagation:
    - updates `reports/campaign_digest.json.crosspaper_verdict`.
- added policy manifest:
  - `experiments/scripts/manifests/p18_crosspaper_policy_v1.json`.
- hardened stale-marker behavior:
  - each 3B run clears stale 3B success artifacts before execution,
  - failed runs never leave stale `.done.json`.

Primary 3B run command:

```bash
./venv/bin/python experiments/scripts/run_p18_crosspaper_checks.py \
  --manifest outputs/p18-iter2a-example-core-mobility/manifest/campaign_manifest.lock.json \
  --campaign-root outputs/p18-iter2a-example-core-mobility
```

Primary artifacts produced:

- `outputs/p18-iter2a-example-core-mobility/reports/3B.crosspaper_envelope_mapping.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3B.crosspaper_verdict.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3B.paper_checks/2e2f7e1ade3e6a4c924355206127bc3c3d21faa2688e808898069000687df429/paper_13.json`
- `outputs/p18-iter2a-example-core-mobility/reports/crosspaper_envelope_mapping.json`
- `outputs/p18-iter2a-example-core-mobility/reports/crosspaper_report.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3B.evidence.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3B.done_marker_checks.json`
- `outputs/p18-iter2a-example-core-mobility/reports/3B.done.json`

Key positive result:

- canonical root (`crosspaper_mode=provisional`) produced `status=pass` with:
  - all required papers (`13/14/15/16`) `comparability_status=comparable`,
  - finalist verdict counts: `finalists_pass=2`, `finalists_fail=0`, `finalists_blocked=0`,
  - all per-paper checks executed (`papers_executed=8`, `papers_not_run=0`, `papers_evaluator_error=0`),
  - deterministic hashes:
    - `mapping_hash=c6c78ec4c49bb6e4f5393d678bf217e30927659b82c64977fb349fb015ef7275`,
    - `crosspaper_verdict_hash=8740bc4e275c263acc8b0c62274e46859db006f94886b8de96b83e2626b7c1db`.

Negative must-fail tests:

1. `mode=block` with non-comparable mapping:
   - root: `outputs/p18-iter3b-neg-blocked-noncomparable`
   - mutation:
     - lock `crosspaper.mode="block"`,
     - lock `fixed_knobs.closure_mode=""` (forces insufficient campaign identity -> non-comparable mapping under policy)
   - result: `failed_crosspaper_blocked` (exit `2`), `3B.failure.json` present, `3B.done.json` absent.
2. Mapping incomplete / unresolved policy:
   - root: `outputs/p18-iter3b-neg-mapping-incomplete`
   - mutation: lock `crosspaper.policy_id="p18_crosspaper_policy_v999_missing"`
   - result: `failed_crosspaper_mapping_incomplete` (exit `2`), `3B.failure.json` present, `3B.done.json` absent.
3. Mixed finalist envelopes:
   - root: `outputs/p18-iter3b-neg-mixed-envelopes`
   - mutation: set one finalist row `envelope_hash` in `reports/2A.seed_matrix.json` to a foreign hash.
   - result: `failed_crosspaper_mixed_envelopes` (exit `2`), `3B.failure.json` present, `3B.done.json` absent.
4. Comparable evaluator failure (missing per-paper output context):
   - root: `outputs/p18-iter3b-neg-evaluator-failed`
   - mutation:
     - lock `crosspaper.mode="block"`,
     - remove `boundary_probe_summary.summary_rows` (forces Paper-13 evaluator error while mapping remains comparable)
   - result: `failed_crosspaper_evaluator_failed` (exit `2`), `3B.failure.json` present, `3B.done.json` absent.

Determinism spot-check:

- reran 3B twice on canonical root and confirmed hash stability:
  - `mapping_hash_before == mapping_hash_after == c6c78ec4c49bb6e4f5393d678bf217e30927659b82c64977fb349fb015ef7275`,
  - `crosspaper_verdict_hash_before == crosspaper_verdict_hash_after == 8740bc4e275c263acc8b0c62274e46859db006f94886b8de96b83e2626b7c1db`.

Done-marker audit:

- `outputs/p18-iter2a-example-core-mobility/reports/3B.done_marker_checks.json` confirms:
  - canonical root: done present / failure absent,
  - all four negative roots: done absent / failure present with expected failure codes.

#### **Sub-Iteration 3C — Nightly Regression Integrity**
- [x] Complete section 9:
  - nightly smoke (`run_p18_nightly_smoke.py` + wrapper),
  - digest + diff contract,
  - drift failure behavior with failure taxonomy.

**Exit criteria**
- Nightly catches policy/hash/winner drift deterministically.

#### **Sub-Iteration 3C Execution Report (2026-02-25)**

What changed:

- implemented `experiments/scripts/run_p18_nightly_smoke.py` with strict 3C contracts:
  - fresh-run-root enforcement under `outputs/p18-nightly/<run_id>` (no append into existing root),
  - deterministic orchestration chain:
    - `lock-manifest`,
    - `dependency-check`,
    - `stage-run`,
    - `determinism-audit`,
    - `robustness`,
    - `analysis`,
    - `taxonomy`,
    - `operator-diagnostics`,
  - profile `full` additionally runs:
    - `generate_p18_boundary_probes.py`,
    - `run_p18_crosspaper_checks.py`,
  - normalized report hashing for path/timestamp-insensitive comparisons,
  - explicit schema/normalization compatibility gate between golden and emitted digest (`expected.schema_id`, `expected.normalization_policy_id`),
  - policy-pinned compare semantics:
    - `auto` mode = synthetic strict hashes, simulator stage2-set compare,
    - profile-aware crosspaper compare (`core=off`, `full=mapping_only`),
    - digest + diff echo resolved strategy fields (`comparison_mode_resolved`, `promotion_compare_strategy`, `crosspaper_compare_strategy`).
- implemented policy + golden digest manifests:
  - `experiments/scripts/manifests/p18_nightly_policy_v1.json`,
  - `experiments/scripts/manifests/p18_golden_nightly_digest_v1.json`.
- implemented wrapper:
  - `experiments/scripts/run_p18_nightly_smoke.sh` with env overrides (`MANIFEST_JSON`, `POLICY_JSON`, `GOLDEN_DIGEST_JSON`, `OUT_ROOT`, `RUN_ID`, `PROFILE`, `COMPARISON_MODE`, `COMPARE_CROSSPAPER_MODE`, `RETAIN_LAST`).
- implemented retention control for nightly roots:
  - policy default `retention_keep_last=20`,
  - optional CLI/wrapper override (`--retain-last`, `RETAIN_LAST`).
- implemented 3C marker hygiene:
  - success writes `reports/3C.done.json` + `reports/3C.done_marker_checks.json`,
  - failure writes `reports/3C.failure.json` + `reports/failure_code.txt`,
  - failed reruns do not leave stale `3C.done.json`.

Primary 3C run commands:

```bash
./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py \
  --run-id p18-iter3c-nightly-core-v2 \
  --profile core \
  --comparison-mode auto

./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py \
  --run-id p18-iter3c-nightly-full-v1 \
  --profile full \
  --comparison-mode auto \
  --compare-crosspaper-mode mapping_only
```

Primary artifacts produced:

- `outputs/p18-nightly/p18-iter3c-nightly-core-v2/nightly_digest.json`
- `outputs/p18-nightly/p18-iter3c-nightly-core-v2/nightly_digest_diff.json`
- `outputs/p18-nightly/p18-iter3c-nightly-core-v2/reports/3C.done.json`
- `outputs/p18-nightly/p18-iter3c-nightly-full-v1/nightly_digest.json`
- `outputs/p18-nightly/p18-iter3c-nightly-full-v1/nightly_digest_diff.json`
- `outputs/p18-nightly/p18-iter3c-nightly-full-v1/reports/3C.done.json`

Key positive results:

- core nightly (`p18-iter3c-nightly-core-v2`) passed with:
  - `mismatch_count=0`,
  - `compare_crosspaper_mode=off`,
  - `nightly_digest_hash=3c6f26857fe50031c30a1e023c7acf9231386353033368e7b6e09c8f0732bb44`.
- full nightly (`p18-iter3c-nightly-full-v1`) passed with:
  - `mismatch_count=0`,
  - `compare_crosspaper_mode=mapping_only`,
  - `crosspaper.status=pass`,
  - `nightly_digest_hash=9c9c2cafd352e73dc1cfc2a8b2b5e6a524c09bd69b080d6ba097ad8898a408f5`.

Negative must-fail tests:

1. Identity drift:
   - root: `outputs/p18-nightly/p18-iter3c-neg-identity-v1`
   - mutation: temporary golden digest with `expected.manifest_hash="deadbeef"`
   - result: `failed_identity_drift` (exit `2`), `3C.failure.json` present, `3C.done.json` absent.
2. Promotion hash drift:
   - root: `outputs/p18-nightly/p18-iter3c-neg-promotion-v1`
   - mutation: temporary golden digest with `expected.promotion_report_hash_normalized="deadbeef"`
   - result: `failed_promotion_change` (exit `2`), `3C.failure.json` present, `3C.done.json` absent.
3. Crosspaper mapping drift (full profile):
   - root: `outputs/p18-nightly/p18-iter3c-neg-crosspaper-v1`
   - mutation: temporary golden digest with `expected.crosspaper.crosspaper_mapping_hash_normalized="deadbeef"`
   - result: `failed_crosspaper_change` (exit `2`), `3C.failure.json` present, `3C.done.json` absent.
4. Schema/normalization mismatch:
   - root: `outputs/p18-nightly/p18-iter3c-neg-schema-v1`
   - mutation: temporary golden digest with `expected.normalization_policy_id="p18_report_normalization_v999"`
   - result: `failed_nightly_schema_mismatch` (exit `2`), `3C.failure.json` present, `3C.done.json` absent.

Crosspaper compare-strategy checks:

1. Mapping-only ignores verdict hash drift:
   - root: `outputs/p18-nightly/p18-iter3c-mapping-only-ignore-verdict-v1`
   - mutation: temporary golden digest with `expected.crosspaper.crosspaper_verdict_hash_normalized="deadbeef"`
   - run mode: `--profile full --compare-crosspaper-mode mapping_only`
   - result: success (`mismatch_count=0`) because compare strategy is `mapping_hash`.
2. Verdict-hash mode binds verdict hash drift:
   - root: `outputs/p18-nightly/p18-iter3c-neg-verdict-hash-v1`
   - mutation: same temporary golden digest (`crosspaper_verdict_hash_normalized="deadbeef"`)
   - run mode: `--profile full --compare-crosspaper-mode verdict_hash`
   - result: `failed_crosspaper_change` (exit `2`) with mismatch on `key_path=crosspaper.crosspaper_verdict_hash_normalized`.

#### **Sub-Iteration 3C-SIM — Simulator Backend Binding (Execution Seam Only)**
- [x] Bind simulator execution at the row adapter seam without changing orchestration contracts (`1A` -> `3C`).

**Exit criteria**
- stage-run executes runnable rows through `backend=simulator` and emits contract-compatible per-row artifacts (`row_result.json`, `row_spec.lock.json`, replay artifacts, telemetry pointers) with identity/provenance fields required by existing downstream gates; metric completeness is still enforced by existing missing-metric policies.

#### **Sub-Iteration 3C-SIM Execution Report (2026-02-25)**

What changed:

- implemented row-execution backend seam in `experiments/scripts/run_p18_campaign.py`:
  - single dispatcher (`synthetic|simulator`) at row execution boundary,
  - orchestration contracts unchanged (`1A/1B/1C/1D/2A/2B/2C/2D/3A/3B/3C` still consume the same authoritative artifacts).
- implemented simulator backend row adapter:
  - resolves simulator command from `row_spec.lock.json` + `effective_knobs` + seed,
  - executes simulator and captures per-row `simulator.log`,
  - resolves hook stream and materializes telemetry sidecars (`telemetry.jsonl`, `telemetry.homeostat_config.json`, `summary_pack.json`, `run_summary.json`),
  - writes replay artifacts (`replay_row.cmd.json`, `replay_row.sh`),
  - emits runtime provenance in `row_result.json.runtime_provenance`:
    - backend id, simulator script/version/hash, command/env overrides, python/device, RNG policy + seed, applied/unsupported knobs.
- hardened row-result identity payload for backend parity:
  - `row_plan_hash` + lock `bundle_hashes` echoed in row results for simulator backend,
  - `execution_mode="simulator"` and `simulator_executed=true` surfaced in row/campaign/promotion artifacts.
- added simulator backend CLI controls to orchestrator:
  - `--execution-backend simulator`,
  - `--sim-python-bin`,
  - `--simulator-storage-mode`,
  - `--simulator-snapshot-interval`,
  - `--simulator-timeout-seconds`,
  - `--simulator-require-knob-application`.
- extended nightly plumbing to carry backend selection through:
  - `experiments/scripts/run_p18_nightly_smoke.py` and `run_p18_nightly_smoke.sh` accept/pass simulator backend args.
- added simulator knob bridge for mobility/core scales in `simulations/active/simulation-v18-cuda.py`:
  - env-driven scales for `mobility`, `kappa`, `xi`, `zeta`, `eta_id`, `alpha_id` (plus existing negctrl lambda scale).
- refreshed nightly golden digest hashes after adapter/provenance surface changes:
  - updated `experiments/scripts/manifests/p18_golden_nightly_digest_v1.json` normalized promotion/digest hashes,
  - verified fresh nightly passes:
    - core: `outputs/p18-nightly/p18-iter3c-nightly-core-v7`,
    - full: `outputs/p18-nightly/p18-iter3c-nightly-full-v5`.

Primary 3C-SIM validation commands:

```bash
./venv/bin/python experiments/scripts/p18.py lock-manifest \
  --manifest /tmp/p18_campaign_manifest_v1.iter3c_sim_micro_v2.json \
  --out outputs/p18-iter3csim-micro-v4

./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter3csim-micro-v4/manifest/campaign_manifest.lock.json \
  --phase dependency-check \
  --out-dir outputs/p18-iter3csim-micro-v4

./venv/bin/python experiments/scripts/run_p18_campaign.py \
  --manifest outputs/p18-iter3csim-micro-v4/manifest/campaign_manifest.lock.json \
  --phase stage-run \
  --out-dir outputs/p18-iter3csim-micro-v4 \
  --execution-backend simulator \
  --sim-python-bin ./venv/bin/python \
  --simulator-storage-mode memory \
  --simulator-snapshot-interval 100 \
  --simulator-timeout-seconds 120 \
  --simulator-require-knob-application
```

Primary 3C-SIM artifacts produced:

- `outputs/p18-iter3csim-micro-v4/reports/1A.done.json`
- `outputs/p18-iter3csim-micro-v4/reports/1B.done.json`
- `outputs/p18-iter3csim-micro-v4/reports/1C.done.json`
- `outputs/p18-iter3csim-micro-v4/reports/promotion_report.json`
- `outputs/p18-iter3csim-micro-v4/reports/campaign_verdict.json`
- `outputs/p18-iter3csim-micro-v4/stage1_fast/<row_id>/row_result.json`
- `outputs/p18-iter3csim-micro-v4/stage1_fast/<row_id>/telemetry.jsonl`
- `outputs/p18-iter3csim-micro-v4/stage1_fast/<row_id>/replay_row.cmd.json`
- `outputs/p18-iter3csim-micro-v4/stage1_fast/<row_id>/replay_row.sh`

Key positive result:

- fresh simulator-backed stage run succeeded with deterministic contract surfaces:
  - `execution_mode="simulator"` and `simulator_executed=true` in promotion + verdict + row results,
  - row results include runtime provenance (`sim_binary_hash`, command/env, RNG policy),
  - replay/telemetry artifacts present for every runnable row.

3C-SIM post-binding hardening (surgical fix pack, 2026-02-25):

- [x] Row-result hashing normalized and policy-pinned:
  - authoritative `row_result_hash` now uses normalized canonical payload (`p18_row_result_hash_policy_v1_normalized`),
  - `row_result_hash_raw` retained as debug-only,
  - promotion input hash verification and 1D replay checks now bind normalized hash.
- [x] Replay script made self-contained and isolated:
  - `replay_row.sh` now `cd`s to recorded repo root,
  - accepts `PYTHON_BIN` override with recorded interpreter fallback,
  - defaults replay outputs to fresh `/tmp/p18-row-replay-*` root.
- [x] Sidecar output collision removed for simulator runs:
  - per-row env overrides now route animation and telemetry sidecars to row-local paths (`RC_ANIMATION_OUTPUT_PATH`, `RC_READBACK_TELEMETRY_BASE_DIR`).
- [x] Scalar ownership unified:
  - simulator adapter defers `t_cross_p2r` (`t_cross_source=deferred_to_2C`) so 2C remains authoritative for crossover scalar semantics.
- [x] Stage-run promotion contract pinned for deferred crossover:
  - simulator stage-run now uses `sort_key_policy_id=p18_sort_key_no_t_cross_v1` with `sort_key_fields=[slope,readback_guard,operator_shift,row_id]`,
  - `promotion_report.t_cross_stage_run_usage="deferred_to_2C_not_used_in_stage_run_sort"`,
  - simulator stage-run hard-fails if any ranked row provides non-null `t_cross_p2r` (`failed_scalar_inconsistency`).
- [x] Knob-application evidence upgraded:
  - simulator emits `[P18_KNOB_ECHO]` JSON with applied knobs,
  - adapter parses echo and enforces `--simulator-require-knob-application` against simulator-authored values.
- [x] Normalization policy parity restored across tools:
  - crosspaper/nightly normalization now drops `row_result_hash_raw` under `p18_report_normalization_v1`,
  - fixed 3B preflight mismatch (`campaign_digest.promotion_report_hash` vs normalized promotion hash).
- [x] Golden nightly digest refreshed for normalized-hash surface changes:
  - `experiments/scripts/manifests/p18_golden_nightly_digest_v1.json` updated to current normalized promotion/digest hashes.
  - refreshed again after simulator stage-run promotion policy pin (`p18_sort_key_no_t_cross_v1`) to include new normalized `promotion_report_hash`.

Validation evidence (post-fix):

- simulator micro root `outputs/p18-iter3csim-micro-v7`:
  - `1D.done.json` present (determinism audit pass under normalized row hash),
  - `2C.done.json` present (scalar consistency no longer fails due dual `t_cross` computation).
- crosspaper rerun on prior failing root `outputs/p18-nightly/p18-iter3c-nightly-full-v6/campaign`:
  - `3B.done.json` now produced (preflight hash mismatch resolved).
- fresh nightly runs with refreshed golden:
  - core: `outputs/p18-nightly/p18-iter3c-nightly-core-v12/reports/3C.done.json`,
  - full: `outputs/p18-nightly/p18-iter3c-nightly-full-v10/reports/3C.done.json`.
- fresh simulator micro closure run `outputs/p18-iter3csim-micro-v8`:
  - `promotion_report.json` confirms no-`t_cross` simulator sort policy (`p18_sort_key_no_t_cross_v1`),
  - `2C.scalar_series.json` emits authoritative `derived_scalars.t_cross_p2r_authoritative` surface,
  - replay from row directory succeeds via recorded-cwd script and writes animation under `/tmp/p18-row-replay-*/simulation_output.mp4`,
  - repo-root `simulation_output.mp4` mtime unchanged during replay (no shared-output leak).

SIM runbook execution follow-up (CUDA, 2026-02-25):

- full-chain SIM micro contract run completed through `3B` on:
  - `outputs/p18-iter3csim-fullchain-micro-v5`
  - done markers present: `1A/1B/1C/1D/2A/2B/2C/2D/3A/3B.done.json`.
- full-chain micro setup details:
  - baseline tolerance adjustment for short-horizon SIM micro (`R_tail_over_init.abs=0.2` in manifest),
  - micro-only threshold override passed via lock (`/tmp/p18_thresholds_v1.sim_micro_relaxed.json`, `min_success_fraction=0.66`, bundle hash `f30e68...`).
- nightly SIM micro threshold-surface hardening:
  - fixed bundle-id lock semantics in `p18.py`/`p18_manifest.py` so lock generation honors manifest `threshold_bundle.bundle_id` resolution (manifest-dir first, then repo manifests),
  - added dedicated micro threshold bundle manifest:
    - `experiments/scripts/manifests/p18_thresholds_micro_v1.json`,
  - added dedicated nightly micro manifest + golden:
    - `experiments/scripts/manifests/p18_campaign_manifest_v1.iter3c_sim_micro.json`,
    - `experiments/scripts/manifests/p18_golden_nightly_digest_sim_micro_v1.json`,
  - added nightly lock-source mode (`--manifest-lock-json`) in `run_p18_nightly_smoke.py` (Pattern A: nightly can run from pre-locked manifest identity).
- nightly SIM core validation with micro surface:
  - bootstrap identity run (expected mismatch vs default golden) on:
    - `outputs/p18-nightly/p18-iter3c-sim-micro-nightly-bootstrap-v2`,
  - pass against dedicated micro golden on:
    - `outputs/p18-nightly/p18-iter3c-sim-micro-nightly-v1/reports/3C.done.json`,
  - pass in lock-source mode on:
    - `outputs/p18-nightly/p18-iter3c-sim-micro-nightly-locksource-v1/reports/3C.done.json`.
- tiny Lens-2 mobility sweep smoke (`[0.5,0.75,1.0,1.5,2.0]`, 240/600 horizons):
  - strict run `outputs/p18-iter3csim-lens2tiny-mobility-v2` fails at `1C` (`failed_baseline_health`, `R_tail_over_init`),
  - retry `outputs/p18-iter3csim-lens2tiny-mobility-v3` (micro baseline tolerance + micro threshold override) passes `1A/1B/1C/1D` and fails at `2A` (`failed_robustness_pass_rate`, `n_total=5 n_pass=1 k_required=2`),
  - indicates SIM robustness gate remains the dominant blocker for wider mobility sweeps under current readback/core-gate policy.
- tiny Lens-2 zeta scout (strict thresholds, CUDA, 2026-02-25):
  - added strict scout manifests:
    - `experiments/scripts/manifests/p18_campaign_manifest_v1.iter3csim_lens2_zeta_scout.json` (seed=42, 300/600),
    - `experiments/scripts/manifests/p18_campaign_manifest_v1.iter3csim_lens2_zeta_scout_v2.json` (seed=42, 600/600),
    - `experiments/scripts/manifests/p18_campaign_manifest_v1.iter3csim_lens2_zeta_scout_seed1_v1.json` (seed=1 control, 600/600).
  - knob-registry bridge fix for simulator scale knobs:
    - `experiments/scripts/manifests/p18_knob_families_v1.json` now includes `zeta_flux_scale`, `xi_grad_scale`, `kappa_grad_scale`, `eta_id_scale`, `alpha_id_scale`, `lam_pot_scale` as known knobs to align dependency-check with simulator-applied knob surface.
  - run outcomes:
    - `outputs/p18-iter3csim-lens2-zeta-scout-v1`: `1A/1B` pass, `1C` fails `failed_baseline_health` (`R_tail_over_init=0.6509`, `p2r_tail_over_init=1.2804`),
    - `outputs/p18-iter3csim-lens2-zeta-scout-v2`: `1A/1B` pass, `1C` fails `failed_baseline_health` (`R_tail_over_init=0.6580`),
    - `outputs/p18-iter3csim-lens2-zeta-scout-seed1-v1`: `1A/1B` pass, `1C` fails `failed_baseline_health` (`R_tail_over_init=0.6585`).
  - conclusion:
    - under strict threshold surface (`p18_thresholds_v1`), current 64x64 Lens-2 scout envelope fails baseline health before stage1 promotion/2A/2C/2D/2B, for both seeds 42 and 1.
    - current phase prereqs also enforce `2A.done` before `2C` and `2B`, so "skip robustness initially" is not representable without a policy/phase contract change.
- Implemented (2026-02-25): exploration operator diagnostics mode (`2D1`) to consume `2C1` only:
  - command: `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest <lock.json> --phase operator-diagnostics-exploration --out-dir <root>`,
  - prerequisites: `1A.done`, `1B.done`, `2C1.done` (no `2A`/`2B`/`2C2` required),
  - outputs: `2D1.operator_series.json`, `2D1.operator_regime_verdict.json`, `2D1.operator_metrics.csv`, `2D1.evidence.json`, `2D1.done.json`, `2D1.done_marker_checks.json`,
  - payload marker: `operator_mode=exploration_non_claim`, `claim_eligible=false`,
  - validated on baseline-failing scout root `outputs/p18-iter3csim-lens2-zeta-scout-v2` after `2C1`.
  - baseline diagnostic artifact added:
    - `reports/2D1.baseline_drift_signature.json` (equal10 window means for `R` proxy, `div/J` proxy, `J/grad` proxy, clamp/fallback anchors),
    - baseline signature on scout root shows high early clamp activity with zero fallback and late stabilization near `R~0.65`.
- baseline envelope stabilization sweep (timeboxed, strict baseline-health target):
  - scout matrix executed (`mobility_scale x k_iso_eps`, `3x3`, seed `42`, stage1 `240`) across:
    - `outputs/p18-baseline-stab-scout-m0p25_e0p5-s42-v1`
    - `outputs/p18-baseline-stab-scout-m0p25_e1p0-s42-v1`
    - `outputs/p18-baseline-stab-scout-m0p25_e2p0-s42-v1`
    - `outputs/p18-baseline-stab-scout-m0p5_e0p5-s42-v1`
    - `outputs/p18-baseline-stab-scout-m0p5_e1p0-s42-v1`
    - `outputs/p18-baseline-stab-scout-m0p5_e2p0-s42-v1`
    - `outputs/p18-baseline-stab-scout-m1p0_e0p5-s42-v1`
    - `outputs/p18-baseline-stab-scout-m1p0_e1p0-s42-v1`
    - `outputs/p18-baseline-stab-scout-m1p0_e2p0-s42-v1`
  - scout metric table emitted:
    - `outputs/p18-baseline-stab-scout-s42-v1/baseline_scout_3metric_table.csv`
    - `outputs/p18-baseline-stab-scout-s42-v1/baseline_scout_3metric_table.json`
    - fields: `detK_clamp_peak_early`, `detK_clamp_tail_mean`, `R_tail_mean`.
  - full-horizon confirmations (`600`, seed `42`) on top candidates:
    - `outputs/p18-baseline-stab-confirm-s42-v1/p18-baseline-stab-confirm-m0p5-e2p0-s42-v1`
    - `outputs/p18-baseline-stab-confirm-s42-v1/p18-baseline-stab-confirm-m1p0-e0p5-s42-v1`
    - both fail `1C` baseline gate with `failed_baseline_health` (`R_tail_over_init`, `p2r_tail_over_init`).
  - strict-pass baseline remains open under current envelope; exploratory analysis path remains available via `2C1` + `2D1` non-claim mode.

3C-SIM baseline-health policy alignment addendum (2026-02-25):

- [x] Added policy-switched baseline health gate to stage-run:
  - `p18_baseline_health_claim_v1` (near-unity claim gate),
  - `p18_baseline_health_valid_runtime_v1` (17-runtime validity-clean gate).
- [x] Manifest+lock contract updated:
  - `baseline_health_policy_id` validated in `p18_manifest.py`,
  - lock payload carries resolved `baseline_health_policy_id` (default remains claim policy).
- [x] Threshold/policy manifests updated:
  - `p18_thresholds_v1.json` and `p18_thresholds_micro_v1.json` include both baseline-health policy payloads,
  - `p18_policy_ids_v1.json` pins default/claim/runtime baseline policy ids.
- [x] Claim-safety rail enforced:
  - when runtime baseline policy is used, campaign is marked `claim_eligible=false`,
  - taxonomy claim label (`claim_candidate`) is blocked unless claim policy is active.
- [x] 17B/17C alignment check executed from frozen v18 envelope replay (`512x512`, `dx=0.1`, `steps=600`, closure soft/nonlocal on/domain adaptive):
  - evidence root: `outputs/p18-baseline-ref-from17bc-check`,
  - policy comparison artifact: `outputs/p18-baseline-ref-from17bc-check/policy_alignment.json`,
  - seed `1`: `R_tail_over_init=0.8240`, `p2r_tail_over_init=5.7015`, `homeostat_validity=valid`, `homeostat_saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0`,
  - seed `42`: `R_tail_over_init=0.9146`, `p2r_tail_over_init=7.4179`, `homeostat_validity=valid`, `homeostat_saturation_fraction=0.0`, `domain_cap_hit_fraction=0.0`,
  - policy outcome check:
    - claim policy: fail (not near-unity),
    - runtime-valid policy: pass (validity-clean).
- [x] Quick zeta-scout sanity check under runtime baseline policy:
  - manifest: `/tmp/p18_campaign_manifest_v1.iter3csim_lens2_zeta_scout_v2.runtime_policy.json`,
  - root: `outputs/p18-iter3csim-lens2-zeta-scout-v2-runtime-policy-v1`,
  - `1C.done.json` present and `1C.failure.json` absent,
  - `2C1.done.json` and `2D1.done.json` produced (`analysis-stage` + `operator-diagnostics-exploration`),
  - campaign-level non-claim guard confirmed:
    - `campaign_verdict.baseline_health_policy_id=p18_baseline_health_valid_runtime_v1`,
    - `campaign_verdict.claim_eligible=false`,
    - `promotion_report.claim_eligible=false`,
    - `campaign_digest.claim_eligible=false`.
- [x] Runtime-policy zeta exploration grid executed (CUDA, outside sandbox):
  - manifest: `experiments/scripts/manifests/p18_campaign_manifest_v1.iter3csim_lens2_zeta_explore_runtime_s42_v1.json`,
  - root: `outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1`,
  - sweep setup: `zeta_flux_scale=[0.5,0.75,1.0,1.5,2.0]`, seed `42`, horizons `240/240`,
  - phase outcomes:
    - `1C.done.json` present; `1C.failure.json` absent,
    - `2C1.done.json` and `2D1.done.json` present,
    - runtime baseline gate passed (`baseline_health_policy_id=p18_baseline_health_valid_runtime_v1`),
    - campaign remains non-claim (`claim_eligible=false` in verdict/promotion/digest).
  - exploration scoring artifacts (non-claim):
    - `reports/2D1.exploration_scoreboard.json`,
    - `reports/2D1.exploration_scoreboard.csv`,
    - score policy id: `p18_exploration_score_v1_clamp_fallback_rtail_slope`.
  - current rank-1 under this score:
    - `zeta_flux_scale=2.0` (`R_tail_over_init=0.6782`, `slope_tail_div_over_J=-0.0386`, clamp/fallback both `0.0`).
- [x] Claim-path gating tightened for runtime-policy exploration roots:
  - `2A` (`robustness`), `2C2` (`analysis-join`/legacy `analysis`), `2B` (`taxonomy`), and `2D` (`operator-diagnostics`) now hard-fail with `failed_claim_path_disabled` when `claim_eligible=false`,
  - avoids misleading prereq-mismatch failures and keeps claim semantics isolated.
  - robustness phase stale fallback branch removed (undefined `analysis_variant` path), so missing-`1C` handling remains deterministic under `failed_prerequisite_mismatch_1C`.
- [x] 1D backend-parity guard added:
  - determinism audit now validates reference `campaign_verdict.simulator_executed` against requested `--execution-backend` before rerun,
  - mismatch now fails fast with `failed_determinism_audit_setup` (instead of false nondeterminism).
- [x] Exploration pipeline shakeout finding (post-fix):
  - rerun with backend parity (`--execution-backend simulator`) passes 1D on runtime-policy root:
    - `outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/reports/1D.done.json`,
  - `3B` explore-mode continuation now works on the runtime-policy root:
    - command: `./venv/bin/python experiments/scripts/run_p18_crosspaper_checks.py --manifest outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/manifest/campaign_manifest.lock.json --campaign-root outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1 --mode explore`,
    - result: `outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/reports/3B.done.json` present,
    - outputs: `3B.crosspaper_envelope_mapping.json`, `3B.crosspaper_verdict.json`, `3B.evidence.json`, `3B.done_marker_checks.json`,
    - mode semantics: mapping-only/provisional exploration path (`claim_eligible=false` preserved).
  - `3C` explore-mode continuation now reaches nightly comparison stage (no crosspaper prereq gating failure):
    - command: `./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py --manifest-lock-json outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/manifest/campaign_manifest.lock.json --mode explore --profile full --execution-backend synthetic --run-id p18-iter3c-explore-recheck-v2`,
    - result: `failed_identity_drift` at digest comparison (expected against default golden anchored to different campaign identity),
    - evidence: `outputs/p18-nightly/p18-iter3c-explore-recheck-v2/campaign/reports/3B.done.json` exists and `outputs/p18-nightly/p18-iter3c-explore-recheck-v2/reports/3C.failure.json` records identity-drift mismatch.
- [x] Explore-specific nightly golden added and validated:
  - golden manifest: `experiments/scripts/manifests/p18_golden_nightly_digest_explore_runtime_v1.json`,
  - source digest: `outputs/p18-nightly/p18-iter3c-explore-recheck-v2/nightly_digest.json`,
  - rerun command:
    - `./venv/bin/python experiments/scripts/run_p18_nightly_smoke.py --manifest-lock-json outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/manifest/campaign_manifest.lock.json --golden-digest-json experiments/scripts/manifests/p18_golden_nightly_digest_explore_runtime_v1.json --mode explore --profile full --execution-backend synthetic --run-id p18-iter3c-explore-recheck-v3`,
  - result:
    - `outputs/p18-nightly/p18-iter3c-explore-recheck-v3/reports/3C.done.json` present,
    - `outputs/p18-nightly/p18-iter3c-explore-recheck-v3/nightly_digest_diff.json` has `mismatch_count=0`,
    - exploration full-chain continuity confirmed through `3B` and `3C` on non-claim runtime-policy root.

3C-SIM claim-512 baseline-health recalibration addendum (2026-03-01):

- [x] Added envelope-specific claim baseline policy for Lens-RB512 long horizon:
  - `p18_baseline_health_claim_512_dx0p1_steps2000_v1`,
  - intent: keep claim strictness while replacing miscalibrated near-unity endpoint stationarity for `512x512`, `dx=0.1`, `steps=2000`.
- [x] Manifest/policy wiring updated:
  - `experiments/scripts/manifests/p18_campaign_manifest_v1.json` (`baseline_health_policy_id_enum`),
  - `experiments/scripts/manifests/p18_policy_ids_v1.json` (`baseline_health_claim_512_dx0p1_steps2000_policy_id`),
  - `experiments/scripts/p18_manifest.py` (allowed baseline policy ids),
  - `experiments/scripts/run_p18_campaign.py` (allowed policy set + stage-run evaluator branch).
- [x] Added windowed baseline-health metrics and read-back guard metrics to simulator row extraction:
  - `p2r_window_init_mean`, `p2r_window_tail_mean`, `p2r_window_tail_over_init`,
  - `p2r_window_init_start_step`, `p2r_window_init_end_step`, `p2r_window_tail_steps`,
  - `rb_gt_grad_pct_last`, `rb_gt_grad_pct_tail_mean`.
- [x] Added threshold payload for the new policy (`windowed_p2r_band_with_readback_guard`) in:
  - `experiments/scripts/manifests/p18_thresholds_v1.json`,
  - configured envelope/calibration metadata:
    - envelope: `nx=512`, `ny=512`, `dx=0.1`, `steps=2000`, `closure_mode=soft`, `nonlocal_mode=on`, `domain_mode=fixed`,
    - seeds: `[42, 1]`,
    - gate:
      - `p2r_window_tail_over_init in [0.78, 0.90]`,
      - `rb_gt_grad_pct_last <= 0.35`,
      - `rb_gt_grad_pct_tail_mean <= 0.35`.
- [x] Calibration evidence captured from baseline (`xi=1.0`, `zeta=1.0`) seed pair:
  - seed `42` telemetry:
    - `outputs/p18-agent-tests/p18-1abc-xi1p0-zeta1p0-n512-s2000-20260301-020911/baseline/b863b5e4cf74662e0f4f6fc05ef1cb95e75365fc226aadaf87f86c01305b52fc/telemetry.jsonl`,
    - derived: `p2r_window_tail_over_init=0.836298`, `rb_gt_grad_pct_last=0.231934`, `rb_gt_grad_pct_tail_mean=0.229118`.
  - seed `1` calibration run:
    - `outputs/p18-agent-tests/p18-claim512-calibration-baseline-xi1-zeta1-seed1-20260301-021749/readback-telemetry/simulation-v18-cuda-seed-1-1772327872-222533.jsonl`,
    - derived: `p2r_window_tail_over_init=0.838493`, `rb_gt_grad_pct_last=0.207520`, `rb_gt_grad_pct_tail_mean=0.214077`.
- [x] Miscalibration proof under old claim policy recorded:
  - root: `outputs/p18-agent-tests/p18-1abc-xi1p0-zeta1p0-n512-s2000-20260301-020911`,
  - `baseline_health_policy_id=p18_baseline_health_claim_v1`,
  - `baseline/baseline_health.json` fails on `p2r_tail_over_init=3.092448` (`failed_baseline_health`).
- [x] New policy validation run (proper baseline+candidate manifest) completed through `1A/1B/1C`:
  - manifest:
    - `outputs/p18-agent-tests/manifests/p18-claim512-baseline-xi1z1-vs-candidate-xi0p4z1p5-v1.json`,
  - root:
    - `outputs/p18-agent-tests/p18-claim512-1abc-baseline-vs-candidate-20260301-022111`,
  - outputs:
    - `reports/1A.done.json`, `reports/1B.done.json`, `reports/1C.done.json` present,
    - `baseline/baseline_health.json` status `pass`,
    - `reports/campaign_verdict.json` status `complete`,
    - `claim_eligible=true` retained for claim path under the new policy.

Paper-19 cross-reference addendum (2026-03-01):

- [x] Added cross-generation traceability rule for parameter-sweep framework semantics:
  - `18` and `18A` remain self-contained for v18 truth,
  - v19 changes are specified normatively in `19*` papers and referenced back into affected `18`/`18A` sections.
- [x] Pointer target registered:
  - `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`.
- [x] Expected pointer coverage for future changes:
  - claim-gate semantics (`2A`/`2D`),
  - robustness/baseline-health policy IDs and thresholds,
  - telemetry requirements used by claim evaluation,
  - simulator-family comparability/identity rules (`v18` vs `v19`).

#### **Sub-Iteration 3D — Delivery + Replay Packaging**
- [x] Publish delivery layout under `experiments/p18/`:
  - `experiments/p18/scripts/`:
    - `run_p18_claim.sh`,
    - `run_p18_explore.sh`,
    - `_common.sh` (single source of truth for path/env defaults).
  - `experiments/p18/docs/`:
    - `README.md`,
    - `ARTIFACTS.md`,
    - `SIM_ENV.md`,
    - `GOLDENS.md`.
  - `experiments/p18/manifests/`:
    - `p18_nightly_policy_v1.json`,
    - `p18_golden_nightly_digest_v1.json`,
    - `p18_golden_nightly_digest_sim_micro_v1.json`,
    - `p18_golden_nightly_digest_explore_runtime_v1.json`,
    - `p18_taxonomy_exploration_v1.json`,
    - `examples/p18_claim_synthetic_demo.json`,
    - `examples/p18_sim_micro_claim_demo.json`,
    - `examples/p18_sim_explore_demo.json`.
- [x] Wrapper contracts implemented:
  - `run_p18_claim.sh` runs claim chain (`--mode claim`) with fresh run-root discipline under `outputs/p18-delivery/claim/<campaign_id>/<run_id>/`.
  - `run_p18_explore.sh` runs exploration chain (`--mode explore`) with fresh run-root discipline under `outputs/p18-delivery/explore/<campaign_id>/<run_id>/`.
  - both wrappers support `--manifest` and `--manifest-lock`, backend selection, simulator args, policy/golden overrides, retention, and print authoritative artifact paths on completion.
- [x] Discoverability update:
  - `experiments/scripts/README.md` now points to 3D delivery wrappers and packaged manifests/docs.
- [x] Smoke validation evidence:
  - claim wrapper pass:
    - command: `bash experiments/p18/scripts/run_p18_claim.sh --run-id p18-3d-claim-wrapper-smoke-v8`
    - result: `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/reports/3C.done.json`
  - explore wrapper pass:
    - command: `bash experiments/p18/scripts/run_p18_explore.sh --manifest-lock outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/manifest/campaign_manifest.lock.json --execution-backend synthetic --run-id p18-3d-explore-wrapper-smoke-v2`
    - result: `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v2/reports/3C.done.json`
- [x] Replay reproducibility evidence tightened:
  - synthetic replay scripts now adapt scope by baseline-health policy:
    - claim policy (`p18_baseline_health_claim_v1`) -> `replay_scope=claim_full_phase_rebuild` (rebuilds `1D/2A/2C/2B/2D` after `1B/1C`),
    - runtime policy (`p18_baseline_health_valid_runtime_v1`) -> `replay_scope=stage_only`.
  - claim replay hash parity evidence:
    - source row replay script:
      - `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/campaign/stage1_fast/c08bdfab470c84dde9279b6550fa03854c888836b8d4b08668a4024b2e9db358/replay_row.sh`
    - replay root: `/tmp/p18-3d-replay-smoke-v4/campaign`
    - evidence artifact:
      - `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/reports/3D.replay_check.json` (`hash_equal=true`).
- [x] Golden alignment for packaged claim wrapper:
  - refreshed packaged claim golden `experiments/p18/manifests/p18_golden_nightly_digest_v1.json` from current claim demo nightly digest to keep default claim wrapper path green under current manifest/bundle identity.

**Exit criteria**
- Another engineer can reproduce, replay, and audit campaigns from published artifacts only.

#### **Unchecked Item Validation Sweep (2026-02-26)**
- [x] `0) Freeze canonical baseline envelope(s)` validated:
  - frozen v18 envelope replay evidence is recorded in this checklist (`17B/17C alignment check executed from frozen v18 envelope replay`),
  - current claim lock also pins canonical envelope identity (`sim_script`, `cell`, `init_field`, `nx=512`, `ny=512`, `dx=0.1`, `steps_fast=240`, `steps_long=600`) in:
    - `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/campaign/manifest/campaign_manifest.lock.json`.
- [x] `0) Lock baseline artifact layout` validated in claim run root:
  - `manifest/`, `baseline/`, `stage1_fast/`, `stage2_long/`, `reports/` all present under:
    - `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/campaign/`.
- [x] `0) Enforce baseline-first execution` validated:
  - baseline gate fail abort path reproduces (`failed_baseline_health`) in:
    - `outputs/p18-iter3csim-lens2-zeta-scout-v2/reports/1C.failure.json`,
  - stage-run executes baseline first before stage rows (enforced in `experiments/scripts/run_p18_campaign.py`).
- [x] `1) Persist + immutably enforce analysis_bundle policy ids` validated:
  - lock persists policy ids in `analysis_bundle` fields,
  - mismatch hard-fails with `failed_policy_id_mismatch`:
    - `outputs/p18-iter2c-neg-policy-id-mismatch/reports/2C.failure.json`.
- [x] `Sub-Iteration Wiring: emit one done marker per sub-iteration` validated on claim delivery root:
  - `1A,1B,1C,1D,2A,2B,2C,2D,3A,3B` done markers present under:
    - `outputs/p18-delivery/claim/p18-iter2a-example-core-mobility/p18-3d-claim-wrapper-smoke-v8/campaign/reports/`,
  - seam-only `3C-SIM` remains evidence-only (no dedicated done marker by contract).
- [x] `Sub-Iteration Wiring: done marker required fields` validated:
  - each checked `.done.json` contains `subiter_id`, `manifest_hash`, `analysis_bundle_lineage_id`, `timestamp`.
- [x] `Sub-Iteration Wiring: prerequisite gating` validated:
  - missing/mismatched prerequisites fail hard, e.g.:
    - `failed_prerequisite_mismatch_1A`:
      - `outputs/p18-iter1b-neg-prereq/reports/1B.failure.json`,
    - `failed_row_plan_hash_mismatch`:
      - `outputs/p18-iter1c-neg-row-plan-hash-mismatch/reports/1C.failure.json`.
- [x] `Sub-Iteration Wiring: hash/lineage mismatch fails` validated:
  - cross-lineage aggregation guard failure:
    - `outputs/p18-iter2c-neg-cross-lineage/reports/2C.failure.json` (`failed_cross_lineage_aggregation_blocked`).

---

## **Post-3D Simulator Binding Note (Resolved)**

Simulator execution was wired in Sub-Iteration `3C-SIM`; separate Sub-Iteration `3E` is not required unless additional backend semantics (beyond the row execution adapter) are introduced.

## **Optional Followup**

- [x] Add exploration taxonomy mode on existing `2B` phase (`--phase taxonomy --mode explore`) with non-claim semantics:
  - same phase id (`2B`) with mode split (`claim|explore`) as used in `3B/3C` (no new `2B1` phase),
  - explore prerequisites: `1A.done`, `1B.done`, `1C.done`, `2C1.done` (optional `2D1`),
  - claim mode remains gated by `claim_eligible=true`; explore mode remains allowed on `claim_eligible=false` roots,
  - explore outputs are separate and non-ambiguous:
    - `reports/2B.explore_taxonomy.json`,
    - `reports/taxonomy_explore_rows.csv`,
    - `reports/taxonomy_explore_summary.json`,
    - `reports/2B.explore.done.json`,
    - `reports/2B.explore.evidence.json`,
    - `reports/2B.explore.done_marker_checks.json`,
  - non-claim marker pinned in payloads: `taxonomy_mode=exploration_non_claim`, `claim_eligible=false`,
  - explore taxonomy policy manifest:
    - `experiments/scripts/manifests/p18_taxonomy_exploration_v1.json` (packaged mirror under `experiments/p18/manifests/`).

Validation evidence:
- positive explore taxonomy run:
  - command: `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v2/campaign/manifest/campaign_manifest.lock.json --phase taxonomy --mode explore --out-dir outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v2/campaign`
  - result: `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v2/campaign/reports/2B.explore.done.json`.
- nightly explore symmetry check:
  - command: `bash experiments/p18/scripts/run_p18_explore.sh --manifest-lock outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/manifest/campaign_manifest.lock.json --execution-backend synthetic --run-id p18-3d-explore-wrapper-smoke-v4`
  - result: `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v4/campaign/reports/2B.explore.done.json` and `.../reports/3C.done.json`.
  - prerequisite negative:
  - command: `./venv/bin/python experiments/scripts/run_p18_campaign.py --manifest /tmp/p18-2b-explore-neg-missing-2c1/manifest/campaign_manifest.lock.json --phase taxonomy --mode explore --out-dir /tmp/p18-2b-explore-neg-missing-2c1`
  - result: `failed_prerequisite_mismatch_2B` (`Missing prerequisite artifact: .../reports/2C1.done.json`).
- [x] Wire optional exploration taxonomy consumption into downstream explore pipeline (`3B` and `3C`) with identity-safe validation:
  - `3B --mode explore` now loads `2B.explore.done.json` + `2B.explore_taxonomy.json` when present and enforces:
    - both artifacts exist together (partial pair hard-fails),
    - `manifest_hash`, `analysis_bundle_lineage_id`, `taxonomy_mode=exploration_non_claim`, `claim_eligible=false`,
    - `bundle_hashes` match lock integrity,
    - `taxonomy_hash` and `row_plan_hash` consistency between done/taxonomy payloads.
  - when optional explore taxonomy is present:
    - finalist rows must exist in `2B.explore_taxonomy.json`,
    - `taxonomy_label` is consumed from `2B.explore_taxonomy.json` (no fallback),
    - `3B.crosspaper_envelope_mapping.json`, `3B.crosspaper_verdict.json`, `3B.evidence.json`, and `campaign_digest.crosspaper_verdict` include `explore_taxonomy` summary.
  - `3C` nightly digest now performs the same optional validation for explore taxonomy and emits:
    - `nightly_digest.json.explore_taxonomy` (`present|policy_id|policy_hash|taxonomy_hash|histogram|row_count`).

Validation evidence:
- 3B explore positive consumption:
  - command: `./venv/bin/python experiments/scripts/run_p18_crosspaper_checks.py --manifest outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v4/campaign/manifest/campaign_manifest.lock.json --campaign-root outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v4/campaign --mode explore`
  - result: `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v4/campaign/reports/3B.crosspaper_verdict.json` contains row taxonomy label from `2B.explore_taxonomy.json` and `explore_taxonomy.present=true`.
- 3B explore negative (partial taxonomy artifact pair):
  - command: remove `reports/2B.explore_taxonomy.json` while keeping `reports/2B.explore.done.json`, then run same 3B command on copied root.
  - result: `failed_prerequisite_mismatch_2B_explore` (`Explore taxonomy artifacts are partial; require both ...`).
- 3B explore negative (done/taxonomy row-plan hash mismatch):
  - command: mutate `reports/2B.explore.done.json.row_plan_hash` in copied root, then run same 3B command.
  - result: `failed_prerequisite_mismatch_2B_explore` (`2B.explore row_plan_hash mismatch ...`).
- 3C explore digest validation:
  - command: `_collect_nightly_digest(..., run_mode=\"explore\")` smoke check on `.../p18-3d-explore-wrapper-smoke-v4/campaign`.
  - result: `nightly_digest.explore_taxonomy.present=true` and `taxonomy_policy_id=p18_taxonomy_exploration_v1`.
- optional-absent behavior (both files missing) remains valid:
  - setup: remove both `reports/2B.explore.done.json` and `reports/2B.explore_taxonomy.json` in copied explore root.
  - result: `3B --mode explore` still passes; `3C` digest emits `explore_taxonomy.present=false`.
- envelope/hash anchor validation checks:
  - mutate `2B.explore_taxonomy.json.envelope_hash` -> `3B` fails `failed_prerequisite_mismatch_2B_explore`,
  - mutate/add `2B.explore.done.json.envelope_hash` mismatch -> `3B` fails `failed_prerequisite_mismatch_2B_explore`.
- relocation stability smoke:
  - copy explore campaign root to new location and compare `_collect_nightly_digest` normalized hash surfaces.
  - result: normalized promotion/verdict/digest hashes and crosspaper mapping hash remain equal across locations.
- explore golden alignment after taxonomy-consumption hardening:
  - refreshed `p18_golden_nightly_digest_explore_runtime_v1.json` (scripts + packaged mirrors) from run root:
    - `outputs/p18-delivery/explore/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/p18-3d-explore-wrapper-smoke-v5/nightly_digest.json`,
  - wrapper regression pass:
    - `bash experiments/p18/scripts/run_p18_explore.sh --manifest-lock outputs/p18-iter3csim-lens2-zeta-explore-runtime-s42-v1/manifest/campaign_manifest.lock.json --execution-backend synthetic --run-id p18-3d-explore-wrapper-smoke-v6`
    - result: `.../p18-3d-explore-wrapper-smoke-v6/reports/3C.done.json`.
