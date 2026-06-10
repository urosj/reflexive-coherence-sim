# Paper-15 Iteration-5 Efficacy Summary

- runs_root: `outputs/p15-iter5-efficacy/runs`
- thresholds_file: `experiments/scripts/landscape_readback_thresholds.json`

## Metrics Table

| condition | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | pass_count | all_pass | decision |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| blob | 0.00607053543820865 | 0.4146060603395605 | 0.21862975307419685 | 0.527319241051645 | 41.03998593265925 | -0.08763578963290589 | 4 | False | Weak-effective |
| cell-0 | 6.303960365324333e-07 | 0.1903557540509983 | 0.1330270763885486 | 0.6988340176583809 | 0.1784220685844172 | 0.15362549898423447 | 5 | False | Effective |
| cell-1 | 2.9399214454406267e-06 | 0.37192927579471957 | 0.21589116154787022 | 0.5804629417406966 | 0.4745117988926229 | -0.7546712388744763 | 4 | False | Weak-effective |
| cell-2 | 3.5049146289247383e-06 | 0.3888976400441314 | 0.1957577895774567 | 0.5033658459710353 | 0.30998708938556635 | 0.10530846455494289 | 4 | False | Weak-effective |
| cell-3 | 3.043024105288912e-06 | 0.3016026616244313 | 0.17561887015552463 | 0.5822855448591187 | 0.11060857018351249 | -0.019708755416396967 | 4 | False | Weak-effective |
| cell-4 | 4.418875506009784e-06 | 0.166317140188749 | 0.1361338337853506 | 0.818519568278034 | 0.15230109416338142 | 0.11123552695563667 | 5 | False | Effective |

## Directionality Checks

- cell0_to_cell4_present: `True`
- movement_non_degenerate: `False`
- delta_OCR_active: `3.7884794694773507e-06`
- delta_FRG1: `-0.024038613862249314`
- delta_FRG2: `0.0031067573968019957`
- delta_LCE_auc: `-0.02612097442103578`
- delta_DeltaRLI_auc: `-0.0423899720285978`

## Thresholds Used

- `DeltaRLI_auc_abs_min` = `0.01`
- `FRG1_min` = `0.005`
- `FRG2_min` = `0.005`
- `FRG_saturation_ratio_min` = `0.6`
- `LCE_auc_min` = `0.01`
- `OCR_active_min` = `0.05`