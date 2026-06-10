# 24G Phase 0 Policy Lock Note (v1)

Date: 2026-04-08

Active defaults locked:
- P1 v1.x training inclusion: strict primary labels only (sustained_single_episode, no_feedback_regime).
- P2 default objective mode: broad_stability.
- Shift-warning profile default: strict.
- Lane join key: family, anchor, xi, z, rerun.
- Parser policy: canonical parser first; explicit parser config required for non-canonical names.

## Active Policy Artifacts

| Policy ID | Schema ID | Normative Rules SHA256 | File SHA256 | Path |
|---|---|---|---|---|
| `p24g_training_inclusion_policy_v1` | `p24g_training_inclusion_policy_v1` | `2e38e562de666e66c57a081b20cc6f84f1c2c7a7f704fca1476559c101f9c219` | `8bfd1e8631fd9f291d5bf8ffd97cf18933b0b8a2214253e2a3572303430a84ac` | `experiments/policies/p24g/p24g_training_inclusion_policy_v1.json` |
| `p24g_p2_taxonomy_to_score_mapping_v1` | `p24g_p2_taxonomy_to_score_mapping_v1` | `d04b8fc85c315b7a0821242be4cda568b46a795dc0e2de36ef2162d438c71df0` | `b95e3d83e1c140a1823f0f256047b8f9f8d9e01022039200e09b66d78b1671f2` | `experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json` |
| `p24g_shift_warning_threshold_policy_v1` | `p24g_shift_warning_threshold_policy_v1` | `b8cb23d46d2998d19abd8accd06a5cfe3fc5071b013acfcf50ed7b6a90b74e34` | `0d6468c52657397ba2d4d5dcffe8afea83f515a0338a7a12654d986c1b6a9532` | `experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json` |
| `p24g_categorical_encoding_policy_v1` | `p24g_categorical_encoding_policy_v1` | `5508c18506ed7a75b2e2be0f4565140043bd1f4ad6eb913be51c41c370e656c5` | `5bd2c88c1066a5538c95d0b673c568730dc4b50904b7b3adeb6045ef4f3df423` | `experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json` |
| `p24g_probability_to_band_mapping_policy_v1` | `p24g_probability_to_band_mapping_policy_v1` | `806cfcf47dd29638e5be3da7a3431589ccf202e0708f200643407733ebe9d6c4` | `cb4e04a9af698d22313431a87912253798a6345abd0c7ac91a50a66d01ac7ee8` | `experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json` |

## Completeness Check

- All five required policy artifacts exist.
- Each policy includes: schema_id, policy_id, version, rationale, and content_hash_sha256.
- Defaults required for Phase 0 are locked with no unresolved v1 ambiguity.
