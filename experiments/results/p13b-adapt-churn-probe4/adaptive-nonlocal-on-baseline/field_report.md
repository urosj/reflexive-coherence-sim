# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `40`
- fp_mask_update_events: `2`
- fp_mask_update_event_frac: `0.05128205128205128`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[256, 256]`
- rg_base_grid_shape: `[256, 256]`
- rg_field_downsample: `4`
- frames: `40` (`5` -> `200`)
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
| Rg_median | 30.9663 | 25.9638 |
| Aq_median | 0.0500031 | 0.0500031 |
| perimeter_median | 0.020813 | 0.00999451 |
| p2r_median | 5.61715 | 8.8042 |
| Hn_median | 0.909478 | 0.896681 |
| ring_median | 1.15392 | 1.16508 |
| cortexJ_median | 0.894955 | 0.831431 |
| R_M_median | 0.550966 | 0.550966 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `internal_implosion`
- corr(R_M, R_g) tail: `nan`
- delta_Rg_tail: `-1.36625`
- delta_RM_tail: `0`
- delta_p2r_tail: `1.59996`
- delta_Hn_tail: `-0.00332389`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline/field_scores.json`