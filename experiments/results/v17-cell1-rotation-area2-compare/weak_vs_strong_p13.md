# Cell-1 Area Sweep: Weak vs Strong Rotation Comparison (Paper-13* + Rotation Audits)

| area | id_score (weak->strong) | I_mass_cv (weak->strong) | Rg_tail (weak->strong) | p2r_tail (weak->strong) | score_org (weak->strong) | forcing_like weak/strong | cfl_status weak/strong |
|---|---|---|---|---|---|---|---|
| area-half | 0.7122 -> 0.7536 | 0.3369 -> 0.2805 | 20.953 -> 21.258 | 33.380 -> 32.477 | 0.2447 -> 0.2669 | False/False | ok/ok |
| area-full | 0.7525 -> 0.7576 | 0.2821 -> 0.2752 | 21.887 -> 21.096 | 30.645 -> 33.089 | 0.2363 -> 0.2085 | False/False | ok/ok |

## Row Table

| strength | area | id_score | stable_frac | I_mass_cv | field_mode | Rg_tail | Aq_tail | p2r_tail | Hn_tail | score_field | score_org | decision_org | forcing_like | rot_cfl_status | theta_rot_med | theta_rot_q90 | video |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---|
| weak | area-half | 0.712165 | 0.9990 | 0.3369 | undetermined | 20.9528 | 0.0500 | 33.3800 | 0.8802 | 0.343586 | 0.244690 | Pass | False | ok | 0.013621407095342875 | 0.025914315693080427 | `outputs/v17-cell1-rotation-area2-s1000/area-half/simulation_output.mp4` |
| weak | area-full | 0.752539 | 0.9990 | 0.2821 | undetermined | 21.8872 | 0.0500 | 30.6452 | 0.8752 | 0.314022 | 0.236313 | Pass | False | ok | 0.011744324583560228 | 0.020858703181147575 | `outputs/v17-cell1-rotation-area2-s1000/area-full/simulation_output.mp4` |
| strong | area-half | 0.753610 | 0.9990 | 0.2805 | undetermined | 21.2584 | 0.0500 | 32.4770 | 0.8786 | 0.354193 | 0.266923 | Pass | False | ok | 0.02755794581025839 | 0.051406699046492574 | `outputs/v17-cell1-rotation-area2-strong-s1000/area-half/simulation_output.mp4` |
| strong | area-full | 0.757560 | 0.9990 | 0.2752 | undetermined | 21.0962 | 0.0500 | 33.0890 | 0.8798 | 0.275221 | 0.208496 | Pass | False | ok | 0.02345709688961506 | 0.04353182017803192 | `outputs/v17-cell1-rotation-area2-strong-s1000/area-full/simulation_output.mp4` |
