# Paper-16 Iteration-5 Rotation Matrix Summary

- manifest: `outputs/v17-iter5-rotation-matrix-claim1-cuda/matrix_manifest.json`
- row_count: `16`
- non_attributable_rows: `0`
- reporting rule: rows with `frg_envelope_clean=false` are marked `n/a (envelope-dirty)` for FRG/OCR/LCE attribution fields.

## Comparison Table

| tier | cell_id | case_id | rotation_mode | rotation_config_hash | frg_envelope_clean | OCR_active(attrib) | FRG1(attrib) | LCE_C_auc(attrib) | non_implosion_pass | forcing_like | rot_cfl_status_rb | validity | sidecar(rb) |
|---|---|---|---|---|---|---:|---:|---:|---|---|---|---|---|
| C | cell-1 | baseline-off | off | fc7ccf5fed0ba466e0ffaa92de403083109871e7773e310f750481fcde868bfc | True | 0.0631586 | 0.278444 | 1.01994 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1a-seed-canonical | seed_only | cb22696a4bd1c3b9cc14a16f1b9e264937b6ccdf8a8256751a904388599b67de | True | 0.0373336 | 0.595137 | 15.673 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1a-seed-stronger | seed_only | e2528ec97c9b7fd866d737f15c2ed1b85b0818724f8d4736574bf72e4197bbd7 | True | 0.0312955 | 0.61062 | 3.05907 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1b-warmup120-omega0.5 | warmup_vortex | 8569567cf56b22d4b1cb001b0d8e0c246d3f56c96a9df292d0af8b0b01bb1624 | True | 0.108885 | 0.0477722 | 0.107845 | True | True | warn | invalid_for_rc_claims | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1b-warmup60-omega0.5 | warmup_vortex | f07051e1eee7e7549ea2ffc85831515739cb7171e397f5ed65b94ba2fe7acf66 | True | 0.107586 | 0.062002 | 0.173532 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | 0c3e42ef2ff8fb02176d1acc70364037df19f5c4067e24140900241531bd4b7c | True | 0.162925 | 0.119092 | 0.126208 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 4e4895373843688b3cbe13bff3847efd681613264d222cec2b4b043a3808e648 | True | 0.0763573 | 0.227452 | 0.669303 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 9b881cc9a21d99a6615e0a294321cb506029b95e92d2fa957749b12204b0e23b | True | 0.102811 | 0.177221 | 0.262177 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | baseline-off | off | 50dd291a8c2c90ae47682fbf233cab3fc3b8ca0aecf3b5a66e95b44f242c654d | True | 0.0665818 | 2.05866 | 14.5736 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1a-seed-canonical | seed_only | ba43c3c3ccb368bed162d9c5c4a5f780b1dc2877235fd28ce2331880d181f792 | True | 0.0642455 | 1.38043 | 16.0022 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1a-seed-stronger | seed_only | 2716d63e0107981830e6c649f5431fe1fcb487fc22fb0cce9a31bdea00b96bfb | True | 0.0477885 | 1.31481 | 11.7379 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1b-warmup120-omega0.5 | warmup_vortex | 95198a727164ee9479385b4aa088e9b2ba46ca2f07664e9af1e4a8440a92050e | True | 0.135283 | 0.269883 | 0.827279 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1b-warmup60-omega0.5 | warmup_vortex | 78ba96e2b02e2240a1e63bdc7177f365ef6998dd36d72796d14021219d00372c | True | 0.133058 | 0.22367 | 0.88992 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1b-warmup60-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | ef473a86bf96f1cf85639437de3a79263d005ce21f03cb62961cd5d681a2c785 | True | 0.202815 | 0.310714 | 0.331929 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 3c03de79c8848bdac6e4b748a4a862e2dabda5d1c9761801092bb3ce8f9a2d9d | True | 0.0794548 | 0.885402 | 6.12378 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 94318af64b38aeccb91ac98d0fa4a0846c0b404b0dd0257db51ecf39176d56a1 | True | 0.129796 | 0.101386 | 0.209166 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |

## Artifacts

- `comparison_metrics.tsv`: `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/comparison_metrics.tsv`
- `comparison_summary.json`: `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/comparison_summary.json`
- `comparison_panel.png`: `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/comparison_panel.png`
- `threshold_default_manifest.json`: `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/threshold_default_manifest.json`
- upstream run ledger: `outputs/v17-iter5-rotation-matrix-claim1-cuda/iteration5_run_ledger.json`