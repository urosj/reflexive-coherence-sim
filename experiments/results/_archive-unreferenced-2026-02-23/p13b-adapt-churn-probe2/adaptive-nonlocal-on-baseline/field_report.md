# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `120`
- fp_mask_update_events: `0`
- fp_mask_update_event_frac: `0.0`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[128, 128]`
- rg_base_grid_shape: `[128, 128]`
- rg_field_downsample: `4`
- frames: `120` (`1` -> `120`)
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
| Rg_median | 71.6038 | 79.9922 |
| Aq_median | 0.0500488 | 0.0500488 |
| perimeter_median | 0.0242004 | 0.0259399 |
| p2r_median | 3.67562 | 2.83954 |
| Hn_median | 0.975067 | 0.956019 |
| ring_median | 1.02859 | 1.1208 |
| cortexJ_median | 0.910272 | 0.952771 |
| R_M_median | 0.537743 | 0.537743 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `nan`
- delta_Rg_tail: `-0.282931`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.185109`
- delta_Hn_tail: `0.00662119`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-adapt-churn-probe2/adaptive-nonlocal-on-baseline/field_scores.json`