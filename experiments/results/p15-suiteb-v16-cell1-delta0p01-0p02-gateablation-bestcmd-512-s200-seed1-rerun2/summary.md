# v16 Cell-1 Suite-B Gate Ablation (delta=0.01 and 0.02)

Envelope:
- sim: `simulation-v16-cuda.py`
- cell: `cell-1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- profile: `closure=soft`, `operator_diagnostics=on`, gate modes per row
- conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`, `domain_adapt_strength=0.3`
- Suite B: `beta*=1.0`, `delta in {0.01, 0.02}`

| delta | mode | FRG_ratio_B | pass_B | regime_B | detK_used_floor_frac | FRG_noise | overlap(rb,ref) | overlap(rb2,ref) |
|---:|---|---:|---|---|---:|---:|---:|---:|
| 0.01 | control | 0.378427627139 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.938766836388 | 0.935331842858 |
| 0.01 | A-domain-fixed | 0.562116370912 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.919180087848 | 0.925099175023 |
| 0.01 | B-nonlocal-off | 0.297367824302 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.903019904925 | 0.954376068495 |
| 0.01 | C-both-off | 0.297738915568 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.908429193806 | 0.938479739722 |
| 0.02 | control | 0.867626846074 | true | linear-ish | 0.000000000000 | 0.000000000000 | 0.935331842858 | 0.917776193209 |
| 0.02 | A-domain-fixed | 0.583846118748 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.925099175023 | 0.910230253570 |
| 0.02 | B-nonlocal-off | 0.497420952284 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.954376068495 | 0.962569290888 |
| 0.02 | C-both-off | 0.573890649689 | false | transport-dominated concavity | 0.000000000000 | 0.000000000000 | 0.938479739722 | 0.939914205579 |

## Gate Effect vs Control

| delta | A-control | B-control | C-control |
|---:|---:|---:|---:|
| 0.01 | 0.183688743772 | -0.081059802838 | -0.080688711572 |
| 0.02 | -0.283780727326 | -0.370205893790 | -0.293736196385 |
