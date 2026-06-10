# Suite-A Follow-up (Interesting Versions: v14/v15/v16)

Envelope: `cell-4`, `512x512`, `dx=0.1`, `steps=200`, `seed=1`, `beta triplet=0/1/2`, `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`

Version profiles: exact file-header best commands (`v14/v15/v16`) plus compiled init field.

| mode | sim | decision_loose | decision_strict | paper15_effective | strict_failed_thresholds | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| kisoeps0 | simulation-v14-cuda | Weak-effective | Not-effective | False | FRG_ratio | 0.051241515758 | 0.335782975470 | 0.160201701165 | 0.477098938505 | 34.293188874280 | -2.642533908375 |
| kisoeps0 | simulation-v15-cuda | Weak-effective | Not-effective | False | OCR_active,FRG_ratio | 0.047880156093 | 0.303013284194 | 0.177000765986 | 0.584135334055 | 27.194069198488 | -0.915711538640 |
| kisoeps0 | simulation-v16-cuda | Effective | Not-effective | False | |DeltaRLI_auc| | 0.070302933685 | 0.218642313400 | 0.148665749950 | 0.679949583579 | 15.462106962957 | -0.005170262367 |
| kisoeps1e-3 | simulation-v14-cuda | Weak-effective | Not-effective | False | FRG_ratio | 0.054324079369 | 0.324476818539 | 0.158655659330 | 0.488958379349 | 36.029439532737 | -2.669489181639 |
| kisoeps1e-3 | simulation-v15-cuda | Weak-effective | Not-effective | False | FRG_ratio | 0.055995378289 | 0.356236759934 | 0.184966655084 | 0.519223942857 | 36.759333388241 | -0.983678899626 |
| kisoeps1e-3 | simulation-v16-cuda | Effective | Effective | True |  | 0.073333442546 | 0.199251704898 | 0.135152197379 | 0.678298825337 | 15.363669466467 | -0.346343850053 |

## Notes

- `v16` is the only strict-effective case, and only in `k_iso_eps=1e-3` mode.
- `v14` and `v15` remain strict-fail due to `FRG_ratio` under both k_iso modes.
- `v15` improves OCR above threshold at `k_iso_eps=1e-3`, but strict still fails on ratio.
