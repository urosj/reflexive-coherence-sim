# Field Persistence Report

## 0) Run Metadata

- schema: `FieldPersistenceSample` `13B.1.1`
- source_field: `C_direct` (post_core_pre_closure__C_field)
- fp_mask_available: `True`
- fp_mask_is_synthetic: `False`
- fp_mask_evidence_source: `telemetry`
- fp_mask_frames_seen: `20`
- fp_mask_update_events: `7`
- fp_mask_update_event_frac: `0.3684210526315789`
- rg_coordinate_space: `pixel_index`
- rg_grid_shape: `[256, 256]`
- rg_base_grid_shape: `[512, 512]`
- rg_field_downsample: `4`
- frames: `20` (`10` -> `200`)
- support_mode: `topq`
- support_q: `0.05`
- support_tau: `0.0`
- tail_fraction: `0.25`
- fp_tail_samples: `5`

## 1) Identity Persistence (External)

- Identity persistence is scored separately by `score_persistence.py` (Paper-13).
- This report covers the field-persistence axis only.

## 2) Field Persistence (Full vs Tail)

| metric | full_median | tail_median |
|---|---:|---:|
| Rg_median | 25.3658 | 25.2464 |
| Aq_median | 0.0500031 | 0.0500031 |
| perimeter_median | 0.0156097 | 0.0118408 |
| p2r_median | 7.11434 | 8.98831 |
| Hn_median | 0.91142 | 0.911097 |
| ring_median | 1.02353 | 1.1078 |
| cortexJ_median | 0.786078 | 0.897664 |
| R_M_median | 0.56419 | 0.56419 |
| mask_churn_median | 0 | 0 |

## 3) Failure-Mode Classifier

- mode: `undetermined`
- corr(R_M, R_g) tail: `0.693319`
- delta_Rg_tail: `0.0521017`
- delta_RM_tail: `0`
- delta_p2r_tail: `0.646109`
- delta_Hn_tail: `4.34246e-05`

## 4) Artifacts

- `field_series.npz`: `outputs/p13b-cell1-single-v16-aon-anim/adaptive-nonlocal-on-baseline/field_series.npz`
- `field_scores.json`: `outputs/p13b-cell1-single-v16-aon-anim/adaptive-nonlocal-on-baseline/field_scores.json`