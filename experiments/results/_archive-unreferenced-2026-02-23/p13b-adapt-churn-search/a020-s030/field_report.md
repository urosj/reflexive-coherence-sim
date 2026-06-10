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
- rg_grid_shape: `[64, 64]`
- rg_base_grid_shape: `[64, 64]`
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
| Rg_median | 30.716 | 38.1114 |
| Aq_median | 0.0500488 | 0.0500488 |
| perimeter_median | 0.0788574 | 0.0889893 |
| p2r_median | 1.48331 | 1.40589 |
| Hn_median | 0.998639 | 0.998481 |
| ring_median | 1.11795 | 1.12366 |
| cortexJ_median | 0.938376 | 0.910524 |
| R_M_median | 0.528928 | 0.528928 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `nan`
- delta_Rg_tail: `0.533845`
- delta_RM_tail: `0`
- delta_p2r_tail: `-0.063127`
- delta_Hn_tail: `-0.000532537`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-adapt-churn-search/a020-s030/field_series.npz`
- `field_scores.json`: `outputs/p13b-adapt-churn-search/a020-s030/field_scores.json`