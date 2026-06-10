# Cross-Version Suite-B Micro Probe (Best Header Profiles)

Envelope:
- grid: `512x512`, `dx=0.1`, `steps=200`, `seed=1`
- suite: `B` (micro; `beta*=1.0`, `delta=0.01`)
- field: `outputs/landscapes/cell-4-nx512/init_field.npz`
- common sim args: `--metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3`
- diagnostics: `--run-noise-floor` enabled

Version profiles used (from file-header best commands):
- v12: defaults
- v13: identity-cap/coherence/birth-gate trio
- v14: closure-softness + spark/collapse + identity trio
- v15: closure-mode soft + closure-softness + spark/collapse + identity trio
- v16: closure-mode soft + nonlocal on + domain adaptive + operator diagnostics

| sim | FRG_ratio_B | FRG1_B | FRG2_B | pass_B | regime_B | detK_used_floor_frac | mask_overlap_rb_ref | mask_overlap_rb2_ref | FRG_noise |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|
| simulation-v12-cuda | 0.570588852209 | 27.019827599658 | 15.417212416970 | false | clamp-dominated concavity | 0.559188842773 | 0.855344170597 | 0.857973404706 | 0.000000000000 |
| simulation-v13-cuda | 0.570588852209 | 27.019827599658 | 15.417212416970 | false | clamp-dominated concavity | 0.559188842773 | 0.855344170597 | 0.857973404706 | 0.000000000000 |
| simulation-v14-cuda | 0.511243612826 | 37.796951014845 | 19.323449790648 | false | clamp-dominated concavity | 0.555057525635 | 0.871235785612 | 0.844638918298 | 0.000000000000 |
| simulation-v15-cuda | 0.516125255447 | 32.630018150650 | 16.841176453238 | false | clamp-dominated concavity | 0.555036544800 | 0.865376443071 | 0.848540440091 | 0.000000000000 |
| simulation-v16-cuda | 0.376683060965 | 21.480159630314 | 8.091212279556 | false | transport-dominated concavity | 0.000000000000 | 0.887401360097 | 0.926797042956 | 0.000000000000 |

Notes:
- This run is cross-version micro (control/best-profile) only; domain/nonlocal A/B/C gate ablations are implemented only in v16.
- Per-version artifacts live under `outputs/p15-suiteb-microgate-cross-version-bestcmd-cell4-512-s200-seed1/v*/simulation-v*-cuda/seed-1/` (`scores.json`, `scores_B.json`, `tierC_scores.json`, `report.md`, `report_B.md`).
