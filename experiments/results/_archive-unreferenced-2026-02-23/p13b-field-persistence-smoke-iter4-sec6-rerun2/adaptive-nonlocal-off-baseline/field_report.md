# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[32, 32]`
- rg_base_grid_shape: `[64, 64]`
- rg_field_downsample: `4`
- frames: `2` (`10` -> `20`)
- support_mode: `topq`
- support_q: `0.05`
- support_tau: `0.0`
- tail_fraction: `0.25`

## 1) Identity Persistence (External)

- Identity persistence is scored separately by `score_persistence.py` (Paper-13).
- This report covers the field-persistence axis only.

## 2) Field Persistence (Full vs Tail)

| metric | full_median | tail_median |
|---|---:|---:|
| Rg_median | 4.59085 | 5.13743 |
| Aq_median | 0.0507812 | 0.0507812 |
| perimeter_median | 0.110352 | 0.111328 |
| p2r_median | 1.7963 | 1.8213 |
| Hn_median | 0.992478 | 0.991666 |
| ring_median | 1.27091 | 1.31632 |
| cortexJ_median | 0.980194 | 0.965693 |
| R_M_median | 0.56419 | 0.56419 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `nan`
- delta_Rg_tail: `nan`
- delta_RM_tail: `nan`
- delta_p2r_tail: `nan`
- delta_Hn_tail: `nan`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun2/adaptive-nonlocal-off-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun2/adaptive-nonlocal-off-baseline/field_scores.json`