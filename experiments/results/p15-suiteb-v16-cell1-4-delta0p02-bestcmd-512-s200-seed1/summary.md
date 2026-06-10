# v16 Cell-1..4 Suite-B (`delta=0.02`) + Paper-15 Attribute Comparison

Envelope:
- sim: `simulations/active/simulation-v16-cuda.py`
- cells: `cell-1..cell-4`
- grid: `512x512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B: `beta*=1.0`, `delta=0.02` (`1.00/1.02/1.04`)
- profile: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `operator_diagnostics=on`
- conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- diagnostics: `run_noise_floor` enabled

## Core Comparison

| cell | FRG_ratio_B | FRG1_B | FRG2_B | gain_stability_B | regime_B | FRG_noise | detK_used_floor_frac_ref | overlap(rb,ref) | overlap(rb2,ref) | OCR_active_A | FRG_ratio_A | LCE_C_auc | abs_DeltaRLI_auc | strict_A | strict_failed_thresholds |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| cell-1 | 0.867626846074 | 7.219592011948 | 6.263911847267 | Pass | linear-ish | 0.000000000000 | 0.000000000000 | 0.935331842858 | 0.917776193209 | 0.076403745226 | 0.867626846074 | 10.844877711573 | 0.394705111807 | Effective |  |
| cell-2 | 0.443662169559 | 11.592348521182 | 5.143086495196 | Fail | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.893398855048 | 0.911344415281 | 0.076889224244 | 0.443662169559 | 11.963627107900 | 5.650584642275 | Not-effective | FRG_ratio |
| cell-3 | 0.399090679728 | 15.061786978394 | 6.011018803119 | Fail | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.859554584169 | 0.898884582802 | 0.080337497110 | 0.399090679728 | 14.754119417602 | 2.471501495487 | Not-effective | FRG_ratio |
| cell-4 | 0.463001352941 | 9.179729454606 | 4.250227157118 | Fail | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.913576642336 | 0.908151382824 | 0.078778239482 | 0.463001352941 | 13.095316999414 | 0.877104474417 | Not-effective | FRG_ratio |

## Notes
- `strict_A` / `strict_failed_thresholds` come from TierB `scores.json` fields under this Suite-B run packet.
- In Suite B, OCR is reference-mask based (`ocr_mask_source=reference`), so treat OCR as informational for gain-stability interpretation.
