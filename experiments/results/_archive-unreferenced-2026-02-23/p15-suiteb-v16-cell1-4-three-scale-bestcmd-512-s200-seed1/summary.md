# v16 Cell-1..4 Three-Scale Suite-B Comparison

Envelope (same for all):
- sim: `simulation-v16-cuda.py`
- cells: `cell-1..cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- profile: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `operator_diagnostics=on`
- conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`

| cell | d=0.01 | d=0.02 | d=0.05 | pass@0.01 | pass@0.02 | pass@0.05 | d02-d01 | d05-d02 | d05-d01 |
|---|---:|---:|---:|---|---|---|---:|---:|---:|
| cell-1 | 0.378427627139 | 0.867626846074 | 0.415043908651 | false | true | false | 0.489199218934 | -0.452582937423 | 0.036616281511 |
| cell-2 | 0.454989486671 | 0.443662169559 | 0.469979242974 | false | false | false | -0.011327317112 | 0.026317073415 | 0.014989756304 |
| cell-3 | 0.543441104244 | 0.399090679728 | 0.386437066134 | false | false | false | -0.144350424517 | -0.012653613593 | -0.157004038110 |
| cell-4 | 0.521356979587 | 0.463001352941 | 0.554688497155 | false | false | false | -0.058355626645 | 0.091687144214 | 0.033331517569 |
