# Cross-Version Suite-B (Best Header Profiles)

Envelope:
- grid: `512x512`, `dx=0.1`, `steps=200`, `seed=1`
- suite: `B` (`beta*=1.0`, `delta=0.05`)
- field: `configs/landscapes/cell-4.json` compiled to `outputs/landscapes/cell-4-nx512/init_field.npz`
- common sim args: `--metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6`
- mode sweep: `k_iso_eps in {0, 1e-3}`

Version profiles used (from file-header “Best full-vX run” quick commands):
- `v12`: no extra flags (header identity flags are not accepted by current v12 CLI; defaults used)
- `v13`: `--identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9`
- `v14`: `--closure-softness 0.8 --spark-softness 0.08 --collapse-softness 0.5 --identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9`
- `v15`: `--closure-mode soft --closure-softness 0.8 --spark-softness 0.08 --collapse-softness 0.5 --identity-cap-fraction 0.25 --coherence-bg-floor 0.02 --identity-birth-gate-fraction 0.9`
- `v16`: `--closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50`

## Results

| mode | sim | FRG_ratio_B | FRG1_B | FRG2_B | gain_stability_pass_B | regime_B | detK_used_floor_frac_median_ref |
|---|---|---:|---:|---:|---|---|---:|
| kisoeps0 | simulation-v12-cuda | 0.578073867296 | 5.421320672861 | 3.133923807212 | False | saturated/kink | 0.563499450684 |
| kisoeps0 | simulation-v13-cuda | 0.578073867296 | 5.421320672861 | 3.133923807212 | False | saturated/kink | 0.563499450684 |
| kisoeps0 | simulation-v14-cuda | 0.643940075465 | 4.313420975803 | 2.777584628672 | False | saturated/kink | 0.563524246216 |
| kisoeps0 | simulation-v15-cuda | 0.516349821434 | 5.462571527211 | 2.820597832646 | False | saturated/kink | 0.563566207886 |
| kisoeps0 | simulation-v16-cuda | 0.488599973199 | 2.785453057043 | 1.360972289018 | False | saturated/kink | 0.571289062500 |
| kisoeps1e-3 | simulation-v12-cuda | 0.525808766250 | 6.360771019874 | 3.344549162357 | False | saturated/kink | 0.559188842773 |
| kisoeps1e-3 | simulation-v13-cuda | 0.525808766250 | 6.360771019874 | 3.344549162357 | False | saturated/kink | 0.559188842773 |
| kisoeps1e-3 | simulation-v14-cuda | 0.485012678685 | 7.956867772302 | 3.859181752188 | False | saturated/kink | 0.555057525635 |
| kisoeps1e-3 | simulation-v15-cuda | 0.400874835105 | 7.045353171399 | 2.824304790839 | False | saturated/kink | 0.555036544800 |
| kisoeps1e-3 | simulation-v16-cuda | 0.678279896132 | 3.648811294122 | 2.474915345583 | False | saturated/kink | 0.000000000000 |

## Delta by version

`Delta(FRG_ratio_B) = FRG_ratio_B(k_iso_eps=1e-3) - FRG_ratio_B(k_iso_eps=0)`

- `simulation-v12-cuda`: `-0.052265101046`
- `simulation-v13-cuda`: `-0.052265101046`
- `simulation-v14-cuda`: `-0.158927396780`
- `simulation-v15-cuda`: `-0.115474986329`
- `simulation-v16-cuda`: `+0.189679922933`

