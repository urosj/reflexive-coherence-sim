# 24G Phase 0 Validation Report (v1)

Date: 2026-04-08

- overall_status: `pass`
- checks_passed: `25/25`
- issues_count: `0`

## Policy Checks

- `all_policy_headers_complete`: `pass`
- `p1_primary_include_set_exact`: `pass`
- `p1_non_primary_disabled`: `pass`
- `lane_key_normalization_defined`: `pass`
- `lane_key_normalization_xi_z_zfill3`: `pass`
- `taxonomy_source_classes_exact`: `pass`
- `taxonomy_source_classes_unique`: `pass`
- `taxonomy_default_objective_broad_stability`: `pass`
- `p1_thresholds_monotone`: `pass`
- `p1_structured_rules_present`: `pass`
- `p2_structured_rules_present`: `pass`
- `prob_shift_interaction_explicit`: `pass`
- `shift_default_strict`: `pass`
- `shift_any_trigger_aggregation`: `pass`
- `shift_operational_consequence_explicit`: `pass`
- `encoding_methods_explicit`: `pass`
- `encoding_unknown_fail_closed`: `pass`
- `parser_all_a2_cases_canonical`: `pass`
- `parser_all_b1_cases_canonical`: `pass`
- `a2_eligible_rows_nonzero`: `pass`
- `a2_nonprimary_not_included`: `pass`
- `a2_unlabeled_rows_excluded_explicitly`: `pass`
- `atlas_execute_classes_mapped`: `pass`
- `shift_inside_case`: `pass`
- `shift_slightly_outside_case`: `pass`

## Inclusion Dry Classification (A2 prepare rows)

- total_a2_prepare_rows: `216`
- eligible_rows: `148`
- excluded_rows: `68`
- exclusion_reason_counts: `{"missing_atlas_label": 68}`
- eligible_label_counts: `{"no_feedback_regime": 120, "sustained_single_episode": 28}`
- excluded_label_counts: `{}`

## Taxonomy Mapping Coverage (A2 execute atlas rows)

- source_class_counts: `{"anchor_redistributed_positive": 13, "boundary_contact_suppressed": 7, "dead_flat_dark": 3, "narrow_carrier": 1, "residual_dark_near_threshold": 7, "viable_dark": 43}`
- mapped_band_counts: `{"narrow_microregime_only": 1, "poor_candidate": 10, "promising_but_conditional": 43, "recovery_candidate": 7, "strong_candidate": 13}`
- unmapped_source_classes: `[]`

## Dry-Run Lane Walkthrough

| lane_id | family | anchor | xi | z | rerun | source_class | p1_include | p2_band | shift_warning | warning_reasons | support_status | advisory_only |
|---|---|---|---|---|---:|---|---|---|---|---|---|---|
| a2_positive | cell1 | anchora | 040 | 100 | 1 | anchor_redistributed_positive | True | strong_candidate | False | none | supported | False |
| a2_viable_dark | cell1 | anchora | 040 | 150 | 1 | viable_dark | True | promising_but_conditional | False | none | supported | False |
| a2_z2c_residual | z2c | anchora | 040 | 200 | 1 | residual_dark_near_threshold | True | recovery_candidate | False | none | supported | False |
| s6_prepare_holdout_synth | s6 | anchora | 040 | 100 | 1 | prepare_holdout | False | poor_candidate | True | under_supported_family|under_supported_family_anchor | bounded_small_sample | True |
| b1_cell1_anchorb_real | cell1 | anchorb | 040 | 100 | 1 | viable_dark | True | promising_but_conditional | True | feature_out_of_support|distance_out_of_support | supported | True |
