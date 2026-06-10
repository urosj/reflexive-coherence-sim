# P24 Policy Contracts (Educational Index)

This folder defines the contract backbone for Paper 24 execution.

Design goal:
- each artifact is both executable policy and educational documentation.
- each file includes why it exists, what failure mode it prevents, and how to use it.
- each contract should teach a new contributor how to reason about RC-space search discipline.

## Artifact Intent Map

- `p24_policy_ids_v1.json`
  - Purpose: single source of truth for all contract ids.
  - Prevents: id drift across runners/docs and non-auditable outputs.
  - Teaches: provenance starts from stable ids, not filenames.
- `p24_policy_bundle_v1.json`
  - Purpose: one importable bundle for all Step-2 contracts.
  - Prevents: partial contract loading and silent contract skew.
  - Teaches: execution and interpretation rules must move together.
- `p24_campaign_contract_v1.json`
  - Purpose: define valid campaign startup packet and stage spine.
  - Prevents: ad hoc roots, informal tier mixes, and premature claims.
  - Teaches: most search errors happen before Stage A starts.
- `p24_phase_taxonomy_contract_v1.json`
  - Purpose: pin phase vocabulary for organized-loop search.
  - Prevents: semantic drift between split semantics and topology evidence.
  - Teaches: phase naming must follow evidence gates, not narrative.
- `p24_search_verdict_contract_v1.json`
  - Purpose: define L0-L7 verdict overlay with derivation lineage.
  - Prevents: headline verdicts disconnected from runtime evidence.
  - Teaches: campaign verdicts are overlays, not replacements for P1d/P1f.
- `p24_determinism_rerun_contract_v1.json`
  - Purpose: require rerun stability before promotion.
  - Prevents: one-off positives and fragile regime overcalling.
  - Teaches: reproducibility is part of truth criteria.
- `p24_visualization_contract_v1.json`
  - Purpose: standardize visual diagnostics without authority override.
  - Prevents: "looks separated" becoming a certification path.
  - Teaches: visuals are explanatory sidecars; `P1d` remains authoritative.
- `p24_log_reconstruction_contract_v1.json`
  - Purpose: enforce experiment-log payload and replay lineage.
  - Prevents: non-reconstructable interpretation updates.
  - Teaches: methodology value depends on reproducible search history.
- `p24_startup_provenance_contract_v1.json`
  - Purpose: require emitted startup snapshot and upstream preflight lineage checks.
  - Prevents: stage execution outrunning startup assumptions or bundle drift.
  - Teaches: provenance must be explicit before any gate evaluation.
- `p24_orchestrator_interface_map_v1.json`
  - Purpose: pin orchestrator input/output ownership and write-authority boundaries.
  - Prevents: orchestrator drift into stage-owned scientific interpretation.
  - Teaches: orchestration must remain thin and campaign-level only.
- `p24_negative_result_retention_contract_v1.json`
  - Purpose: retain rejected regimes as reusable evidence.
  - Prevents: losing near-miss learning between expansion waves.
  - Teaches: failed branches are part of the method, not noise.
- `p24_stage_gate_contract_v1.json`
  - Purpose: pin stage pass/downgrade/insufficient predicates.
  - Prevents: informal stage promotion and moving goalposts.
  - Teaches: stage transitions must be machine-auditable.
- `p24_control_comparator_contract_v1.json`
  - Purpose: require pinned comparator families and minimum-set gating for interesting candidates.
  - Prevents: isolated-positive storytelling without contrast or parity discipline.
  - Teaches: "interesting" requires explicit contrastive evidence, not headline outcomes.
- `p24_search_budget_contract_v1.json`
  - Purpose: operationalize bounded expansion, stop-force rules, rollback, freeze, and branch closure.
  - Prevents: unbounded widening and search drift.
  - Teaches: widening must stop into deepen/rollback/freeze/close actions under explicit triggers.
- `p24_window_checkpoint_contract_v1.json`
  - Purpose: pin canonical windows/checkpoints, exact selection logic, fallback behavior, and cross-envelope comparability.
  - Prevents: cherry-picked time slices and non-defensible stage comparisons.
  - Teaches: equal stage labels must map to equal temporal slices.
- `p24_canonicalization_contract_v1.json`
  - Purpose: pin one canonicalization profile for rows/summaries/manifests.
  - Prevents: digest mismatches caused by inconsistent float/enum/ordering behavior.
  - Teaches: determinism depends on representation discipline, not only logic discipline.
- `p24_redistribution_contract_v1.json`
  - Purpose: operationalize redistribution class logic.
  - Prevents: overcalling redistribution from reinforcement-only signals.
  - Teaches: redistribution decisions require topology + persistence context.
- `p24_plateau_authority_contract_v1.json`
  - Purpose: pin plateau authority source when P23 bundle vocabulary and P1e-v3 emitted fields can diverge.
  - Prevents: ambiguous plateau semantics in P24 preflight and interpretation.
  - Teaches: authority resolution must be explicit, hash-pinned, and migration-tracked.
- `p24_runtime_enum_lock_v1.json`
  - Purpose: lock exact runtime enum sets used by P24 overlays.
  - Prevents: synonym drift between runtime outputs and campaign language.
  - Teaches: enum discipline is part of reproducibility.
- `p24_runtime_enum_mapping_v1.json`
  - Purpose: declare one explicit runtime-to-manuscript mapping table.
  - Prevents: ad hoc label mapping per run.
  - Teaches: mapping-table hashes must be part of evidence lineage.
- `p24_verdict_rederivation_contract_v1.json`
  - Purpose: require deterministic verdict re-derivation from emitted provenance payload.
  - Prevents: trusting ladder classes that cannot be reconstructed from emitted artifacts.
  - Teaches: verdict overlays are only valid when digest-linked re-derivation is reproducible.

## Required Educational Fields

Every Step-2 JSON artifact must include:
- `purpose`
- `intent` (array)
- `educational_notes.why_this_exists`
- `educational_notes.how_to_use`
- `educational_notes.what_not_to_do`

## Schema and Fixture Pairing

Policy contracts in this folder are paired with:
- `experiments/schemas/p24/p24_stage_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rows_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_summary_schema_v1.json`
- `experiments/schemas/p24/p24_manifest_schema_v1.json`
- `experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json`
- `experiments/schemas/p24/p24_comparator_package_summary_schema_v1.json`
- `experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json`
- `experiments/schemas/p24/p24_branch_summary_schema_v1.json`
- `experiments/schemas/p24/p24_window_checkpoint_coverage_report_schema_v1.json`
- `experiments/schemas/p24/p24_envelope_cell_summary_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_preflight_report_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_stage_execution_plan_schema_v1.json`
- `experiments/schemas/p24/p24_campaign_output_completeness_report_schema_v1.json`
- `experiments/schemas/p24/p24_visualization_summary_schema_v1.json`
- `experiments/schemas/p24/p24_rejected_regimes_rows_schema_v1.json`
- `experiments/schemas/p24/p24_redistribution_decision_rows_schema_v1.json`
- `experiments/schemas/p24/p24_verdict_rederivation_check_report_schema_v1.json`
- `experiments/schemas/p24/p24_governed_campaign_conformance_report_schema_v1.json`
- `experiments/configs/p24_stage_row_minimum_examples_v1.json` (A-F minimum rows before runner coding)
- `experiments/configs/p24_verdict_row_minimum_examples_v1.json` (minimum verdict rows before runner coding)
- `experiments/configs/p24_axis1_prior_registry_v1.json` (Axis-I prior seeding registry with source roots, band ranges, hard/soft prior kind, and neighborhood expansion rules)
- `experiments/configs/p24_comparator_package_minimum_v1.json` (minimum comparator package for interesting-candidate gating)
- `experiments/configs/p24_candidate_vs_nearby_miss_minimum_v1.json` (minimum near-miss retention fixture with failure and expansion context)
- `experiments/configs/p24_search_budget_trace_minimum_v1.json` (minimum expansion trace for anti-drift budget checks)
- `experiments/configs/p24_window_checkpoint_coverage_minimum_v1.json` (minimum canonical window/checkpoint coverage fixture)
- `experiments/configs/p24_campaign_startup_packet_minimum_v1.json` (startup snapshot fixture used by provenance/preflight checks)
- `experiments/configs/p24_campaign_preflight_report_minimum_v1.json` (minimum preflight-report fixture for orchestrator fail-closed validation)
- `experiments/configs/p24_campaign_stage_execution_plan_minimum_v1.json` (minimum stage-execution plan fixture for orchestrator routing pre-commit)
- `experiments/configs/p24_visualization_summary_minimum_v1.json` (non-override visualization summary fixture)
- `experiments/configs/p24_rejected_regimes_minimum_v1.json` (negative-result retention fixture)
- `experiments/configs/p24_redistribution_decision_rows_minimum_v1.json` (Step-17 redistribution-decision fixture)
- `experiments/configs/p24_governed_campaign_conformance_report_minimum_v1.json` (24B-9 conformance matrix report fixture)

## Usage order

1. Validate startup package against `p24_campaign_contract_v1.json`.
2. Validate stage gates against `p24_stage_gate_contract_v1.json`.
3. Validate comparators via `p24_control_comparator_contract_v1.json`.
4. Validate expansion limits via `p24_search_budget_contract_v1.json`.
5. Validate verdict derivation via `p24_search_verdict_contract_v1.json`.
6. Validate startup provenance via `p24_startup_provenance_contract_v1.json`.
7. Validate logs/reconstruction via `p24_log_reconstruction_contract_v1.json`.
8. Validate orchestrator ownership boundaries via `p24_orchestrator_interface_map_v1.json`.
9. Validate negative-result retention via `p24_negative_result_retention_contract_v1.json`.
10. Validate deterministic verdict re-derivation via `p24_verdict_rederivation_contract_v1.json`.
11. Validate plateau authority source via `p24_plateau_authority_contract_v1.json`.

## Educational Reading Order

1. Read `p24_campaign_contract_v1.json` and `p24_stage_gate_contract_v1.json` first to understand the search ladder.
2. Read `p24_control_comparator_contract_v1.json` and `p24_search_budget_contract_v1.json` to understand search discipline.
3. Read `p24_search_verdict_contract_v1.json` and `p24_redistribution_contract_v1.json` to understand interpretation discipline.
4. Read `p24_visualization_contract_v1.json` and `p24_log_reconstruction_contract_v1.json` to understand communication/replay discipline.

## Scope reminder

All P24 contracts in this folder are:
- explore-only,
- non-promotional,
- fail-closed,
- and subordinate to P22/P23 authority ordering.
