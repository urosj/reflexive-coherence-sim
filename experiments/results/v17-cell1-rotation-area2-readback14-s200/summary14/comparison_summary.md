# Paper-15 Iteration-5 Efficacy Summary

- runs_root: `outputs/v17-cell1-rotation-area2-readback14-s200`
- thresholds_file: `experiments/scripts/landscape_readback_thresholds.json`

## Metrics Table

| condition | frg_suite | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | pass_count | all_pass | decision_loose | decision_strict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| baseline-off | B | 0.07640374522606301 | 7.219592011948278 | 6.263911847267249 | 0.8676268460738132 | None | None | 4 | False | Pass | Pass |
| gaussian-weak-half | B | 0.0721794919319001 | 8.356171352715652 | 4.966720620832029 | 0.5943775457904309 | None | None | 3 | False | Fail | Fail |
| gaussian-weak-full | B | 0.0726248129858833 | 14.415620463323641 | 7.103876641652528 | 0.49279021043359084 | None | None | 3 | False | Fail | Fail |
| gaussian-strong-half | B | 0.08298110310916497 | 9.806410168311679 | 4.80492167386515 | 0.4899776361987416 | None | None | 3 | False | Fail | Fail |
| gaussian-strong-full | B | 0.07159244419543687 | 10.48869780097774 | 4.596420246023733 | 0.4382260155874473 | None | None | 3 | False | Fail | Fail |
| ring-weak-half | B | 0.12248229568847335 | 1.4148488622919206 | 0.5223850548805637 | 0.3692161536137368 | None | None | 3 | False | Fail | Fail |
| ring-weak-full | B | 0.18108472552816732 | 0.2576912114319301 | 0.13349943782530738 | 0.5180597238181467 | None | None | 3 | False | Fail | Fail |
| ring-strong-half | B | 0.1569350646728696 | 0.05349233120077759 | 0.03322425794572843 | 0.6211031973985902 | None | None | 4 | False | Fail | Fail |
| ring-strong-full | B | 0.1254765753118199 | 2.3776901485132926 | 0.4405019504033538 | 0.18526465724669922 | None | None | 3 | False | Fail | Fail |

## Directionality Checks

- cell0_to_cell4_present: `False`
- movement_non_degenerate: `False`
- delta_OCR_active: `None`
- delta_FRG1: `None`
- delta_FRG2: `None`
- delta_LCE_auc: `None`
- delta_DeltaRLI_auc: `None`

## Thresholds Used

- `DeltaRLI_auc_abs_min` = `0.01`
- `FRG1_min` = `0.005`
- `FRG2_min` = `0.005`
- `FRG_saturation_ratio_min` = `0.6`
- `LCE_auc_min` = `0.01`
- `OCR_active_min` = `0.05`