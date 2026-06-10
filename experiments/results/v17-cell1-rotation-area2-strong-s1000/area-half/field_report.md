# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `200`
- fp_mask_update_events: `39`
- fp_mask_update_event_frac: `0.19597989949748743`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[256, 256]`
- rg_base_grid_shape: `None`
- rg_field_downsample: `4`
- frames: `200` (`5` -> `1000`)
- support_mode: `topq`
- support_q: `0.05`
- support_tau: `0.0`
- tail_fraction: `0.25`
- fp_tail_samples: `50`

## 1) Identity Persistence (External)

- Identity persistence is scored separately by `score_persistence.py` (Paper-13).
- This report covers the field-persistence axis only.

## 2) Field Persistence (Full vs Tail)

| metric | full_median | tail_median |
|---|---:|---:|
| Rg_median | 23.4619 | 21.2584 |
| Aq_median | 0.0500031 | 0.0500031 |
| perimeter_median | 0.015686 | 0.0212402 |
| p2r_median | 28.396 | 32.477 |
| Hn_median | 0.901021 | 0.878554 |
| ring_median | 0.831753 | 0.519914 |
| cortexJ_median | 0.657325 | 0.601625 |
| R_M_median | 0.56419 | 0.56419 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `0.315669`
- delta_Rg_tail: `-0.592388`
- delta_RM_tail: `0`
- delta_p2r_tail: `-4.81576`
- delta_Hn_tail: `-0.00867394`

## 4) Artifacts

- `field_series.npz`: `outputs/v17-cell1-rotation-area2-strong-s1000/area-half/field_series.npz`
- `field_scores.json`: `outputs/v17-cell1-rotation-area2-strong-s1000/area-half/field_scores.json`