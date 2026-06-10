# v12-v15 Suite-B Delta Sweep (Best Header Profiles)

Envelope:
- grid: `512x512`, `dx=0.1`, `steps=200`, `seed=1`
- suite: `B` with `beta*=1.0`
- deltas: `0.05`, `0.1`
- common sim args: `--metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3`
- diagnostics: `--run-noise-floor`

| delta | sim | FRG_ratio_B | FRG1_B | FRG2_B | pass_B | regime_B | detK_used_floor_frac | overlap(rb,ref) | overlap(rb2,ref) | FRG_noise |
|---:|---|---:|---:|---:|---|---|---:|---:|---:|---:|
| 0.05 | simulation-v12-cuda | 0.525808766250 | 6.360771019874 | 3.344549162357 | false | clamp-dominated concavity | 0.559188842773 | 0.808748757592 | 0.806754271719 | 0.000000000000 |
| 0.05 | simulation-v13-cuda | 0.525808766250 | 6.360771019874 | 3.344549162357 | false | clamp-dominated concavity | 0.559188842773 | 0.808748757592 | 0.806754271719 | 0.000000000000 |
| 0.05 | simulation-v14-cuda | 0.485012678685 | 7.956867772302 | 3.859181752188 | false | clamp-dominated concavity | 0.555057525635 | 0.840754482002 | 0.842823036564 | 0.000000000000 |
| 0.05 | simulation-v15-cuda | 0.400874835105 | 7.045353171399 | 2.824304790839 | false | clamp-dominated concavity | 0.555036544800 | 0.834313046007 | 0.834312902323 | 0.000000000000 |
| 0.1 | simulation-v12-cuda | 0.574255376190 | 3.344549162357 | 1.920625337416 | false | clamp-dominated concavity | 0.559188842773 | 0.806754271719 | 0.803028318102 | 0.000000000000 |
| 0.1 | simulation-v13-cuda | 0.574255376190 | 3.344549162357 | 1.920625337416 | false | clamp-dominated concavity | 0.559188842773 | 0.806754271719 | 0.803028318102 | 0.000000000000 |
| 0.1 | simulation-v14-cuda | 0.484187631019 | 3.859181752188 | 1.868568070263 | false | clamp-dominated concavity | 0.555057525635 | 0.842823036564 | 0.834573977378 | 0.000000000000 |
| 0.1 | simulation-v15-cuda | 0.611780004115 | 2.824304790839 | 1.727853196563 | false | clamp-dominated concavity | 0.555036544800 | 0.834312902323 | 0.826389891943 | 0.000000000000 |
