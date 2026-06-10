# Paper-16 Iteration-5 Rotation Matrix Summary

- manifest: `outputs/v17-iter5-rotation-matrix-claim1/matrix_manifest.json`
- row_count: `16`
- non_attributable_rows: `0`
- reporting rule: rows with `frg_envelope_clean=false` are marked `n/a (envelope-dirty)` for FRG/OCR/LCE attribution fields.

## Comparison Table

| tier | cell_id | case_id | rotation_mode | rotation_config_hash | frg_envelope_clean | OCR_active(attrib) | FRG1(attrib) | LCE_C_auc(attrib) | non_implosion_pass | forcing_like | rot_cfl_status_rb | validity | sidecar(rb) |
|---|---|---|---|---|---|---:|---:|---:|---|---|---|---|---|
| C | cell-1 | baseline-off | off | fc7ccf5fed0ba466e0ffaa92de403083109871e7773e310f750481fcde868bfc | True | 0.0658278 | 1.35814 | 5.44351 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1a-seed-canonical | seed_only | cb22696a4bd1c3b9cc14a16f1b9e264937b6ccdf8a8256751a904388599b67de | True | 0.0392867 | 1.11282 | 19.8252 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1a-seed-stronger | seed_only | e2528ec97c9b7fd866d737f15c2ed1b85b0818724f8d4736574bf72e4197bbd7 | True | 0.032908 | 1.44103 | 9.28319 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1b-warmup120-omega0.5 | warmup_vortex | 8569567cf56b22d4b1cb001b0d8e0c246d3f56c96a9df292d0af8b0b01bb1624 | True | 0.109973 | 0.0551435 | 0.1102 | True | True | warn | invalid_for_rc_claims | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1b-warmup60-omega0.5 | warmup_vortex | f07051e1eee7e7549ea2ffc85831515739cb7171e397f5ed65b94ba2fe7acf66 | True | 0.107921 | 0.0637981 | 0.173927 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | 0c3e42ef2ff8fb02176d1acc70364037df19f5c4067e24140900241531bd4b7c | True | 0.16367 | 0.134671 | 0.13614 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 4e4895373843688b3cbe13bff3847efd681613264d222cec2b4b043a3808e648 | True | 0.0762329 | 0.265301 | 0.836799 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 9b881cc9a21d99a6615e0a294321cb506029b95e92d2fa957749b12204b0e23b | True | 0.103788 | 0.227123 | 0.312747 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | baseline-off | off | 89276fd5209b951fcafd75fea5bab37455a6651066841a653ef29afa258b9fd9 | True | 0.0666518 | 1.61714 | 9.05286 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1a-seed-canonical | seed_only | 2fb172f59abdfc06d1fbf3fbb8174234085a23810f38b7bd1105c2d9a3317ff4 | True | 0.0615603 | 1.51272 | 11.6004 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1a-seed-stronger | seed_only | 6a45ac0c9dbc3288334772f22393df2ac768ae87a24f0cb3a5dbb3e55b1f4ba6 | True | 0.0443122 | 1.41461 | 12.3138 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1b-warmup120-omega0.5 | warmup_vortex | 467c77e87ad0a3defce82805ba6117bd3cb9c85f143946fbbc8d296b87a3ad09 | True | 0.136578 | 0.223032 | 0.560383 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1b-warmup60-omega0.5 | warmup_vortex | 1a0a68f21eec3356284ba297492194ed6b0f71c18963df76c438adabbb47abb5 | True | 0.133207 | 0.387882 | 1.50363 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | 2fa253c309c59b71c881ffc3eafb2e1b5caca4c7bafd3c6be8d44f8e8f0069d6 | True | 0.204605 | 0.284379 | 0.344219 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 679e262fb74c413f076863db53648de9029f34dcc044459920c2740e72967bad | True | 0.0795826 | 1.01467 | 5.05594 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 59cdfe07194f3883cf02a193f491930fb1d8407ccfb4468d050a0851ef2a3502 | True | 0.129625 | 0.0976429 | 0.256924 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |

## Artifacts

- `comparison_metrics.tsv`: `outputs/v17-iter5-rotation-matrix-claim1/summary/comparison_metrics.tsv`
- `comparison_summary.json`: `outputs/v17-iter5-rotation-matrix-claim1/summary/comparison_summary.json`
- `comparison_panel.png`: `outputs/v17-iter5-rotation-matrix-claim1/summary/comparison_panel.png`
- `threshold_default_manifest.json`: `outputs/v17-iter5-rotation-matrix-claim1/summary/threshold_default_manifest.json`
- upstream run ledger: `outputs/v17-iter5-rotation-matrix-claim1/iteration5_run_ledger.json`