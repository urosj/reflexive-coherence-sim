# Paper-16 Iteration-5 Rotation Matrix Summary

- manifest: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/matrix_manifest.json`
- row_count: `7`
- non_attributable_rows: `0`
- reporting rule: rows with `frg_envelope_clean=false` are marked `n/a (envelope-dirty)` for FRG/OCR/LCE attribution fields.

## Comparison Table

| tier | cell_id | case_id | rotation_mode | rotation_config_hash | frg_envelope_clean | OCR_active(attrib) | FRG1(attrib) | LCE_C_auc(attrib) | non_implosion_pass | forcing_like | rot_cfl_status_rb | validity | sidecar(rb) |
|---|---|---|---|---|---|---:|---:|---:|---|---|---|---|---|
| C | cell-4 | baseline-off | off | 5490107e1ccd1e40118af5d2dc5070076015a168271e700df5ff7cda032220c7 | True | 0.0770768 | 8.09121 | 14.2209 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1a-seed-canonical | seed_only | 4cf1cab0ac661683776aeb83b6a34a90a3c4e43a1d13dda4f9ed8a35265914c0 | True | 0.0623728 | 7.90492 | 20.7104 | True | False | ok | valid | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1a-seed-stronger | seed_only | 61ad14382dae055f45aa3cb5a18e1dd3cbd00584a66ca28fe3707b066557e0fe | True | 0.0514853 | 9.96148 | 19.7303 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r1b-warmup200-omega0.5 | warmup_vortex | ec4a21c155479a96e0aeafcaeaabe1dbabf505b767912d4c0afdcf252e2d58a4 | True | 0.138387 | 1.30634 | 0.688433 | True | False | warn | valid | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1b-warmup200-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | b4514167e583fd867da4affaf729840eae35173bf3d274abb76c3b8f3605f9cd | True | 0.144439 | 1.75173 | 0.383274 | True | False | warn | warning | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 99c7b0e03651a186f26e20e5ed280330537830da6307f391e777833ee7d66652 | True | 0.0987112 | 5.0064 | 6.23645 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| C | cell-4 | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 040e1cb1b728a4b6701620f63ef2492b04aa35b15939d69d381da2dd2265d255 | True | 0.141046 | 1.21828 | 0.85597 | True | False | ok | warning | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |

## Artifacts

- `comparison_metrics.tsv`: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/summary/comparison_metrics.tsv`
- `comparison_summary.json`: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/summary/comparison_summary.json`
- `comparison_panel.png`: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/summary/comparison_panel.png`
- `threshold_default_manifest.json`: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/summary/threshold_default_manifest.json`
- upstream run ledger: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/iteration5_run_ledger.json`