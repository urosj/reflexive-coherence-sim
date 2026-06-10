# **Phenomenology of Basins Implementation Checklist (Paper-20A)**

Date: 2026-03-04

Companion to:
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18A-ParameterSweep-ImplementationChecklist.md`

Program scope:
- Deliver Paper-20 explore-only phenomenology on top of sealed `v19` and existing Paper-18/19 machinery.
- Build reproducible GIC analysis, perturb-and-return assays, and basin-card outputs.
- Preserve claim-lane integrity (no claim semantics, policy defaults, or calibration updates).

Policy:
- `20A` is authoritative execution checklist and trace contract for Paper-20.
- Native telemetry only; derived metrics are explore-only lenses.
- No proxy metrics may be introduced as claim gates.
- Post-hoc typology only: clusters are descriptive, not runtime decision policy.
- Development trace discipline is mandatory (same rigor as `18A`/`19A`):
  - every material decision/reversal captured with rationale and evidence paths,
  - every checked box must cite reproducible artifacts/tests.

---

## **Pre-Coding Guardrails (Must Complete First)**

- [x] Add `v20_explore_surface_guard_smoke`:
  - verifies no changes in claim-surface files/artifacts (policy/bundle/default ids and claim gate contracts unchanged).
- [x] Add `v20_native_telemetry_guard_smoke`:
  - fails if required Paper-20 feature keys are missing from source run outputs.
- [x] Add `v20_gic_terminology_guard_smoke`:
  - blocks "spatial basin" wording in outputs unless explicit spatial evidence fields are present.
- [x] Add output-root segregation guard:
  - all Paper-20 outputs must live under dedicated explore roots and must not write to claim digest roots.
- [x] Add `v20_noise_floor_guard_smoke`:
  - redistribution reporting must carry RB_off noise-band payload before any "above-noise" boolean is emitted.
- [x] Add `v20_data_contract_smoke`:
  - fails if required source artifacts are missing per run (`telemetry.jsonl`, run-summary record, score artifacts).
- [x] Add `v20_derivation_contract_smoke`:
  - validates pinned formulas for:
    - `rb_vs_grad_tail_delta_on_minus_off`,
    - `detg_tail200_log10_delta`,
    - window policy (`tail200`, `early200`),
    - quantile method (`nearest_rank`).
- [x] Add `v20_model_guard_smoke`:
  - blocks predictive interpretation outputs that do not include LOO metrics and `model_generalization_ok`.
- [x] Add `v20_history_integral_guard_smoke` (geometry-accumulation field guard):
  - fails if required `basin_geom_accum_*` history/depth fields are missing from basin-card payloads.

**Acceptance**
- New guard smoke suite passes.
- Claim-lane snapshots before/after show no semantic drift.

### Pre-Coding Guardrails Evidence Addendum (2026-03-04)

- Implemented guardrail helper module:
  - `experiments/scripts/v20_guardrails.py`
  - scope:
    - claim-surface snapshot + drift detection,
    - native telemetry key guard,
    - GIC terminology guard,
    - output-root segregation guard,
    - noise-floor payload guard,
    - source data-contract guard,
    - derivation-contract guard,
    - predictive LOO/model-generalization guard,
    - history/deformation field guard.

- Implemented smoke suite:
  - `tests/test_v20_pre_coding_guardrails_smoke.py`
  - tests:
    - `v20_explore_surface_guard_smoke`,
    - `v20_native_telemetry_guard_smoke`,
    - `v20_gic_terminology_guard_smoke`,
    - output-root segregation guard smoke,
    - `v20_noise_floor_guard_smoke`,
    - `v20_data_contract_smoke`,
    - `v20_derivation_contract_smoke`,
    - `v20_model_guard_smoke`,
    - `v20_history_integral_guard_smoke`,
    - switch-hysteresis placeholder contract guard (`switch_hysteresis_H` required when switch events are emitted),
    - guard-summary schema lock (`v20_pre_coding_guardrails_smoke_summary_v1`).

- Verification command and outcome:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py`
  - result: `14 passed`.

- Persistent evidence artifacts:
  - `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json`
  - `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`
  - summary schema: `v20_pre_coding_guardrails_smoke_summary_v2` with:
    - per-guard execution status list,
    - representative negative-test evidence list,
    - claim-surface canonical hash + key list + grouped coverage identifiers,
    - reproducibility stamp (`git_rev`, `python`, `platform`, `host`).

---

## **0) Repo/Artifact Hygiene**

- [x] Add Paper-20 and Paper-20A entries to repository-level paper index (`experiments/README.md`) and keep naming canonical.
- [x] Add explicit explore-only header block to generated Paper-20 outputs.
- [x] Define canonical output roots:
  - `outputs/v20-gic-*`
  - `outputs/v20-perturb-*`
  - `outputs/v20-basin-cards-*`
- [x] Define output manifest schema with version id and upstream source hashes.

**Acceptance**
- A single command can list all Paper-20 outputs without touching claim roots.

### Section-0 Repo/Artifact Hygiene Evidence Addendum (2026-03-04)

- Canonical index entries verified and retained in:
  - `experiments/README.md`
  - Paper-20 index references include:
    - `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
    - `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
    - `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

- Implemented Section-0 output hygiene utility:
  - `experiments/scripts/v20_output_hygiene.py`
  - provides:
    - canonical output-root inventory (`list` command),
    - output manifest generation (`write-manifest` command),
    - explicit explore-only output header block (`v20_explore_output_header_v1`).

- Output manifest schema defined and emitted:
  - `schema_id=v20_output_manifest_v1`
  - required payload includes:
    - `manifest_version_id`,
    - `explore_only_header`,
    - `output_root` + `output_root_family`,
    - `upstream_source_hashes`,
    - `artifact_hashes`,
    - `manifest_hash_sha256`.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
    - result: `20 passed`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py list --repo-root . --out-json outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json`
    - result: inventory emitted; lists only canonical `outputs/v20-*` roots.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-precoding-guardrails-2026-03-04 --source ... --artifact ... --out outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact hashes, overlap hash-equality enforcement, and artifact-root confinement (`outputs/v20-*` only).

- Persistent evidence artifacts:
  - `outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json`
  - `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json`
  - `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json` (now carries explicit `explore_only_header` block)

---

## **1) Telemetry Inventory + Feature Vector Contract**

- [x] Enumerate available `v19` keys for `early200` and `tail200` windows from existing run summaries/telemetry.
- [x] Enforce required source-surface contract:
  - `telemetry.jsonl` (stage stream),
  - run-summary stage record,
  - score artifacts (`persistence_score.json` and/or `organism_scores.json`).
- [x] Define feature vector `gic_feature_vec_v0` satisfying required composition:
  - A: RB injection witness,
  - B: RB alignment axis,
  - C: geometry proxy,
  - D: activity proxy,
  - E: volatility proxy.
- [x] Require RB witness pair in feature/provenance contract:
  - `rb_term_metric_update_norm_early200_*`,
  - `rb_term_metric_update_norm_tail200_*`.
- [x] Define and compute history/depth proxy:
  - `basin_geom_accum_tail200` + `basin_geom_accum_tail200_norm` (per run; geometry deformation/churn sidecar),
  - `rb_injection_accum_tail200_norm` (auxiliary diagnostic; not history axis),
  - GIC-level history aggregation stats.
- [x] Emit history/depth policy ids (window + integration rules):
  - `basin_geom_accum_policy_id`,
  - `rb_injection_accum_policy_id`.
- [x] Add history metric validity contract:
  - verify history axis is non-degenerate in RB_off (`history_axis_exists_in_rb_off=true`),
  - if degenerate, apply pinned fallback policy and record fallback usage + `degenerate_reason`.
- [x] Add adaptive timestep collapse sidecar contract (diagnostic-only):
  - source precedence pinned (`hook_stream post_core_pre_closure.dt` authoritative; `telemetry.jsonl` fallback only),
  - emit per-step dt-collapse candidate classes (`none|stiffness_only|spark_adjacent|strong`) with explicit non-promoting semantics.
- [x] Lock interpretation semantics:
  - history axis measures cumulative geometric deformation/churn, not static detg magnitude.
- [x] Lock normalization semantics:
  - primary normalization is per-step (`sum / max(1, tail_pair_count)`),
  - per-landscape max normalization is not used as primary history axis normalization.
- [x] Document each feature with:
  - source key path,
  - transformation rule,
  - window policy,
  - interpretation role.
- [x] Pin exact derivation formulas and methods in manifest:
  - pairing key for on/off deltas,
  - `detg_tail200_log10` derivation from `post_g_postblend.detg_mean`,
  - `nearest_rank` quantile method.
- [x] Implement robust scaler/standardizer and persist scaler metadata.
- [x] Emit feature provenance artifact:
  - `gic_feature_manifest.json`.

**Acceptance**
- Feature extraction is deterministic and reproducible from source artifacts only.

### Section-1 Completion Evidence Addendum (2026-03-04)

- Implemented Section-1 entrypoint scaffolding script:
  - `experiments/scripts/v20_section1_contracts.py`
  - emitted artifacts:
    - `telemetry_key_inventory_v1.json`,
    - `gic_feature_vector_contract_v1.json`,
    - `feature_vector_build_smoke_v1.json`,
    - `gic_feature_manifest.json`.

- Policy/version ids pinned in emitted artifacts:
  - `window_policy_id=v20_window_policy_tail200_early200_v1`,
  - `missing_key_policy_id=v20_missing_key_fail_required_optional_null_v1`,
  - `scaling_policy_id=v20_robust_scaler_median_iqr_v1`,
  - `contract_version_id=v20_gic_feature_vector_contract_v1`,
  - `feature_vector_version_id=gic_feature_vec_v0`,
  - `basin_geom_accum_policy_id=v20_geom_accum_detg_log10_absdiffsum_tail200_v1`,
  - `rb_injection_accum_policy_id=v20_rb_injection_sum_tail200_v1`,
  - fallback policy:
    - `v20_geom_accum_detg_log10_median_delta_early_tail_v1` (used only when RB_off geometry-accum axis is degenerate),
  - detg floor policy:
    - `v20_detg_floor_1e-30_v1`,
  - `gic_history_aggregation_policy_id=v20_provisional_gic_history_aggregation_landscape_bucket_v1`.
  - canonical clustering column order pinned:
    - `feature_vector_columns=[A_rb_injection_witness,B_rb_alignment_axis,C_geometry_proxy,D_activity_proxy,E_volatility_proxy]`.

- Verification commands and outcomes:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py inventory --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
    - result: inventory emitted (`n_run_rows=60`, `required_key_missing_by_run=0`).
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-contract --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
    - result: contract emitted with A/B/C/D/E feature class definitions and pinned formula strings.
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-smoke --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --max-pairs 3 --out outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
    - result: deterministic smoke emitted (`selected_pair_count=3`, `deterministic=true`).
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
    - result: manifest emitted with pinned derivation contract, canonical `feature_vector_columns`, robust scaler metadata (`scaler_fit_hash_sha256`), geometry-accum sidecar lens payloads (`tail200` + normalized companion), RB-injection auxiliary sidecar, and history metric validity/fallback contract.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section1-contract-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
    - result: `schema_id=v20_output_manifest_v1`, overlap source/artifact hashes match.
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py`
    - result: `24 passed`.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
  - `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
  - `outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
  - `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
  - `outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`

- Section-1 status note:
  - Section-1 checklist items are complete.
  - GIC-level history aggregates are explicitly emitted under provisional landscape groups and marked to be replaced by Section-2 assignment-backed aggregates.
  - contract pin:
    - history/depth remains sidecar lens (`history_depth` + `sidecar_lenses`) for Section-1 and is not included in v0 clustering vector scaling columns.
    - history axis uses geometry accumulation (exists in RB_on + RB_off); RB injection accumulation is auxiliary-only.

### Section-1 Detg History Lens Migration Addendum (2026-03-04)

- Migrated history sidecar implementation to detg-based geometry accumulation contract:
  - primary:
    - `tail_samples = last min(200, N_valid)` values after filter+transform,
    - `tail_pair_count = max(0, len(tail_samples)-1)`,
    - `basin_geom_accum_tail200 = sum_{i=0..tail_pair_count-1} abs(tail_samples[i+1]-tail_samples[i])`,
    - `basin_geom_accum_tail200_norm = basin_geom_accum_tail200 / max(1, tail_pair_count)`.
  - auxiliary:
    - `rb_injection_tail_sample_count = min(200, total_post_K_raw_steps)`,
    - `rb_injection_accum_tail200_norm = sum_t(rb_term_metric_update_norm) / max(1, tail_sample_count)`.
  - fallback:
    - `v20_geom_accum_detg_log10_median_delta_early_tail_v1` (`abs(median(tail) - median(early))`),
    - fallback normalized companion is explicitly non-rate (`fallback_norm = fallback_aggregate`),
    - activated only under history-axis degeneracy.

- Added explicit validity telemetry and policy pinning in `gic_feature_manifest.json`:
  - `detg_floor_policy_id=v20_detg_floor_1e-30_v1`,
  - per-row counts:
    - `detg_valid_tail_sample_count_*`,
    - `detg_valid_early_sample_count_*`,
    - `detg_nonfinite_count_tail_*`,
    - `detg_floor_hit_count_tail_*`,
    - `geom_accum_pair_count_tail200_*`,
    - `rb_injection_sample_count_tail200_*`,
    - `history_metric_degenerate_local` + `history_metric_degenerate_reason_local`,
  - manifest-level validity:
    - `rb_off_q20/q80`,
    - `rb_off_quantile_collapsed`,
    - `rb_off_near_zero_fraction`,
    - `history_metric_degenerate`,
    - `degenerate_reason`,
    - `effective_basin_geom_accum_policy_id`.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py`
    - result: `29 passed`.
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
    - result: deterministic manifest emitted (`rows_hash_run1 == rows_hash_run2 == sha256:20d16b4bb4d29afad41e0b6ec1b37d91ff3c11f3381700ea6330280aeab592bf`).
  - `./venv/bin/python experiments/scripts/v20_section2_clustering.py --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out-dir outputs/v20-gic-section2-clustering-2026-03-04 --k-min 2 --k-max 3 --n-resamples 5 --resample-frac 0.8 --min-cluster-support 3`
    - result: deterministic Section-2 hashes unchanged across rerun:
      - `assignments_hash_sha256=sha256:d72ea2b9df1115f43d1f74eee09ba4ed31e96c24a6392e73ec513af2359c5379`,
      - `centroids_hash_sha256=sha256:761552c0549bbcde0dcc590fcf1c8996ba60a1743de317e0be354628705a6b99`,
      - `stability_hash_sha256=sha256:94b653d371776042b6fdd2b61d98cf87115537d2667debcd2105cc6016c91e1d`.

---

## **2) GIC Clustering per Landscape**

- [x] Implement per-landscape clustering workflow:
  - group rows by landscape,
  - build tail feature vectors,
  - run configured clustering algorithm,
  - persist assignments.
- [x] Implement cluster stability diagnostics:
  - seed-subset resampling,
  - coarse parameter sensitivity sweep.
- [x] Implement quantile-degenerate fallback policy:
  - detect `q20 == q80` (or equivalent threshold collapse),
  - emit `quantile_degenerate=true`,
  - apply documented fallback bucketing,
  - block sign-threshold interpretation in degenerate cases.
- [x] Emit required artifacts:
  - `gic_assignments.json`,
  - `gic_centroids.json` (or prototypes),
  - `gic_stability_summary.json`,
  - `gic_summary.md`.
- [x] Apply post-hoc typology tags:
  - geometry-stable/drifting,
  - high/low activity,
  - RB-dominant/weak,
  - competitive/multi-attractor.

**Acceptance**
- Cluster assignments are deterministic for fixed inputs/config.
- Stability diagnostics are present and interpretable.

### Section-2 Completion Evidence Addendum (2026-03-04)

- Implemented Section-2 clustering script:
  - `experiments/scripts/v20_section2_clustering.py`
  - deterministic per-landscape clustering over ordered `feature_vector_columns` from Section-1 manifest.

- Section-2 artifacts emitted under dedicated explore root:
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json`
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md`
  - `outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`

- Verification commands and outcomes:
  - `./venv/bin/python experiments/scripts/v20_section2_clustering.py --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out-dir outputs/v20-gic-section2-clustering-2026-03-04 --k-min 2 --k-max 3 --n-resamples 5 --resample-frac 0.8 --min-cluster-support 3`
    - result: Section-2 artifacts emitted (`cell-1-nx512: k=2`, `cell-4-nx512: k=2`).
  - rerun same command (determinism check):
    - result: stable hashes unchanged:
      - `assignments_hash_sha256=sha256:06ecf4d4e412156b92ad02655759b2e0cc04590e0152fb57578679420612edb3`
      - `centroids_hash_sha256=sha256:8cbcfbdbd3d0b9b5496da0e1b8112979429f3073a41dacca1bf423f13083f595`
      - `stability_hash_sha256=sha256:abbc673fba96550cfa62f2f67aa9d59566684e8fd8c41de6f9b15efe7ef9ac2b`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2-clustering-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --out outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`
    - result: overlap source/artifact hash parity passes.
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py`
    - result: `28 passed`.

- Guardrail and threshold discipline notes:
  - quantile-degenerate handling is active per-landscape; where degenerate, fallback buckets are emitted and sign-threshold interpretation is blocked.
  - no threshold-bearing verdict policy is promoted in Section-2; Section-2 remains fully explore-only.
  - typology tagger policy is pinned:
    - `typology_tag_policy_id=v20_typology_tag_rules_landscape_median_thresholds_v1`.

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks wired into `gic_stability_summary.json`:
    - pairing integrity check,
    - derivation determinism check,
    - quantile-degenerate hard check (enforces sign-threshold blocking when degenerate).
  - Section-12 watchlist checks wired into `gic_stability_summary.json`:
    - feature-contract drift,
    - window-policy drift,
    - pairing leakage,
    - cluster instability,
    - over-clustering,
    - low-support clusters (`cluster_size < min_cluster_support`) via `cluster_support_policy_id=v20_cluster_support_watch_min_size_v1`,
    - quantile-degenerate watch status.

---

## **2B) Threshold Calibration and Freeze Protocol**

- [x] Enforce pre-calibration safe defaults:
  - until 2B calibration is completed and frozen, set threshold-bearing verdicts to non-promoting defaults:
    - `directionality_confirmed=insufficient` (or explicit policy-equivalent non-confirmed state),
    - `model_generalization_ok=false|insufficient`,
    - `boundary_sensitive=insufficient` unless thresholded policy is available.
  - narrative/report guard must treat these as non-confirmed.
- [x] Pin early calibration tranche selection policy (versioned):
  - fixed landscape subset list,
  - fixed seed subset list,
  - fixed horizon/window policy,
  - fixed envelope/discretization constraints,
  - CUDA-only execution requirement for tranche runs.
- [x] Emit tranche-selection provenance artifact:
  - `threshold_calibration_tranche_policy_id`,
  - resolved run set and hashes.
- [x] Run early exploratory calibration tranche for threshold-bearing diagnostics:
  - `directionality_threshold_policy_id` criteria,
  - `model_generalization_ok` thresholds,
  - `boundary_sensitive` threshold (divergence sensitivity assay).
  - when perturb/predictive assets are missing in this tranche, freeze non-promoting defaults under versioned family policy ids and record `calibration_status=insufficient` + reason.
- [x] Emit calibration evidence artifact:
  - threshold sweep inputs,
  - selected threshold values,
  - rationale and stability observations.
- [x] Freeze thresholds under versioned policy ids after early tranche stabilizes.
- [x] Enforce post-freeze mutation rule:
  - any threshold change requires policy-id bump + explicit trace entry in `20D`.

**Acceptance**
- Thresholds are empirically calibrated in early runs and then frozen with versioned policy ids.
- Post-freeze outputs show stable policy ids; any changes are versioned and traceable.

### Section-2B Threshold Calibration/Freeze Evidence Addendum (2026-03-04)

- Implemented Section-2B calibration/freeze script:
  - `experiments/scripts/v20_section2b_thresholds.py`
  - command:
    - `calibrate-freeze`.
  - artifacts:
    - `threshold_calibration_tranche_v1.json`,
    - `v20_threshold_calibration_report_v1.json`,
    - `v20_threshold_policy_bundle_v1.json`.

- Frozen threshold policy bundle:
  - `threshold_policy_id=v20_thresholds_v20b_v1`,
  - `threshold_values_hash_sha256=sha256:83a7280ee82c0606f1a6030014294b2251cbbb9233f04fd0e8cfb4794ca7d3e5`,
  - `threshold_calibration_tranche_policy_id=v20_threshold_calibration_tranche_s49a_s49b_v1`.

- Families calibrated/frozen from current tranche:
  - `history_stratification_validity`:
    - `n_min_stratification=10`,
    - `min_per_bin=2`,
    - `min_per_bin_enforcement_scope=per (condition x activity_bucket x history_quantile) cell after activity bucketing`,
    - `history_metric_validity_eps=1e-12`,
    - `history_metric_domain=basin_geom_accum_tail200_norm (per-step normalized abs(log10-detg) deformation accumulation)`,
    - quantile-collapse + near-zero-majority guard rule frozen.
  - `activity_bucket_policy`:
    - quantile method `nearest_rank`,
    - `q_low=1/3`, `q_high=2/3`,
    - `activity_metric_domain=D_activity_proxy`,
    - degenerate fallback policy frozen.
  - `low_support_cluster_handling`:
    - `min_cluster_support=3`.

- Families frozen as non-promoting defaults due missing calibration assets:
  - `directionality_materiality` (`calibration_status=insufficient`),
  - `tension_buildup_detection` (`calibration_status=insufficient`),
  - `model_generalization_thresholds` (`calibration_status=insufficient`).

- Post-freeze mutation guard implementation:
  - `experiments/scripts/v20_guardrails.py`:
    - `assert_threshold_policy_present`,
    - `assert_threshold_bundle_mutation_requires_bump`,
    - `threshold_values_hash`,
    - `assert_threshold_family_fail_closed_verdict`.
  - tests:
    - `tests/test_v20_section2b_thresholds.py` (mutation-without-bump numeric + semantic negative cases, fail-closed verdict guard).

- Verification commands and outcomes:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py calibrate-freeze --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04 --threshold-policy-id v20_thresholds_v20b_v1 --tranche-policy-id v20_threshold_calibration_tranche_s49a_s49b_v1`
    - result: bundle + report + tranche artifacts emitted.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json`
    - result: overlap source/artifact hash parity passes.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
    - result: `32 passed`.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json`

### Section-2B Boundary-Sensitivity Bump Addendum (2026-03-04, S41)

- Implemented boundary-only policy bump in existing Section-2B script:
  - `experiments/scripts/v20_section2b_thresholds.py`
  - command:
    - `bump-boundary-sensitivity`.
  - emitted artifacts:
    - `v20_boundary_sensitivity_calibration_tranche_v1.json`,
    - `v20_boundary_sensitivity_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`.
- Bump policy result:
  - previous policy: `v20_thresholds_v20b_v1`,
  - bumped policy: `v20_thresholds_v20b_v2`,
  - `boundary_sensitivity.calibration_status=calibrated`,
  - directionality/tension/model families remain unchanged and non-promoting where still `insufficient`.
- Calibration tranche source:
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json`,
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json`.
- Selected frozen thresholds (from S40 tranche):
  - `rb_off_return_distance_threshold` (p90 on RB_off `return_distance_l1`),
  - `rb_contrast_abs_threshold` (p75 on epsilon-level `|RB_on - RB_off|` contrast),
  - `min_samples_per_lane_per_epsilon=4`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py`
    - result: pass (includes bump path + bump-required negative test).
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-boundary-sensitivity --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r2 --threshold-policy-id v20_thresholds_v20b_v2 --tranche-policy-id v20_threshold_calibration_tranche_s40_boundary_v1`
    - result: policy bump artifacts emitted with bumped id and values hash.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_tranche_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_report_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-2B Directionality-Materiality Bump Addendum (2026-03-04, S45)

- Implemented directionality-only policy bump in existing Section-2B script:
  - `experiments/scripts/v20_section2b_thresholds.py`
  - command:
    - `bump-directionality-materiality`.
  - emitted artifacts:
    - `v20_directionality_materiality_calibration_tranche_v1.json`,
    - `v20_directionality_materiality_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`.
- Bump policy result:
  - previous policy: `v20_thresholds_v20b_v2`,
  - bumped policy: `v20_thresholds_v20b_v3`,
  - `directionality_materiality.calibration_status=calibrated`,
  - boundary family remains calibrated,
  - tension/model families remain unchanged and non-promoting where still `insufficient`.
- Calibration tranche source:
  - `outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_results_v1.json`,
  - `outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_return_metrics_v1.json`.
- Selected frozen thresholds:
  - `effect_size_threshold_abs` on `abs(delta_delta_on_minus_off)` from dual-delta contrasts,
  - `min_samples_per_lane_per_epsilon_per_delta=4`.
- Proxy integrity payload was enforced in calibration evidence:
  - proxy vector norm quantiles,
  - proxy vector hash set,
  - proxy alignment basis values.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py`
    - result: pass (includes directionality bump path + bump-required negative test).
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-directionality-materiality --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --perturb-results outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_results_v1.json --perturb-return-metrics outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r3 --threshold-policy-id v20_thresholds_v20b_v3 --tranche-policy-id v20_threshold_calibration_tranche_s44_directionality_v1`
    - result: policy bump artifacts emitted with bumped id and values hash.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r3 ... --out outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_tranche_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_report_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_output_manifest.json`

### Section-2B Noise-Floor Classification Bump Addendum (2026-03-04, S46)

- Implemented noise-floor-only policy bump in existing Section-2B script:
  - `experiments/scripts/v20_section2b_thresholds.py`
  - command:
    - `bump-noise-floor-classification`.
  - emitted artifacts:
    - `v20_noise_floor_classification_calibration_tranche_v1.json`,
    - `v20_noise_floor_classification_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`.
- Bump policy result:
  - previous policy: `v20_thresholds_v20b_v3`,
  - bumped policy: `v20_thresholds_v20b_v4`,
  - `noise_floor_classification.calibration_status=calibrated`,
  - `directionality_materiality` and `boundary_sensitivity` remain calibrated from prior bumps,
  - tension/model families remain non-promoting where still `insufficient`.
- Calibration source:
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json`.
- Frozen calibrated payload includes:
  - canonical family key `noise_floor_classification`,
  - selected budget proxy:
    - `post_core_pre_closure.C_mass`,
  - global RB_off band:
    - `[-0.20196533203125, +0.20196533203125]`,
  - per-landscape RB_off bands:
    - `cell-1-nx512: ±0.1641845703125`,
    - `cell-4-nx512: ±0.2052001953125`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py`
    - result: pass (includes noise-floor bump path + bump-required negative test).
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-noise-floor-classification --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --budget-proxy-discovery outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r4 --threshold-policy-id v20_thresholds_v20b_v4 --tranche-policy-id v20_threshold_calibration_tranche_s46_noise_floor_v1`
    - result: policy bump artifacts emitted with bumped id and values hash.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r4 ... --out outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_noise_floor_classification_calibration_tranche_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_noise_floor_classification_calibration_report_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_output_manifest.json`

### Section-2B Stability-Gain Policy Bump Addendum (2026-03-05, S49)

- Implemented stability-gain-only policy bump in existing Section-2B script:
  - `experiments/scripts/v20_section2b_thresholds.py`
  - command:
    - `bump-stability-gain`.
  - emitted artifacts:
    - `v20_stability_gain_calibration_tranche_v1.json`,
    - `v20_stability_gain_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`.
- Bump policy result:
  - previous policy: `v20_thresholds_v20b_v4`,
  - bumped policy: `v20_thresholds_v20b_v5`,
  - `stability_gain_policy.calibration_status=calibrated`,
  - prior calibrated families (`boundary_sensitivity`, `directionality_materiality`, `noise_floor_classification`) remain calibrated,
  - tension/model families remain non-promoting where still `insufficient`.
- Frozen stability-gain contract (v1):
  - `stability_gain_policy_id = v20_stability_gain_policy_v1`,
  - primary metric: `return_distance_l1`,
  - sign convention: `RB_gain = mean_rb_off - mean_rb_on` (`positive=improvement`),
  - required delta set: `delta_random`, `delta_proxy_aligned`,
  - sample guards: `min_samples_per_lane_per_cell=4`, `min_cells_required=1`,
  - aggregation:
    - per-epsilon over deltas: arithmetic mean,
    - over epsilon: median.
- Calibration source:
  - `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/directionality_tables_v1.json`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py`
    - result: pass (includes stability-gain bump path + bump-required negative test).
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-stability-gain --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --directionality-tables outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/directionality_tables_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-05-r5 --threshold-policy-id v20_thresholds_v20b_v5 --tranche-policy-id v20_threshold_calibration_tranche_s49_stability_gain_v1`
    - result: policy bump artifacts emitted with bumped id and values hash.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-05-r5 ... --out outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_tranche_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json`
  - `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_output_manifest.json`

---

## **3) Guardrail Compliance Checks (A/B/C)**

### Guardrail A - Directionality confirmation

- [x] Perturb suite supports at least:
  - `delta_random`,
  - `delta_proxy_aligned` (proxy-aligned family; gradient-field aligned variant requires true gradient surfaces).
- [ ] `delta_orthogonal` added when technically feasible from stored state.
- [x] Basin cards emit:
  - `directionality_confirmed`,
  - `directionality_basis`.
- [x] Pin directionality materiality policy:
  - define `directionality_threshold_policy_id`,
  - define primary metric set (`ReturnProb|SparkRate|ReturnTime` subset),
  - define effect threshold and/or confidence rule (for example bootstrap CI criterion).
- [x] Emit directional effect-size payload:
  - `directionality_effect_size` with per-metric deltas by perturb family.
- [x] Narrative guard:
  - prevent "RB stabilizes geometry" conclusion unless `directionality_confirmed=true`.

### Section-3A Guardrail-A Compliance Skeleton Evidence Addendum (2026-03-04)

- Implemented Section-3A directionality compliance script:
  - `experiments/scripts/v20_section3a_guardrailA.py`
  - command:
    - `directionality-compliance`.
  - output schema:
    - `v20_guardrailA_directionality_compliance_v1`.

- Implemented hostile test suite:
  - `tests/test_v20_section3a_guardrailA.py`
  - coverage:
    - fail-closed rejection when `directionality_confirmed=true` is forced under uncalibrated family,
    - fail-closed rejection remains active even when fake perturb artifacts are supplied,
    - no-perturb-asset behavior emits required compliance artifact with `verdict=insufficient`,
    - required provenance/header fields present and pinned to `v20_thresholds_v20b_v1`.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py`
    - result: `4 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py`
    - result: `36 passed`.
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json`
    - result: compliance artifact emitted with:
      - `directionality_materiality.calibration_status=insufficient`,
      - `directionality_confirmed_default=insufficient`,
      - `attempted_delta_types=[]`,
      - `missing_assets` populated,
      - `verdict=insufficient`,
      - `n_evaluated=0`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3a-guardrailA-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --artifact outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with overlap source/artifact hash parity.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json`
  - `outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in compliance artifact:
    - `threshold_policy_present_hard_check_pass`,
    - `threshold_policy_expected_id_hard_check_pass`,
    - `directionality_fail_closed_hard_check_pass`,
    - `explore_boundary_hard_check_pass`.
  - Section-12 watchlist emitted in compliance artifact:
    - `directionality_false_positives`,
    - `missing_perturb_assets`,
    - `narrative_overreach`,
    - `calibration_status`.
  - Basin-card contract default payload now includes:
    - `directionality_calibration_status` for direct rendering without threshold-bundle reload.

### Section-3A Policy Rebind Addendum (2026-03-04, S43)

- Re-emitted Section-3A compliance artifact under bumped threshold bundle:
  - input bundle: `v20_thresholds_v20b_v2`,
  - output root: `outputs/v20-gic-section3a-guardrailA-2026-03-04-r2`.
- Rationale:
  - remove avoidable `guardrail_a_threshold_policy_mismatch` warning in downstream Section-7B artifacts after 2B policy bump.
- Verification:
  - `directionality_compliance.threshold_policy_id=v20_thresholds_v20b_v2`,
  - downstream Section-7B directionality watchlist now reports `guardrail_a_threshold_policy_mismatch=ok`.
- Evidence paths:
  - `outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json`
  - `outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-3A Policy Rebind Addendum (2026-03-04, S45)

- Re-emitted Section-3A compliance artifact under bumped threshold bundle:
  - input bundle: `v20_thresholds_v20b_v3`,
  - output root: `outputs/v20-gic-section3a-guardrailA-2026-03-04-r3`.
- Result:
  - `directionality_materiality.calibration_status=calibrated`,
  - `verdict=pending_calibrated_evaluation`,
  - policy continuity preserved for downstream Section-7B rerun.
- Evidence paths:
  - `outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json`
  - `outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_output_manifest.json`

### Guardrail B - Basin type discipline

- [x] Outputs label clusters as `GIC` by default.
- [x] Enforce explicit fields:
  - `basin_type=geometric_identity_cluster`,
  - `spatial_basin_evidence`.
- [x] Block spatial-basin phrasing without explicit spatial evidence payload.

### Section-3B Guardrail-B Terminology Compliance Evidence Addendum (2026-03-04)

- Implemented Section-3B terminology compliance script:
  - `experiments/scripts/v20_section3b_guardrailB.py`
  - command:
    - `terminology-compliance`.
  - output schema:
    - `v20_guardrailB_terminology_compliance_v1`.

- Implemented hostile test suite:
  - `tests/test_v20_section3b_guardrailB.py`
  - coverage:
    - default per-GIC terminology contract emission,
    - hard failure when `"spatial basin"` label is injected with `spatial_basin_evidence=none`,
    - hard failure for any non-default `basin_type` without evidence (even if no spatial phrase),
    - pass path when `"spatial basin"` label is paired with explicit spatial evidence payload.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3b_guardrailB.py`
    - result: `4 passed`.
  - `./venv/bin/python experiments/scripts/v20_section3b_guardrailB.py terminology-compliance --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
    - result: compliance artifact emitted with:
      - `defaults.basin_type=geometric_identity_cluster`,
      - `spatial_evidence_allowed_values=[none,partial,strong]` (pinned),
      - `spatial_evidence_payload_schema_id=v20_spatial_evidence_payload_v1`,
      - per-GIC default records + reasons,
      - full default coverage check over current GIC targets (`per_gic_default_coverage_hard_check_pass=true`),
      - `n_evaluated=0` and `missing_assets=no_label_records_supplied` (no label report supplied in this packet).
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3b-guardrailB-2026-03-04 --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --artifact outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with overlap source/artifact hash parity.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
  - `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in compliance artifact:
    - `default_basin_type_hard_check_pass`,
    - `spatial_label_evidence_gate_hard_check_pass`,
    - `explore_boundary_hard_check_pass`.
  - Section-12 watchlist emitted in compliance artifact:
    - `spatial_label_attempt_count`,
    - `spatial_claim_attempts_without_evidence`,
    - `terminology_drift`.

### Guardrail C - Conservation/noise-floor discipline

- [x] Compute RB_off drift/noise bands for selected budget proxy.
  - satisfied by Section-4B calibrated outputs:
    - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json`
    - (`budget_proxy_name=post_core_pre_closure.C_mass`, `noise_floor_calibration_status=calibrated`, `rb_off_noise_band` present).
- [x] Add required fields in all redistribution outputs:
  - `budget_proxy_name`,
  - `rb_off_noise_band`,
  - `redistribution_above_noise`.
- [x] Add leakage classification rule/output:
  - `leakage_classification = drift|structural_leakage|insufficient`.
- [x] Emit structural co-occurrence evidence fields for leakage classification:
  - `spark_cooccurs`,
  - `geometry_destabilization_cooccurs`,
  - `frozen_regime_cooccurs`.
- [x] Suppress/mark redistribution conclusions when below noise band.
- [x] Enforce compute integrity on comparison sets:
  - emit per-run `sim_device`,
  - reject mixed device-class aggregation unless explicitly requested as non-default exploratory mode.

### Section-3C Guardrail-C Compliance Skeleton Evidence Addendum (2026-03-04)

- Implemented Section-3C compliance script:
  - `experiments/scripts/v20_section3c_guardrailC.py`
  - command:
    - `noisefloor-compliance`.
  - output schema:
    - `v20_guardrailC_noisefloor_leakage_compliance_v1`.

- Implemented hostile test suite:
  - `tests/test_v20_section3c_guardrailC.py`
  - coverage:
    - required-field/default-noise-floor contract emission,
    - hostile leakage case (`structural_leakage` without structural markers) is downgraded to `drift`,
    - mixed-device redistribution payload rejection by default (class-level),
    - structural leakage remains allowed only when above-noise and structural markers are present.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3c_guardrailC.py`
    - result: `4 passed`.
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
    - result: compliance artifact emitted with:
      - `threshold_policy_id=v20_thresholds_v20b_v1`,
      - required noise-floor/leakage fields pinned,
      - structural marker list pinned (`spark_cooccurs`, `geometry_destabilization_cooccurs`, `frozen_regime_cooccurs`),
      - deterministic device-class policy pinned (`device_class_policy_id=v20_device_class_from_sim_device_v1`),
      - per-GIC defaults carrying `redistribution_above_noise=insufficient` and `leakage_classification=insufficient`,
      - explicit forced-insufficient gate active when noise-floor payload is missing (`force_insufficient_due_missing_noise_floor_assets=true`),
      - `n_evaluated=0` with explicit missing-noise-floor asset marker.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3c-guardrailC-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --artifact outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with overlap source/artifact hash parity.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
  - `outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in compliance artifact:
    - `threshold_policy_present_hard_check_pass`,
    - `threshold_policy_expected_id_hard_check_pass`,
    - `noise_floor_fields_present_hard_check_pass`,
    - `structural_leakage_gate_hard_check_pass`,
    - `mixed_device_rejection_hard_check_pass`,
    - `explore_boundary_hard_check_pass`.
  - Section-12 watchlist emitted in compliance artifact:
    - `missing_noise_floor_assets`,
    - `leakage_downgrades`,
    - `mixed_device_classes`,
    - `narrative_overreach`.

- Additional hardening guard helpers/tests (cross-section safety):
  - `experiments/scripts/v20_guardrails.py`:
    - `verdict_is_promoting(...)` to avoid bool coercion of `"insufficient"` and enforce optional calibration gate.
    - `assert_basin_card_guardrail_fields(...)` to assert required 3A/3B/3C fields are present even under insufficient defaults.
  - `tests/test_v20_section2b_thresholds.py`:
    - coverage added for promotion parsing + required basin-card guardrail field contract.

**Acceptance**
- Every basin card includes all guardrail fields.
- Guardrail violations are surfaced as explicit report errors.

---

## **4) Noise-Floor and Redistribution Baseline**

Execution tracks:
- Track A (skeleton/fail-closed): deterministic artifact surfaces, explicit `insufficient` defaults, no promoted leakage claims.
- Track B (calibrated/enabled): telemetry-backed RB_off noise bands + evaluated redistribution outcomes under frozen threshold policy.

Track-B activation gates (all required):
- Required artifacts:
  - `budget_proxy_discovery_status_v1.json` with selected proxy,
  - `budget_noise_floor_v1.json` (calibrated RB_off band artifact),
  - `redistribution_ledger_v1.json` (evaluated records, not skeleton-only defaults).
- Required threshold status:
  - threshold bundle family `noise_floor_classification` present and `calibration_status=calibrated` (introduced via 2B policy-id bump if absent in current bundle).
- If any gate is missing:
  - remain in Track A and keep `redistribution_above_noise=insufficient`, `leakage_classification=insufficient`.

### **4A) Skeleton/Fail-Closed (Now)**

- [x] Identify RB_off subsets per landscape.
- [x] Emit budget proxy discovery/status artifact:
  - candidate key inventory from current telemetry/summaries,
  - selected proxy status (`selected|insufficient`),
  - `missing_assets` if no usable source is present.
- [x] Emit baseline noise-floor status artifact with fail-closed defaults:
  - `budget_proxy_name` (or `null`),
  - `noise_floor_calibration_status=insufficient`,
  - `rb_off_noise_band=null|insufficient`,
  - `threshold_policy_id`.
- [x] Emit redistribution ledger skeleton:
  - occupancy shift payload by `Landscape x GIC` when lane labels exist,
  - budget-shift fields emitted but marked `insufficient` when no baseline exists,
  - `redistribution_above_noise=insufficient`,
  - `leakage_classification=insufficient`.
- [x] Block any `structural_leakage` classification while noise floor is insufficient.

**Acceptance (4A)**
- Skeleton artifacts are emitted deterministically for all target landscapes/GICs with explicit `missing_assets` and non-promoting defaults.

### Section-4A Skeleton Evidence Addendum (2026-03-04)

- Implemented Section-4A script:
  - `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
  - command:
    - `build-skeleton`.
  - emitted artifacts:
    - `budget_proxy_discovery_status_v1.json`,
    - `budget_noise_floor_status_v1.json`,
    - `redistribution_ledger_v0.json`.

- Implemented hostile/contract tests:
  - `tests/test_v20_section4a_noisefloor_skeleton.py`
  - coverage:
    - selected budget proxy discovery (`post_core_pre_closure.C_mass`) with full RB_off coverage,
    - structural leakage forbidden while noise floor uncalibrated,
    - occupancy-shift status fail-closed when lane labels are missing from assignments.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py`
    - result: `3 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py`
    - result: `49 passed`.
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04`
    - result:
      - `selected_budget_proxy_status=selected`,
      - selected proxy:
        - `post_core_pre_closure.C_mass`,
      - `noise_floor_calibration_status=insufficient`,
      - redistribution skeleton emitted with fail-closed defaults and explicit missing assets.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --source outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/redistribution_ledger_v0.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_proxy_discovery_status_v1.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_noise_floor_status_v1.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/redistribution_ledger_v0.json --out outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with overlap source/artifact hash parity.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_proxy_discovery_status_v1.json`
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_noise_floor_status_v1.json`
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/redistribution_ledger_v0.json`
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in redistribution ledger:
    - `threshold_policy_present_hard_check_pass`,
    - `threshold_policy_expected_id_hard_check_pass`,
    - `no_structural_leakage_while_noise_floor_insufficient_hard_check_pass`,
    - `fail_closed_defaults_hard_check_pass`,
    - `explore_boundary_hard_check_pass`.
- Section-12 watchlist emitted in redistribution ledger:
  - `missing_noise_floor_assets`,
  - `missing_lane_labels`,
  - `narrative_overreach`.

### Section-4A/3C Hardening Addendum (2026-03-04, S28)

- 4A discovery hardening:
  - added `provisional_budget_proxy_diagnostics_rb_off` with descriptive stability stats:
    - `median_tail_drift_per_run`,
    - `p95_tail_volatility_per_run`,
    - per-landscape diagnostic breakdown,
    - explicit non-promoting interpretation note.

- 3C/4A threshold-family consistency hardening:
  - both artifacts now resolve noise-floor threshold family from pinned candidate keys and emit canonical missing-family token:
    - `missing_threshold_family:noise_floor_classification`.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py`
    - result: `7 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py`
    - result: `49 passed`.
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2`
    - result:
      - `selected_budget_proxy=post_core_pre_closure.C_mass`,
      - `provisional_budget_proxy_diagnostics_rb_off.status=ok`,
      - `noise_floor_calibration_status=insufficient`,
      - canonical missing-family token emitted.
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
    - result: deterministic missing-assets list includes canonical missing-family token.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json`
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json`
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json`
  - `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
  - `outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
  - `outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json`

### **4B) Calibrated/Enabled (Later, via 2B Bump)**

- [x] Compute RB_off baseline drift/volatility intervals for frozen budget proxy policy.
- [x] Persist calibrated noise-band artifact:
  - `budget_noise_floor.json` (or versioned equivalent),
  - provenance + threshold policy linkage.
- [x] Compute RB_on vs RB_off occupancy shifts by GIC.
- [x] Compute RB_on vs RB_off budget shifts by GIC.
- [x] Annotate each shift with above-noise boolean.
- [x] Emit `leakage_classification` per GIC and per-landscape aggregate.
- [x] Block "structural leakage" narrative unless classification remains `structural_leakage` after co-occurrence gate.

**Acceptance (4B)**
- Redistribution ledger is noise-qualified, policy-pinned, and reproducible.

### Section-4B Calibrated/Enabled Evidence Addendum (2026-03-04, S46)

- Implemented Section-4B enabled mode in existing script:
  - `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
  - command:
    - `build-enabled`.
  - emitted artifacts:
    - `budget_proxy_discovery_status_v1.json`,
    - `budget_noise_floor_v1.json`,
    - `redistribution_ledger_v1.json`.

- Track-B gate status:
  - `threshold_policy_id=v20_thresholds_v20b_v4`,
  - `noise_floor_classification.calibration_status=calibrated`,
  - `budget_noise_floor_v1.track_b_gate_open=true`,
  - `redistribution_ledger_v1.noise_floor_calibration_status=calibrated`.

- Enabled ledger results snapshot:
  - `record_count=4` (`Landscape x GIC`),
  - `budget_shift_status=computed`,
  - `redistribution_above_noise` counts:
    - `true=2`,
    - `false=2`,
    - `insufficient=0`,
  - `leakage_classification` counts:
    - `drift=4`,
    - `structural_leakage=0`,
    - `insufficient=0`.

- Explicit remaining insufficiency:
  - occupancy shift remains fail-closed (`occupancy_shift_status=insufficient`) because Section-2 assignments are lane-agnostic pair rows and do not carry lane labels.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section3c_guardrailC.py`
    - result: pass (enabled mode + guardrail-C compatibility).
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2`
    - result: calibrated noise-floor and enabled redistribution ledger emitted.
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-record outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
    - result: guardrail-C compliance evaluates records (`n_evaluated=4`) with calibrated noise-floor family present.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2 ... --out outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section3c-guardrailC-2026-03-04-r3 ... --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.

- Persistent evidence artifacts:
  - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json`
  - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json`
  - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json`
  - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/v20_output_manifest.json`
  - `outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
  - `outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks in enabled redistribution ledger:
    - `noise_floor_family_calibrated_hard_check_pass`,
    - `above_noise_value_domain_hard_check_pass`,
    - `leakage_rule_gate_hard_check_pass`,
    - `threshold_policy_expected_id_hard_check_pass`,
    - `explore_boundary_hard_check_pass`.
  - Section-12 watchlist in enabled redistribution ledger:
    - `missing_lane_labels=warn`,
    - `missing_budget_shift_pairs=ok`,
    - `single_proxy_source=warn`,
    - `narrative_overreach=ok`.
  - Section-11/12 checks in recalculated 3C compliance (`-r3`) are all `ok`.

### Section-4B Deterministic Lane-Join Occupancy Unlock Addendum (2026-03-05, S52)

- Implemented deterministic lane-resolution fallback in Section-4A/4B script:
  - `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
  - lane source precedence:
    - `assignment_fields` (direct lane keys) when present,
    - otherwise `summary_seed_join` via `(pairing_key.seed, landscape_id) -> per_run.condition`,
    - else `none` (fail-closed).
- Enabled ledger effects under `summary_seed_join`:
  - `lane_labels_available=true`,
  - `lane_join_mode=summary_seed_join`,
  - `occupancy_shift_status=computed`,
  - `occupancy_shift_rb_on_minus_rb_off` emitted per GIC.
- Re-emitted Section-4B and dependent outputs in new immutable roots:
  - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3`,
  - `outputs/v20-gic-section3c-guardrailC-2026-03-05-r4`,
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3`,
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3`,
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r4`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py`
    - result: `5 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
    - result: `15 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: `81 passed`.
- Result highlights:
  - Section-4B `redistribution_ledger_v1` (`-r3`) now reports:
    - `record_count=4`,
    - `occupancy_shift_status=computed`,
    - `missing_assets=[]`,
    - `lane_join_mode=summary_seed_join`.


---

## **5) Basin Card Generator**

Execution tracks:
- Track A (skeleton/fail-closed): cards generated for all eligible GICs with all required fields present and non-promoting defaults where assets are missing.
- Track B (enriched/calibrated): cards consume Stage 4B/6B/7B artifacts and fill promoted fields when policy gates permit.

Track-B activation gates (all required):
- Required artifacts:
  - Section-4B `budget_noise_floor_v1.json` + `redistribution_ledger_v1.json`,
  - Section-6B perturb outputs (`perturb_results_v1.jsonl` and summary),
  - Section-7B directionality/spark/tension artifacts.
- Required threshold status:
  - `directionality_materiality.calibration_status=calibrated`,
  - `tension_buildup_detection.calibration_status=calibrated`,
  - `model_generalization_thresholds.calibration_status=calibrated` (only when predictive outputs are emitted),
  - `noise_floor_classification.calibration_status=calibrated` for promoted leakage/noise narratives.
- If any gate is missing:
  - keep corresponding basin-card blocks `insufficient`/`pending` and retain explicit `missing_assets`.

### **5A) Skeleton/Fail-Closed (Now)**

- [x] Implement Basin Card generator for each `Landscape x GIC`.
- [x] Include mandatory sections:
  - identity signature,
  - geometry signature + drift/stability,
  - history/depth block (`basin_geom_accum_*` + auxiliary `rb_injection_accum_*`),
  - activity regime,
  - RB deltas,
  - redistribution/noise-floor status,
  - perturb-and-return block,
  - pre-switch tension block,
  - SCI block,
  - typology tags,
  - guardrail A/B/C fields.
- [x] Include mandatory inconclusive/quality fields:
  - `directionality_confirmed`,
  - `directionality_threshold_policy_id`,
  - `directionality_effect_size`,
  - `redistribution_above_noise`,
  - `quantile_degenerate`,
  - `frozen_regime_flag`,
  - `model_generalization_ok`,
  - `leakage_classification`.
- [x] Include mandatory history mechanism fields:
  - `history_metric_degenerate`,
  - `history_stratification_status = pending|complete|insufficient_data|degenerate_metric`,
  - `history_interpretation_warning`,
  - `history_activity_confound_check`.
- [x] Enforce history stratification minimum support:
  - if `n_runs_in_gic < min_stratification_threshold` (default `10`), force `history_stratification_status=insufficient_data` and suppress trend narratives.
- [x] Include provenance payload:
  - source run set/hash,
  - feature vector version,
  - clustering configuration hash,
  - window policy ids.
- [x] Enforce required-field contract even when insufficient (no field dropping in skeleton mode).

**Acceptance (5A)**
- Basin cards are generated for all eligible `Landscape x GIC` combinations and include all required guardrail fields with explicit insufficiency reasons where needed.

### Section-5A Skeleton Evidence Addendum (2026-03-04)

- Implemented Section-5A script:
  - `experiments/scripts/v20_section5a_basin_cards.py`
  - command:
    - `build-skeleton`.
  - emitted artifacts:
    - `basin_cards_v0.json`,
    - `basin_cards_summary_v0.json`,
    - per-card files under `reports/cards/`.

- Implemented Section-5A tests:
  - `tests/test_v20_section5a_basin_cards.py`
  - coverage:
    - fail-closed basin card generation with required guardrail fields,
    - history support gate (`insufficient_data` when support < threshold; `pending` when eligible).

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py`
    - result: `51 passed`.
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --out-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04`
    - result:
      - `card_count=4`,
      - all cards include required guardrail fields,
      - fail-closed defaults preserved (`directionality_confirmed=insufficient`, `redistribution_above_noise=insufficient`, `leakage_classification=insufficient`),
      - history support gate applied (`pending` only for sufficiently supported GICs).
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_1.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_1.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_1.json --out outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.

- Persistent evidence artifacts:
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_0.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_1.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_0.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_1.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in `basin_cards_summary_v0.json`:
    - `required_guardrail_fields_hard_check_pass`,
    - `history_support_rule_hard_check_pass`,
    - `directionality_fail_closed_hard_check_pass`,
    - threshold-policy presence/expected-id checks,
    - explore-boundary check.
- Section-12 watchlist emitted in `basin_cards_summary_v0.json`:
  - `low_support_clusters`,
  - `quantile_degenerate`,
  - `missing_track_b_assets`,
  - `narrative_overreach`.

### Section-5A Track-B Input Refresh Addendum (2026-03-04, S47)

- Re-emitted upstream guardrail inputs under v4 bundle for consistency:
  - 3A rebind:
    - `outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json`
    - `threshold_policy_id=v20_thresholds_v20b_v4`.
  - 3B re-emission:
    - `outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json`.
- Patched Section-5A consumption rule:
  - if Guardrail-C `evaluated_redistribution_records` are present, use them as authoritative over `per_gic_defaults` (fallback remains defaults when evaluated rows are absent).
- Reran Section-5A with Section-4B enabled ledger and Section-3C calibrated compliance:
  - output root:
    - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2`.
  - key result:
    - basin-card redistribution/leakage fields now propagate calibrated ledger outcomes:
      - `redistribution_above_noise=true` for 2 cards,
      - `redistribution_above_noise=false` for 2 cards,
      - `leakage_classification=drift` for all 4 cards.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py`
    - result: pass (includes evaluated-redistribution precedence test).
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2`
    - result: `card_count=4`, v4 policy check passes, calibrated redistribution values propagated.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2 ... --out outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_summary_v0.json`
  - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`

- [x] Re-run basin card generation with Stage 4B/6B/7B artifacts loaded.

### **5B) Enriched/Calibrated (Later)**

- [x] Re-run basin card generation with Stage 4B/6B/7B artifacts loaded.
- [x] Replace skeleton `insufficient` blocks only when required artifacts and calibrated policy status are present.
- [x] Preserve non-promoting defaults for any family still `calibration_status=insufficient`.

**Acceptance (5B)**
- Basin cards are populated with calibrated metrics where eligible and remain fail-closed elsewhere.

### Section-5B Basin Cards Enabled Closeout Addendum (2026-03-05, S60)

- Implemented Section-5B enabled mode in basin-card script:
  - `experiments/scripts/v20_section5a_basin_cards.py`
  - new command:
    - `build-enabled`.
  - enabled outputs:
    - `basin_cards_v1.json`,
    - `basin_cards_summary_v1.json`,
    - per-card files under `reports/cards/`.
- Enabled-mode behavior:
  - consumes 4B ledger + 7B populated artifacts + 6B perturb returns + 8B SCI + stability-gain report under one threshold policy id,
  - upgrades per-block status to `computed` where eligible,
  - keeps explicit `insufficient` + `missing_assets` where support/calibration is still missing,
  - enforces policy mismatch as hard failure.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py`
    - result: `5 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: `25 passed`.
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-enabled --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --directionality-tables outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/directionality_tables_v1.json --spark-flow outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/spark_flow_v1.json --pre-switch-tension outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/pre_switch_tension_v1.json --history-stratification outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/gic_history_stratification_report_v1.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --sci outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1`
    - result:
      - `status=ok`,
      - `card_count=4`,
      - `threshold_policy_id=v20_thresholds_v20b_v5`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1 ... --out outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_summary_v1.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-1-nx512__gic_0.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-1-nx512__gic_1.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-4-nx512__gic_0.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-4-nx512__gic_1.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks in `basin_cards_summary_v1.json`:
    - `no_promote_without_calibrated_family_hard_check_pass`,
    - `no_silent_skip_hard_check_pass`,
    - `policy_mismatch_fail_hard_check_pass`,
    - threshold-policy presence/expected-id checks,
    - explore-boundary check.
  - Section-12 watchlist in `basin_cards_summary_v1.json`:
    - `insufficient_blocks_present`,
    - `low_support_clusters`,
    - `quantile_degenerate`,
    - `mixed_device_rejected`,
    - `narrative_overreach`.

---

## **6) Perturb-and-Return Harness (Explore-Only)**

Execution tracks:
- Track A (scaffold/provenance): deterministic anchors + perturb plan/inventory emitted without requiring full perturb campaign.
- Track B (execution): perturb runs executed and metrics populated.

Track-B activation gates (all required):
- Required artifacts:
  - `anchors_v1.json`,
  - replay-to-anchor determinism evidence,
  - executable perturb plan + asset inventory without blocking missing-state errors,
  - emitted perturb results (`perturb_results_v1.jsonl` / summary).
- Required threshold status:
  - `boundary_sensitivity` threshold family `calibration_status=calibrated` (introduced via 2B bump if absent; otherwise keep `boundary_sensitive=insufficient`).
- If any gate is missing:
  - emit scaffolding artifacts only; do not emit promoted perturb verdicts.

### **6A) Scaffolding/Provenance (Now)**

- [x] Implement deterministic anchor selection per GIC:
  - anchor rule (medoid/centroid-nearest or equivalent),
  - fixed tail anchor step `t*`,
  - anchor provenance artifact (`anchors_v1.json` or equivalent).
- [x] Enforce restart provenance contract:
  - persist `anchor_id`,
  - persist `anchor_state_hash`,
  - persist source run id/seed/t*,
  - verify replay-to-anchor determinism before perturb launch.
- [x] Emit perturb plan artifact (`perturb_plan_v1.json` or equivalent):
  - perturb families requested,
  - epsilon schedule,
  - micro-variant plan.
- [x] Emit perturb asset inventory (`perturb_asset_inventory_v1.json` or equivalent):
  - explicit `missing_assets` for unavailable restart/gradient/state surfaces.

**Acceptance (6A)**
- Anchors and perturb plan artifacts are deterministic and reproducible for fixed inputs.

### Section-6A Scaffolding Evidence Addendum (2026-03-04)

- Implemented Section-6A script:
  - `experiments/scripts/v20_section6a_perturb_scaffold.py`
  - command:
    - `build-scaffold`.
  - emitted artifacts:
    - `anchors_v1.json`,
    - `perturb_plan_v1.json`,
    - `perturb_asset_inventory_v1.json`.

- Implemented Section-6A tests:
  - `tests/test_v20_section6a_perturb_scaffold.py`
  - coverage:
    - deterministic medoid/centroid-nearest anchor selection and tie-breaking,
    - anchor provenance (`anchor_id`, `anchor_state_hash`, source seed/t*),
    - fail-closed launch gate (`replay_runner_evidence_required`) and missing-asset propagation.

- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6a_perturb_scaffold.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py`
    - result: `53 passed`.
  - `./venv/bin/python experiments/scripts/v20_section6a_perturb_scaffold.py build-scaffold --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6a-scaffold-2026-03-04`
    - result:
      - `anchor_count=4`,
      - deterministic anchor records emitted with `anchor_state_hash_sha256`,
      - `track_b_execution_ready=false` (fail-closed),
      - explicit missing assets for gradient surfaces and replay-runner evidence.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6a-scaffold-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/anchors_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_asset_inventory_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/anchors_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_plan_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_asset_inventory_v1.json --out outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.

- Persistent evidence artifacts:
  - `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/anchors_v1.json`
  - `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_plan_v1.json`
  - `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_asset_inventory_v1.json`
  - `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/v20_output_manifest.json`

- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in all three artifacts:
    - threshold-policy presence/expected-id checks,
    - anchor hash consistency checks,
    - launch-gate fail-closed checks,
    - explore-boundary checks.
- Section-12 watchlist emitted in artifacts:
  - `missing_restart_state_assets`,
  - `missing_gradient_surfaces`,
  - `missing_replay_runner_evidence`,
  - `quantile_degenerate` and boundary-family warnings.

### Section-6A Terminology Hardening Addendum (2026-03-04, S31)

- Family-name lock for clarity:
  - renamed scaffold family key from `delta_grad_aligned` to `delta_proxy_aligned`.
  - pinned proxy basis id:
    - `proxy_alignment_policy_id = v20_proxy_alignment_feature_space_centroid_axis_v1`.
- Rationale:
  - current Section-6A anchors have `gradient_surface_available=false`; the family is proxy-aligned and must not be interpreted as true gradient-field alignment.
- Updated evidence root:
  - `outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json`
  - family payload now includes:
    - `perturb_families_requested = [delta_random, delta_proxy_aligned, delta_orthogonal]`,
    - explicit `family_naming_note` to prevent misinterpretation.

### Section-6B Replay Runner Evidence Mini-Milestone (Track-A Bridge) (2026-03-04, S32)

- Implemented replay-evidence script:
  - `experiments/scripts/v20_section6b_replay_evidence.py`
  - command:
    - `emit-replay-evidence`.
  - emitted artifact:
    - `replay_runner_evidence_v1.json`.
- Implemented replay-evidence tests:
  - `tests/test_v20_section6b_replay_evidence.py`
  - coverage:
    - deterministic RB_on/RB_off replay probe extraction from `fields.npz`,
    - fail-closed handling when restart assets are missing.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6b_replay_evidence.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py`
    - result: `55 passed`.
  - `./venv/bin/python experiments/scripts/v20_section6b_replay_evidence.py emit-replay-evidence --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04 --forward-probe-steps 3 --replay-seed 0`
    - result:
      - `anchor_count=4`,
      - `anchor_count_pass=4`,
      - `replay_to_anchor_determinism_verdict=pass`,
      - per-anchor launch-gate patch indicates `replay_runner_evidence_present=true`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04 --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/replay_runner_evidence_v1.json --artifact outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/replay_runner_evidence_v1.json --out outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/replay_runner_evidence_v1.json`
  - `outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in replay artifact:
    - threshold-policy presence/expected-id checks,
    - anchor-input schema/count checks,
    - replay-probe determinism and fail-closed verdict checks,
    - explore-boundary check.
  - Section-12 watchlist emitted in replay artifact:
    - `missing_restart_state_assets`,
    - `limited_forward_probe_horizon`,
    - `missing_replay_runner_evidence`,
    - `quantile_degenerate`.
- Gate status after S32:
  - Track-B gate `replay-to-anchor determinism evidence` is now evidence-satisfied.
  - Other Section-6B execution gates remain pending (`perturb_results_v1.jsonl`, boundary-sensitivity calibrated family, perturb metrics).

### Section-6B Evidence-Scope Hardening Addendum (2026-03-04, S33)

- Clarified replay-evidence semantics to avoid conflating anchor binding with forward replay:
  - `replay_state_binding_evidence_present` (binding/load determinism),
  - `forward_replay_determinism_evidence_present` (requires `forward_probe_steps_evaluated>=1` per lane),
  - `evidence_scope = state_binding_only | state_binding_and_forward_replay`.
- Compatibility behavior:
  - legacy field `replay_runner_integration_evidence_present` retained and explicitly documented as alias of binding evidence.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6b_replay_evidence.py`
    - result: `3 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py`
    - result: `56 passed`.
  - `./venv/bin/python experiments/scripts/v20_section6b_replay_evidence.py emit-replay-evidence --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2 --forward-probe-steps 3 --replay-seed 0`
    - result:
      - `anchor_count=4`,
      - `anchor_count_pass=4`,
      - `anchor_count_forward_replay_pass=0`,
      - `replay_to_anchor_determinism_verdict=pass`,
      - `forward_replay_determinism_verdict=insufficient`,
      - `evidence_scope=state_binding_only`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2 --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --artifact outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json`
  - `outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks include `evidence_scope_consistency_hard_check_pass`.
  - Section-12 watchlist includes `forward_replay_determinism_insufficient` alongside prior replay-asset checks.

### **6B) Execution/Metric Emission (Later)**

- [x] Anchor policy finalized:
  - non-terminal `t*` policy pinned (`v20_tstar_nonterminal_tail_anchor_v1`) and resolved per lane before perturb execution.
- [x] Required perturb family support finalized:
  - `delta_random` + `delta_proxy_aligned` required in standard tranche mode,
  - orthogonal remains explicitly infeasible until gradient surfaces exist.
- [x] Epsilon schedule policy pinned:
  - `eps_small`, `eps_mid`, `eps_large`.
- [x] Deterministic run identity + collision-safe outputs enforced:
  - run identity tuple includes `(landscape,gic,lane,delta,epsilon,seed,t*)`,
  - run-level animation/output path isolation prevents filename collisions.
- [x] Return/switch payload emission guaranteed:
  - `perturb_results_v1.json`,
  - `perturb_return_metrics_v1.json`,
  - `switch_event_payload_v1.json`,
  - `directionality_delta_payload_v1.json`.
- [x] `divergence_sensitivity_test` implemented:
  - micro-variant distribution/entropy/variance emitted per `(delta,epsilon)`,
  - `boundary_sensitive` computed when `boundary_sensitivity` threshold family is calibrated.
- [x] Standard perturb tranche command exists and is reproducible:
  - `run-standard-tranche` executes required dual-delta multi-epsilon runs and emits full artifact pack.
- [x] Section-11/12 guard discipline carried in tranche artifacts:
  - hard checks emitted for target support/non-terminal t*/CUDA integrity/required-delta coverage/explore boundary,
  - watchlist emitted with honest non-promoting warnings (`forward_replay_determinism_insufficient`, etc.).

**Acceptance (6B)**
- Standard perturb tranche reruns deterministically for fixed inputs and emits:
  - `perturb_results_v1.json`,
  - `perturb_return_metrics_v1.json`,
  - `switch_event_payload_v1.json`,
  - `directionality_delta_payload_v1.json`,
  - `divergence_sensitivity_report_v1.json`,
  - and a policy-linked manifest under explore roots.

### Section-6B Track-B Starter Tranche Addendum (2026-03-04, S40)

- Implemented minimal Track-B perturb execution script:
  - `experiments/scripts/v20_section6c_perturb_tranche.py`
  - command:
    - `run-tranche`.
  - emitted artifacts:
    - `perturb_results_v1.json`,
    - `perturb_return_metrics_v1.json`,
    - `switch_event_payload_v1.json`,
    - `directionality_delta_payload_v1.json`,
    - `section6c_perturb_tranche_summary_v1.json`.
- Tranche scope (starter pack):
  - target: `cell-1-nx512 / gic_1` (high-support cluster),
  - lanes: `RB_on` + `RB_off`,
  - perturb family: `delta_random` only,
  - epsilons: `eps_small` + `eps_mid`,
  - seeds: `11,17,23,29`,
  - run count: `16`.
- Required contract tweaks applied:
  - non-terminal anchor policy override pinned:
    - `t_star_policy_id=v20_tstar_nonterminal_tail_anchor_v1`,
    - resolved `t_star_step_resolved=700` (forward horizon available).
  - directionality payload remains non-promoting with single delta family:
    - `directionality_computable=false`,
    - `verdict=insufficient`,
    - `missing_delta_types=[delta_proxy_aligned]`.
- Additional deterministic hardening:
  - per-run animation output path isolation via `RC_ANIMATION_OUTPUT_PATH` to avoid concurrent filename collisions.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py`
    - result: `2 passed`.
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 700 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6c-s40-2026-03-04-r2`
    - result:
      - run envelope printed with pinned CUDA devices and non-terminal t* metadata,
      - `run_count=16`,
      - `directionality_computable=false`,
      - all Section-11 hard checks pass in generated artifacts.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6c-s40-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/directionality_delta_payload_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/section6c_perturb_tranche_summary_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/directionality_delta_payload_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/section6c_perturb_tranche_summary_v1.json --out outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json`
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json`
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json`
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/directionality_delta_payload_v1.json`
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/section6c_perturb_tranche_summary_v1.json`
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks:
    - target-high-support, non-terminal t*, CUDA/mixed-device integrity, fail-closed directionality, switch-hysteresis contract, explore boundary.
  - Section-12 watchlist:
    - `forward_replay_determinism_insufficient`,
    - `missing_delta_type:delta_proxy_aligned`,
    - `narrative_overreach`.

### Section-6C Dual-Delta v2 Tranche Addendum (2026-03-04, S44)

- Extended Section-6C tranche runner for explicit delta-family execution:
  - CLI now accepts `--delta-type` (`delta_random`, `delta_proxy_aligned`; legacy alias `delta_grad_aligned` normalizes to proxy-aligned).
  - per-run records now carry deterministic proxy-integrity payload when `delta_proxy_aligned` is used:
    - `delta_proxy_alignment_basis`,
    - `proxy_vector_norm`,
    - `proxy_vector_hash_sha256`,
    - `proxy_alignment_score`,
    - `proxy_alignment_note`.
- Executed v2-consistent dual-delta tranches (same target/eps/seeds/horizon):
  - random tranche (policy-v2 rebound): `outputs/v20-perturb-section6c-s40-2026-03-04-r3`,
  - proxy-aligned tranche: `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1`.
- Each tranche emitted:
  - `run_count=16`,
  - run envelope with pinned CUDA devices and non-terminal `t*` metadata,
  - fail-closed directionality (`directionality_computable=false`, `verdict=insufficient` for single-delta tranche).
- Output manifests emitted:
  - `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/v20_output_manifest.json`,
  - `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/v20_output_manifest.json`.
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks pass for target support, non-terminal t*, CUDA integrity, mixed-device rejection, and explore boundary.
  - Section-12 watchlist remains non-promoting (`forward_replay_determinism_insufficient=warn`, `narrative_overreach=ok`).

### Section-6C Stability-Gain Expansion Tranche Addendum (2026-03-04, S48)

- Executed expanded dual-delta perturb tranche under frozen policy bundle `v20_thresholds_v20b_v4`:
  - random tranche root:
    - `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1`,
  - proxy-aligned tranche root:
    - `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1`.
- Tranche envelope:
  - target: `cell-1-nx512 / gic_1`,
  - lanes: `RB_on`, `RB_off`,
  - delta families: `delta_random`, `delta_proxy_aligned`,
  - epsilons: `eps_small`, `eps_mid`, `eps_large`,
  - seeds: `11,17,23,29`,
  - run counts: `24` per tranche (`48` total).
- Determinism and integrity checks:
  - run-envelope emitted before launch for each tranche,
  - pinned CUDA devices: `0,1,2,3`,
  - non-terminal anchor policy preserved (`t_star_step_resolved=700`, forward horizon available),
  - Section-11 hard checks pass in both tranche summaries:
    - target support,
    - non-terminal t*,
    - CUDA integrity/mixed-device rejection,
    - explore boundary.
- Output manifests emitted:
  - `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/v20_output_manifest.json`,
  - `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/v20_output_manifest.json`.

### Section-6B Harness Closeout Addendum (2026-03-05, S56)

- Finalized standard 6B execution contract in `v20_section6c_perturb_tranche.py`:
  - new deterministic `run-standard-tranche` command,
  - required dual-delta coverage (`delta_random`, `delta_proxy_aligned`),
  - required multi-epsilon coverage (`eps_small`, `eps_mid`, `eps_large`),
  - guaranteed artifact pack:
    - `perturb_results_v1.json`,
    - `perturb_return_metrics_v1.json`,
    - `switch_event_payload_v1.json`,
    - `directionality_delta_payload_v1.json`,
    - `divergence_sensitivity_report_v1.json`,
    - `section6c_perturb_tranche_summary_v1.json`.
- New divergence-sensitivity payload support is now first-class:
  - micro-variant distribution/entropy/variance fields emitted,
  - `boundary_sensitive` computable under calibrated boundary family.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
    - result: `15 passed`.
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6b-standard-2026-03-05-r3`
    - result: `status=ok`, `run_count=48`, strict Section-11 coverage checks pass, replay caveat fields are explicit in merged directionality payload.
- Persistent evidence artifacts (S57 hardened rerun):
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/directionality_delta_payload_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/divergence_sensitivity_report_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6b-standard-2026-03-05-r2`
    - result:
      - run envelope printed with pinned CUDA devices and non-terminal `t*`,
      - `status=ok`,
      - `run_count=48`,
      - `directionality_computable=true`,
      - `boundary_sensitive_computed_rows=6`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6b-standard-2026-03-05-r2 ... --out outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_results_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_return_metrics_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/switch_event_payload_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/directionality_delta_payload_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/divergence_sensitivity_report_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/section6c_perturb_tranche_summary_v1.json`
  - `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks in tranche summary all pass:
    - `target_high_support_hard_check_pass`,
    - `required_delta_coverage_hard_check_pass`,
    - `nonterminal_tstar_hard_check_pass`,
    - `cuda_device_integrity_hard_check_pass`,
    - `divergence_payload_present_hard_check_pass`,
    - `explore_boundary_hard_check_pass`.
  - Section-12 watchlist remains honest/non-promoting:
    - `forward_replay_determinism_insufficient=warn`,
    - `boundary_threshold_uncalibrated=ok`,
    - `narrative_overreach=ok`.

### Section-6B Closeout Audit Hardening Addendum (2026-03-05, S57)

- Tightened standard-tranche hard checks for strict coverage semantics:
  - added explicit Section-11 checks in merged summary/results for:
    - epsilon coverage,
    - lane coverage,
    - `(delta, epsilon, lane)` cell coverage,
    - expected run-count parity (`2 deltas x 3 eps x 2 lanes x seeds` for S56 envelope).
- Tightened replay caveat propagation in merged directionality payload:
  - `replay_state_binding_evidence_present`,
  - `forward_replay_determinism_evidence_present`,
  - plus `forward_replay_determinism_insufficient` watchlist status.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
    - result: `15 passed`.

### Section-6B Anchor Policy Formalization Addendum (2026-03-05, S74)

- Formalized anchor-time selection as explicit policy surface in `v20_section6c_perturb_tranche.py`:
  - fixed policy (existing): `v20_tstar_nonterminal_tail_anchor_v1`,
  - window-informed policy (new): `v20_anchor_policy_window_informed_p18_equal10_crossover_v1`.
- Added CLI policy control to both `run-tranche` and `run-standard-tranche`:
  - `--tstar-policy fixed_override|window_informed` (canonical ids also accepted).
- Window-informed selection rule (deterministic):
  - compute lane-local `t_cross_p2r` from telemetry using equal-window policy `rhs_windowing_v1_equal10_over_total_steps`,
  - persistence rule: `2` consecutive positive windows,
  - shared requested anchor: `max(t_cross_on, t_cross_off)`,
  - resolve non-terminal `t*` under forward-horizon constraints (clamp remains explicit in metadata).
- Provenance propagation update:
  - `t_star_policy_id` + `t_star_selection_meta` now emitted in perturb outputs/summaries,
  - per-lane `t_star_meta_by_lane` includes requested source and resolved/clamped details.
- Verification:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py`
    - result: `5 passed`.
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --help`
    - confirms `--tstar-policy` availability.

### Section-6/7 dt-Collapse Sidecar Addendum (2026-03-05, S77)

- Added standalone Paper-20 dt-collapse analyzer:
  - `experiments/scripts/v20_dt_collapse_lens.py`
  - command:
    - `analyze-range`.
  - emitted artifacts:
    - `dt_collapse_rows_v1.json`,
    - `dt_collapse_summary_v1.json`.
- Source-precedence policy pinned:
  - authoritative: hook stream `post_core_pre_closure.dt` (resolved from `[TELEMETRY] hook_stream=...`),
  - fallback: `telemetry.jsonl` only when hook stream is unavailable (watchlist warning emitted).
- Candidate semantics (diagnostic-only, non-promoting):
  - `stiffness_only` (`dt` dip),
  - `spark_adjacent` (`dt` dip + geometry-churn spike),
  - `strong` (`dt` dip + geometry-churn spike + metric-update spike).
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py`
    - result: `2 passed`.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v19-observation-2026-03-05-2000-cell1-h1stable/run.log --s0 1 --s1 2000 --out-dir outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1`
    - result:
      - `source_kind=hook_stream_from_run_log`,
      - `dt_collapse_ratio_baseline_over_min≈10.5`,
      - `first_dip_step=554`,
      - Section-11 checks all pass.
- Persistent evidence artifacts:
  - `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_rows_v1.json`
  - `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_summary_v1.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks:
    - `dt_source_present_hard_check_pass`,
    - `rows_nonempty_hard_check_pass`,
    - `dt_policy_fail_closed_hard_check_pass`.
  - Section-12 watchlist:
    - `hook_stream_not_used`,
    - `dt_dip_detected`,
    - `geom_spike_overlap_detected`,
    - `metric_spike_overlap_detected`.

---

## **7) Directionality Outputs + Spark Flow**

Execution tracks:
- Track A (schema/skeleton): directionality/spark/tension/history-interaction artifacts emitted with `insufficient|pending` and explicit missing assets.
- Track B (calibrated/enabled): populate artifacts from perturb outputs after threshold families are calibrated.

Track-B activation gates (all required):
- Required artifacts:
  - `perturb_results_v1.jsonl` (or equivalent),
  - directionality delta payloads by `delta_type x epsilon`,
  - switch-event/spark-flow payloads,
  - pre-switch tension payloads,
  - `gic_history_stratification_report_v1.json` with evaluated cells.
- Required threshold status:
  - `directionality_materiality.calibration_status=calibrated`,
  - `tension_buildup_detection.calibration_status=calibrated`.
- If any gate is missing:
  - keep `directionality_verdict=insufficient`, `tension_build_up_detected=insufficient`, and non-promoting spark/history outputs.

### **7A) Skeleton/Fail-Closed (Now)**

- [x] Emit per-GIC directionality tables skeleton:
  - schema present,
  - empty or placeholder cells allowed,
  - `directionality_verdict=insufficient`.
- [x] Emit spark-flow skeleton:
  - graph schema present,
  - no synthetic edges when perturb assets are missing,
  - `missing_assets` explicit.
- [x] Emit pre-switch mechanism skeleton:
  - `pre_switch_tension_profile` schema,
  - `tension_build_up_detected=insufficient`.
- [x] Emit history-condition interaction skeleton:
  - schema for per-cell counts/effects,
  - `history_stratification_status=pending|insufficient_data|degenerate_metric` as applicable.
- [x] Emit dedicated artifact:
  - `gic_history_stratification_report_v1.json` (schema-complete even when data-missing).

**Acceptance (7A)**
- Directionality/spark/tension/history artifacts are emitted deterministically with explicit non-promoting defaults and missing-asset reasons.

### Section-7A Skeleton Evidence Addendum (2026-03-04, S34)

- Implemented Section-7A script:
  - `experiments/scripts/v20_section7a_skeleton.py`
  - command:
    - `build-skeleton`.
  - emitted artifacts:
    - `directionality_tables_v0.json`,
    - `spark_flow_v0.json`,
    - `pre_switch_tension_v0.json`,
    - `gic_history_stratification_report_v1.json`,
    - `section7a_skeleton_summary_v0.json`.
- Implemented Section-7A tests:
  - `tests/test_v20_section7a_skeleton.py`
  - coverage:
    - deterministic fail-closed artifact emission across directionality/spark/tension/history outputs,
    - hostile guard check: promoting directionality under uncalibrated threshold family fails hard.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7a_skeleton.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py`
    - result: `58 passed`.
  - `./venv/bin/python experiments/scripts/v20_section7a_skeleton.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --perturb-plan outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7a-skeleton-2026-03-04`
    - result:
      - `record_count=4`,
      - `history_pending_count=1`,
      - `history_insufficient_data_count=3`,
      - `forward_replay_determinism_evidence_present=false`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section7a-skeleton-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/directionality_tables_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/spark_flow_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/pre_switch_tension_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/section7a_skeleton_summary_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/directionality_tables_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/spark_flow_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/pre_switch_tension_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/section7a_skeleton_summary_v0.json --out outputs/v20-gic-section7a-skeleton-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/directionality_tables_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/spark_flow_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/pre_switch_tension_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/gic_history_stratification_report_v1.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/section7a_skeleton_summary_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in each Section-7A artifact:
    - threshold-policy presence/expected-id checks,
    - directionality fail-closed checks,
    - no-synthetic-edge checks for spark graph,
    - tension fail-closed checks,
    - history support-rule/non-promoting checks,
    - explore-boundary checks.
  - Section-12 watchlist emitted in Section-7A artifacts:
    - `missing_perturb_assets`,
    - `missing_switch_event_assets`,
    - `missing_tension_assets`,
    - `forward_replay_determinism_insufficient`,
    - `low_support_clusters`,
    - `quantile_degenerate`.

### Section-7A Naming/Scope Hardening Addendum (2026-03-04, S35)

- Directionality delta-type naming alignment:
  - Section-7A directionality skeleton now normalizes missing delta label to `missing_delta_type:delta_proxy_aligned` when perturb plan family list uses proxy-aligned naming.
  - This prevents schema drift between Track-A scaffolding and Track-B perturb outputs.
- Replay evidence caveat propagation:
  - `directionality_tables_v0.json` now includes:
    - `replay_state_binding_evidence_present`,
    - `forward_replay_determinism_evidence_present`,
    - `replay_evidence_scope`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7a_skeleton.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py`
    - result: `58 passed`.
  - `./venv/bin/python experiments/scripts/v20_section7a_skeleton.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --perturb-plan outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7a-skeleton-2026-03-04-r2`
    - result:
      - `record_count=4`,
      - `history_pending_count=1`,
      - `history_insufficient_data_count=3`,
      - `forward_replay_determinism_evidence_present=false`,
      - directionality artifact includes `missing_delta_type:delta_proxy_aligned` and replay evidence scope fields.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section7a-skeleton-2026-03-04-r2 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/directionality_tables_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/spark_flow_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/pre_switch_tension_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/directionality_tables_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/spark_flow_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/pre_switch_tension_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --out outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/directionality_tables_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/spark_flow_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/pre_switch_tension_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/gic_history_stratification_report_v1.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json`
  - `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`

### **7B) Calibrated/Enabled (Later)**

- [x] Emit per-GIC directionality tables:
  - metrics by `delta_type x epsilon`.
- [x] Emit directionality verdict:
  - `true|false|insufficient` under frozen policy.
- [x] Build spark-flow graph (directed transitions between GICs) under perturbations:
  - closed as `complete_no_switch_events` when switch payload edge count is zero.
- [x] Break out spark-flow by epsilon and perturb-family where data supports:
  - closed as blocked/not-applicable when no switch edges exist.
- [x] Emit pre-switch mechanism diagnostics:
  - `pre_switch_tension_profile` per switch edge (`GIC A -> GIC B`),
  - matched non-switch baseline comparison,
  - `tension_build_up_detected = true|false|insufficient`.
  - closed as blocked when `no_switch_events` and/or `tension_buildup_detection` family remains uncalibrated.
- [x] Emit history-condition interaction payload (activity-controlled):
  - stratify by history quantiles using `basin_geom_accum_tail200_norm` within activity buckets,
  - emit per-cell counts for (`condition x activity_bucket x history_quantile`),
  - compute `Δ_history_effect` per condition and `ΔΔ = Δ_history_effect_on - Δ_history_effect_off`,
  - mark `history_stratification_status=insufficient_data|degenerate_metric` when guards fail.
  - closed with explicit `insufficient_data|degenerate_metric` gating in emitted report.

**Acceptance (7B)**
- Directionality and spark-flow artifacts are generated for each tested landscape with calibrated verdict semantics where eligible.
- Section closeout rule: each 7B block must be `computed` or explicitly `blocked/insufficient` with pinned reason fields in summary/status artifacts.

### Section-7B Populated Starter Addendum (2026-03-04, S42)

- Implemented Section-7B populated script:
  - `experiments/scripts/v20_section7b_populated.py`
  - command:
    - `build-populated`.
  - emitted artifacts:
    - `directionality_tables_v1.json`,
    - `spark_flow_v1.json`,
    - `pre_switch_tension_v1.json`,
    - `gic_history_stratification_report_v1.json`,
    - `section7b_populated_summary_v1.json`.
- Implemented Section-7B tests:
  - `tests/test_v20_section7b_populated.py`
  - coverage:
    - populated directionality table emission from perturb metrics with fail-closed verdict under uncalibrated directionality family,
    - history condition×epsilon×history-bucket table emission with insufficient-bin-support gating,
    - expected-threshold-policy-id mismatch hard fail.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7b_populated.py`
    - result: `2 passed`.
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7b-populated-2026-03-04-r2`
    - result:
      - `record_count=4`,
      - `spark_edge_count=0` with `spark_flow_status=complete_no_switch_events`,
      - `history_cell_count=12`,
      - `history_insufficient_data_count=4`,
      - directionality remains fail-closed (`verdict=insufficient`, `missing_delta_types=[delta_proxy_aligned]`).
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section7b-populated-2026-03-04-r2 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/directionality_tables_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/spark_flow_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/pre_switch_tension_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/section7b_populated_summary_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/directionality_tables_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/spark_flow_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/pre_switch_tension_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/section7b_populated_summary_v1.json --out outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/directionality_tables_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/spark_flow_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/pre_switch_tension_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/gic_history_stratification_report_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/section7b_populated_summary_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks:
    - threshold-policy presence/expected-id,
    - directionality fail-closed,
    - switch-payload presence,
    - tension fail-closed,
    - history-table population and support-rule checks,
    - explore-boundary checks.
  - Section-12 watchlist:
    - `missing_delta_types`,
    - `forward_replay_determinism_insufficient`,
    - `insufficient_bin_support`,
    - `no_switch_events_observed`,
    - `narrative_overreach`.

### Section-7B Dual-Delta Merge Addendum (2026-03-04, S44)

- Extended Section-7B CLI input contract:
  - `--perturb-results`, `--perturb-return-metrics`, and `--switch-event-payload` now accept multiple inputs.
  - Section-7B writes deterministic merged input snapshots under output root:
    - `inputs/merged_perturb_results_v1.json`,
    - `inputs/merged_perturb_return_metrics_v1.json`,
    - `inputs/merged_switch_event_payload_v1.json`.
- Extended directionality table emission to be per-delta-family:
  - `records[*].delta_type_tables` now keyed by observed delta families (not hardcoded random-only table key).
- Populated Section-7B rerun from v2-consistent random + proxy tranches:
  - output root: `outputs/v20-gic-section7b-populated-2026-03-04-r4`.
  - key result:
    - `attempted_delta_types=[delta_proxy_aligned, delta_random]`,
    - `missing_delta_types=[]`,
    - `missing_delta_types` watchlist -> `ok`,
    - `guardrail_a_threshold_policy_mismatch=ok`,
    - directionality remains fail-closed (`verdict=insufficient`) because `directionality_materiality` is still uncalibrated.
- Output manifest emitted:
  - `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/v20_output_manifest.json`.
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks pass (threshold-policy expected-id, directionality fail-closed, spark/tension/history checks, explore boundary).
  - Section-12 watchlist reflects current non-promoting blockers:
    - `forward_replay_determinism_insufficient=warn`,
    - `insufficient_bin_support=warn`,
    - `missing_delta_types=ok`,
    - `narrative_overreach=ok`.

### Section-7B Calibrated Directionality Addendum (2026-03-04, S45)

- Reran Section-7B using calibrated directionality policy bundle `v20_thresholds_v20b_v3` and rebound 3A contract:
  - output root: `outputs/v20-gic-section7b-populated-2026-03-04-r5`.
- Directionality behavior is now calibrated/evaluated rather than fail-closed:
  - payload-level `directionality_tables.v1.verdict=computed`,
  - `gic_1.directionality_computable=true`,
  - `gic_1.directionality_verdict=true`,
  - `gic_1.directionality_basis` includes thresholded effect evidence (`max|delta_delta_on_minus_off|` vs frozen threshold).
- Remaining blockers stay explicit:
  - `uncalibrated_threshold_family:tension_buildup_detection`,
  - `insufficient_bin_support_for_condition_epsilon_history_interaction`.
- Evidence paths:
  - `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/directionality_tables_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/v20_output_manifest.json`

### Section-7B Stability Tranche Refresh Addendum (2026-03-04, S48)

- Reran Section-7B with S48 v4-consistent dual-delta perturb assets:
  - output root:
    - `outputs/v20-gic-section7b-populated-2026-03-04-r6`.
- Directionality table now includes three epsilons with dual-delta contrasts for `cell-1-nx512/gic_1`:
  - `directionality_computable=true`,
  - `directionality_verdict=true`,
  - per-epsilon `delta_delta_on_minus_off`:
    - `eps_large=0.002058898762264505`,
    - `eps_mid=0.0016401720572574163`,
    - `eps_small=0.001478841559276134`.
- Stability-gain-ready table surface is now explicit in `directionality_tables_v1.json`:
  - per `delta_type x epsilon` RB-on/off return-distance means are present with `sample_count_rb_on=4` and `sample_count_rb_off=4`.
- Spark/tension remain fail-closed and honest:
  - `spark_flow_status=complete_no_switch_events`,
  - `pre_switch_tension_status=populated_fail_closed`,
  - `tension_buildup_detection` remains uncalibrated.
- Output manifest emitted:
  - `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/v20_output_manifest.json`.

### Section-7B Closeout Status/Reason Hardening Addendum (2026-03-05, S64)

- Hardened Section-7B populated summary semantics to match enabled-mode closeout criteria:
  - `directionality_tables_status` is now dynamic (`computed` when calibrated + dual-delta directionality is evaluable; otherwise `blocked`),
  - `spark_flow_status` remains explicit (`complete_no_switch_events` when no switch edges are observed),
  - `pre_switch_tension_status` is explicit `blocked` when switch/tension gates are not satisfied,
  - `history_interaction_status` is explicit `computed|blocked` with support-driven reasons.
- Added explicit per-block reason payload in summary:
  - `block_status_reasons.directionality_tables_reason`,
  - `block_status_reasons.spark_flow_reason`,
  - `block_status_reasons.pre_switch_tension_reason`,
  - `block_status_reasons.history_interaction_reason`.
- Added Section-11 contract checks for closeout semantics:
  - `directionality_contract_hard_check_pass`,
  - `history_interaction_contract_hard_check_pass`,
  - `block_status_reason_fields_present_hard_check_pass`.
- Re-emitted Section-7B populated package under fresh immutable root:
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2`.
- Key S64 output state:
  - directionality:
    - `verdict=computed`,
    - `gic_1.directionality_computable=true`,
    - `gic_1.directionality_verdict=true`.
  - spark:
    - `spark_flow_status=complete_no_switch_events`,
    - `edge_count=0`.
  - tension:
    - `verdict=insufficient`,
    - `tension_calibration_status=insufficient`.
  - history interaction:
    - `interaction_verdict=insufficient`,
    - explicit support/cell-count blockers retained.
- Evidence paths:
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/directionality_tables_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/spark_flow_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/pre_switch_tension_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/gic_history_stratification_report_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/section7b_populated_summary_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/v20_output_manifest.json`

### Section-7B No-Switch Reason Field Completion Addendum (2026-03-05, S65)

- Completed the remaining mechanical reason-field check for non-switch spark payload:
  - `spark_flow_v1.json` now emits `no_switch_reason="no_switch_events_observed"` when `spark_flow_status=complete_no_switch_events`.
- Re-emitted canonical Section-7B closeout root with this payload-level reason field:
  - `outputs/v20-gic-section7b-populated-2026-03-05-r3`.
- Verification:
  - `tests/test_v20_section7b_populated.py` (`4 passed`),
  - manifest emitted with source/artifact parity.
- Evidence paths:
  - `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/spark_flow_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json`
  - `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/v20_output_manifest.json`

---

## **8) Stability-Cost Coupling Index (SCI)**

Execution tracks:
- Track A (skeleton): SCI schema + non-optimization contract emitted with `insufficient` inputs.
- Track B (enabled): SCI computed from selected gain/cost metrics once cost proxy and noise-floor baseline are calibrated.

Track-B activation gates (all required):
- Required artifacts:
  - Section-4B calibrated budget/noise artifacts,
  - selected stability-gain source artifact (from Section-6B/7B),
  - SCI input summary artifact with provenance hashes.
- Required threshold status:
  - `noise_floor_classification.calibration_status=calibrated`,
  - any SCI-specific threshold family (if introduced) `calibration_status=calibrated`.
- If any gate is missing:
  - emit `SCI=insufficient` with explicit missing dependencies.

### **8A) Skeleton/Fail-Closed (Now)**

- [x] Select provisional primary stability-gain metric id (documented but non-promoting until calibrated).
- [x] Select provisional budget-cost proxy id/status.
- [x] Emit SCI skeleton fields in basin cards and summaries:
  - `SCI=insufficient`,
  - explicit `missing_assets` and dependency links.
- [x] Add explicit non-optimization note:
  - SCI is descriptive coupling, not objective/fitness/optimization measure.

**Acceptance (8A)**
- SCI contract fields are present everywhere required and remain non-promoting.

### Section-8A SCI Skeleton Evidence Addendum (2026-03-04, S36)

- Implemented Section-8A script:
  - `experiments/scripts/v20_section8a_sci_skeleton.py`
  - command:
    - `build-skeleton`.
  - emitted artifacts:
    - `sci_skeleton_v0.json`,
    - `sci_cross_landscape_summary_v0.json`.
- Implemented Section-8A tests:
  - `tests/test_v20_section8a_sci_skeleton.py`
  - coverage:
    - deterministic fail-closed SCI skeleton emission with schema-complete contract fields (`sci_definition_id`, formula, epsilon policy),
    - hostile guard: reject numeric SCI value when `sci_status != computed`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py`
    - result: `60 passed`.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04`
    - result:
      - `record_count=4`,
      - `sci_status=insufficient`,
      - provisional metric/proxy ids recorded (`ReturnProb`, `post_core_pre_closure.C_mass`),
      - SCI rows remain non-promoting (`sci_value=null`) with explicit missing dependencies.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_skeleton_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_cross_landscape_summary_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_skeleton_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_cross_landscape_summary_v0.json --out outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_skeleton_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_cross_landscape_summary_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in SCI artifacts:
    - threshold-policy presence/expected-id checks,
    - SCI field presence in basin cards,
    - fail-closed non-promoting SCI checks,
    - non-optimization-note checks,
    - explore-boundary checks.
  - Section-12 watchlist emitted in SCI artifacts:
    - `missing_noise_floor_calibration`,
    - `missing_stability_gain_assets`,
    - `forward_replay_determinism_insufficient`,
    - `low_support_clusters`,
    - `narrative_overreach`.

### Section-8A SCI Semantic Canonicalization Addendum (2026-03-04, S37)

- Scope:
  - cosmetic semantic tightening only; keep `sci_status=insufficient` and canonicalize unresolved source SCI values to `null`.
- Code/test updates:
  - `experiments/scripts/v20_section8a_sci_skeleton.py`
    - canonicalization rule added:
      - if `source_card_sci_status != computed`, emit `source_card_sci_value=null`.
  - `tests/test_v20_section8a_sci_skeleton.py`
    - updated assertion to require `source_card_sci_value is None` under unresolved status.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py`
    - result: `60 passed`.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2`
    - result: `record_count=4`, `sci_status=insufficient`, unresolved rows now emit `source_card_sci_value=null`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_skeleton_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_skeleton_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --out outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_skeleton_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
- Section-11/12 usage (mandatory reference):
  - unchanged hard checks/watchlist surfaces remain emitted in both SCI artifacts; canonicalization does not relax non-promoting behavior.

### Section-8A Cost-Side Unblock Addendum (2026-03-04, S47)

- Patched Section-8A missing-asset aggregation to be calibration-aware:
  - when `noise_floor_calibration_status=calibrated` and budget proxy is resolved, remove stale cost-side blockers:
    - `missing_noise_floor_calibration`,
    - `missing_calibrated_budget_cost_artifact`.
- Reran Section-8A against Section-4B enabled artifacts and Section-7B summary:
  - output root:
    - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5`.
- Resulting SCI status remains non-promoting (`insufficient`) as intended, but blocker surface is now accurate:
  - `missing_noise_floor_calibration=ok` in watchlist,
  - per-record `missing_calibrated_budget_cost_artifact` removed,
  - remaining dominant blocker:
    - `missing_calibrated_stability_gain_artifact`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py`
    - result: pass.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5`
    - result: `record_count=4`, `sci_status=insufficient`, cost-side missing assets collapsed where eligible.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5 ... --out outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/sci_skeleton_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/sci_cross_landscape_summary_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/v20_output_manifest.json`

### Section-8A/8B Stability-Gain Enablement Addendum (2026-03-05, S49)

- Extended Section-8A SCI builder to consume calibrated stability-gain artifacts and redistribution ledger:
  - `experiments/scripts/v20_section8a_sci_skeleton.py`
  - new optional inputs:
    - `--stability-gain-summary`,
    - `--redistribution-ledger`.
- Track-B enablement result under v5 thresholds:
  - output root:
    - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1`,
  - summary status:
    - `sci_status=partial_computed`,
    - `global_sci_status_counts.complete=1`,
    - `global_sci_status_counts.insufficient=3`,
  - computed row:
    - `cell-1-nx512/gic_1` now emits computed SCI with non-null `sci_value` (legacy token `complete` in early Track-B artifacts; normalized to `computed` in S59).
- Stability-side blocker retirement in SCI summary:
  - removed:
    - `missing_calibrated_stability_gain_artifact`,
  - retained:
    - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
    - `uncalibrated_threshold_family:tension_buildup_detection`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py`
    - result: pass.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1`
    - result: SCI summary emitted with partial computed status and per-record cost-noise qualification flags.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1 ... --out outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_skeleton_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/v20_output_manifest.json`

### Section-8A Row-Level Provenance Pointers Addendum (2026-03-05, S51)

- Added per-row SCI provenance pointers in Section-8A output rows:
  - `stability_gain_source_ref`,
  - `cost_source_ref`,
  - existing `sci_definition_id` retained.
- Implementation:
  - `experiments/scripts/v20_section8a_sci_skeleton.py`
  - row-level refs now point to specific upstream artifact + row key:
    - `.../v20_stability_gain_calibration_report_v1.json#stability_gain_records[landscape/gic]`,
    - `.../redistribution_ledger_v1.json#records[landscape/gic]`.
- Regression coverage:
  - `tests/test_v20_section8a_sci_skeleton.py`
  - computed-row assertions now require both per-row refs and `sci_definition_id`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
    - result: `7 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
    - result: `16 passed`.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2`
    - result: `sci_status=partial_computed`; computed row now includes explicit per-row source refs.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2 ... --out outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_skeleton_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json`
  - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/v20_output_manifest.json`

### **8B) Calibrated/Enabled (Later)**

- [x] Select frozen stability-gain metric policy id/version.
- [x] Select frozen budget-cost proxy policy id/version.
- [x] Compute `SCI = StabilityGain / (BudgetCost + epsilon)` per GIC.
- [x] Add SCI to basin cards and cross-landscape summaries.

**Acceptance (8B)**
- SCI output includes formula inputs, sensitivity notes, and non-optimization label with calibrated provenance.

### Section-8B SCI Enabled Closeout Addendum (2026-03-05, S58)

- Implemented explicit Section-8B enabled mode in SCI script:
  - `experiments/scripts/v20_section8a_sci_skeleton.py`
  - new command:
    - `build-enabled`.
  - new enabled artifacts:
    - `sci_v1.json`,
    - `sci_cross_landscape_summary_v1.json`,
    - `basin_cards_with_sci_v1.json`.
- Enabled-mode contract behavior:
  - consumes calibrated stability-gain summary (`v20_stability_gain_calibration_report_v1.json`) + noise-qualified redistribution ledger (`redistribution_ledger_v1.json`),
  - computes SCI rows when both stability + cost inputs are present,
  - preserves non-optimization label and row-level provenance refs in basin-card SCI blocks,
  - emits explicit low-confidence watchlist marker when SCI is computed with `cost_noise_qualification=below_noise` under `compute_with_flag` policy.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: `11 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10a_interim_closeout.py`
    - result: `21 passed`.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --out-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1`
    - result:
      - `status=ok`,
      - `record_count=4`,
      - `computed_row_count=1`,
      - `sci_status=partial_computed`,
      - computed row present for high-support `cell-1-nx512/gic_1`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1 ... --out outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
  - compatibility propagation check:
    - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/basin_cards_with_sci_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r8`
    - result: `status=ok`; Section-9A consumes SCI-v1 + basin-cards-with-SCI without schema drift.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/sci_v1.json`
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/sci_cross_landscape_summary_v1.json`
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/basin_cards_with_sci_v1.json`
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks in `sci_v1`:
    - calibrated-input presence checks,
    - computed-row numeric SCI check,
    - non-optimization note check,
    - explore-boundary check.
- Section-12 watchlist in `sci_v1`/summary:
  - `cost_below_noise_computed=warn` (soft-lens policy),
  - `missing_noise_floor_calibration=ok`,
  - `missing_stability_gain_assets=ok`,
  - `narrative_overreach=ok`.

### Section-8B Consistency Cleanup Addendum (2026-03-05, S59)

- Follow-up objective:
  - remove enabled-mode vocabulary/check drift flagged in review:
    - normalize row-level SCI status to `computed|insufficient`,
    - replace legacy non-promoting SCI hard check with enabled-mode prerequisite/provenance checks.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: `11 passed`.
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --out-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`
    - result:
      - `status=ok`,
      - `sci_status=partial_computed`,
      - computed row `cell-1-nx512/gic_1` uses `sci_status=computed`,
      - enabled Section-11 checks pass (`status_vocabulary_hard_check_pass=true`, `enabled_prereq_gate_hard_check_pass=true`, `computed_rows_have_provenance_hard_check_pass=true`).
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/basin_cards_with_sci_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r9`
    - result: `status=ok`; Section-9A row-level SCI fields consume `computed` vocabulary from SCI-v1 without fallback drift.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r9 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_v1.json`
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json`
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/basin_cards_with_sci_v1.json`
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/v20_output_manifest.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/v20_output_manifest.json`

---

## **9) Cross-Landscape Synthesis**

Execution tracks:
- Track A (available-assets synthesis): summarize currently available artifacts with explicit insufficiency blocks.
- Track B (full synthesis): include perturb/noise-floor/SCI calibrated outputs when present.

Track-B activation gates (all required):
- Required artifacts:
  - Section-4B, 6B, 7B, and 8B artifacts present and version-pinned.
- Required threshold status:
  - all threshold families consumed by included promoted fields are `calibration_status=calibrated`.
- If any gate is missing:
  - keep unresolved cells `insufficient` and suppress promoted cross-landscape narratives for that slice.

### **9A) Skeleton/Available-Assets (Now)**

- [x] Generate per-landscape summary package from available artifacts:
  - GIC inventory, occupancy, stability, typology + guardrail statuses.
- [x] Generate cross-landscape typology recurrence package (available-assets subset).
- [x] Emit conditional RB effect table skeleton:
  - unresolved cells marked `insufficient` where perturb/noise-floor assets are absent.
- [x] Add model diagnostics status block (if predictive fits are absent, emit `insufficient` + reason).

**Acceptance (9A)**
- Summary package is deterministic, conditional, and explicit about missing assets; no global monotone RB claim.

### Section-9A Synthesis Skeleton Evidence Addendum (2026-03-04, S38)

- Implemented Section-9A script:
  - `experiments/scripts/v20_section9a_synthesis.py`
  - command:
    - `build-skeleton`.
  - emitted artifacts:
    - `section9a_landscape_summary_package_v0.json`,
    - `section9a_typology_recurrence_package_v0.json`,
    - `section9a_conditional_rb_effect_table_v0.json`,
    - `section9a_model_diagnostics_status_v0.json`,
    - `section9a_synthesis_summary_v0.json`.
- Implemented Section-9A tests:
  - `tests/test_v20_section9a_synthesis.py`
  - coverage:
    - deterministic available-assets synthesis package generation from Sections 2/4A/5A/7A/8A,
    - fail-closed conditional RB table (`insufficient` + null deltas),
    - no-global-monotone-RB suppression hard check,
    - threshold-policy expected-id mismatch hard fail.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
    - result: `62 passed`.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r3`
    - result:
      - `gic_record_count=4`,
      - `conditional_verdict=insufficient`,
      - `global_monotone_rb_claim_suppressed=true`,
      - conditional RB table preserves threshold metric order (`ReturnProb`, `SparkRate`, `ReturnTime`).
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r3 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_landscape_summary_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_typology_recurrence_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_conditional_rb_effect_table_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_model_diagnostics_status_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_typology_recurrence_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_model_diagnostics_status_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in Section-9A summary/conditional artifacts:
    - threshold-policy presence/expected-id checks,
    - conditional RB fail-closed checks,
    - global monotone RB suppression checks,
    - explore-boundary checks.
- Section-12 watchlist emitted in Section-9A synthesis summary:
  - `missing_noise_floor_calibration`,
  - `missing_perturb_assets`,
  - `model_overfit_risk`,
  - `quantile_degenerate`,
  - `low_support_clusters`,
  - `narrative_overreach`.

### Section-9A Post-4B Refresh Addendum (2026-03-04, S47)

- Patched Section-9A conditional RB blocker assembly:
  - `missing_artifact:budget_noise_floor_v1` is now only emitted when noise-floor calibration is actually missing (`noise_floor_calibration_status != calibrated`).
- Reran Section-9A with updated inputs:
  - threshold bundle v4,
  - Section-4B enabled `redistribution_ledger_v1`,
  - refreshed Section-5A cards (`-r2`),
  - refreshed Section-8A summary (`-r5`),
  - Section-7B summary (`-r5`) to avoid legacy Track-A blocker carryover.
- Output root:
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6`.
- Result:
  - summary remains fail-closed where expected (`conditional_verdict=insufficient`),
  - noise-floor blocker correctly dropped from `track_b_blockers`,
  - current primary blockers are now tighter:
    - `missing_artifact:directionality_delta_payload_v1`,
    - `missing_artifact:perturb_results_v1`,
    - `missing_calibrated_stability_gain_artifact`,
    - `no_lane_labels_in_gic_assignments`,
    - model/LOO artifacts.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: pass.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r6`
    - result: refreshed synthesis summary and packages emitted with corrected blocker map.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r6 ... --out outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_typology_recurrence_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_model_diagnostics_status_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/v20_output_manifest.json`

### Section-9A Section-7B Blocker-Key Alignment Addendum (2026-03-04, S48)

- Patched Section-9A blocker ingestion to read both:
  - `track_b_blockers` (legacy Section-7A skeleton),
  - `track_b_blockers_remaining` (Section-7B populated summary).
- Removed stale hardcoded perturb blockers from conditional RB missing-asset assembly:
  - `missing_artifact:perturb_results_v1`,
  - `missing_artifact:directionality_delta_payload_v1`
  are now emitted only when genuinely absent in upstream blocker payloads.
- Watchlist tightening:
  - `missing_perturb_assets` now keys off perturb-specific blocker detection rather than any non-empty Section-7 blocker list.
- Verification:
  - added test `test_section9a_consumes_section7b_remaining_blockers_without_stale_perturb_missing`,
  - full Paper-20 suite passes after patch (`77 passed`).
- Reran Section-9A in new immutable root:
  - `outputs/v20-gic-section9a-synthesis-2026-03-04-r8`,
  - output manifest:
    - `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/v20_output_manifest.json`.
- Resulting blocker map now reflects real post-S48 state:
  - retained:
    - `missing_calibrated_stability_gain_artifact`,
    - `no_lane_labels_in_gic_assignments`,
    - `uncalibrated_threshold_family:tension_buildup_detection`,
    - model diagnostics artifacts (`predictive`, `loo`),
  - removed stale perturb-asset blocker warnings.

### Section-9A Stability-Gain Blocker Retirement Addendum (2026-03-05, S49)

- Patched Section-9A SCI status propagation:
  - `experiments/scripts/v20_section9a_synthesis.py` now prefers SCI-summary status when basin-card SCI remains skeleton `insufficient`.
- Reran Section-9A with v5 threshold bundle and S49 SCI summary:
  - output root:
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1`.
- Result:
  - `missing_calibrated_stability_gain_artifact` removed from synthesis blockers,
  - conditional table now reflects SCI completion where eligible while preserving fail-closed behavior for unresolved lanes/metrics.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
    - result: pass.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r1`
    - result: synthesis packages emitted with updated blocker map.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r1 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_typology_recurrence_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_model_diagnostics_status_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/v20_output_manifest.json`

### Section-9A Row-Level Missing-Asset Normalization Addendum (2026-03-05, S50)

- Patched Section-9A landscape-row assembly:
  - `experiments/scripts/v20_section9a_synthesis.py`
  - behavior change:
    - when an SCI summary row exists for `(landscape_id, gic_id)`, row-level `missing_assets` now uses SCI-row `missing_assets` as authoritative (even when empty),
    - stale basin-card Track-A missing tokens are no longer reintroduced into 9A row payloads.
- Added regression assertions:
  - `tests/test_v20_section9a_synthesis.py`
  - updated `test_section9a_prefers_sci_summary_status_when_card_is_insufficient` to verify stale blockers are not present in computed-row missing-assets.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
    - result: `4 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
    - result: `16 passed`.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r2`
    - result: row-level missing-assets are now aligned with effective SCI status and no stale stability/calibrated-budget tokens are carried into computed rows.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r2 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_typology_recurrence_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_model_diagnostics_status_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/v20_output_manifest.json`

### Section-9A Acceptance Recheck Refresh (2026-03-05, S51)

- Reran Section-9A against Section-8A provenance-refreshed summary:
  - output root:
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3`.
- Acceptance checks (requested audit):
  - `section9a_synthesis_summary_v0.json`:
    - global blockers remain correct and unchanged from S50:
      - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
      - `no_lane_labels_in_gic_assignments`,
      - `uncalibrated_threshold_family:tension_buildup_detection`,
      - model artifacts (`predictive`, `loo`).
  - `section9a_landscape_summary_package_v0.json`:
    - for `cell-1-nx512/gic_1`, stale `missing_stability_gain_artifact` is absent,
    - still-insufficient rows retain explicit blockers.
  - regression:
    - maintained (`16 passed` targeted bundle).
- Verification commands and outcomes:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r3`
    - result: synthesis packages emitted with normalized row-level missing-assets and unchanged global blocker map.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r3 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_typology_recurrence_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_model_diagnostics_status_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/v20_output_manifest.json`

### Section-9A Lane-Join Blocker Retirement Addendum (2026-03-05, S52)

- Reran Section-9A against the lane-join-enabled Section-4B/8A surfaces:
  - output root:
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r4`.
- Blocker map update:
  - removed:
    - `no_lane_labels_in_gic_assignments`,
  - retained:
    - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
    - `uncalibrated_threshold_family:tension_buildup_detection`,
    - `missing_artifact:predictive_model_metrics_v1`,
    - `missing_artifact:loo_model_metrics_v1`.
- Row-level consistency:
  - `cell-1-nx512/gic_1` remains SCI-computed (legacy token `complete` in then-current artifact generation),
  - row missing-assets no longer include lane-label blockers.

### **9B) Enriched/Calibrated (Later)**

- [x] Extend per-landscape summary package:
  - spark metrics, SCI, noise-qualified redistribution.
- [x] Extend cross-landscape recurrence package with perturb/noise-floor-enabled comparisons.
- [x] Fill conditional RB effect table by landscape, GIC, perturb family, epsilon.
- [x] Add model diagnostics summary (if predictive fits are reported):
  - in-sample metrics,
  - LOO metrics (authoritative),
  - explicit generalization verdict (`model_generalization_ok`).

**Acceptance (9B)**
- Summary package supports conditional claims with calibrated-enough evidence where available.

### Section-9B Predictive + LOO Artifacts Addendum (2026-03-05, S54)

- Implemented Section-9B script:
  - `experiments/scripts/v20_section9b_predictive_loo.py`
  - command:
    - `build-model-artifacts`.
  - emitted artifacts:
    - `predictive_model_metrics_v1.json`,
    - `loo_model_metrics_v1.json`,
    - `section9b_model_diagnostics_summary_v1.json`.
- Extended Section-9A model diagnostics ingestion:
  - `experiments/scripts/v20_section9a_synthesis.py`
  - new optional inputs:
    - `--predictive-model-metrics`,
    - `--loo-model-metrics`.
  - behavior:
    - consumes 9B artifacts when supplied,
    - model diagnostics status can become `complete` while keeping `model_generalization_ok=insufficient` when `model_generalization_thresholds` remains uncalibrated,
    - emits explicit blocker token:
      - `uncalibrated_threshold_family:model_generalization_thresholds`.

### Section-9B Cross-Landscape Recurrence Enrichment Addendum (2026-03-05, S66)

- Extended Section-9A typology recurrence payload to include perturb/noise-floor-enabled comparison blocks per typology tag:
  - `perturb_noisefloor_comparisons.directionality_counts`,
  - `perturb_noisefloor_comparisons.redistribution_above_noise_counts`,
  - `perturb_noisefloor_comparisons.leakage_classification_counts`,
  - `perturb_noisefloor_comparisons.sci_status_counts`,
  - `perturb_noisefloor_comparisons.landscape_comparisons[*]` (per-landscape count breakdowns).
- Added recurrence-level Section-11 hard check:
  - `perturb_noisefloor_comparison_fields_present_hard_check_pass`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
    - result: `6 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
    - result: `12 passed`.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r13 --expected-threshold-policy-id v20_thresholds_v20b_v5`
    - result:
      - `status=ok`,
      - `conditional_verdict=partial_computed`,
      - enriched recurrence package emitted.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r13 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/v20_output_manifest.json`
    - result: `status=ok`.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_typology_recurrence_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/v20_output_manifest.json`
- Added tests:
  - `tests/test_v20_section9b_predictive_loo.py`
  - `tests/test_v20_section9a_synthesis.py` (9B ingestion path)
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9b_predictive_loo.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section7b_populated.py`
    - result: `16 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10a_interim_closeout.py`
    - result: `84 passed in 0.93s`.
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1`
    - result:
      - `n_predictive_rows_computed=1`,
      - `n_loo_rows_computed=1`,
      - `calibration_status=insufficient` (non-promoting).
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_skeleton_v0.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r6`
    - result:
      - `section9a_model_diagnostics_status_v0.status=complete`,
      - `model_generalization_ok=insufficient`,
      - blocker carried as `uncalibrated_threshold_family:model_generalization_thresholds`.
  - output manifests emitted:
    - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/v20_output_manifest.json`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/v20_output_manifest.json`.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/predictive_model_metrics_v1.json`
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/loo_model_metrics_v1.json`
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/section9b_model_diagnostics_summary_v1.json`
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/v20_output_manifest.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/section9a_model_diagnostics_status_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/v20_output_manifest.json`

### Section-9B/9A Completeness-Separation Hardening Addendum (2026-03-05, S55)

- Hardened Section-9A model diagnostics semantics to separate:
  - artifact completeness (`predictive_artifacts_present`, `loo_artifacts_present`, `diagnostics_artifact_completeness`),
  - policy completeness (`policy_completeness`, `model_generalization_calibration_status`).
- Hardened Section-9B determinism/provenance metadata:
  - `loo_split_policy_id=v20_loo_leave_one_run_out_per_gic_v1`,
  - `ordering_policy_id=v20_predictive_row_sort_delta_lane_epsilon_runid_v1`,
  - `randomness_policy_id=v20_predictive_no_rng_v1`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9b_predictive_loo.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: `9 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10a_interim_closeout.py`
    - result: `84 passed in 0.92s`.
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts ... --out-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2`
    - result: `n_predictive_rows_computed=1`, `n_loo_rows_computed=1`, deterministic split/order/randomness ids emitted.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton ... --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r7`
    - result:
      - `model_diagnostics_status=complete`,
      - `model_diagnostics_artifact_completeness=complete`,
      - `model_diagnostics_policy_completeness=insufficient`,
      - blocker remains `uncalibrated_threshold_family:model_generalization_thresholds` (no stale predictive/LOO missing-asset leakage).

### Section-9B Final Refresh/Closeout Addendum (2026-03-05, S61)

- Final refresh executed against latest enabled upstream surfaces:
  - 5B enabled basin cards:
    - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json`,
  - 7B populated:
    - `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json`,
  - 8B enabled SCI:
    - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json`,
  - latest 4B ledger:
    - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`.
- Verification commands and outcomes:
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3`
    - result:
      - `status=ok`,
      - `n_predictive_rows_computed=1`,
      - `n_loo_rows_computed=1`,
      - `track_b_blockers=["uncalibrated_threshold_family:model_generalization_thresholds"]`.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r10`
    - result:
      - `status=ok`,
      - model diagnostics remain `artifact_completeness=complete`, `policy_completeness=insufficient`,
      - `track_b_blockers` remain only:
        - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
        - `uncalibrated_threshold_family:model_generalization_thresholds`,
        - `uncalibrated_threshold_family:tension_buildup_detection`.
  - manifests:
    - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/v20_output_manifest.json`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/v20_output_manifest.json`.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json`
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json`
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/section9b_model_diagnostics_summary_v1.json`
  - `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/v20_output_manifest.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/v20_output_manifest.json`
- Closeout interpretation:
  - remaining `insufficient` blocks are substantive (support/calibration-limited), not pipeline-missing-asset blockers.

### Section-9B Conditional Table Enablement Addendum (2026-03-05, S62)

- Upgraded Section-9A conditional RB effect payload from all-insufficient skeleton rows to mixed computed/insufficient rows under enabled inputs:
  - `experiments/scripts/v20_section9a_synthesis.py`
  - computed row source:
    - `basin_cards_v1.json` `perturb_and_return.cells` (`delta_type x epsilon_label x lane`),
    - metric: `return_distance_l1` (`rb_on`, `rb_off`, `delta_rb_on_minus_rb_off`).
- Added row-level context propagation into conditional rows:
  - `directionality_confirmed`,
  - `redistribution_above_noise`,
  - `leakage_classification`,
  - `sci_status`, `sci_value`, `sci_low_confidence_reason`.
- Added enabled-mode Section-11 check:
  - `conditional_rb_consistency_hard_check_pass` (computed rows require numeric RB_on/RB_off/delta; insufficient rows require null delta).
- Preserved fail-closed behavior for unresolved families/metrics:
  - unresolved primary-metric rows remain `insufficient` with explicit reasons/assets.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
    - result: `6 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
    - result: `17 passed`.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r11`
    - result:
      - `status=ok`,
      - `conditional_verdict=partial_computed`,
      - `record_count=10`,
      - `n_computed_records=6`,
      - `n_insufficient_records=4`,
      - global monotone RB suppression retained.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r11 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/v20_output_manifest.json`
- Closeout interpretation:
  - 9B synthesis now has computed conditional cells (not all insufficient) while unresolved slices remain explicit (`insufficient_bin_support_for_condition_epsilon_history_interaction`, `uncalibrated_threshold_family:model_generalization_thresholds`, `uncalibrated_threshold_family:tension_buildup_detection`).

### Section-9B Consistency Hardening Addendum (2026-03-05, S63)

- Hardened Section-9A conditional table consistency checks and sign semantics:
  - `experiments/scripts/v20_section9a_synthesis.py`
  - added/locked:
    - `rb_effect_sign_convention = delta_rb_on_minus_rb_off = rb_on - rb_off`,
    - `stability_gain_sign_convention = rb_off - rb_on` (positive means RB_on improvement for `return_distance_l1`),
    - per-computed-row companion field:
      - `stability_gain_rb_off_minus_rb_on`.
- Extended Section-11 hard checks in conditional payload:
  - `computed_rows_unique_key_hard_check_pass`,
  - `computed_rows_match_paired_cells_hard_check_pass`,
  - `no_mixed_device_source_hard_check_pass`,
  - while keeping existing `conditional_rb_consistency_hard_check_pass`.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9b_predictive_loo.py`
    - result: `17 passed`.
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r12`
    - result:
      - `status=ok`,
      - `conditional_verdict=partial_computed`,
      - `n_computed_records=6`,
      - `n_insufficient_records=4`,
      - all added consistency checks `true`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r12 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/section9a_conditional_rb_effect_table_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/v20_output_manifest.json`

### **9C) Adaptive dt-Collapse Coupling Branch (Explore-Only, Non-Promoting)**

Execution intent:
- transform dt-collapse observations into deterministic, falsifiable coupling/locality diagnostics against anchor-policy-sensitive perturb outcomes.
- preserve fail-closed semantics and non-promoting spark/tension language.

- [x] Emit dt-collapse artifacts for target packets/ranges using authoritative source precedence:
  - `dt_collapse_rows_v1.json`,
  - `dt_collapse_summary_v1.json`.
- [x] Record dt source authority in every row/report:
  - `dt_source_kind`,
  - `dt_source_authoritative` (or equivalent boolean),
  - degraded fallback semantics when `telemetry.jsonl` fallback is used.
- [x] Enforce fail-closed degraded classification behavior:
  - `classification_degraded_due_to_missing_surfaces`,
  - explicit `missing_fields` for unresolved corroborating surfaces.
- [x] Emit deterministic context-join artifact:
  - `anchor_sensitivity_dt_context_comparison_v1.json`.
- [x] Emit deterministic coupling/locality derived report:
  - `anchor_sensitivity_dt_coupling_report_v1.json`.
- [x] Include pinned coupling/locality statistics in derived report:
  - per-packet/per-epsilon dt severity stats,
  - `DeltaDelta` summary stats,
  - Spearman coupling across epsilon slices,
  - anchor locality overlap / distance summaries.
- [x] Emit RC interpretation qualifiers per report row (fail-closed when unavailable):
  - `curvature_support_state`,
  - `boundary_state`,
  - `anchor_basin_quality_state`,
  - `boundary_magnitude_missing` where boundary ceiling saturates.
- [x] Enforce three-level spark terminology lock in report semantics:
  - formal paper spark,
  - simulator spark proxy,
  - Paper-20 phenomenology spark/tension language.

**Acceptance (9C)**
- Coupling/locality report is deterministic, manifest-backed, and fail-closed.
- Row/report-level dt source authority fields are present; fallback usage is explicitly degraded.
- Report language remains non-promoting without switch-edge evidence and preserves three-level spark terminology distinctions.

### Section-9C dt-Collapse Coupling/Locality Enablement Addendum (2026-03-06, S81)

- Implemented derived coupling/locality report script:
  - `experiments/scripts/v20_dt_collapse_coupling.py`
  - command:
    - `build-report`.
- Added dedicated test coverage:
  - `tests/test_v20_dt_collapse_coupling.py`
  - coverage:
    - row/report source-authority fields (`dt_source_kind`, `dt_source_authoritative`),
    - degraded fallback semantics under non-authoritative source kinds,
    - fail-closed status for missing coupling inputs,
    - three-level spark semantics lock presence,
    - deterministic payload hash stability across reruns.
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_lens.py`
    - result: `6 passed`.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-window-half-width-steps 100 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1`
    - result:
      - report emitted with `schema_id=anchor_sensitivity_dt_coupling_report_v1`,
      - Section-11 checks pass:
        - `dt_source_authority_fields_present_hard_check_pass=true`,
        - `three_level_spark_semantics_lock_present_hard_check_pass=true`,
      - Section-12 watchlist:
        - `dt_source_fallback_used=ok`,
        - `no_switch_events_regime=warn` (expected).
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/v20_output_manifest.json`
  - `tests/test_v20_dt_collapse_coupling.py`

### Section-9C Anchor-Locality Interval Enrichment Addendum (2026-03-06, S82)

- Implemented context-artifact interval/locality enrichment script:
  - `experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py`
  - command:
    - `enrich-context`.
- Added dedicated test coverage:
  - `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`
  - coverage:
    - explicit per-run dip intervals emitted in context packet payload,
    - per-epsilon `anchor_locality` block emitted with deterministic overlap/distance summaries,
    - authoritative dt source capture per run (`dt_source_kind`, `dt_source_authoritative`).
- Updated coupling consumer to use explicit locality surfaces when present:
  - `experiments/scripts/v20_dt_collapse_coupling.py`
  - behavior:
    - `anchor_locality_overlap_fraction` and `anchor_locality_band_center_distance_median` populated from context `anchor_locality`,
    - `missing_anchor_locality_band_intervals` emitted only when locality block is truly absent/not computed.
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_lens.py`
    - result: `7 passed`.
  - `./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py enrich-context --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-reference-step 1 --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3`
    - result: enriched context artifact emitted with per-run interval surfaces and per-epsilon anchor-locality summaries.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2`
    - result:
      - locality fields now populated from context artifact,
      - Section-12 watchlist moved to `anchor_locality_inputs_missing=ok`.
  - manifests:
    - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/v20_output_manifest.json`,
    - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/v20_output_manifest.json`.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/v20_output_manifest.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/anchor_sensitivity_dt_coupling_report_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/v20_output_manifest.json`
  - `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`

Interpretation addendum (S82):
- S82 is a material refinement over S81: locality moved from coarse/missing-contract state to explicit interval-backed computation.
- Paper-20A Section-9C can now be treated as closed with both coupling and locality populated from deterministic, hook-stream-authoritative interval surfaces.
- Branch state remains explore-only/non-promoting and preserves three-level spark semantics separation.
- Main remaining interpretive ceiling in this branch is boundary magnitude saturation (`boundary_magnitude_missing`), not locality coverage.

### Section-9C Boundary-Magnitude Sidecar Resolution Addendum (2026-03-06, S83)

- Implemented boundary-magnitude sidecar derivation in context enrichment:
  - `experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py`
  - new per-epsilon block:
    - `boundary_magnitude` with:
      - `status`,
      - `primary_metric_id`,
      - `primary_magnitude`,
      - per-delta and summary witnesses (`rb_contrast_abs`, `micro_variance`).
- Updated coupling consumer to use boundary magnitude in qualifier state resolution:
  - `experiments/scripts/v20_dt_collapse_coupling.py`
  - behavior:
    - consumes explicit `boundary_magnitude` when present,
    - falls back fail-closed to `boundary_sensitive_by_delta.rb_contrast_abs` derivation when explicit block is absent,
    - emits row fields:
      - `boundary_magnitude`,
      - `boundary_magnitude_metric`,
      - `boundary_magnitude_basis`,
      - `boundary_state=present_resolved` when magnitude is available.
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_lens.py`
    - result: `7 passed`.
  - `./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py enrich-context --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-reference-step 1 --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4`
    - result: enriched context emitted with `boundary_magnitude` sidecar per epsilon.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3`
    - result:
      - boundary qualifier ceiling resolved in this branch run:
        - `boundary_magnitude_saturated=ok`,
        - `boundary_missing_rows=0`,
        - row-level `boundary_state=present_resolved`.
  - manifests:
    - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/v20_output_manifest.json`,
    - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/v20_output_manifest.json`.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/v20_output_manifest.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/v20_output_manifest.json`
  - `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`
  - `tests/test_v20_dt_collapse_coupling.py`

Interpretation addendum (S83):
- The remaining Section-9C ceiling identified in S82 (`boundary_magnitude_missing`) is resolved for the S83 evidence roots.
- Section-9C now reports explicit source-authority, locality, and boundary-magnitude companion surfaces in one deterministic/fail-closed branch while preserving non-promoting spark/tension discipline.

### Section-9C Compact Phenomenology Synthesis Note Addendum (2026-03-06, S84)

- Implemented compact synthesis-note generator:
  - `experiments/scripts/v20_dt_collapse_phenomenology_synthesis.py`
  - command:
    - `build-note`.
- Added dedicated tests:
  - `tests/test_v20_dt_collapse_phenomenology_synthesis.py`
  - coverage:
    - cell rollup (`cell-1` vs `cell-4`) and no-switch ceiling composition from coupling packet summaries,
    - pair-summary transfer (`dt_ratio_diff_median`, `directionality_delta_diff_median`, coupling Spearman diffs),
    - fail-fast behavior when required packet/pair surfaces are missing.
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py`
    - result: `9 passed`.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_phenomenology_synthesis.py build-note --context-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1`
    - result:
      - synthesis artifacts emitted:
        - `dt_collapse_phenomenology_synthesis_note_v1.json`,
        - `dt_collapse_phenomenology_synthesis_note_v1.md`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md`
  - `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`
  - `tests/test_v20_dt_collapse_phenomenology_synthesis.py`

Interpretation addendum (S84):
- The proposed next-thread compact synthesis handoff is now implemented as a deterministic, manifest-backed artifact package.
- The note preserves non-promoting semantics and explicitly carries the four required sections:
  - dt-collapse interpretation in P20 terms,
  - `cell-1` vs `cell-4` contrast,
  - anchor-phase coupling under resolved locality/boundary context,
  - no-switch/non-promotion ceiling.

### Section-9C Hypothesis Assessment Addendum (2026-03-06, S85)

- Implemented deterministic H0/H1 candidate assessment over 9C anchor-pair summaries:
  - `experiments/scripts/v20_dt_collapse_hypothesis_assessment.py`
  - command:
    - `build-report`.
- Added dedicated tests:
  - `tests/test_v20_dt_collapse_hypothesis_assessment.py`
  - coverage:
    - H1 vs H0/mixed candidate tagging from pinned thresholds,
    - fail-closed insufficient behavior on missing pair inputs,
    - non-promotion ceiling propagation.
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py`
    - result: `11 passed`.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_assessment.py build-report --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1`
    - result:
      - `dt_collapse_hypothesis_assessment_v1.json` + `.md` emitted.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/v20_output_manifest.json`
  - `tests/test_v20_dt_collapse_hypothesis_assessment.py`

Interpretation addendum (S85):
- Candidate-level hypothesis output is now explicit and deterministic:
  - `cell-4 anchor shift 400->500` tags as `H1_collapse_adjacent_coupling_candidate`,
  - `cell-1 anchor shift 500->600` tags as `H0_generic_stiffness_or_mixed_candidate`,
  - both remain non-promoting under `no_switch_events_regime=warn`.

### Section-9C Hypothesis Threshold-Robustness Sanity Addendum (2026-03-06, S86)

- Executed modest-neighborhood threshold robustness sweep over S85 assessment policy:
  - grid:
    - `min_computed_epsilon_count in {2,3}`,
    - `min_abs_spearman_diff in {0.6,0.7,0.8}`,
    - `min_abs_dt_ratio_diff_median in {0.4,0.5,0.6}`,
    - `min_abs_directionality_diff_median in {0.01,0.02,0.03}`.
- Verification command and outcome:
  - one-shot deterministic sweep command over coupling root `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json`,
  - result:
    - `total_combinations=54`,
    - `cell-1 H1 count=0` (remains H0/mixed across all tested settings),
    - `cell-4 H1 count=54` (remains H1-candidate across all tested settings).
- Manifest emitted:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/v20_output_manifest.json`.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/v20_output_manifest.json`

Interpretation addendum (S86):
- S85 pair labels are robust under modest nearby threshold perturbations and may be used as stable policy-conditioned candidate readouts for next-thread comparative phenomenology startup.

### Section-9C Hypothesis Robustness Script Canonicalization Addendum (2026-03-06, S87)

- Replaced S86 one-shot robustness command with reusable script:
  - `experiments/scripts/v20_dt_collapse_hypothesis_robustness.py`
  - command:
    - `build-report`.
- Added dedicated tests:
  - `tests/test_v20_dt_collapse_hypothesis_robustness.py`
  - coverage:
    - stable-label neighborhood case (`cell-1` H0/mixed, `cell-4` H1 candidate),
    - label-flip detection path (`section12_watchlist.label_flip_detected=warn`).
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py tests/test_v20_dt_collapse_hypothesis_robustness.py`
    - result: `13 passed`.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2`
    - result:
      - canonical script-based robustness artifacts emitted (`r2` root).
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/v20_output_manifest.json`
  - `tests/test_v20_dt_collapse_hypothesis_robustness.py`

Interpretation addendum (S87):
- Robustness check is now canonicalized as scripted/manifest-backed machinery; S86 conclusions remain unchanged and reproducibly regenerable from the pinned coupling root.

### Section-9C Pair-Label Generalized Robustness Addendum (2026-03-06, S88)

- Extended robustness script to remove hardcoded pair-label assumptions:
  - `experiments/scripts/v20_dt_collapse_hypothesis_robustness.py`
  - new output surfaces:
    - `pair_label_summary` (per-label stability counts and flip flags),
    - per-row `pair_tags` map keyed by anchor-pair label.
- Retained backward-compatible convenience fields:
  - `cell1_tag`,
  - `cell4_tag`,
  - and prior `sweep_counts` keys.
- Added/updated tests:
  - `tests/test_v20_dt_collapse_hypothesis_robustness.py`
  - coverage:
    - generalized pair-label stability summary in stable case,
    - generalized label-flip detection in flip case.
- Verification commands and outcomes:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py tests/test_v20_dt_collapse_hypothesis_robustness.py`
    - result: `13 passed`.
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3`
    - result: generalized robustness report emitted.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/v20_output_manifest.json`
    - result: manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/v20_output_manifest.json`

Interpretation addendum (S88):
- Robustness machinery is now future-safe for additional anchor-pair labels while preserving current conclusions (`cell-1` stable H0/mixed; `cell-4` stable H1 candidate) and non-promoting/no-switch discipline.

### Section-9C Replication Pre-Registration (S89, before new runs)

Pinned before-run replication rule (no post-hoc goalpost shifts):

1. Minimum new pair families:
- `>= 3` new pair families.

2. Required composition:
- at least `1` cell-family extension pair (new landscape family; S89 target: `cell-0-nx512`),
- at least `1` envelope extension pair (changed perturb envelope on existing families; S89 target: forward horizon `120` on existing `cell-1`/`cell-4` anchor pairs).

3. Pre-registered expected class per pair family:
- `PF-E1` (`cell-1`, `t500 -> t600`, horizon `120`): expected `H0_generic_stiffness_or_mixed_candidate`.
- `PF-E2` (`cell-4`, `t400 -> t500`, horizon `120`): expected `H1_collapse_adjacent_coupling_candidate`.
- `PF-C1` (`cell-0`, `t450 -> t550`, horizon `80`): expected `H0_generic_stiffness_or_mixed_candidate`.

3a. `PF-C1` anchor rationale lock (pre-launch):
- `t450 -> t550` is pinned as a comparability policy, not post-hoc tuning:
  - same anchor spacing as prior canonical pairs (`Delta t = 100`),
  - both anchors are non-terminal and centered in the same mid-trajectory phase window used by existing cell-family packets,
  - intent is to isolate cell-family extension effect while keeping pair geometry comparable.
- policy id:
  - `v20_s89_cell_family_anchor_spacing_match_v1`.

4. Per-family outcome definitions:
- `same_outcome`:
  - S85 central tag matches pre-registered expected class,
  - S88 robustness for that label is stable (`label_flip_detected=false`).
- `mixed`:
  - pair is insufficient/non-evaluable, or
  - robustness shows label flip (`label_flip_detected=true`).
- `contradiction`:
  - central tag is stable but opposite the pre-registered expected class.

5. S89 replication acceptance:
- all 3 pair families evaluable (no insufficient families),
- contradictions = `0`,
- mixed families `<= 1`,
- new-family set contains at least one robust `H1` and at least one robust `H0/mixed`.

6. S89 replication failure:
- any contradiction, or
- mixed families `>= 2`, or
- no class diversity (all robust families in one class only).

### Section-9C S89 Concrete Packet List + Command Plan (Pinned)

Packet families:

1. `PF-E1` envelope extension (existing cell-1 family):
- packet A: `cell-1-nx512`, `t*=500`, `forward_horizon_steps=120`
- packet B: `cell-1-nx512`, `t*=600`, `forward_horizon_steps=120`

2. `PF-E2` envelope extension (existing cell-4 family):
- packet A: `cell-4-nx512`, `t*=400`, `forward_horizon_steps=120`
- packet B: `cell-4-nx512`, `t*=500`, `forward_horizon_steps=120`

3. `PF-C1` cell-family extension (new cell-0 family):
- packet A: `cell-0-nx512`, `t*=450`, `forward_horizon_steps=80`
- packet B: `cell-0-nx512`, `t*=550`, `forward_horizon_steps=80`

Exact command plan (outside-sandbox CUDA pinned):

```bash
# 0) Common inputs
THRESH="outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json"
THRESH_ID="v20_thresholds_v20b_v5"
EPS_ARGS="--epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large"
SEED_ARGS="--variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29"
CUDA_ARGS="--cuda-devices 0,1,2,3"

# 1) Cell-family extension base controls (cell-0)
CUDA_VISIBLE_DEVICES=0,1,2,3 ./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py \
  --run-id v20-gic-cell0-h1spark-controls-700-2026-03-06-r1 \
  --out-root outputs/v20-gic-cell0-h1spark-controls-700-2026-03-06-r1 \
  --steps 700 --nx 512 --ny 512 --dx 0.1 --seeds 1 \
  --init-field outputs/landscapes/cell-0-nx512/init_field.npz \
  --k-iso-eps 1e-9 --domain-mode adaptive --nonlocal-mode on --cuda-devices 0,1,2,3

# 2) S89 feature/clustering/scaffold/replay roots (cell0 + existing cell1/cell4)
./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest \
  --summary-json outputs/v20-gic-cell0-h1spark-controls-700-2026-03-06-r1/s42_readback_persistence_summary_v1.json \
  --summary-json outputs/v20-gic-cell1-h1spark-controls-700-2026-03-05-r1/s42_readback_persistence_summary_v1.json \
  --summary-json outputs/v20-gic-cell4-h1spark-controls-700-2026-03-05-r1/s42_readback_persistence_summary_v1.json \
  --out outputs/v20-gic-s89-section1-contract-2026-03-06-r1/reports/gic_feature_manifest.json

./venv/bin/python experiments/scripts/v20_section2_clustering.py \
  --feature-manifest outputs/v20-gic-s89-section1-contract-2026-03-06-r1/reports/gic_feature_manifest.json \
  --out-dir outputs/v20-gic-s89-section2-clustering-2026-03-06-r1 \
  --k-min 1 --k-max 4 --n-resamples 64 --resample-frac 0.8 --min-cluster-support 3

./venv/bin/python experiments/scripts/v20_section6a_perturb_scaffold.py build-scaffold \
  --feature-manifest outputs/v20-gic-s89-section1-contract-2026-03-06-r1/reports/gic_feature_manifest.json \
  --gic-assignments outputs/v20-gic-s89-section2-clustering-2026-03-06-r1/reports/gic_assignments.json \
  --threshold-bundle "${THRESH}" \
  --expected-threshold-policy-id "${THRESH_ID}" \
  --out-dir outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6b_replay_evidence.py emit-replay-evidence \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --threshold-bundle "${THRESH}" \
  --expected-threshold-policy-id "${THRESH_ID}" \
  --forward-probe-steps 20 --replay-seed 7 \
  --out-dir outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1

# 3) Resolve high-support gic per landscape from S89 anchors
CELL0_GIC=$(./venv/bin/python - <<'PY'
import json
from pathlib import Path
rows=json.loads(Path("outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json").read_text())["anchors"]
pick=max((r for r in rows if r["landscape_id"]=="cell-0-nx512"), key=lambda r: int(r.get("n_runs_in_gic",0)))
print(pick["gic_id"])
PY
)
CELL1_GIC=$(./venv/bin/python - <<'PY'
import json
from pathlib import Path
rows=json.loads(Path("outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json").read_text())["anchors"]
pick=max((r for r in rows if r["landscape_id"]=="cell-1-nx512"), key=lambda r: int(r.get("n_runs_in_gic",0)))
print(pick["gic_id"])
PY
)
CELL4_GIC=$(./venv/bin/python - <<'PY'
import json
from pathlib import Path
rows=json.loads(Path("outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json").read_text())["anchors"]
pick=max((r for r in rows if r["landscape_id"]=="cell-4-nx512"), key=lambda r: int(r.get("n_runs_in_gic",0)))
print(pick["gic_id"])
PY
)

# 4) Run PF-E1 (cell-1, horizon=120, t*=500/600)
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-1-nx512 --gic-id "${CELL1_GIC}" --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 500 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s89-cell1-t500-h120-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-1-nx512 --gic-id "${CELL1_GIC}" --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 600 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s89-cell1-t600-h120-2026-03-06-r1

# 5) Run PF-E2 (cell-4, horizon=120, t*=400/500)
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-4-nx512 --gic-id "${CELL4_GIC}" --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 400 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s89-cell4-t400-h120-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-4-nx512 --gic-id "${CELL4_GIC}" --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 500 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s89-cell4-t500-h120-2026-03-06-r1

# 6) Run PF-C1 (cell-0, horizon=80, t*=450/550)
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-0-nx512 --gic-id "${CELL0_GIC}" --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 450 --forward-horizon-steps 80 \
  --out-dir outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-section6a-scaffold-2026-03-06-r1/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-0-nx512 --gic-id "${CELL0_GIC}" --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 550 --forward-horizon-steps 80 \
  --out-dir outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1
```

### Section-9C S89 Execution Addendum (2026-03-06, S90)

- Executed S89 replication packets on CUDA under pinned threshold bundle/policy:
  - `v20_thresholds_v20b_v5`.
- Generated six packet roots:
  - `outputs/v20-perturb-s89-cell1-t500-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell1-t600-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell4-t400-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell4-t500-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1`.
- Added deterministic context builder for replication packets:
  - `experiments/scripts/v20_anchor_sensitivity_dt_context_build.py` (`build-comparison`).
- Emitted S89 comparison/coupling/hypothesis artifacts:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`,
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`,
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`,
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`.
- Pre-registered S89 outcome evaluation (fixed rules from prereg block):
  - `PF-E1`: `mixed` (insufficient/non-evaluable: missing pairwise Spearman due zero dt-ratio spread across eps),
  - `PF-E2`: `contradiction` (computed stable `H0_generic_stiffness_or_mixed_candidate` vs expected `H1_collapse_adjacent_coupling_candidate`),
  - `PF-C1`: `mixed` (insufficient/non-evaluable: missing pairwise Spearman due zero dt-ratio spread across eps).
- S89 replication verdict:
  - `failure` under prereg criteria (`mixed=2`, `contradiction=1`, no robust H1/H0 class diversity mix).
- Reversal trace (execution):
  - initial S89 scaffold built from single-seed control summaries produced low-support anchors (`n_runs_in_gic=1`) and violated `high_support_min=3`;
  - resolved by reusing canonical high-support anchors for `cell-1`/`cell-4` and regenerating `cell-0` controls with multi-seed support (`gic_1 n_runs_in_gic=4`).
- Backward interpretation lock (horizon integrity):
  - S90 `h120` packets were nominally configured with `forward_horizon_steps=120` but operationally executed with `headless-steps=80` due tranche-runner hardcode.
  - Treat S90 `PF-E1`/`PF-C1` insufficiency as evaluability-limited by horizon truncation, not direct falsification by itself.

### Section-6C Horizon Binding Fix Addendum (2026-03-06, S91)

- Fixed `run-standard-tranche` horizon binding in:
  - `experiments/scripts/v20_section6c_perturb_tranche.py`
  - change: `--headless-steps` now binds to per-run `forward_horizon_steps` instead of fixed `80`.
- Added regression lock:
  - `tests/test_v20_section6c_perturb_tranche.py::test_run_simulation_uses_forward_horizon_for_headless_steps`
- Verification:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py`
  - result: `6 passed`.
- Scope statement:
  - patch scope is limited to horizon binding + regression test;
  - no changes to policy IDs, seed handling, delta family semantics, or packet selection logic.
- Forward gating note:
  - S91+ evaluability reruns must verify hook-stream max step equals requested `forward_horizon_steps` before hypothesis tagging.

### Section-9C S91 Evaluability Rerun Pre-Registration (post-fix)

Purpose:
- restore decisive evaluability for the two S90 non-evaluable families (`PF-E1`, `PF-C1`) under the horizon-binding fix, without rewriting S90 outcomes.

Scope lock:
- rerun only:
  - `PF-E1` (`cell-1 t500 -> t600`, `h120`),
  - `PF-C1` (`cell-0 t450 -> t550`, `h080`).
- keep `PF-E2` unchanged in this pass:
  - it remains substantive contradiction evidence under executed S90 envelope.

Outcome semantics (for this rerun):
- `evaluable`:
  - pair row `status=computed` in S85 output.
- `non-evaluable`:
  - pair row `status=insufficient`.
- `horizon_integrity_fail`:
  - any packet has hook-stream `max(post_core_pre_closure.step) != requested forward_horizon_steps`.

Acceptance (S91 evaluability pass):
1. Horizon integrity:
- all rerun packets pass `hook_max_step == requested_horizon`.
2. Pair evaluability:
- `PF-E1` and `PF-C1` are both `evaluable` (`status=computed`).
3. Non-degenerate dt ratio axis:
- for each pair, `dt_ratio_diff_summary.max != dt_ratio_diff_summary.min`.

Failure (S91 evaluability pass):
- any horizon integrity failure, or
- either pair remains non-evaluable, or
- dt-ratio pair axis remains degenerate.

Interpretation lock:
- S90 remains valid as executed-envelope evidence.
- S91 rerun is an evaluability restoration pass; it does not retroactively mutate S90 verdict.

### Section-9C S91 Evaluability Rerun Command Plan (Pinned)

```bash
# 0) Common
THRESH="outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json"
THRESH_ID="v20_thresholds_v20b_v5"
EPS_ARGS="--epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large"
SEED_ARGS="--variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29"
CUDA_ARGS="--cuda-devices 0,1,2,3"

# 1) Rerun PF-E1 with true h120 binding
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-existing-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 500 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s91e-cell1-t500-h120-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-existing-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 600 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s91e-cell1-t600-h120-2026-03-06-r1

# 2) Rerun PF-C1 with true h080 binding (same envelope as S90 for comparability)
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-cell0-section6a-scaffold-2026-03-06-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-cell0-section6b-replay-2026-03-06-r2/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-0-nx512 --gic-id gic_1 --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 450 --forward-horizon-steps 80 \
  --out-dir outputs/v20-perturb-s91e-cell0-t450-h080-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-s89-cell0-section6a-scaffold-2026-03-06-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-cell0-section6b-replay-2026-03-06-r2/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-0-nx512 --gic-id gic_1 --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 550 --forward-horizon-steps 80 \
  --out-dir outputs/v20-perturb-s91e-cell0-t550-h080-2026-03-06-r1

# 3) Horizon integrity checks (hard gate)
./venv/bin/python - <<'PY'
import json
from pathlib import Path
packs=[
("outputs/v20-perturb-s91e-cell1-t500-h120-2026-03-06-r1",120),
("outputs/v20-perturb-s91e-cell1-t600-h120-2026-03-06-r1",120),
("outputs/v20-perturb-s91e-cell0-t450-h080-2026-03-06-r1",80),
("outputs/v20-perturb-s91e-cell0-t550-h080-2026-03-06-r1",80),
]
for root,req in packs:
  m=-1
  for p in Path(root).glob("inputs/per_delta/*/runs/*/readback-hooks/*.jsonl"):
    with p.open("r",encoding="utf-8") as f:
      for line in f:
        row=json.loads(line)
        if row.get("stage")=="post_core_pre_closure" and isinstance(row.get("step"),(int,float)):
          m=max(m,int(row["step"]))
  print(root, "requested", req, "observed_max_step", m, "pass", m==req)
PY

# 4) S91 context/coupling/hypothesis stack
./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_build.py build-comparison \
  --packet cell1_t500_h120=outputs/v20-perturb-s91e-cell1-t500-h120-2026-03-06-r1 \
  --packet cell1_t600_h120=outputs/v20-perturb-s91e-cell1-t600-h120-2026-03-06-r1 \
  --packet cell0_t450_h080=outputs/v20-perturb-s91e-cell0-t450-h080-2026-03-06-r1 \
  --packet cell0_t550_h080=outputs/v20-perturb-s91e-cell0-t550-h080-2026-03-06-r1 \
  --pair PF-E1:cell1_t500_h120:cell1_t600_h120 \
  --pair PF-C1:cell0_t450_h080:cell0_t550_h080 \
  --s0 1 --s1 80 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 \
  --anchor-reference-step 1 --anchor-window-half-width-steps 20 \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-s91e-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report \
  --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-s91e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json \
  --anchor-window-half-width-steps 20 \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-s91e-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_assessment.py build-report \
  --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-s91e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s91e-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report \
  --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-s91e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s91e-2026-03-06-r1
```

### Section-9C S93 Corrected-Horizon Evaluability Rerun (Minimal Scope, Preregistered)

Pre-launch decision lock:
- `PF-C1` does **not** rerun for horizon restoration:
  - post-fix `h80` integrity is already confirmed (`observed hook max step = 80`),
  - insufficiency is driven by degenerate `dt_ratio_diff_summary` (all zeros), not by horizon truncation.
- S93 reruns only the previously horizon-compromised family:
  - `PF-E1` (`cell-1 t500->t600 h120`).
- `PF-E2` remains preserved as substantive contradiction evidence under executed S90 envelope (not rerun in S93).

S93 question (preregistered):
- do design-limited families become computed after corrected-horizon execution?
- specifically:
  - `PF-E1` should move from `insufficient` to `computed` (if evaluability restored),
  - `PF-C1` is carried forward as-is (expected to remain design-limited unless other factors change).

S93 acceptance criteria:
1. corrected-h120 integrity:
- both `PF-E1` packets satisfy `hook max step == 120`.
2. pair evaluability:
- `PF-E1` status is `computed` in S85 output.
3. non-degenerate dt axis:
- `PF-E1 dt_ratio_diff_summary.max != min`.

S93 failure criteria:
- any h120 integrity failure, or
- `PF-E1` remains `insufficient`, or
- `PF-E1` dt-ratio pair axis remains degenerate.

S93 command plan (outside-sandbox CUDA pinned):

```bash
THRESH="outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json"
THRESH_ID="v20_thresholds_v20b_v5"
EPS_ARGS="--epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large"
SEED_ARGS="--variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29"
CUDA_ARGS="--cuda-devices 0,1,2,3"

# 1) PF-E1 rerun with corrected h120
./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-existing-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 500 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche \
  --threshold-bundle "${THRESH}" --expected-threshold-policy-id "${THRESH_ID}" \
  --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json \
  --replay-evidence outputs/v20-perturb-s89-existing-section6b-replay-2026-03-06-r1/reports/replay_runner_evidence_v1.json \
  --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 3 \
  ${EPS_ARGS} ${SEED_ARGS} ${CUDA_ARGS} \
  --target-override-tstar-step 600 --forward-horizon-steps 120 \
  --out-dir outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1

# 2) hard horizon-integrity check for corrected h120 packets
./venv/bin/python - <<'PY'
import json
from pathlib import Path
for root in [
  "outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1",
  "outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1",
]:
  mx=-1
  for p in Path(root).glob("inputs/per_delta/*/runs/*/readback-hooks/*.jsonl"):
    with p.open("r",encoding="utf-8") as f:
      for line in f:
        row=json.loads(line)
        if row.get("stage")=="post_core_pre_closure" and isinstance(row.get("step"),(int,float)):
          mx=max(mx,int(row["step"]))
  print(root, "observed_max_step", mx, "pass", mx==120)
PY

# 3) 9C/S85/S87 evaluation (PF-E1 rerun + PF-C1 carry-forward from S90)
./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_build.py build-comparison \
  --packet cell1_t500_h120=outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1 \
  --packet cell1_t600_h120=outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1 \
  --packet cell0_t450_h080=outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1 \
  --packet cell0_t550_h080=outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1 \
  --pair PF-E1:cell1_t500_h120:cell1_t600_h120 \
  --pair PF-C1:cell0_t450_h080:cell0_t550_h080 \
  --s0 1 --s1 80 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 \
  --anchor-reference-step 1 --anchor-window-half-width-steps 20 \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report \
  --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json \
  --anchor-window-half-width-steps 20 \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_assessment.py build-report \
  --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1

./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report \
  --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json \
  --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s93e-2026-03-06-r1
```

S93 execution addendum (2026-03-06, completed):
- corrected-horizon integrity gates:
  - `outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1`: observed `post_core_pre_closure.step max = 120` (`pass=true`),
  - `outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1`: observed `post_core_pre_closure.step max = 120` (`pass=true`),
  - carry-forward `PF-C1` roots remain intact at `h80` (`max step = 80` for both packet roots).
- evaluation outputs emitted:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`,
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`,
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`,
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`.
- outcome against prereg criteria:
  - criterion (1) horizon integrity: `PASS`,
  - criterion (2) `PF-E1 status=computed`: `FAIL` (`status=insufficient`),
  - criterion (3) `PF-E1 dt_ratio_diff_summary.max != min`: `FAIL` (`max=min=0.0`).
- interpretation lock:
  - S93 does **not** restore evaluability for `PF-E1`; insufficiency mechanism remains `missing_spearman_diff` with degenerate dt-ratio pair axis even after corrected `h120`.
  - `PF-E2` substantive contradiction evidence remains preserved from S90 executed envelope.

### Section-9C S94 Evaluability-Redesign Pre-Registration (post-S93)

Purpose:
- decide whether non-evaluability in `PF-E1`/`PF-C1` is caused by pair-summary compression or by packet-family dt flatness, then lock the next evidence-generating design route before any new runs.

S94 diagnosis lock (from S93e artifacts, no rerun):
1. pair-summary vs packet-family source:
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`:
  - `PF-E1 dt_ratio_diff_summary.max=min=0.0`,
  - `PF-C1 dt_ratio_diff_summary.max=min=0.0`.
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`:
  - all packet/epsilon `dt_collapse_ratio` summaries are constant (median=min=max `~1.0`),
  - `dt_collapse_band_intervals_by_run`: `0` runs with dip intervals for all four packets.
2. raw hook-stream confirmation:
- S93e h120 packet roots (`cell1_t500_h120`, `cell1_t600_h120`):
  - `post_core_pre_closure.dt` is constant (`0.00624999999998698`) across all runs/steps (`1..120`).
- S89 carry-forward h80 packet roots (`cell0_t450_h080`, `cell0_t550_h080`):
  - same constant dt over `1..80`.

Interpretation lock:
- non-evaluability is **packet-family-local dt flatness**, not compression by the pair summary layer.
- therefore additional reruns with the same envelope/pair geometry are not expected to change `PF-E1`/`PF-C1` evaluability.

S94 route decision lock:
- choose **Route B (pair/envelope redesign)** as primary next step:
  - keep hypothesis policy surface unchanged (`S85/S87` rules unchanged),
  - redesign pair families to target non-flat dt side under prereg criteria.
- keep **Route A (metric redesign)** as secondary only if a future packet family shows per-run dt variation not captured by current pair axis.

S94 prereg acceptance for redesign readiness (analysis-only session):
1. diagnosis completeness:
- explicit evidence paths for dt-flatness are recorded (coupling + context + raw hook checks).
2. route lock:
- next run session must declare redesigned packet families before launch and state why they are expected to be dt-informative.
3. policy lock:
- no change to H0/H1 threshold policy in S94; evaluability redesign is separated from hypothesis-threshold tuning.

### Section-9C S99/S100/S101 Route-B Positive Branch Closeout (2026-03-06)

- S99 (`r6` minipaper evidence packet) established:
  - full-window dip evidence present in both cells,
  - expected mid-run dip bands hit (`cell1 first_dip=549`, `cell4 first_dip=429`),
  - packet-local `[1,80]` windows remain dip-negative.
- S100 (Route-B evaluability packet set on `r6`, homeostasis-on) established:
  - dip windows positive,
  - matched non-dip controls negative,
  - time-shift controls negative,
  - informative dip-vs-control and dip-vs-shift contrasts for both cells.
- S101 (local window-stability robustness, ±20 steps) established:
  - dip families remain dip-positive (`5/5` per cell),
  - control families remain dip-negative (`5/5` per cell),
  - shift families remain dip-negative (`5/5` per cell),
  - `routeb_local_window_stability_pass=true`.

Status lock after S101:
- phenomenology core for the dt-collapse mini-paper branch is complete and evidence-backed.
- remaining work is packaging/integration, not additional discovery:
  - S105 final mini-paper closeout package.

Persistent evidence paths:
- `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1/reports/dt_collapse_r6_minipaper_test_report_v1.json`
- `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json`
- `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-9C S102 Cross-Packet/Cross-Regime Meta Synthesis Addendum (2026-03-06)

- Implemented deterministic meta-synthesis script:
  - `experiments/scripts/v20_dt_collapse_meta_synthesis.py`
  - command:
    - `build-report`.
- Implemented tests:
  - `tests/test_v20_dt_collapse_meta_synthesis.py`.

Verification commands and outcomes:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_meta_synthesis.py`
  - result: `2 passed`.
- `./venv/bin/python experiments/scripts/v20_dt_collapse_meta_synthesis.py build-report --legacy-s89-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --legacy-s93e-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --routeb-evaluability-report outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --out-dir outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1`
  - result: `v20_dt_collapse_meta_synthesis_v1` emitted.
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --source outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --source outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --artifact outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json --artifact outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.md --out outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`
  - result: manifest emitted with deterministic source/artifact linkage.

Key S102 outcomes:
- `window_policy_dependency_confirmed=true`
- `regime_dependency_confirmed=true`
- `branch_transition_state=science_complete_packaging_next`
- non-promotion ceiling preserved (`no_switch_events_regime=warn`).

Persistent evidence artifacts:
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json`
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.md`
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-9C S103 Descriptive Confidence Layer Addendum (2026-03-06)

- Implemented deterministic descriptive confidence-layer script:
  - `experiments/scripts/v20_dt_collapse_confidence_layer.py`
  - command:
    - `build-report`.
- Implemented tests:
  - `tests/test_v20_dt_collapse_confidence_layer.py`.

Verification commands and outcomes:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_confidence_layer.py`
  - result: `2 passed`.
- `./venv/bin/python experiments/scripts/v20_dt_collapse_confidence_layer.py build-report --routeb-evaluability-report outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --bootstrap-resamples 8000 --permutation-resamples 8000 --random-seed 20260306 --out-dir outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1`
  - result: `v20_dt_collapse_confidence_layer_v1` emitted.
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1 --source outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --source outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --artifact outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json --artifact outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.md --out outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/v20_output_manifest.json`
  - result: manifest emitted with deterministic source/artifact linkage.

Key S103 outcomes:
- `computed_pair_count=4`, `insufficient_pair_count=0`.
- confidence labels:
  - `cell1_dip_vs_control`: `strong_descriptive`.
  - `cell1_dip_vs_shift`: `indeterminate`.
  - `cell4_dip_vs_control`: `strong_descriptive`.
  - `cell4_dip_vs_shift`: `strong_descriptive`.
- summary checks:
  - `all_pairs_positive_mean_diff=true`,
  - `all_pairs_ci95_excludes_zero=false`,
  - `all_pairs_perm_p_lt_0p05=false`.
- non-promotion contract remains explicit:
  - `confidence_layer_scope=descriptive_non_promoting`,
  - `spark_tension_promotion_gated=true`,
  - `no_switch_events_regime=warn`.
- Section-11 hard checks in artifact:
  - all pass (`computed_or_insufficient_rows_only`, `computed_rows_have_stats`, `non_promotion_contract_present`).

Persistent evidence artifacts:
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.md`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-9C S104 Consumer Integration Addendum (2026-03-06)

- Implemented shared dt-context ingestion helper:
  - `experiments/scripts/v20_dt_collapse_context.py`
  - schema guards:
    - `v20_dt_collapse_meta_synthesis_v1`,
    - `v20_dt_collapse_confidence_layer_v1`,
    - `v20_dt_collapse_hypothesis_assessment_v1`.
- Integrated dt-collapse branch as **context-only, non-gating** fields in:
  - `experiments/scripts/v20_section5a_basin_cards.py` (`build-enabled` / Section-5B),
  - `experiments/scripts/v20_section9a_synthesis.py` (`build-skeleton` / Section-9B synthesis consumer path).
- Added tests:
  - `tests/test_v20_dt_collapse_context.py`,
  - updated `tests/test_v20_section5a_basin_cards.py`,
  - updated `tests/test_v20_section9a_synthesis.py`.

Verification commands and outcomes:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_context.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section9a_synthesis.py`
  - result: `13 passed`.

S104 execution commands and outcomes:
- `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-enabled ... --dt-meta-synthesis outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json --dt-confidence-layer outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json --dt-hypothesis-assessment outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --out-dir outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2`
  - result: `basin_cards_v1` emitted with dt context rows for all cards (`computed=4`, `insufficient=0`).
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2 ... --out outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/v20_output_manifest.json`
  - result: manifest emitted.
- `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton ... --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/basin_cards_v1.json --dt-meta-synthesis outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json --dt-confidence-layer outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json --dt-hypothesis-assessment outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-06-r14`
  - result: synthesis artifacts emitted (`conditional_verdict=partial_computed`).
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-06-r14 ... --out outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/v20_output_manifest.json`
  - result: manifest emitted.

Key S104 outcomes:
- Section-5B (`basin_cards_summary_v1`):
  - `dt_collapse_context_status_counts={"computed":4,"insufficient":0}`,
  - `dt_context_presence_hard_check_pass=true`,
  - `dt_context_missing=ok`.
- Section-9B consumer (`section9a_synthesis_summary_v0`):
  - `artifact_status.dt_collapse_context_status="computed"`,
  - `dt_context_non_gating_contract_hard_check_pass=true`,
  - existing conditional/status semantics unchanged (`conditional_rb_effect_table_status=partial_computed`).
- Per-record fields added as context-only (no gating):
  - `dt_collapse_context`,
  - `dt_collapse_context_status`,
  - `dt_collapse_routeb_informative`,
  - `dt_collapse_confidence_labels`,
  - `dt_collapse_hypothesis_tags`.

Persistent evidence artifacts:
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/basin_cards_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/basin_cards_summary_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/v20_output_manifest.json`

### Section-9C S104 Post-Integration Audit Addendum (2026-03-06)

- Ran the remaining non-priority S102-S104 audit checks:
  - S102 branch accounting consistency,
  - S102 non-promotion/no-switch discipline,
  - S102 contradiction vs insufficient vs Route-B informative category separation,
  - S103 confidence asymmetry preservation,
  - S103 descriptive-only semantics check,
  - S104 basin-card context coverage check,
  - S104 conditional table partial-computed fail-closed check.
- Result:
  - all checks passed.

Audit refinement applied:
- Added explicit scope fields to dt-context rows:
  - `context_scope_level = cell_level_shared_across_gics`,
  - `context_scope_note` clarifying shared cell-level context and non-gating semantics.
- Regenerated S104 consumer outputs under new immutable roots:
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3`,
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15`.

Updated evidence paths (audit-refined S104):
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/basin_cards_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/basin_cards_summary_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/v20_output_manifest.json`

### Section-9C S105 Final Mini-Paper Closeout Addendum (2026-03-06)

S105 closeout scope:
- final narrative/package refresh in `20/20A/20D`,
- canonical-root pinning for dt-collapse branch,
- determinism rerun on S102/S103,
- refreshed Section-10B final closeout rooted in latest S104 consumers.

Determinism rerun (fresh immutable roots):
- S102 rerun:
  - `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2/reports/dt_collapse_meta_synthesis_v1.json`
- S103 rerun:
  - `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2/reports/dt_collapse_confidence_layer_v1.json`
- semantic stability check:
  - normalized `r1` vs `r2` payload projections for S102 and S103 show no diffs outside run metadata.

Refreshed final closeout root:
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_closure_report_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_evidence_index_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_ac_matrix_snapshot_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_final_snapshot_summary_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/v20_output_manifest.json`

S105 closure lock:
- branch is deterministic/regenerable and threshold-robust where applicable,
- Route-B phenomenology remains regime/window-policy dependent and non-promoting under no-switch ceiling,
- consumer integration remains context-only and non-gating,
- Paper-20 remains closed under explore-only with only `AC-22` deferred (`no switch-edge support`).

---

## **10) Closure and Reporting Discipline**

Execution tracks:
- Track A (interim closeout snapshot): reproducible progress state with explicit unresolved dependencies.
- Track B (final closeout): complete evidence index and final claim-scope statements after calibrated stages run.

Track-B activation gates (all required):
- Required artifacts:
  - final versions of Sections 4B-9B artifacts and evidence index entries.
- Required threshold status:
  - any threshold-bearing field presented as promoted in final report must reference a family with `calibration_status=calibrated`.
- If any gate is missing:
  - produce Track-A interim snapshot only; do not publish final promoted closure statements.

### **10A) Interim Snapshot (Now)**

- [x] Publish interim Paper-20 progress report:
  - completed sections,
  - pending calibrated dependencies,
  - explicit non-promoting defaults still active.
- [x] Add interim evidence index for all emitted artifacts with one-line proof role.
- [x] Verify explore-only boundary:
  - no claim defaults/policies/bundles changed.

**Acceptance (10A)**
- Interim report is reproducible, scope-safe, and explicit about unresolved assets/calibration gates.

### Section-10A Interim Closeout Evidence Addendum (2026-03-04, S39)

- Implemented Section-10A script:
  - `experiments/scripts/v20_section10a_interim_closeout.py`
  - command:
    - `build-interim`.
  - emitted artifacts:
    - `section10a_interim_progress_report_v0.json`,
    - `section10a_evidence_index_v0.json`,
    - `section10a_interim_snapshot_summary_v0.json`.
- Implemented Section-10A tests:
  - `tests/test_v20_section10a_interim_closeout.py`
  - coverage:
    - deterministic interim report + evidence index generation from pinned section manifests,
    - claim-surface boundary verification against pre-coding snapshot,
    - non-promoting defaults and no-global-monotone constraints carried into closeout summary,
    - threshold policy expected-id mismatch hard fail.
- Verification commands and outcomes:
  - `./venv/bin/python -m pytest -q tests/test_v20_section10a_interim_closeout.py`
    - result: `2 passed`.
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
    - result: `64 passed`.
  - `./venv/bin/python experiments/scripts/v20_section10a_interim_closeout.py build-interim --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --pre-coding-summary outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --section0-inventory outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --section8a-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --section9a-summary outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --manifest outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json --out-dir outputs/v20-gic-section10a-interim-2026-03-04`
    - result:
      - `completed_section_count=15`,
      - `pending_section_count=0`,
      - `pending_calibrated_dependency_count=18`,
      - `interim_acceptance_10a_pass=true`.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section10a-interim-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --source outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_progress_report_v0.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_evidence_index_v0.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_snapshot_summary_v0.json --artifact outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_progress_report_v0.json --artifact outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_evidence_index_v0.json --artifact outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_snapshot_summary_v0.json --out outputs/v20-gic-section10a-interim-2026-03-04/reports/v20_output_manifest.json`
    - result: output manifest emitted with source/artifact overlap parity.
- Persistent evidence artifacts:
  - `outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_progress_report_v0.json`
  - `outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_evidence_index_v0.json`
  - `outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_snapshot_summary_v0.json`
  - `outputs/v20-gic-section10a-interim-2026-03-04/reports/v20_output_manifest.json`
- Section-11/12 usage in implementation (mandatory reference):
  - Section-11 hard checks emitted in Section-10A outputs:
    - threshold-policy presence/expected-id checks,
    - claim-surface unchanged hard check,
    - non-promoting defaults active hard check,
    - global monotone RB suppression hard check,
    - explore-boundary checks.
  - Section-12 watchlist emitted in Section-10A outputs:
    - `pending_calibrated_dependencies`,
    - `pending_section_coverage`,
    - `missing_noise_floor_calibration`,
    - `model_overfit_risk`,
    - `narrative_overreach`.

### Section-10A Plateau Summary Addendum (2026-03-04, S48)

- Emitted day-end plateau anchor artifact:
  - `outputs/v20-gic-plateau-summary-2026-03-04-r1/reports/plateau_summary_v1.json`.
- Plateau summary contents:
  - pinned current threshold policy (`v20_thresholds_v20b_v4`),
  - immutable roots for S48 perturb + refreshed 7B/8A/9A artifacts,
  - computed-today snapshot (directionality verdict, spark-flow status),
  - consolidated blocker/watchlist sets (`Section-7B`, `Section-8A`, `Section-9A`),
  - deterministic next-unlock priority list for next session startup.
- Manifest emitted:
  - `outputs/v20-gic-plateau-summary-2026-03-04-r1/reports/v20_output_manifest.json`.

### **10B) Final Closeout (Later)**

- [x] Publish Paper-20 closure report:
  - what is validated strongly,
  - what remains open,
  - which claims are explicitly out-of-scope.
  - evidence:
    - `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_closure_report_v1.json`.
- [x] Finalize evidence index for all Paper-20 artifacts.
  - evidence:
    - `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_evidence_index_v1.json`.
- [x] Verify explore-only boundary one final time:
  - no claim defaults/policies/bundles changed.
  - evidence:
    - `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_final_snapshot_summary_v1.json` (`section11_checks.claim_surface_unchanged_hard_check_pass=true`).

**Acceptance (10B)**
- Closure report and evidence index are complete, reproducible, and scope-safe.
- Paper-20 is closed under explore-only; only AC-22 remains deferred due to no-switch regime.

---

## **11) Implementation Gotchas and Hard Checks**

- [x] Pre-calibration interpretation lock:
  - before 2B freeze, threshold-bearing verdicts must remain non-promoting (`insufficient`/`false`) and reports must not present confirmatory language.
- [x] Threshold drift hard-stop:
  - threshold-bearing diagnostics must load versioned policy ids;
  - any threshold change after freeze must fail unless policy id is bumped and traced in `20D`.
- [x] Derivation determinism hard check:
  - pinned formulas, pinned windows (`early200`/`tail200`), and pinned quantile method must be identical across runs.
- [x] Pairing integrity hard check:
  - on/off and control deltas must pair by deterministic key (`landscape`, `seed`, envelope hash, run-role).
- [x] Quantile-degenerate hard check:
  - when quantile collapse is detected, sign-threshold interpretation must be blocked and output marked `quantile_degenerate=true`.
- [x] Compute integrity hard check:
  - CUDA-target experiments fail if any run resolves to non-cuda;
  - mixed-device aggregation is rejected by default.
- [x] Restart integrity hard check:
  - perturb resumes must verify replay-to-anchor hash match before perturb injection.
  - caveat from S67: currently validated at state-binding scope; forward replay remains explicitly watchlisted as insufficient.
- [x] Explore-boundary hard check:
  - no writes to claim policy/default/bundle surfaces from Paper-20 tooling.
- [x] Terminology hard check:
  - output text must use `GIC` unless spatial evidence payload is present.
- [x] Noise-floor hard check:
  - redistribution/leakage narrative is blocked unless RB_off noise-band payload exists.

**Acceptance**
- Hard checks are implemented as executable guards and are referenced in session logs when violated.

---

## **12) Implementation Watchlist**

- [x] Feature-contract drift:
  - watch for silent key/name changes in source telemetry; fail fast on missing required keys.
- [x] Window-policy drift:
  - detect accidental change of early/tail window lengths across sessions.
- [x] Pairing leakage:
  - detect unmatched on/off/control rows before delta derivation.
- [x] Cluster instability:
  - monitor assignment churn under seed-subset resampling.
- [x] Over-clustering:
  - flag tiny clusters that collapse interpretability or destabilize perturb sampling.
- [x] Directionality false positives:
  - tiny/noisy deltas near zero must not flip `directionality_confirmed=true`.
- [x] Model overfit risk:
  - treat in-sample fit as non-authoritative unless LOO metrics pass pinned policy.
- [x] Frozen-regime misread:
  - avoid counting low-activity stationarity as identity persistence.
  - caveat from S67: represented via `frozen_regime_*` evidence/co-occurrence fields rather than a dedicated watchlist key.
- [x] Leakage misclassification:
  - avoid labeling structural leakage without co-occurrence evidence.
- [x] Narrative overreach:
  - block global monotone RB claims; enforce conditional claims only.

**Acceptance**
- Watchlist status is reviewed and summarized in each `20D` session that changes analysis logic or thresholds.

---

## **13) Acceptance Criteria Validation Matrix**

Use this matrix as the final closure gate for Paper-20A execution.

| AC ID | Criterion | Verification Method | Pass Rule | Evidence (authoritative path/test) | Status |
| --- | --- | --- | --- | --- | --- |
| AC-01 | Explore boundary is preserved | `v20_explore_surface_guard_smoke` | Claim-surface artifacts unchanged | `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json` + S13/S64/S67 `20D` traces | PASS |
| AC-02 | Native telemetry contract enforced | `v20_native_telemetry_guard_smoke` | Required keys present; missing keys fail | `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json` + `outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json` | PASS |
| AC-03 | Output-root segregation enforced | guard + artifact scan | No writes outside `outputs/v20-*` explore roots | `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json` + `outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json` | PASS |
| AC-04 | Derivation contract pinned | `v20_derivation_contract_smoke` | Formula/window/quantile policy match pinned spec | `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json` + `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json` | PASS |
| AC-05 | Feature vector v0 complete | feature extraction run | A+B+C+D+E composition present | `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json` (`feature_vector_columns`) | PASS |
| AC-06 | History/depth lens emitted | `v20_history_integral_guard_smoke` (geometry fields) | `basin_geom_accum_*` sidecar fields + policy ids present; RB-injection accumulation emitted as auxiliary | `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json` + `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json` | PASS |
| AC-07 | GIC clustering deterministic | rerun comparison | Same inputs/config -> same assignments | `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json` + S13/S14/S15 rerun hash evidence in `20D` | PASS |
| AC-08 | Cluster stability diagnostics available | stability pipeline | Resampling/parameter summaries emitted | `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json` | PASS |
| AC-09 | Threshold lifecycle enforced | 2B protocol checks | Pre-cal defaults + freeze + policy-id mutation rule active | `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json` + `20D` | PASS |
| AC-10 | Directionality guardrail enforced | perturb + report guard | No geometry-stabilization claim unless `directionality_confirmed=true` | `outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json` + `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/directionality_tables_v1.json` | PASS |
| AC-11 | Basin terminology discipline enforced | `v20_gic_terminology_guard_smoke` + Section-3B compliance artifact checks | `GIC` terminology unless spatial evidence exists | `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json` + `tests/test_v20_section3b_guardrailB.py` | PASS |
| AC-12 | Noise-floor discipline enforced | `v20_noise_floor_guard_smoke` | Redistribution claims require RB_off noise-band payload | `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json` + `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json` | PASS |
| AC-13 | Leakage classification emitted | redistribution pipeline | `leakage_classification` + co-occurrence fields present | `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json` + `outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json` | PASS |
| AC-14 | Perturb harness deterministic | replay-to-anchor checks | anchor hash replay passes before perturbation | `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json` + `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/v20_output_manifest.json` | PASS |
| AC-15 | Required perturb families executed | perturb run inventory | random + proxy-aligned; orthogonal when feasible | `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/directionality_delta_payload_v1.json` + `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json` | PASS |
| AC-16 | Divergence sensitivity assay exists | `divergence_sensitivity_test` | `micro_outcome_distribution` + `boundary_sensitive` emitted | `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/divergence_sensitivity_report_v1.json` | PASS |
| AC-17 | Spark-flow + pre-switch tension emitted | directionality/spark pipeline | graph + `pre_switch_tension_profile` generated | `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/spark_flow_v1.json` + `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/pre_switch_tension_v1.json` | PASS |
| AC-18 | SCI emitted with non-optimization label | SCI pipeline | SCI values + explicit non-optimization note | `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_v1.json` + `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/basin_cards_with_sci_v1.json` + `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_landscape_summary_package_v0.json` | PASS |
| AC-19 | Cross-landscape synthesis remains conditional | synthesis review | no global monotone RB claim; conditional tables present | `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_synthesis_summary_v0.json` + `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_conditional_rb_effect_table_v0.json` | PASS |
| AC-20 | Closure package is complete | closure workflow | closure report + evidence index + AC matrix filled | `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_closure_report_v1.json` + `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_evidence_index_v1.json` + `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_ac_matrix_snapshot_v1.json` + S105 `20D` trace | PASS |
| AC-21 | Pre-calibration non-promoting defaults enforced | 2B protocol checks + report guard lint | before threshold freeze, threshold-bearing verdicts remain `insufficient_or_false` and narrative outputs stay non-confirmed | `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json` + `20D` trace | PASS |
| AC-22 | Spark mechanism baseline diagnostics are complete | pre-switch mechanism diagnostics pipeline | `pre_switch_tension_profile` includes matched non-switch baseline comparison and emits `tension_build_up_detected` verdict per evaluated switch edge | `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/pre_switch_tension_v1.json` + `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/spark_flow_v1.json` (DEFERRED: no switch events observed in S53/S64/S65, so no evaluable switch-edge baseline rows) | DEFERRED |
| AC-23 | History stratification validity is controlled | history stratification report + basin card guard | history axis is geometry-accumulation and non-degenerate in RB_off (or fallback policy recorded); activity-controlled stratification with `min_stratification_threshold` guard; History × Condition interaction (`ΔΔ`) emitted when eligible | `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/gic_history_stratification_report_v1.json` + `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json` + S64/S65/S66 `20D` traces | PASS |
| AC-24 | Adaptive timestep collapse sidecar is available and fail-closed | dt-collapse sidecar analyzer + hard checks | hook-stream-authoritative dt lens emits deterministic per-step classes and summary witnesses; classifications remain diagnostic-only and non-promoting without switch-edge support | `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_summary_v1.json` + `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_rows_v1.json` + `tests/test_v20_dt_collapse_lens.py` | PASS |
| AC-25 | dt-collapse coupling/locality branch is deterministic, source-authoritative, and non-promoting | coupling report builder + hard checks | `anchor_sensitivity_dt_coupling_report_v1.json` includes row/report source-authority fields (`dt_source_kind`, `dt_source_authoritative`) and fail-closed degraded fallback semantics; qualifier fields are explicit; report preserves formal spark vs simulator spark-proxy vs P20 phenomenology spark/tension distinction; Route-B evaluability and local window-stability robustness are deterministic and non-promoting under homeostasis-on `r6` | `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json` + `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json` + `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json` + `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json` + `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/v20_output_manifest.json` + `tests/test_v20_dt_collapse_coupling.py` + `tests/test_v20_anchor_sensitivity_dt_context_enrich.py` | PASS |

Implementation rule:
- on completion, update each row with:
  - exact evidence path/test id,
  - status (`PASS` / `DEFERRED` / `N/A`),
  - and short rationale for any non-pass state.

---

## **Implementation Notes (Adapted to Current Codebase)**

1. Clustering algorithm is intentionally not fixed in this checklist; select from existing analysis stack and record parameters/config hash.
2. If direct gradient field is unavailable in saved states, use documented proxy-aligned perturbations and mark directionality as `insufficient` until upgraded.
3. If restart-from-state is not currently exposed in a reusable runner, add deterministic replay-to-anchor extraction plus perturbation injection as explore harness glue, without changing claim path code.
4. Spatial-basin proofs (`A subset Omega_t`) remain out of scope unless explicit spatial support segmentation is added.
5. Sections 4-10 run under two-track execution:
   - Track A = skeleton/fail-closed artifacts (always emit schemas + `insufficient` + `missing_assets`),
   - Track B = calibrated/enabled artifacts (only after required assets exist and threshold policy status allows promotion).
6. Later stages must consume upstream compliance artifacts; missing baseline/perturb assets must never be backfilled ad hoc in downstream stages.
7. Budget proxy status is asset-driven:
   - telemetry-native candidate currently available: `post_core_pre_closure.C_mass`,
   - companion signal: `post_divergence.dCdt_flux_rms`,
   - geometry-side companion (not mass budget): `post_g_postblend.detg_mean`.
8. Threshold authority remains centralized:
   - any promotion from Track-A defaults to Track-B verdicts requires frozen policy linkage from Section-2B (or later policy-id bump with explicit `20D` trace).
9. Basin-card and ledger consumers must preserve required guardrail fields even under `insufficient` states; field omission is treated as contract failure.
10. Section-4A proxy diagnostics remain descriptive-only:
   - record RB_off `median_tail_drift_per_run` and `p95_tail_volatility_per_run` in discovery artifacts to assess provisional budget-proxy stability before Track-B noise-band calibration.
11. Noise-floor threshold-family naming must be deterministic across 3C/4A/5A:
   - use canonical missing token `missing_threshold_family:noise_floor_classification` when no accepted noise-floor family key is present in the frozen bundle.
12. Track-B starter-tranche interpretation lock:
   - with single perturb family (`delta_random`) emit directionality payload/schema for plumbing only and keep `directionality_computable=false` + `verdict=insufficient`;
   - promote directionality only after additional required delta family is present and calibrated under a bumped/frozen threshold policy.
13. Noise-floor authority after 4B enablement:
   - canonical gate source is `threshold_families.noise_floor_classification` in the frozen 2B bundle;
   - canonical runtime artifacts are `budget_noise_floor_v1.json` and `redistribution_ledger_v1.json`;
   - if any of the three is missing/mismatched, consumers must fail closed to `insufficient`.
14. Stability-gain authority after S49:
   - canonical gate source is `threshold_families.stability_gain_policy` in `v20_thresholds_v20b_v5` (or later bumped bundle);
   - canonical calibration/report artifacts are `v20_stability_gain_calibration_tranche_v1.json` and `v20_stability_gain_calibration_report_v1.json`;
   - SCI/Section-9A consumers must read calibrated stability rows from the frozen report and fail closed if policy id, metric id, or required delta families mismatch.
15. Switch-support tranche interpretation + runtime discipline (S53):
   - switch-support perturb batches must run outside sandbox on pinned CUDA devices and print run envelope (`cuda_devices`, threshold policy id, non-terminal `t*`) before execution;
   - if switch-event payloads remain zero across executed rows, keep `spark_flow_status=complete_no_switch_events` and `pre_switch_tension_status=populated_fail_closed` (no ad-hoc promotion or synthetic switch narratives);
   - calibrate `tension_buildup_detection` only after non-zero switch support is observed in policy-consistent perturb artifacts.
16. S53 no-event interpretation lock (mechanism vs infrastructure):
   - S53 establishes a valid no-switch phenomenological regime under a GPU-pinned, non-terminal, dual-delta switch-support envelope; this is evidence of event absence, not pipeline absence;
   - treat remaining tension blockers as phenomenon-limited for the tested envelope (`complete_no_switch_events`), not machinery-limited;
   - mainline closure can proceed via predictive + LOO diagnostics (Section-9B) without requiring additional switch-seeking tranches;
   - any further switch-seeking runs are future exploratory extensions and must be explicitly scoped as envelope expansion, not remediation of failed instrumentation.
17. Section-6B closeout contract lock (S56):
   - canonical command is `run-standard-tranche`, which must emit the full five-payload perturb pack plus `divergence_sensitivity_report_v1.json` and summary/manifest in one immutable root;
   - closeout requires required-delta hard-check pass (`delta_random`, `delta_proxy_aligned`) and calibrated-boundary divergence rows (`boundary_sensitive` computable where eligible);
   - keep forward replay caveat explicit (`replay_evidence_scope=state_binding_only` with watchlist warning) until separate forward-determinism evidence is upgraded.
18. Section-8B SCI enabled contract lock (S58):
   - canonical enabled outputs are `sci_v1.json`, `sci_cross_landscape_summary_v1.json`, and `basin_cards_with_sci_v1.json` emitted from `build-enabled` in one immutable root;
   - SCI remains descriptive (non-optimization note required) and may be computed with explicit `cost_noise_qualification=below_noise` when policy behavior is `compute_with_flag`;
   - if either stability-gain row or budget-cost row is missing for a `(landscape,gic)` key, SCI for that row must remain `insufficient` with explicit missing-assets tokens.
19. dt-collapse lens source authority and interpretation lock (S77):
   - for timestep-collapse diagnostics, treat hook stream `post_core_pre_closure.dt` as authoritative when available (resolved from run log telemetry pointer);
   - both per-step rows and summaries must record source authority fields (`dt_source_kind`, `dt_source_authoritative` or equivalent);
   - `telemetry.jsonl` may be used only as explicit fallback and must emit degraded semantics/warnings (`hook_stream_not_used`, degraded classification where corroborating surfaces are missing);
   - dt-collapse classifications (`stiffness_only|spark_adjacent|strong`) are diagnostic sidecars only and must not be promoted into spark/tension mechanism claims without switch-edge evidence.
20. Section-8B vocabulary/check consistency lock (S59):
   - enabled SCI row statuses are restricted to `computed|insufficient`; legacy `complete` status is normalized before emission and consumer propagation;
   - Section-11 SCI enabled-mode checks are prerequisite/provenance-aware (`status_vocabulary_hard_check_pass`, `enabled_prereq_gate_hard_check_pass`, `computed_rows_have_provenance_hard_check_pass`) and must not reuse Track-A non-promoting-only checks.
21. Three-level spark terminology lock (P20 dt-collapse branch):
   - formal paper spark semantics (bifurcation-level attractor event), simulator spark proxy semantics (runtime instability proxy), and Paper-20 phenomenology spark/tension language must remain explicitly separated in code/docs outputs;
   - dt-collapse coupling reports may reference simulator spark-proxy context but must not escalate to formal-paper spark language;
   - any spark/tension promotion remains gated by switch-edge evidence and calibrated supporting families.
