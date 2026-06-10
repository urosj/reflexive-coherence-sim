# Paper-16 Iteration-5 Rotation Matrix Summary

- manifest: `outputs/v17-iter5-rotation-matrix-smoke3/matrix_manifest.json`
- row_count: `7`
- non_attributable_rows: `0`
- reporting rule: rows with `frg_envelope_clean=false` are marked `n/a (envelope-dirty)` for FRG/OCR/LCE attribution fields.

## Comparison Table

| condition | case_id | group | rotation_mode | frg_envelope_clean | OCR_active(attrib) | FRG1(attrib) | LCE_C_auc(attrib) | validity | sidecar(rb) |
|---|---|---|---|---|---:|---:|---:|---|---|
| blob | baseline-off | baseline | off | True | 0.0983465 | 0.277043 | 0.225074 | valid | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/baseline-off/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| blob | r1a-seed-canonical | R1a_seed_only | seed_only | True | 0.0905585 | 0.39118 | 0.209652 | valid | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r1a-seed-canonical/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| blob | r1a-seed-stronger | R1a_seed_only | seed_only | True | 0.103291 | 0.345889 | 0.234861 | valid | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r1a-seed-stronger/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| blob | r1b-warmup8-omega0.5 | R1b_warmup | warmup_vortex | True | 0.0997915 | 0.285366 | 0.217785 | valid | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r1b-warmup8-omega0.5/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| blob | r2-reflexive_J2-omega0.5-sigma0.05 | R2_stateless | reflexive_J2 | True | 3.65445 | 3.30435 | 0.524054 | invalid_for_rc_claims | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| blob | r2-reflexive_gradC-omega0.5-sigma0.05 | R2_stateless | reflexive_gradC | True | 0.415289 | 0.76058 | 0.111506 | invalid_for_rc_claims | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |
| blob | r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | R2B_memory | reflexive_J2_memory | True | 4.08899 | 0.596629 | 0.0567725 | invalid_for_rc_claims | `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/rb/rotation_config.json` |

## Artifacts

- `comparison_metrics.tsv`: `outputs/v17-iter5-rotation-matrix-smoke3/summary/comparison_metrics.tsv`
- `comparison_summary.json`: `outputs/v17-iter5-rotation-matrix-smoke3/summary/comparison_summary.json`
- `comparison_panel.png`: `outputs/v17-iter5-rotation-matrix-smoke3/summary/comparison_panel.png`
- `threshold_default_manifest.json`: `outputs/v17-iter5-rotation-matrix-smoke3/summary/threshold_default_manifest.json`