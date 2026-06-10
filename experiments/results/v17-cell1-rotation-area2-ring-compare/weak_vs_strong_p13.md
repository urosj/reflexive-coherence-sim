# Cell-1 Ring Sweep: Weak vs Strong Rotation Comparison (Paper-13* + Rotation Audits)

| area | id_score (weak->strong) | I_mass_cv (weak->strong) | Rg_tail (weak->strong) | p2r_tail (weak->strong) | score_org (weak->strong) | forcing_like weak/strong | cfl_status weak/strong |
|---|---|---|---|---|---|---|---|
| area-half | 0.7274 -> 0.7122 | 0.3159 -> 0.3369 | 26.876 -> 25.079 | 6.409 -> 9.815 | 0.4768 -> 0.6182 | False/True | warn/warn |
| area-full | 0.7039 -> 0.7056 | 0.3485 -> 0.3461 | 25.288 -> 27.303 | 8.475 -> 7.688 | 0.4300 -> 0.4539 | False/True | warn/warn |

## Row Table

| strength | area | id_score | stable_frac | I_mass_cv | field_mode | Rg_tail | Aq_tail | p2r_tail | Hn_tail | score_field | score_org | decision_org | forcing_like | rot_cfl_status | theta_rot_med | theta_rot_q90 | video |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---|
| weak | area-half | 0.727407 | 0.9990 | 0.3159 | undetermined | 26.8761 | 0.0500 | 6.4086 | 0.9059 | 0.655437 | 0.476770 | Pass | False | warn | 0.2684527486562729 | 0.46620316803455353 | `outputs/v17-cell1-rotation-area2-ring-s1000/area-half/simulation_output.mp4` |
| weak | area-full | 0.703939 | 0.9990 | 0.3485 | undetermined | 25.2878 | 0.0500 | 8.4747 | 0.9038 | 0.610848 | 0.429999 | Pass | False | warn | 0.3189791440963745 | 0.43240906596183776 | `outputs/v17-cell1-rotation-area2-ring-s1000/area-full/simulation_output.mp4` |
| strong | area-half | 0.712194 | 0.9990 | 0.3369 | internal_implosion | 25.0795 | 0.0500 | 9.8154 | 0.9064 | 0.867957 | 0.618153 | Pass | True | warn | 5.1898345947265625 | 5.476763772964477 | `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-half/simulation_output.mp4` |
| strong | area-full | 0.705596 | 0.9990 | 0.3461 | internal_implosion | 27.3034 | 0.0500 | 7.6881 | 0.9071 | 0.643216 | 0.453850 | Pass | True | warn | 5.315100193023682 | 5.763212537765503 | `outputs/v17-cell1-rotation-area2-ring-strong-s1000/area-full/simulation_output.mp4` |
