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
| Rg_median | 26.834 | 27.3034 |
| Aq_median | 0.0500031 | 0.0500031 |
| perimeter_median | 0.0136261 | 0.02005 |
| p2r_median | 4.22602 | 7.68806 |
| Hn_median | 0.911732 | 0.907053 |
| ring_median | 1.39943 | 0.916453 |
| cortexJ_median | 0.768022 | 0.525438 |
| R_M_median | 0.56419 | 0.56419 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `internal_implosion`
- corr(R_M, R_g) tail: `-0.550058`
- delta_Rg_tail: `-0.120907`
- delta_RM_tail: `0`
- delta_p2r_tail: `0.381701`
- delta_Hn_tail: `-0.00195103`

## 4) Artifacts

- `field_series.npz`: `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-full/field_series.npz`
- `field_scores.json`: `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-full/field_scores.json`