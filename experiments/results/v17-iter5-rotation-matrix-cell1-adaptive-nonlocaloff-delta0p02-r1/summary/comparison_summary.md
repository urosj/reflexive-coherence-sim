# Paper-16 Iteration-5 Rotation Matrix Summary

- manifest: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/matrix_manifest.json`
- row_count: `7`
- non_attributable_rows: `0`
- reporting rule: rows with `frg_envelope_clean=false` are marked `n/a (envelope-dirty)` for FRG/OCR/LCE attribution fields.

## Comparison Table

| tier | cell_id | case_id | rotation_mode | rotation_config_hash | frg_envelope_clean | OCR_active(attrib) | FRG1(attrib) | LCE_C_auc(attrib) | non_implosion_pass | forcing_like | rot_cfl_status_rb | validity | sidecar(rb) |
|---|---|---|---|---|---|---:|---:|---:|---|---|---|---|---|
| C | cell-1 | baseline-off | off | c4437218a062adbc6d6591c8c523d9e5c7a2864ea5e8e12e78c6d37f8c316bd8 | True | 0.0762397 | 11.8628 | 11.7904 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1a-seed-canonical | seed_only | d8ef72b39bd440b41dca3062ad21406d003542e83999a5f9471d28131df4d282 | True | 0.0721627 | 7.44446 | 9.69218 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1a-seed-stronger | seed_only | 82c763bbfff9971cffd37c79c7bc03fbf533b66038438036bb47df4de68a0072 | True | 0.056231 | 5.25409 | 15.7555 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r1b-warmup200-omega0.5 | warmup_vortex | 8ea0cb0c824b2c99b9c7a8a56c5f42701b26f9ea29b0b8317103245d551cd8ab | True | 0.1194 | 7.38231 | 1.54239 | True | False | warn | warning | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1b-warmup200-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | 989ae4f7b876ae4b80b3d1a9f173872a93c735e832f79639eff42fd45fc34a0d | True | 0.00480889 | 2.92729 | 0.581762 | True | False | warn | warning | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 7e429b84135eaab7310dc87c66354ef5f51a4f72528abf8f3d658a6d85d6dd73 | True | 0.0974479 | 4.09125 | 5.23833 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-1 | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | fa04a75f4ff3ec000ac87441654469e70972385264fdf9038a50cd91bf8f2250 | True | 0.0664758 | 3.12262 | 1.66511 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |

## Artifacts

- `comparison_metrics.tsv`: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`
- `comparison_summary.json`: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_summary.json`
- `comparison_panel.png`: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_panel.png`
- `threshold_default_manifest.json`: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/threshold_default_manifest.json`
- upstream run ledger: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/iteration5_run_ledger.json`