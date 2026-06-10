# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `8`
- fp_mask_update_events: `0`
- fp_mask_update_event_frac: `0.0`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[64, 64]`
- rg_base_grid_shape: `[128, 128]`
- rg_field_downsample: `4`
- frames: `8` (`10` -> `80`)
- support_mode: `topq`
- support_q: `0.05`
- support_tau: `0.0`
- tail_fraction: `0.25`
- fp_tail_samples: `3`

## 1) Identity Persistence (External)

- Identity persistence is scored separately by `score_persistence.py` (Paper-13).
- This report covers the field-persistence axis only.

## 2) Field Persistence (Full vs Tail)

| metric | full_median | tail_median |
|---|---:|---:|
| Rg_median | 12.6126 | 13.179 |
| Aq_median | 0.0500488 | 0.0500488 |
| perimeter_median | 0.0869141 | 0.081543 |
| p2r_median | 3.52632 | 3.4223 |
| Hn_median | 0.970243 | 0.963054 |
| ring_median | 0.985144 | 1.03727 |
| cortexJ_median | 0.821748 | 0.781806 |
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

- `field_series.npz`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun13-contractile-metric/adaptive-nonlocal-on-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-field-persistence-smoke-iter4-sec6-rerun13-contractile-metric/adaptive-nonlocal-on-baseline/field_scores.json`