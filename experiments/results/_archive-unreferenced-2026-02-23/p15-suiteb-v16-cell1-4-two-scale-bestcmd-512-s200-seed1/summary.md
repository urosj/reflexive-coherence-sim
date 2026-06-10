# v16 Cell-1..4 Two-Scale Suite-B Comparison

Envelope (same for both):
- sim: `simulation-v16-cuda.py`
- cells: `cell-1..cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- profile: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `operator_diagnostics=on`
- conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`

| cell | FRG_ratio_B (d=0.01) | FRG_ratio_B (d=0.02) | d02-d01 | pass d=0.01 | pass d=0.02 | regime d=0.01 | regime d=0.02 |
|---|---:|---:|---:|---|---|---|---|
| cell-1 | 0.378427627139 | 0.867626846074 | 0.489199218934 | false | true | transport-dominated concavity | linear-ish |
| cell-2 | 0.454989486671 | 0.443662169559 | -0.011327317112 | false | false | transport-dominated concavity | transport-dominated concavity |
| cell-3 | 0.543441104244 | 0.399090679728 | -0.144350424517 | false | false | transport-dominated concavity | transport-dominated concavity |
| cell-4 | 0.521356979587 | 0.463001352941 | -0.058355626645 | false | false | transport-dominated concavity | transport-dominated concavity |
