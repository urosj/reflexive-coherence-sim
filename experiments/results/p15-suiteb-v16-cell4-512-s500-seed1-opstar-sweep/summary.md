# v16 Suite-B Operating-Point Sweep (cell-4, 512x512, 500 steps, seed=1)

Envelope:
- sim: simulations/active/simulation-v16-cuda.py
- nx=512, ny=512, dx=0.1, steps=500, seed=1
- closure-mode=soft, nonlocal-mode=off, domain-mode=fixed
- metric-blend=0.0225
- beta_delta=0.05

## Sweep over beta_star

| beta_star | beta_triplet | FRG1_B | FRG2_B | FRG_ratio_B | decision_gain_stability | margin_ratio_min_B | deg_detK_frac_ref | deg_detg_frac_ref | detK_mean_median_ref | detg_mean_median_ref |
|---:|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 0.2 | [0.2, 0.25, 0.30] | 10.5160 | 5.3938 | 0.5129 | Fail | -0.2871 | 1.0000 | 0.0000 | 0.027540 | 66.6758 |
| 0.5 | [0.5, 0.55, 0.60] | 11.1659 | 5.5385 | 0.4960 | Fail | -0.3040 | 1.0000 | 0.0000 | 0.028139 | 66.6929 |
| 1.0 | [1.0, 1.05, 1.10] | 10.9629 | 5.1379 | 0.4687 | Fail | -0.3313 | 1.0000 | 0.0000 | 0.029862 | 66.6732 |
| 1.5 | [1.5, 1.55, 1.60] | 11.7970 | 5.7473 | 0.4872 | Fail | -0.3128 | 1.0000 | 0.0000 | 0.029337 | 66.7208 |

## Correlation check (across beta_star sweep)

- corr(FRG_ratio_B, detK_mean_median_ref) = -0.9602
- corr(FRG_ratio_B, detg_mean_median_ref) = -0.0334
- corr with `deg_detK_frac_ref` / `deg_detg_frac_ref` not informative here because they are constant (1.0 / 0.0).

## Blend nudge test (beta_star=1.0, beta_delta=0.05)

Path:
- outputs/p15-suiteb-v16-cell4-512-s500-seed1-blend-nudge/betaStar1p0-blend0p025/simulation-v16-cuda/seed-1/tierC_scores.json

Comparison vs blend=0.0225:
- FRG_ratio_B: 0.4687 -> 0.5012 (delta +0.0325)
- decision_gain_stability: Fail -> Fail
- deg_detK_frac_ref: 1.0 -> 1.0
- detK_mean_median_ref: 0.029862 -> 0.029172

Interpretation:
- No tested beta_star reached gain-stability pass band.
- Gain stability improves modestly at blend=0.025 for beta_star=1, but remains in fail regime.
