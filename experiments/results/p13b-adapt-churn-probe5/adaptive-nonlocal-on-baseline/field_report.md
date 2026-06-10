# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `40`
- fp_mask_update_events: `7`
- fp_mask_update_event_frac: `0.1794871794871795`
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
| Rg_median | 45.0506 | 44.5533 |
| Aq_median | 0.0500031 | 0.0500031 |
| perimeter_median | 0.120255 | 0.122162 |
| p2r_median | 9.43944 | 9.90267 |
| Hn_median | 0.932152 | 0.925409 |
| ring_median | 0.979581 | 0.956724 |
| cortexJ_median | 0.825655 | 0.791707 |
| R_M_median | 0.56419 | 0.56419 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `0.770336`
- delta_Rg_tail: `0.562553`
- delta_RM_tail: `0`
- delta_p2r_tail: `4.39794`
- delta_Hn_tail: `-0.00346116`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline/field_scores.json`