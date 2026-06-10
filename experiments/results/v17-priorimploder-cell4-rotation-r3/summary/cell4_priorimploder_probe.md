# Cell-4 Prior-Imploder Probe (r3)

Root: outputs/v17-priorimploder-cell4-rotation-r3

| case | status | non_implosion_pass | forcing_like | frg_envelope_clean | FRG_ratio_B | decision_gain_stability | notes |
|---|---|---|---|---|---:|---|---|
| baseline-off | complete | false | false | true | 0.518732132710475 | Fail |  |
| warmup-ring-half-cap2 | complete | false | false | true | 0.652798370985028 | Fail |  |
| warmup-ring-full-cap2 | complete | false | false | true | 0.5204070699595493 | Fail |  |
| warmup-ring-full-strong-cap1p5-w400 | complete | false | false | true | 0.529109994908579 | Fail |  |
| reflexive-gradc-cap1p5 | missing_scores |  |  |  |  |  |  raise RuntimeError( RuntimeError: Rotation envelope mismatch across baseline/rb/rb2 under strict policy: rot_outside_domain_l1_nonzero:baseline, rot_outside_domain_l1_nonzero:rb, rot_outside_domain_l1_nonzero:rb2  |
