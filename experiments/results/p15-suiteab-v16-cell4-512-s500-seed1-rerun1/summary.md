# v16 cell-4 suite comparison (512x512, steps=500, seed=1)

Envelope:
- sim: simulations/active/simulation-v16-cuda.py
- nx=512, ny=512, dx=0.1, steps=500, seed=1
- closure-mode=soft, nonlocal-mode=off, domain-mode=fixed
- metric-blend=0.0225 (set via CLI)
- kappa_grad=2.0 (simulation constant in source)

## Suite A (beta 0.0,1.0,2.0)
- frg_suite: A
- OCR_active_median_rb: 0.006535819660726243
- FRG1_A: 0.6383453404982632
- FRG2_A: 0.3455615258625238
- FRG_ratio_A: 0.5413394661771213
- FRG_inc_1to2: 0.581848651406869
- LCE_C_auc: 176.05543251156917
- DeltaRLI_auc: -0.46746653991645043
- decision_loose: Weak-effective
- decision_strict: Not-effective
- strict_failed_thresholds: OCR_active, FRG_ratio

## Suite B delta=0.1 (beta 1.0,1.1,1.2)
- frg_suite: B
- FRG1_B: 5.197253635139935
- FRG2_B: 2.36848308313372
- FRG_ratio_B: 0.4557182022288379
- gain_stability_pass_B: False
- decision_gain_stability: Fail
- margin_ratio_min_B: -0.34428179777116213
- margin_ratio_max_B: 0.794281797771162
- OCR_active_B (informational): 0.013046256865915505

## Suite B delta=0.05 (beta 1.0,1.05,1.1)
- frg_suite: B
- FRG1_B: 10.962864377465861
- FRG2_B: 5.137943178235218
- FRG_ratio_B: 0.46866795039403913
- gain_stability_pass_B: False
- decision_gain_stability: Fail
- margin_ratio_min_B: -0.3313320496059609
- margin_ratio_max_B: 0.7813320496059608
- OCR_active_B (informational): 0.026234618430887764

## Quick read
- Suite A: strong efficacy signals (high LCE/DeltaRLI effect), but strict fails on OCR_active and FRG_ratio_A.
- Suite B: gain-stability fails at both delta=0.1 and delta=0.05; reducing delta only changes FRG_ratio_B from 0.456 to 0.469 (still far below 0.8).
