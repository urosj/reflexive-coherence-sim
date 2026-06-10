# 16C - Rotations Iteration-5 Comparison Note

Date: 2026-02-23

Companion to:
- `experiments/papers/16A-Rotations-ImplementationChecklist.md`
- `experiments/papers/16B-Rotations-Runbook.md`
- `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
- `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
- `experiments/papers/16G-Rotations-UsersGuide.md`
- `experiments/papers/16H-Rotations-AgenticGuide.md`

## Scope

This note summarizes the CUDA-backed Iteration-5 matrix/report pack used for section-9/10/10A acceptance evidence.

Run profile (claim matrix, CUDA):
- lane: `simulation-v17-cuda.py`
- condition set: `cell-4`, `cell-1`
- matrix families: baseline, R1a, R1b, R2, R2B
- envelope: `seed=1`, `nx=128`, `ny=128`, `dx=0.1`, `steps=120`, `snapshot_interval=20`, `storage_mode=memory`
- solver policy: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`
- Tier-C triplet: `beta_star=1.0`, `beta_delta=0.1`
- warmup sweep: `warmup_steps={60,120}`, `omega=0.5`
- reflexive sweep: `sigma=0.05`, `memory_gamma=0.05`

Artifacts:
- `outputs/v17-iter5-rotation-matrix-claim1-cuda/`
- `outputs/v17-iter5-rotation-matrix-claim1-cuda/matrix_manifest.json`
- `outputs/v17-iter5-rotation-matrix-claim1-cuda/iteration5_run_ledger.tsv`
- `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/comparison_metrics.tsv`
- `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/comparison_summary.json`
- `outputs/v17-iter5-rotation-matrix-claim1-cuda/summary/comparison_panel.png`

## Matrix Coverage (9.3)

Stable cell ids and envelope fingerprints from `iteration5_run_ledger.tsv`:

| cell_id | envelope_hash | case_rows |
|---|---|---:|
| cell-4 | `12900fbdf89a6d2d640c4defae8c384e3e695886e2d550a54bb82d7a1837130d` | 8 |
| cell-1 | `f488cd4ef7330bc8533892f63641ecb4790bfe9ac61dede24619fbdf79551e26` | 8 |

All 16 runs include tier/hash/provenance fields:
- `tier`
- `cell_id`
- `envelope_hash`
- `rotation_config_hash`
- `rotation_config_json_rb`
- acceptance/safety fields (`non_implosion_pass`, `forcing_like`, `rot_cfl_status_rb`, `decision_strict`, `frg_envelope_clean`)

## Prior-Implosion Evidence Pair (9.5) - Current Status: Open

The claim-matrix packs above (`claim1` / `claim1-cuda`) are not valid 9.5 witnesses because their `baseline-off` rows already satisfy `non_implosion_pass=true`.

Dedicated prior-imploder reruns were executed in:
- `outputs/v17-priorimploder-pairs-r2/`

Current audited rows:

| run_dir | rotation_mode | non_implosion_pass | implosion_detected | forcing_like | rot_cfl_status_rb | frg_envelope_clean | 9.5 outcome |
|---|---|---|---|---|---|---|---|
| `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-baseline-off/simulation-v17-cuda/seed-1/` | `off` | `false` | `true` | `false` | `ok` | `true` | baseline fails (expected) |
| `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-seed-only/simulation-v17-cuda/seed-1/` | `seed_only` | `false` | `true` | `false` | `ok` | `true` | rotation still fails |
| `outputs/v17-priorimploder-pairs-r2/cell4-adaptive-on-baseline-off/simulation-v17-cuda/seed-1/` | `off` | `false` | `true` | `false` | `ok` | `true` | baseline fails (expected) |
| `outputs/v17-priorimploder-pairs-r2/cell4-adaptive-on-seed-only/simulation-v17-cuda/seed-1/` | `seed_only` | `false` | `true` | `false` | `ok` | `true` | rotation still fails |

Interpretation:
- prerequisite baseline-fail condition is now explicitly reproduced on both target envelopes.
- no rotation mode has yet produced a same-envelope non-implosion pass against these prior-imploder baselines.
- section 9.5 remains open pending additional warmup/reflexive sweeps on these exact envelopes.

## 10 / 10A Contract Notes

- Machine-readable outputs include tier/hash traceability and run paths (`comparison_metrics.tsv`, `comparison_summary.json`, `iteration5_run_ledger.tsv`).
- `threshold_default_manifest.json` includes locked thresholds + pinned 10A presets + sidecar-derived defaults/audits.
- Reporting rule is enforced programmatically: envelope-dirty rows become non-attributable (`n/a (envelope-dirty)` / `null`).

---

## Addendum - Adaptive-Domain Implosion Envelopes (Cell-1 + Cell-4)

Date: 2026-02-23

Purpose:
- run the v17 rotation matrix directly on two Paper-15 envelopes previously identified as best-behaving but still Suite-B-failing in adaptive-domain settings,
- test whether rotations improve strict outcomes and/or local gain-stability in those exact operating regions.

Source envelopes (Paper-15 references):
- Cell-1: E5-20 (`delta=0.02`, `adaptive`, `nonlocal=off`).
- Cell-4: E5-17 (`delta=0.02`, control: `adaptive`, `nonlocal=on`).

Run policy (both packs):
- lane: `simulation-v17-cuda.py`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Tier-C: `beta_star=1.0`, `beta_delta=0.02`
- conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`, `operator_diagnostics=on`
- matrix cases: `baseline`, `R1a`, `R1b`, `R2`, `R2B` (7 cases per cell; `omega=0.5`, `sigma=0.05`, `memory_gamma=0.05`, `warmup_steps=200`)

Artifacts:
- Cell-1 pack: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/`
- Cell-4 pack: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/`

Envelope hashes:
- Cell-1: `d746d44e3276a21e6ccda4e33004d0afcc84ea5886178cc8a061000e0b048ec0`
- Cell-4: `8b030ef175e86f1421778147cd6e960d3ecf134ab2c04600c7063da383f68397`

### Cell-1 outcome

| case_id | rotation_mode | decision_strict | validity_label | FRG_ratio_B | gain_stability_pass_B | regime_B |
|---|---|---|---|---:|---|---|
| baseline-off | off | Not-effective | warning | 0.30453182142886787 | false | transport-dominated concavity |
| r1a-seed-canonical | seed_only | Effective | valid | 0.8871728987460817 | true | linear-ish |
| r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | Effective | valid | 0.7871301518577418 | false | transport-dominated concavity |

Observed:
- rotation helps in this envelope: `seed_only` canonical crosses both strict efficacy (`Effective`) and Suite-B pass (`FRG_ratio_B=0.8872`).
- `reflexive_gradC` improves strict efficacy but remains just under Suite-B pass band (`ratio_band_min=0.8`).

Cell-1 combined persistence + readback table (source: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`):

| case_id | rotation_mode | FRG_ratio_B | decision_strict | R_tail/R_init | A_tail/A_init | p2r_tail/init | core_mass_frac_tail | ringness_tail | non_implosion_pass | forcing_like | rot_cfl_status_rb |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|---|
| baseline-off | off | 0.3045 | Not-effective | 1.0793 | 1.0000 | 4.2062 | 0.4155 | 0.5845 | true | false | ok |
| r1a-seed-canonical | seed_only | 0.8872 | Effective | 1.0519 | 1.0000 | 1.7018 | 0.4183 | 0.5817 | true | false | ok |
| r1a-seed-stronger | seed_only | 0.6806 | Effective | 0.9940 | 1.0000 | 3.1211 | 0.4220 | 0.5780 | true | false | ok |
| r1b-warmup200-omega0.5 | warmup_vortex | 0.2892 | Not-effective | 1.0292 | 1.0000 | 1.3290 | 0.4058 | 0.5942 | true | false | warn |
| r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | 0.3591 | Not-effective | 1.0617 | 1.0000 | 1.1507 | 0.4051 | 0.5949 | true | false | warn |
| r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 0.7871 | Effective | 1.0974 | 1.0000 | 1.7713 | 0.4098 | 0.5902 | true | false | ok |
| r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 0.4298 | Not-effective | 1.0472 | 1.0000 | 1.2681 | 0.4071 | 0.5929 | true | false | ok |

### Cell-4 outcome

| case_id | rotation_mode | decision_strict | validity_label | FRG_ratio_B | gain_stability_pass_B | regime_B |
|---|---|---|---|---:|---|---|
| baseline-off | off | Effective | valid | 0.7514924215594879 | false | transport-dominated concavity |
| r1a-seed-canonical | seed_only | Effective | valid | 0.7114093534561241 | false | transport-dominated concavity |
| r1b-warmup200-omega0.5 | warmup_vortex | Effective | valid | 3.5898116155254503 | false | superlinear/kink |

Observed:
- no rotation case achieved Suite-B pass on this envelope.
- warmup rotation flips from concave to superlinear/kink in Suite-B but remains fail by the same pass band.

### Net interpretation

- Cell-1 and Cell-4 split remains structural under adaptive-domain envelopes:
  - Cell-1 has at least one rotation mode (`seed_only`) that converts the previously failing meso setting into a pass (`FRG_ratio_B` pass + strict effective).
  - Cell-4 remains Suite-B-failing across all tested rotation modes in this pack.
- Safety/provenance remained clean in these runs:
  - `frg_envelope_clean=true` for all rows,
  - `non_implosion_pass=true`, `forcing_like=false` across both packs,
  - no strict-envelope mismatch events.
- Caveat for Iteration-5 acceptance:
  - these adaptive-domain packs demonstrate efficacy behavior, but they do not satisfy 9.5 by themselves because `baseline-off` is non-imploding in these envelopes.
  - 9.5 evidence must come from `outputs/v17-priorimploder-pairs-r2/` (or equivalent prior-imploder envelope runs) with a baseline-fail to rotation-pass pair.

---

## Addendum - Cell-1 Area Sweep (Weak vs Strong Rotation)

Date: 2026-02-23

Purpose:
- isolate area effect first (half vs full footprint) on `cell-1`,
- then run the same two-area test with stronger rotation amplitude and compare both video and Paper-13* persistence metrics.

Setup (common):
- lane: `simulation-v17-cuda.py`
- `cell-1` init: `outputs/landscapes/cell-1-nx512/init_field.npz`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=1000`, `seed=1`
- envelope: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- mode: `warmup_vortex`, `rot-seed-kind=gaussian`, `rot-warmup-steps=200`, `rot-cap-speed=auto`
- area definitions (from cell-1 top-5% equivalent radius):
  - half: `rot-seed-radius=4.57`
  - full: `rot-seed-radius=6.46`

Runs:
- weak amplitude (`rot-seed-strength=1.0`):
  - `outputs/v17-cell1-rotation-area2-s1000/`
- strong amplitude (`rot-seed-strength=2.0`):
  - `outputs/v17-cell1-rotation-area2-strong-s1000/`

Comparison artifact:
- `outputs/v17-cell1-rotation-area2-compare/weak_vs_strong_p13.md`
- `outputs/v17-cell1-rotation-area2-compare/weak_vs_strong_p13.tsv`

### Weak -> Strong deltas (Paper-13* + audits)

| area | id_score (weak->strong) | I_mass_cv (weak->strong) | score_org (weak->strong) | forcing_like weak/strong | rot_cfl_status weak/strong |
|---|---:|---:|---:|---|---|
| area-half | `0.7122 -> 0.7536` | `0.3369 -> 0.2805` | `0.2447 -> 0.2669` | `False / False` | `ok / ok` |
| area-full | `0.7525 -> 0.7576` | `0.2821 -> 0.2752` | `0.2363 -> 0.2085` | `False / False` | `ok / ok` |

Observed:
- stronger rotation helps the half-area case on composite persistence (`score_org` up).
- stronger rotation hurts the full-area case on composite persistence (`score_org` down), despite mild identity-axis improvements.
- no forcing-like invalidation or CFL failure appears in this probe.

---

## Addendum - Cell-1 Area Sweep (Ring Kernel, Weak vs Strong)

Date: 2026-02-23

Purpose:
- repeat the same two-area sweep on `cell-1` with `rot-seed-kind=ring`,
- compare weak/strong amplitude behavior under the same adaptive+nonlocal envelope,
- capture whether ring kernels improve morphology persistence without violating forcing/CFL constraints.

Setup (common):
- lane: `simulation-v17-cuda.py`
- `cell-1` init: `outputs/landscapes/cell-1-nx512/init_field.npz`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=1000`, `seed=1`
- envelope: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- mode: `warmup_vortex`, `rot-seed-kind=ring`, `rot-warmup-steps=200`, `rot-cap-speed=auto`
- area definitions (same as gaussian probe):
  - half: `rot-seed-radius=4.57`
  - full: `rot-seed-radius=6.46`

Runs:
- weak amplitude (`rot-seed-strength=1.0`):
  - `outputs/v17-cell1-rotation-area2-ring-s1000/`
- strong amplitude (`rot-seed-strength=2.0`):
  - `outputs/v17-cell1-rotation-area2-ring-strong-s1000/`

Comparison artifact:
- `outputs/v17-cell1-rotation-area2-ring-compare/weak_vs_strong_p13.md`
- `outputs/v17-cell1-rotation-area2-ring-compare/weak_vs_strong_p13.tsv`

### Weak -> Strong deltas (Paper-13* + audits)

| area | id_score (weak->strong) | I_mass_cv (weak->strong) | score_org (weak->strong) | forcing_like weak/strong | rot_cfl_status weak/strong |
|---|---:|---:|---:|---|---|
| area-half | `0.7274 -> 0.7122` | `0.3159 -> 0.3369` | `0.4768 -> 0.6182` | `False / True` | `warn / warn` |
| area-full | `0.7039 -> 0.7056` | `0.3485 -> 0.3461` | `0.4300 -> 0.4539` | `False / True` | `warn / warn` |

Observed:
- stronger ring increases composite persistence (`score_org`) for both areas.
- strong ring crosses forcing-dominance thresholds (`forcing_like=true`) in both areas; this is not claim-grade despite higher `score_org`.
- ring runs sit at CFL warning level (`rot_cfl_status=warn`) for weak and strong settings.

### Gaussian vs Ring (same area/strength grid)

| strength | area | score_org gaussian | score_org ring | forcing_like gaussian/ring | rot_cfl_status gaussian/ring |
|---|---|---:|---:|---|---|
| weak | area-half | `0.2447` | `0.4768` | `False / False` | `ok / warn` |
| weak | area-full | `0.2363` | `0.4300` | `False / False` | `ok / warn` |
| strong | area-half | `0.2669` | `0.6182` | `False / True` | `ok / warn` |
| strong | area-full | `0.2085` | `0.4539` | `False / True` | `ok / warn` |

Interpretation:
- ring kernel is materially more effective on persistence metrics than gaussian in this envelope.
- the gain comes with stricter safety/attribution tradeoffs (CFL warn throughout; forcing-like under strong amplitude).
- for Paper-16 claim-grade acceptance, weak ring is the safer branch; strong ring remains exploratory until forcing-like is eliminated.

---

## Addendum - Paper-14* Experience Readback on Cell-1 Area/Kernel Sweep

Date: 2026-02-23

Purpose:
- run Tier-C (Suite-B) readback diagnostics from Paper-14* on the same cell-1 rotation area/kernel variants,
- compare gain-stability (`FRG_ratio_B`) and attribution cleanliness (`frg_envelope_clean`) across baseline/gaussian/ring cases.

Readback pack root:
- `outputs/v17-cell1-rotation-area2-readback14-s200/`

Comparison artifacts:
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_metrics.tsv`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_summary.json`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_summary.md`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_panel.png`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/tierC_rotation_comparison.tsv`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/tierC_rotation_comparison.md`

Run envelope (common):
- lane: `simulation-v17-cuda.py`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Tier-C: `beta_star=1.0`, `beta_delta=0.02`, `ocr_mask_q=5.0`
- solver envelope: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- init: `outputs/landscapes/cell-1-nx512/init_field.npz`

### Tier-C summary (Suite-B gain-stability)

| condition | frg_envelope_clean | decision_gain_stability | FRG_ratio_B | attribution |
|---|---|---|---:|---|
| baseline-off | `true` | `Pass` | `0.8676` | `beta_only_attributable` |
| gaussian-weak-half | `true` | `Fail` | `0.5944` | `beta_only_attributable` |
| gaussian-weak-full | `false` | `Fail` | `0.4928` | `non_attributable_rotation_envelope` |
| gaussian-strong-half | `true` | `Fail` | `0.4900` | `beta_only_attributable` |
| gaussian-strong-full | `false` | `Fail` | `0.4382` | `non_attributable_rotation_envelope` |
| ring-weak-half | `true` | `Fail` | `0.3692` | `beta_only_attributable` |
| ring-weak-full | `true` | `Fail` | `0.5181` | `beta_only_attributable` |
| ring-strong-half | `true` | `Fail` | `0.6211` | `beta_only_attributable` |
| ring-strong-full | `true` | `Fail` | `0.1853` | `beta_only_attributable` |

Notes:
- all rotation cases fail Suite-B gain-stability in this envelope; baseline-off is the only passing row in this readback probe.
- gaussian full-area rows required mismatch-allowed reruns due strict-envelope issue:
  - `rot_outside_domain_l1_nonzero:baseline/rb/rb2`,
  and are correctly marked non-attributable (`frg_envelope_clean=false`).
- this readback result is complementary to morphology persistence probes: higher persistence scores in some rotation runs did not translate into improved local gain-stability readback signatures under this operating point.

### Explanatory separation (scope control)

This addendum separates three distinct result families that should not be conflated:

1. Morphology persistence (Paper-13* style; `score_org`, field persistence composites).
2. Readback gain stability (Paper-14* Tier-C Suite-B; `FRG_ratio_B`, `decision_gain_stability`).
3. Attribution cleanliness (strict envelope validity; `frg_envelope_clean`, rotation-envelope witnesses).

Implications for this envelope:
- rotation can improve morphology persistence while simultaneously degrading readback gain stability.
- `gaussian-*full` rows are explicitly non-attributable by strict-envelope policy; they are retained for diagnostics, not efficacy attribution.
- this section is not 9.5 evidence by itself: baseline-off is non-imploding here, so it cannot establish a baseline-fail to rotation-pass rescue pair.

---

## Addendum - Cell-4 Prior-Imploder Probe (r3, strict)

Date: 2026-02-23

Probe root:
- `outputs/v17-priorimploder-cell4-rotation-r3/`

Machine summary:
- `outputs/v17-priorimploder-cell4-rotation-r3/summary/cell4_priorimploder_probe.tsv`

Current strict outcomes:
- `baseline-off`: `non_implosion_pass=false`, `forcing_like=false`, `frg_envelope_clean=true`.
- `warmup-ring-half-cap2`: `non_implosion_pass=false`, `forcing_like=false`, `frg_envelope_clean=true`.
- `warmup-ring-full-cap2`: `non_implosion_pass=false`, `forcing_like=false`, `frg_envelope_clean=true`.
- `reflexive-gradc-cap1p5`: strict envelope failure (`rot_outside_domain_l1_nonzero`), no claim-grade packet.

Status:
- no strict-clean 9.5 rescue candidate yet in this probe set.
- stronger warmup-ring extension (`warmup-ring-full-strong-cap1p5-w400`) completed and remained non-rescue:
  - `non_implosion_pass=false`,
  - `forcing_like=false`,
  - `frg_envelope_clean=true`,
  - `FRG_ratio_B=0.5291` (`Fail`).

## Addendum - Single-Rotation in Multi-Organelle Cells (Hypothesis Check)

Hypothesis tested:
- adding a single localized rotation seed/vortex to a multi-organelle cell should not be expected to globally fix implosion/readback behavior.

Evidence and answer:
- prior-imploder `cell-4` strict probe (`outputs/v17-priorimploder-cell4-rotation-r3/`): hypothesis holds; all tested single-rotation cases remained `non_implosion_pass=false`.
- adaptive `cell-1` probes (`outputs/v17-cell1-rotation-area2-s1000/`, `outputs/v17-cell1-rotation-area2-ring-s1000/`, `outputs/v17-cell1-rotation-area2-readback14-s200/`): single rotation can change local persistence/readback metrics, but outcomes are mixed and not a general rescue mechanism.

Hypothesis evidence table:

| envelope | axis | baseline-off | single-rotation outcome | hypothesis result |
|---|---|---|---|---|
| `cell-4` prior-imploder (`outputs/v17-priorimploder-cell4-rotation-r3/`) | non-implosion gate | `non_implosion_pass=false` | `warmup-ring-half/full/strong`: all `non_implosion_pass=false` | supports |
| `cell-1` adaptive+nonlocal (`outputs/v17-cell1-rotation-area2-readback14-s200/`) | Tier-C Suite-B readback | `decision_gain_stability=Pass` (`FRG_ratio_B=0.8676`) | all tested rotation rows `decision_gain_stability=Fail` | supports |
| `cell-1` adaptive+nonlocal (`outputs/v17-cell1-rotation-area2-s1000/`, `outputs/v17-cell1-rotation-area2-ring-s1000/`) | persistence (`score_org`) | baseline reference varies by probe | local up/down shifts by area/kernel/strength; no universal rescue pattern | supports (mixed local effect only) |

Conclusion:
- for Paper-16 claim discipline, single-rotation injection in multi-organelle layouts is treated as a local perturbation tool, not a standalone implosion-recovery mechanism.

## End Summary - Iteration-5 Position (9.5-A)

Decision:
- adopt `9.5-A` soft acceptance for v1: accepted on single-basin `cell-1` claim-grade improvement under strict attribution/safety rules.

Accepted evidence (cell-1):
- pack: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/`
- baseline row: `baseline-off` (`decision_strict=Not-effective`, `FRG_ratio_B=0.3045`, `frg_envelope_clean=true`, `forcing_like=false`)
- primary rotation row: `r1a-seed-canonical` (`decision_strict=Effective`, `FRG_ratio_B=0.8872`, `frg_envelope_clean=true`, `forcing_like=false`, `rot_cfl_status_rb=ok`)
- supporting rotation row: `r2-reflexive_gradC-omega0.5-sigma0.05` (`decision_strict=Effective`, `FRG_ratio_B=0.7871`, `frg_envelope_clean=true`, `forcing_like=false`, `rot_cfl_status_rb=ok`)

9.5-A proof slice (baseline vs two claim-grade rotation wins):

| case_id | rotation_mode | FRG_ratio_B | decision_strict | forcing_like | rot_cfl_status_rb | non_implosion_pass |
|---|---|---:|---|---|---|---|
| baseline-off | off | 0.3045 | Not-effective | false | ok | true |
| r1a-seed-canonical | seed_only | 0.8872 | Effective | false | ok | true |
| r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 0.7871 | Effective | false | ok | true |

Claim statement:
- On `cell-1` (`nonlocal=off`), v1 rotations achieve strict readback effectiveness without forcing-like invalidation (`seed_only` canonical and `reflexive_gradC`), establishing a claim-grade improvement target for v2 multi-basin work.

Not accepted as strict 9.5:
- prior-imploder multi-basin rescue remains open.
- probe: `outputs/v17-priorimploder-cell4-rotation-r3/summary/cell4_priorimploder_probe.tsv`
- current status: no strict-clean baseline-fail to rotation-pass rescue pair on `cell-4`.

Scope statement:
- v1 is accepted as a validated single-seed rotation pipeline.
- accepted `9.5-A` evidence is single-basin `cell-1` under `nonlocal=off`; this does not establish multi-basin rescue.
- multi-basin geometry-complete rescue is deferred to v2 (multi-seed / segmentation-aware rotation placement).
