# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `200`
- fp_mask_update_events: `79`
- fp_mask_update_event_frac: `0.3969849246231156`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[256, 256]`
- rg_base_grid_shape: `[512, 512]`
- rg_field_downsample: `4`
- frames: `200` (`10` -> `2000`)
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
| Rg_median | 21.5842 | 19.059 |
| Aq_median | 0.0500031 | 0.0500031 |
| perimeter_median | 0.0211945 | 0.0393066 |
| p2r_median | 20.1949 | 16.9226 |
| Hn_median | 0.874431 | 0.830588 |
| ring_median | 0.381335 | 0.251046 |
| cortexJ_median | 0.658756 | 0.713705 |
| R_M_median | 0.56419 | 0.56419 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `0.220466`
- delta_Rg_tail: `1.04204`
- delta_RM_tail: `0`
- delta_p2r_tail: `-1.31585`
- delta_Hn_tail: `-0.00838038`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-cell1-single-v16-aon-anim-s2000/adaptive-nonlocal-on-baseline/field_scores.json`