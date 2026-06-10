# 15D — Coherence Landscape Iteration-5 Comparison Note

Date: 2026-02-16

Companion to:
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`
- `experiments/papers/15C-CoherenceLandscape-Runbook.md`
- `experiments/papers/15E-CoherenceLandscape-ExperimentationLog-Iteration5.md`

## Scope

This note summarizes the first aligned baseline-vs-composed efficacy pack for Paper-15:
- lane: `simulation-v16-cuda.py`
- conditions: `blob`, `cell-0`, `cell-1`, `cell-2`, `cell-3`, `cell-4`
- fixed profile: `seed=1`, `nx=128`, `ny=128`, `dx=0.1`, `steps=200`, `snapshot_interval=20`, `storage_mode=memory`
- fixed solver policy: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`
- read-back sweep: `beta_rb=1`, `frg_beta2=2`

Artifacts:
- `outputs/p15-iter5-efficacy/`
- `outputs/p15-iter5-efficacy/summary/comparison_metrics.tsv`
- `outputs/p15-iter5-efficacy/summary/comparison_summary.json`
- `outputs/p15-iter5-efficacy/summary/comparison_panel.png`

## Metrics Summary

| condition | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | pass_count/6 | Tier-B decision |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| blob | 0.00607053543820865 | 0.4146060603395605 | 0.21862975307419685 | 0.527319241051645 | 41.03998593265925 | -0.08763578963290589 | 4 | Weak-effective |
| cell-0 | 6.303960365324333e-07 | 0.1903557540509983 | 0.1330270763885486 | 0.6988340176583809 | 0.1784220685844172 | 0.15362549898423447 | 5 | Effective |
| cell-1 | 2.9399214454406267e-06 | 0.37192927579471957 | 0.21589116154787022 | 0.5804629417406966 | 0.4745117988926229 | -0.7546712388744763 | 4 | Weak-effective |
| cell-2 | 3.5049146289247383e-06 | 0.3888976400441314 | 0.1957577895774567 | 0.5033658459710353 | 0.30998708938556635 | 0.10530846455494289 | 4 | Weak-effective |
| cell-3 | 3.043024105288912e-06 | 0.3016026616244313 | 0.17561887015552463 | 0.5822855448591187 | 0.11060857018351249 | -0.019708755416396967 | 4 | Weak-effective |
| cell-4 | 4.418875506009784e-06 | 0.166317140188749 | 0.1361338337853506 | 0.818519568278034 | 0.15230109416338142 | 0.11123552695563667 | 5 | Effective |

## Gate Outcome vs Paper-15 Thresholds

Threshold file:
- `experiments/scripts/landscape_readback_thresholds.json`

Configured gates:
- `OCR_active >= 0.05`
- `FRG1 >= 0.005`
- `FRG2 >= 0.005`
- `FRG_saturation_ratio >= 0.6`
- `LCE_auc >= 0.01`
- `|DeltaRLI_auc| >= 0.01`

Observed:
- `OCR_active` gate fails for all six conditions (largest observed: `blob=0.00607`).
- `cell-4` passes all other five gates (`FRG1`, `FRG2`, `FRG_ratio`, `LCE_auc`, `|DeltaRLI_auc|`).
- Directionality check `cell-0 -> cell-4` is recorded but currently marked non-degenerate=`False` because the OCR gate is not met.

## Interpretation (Iteration-5 Status)

- The pipeline is reproducible and complete (compile/load/run/score/report) for baseline and composed seeds.
- In this fixed v16 profile, efficacy remains OCR-limited under current thresholds.
- Next iteration should focus on profile search for OCR-active improvement while preserving fixed-comparison rigor per run.

---

## Addendum — Regime Map (kappa x10 + Blend Sweep)

Follow-up diagnostic sweep (same `Cell-4` seed family and read-back protocol) tested a `kappa_grad x10` operator-sensitivity probe together with a blend micro-sweep.

Diagnostic artifacts:
- `outputs/p15-iter5-blend-ablation/summary.tsv`
- `outputs/p15-iter5-blend-ablation/summary.json`

Profile:
- lane: `simulation-v16-cuda.py` (temporary diagnostic copies only)
- `seed=1`, `nx=128`, `ny=128`, `dx=0.1`, `steps=200`, `snapshot_interval=20`
- fixed run policy: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`
- read-back sweep: `beta_rb=1`, `frg_beta2=2`
- blend sweep: `{0.0125, 0.015, 0.0175, 0.02, 0.0225, 0.025, 0.03}`

### Blend Sweep Summary

| blend | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | decision |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0.0125 | 0.04924728234575101 | 0.2984546294828724 | 0.2757296597822264 | 0.9238578750112035 | 57.386746999417625 | -1.2707180736349073 | Effective |
| 0.015 | 0.04809504707476575 | 0.34589272439271423 | 0.1810025195789055 | 0.5232909130892225 | 42.132486292035246 | -1.6913527156116595 | Weak-effective |
| 0.0175 | 0.04522269295710362 | 0.36196194748029786 | 0.2160737967567788 | 0.5969516913596092 | 43.41073426596826 | -2.01053198420123 | Weak-effective |
| 0.02 | 0.04275954899709426 | 0.33544579870518687 | 0.19242970009191468 | 0.573653629987662 | 29.44468080653129 | 1.3613574067006158 | Weak-effective |
| 0.0225 | 0.05637788434301026 | 0.32733409844550654 | 0.21380795199770453 | 0.6531795893321678 | 16.939575970210143 | 1.1474800156851248 | Effective |
| 0.025 | 0.04112934729676597 | 0.2921507540349687 | 0.2731088408228654 | 0.93482161880452 | 24.15135546307902 | -1.2720594547020196 | Effective |
| 0.03 | 0.047297390595293747 | 0.2718179770408888 | 0.16964189862634205 | 0.6241011005692211 | 11.275067053733718 | -1.166743119147248 | Effective |

### Key Finding

- A non-degenerate composed-cell regime is now demonstrated: `blend=0.0225` at `kappa_grad x10` passes the full Paper-15 gate set (`OCR_active`, `FRG1`, `FRG2`, `FRG_ratio`, `LCE_auc`, `|DeltaRLI_auc|`) with `decision=Effective`.
- This result was obtained without changing model equations; only operating regime parameters and diagnostics were adjusted.

### Stability-Window Interpretation

- The regime behaves like a stability-expressivity tradeoff:
  - too low blend can push the operator toward severe conditioning (`op_condK_max_median` spikes at lower blend values),
  - too high blend damps useful geometry differences and can reduce OCR competitiveness.
- `deg_detK_frac` occupancy remains high (`~0.45`) across this sweep, indicating operation near a constrained/regularized manifold.

### Coupling Metric Caveat

- Global and active-mask postblend correlations (`corr_delta_phi_vs_delta_g_postblend_*`) are not consistently positive in this nonlinear regime.
- These correlations are treated as secondary diagnostics; efficacy conclusions are based on FRG/LCE/RLI/OCR gate outcomes and CAI attenuation behavior.

### Cross-Cell Sweep (Cell-1..4)

To test whether the same blend is optimal beyond `Cell-4`, the same kappa-x10 micro-sweep was run for `Cell-1`, `Cell-2`, and `Cell-3` (same run profile and thresholds), then compared against a matched `Cell-4` replay.

Artifacts:
- `outputs/p15-iter5-blend-ablation-cell-1/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-2/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-3/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-4/summary.tsv`

Best blend by **Tier-B decision label** (`decision=Effective`), then highest `OCR_active`:

| cell | best blend | OCR_active | FRG_ratio | LCE_auc | decision |
|---|---:|---:|---:|---:|---|
| cell-1 | 0.0175 | 0.052115883710746116 | 0.9720768708576913 | 10.322846946483134 | Effective |
| cell-2 | 0.03 | 0.06066936003260564 | 1.1917642869395824 | 3.593141119056568 | Effective |
| cell-3 | 0.025 | 0.08033429780541253 | 0.9476868190752048 | 6.4928123364631 | Effective |
| cell-4 | 0.0225 | 0.05637788434301026 | 0.6531795893321678 | 16.939575970210143 | Effective |

Check at `blend=0.0225`:
- `cell-1`: Effective (`OCR_active=0.04478107262982389`, `FRG_ratio=1.896079074078678`)
- `cell-2`: Weak-effective (`OCR_active=0.04713267769196243`, `FRG_ratio=0.5731610628554152`)
- `cell-3`: Effective (`OCR_active=0.05281242286593596`, `FRG_ratio=0.6286019283085666`)
- `cell-4`: Effective (`OCR_active=0.05637788434301026`, `FRG_ratio=0.6531795893321678`)

Conclusion:
- The same blend is **not** optimal across all composed cells.
- `0.0225` is a strong transferable operating point (3/4 Effective), but per-cell optimal blend shifts within the same narrow window (`0.0175` to `0.03`).
- Caution on labels: Tier-B `decision` is a legacy classifier and does **not** hard-require all Paper-15 gates. In particular, `OCR_active`, `FRG2`, and `|DeltaRLI_auc|` can fail while `decision=Effective` if FRG/LCE and flag conditions pass.
  - Example: `cell-1`, `blend=0.03` has `OCR_active=0.0011433031867963406` (<0.05) but `decision=Effective`.

### Full Blend Summaries (Cell-1..3)

#### Cell-1

| blend | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | decision |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0.0125 | 0.0423157190391342 | 0.2456616195395773 | 0.12280130689740082 | 0.4998799044273053 | 22.768988730386603 | -1.0486720792295778 | Weak-effective |
| 0.015 | 0.029954901111222246 | 0.20211801818748543 | 0.09402983442119364 | 0.46522242432392147 | 15.931366854819656 | -3.2324464309315224 | Weak-effective |
| 0.0175 | 0.052115883710746116 | 0.18268529145439574 | 0.17758414646968643 | 0.9720768708576913 | 10.322846946483134 | 1.1274029938892567 | Effective |
| 0.02 | 0.04994448397599495 | 0.1505745639423505 | 0.09738685004611548 | 0.6467682687944198 | 7.051070029515344 | -9.124629953965972 | Effective |
| 0.0225 | 0.04478107262982389 | 0.06734337967370532 | 0.12768837297894414 | 1.896079074078678 | 2.3160003642919973 | 0.0015238839471750781 | Effective |
| 0.025 | 0.03133363184269607 | 0.21145571447696057 | 0.10431591940079873 | 0.49332277284788767 | 6.561472323312415 | -2.966762074341852 | Weak-effective |
| 0.03 | 0.0011433031867963406 | 0.07876541014491742 | 0.05614764815796526 | 0.7128465154177263 | 1.874316842070279 | 0.5149214317713865 | Effective |

#### Cell-2

| blend | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | decision |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0.0125 | 0.056855388351118016 | 0.46655999458546427 | 0.15516638759917953 | 0.3325754230958258 | 58.99541795211199 | -1.0160940882328031 | Weak-effective |
| 0.015 | 0.033592990159541106 | 0.2670138239163887 | 0.17303661495430603 | 0.6480436571248153 | 28.812774985324666 | 0.17840163523091535 | Effective |
| 0.0175 | 0.05045221433047534 | 0.18901308843773112 | 0.13071838436302816 | 0.6915837704297431 | 16.72218228368091 | 0.3351329980220507 | Effective |
| 0.02 | 0.06820635068986342 | 0.6435658114712646 | 0.11410461737018925 | 0.17730061997724184 | 93.30897492824732 | -8.019308087949232 | Weak-effective |
| 0.0225 | 0.04713267769196243 | 0.24571731231066565 | 0.1408355958865303 | 0.5731610628554152 | 13.808727551498281 | -0.16502002401576932 | Weak-effective |
| 0.025 | 0.05237111425801448 | 0.24780838693478413 | 0.17253556752400306 | 0.6962458763298963 | 20.22988170899029 | -0.9910118869437198 | Effective |
| 0.03 | 0.06066936003260564 | 0.09947429574309528 | 0.11854991313627886 | 1.1917642869395824 | 3.593141119056568 | 1.0566357956892451 | Effective |

#### Cell-3

| blend | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_auc | DeltaRLI_auc | decision |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0.0125 | 0.043183630902355656 | 0.4506435977282208 | 0.20806766866090454 | 0.46171224823641366 | 48.64063894759248 | 0.41709708474142093 | Weak-effective |
| 0.015 | 0.05518433724923588 | 0.1968902144531501 | 0.22357705378038395 | 1.1355417251193478 | 20.333730517239413 | -0.05404944128619532 | Effective |
| 0.0175 | 0.05405085854191542 | 0.22864496666059375 | 0.10649281415067904 | 0.4657562145607773 | 23.56241877081582 | 0.9131859153032096 | Weak-effective |
| 0.02 | 0.05241814207139535 | 0.2266253125867107 | 0.1384105023233386 | 0.6107459963006985 | 15.733006526202924 | -3.83731037486043 | Effective |
| 0.0225 | 0.05281242286593596 | 0.19743453140996067 | 0.12410772715962815 | 0.6286019283085666 | 10.997661063740818 | -1.3674470740519893 | Effective |
| 0.025 | 0.08033429780541253 | 0.17486078699197827 | 0.16571326300636252 | 0.9476868190752048 | 6.4928123364631 | 0.2082098024297105 | Effective |
| 0.03 | 0.04290453955644201 | 0.19491523718753068 | 0.11415875366607481 | 0.5856840917760339 | 6.878297175315573 | 0.10678777486901825 | Weak-effective |

### Seed Robustness (3 Seeds)

Ran Step-3 robustness pack over seeds `{1,2,3}` for:
- `best-per-cell` blends (`cell-1:0.0175`, `cell-2:0.03`, `cell-3:0.025`, `cell-4:0.0225`)
- fixed transferable setting (`blend=0.0225`) for all cells.

Artifacts:
- `outputs/p15-iter5-seed-robustness/seed_robustness_summary.tsv`
- `outputs/p15-iter5-seed-robustness/seed_robustness_aggregate.tsv`

Strict pass criterion below uses the Paper-15 gate set (`OCR`, `FRG1`, `FRG2`, `FRG_ratio`, `LCE`, `|DeltaRLI|`) from `experiments/scripts/landscape_readback_thresholds.json`.

| profile | cell | blend | OCR_mean ± sd | FRG_ratio_mean ± sd | LCE_mean ± sd | strict pass rate | legacy Effective |
|---|---|---:|---:|---:|---:|---:|---:|
| best-per-cell | cell-1 | 0.0175 | 0.0523 ± 0.0007 | 0.7759 ± 0.1574 | 8.8140 ± 1.1993 | 2/3 | 2/3 |
| best-per-cell | cell-2 | 0.03 | 0.0595 ± 0.0024 | 0.8835 ± 0.2707 | 3.7392 ± 0.5221 | 2/3 | 2/3 |
| best-per-cell | cell-3 | 0.025 | 0.0665 ± 0.0107 | 0.7176 ± 0.1636 | 9.4253 ± 2.0742 | 2/3 | 2/3 |
| best-per-cell | cell-4 | 0.0225 | 0.0533 ± 0.0037 | 0.5641 ± 0.0693 | 23.4929 ± 5.1181 | 1/3 | 1/3 |
| fixed-0225 | cell-1 | 0.0225 | 0.0453 ± 0.0004 | 1.9451 ± 0.5527 | 2.4493 ± 0.1285 | 0/3 | 3/3 |
| fixed-0225 | cell-2 | 0.0225 | 0.0513 ± 0.0032 | 0.5649 ± 0.0756 | 18.4592 ± 4.8432 | 1/3 | 1/3 |
| fixed-0225 | cell-3 | 0.0225 | 0.0566 ± 0.0027 | 0.6934 ± 0.1026 | 11.3745 ± 0.6963 | 3/3 | 3/3 |
| fixed-0225 | cell-4 | 0.0225 | 0.0533 ± 0.0037 | 0.5641 ± 0.0693 | 23.4929 ± 5.1181 | 1/3 | 1/3 |

Net:
- strict Paper-15 pass count: `best-per-cell = 7/12`, `fixed-0225 = 5/12`.
- `blend=0.0225` is transferable, but seed robustness improves for `cell-1` and `cell-2` when using per-cell blend tuning.

### Addendum — Auto-Tuning Suggestions + Strict Failure Counts

The sweep summaries now include:
- `nearest_pass_blend`
- `nearest_pass_delta_blend`
- `nearest_pass_note`
- `strict_failed_counts` (in summary JSON)

using strict Paper-15 evaluation from `experiments/scripts/landscape_readback_thresholds.json`.

Artifacts:
- `outputs/p15-iter5-blend-ablation-cell-1/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-2/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-3/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-4/summary.tsv`
- `outputs/p15-iter5-seed-robustness/seed_robustness_rows.tsv`
- `outputs/p15-iter5-seed-robustness/seed_robustness_aggregate.tsv`

Nearest strict-pass suggestions at fixed `blend=0.0225`:

| cell | strict @ 0.0225 | failed strict gates | nearest pass blend | delta blend | suggestion note |
|---|---|---|---:|---:|---|
| cell-1 | Not-effective | OCR_active, \|DeltaRLI_auc\| | 0.0175 | -0.0050 | try lower blend |
| cell-2 | Not-effective | OCR_active, FRG_ratio | 0.0250 | +0.0025 | try slightly higher blend |
| cell-3 | Effective | none | 0.0225 | 0.0000 | already strict pass |
| cell-4 | Effective | none | 0.0225 | 0.0000 | already strict pass |

Strict failure counts across seeds (`fixed-0225`, 3 seeds):

| cell | strict pass | fail_OCR_active | fail_FRG_ratio | fail_abs_DeltaRLI |
|---|---:|---:|---:|---:|
| cell-1 | 0/3 | 3 | 0 | 1 |
| cell-2 | 1/3 | 1 | 2 | 0 |
| cell-3 | 3/3 | 0 | 0 | 0 |
| cell-4 | 1/3 | 1 | 2 | 0 |

Interpretation:
- Cell-1 fixed `0.0225` is a consistent OCR-limited strict miss (all 3 seeds fail OCR).
- Cell-2 fixed `0.0225` is primarily FRG-ratio limited.
- Cell-3 is robust at `0.0225`.
- Cell-4 remains mixed at `0.0225` under strict gating.

---

## Addendum — Cross-Version Beta Sensitivity Check (v12..v16)

Date: 2026-02-17

Stored to preserve the post-Iteration-5 verification runs on active simulators (`v12..v16`) with the same Cell-4 landscape envelope:
- `nx=512`, `ny=512`, `dx=0.1`, `steps=500`, `seed=1`
- fixed solver policy:
  - `v12/v13/v14`: default policy
  - `v15`: `--closure-mode soft`
  - `v16`: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`

Artifacts:
- Reference run (`beta_rb=1`, `frg_beta2=2`):
  - `outputs/p15h-cell4-512-s500-v12-v16-cuda-outside-rerun1/`
- Diagnostic run (`beta_rb=0.1`, `frg_beta2=0.2`, parallelized over 4 CUDA devices):
  - `outputs/p15h-cell4-512-s500-v12-v16-cuda-beta0p1-0p2/`
  - `outputs/p15h-cell4-512-s500-v12-v16-cuda-beta0p1-0p2/summary.tsv`

### FRG Formula Clarification (Code-Truth)

From `experiments/scripts/run_readback_tierB.py`, FRG is computed as:

`FRG(beta) = RMS(J_beta - J_0) / (|delta_beta| * (RMS(J_0) + eps))`

with:
- `FRG1`: `delta_beta = 0.1` (diagnostic run) or `1.0` (reference run)
- `FRG2`: `delta_beta = 0.2` (diagnostic run) or `2.0` (reference run)

Implication:
- Because FRG is normalized by `|delta_beta|`, locally linear gain implies `FRG2/FRG1 ~= 1`.
- The expectation `FRG2/FRG1 ~= 2` applies only to the unnormalized response norm `RMS(J_beta - J_0)`, not to this FRG definition.

### Diagnostic Run Results (`beta=0.1/0.2`)

| version | wall_s | decision_loose | decision_strict | strict_failed | OCR_active | FRG1 | FRG2 | FRG_ratio | LCE_C_auc | DeltaRLI_auc |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| simulation-v12-cuda | 210.00 | Weak-effective | Not-effective | OCR_active,FRG_ratio | 0.002727 | 6.437395 | 3.247600 | 0.504490 | 169.803076 | -3.674764 |
| simulation-v13-cuda | 201.54 | Weak-effective | Not-effective | OCR_active,FRG_ratio | 0.002902 | 5.994083 | 3.190304 | 0.532242 | 170.866419 | -6.042088 |
| simulation-v14-cuda | 223.99 | Effective | Not-effective | OCR_active | 0.002870 | 4.587251 | 2.866638 | 0.624914 | 130.862602 | -0.582949 |
| simulation-v15-cuda | 207.48 | Weak-effective | Not-effective | OCR_active,FRG_ratio | 0.003200 | 4.593892 | 2.620589 | 0.570451 | 128.348428 | 6.552409 |
| simulation-v16-cuda | 202.27 | Weak-effective | Not-effective | OCR_active,FRG_ratio | 0.002837 | 4.844345 | 2.548606 | 0.526099 | 138.933041 | 1.726314 |

### Interpretation Notes

- OCR behavior at low beta:
  - `OCR_active` drops materially at `beta=0.1/0.2`, as expected when the read-back contribution scales down with beta.
  - Example (v12/v13): OCR changes from ~`0.028` (`beta=1/2`) to ~`0.0028` (`beta=0.1/0.2`), roughly a 10x reduction.
  - With strict threshold `OCR_active_min=0.05`, this diagnostic envelope is expected to fail OCR for strict Paper-15 gating.

- FRG-ratio meaning in this diagnostic:
  - With normalized FRG, values below `1` indicate concavity/saturation in the beta-to-response mapping.
  - `v14` shows the least concave behavior in this envelope (`FRG_ratio=0.624914`, passes 0.6 gate).
  - Other versions remain below the strict ratio gate (`~0.50..0.57`).

- Scope caution:
  - This `beta=0.1/0.2` suite is useful for FRG-ratio and turn-on-shape diagnostics.
  - It is not a standalone strict dominance validation unless OCR thresholding is evaluated at an operating beta consistent with the strict criterion.

### Test-Design Note (Recorded, No Code Change Here)

For future protocol clarity, preserve two roles:
- Dominance/efficacy strict suite:
  - baseline `beta=0`, rb `beta=1`, rb2 `beta=2`
- Gain-stability suite:
  - baseline `beta=1.0`, rb `beta=1.1`, rb2 `beta=1.2`

This keeps strict Paper-15 dominance tests separate from local gain-shape diagnostics.

---

## Addendum — v16 Cell-4 Suite A vs Suite B Disambiguation (`512x512`, `steps=500`)

Date: 2026-02-17

Purpose:
- explicitly separate:
  - Suite A (`off/on/amplified`) efficacy and dominance behavior,
  - Suite B (local operating-point) gain-stability behavior.

Envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=500`, `seed=1`
- solver: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`
- parameters: `kappa_grad=2.0`, `metric_blend=0.0225`

Artifacts:
- `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/`
- `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/summary.md`

Suite A (`beta_rb_baseline=0.0`, `beta_rb=1.0`, `frg_beta2=2.0`):
- `OCR_active_A = 0.006535819660726243` (threshold `0.05`)
- `FRG1_A = 0.6383453404982632`
- `FRG2_A = 0.3455615258625238`
- `FRG_ratio_A = 0.5413394661771213` (threshold `0.6`)
- `FRG_inc_1to2 = 0.581848651406869`
- `LCE_C_auc = 176.05543251156917`
- `DeltaRLI_auc = -0.46746653991645043`
- strict: `Not-effective` (failed: `OCR_active`, `FRG_ratio`)
- CAI attenuation:
  - `DeltaG_preBlend = 60017.34375`
  - `DeltaG_postBlend = 0.09356689453125`

Suite B (`beta_star=1.0`, `ocr_mask_source="reference"`, OCR informational):
- `delta=0.1` triplet `[1.0, 1.1, 1.2]`:
  - `FRG_ratio_B = 0.4557182022288379`
  - `decision_gain_stability = Fail`
  - `gain_stability_pass_B = False`
- `delta=0.05` triplet `[1.0, 1.05, 1.1]` (follow-up):
  - `FRG_ratio_B = 0.46866795039403913`
  - `decision_gain_stability = Fail`
  - `gain_stability_pass_B = False`

Interpretation:
- Suite A shows strong efficacy (`LCE_C_auc`, `DeltaRLI`) but strict fails on active-mask dominance and global FRG-ratio gate.
- The CAI preblend-to-postblend collapse indicates strong conditioning/damping of raw metric updates in this envelope.
- Suite B confirms local gain brittleness around `beta*=1`:
  - `FRG_ratio_B` remains well below linear target (`~1`) at both deltas,
  - reducing delta (`0.1 -> 0.05`) does not recover toward `1`.
- Regime characterization:
  - effective-but-damped globally (Suite A),
  - locally concave/kinked control knob (Suite B saturated/kink).

Mask provenance caveat:
- `OCR_active_B` should not be compared directly to `OCR_active_A` because Suite B uses `reference` mask provenance while Suite A uses `off` mask provenance.

---

## Addendum — Suite-B Operating-Point Sweep + Conditioning Witness (v16, Cell-4)

Date: 2026-02-17

Purpose:
- test whether Suite-B gain instability was:
  - localized to `beta*=1.0`, or
  - persistent across operating points in this envelope.
- test whether small blend nudging can recover local gain stability.

Envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=500`, `seed=1`
- solver: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`
- base blend: `0.0225`, with one nudge to `0.025`
- Suite-B sweep: `beta_delta=0.05`

Artifacts:
- sweep root:
  - `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/`
  - `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/summary.md`
- blend nudge:
  - `outputs/p15-suiteb-v16-cell4-512-s500-seed1-blend-nudge/betaStar1p0-blend0p025/simulation-v16-cuda/seed-1/tierC_scores.json`

### Test A — Sweep `beta*` at fixed `delta=0.05`

Sweep:
- `beta* in {0.2, 0.5, 1.0, 1.5}`
- triplets: `[beta*, beta*+0.05, beta*+0.10]`

Results:

| beta* | FRG_ratio_B | decision_gain_stability | margin_ratio_min_B |
|---:|---:|---|---:|
| 0.2 | 0.5129163187448011 | Fail | -0.2870836812551989 |
| 0.5 | 0.4960232042640242 | Fail | -0.30397679573597586 |
| 1.0 | 0.46866795039403913 | Fail | -0.3313320496059609 |
| 1.5 | 0.4871826967537193 | Fail | -0.31281730324628076 |

Interpretation:
- `FRG_ratio_B` stays in a narrow low band (`~0.47–0.51`) across tested operating points.
- this rules out the “wrong operating point near `beta*=1.0`” hypothesis for this envelope.

### Test B — Blend nudge at `beta*=1.0`, `delta=0.05`

Comparison:
- base (`blend=0.0225`): `FRG_ratio_B=0.46866795039403913` (Fail)
- nudge (`blend=0.025`): `FRG_ratio_B=0.5011813429902321` (Fail)
- change: `+0.03251339259619296`

Interpretation:
- blend is a real knob, but this nudge did not move the regime into gain-stability pass.
- gain instability is not resolved by this small blend adjustment.

### Conditioning Witness (Tier-C reference branch)

Tier-C now records reference-branch witness fields from baseline telemetry:
- `deg_detK_frac_ref`
- `deg_detg_frac_ref`
- `detK_mean_median_ref`
- `detg_mean_median_ref`

Observed in this sweep:
- `deg_detK_frac_ref = 1.0` at all points
- `deg_detg_frac_ref = 0.0` at all points
- `corr(FRG_ratio_B, detK_mean_median_ref) = -0.9602037437488808`
- `corr(FRG_ratio_B, detg_mean_median_ref) = -0.03339940018766864`

Interpretation:
- under the current witness definition, reference-branch `K` remains persistently in detK-floor/degenerate territory.
- `g` det witness does not show analogous degeneracy (`deg_detg_frac_ref=0.0`).
- strong anti-correlation between `FRG_ratio_B` and `detK_mean_median_ref` is consistent with a constraint-manifold response:
  - local `beta -> J` control remains intrinsically concave in this envelope.

### Mechanism-Level Conclusion

The most direct reading of this probe is:
- Suite-B gain stability is failing because `K` is effectively pinned to a determinant floor across tested regimes.
- evidence is jointly:
  - `deg_detK_frac_ref = 1.0` in all four runs,
  - `detK_min_q10_ref = 1e-6` floor-pinned in all four runs,
  - `deg_detg_frac_ref = 0.0` (no analogous `g` degeneracy under this witness),
  - only narrow variation in `log_detK_mean_median_ref`.
- when `det(K)` stays floor-pinned, incremental `beta` changes do not map to smooth incremental operator response; they are projected back onto a constrained manifold, producing concave local response (`FRG_ratio_B << 1`).

### Practical Implication for Suite-B Band

Given this envelope:
- a linear-ish pass band like `[0.8, 1.25]` is effectively unreachable in tested settings.
- this does not invalidate Suite B; it confirms the intended diagnosis:
  - “brittle/nonlinear control knob” under current conditioning regime.

### Axis-Effect Notes

Resolution effect:
- `512` remains better than `256` at matched horizon, but both remain in fail regime.
- this is consistent with higher-resolution representation improving incremental response without removing the underlying K-side constraint.

Horizon effect:
- at `512`, longer horizon reduces `FRG_ratio_B` (`0.6429 -> 0.5865`), consistent with deeper entry into constrained dynamics.
- at `256`, horizon effect is weaker/non-monotone (`0.3593 -> 0.4035`) and remains within constrained-fail regime.

`rb_vs_grad` caveat:
- `rb_vs_grad_median_ref` is not the primary limiter in this probe:
  - `512x200: ~0.0365`, `512x500: ~0.0039`
  - `256x500: ~0.0276`, `256x200: ~0.0457`
- despite higher `rb_vs_grad` in `256` cases, `FRG_ratio_B` is worse there.
- interpretation: channel visibility can vary, but persistent K-floor projection dominates gain-stability outcome in this envelope.

## Addendum — Suite-B detK-Floor Ablation (v16, Cell-4, `512x512`, `steps=200`)

Date: 2026-02-17

Purpose:
- test whether lowering the simulation detK regularization floor can release Suite-B local gain saturation.

Protocol:
- reference case (already available): `detK floor = 1e-6`
  - `outputs/p15-suiteb-v16-cell4-regime-probe-2x2/r512_s200/`
- ablation case (new): `detK floor = 1e-8` via simulator flag `--detk-min 1e-8`
  - `outputs/p15-suiteb-v16-cell4-detk-floor-ablation/r512_s200_detk1e-8/`
- fixed envelope:
  - `simulation-v16-cuda.py`, `cell-4`, `seed=1`
  - `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
  - Suite B: `beta*=1.0`, `delta=0.05` (triplet `[1.0, 1.05, 1.1]`)
  - `metric_blend=0.0225`, `closure=soft`, `nonlocal=off`, `domain=fixed`

Results:

| case | FRG_ratio_B | decision_gain_stability | detK_min_q10_ref | deg_detK_frac_ref | detK_floor_pinned_q10 | detK_floor_pinned_frac |
|---|---:|---|---:|---:|---|---:|
| ref (`detK floor = 1e-6`) | 0.6429058158565936 | Fail | 9.999999974752427e-07 | 1.0 | n/a | n/a |
| ablation (`detK floor = 1e-8`) | 0.47541223331915944 | Fail | 9.99999993922529e-09 | 1.0 | true | 1.0 |

Interpretation:
- `detK_min_q10_ref` tracked the new floor (`~1e-6 -> ~1e-8`), confirming the ablation changed the simulator conditioning floor.
- floor pinning persisted at the lower floor (`detK_floor_pinned_q10=true`, `detK_floor_pinned_frac=1.0`), so the run remains floor-constrained.
- `FRG_ratio_B` did not rise toward linear-ish behavior (`~1`); it decreased (`0.6429 -> 0.4754`).
- conclusion for this envelope:
  - lowering detK floor alone does not recover Suite-B gain stability.
  - the bottleneck is broader than the specific `1e-6` floor value and remains constraint-manifold dominated.

## Addendum — detK Regularizer-Form Probe (`abs_clamp` vs `pos_floor` vs `spd_shift`)

Date: 2026-02-17

Purpose:
- test whether changing the detK regularization *form* (not only floor value) changes Suite-B gain stability behavior.

Implementation:
- `simulation-v16-cuda.py` now supports:
  - `--detk-reg-mode {abs_clamp,pos_floor,spd_shift}`
  - `--eig-min`, `--eig-shift-max` (used by `spd_shift`)
- Tier-C witness now records raw-det and clamp witnesses from telemetry:
  - `detK_raw_neg_frac_median_ref`
  - `detK_raw_abs_lt_floor_frac_median_ref`
  - `detK_clamp_hit_frac_median_ref`
  - `detK_reg_floor_frac_median_ref`
  - `detK_raw_q10/q50/q90_median_ref`
  - `eig_shift_mean_median_ref`, `eig_shift_max_median_ref`

Envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B: `beta*=1.0`, `delta=0.05`
- fixed profile: `metric_blend=0.0225`, `closure=soft`, `nonlocal=off`, `domain=fixed`, `detk_min=1e-6`

Artifacts:
- `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_absclamp/`
- `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_posfloor/`
- `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_spdshift/`

Results:

| mode | FRG_ratio_B | FRG1_B | FRG2_B | detK_raw_neg_frac | detK_raw_abs_lt_floor_frac | detK_clamp_hit_frac | eig_shift_mean | eig_shift_max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| abs_clamp | 0.6429058158565936 | 4.341018473849845 | 2.790866023579622 | 7.62939453125e-06 | 0.5635185241699219 | 0.5635185241699219 | 0.0 | 0.0 |
| pos_floor | 0.6429058158565936 | 4.341018473849845 | 2.790866023579622 | 7.62939453125e-06 | 0.5635185241699219 | 0.5635185241699219 | 0.0 | 0.0 |
| spd_shift | 0.5179400211434089 | 6.870984137985185 | 3.5587576697058226 | 7.62939453125e-06 | 0.5635700225830078 | 0.5635700225830078 | 7.725488651577628e-11 | 1.0000018164646463e-06 |

Interpretation:
- `pos_floor` is effectively identical to `abs_clamp` in this envelope.
  - this matches raw witness: negative-det fraction is near-zero (`~7.6e-06` median), so sign handling is not the dominant branch here.
- large floor-hit occupancy persists in all modes (`~56.35%` of pixels with `|detK_raw| < detK_min`), and `detK_floor_pinned_frac` remains `1.0` at step-level proxy.
- `spd_shift` at `eig_min=1e-6` produces only tiny shifts (mean near zero, max near `1e-6`) and does not recover gain stability (`FRG_ratio_B` decreases vs baseline).
- conclusion:
  - in this regime, the dominant issue is widespread near-singular raw detK occupancy, not occasional negative-det inversion.
  - changing regularizer *form* without materially reducing floor-hit occupancy is insufficient to make Suite-B pass.

## Addendum — Global Isotropic Lift Probe (`K-iso-eps`) with Postshift Witness

Date: 2026-02-17

Purpose:
- test whether unconditional diagonal lift (`K += epsI`) can reduce effective floor usage and restore Suite-B gain stability.

Implementation:
- `simulation-v16-cuda.py` adds runtime knob:
  - `--k-iso-eps` (default `0.0`)
- Tier-C witness now includes:
  - `detK_postshift_abs_lt_floor_frac_median_ref`
  - `detK_used_floor_frac_median_ref`
  - `lambda2_post_q10/q50/q90_median_ref`
  - `K_xx_abs_median_ref`, `K_yy_abs_median_ref`, `traceK_median_ref`, `froK_median_ref`

Envelope:
- `simulation-v16-cuda.py`, `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B: `beta*=1.0`, `delta=0.05`
- fixed profile: `metric_blend=0.0225`, `closure=soft`, `nonlocal=off`, `domain=fixed`
- regularizer mode: `detk_reg_mode=abs_clamp`, `detk_min=1e-6`

Artifacts:
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps0/`
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-4/`
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-3/`
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-2/`

Results:

| K-iso-eps | FRG_ratio_B | detK_raw_abs_lt_floor_frac | detK_postshift_abs_lt_floor_frac | detK_used_floor_frac | lambda2_post_q50 | gain_stability |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 0.6429058158565936 | 0.5635185241699219 | 0.5635185241699219 | 0.5635185241699219 | 0.00011379730131 | Fail |
| 1e-4 | 0.5204520001098734 | 0.5635871887207031 | 0.5633869171142578 | 0.5633869171142578 | 0.000213777573663 | Fail |
| 1e-3 | 0.49798052687190726 | 0.5636749267578125 | 0.0 | 0.0 | 0.00111372274114 | Fail |
| 1e-2 | 0.4987243088454627 | 0.5640449523925781 | 0.0 | 0.0 | 0.0101142395288 | Fail |

Interpretation:
- `K-iso-eps` does what it should at the inversion stage:
  - postshift/final floor usage drops to zero for `eps >= 1e-3`.
- however, Suite-B gain ratio remains low (`~0.50`) even after floor usage is eliminated.
- this rules out “detK floor usage alone” as sufficient cause of low `FRG_ratio_B` in this envelope.
- updated diagnosis:
  - raw `K` remains near-singular over ~56% (`detK_raw_abs_lt_floor_frac` unchanged),
  - but even removing effective floor hits does not linearize beta gain,
  - so concavity likely also comes from downstream nonlinearities (notably blend-projected `g` update behavior).

Scale note (for epsilon sizing):
- `traceK_median_ref` is about `2.28e-4`, so:
  - `eps=1e-4` is sub-trace,
  - `eps=1e-3` is ~4.4x trace median,
  - `eps=1e-2` is ~44x trace median.
- despite strong lift at `1e-3` and `1e-2`, gain-stability still fails.

## Addendum — Blend Sweep in Stabilized-K Regime (`k_iso_eps=1e-3`)

Date: 2026-02-17

Purpose:
- isolate blend sensitivity after removing effective determinant-floor usage.

Envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B: `beta*=1.0`, `delta=0.05`
- fixed conditioning profile:
  - `detk_reg_mode=abs_clamp`
  - `detk_min=1e-6`
  - `k_iso_eps=1e-3`
- sweep: `metric_blend in {0.01, 0.015, 0.02, 0.0225, 0.025, 0.03}`

Artifacts:
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/`

Results:

| blend | FRG_ratio_B | FRG1_B | FRG2_B | detK_used_floor_frac | detK_postshift_abs_lt_floor_frac | lambda2_post_q50 | gain_stability |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0.01 | 0.5022995704345105 | 7.682788023548311 | 3.859061123983438 | 0.0 | 0.0 | 0.00111074809683 | Fail |
| 0.015 | 0.48049104632935357 | 8.02755500794385 | 3.8571683052261544 | 0.0 | 0.0 | 0.00111082993681 | Fail |
| 0.02 | 0.4566742652530093 | 8.607852444571142 | 3.9309846905302093 | 0.0 | 0.0 | 0.00111265666783 | Fail |
| 0.0225 | 0.497980526871794 | 6.098729869032863 | 3.037048713429675 | 0.0 | 0.0 | 0.00111372274114 | Fail |
| 0.025 | 0.4103740537912112 | 6.823043878101716 | 2.8000001754535264 | 0.0 | 0.0 | 0.00111491297139 | Fail |
| 0.03 | 0.4734233703059023 | 4.150848415651455 | 1.9651086465678816 | 0.0 | 0.0 | 0.00111705012387 | Fail |

Interpretation:
- all blends remain in concave local-gain regime (`FRG_ratio_B ~ 0.41..0.50`), far below linear-ish target (`~1`).
- this holds even though floor usage is eliminated for every sweep point (`detK_used_floor_frac=0`, `detK_postshift_abs_lt_floor_frac=0`).
- conclusion:
  - in this envelope, Suite-B concavity is not explained by determinant-floor usage or by blend value alone.
  - the dominant nonlinearity is in the broader K->g->transport->J pipeline under these operating conditions.

Interpretation lock (v16 / cell-4 / `512^2` / 200 / `beta*=1`):
- the two most obvious artifact hypotheses are now ruled out in this envelope:
  - detK floor-use artifact (removed; concavity persists),
  - blend-window artifact (swept; concavity persists).
- Suite-B therefore measures a deeper system property here:
  - read-back is present (`FRG1/FRG2 > 0`) but the operating-point gain is intrinsically concave.
- plausible mechanism focus for next diagnostics:
  - transport sensitivity bottleneck in the `beta -> (K->g) -> phi -> J` path rather than inversion-floor mechanics.
  - in v16 specifically, `phi = -kappa_grad * laplace_B + dV`; if metric-sensitive `laplace_B` contribution is weak against `dV` in this regime, proportional gain is not expected.

Suite-B gate implication:
- in this envelope, `FRG_ratio_B` behaves better as a regime/fingerprint classifier (concave vs linear-ish) than as a hard efficacy gate.

## Addendum — Cross-Version A/B Causal Fork (`v12..v16`, best-profile headers, `cell-4`, `512x512`, `steps=200`)

Date: 2026-02-17

Purpose:
- run cross-version Suite B under each simulator file's "Best full-vX run" profile to test whether stabilized-K behavior separates implementations.
- then run Suite A only for interesting versions (`v14`, `v15`, `v16`) to test strict efficacy consequences.

Artifacts:
- Suite B (`v12..v16`, `k_iso_eps in {0,1e-3}`):
  - `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/summary.md`
- Suite A follow-up (`v14..v16`, same envelope/modes):
  - `outputs/p15-suitea-interesting-v14-v16-bestcmd-cell4-512-s200-seed1/summary.md`

### Suite B: Cross-Version Separation

`k_iso_eps=0`:
- `v12=0.5781`, `v13=0.5781`, `v14=0.6439`, `v15=0.5163`, `v16=0.4886`.
- all are concave (`FRG_ratio_B < 0.8`), none pass gain-stability band.

`k_iso_eps=1e-3`:
- `v12=0.5258`, `v13=0.5258`, `v14=0.4850`, `v15=0.4009`, `v16=0.6783`.
- `v12..v15` move more concave; `v16` moves less concave (`+0.1897` vs its baseline mode).

Conditioning witness split:
- `v12..v15`: `detK_used_floor_frac_median_ref` remains high (`~0.555..0.559`) under `k_iso_eps=1e-3`.
- `v16`: `detK_used_floor_frac_median_ref` drops to `0.0` under `k_iso_eps=1e-3`.

Interpretation:
- the same isotropic lift does not move all versions into the same conditioning regime.
- for `v16`, stabilized mode is a real operator-regime transition; for `v12..v15`, it is not.
- Suite B therefore provides a mechanistic separator, not only a pass/fail statistic.

### Suite A: Follow-up on Interesting Versions (`v14..v16`)

`k_iso_eps=0`:
- `v14`: `Weak-effective`, strict `Not-effective` (fails `FRG_ratio`).
- `v15`: `Weak-effective`, strict `Not-effective` (fails `OCR_active`, `FRG_ratio`).
- `v16`: `Effective` (loose), strict `Not-effective` (fails `|DeltaRLI_auc|`).

`k_iso_eps=1e-3`:
- `v14`: strict `Not-effective` (fails `FRG_ratio`).
- `v15`: strict `Not-effective` (fails `FRG_ratio`; OCR rises above threshold).
- `v16`: strict `Effective` (all strict gates pass).

Interpretation:
- v16 is the only version in this envelope with a demonstrated strict-effective regime switch under stabilized K.
- v14/v15 remain FRG-ratio-limited in both modes.
- this is the practical "A/B fork":
  - Suite B finds where conditioning/controllability changes by version.
  - Suite A verifies whether that change unlocks strict efficacy.

### Regime-Label Refinement (Tier-C interpretation)

To avoid overloading a single `saturated/kink` bucket, Suite-B interpretation is refined into:
- `clamp-dominated concavity`: low `FRG_ratio_B` with high `detK_used_floor_frac`.
- `transport-dominated concavity`: low `FRG_ratio_B` with near-zero `detK_used_floor_frac`.
- `linear-ish`: ratio in pass band.

Applied reading for this experiment:
- `v12..v15`: clamp-dominated concavity in both modes.
- `v16 @ k_iso_eps=1e-3`: transport-dominated concavity (floor usage removed, ratio still sub-linear).

## Addendum — Two-Scale Gate-Ablation Sign Flip (`v16`, Suite B, `delta=0.01` vs `delta=0.02`)

Date: 2026-02-17

Purpose:
- isolate whether the low-ratio micro behavior at `delta=0.01` comes from adaptive-domain/nonlocal gates or from intrinsic transport concavity.
- test the same gate toggles at `delta=0.02` to check if gate influence is scale-dependent.

Locked envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B operating point: `beta*=1.0`
- fixed profile: `closure=soft`, `operator_diagnostics=on`, `metric_blend=0.0225`
- fixed conditioning: `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- quality diagnostics enabled: `run_noise_floor`, mask-overlap witnesses, stepwise FRG-ratio witness.

Artifacts:
- `delta=0.01` control:
  - `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-rerun-newdiag/simulation-v16-cuda/seed-1/tierC_scores.json`
- `delta=0.01` gate ablations:
  - `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/`
- `delta=0.02` control + gate ablations:
  - `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/`

### Results at `delta=0.01` (B-micro)

| case | mode change | FRG_ratio_B | FRG_ratio_B_stepwise_median |
|---|---|---:|---:|
| control | `domain=adaptive`, `nonlocal=on` | 0.37668306096465 | 0.3719775879128614 |
| A | `domain=fixed`, `nonlocal=on` | 0.5396883583316554 | 0.5551368945748573 |
| B | `domain=adaptive`, `nonlocal=off` | 0.39997546439478315 | 0.45494868031988933 |
| C | `domain=fixed`, `nonlocal=off` | 0.44673415820176876 | 0.4917215891561054 |

### Results at `delta=0.02` (B-meso)

| case | mode change | FRG_ratio_B | FRG_ratio_B_stepwise_median |
|---|---|---:|---:|
| control | `domain=adaptive`, `nonlocal=on` | 0.7514924215594879 | 0.6668180939482744 |
| A | `domain=fixed`, `nonlocal=on` | 0.4768648539369732 | 0.4847756965225909 |
| B | `domain=adaptive`, `nonlocal=off` | 0.5278282726730542 | 0.5271670544250981 |
| C | `domain=fixed`, `nonlocal=off` | 0.5807172850957488 | 0.5660097878209219 |

### Sign-Flip Summary (ablation minus control)

| case | `delta=0.01` | `delta=0.02` |
|---|---:|---:|
| A (`domain fixed`) | +0.16300529736700538 | -0.2746275676225147 |
| B (`nonlocal off`) | +0.023292403430133137 | -0.22366414888643367 |
| C (both off) | +0.07005109723711876 | -0.17077513646373906 |

### Mechanistic Interpretation

- Gate effects flip sign with perturbation scale (`delta`):
  - at B-micro (`delta=0.01`), full adaptive+nonlocal control is the lowest-ratio setting.
  - at B-meso (`delta=0.02`), full adaptive+nonlocal control is the highest-ratio setting.
- domain adaptivity is the dominant gate contributor in both directions:
  - largest positive shift at `delta=0.01` when fixed (`+0.1630`),
  - largest negative shift at `delta=0.02` when fixed (`-0.2746`).
- nonlocal contributes secondarily, with smaller magnitude than domain in this probe.
- interpretation:
  - adaptive/nonlocal gating behaves as a micro-kink amplifier at very local probe scale,
  - the same gates act as meso-scale stabilizers over the larger local window.

### Artifact-Exclusion Checks

- det-floor artifact excluded in all runs:
  - `detK_used_floor_frac_median_ref = 0.0`.
- noise-floor artifact excluded:
  - `FRG_noise = 0.0`.
- moving-support artifact not dominant:
  - active-mask overlaps remain high (`~0.85..0.95` across ablations).
- stepwise ratio corroborates aggregate ratio ordering in all cases.

### Canonical Explanation Text

“At `delta=0.01`, v16 exhibits a sharp gain concavity (`FRG_ratio_B≈0.377`) despite zero detK floor usage, high active-mask overlap, and zero noise-floor repeat error, indicating a genuine dynamical kink rather than measurement instability. Gate ablations show the kink is amplified primarily by adaptive-domain gating (ratio rises to `≈0.540` when domain is fixed) and secondarily by nonlocal coupling (ratio rises to `≈0.400` when nonlocal is disabled). Disabling both increases the ratio to `≈0.447`, implying that beyond gating, the transport/operator remains intrinsically concave in this envelope.”

“Under stabilized-K conditions (`k_iso_eps=1e-3`; detK floor inactive), v16 exhibits a scale-dependent interaction between the gain probe `delta` and gating mechanisms (adaptive domain + nonlocal coupling). At `delta=0.01` the full gated configuration produces the lowest FRG ratio (`≈0.377`), and disabling domain adaptivity increases the ratio to `≈0.540`, indicating micro-scale kink sensitivity induced by gating. At `delta=0.02` the sign flips: the gated configuration produces the highest ratio (`≈0.751`), while disabling domain adaptivity drops the ratio to `≈0.477`, indicating that the same mechanisms act as meso-scale stabilizers. Across all cases, noise-floor repeats are zero and active-mask overlaps remain high, ruling out numerical or masking artifacts. Thus `delta` functions as a resolution lens, separating micro-kink behavior from meso-scale gain stabilization.”

### Practical Suite-B Update

- treat Suite B as a two-scale diagnostic lens in this regime:
  - B-micro: `delta=0.01` for threshold/kink sensitivity.
  - B-meso: `delta=0.02` for effective operating-point smoothness.
- do not compress these into one pass/fail number; report both scales explicitly.

## Addendum — v12-v15 Delta Sweep Under Clamp-Dominated Regime (`delta=0.05` vs `delta=0.1`)

Date: 2026-02-17

Purpose:
- check whether increasing Suite-B local step size changes gain-stability interpretation for `v12..v15` under each file-header best profile.

Artifact:
- `outputs/p15-suiteb-v12-v15-delta0p05-0p1-bestcmd-cell4-512-s200-seed1/summary.md`

Locked envelope:
- lane: `simulation-v12-cuda.py`, `simulation-v13-cuda.py`, `simulation-v14-cuda.py`, `simulation-v15-cuda.py`
- landscape: `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B: `beta*=1.0`, `delta in {0.05, 0.1}`
- common controls: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- diagnostics: `run_noise_floor` enabled

Results:

| delta | v12 | v13 | v14 | v15 |
|---:|---:|---:|---:|---:|
| 0.05 | 0.5258 | 0.5258 | 0.4850 | 0.4009 |
| 0.1  | 0.5743 | 0.5743 | 0.4842 | 0.6118 |

Interpretation:
- all four versions remain clamp-dominated at both deltas:
  - `detK_used_floor_frac_median_ref` stays high (`~0.555..0.559`) in every run.
- ratio changes with delta are non-monotone across versions, which is expected under projection/clamp domination:
  - `v12/v13` drift upward (`0.526 -> 0.574`),
  - `v14` is nearly flat (`0.485 -> 0.484`),
  - `v15` changes the most (`0.401 -> 0.612`).
- FRG magnitudes scale consistently with the normalized-by-`|delta|` definition:
  - `FRG1_B` roughly halves when delta doubles (`0.05 -> 0.1`), confirming bookkeeping consistency.
- mask overlaps remain stable and `FRG_noise=0` throughout, ruling out masking/noise artifacts.

Consequence for Suite-B semantics:
- for `v12..v15`, the delta sweep did not reveal regime switching; it sampled different points on the same clamp-dominated manifold.
- therefore, in these versions, Suite B is best treated as a regime fingerprint (comparative concavity profile) rather than a strict controllability pass/fail gate.

## Addendum — v16 Cell-Dependence at Fixed Meso Probe (`cell-1..4`, `delta=0.02`)

Date: 2026-02-17

Purpose:
- test whether v16 gain stability at `delta=0.02` is a version-level property or a cell/state-level property under identical runtime settings.

Artifact:
- `outputs/p15-suiteb-v16-cell1-4-delta0p02-bestcmd-512-s200-seed1/summary.md`

Locked envelope:
- lane: `simulation-v16-cuda.py`
- cells: `cell-1..cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B: `beta*=1.0`, `delta=0.02`
- fixed profile: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `operator_diagnostics=on`
- fixed conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- diagnostics: `run_noise_floor` enabled

Core result:
- `cell-1` is linear-ish and passes Suite B:
  - `FRG_ratio_B=0.8676` (`Pass`), `decision_strict_A=Effective`.
- `cell-2..cell-4` remain transport-dominated concave:
  - `cell-2`: `0.4437`,
  - `cell-3`: `0.3991`,
  - `cell-4`: `0.4630`,
  - all strict-fail on `FRG_ratio`.

Mechanistic implications:
- this is a direct counterexample to “v16 is inherently kinkier”:
  - same code and same conditioning yield both controllable and concave regimes depending on cell composition.
- conditioning artifacts are ruled out as the differentiator here:
  - all four cells have `detK_used_floor_frac_median_ref=0.0`,
  - all four cells have `FRG_noise=0.0`,
  - active-mask overlaps remain high.

What this rules out:
- “higher rb channel share causes linearity” is not supported:
  - `cell-1` has lower `rb_vs_grad_median_ref` (`0.0683`) than `cell-2/3` (`~0.075..0.076`) but is more linear.
- “lower rb variability causes linearity” is not supported:
  - `cell-1` has the highest `T_rb_cv_median_ref` (`6.79`) while concave cells are lower (`~5.09..5.38`).

Current best explanation:
- gain-stability difference is structural (state/field dependent), likely driven by geometry/support/gating interactions rather than gross channel magnitudes.
- adaptive-domain activity is still a leading suspect for the residual split, but explicit domain-adapt activity metrics are not currently exported in Tier-C packets.

Paper-level conclusion:
- in v16, gain stability is primarily a state/cell property, not a version property.
- v16 therefore exhibits richer RC-consistent phenomenology:
  - controllable linear-ish operation (`cell-1`) and concave operation (`cell-2..4`) within one implementation.

## Addendum — v16 Cell-1 Gate Decomposition at Two Scales (`delta=0.01`, `delta=0.02`)

Date: 2026-02-17

Purpose:
- explain why `cell-1` has a meso pass (`delta=0.02`) but micro failure (`delta=0.01`) under the same v16 profile.
- decompose gate contributions one-at-a-time: domain adaptive gate (A), nonlocal coupling (B), and both off (C).

Artifact:
- `outputs/p15-suiteb-v16-cell1-delta0p01-0p02-gateablation-bestcmd-512-s200-seed1-rerun2/summary.md`

Locked envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B: `beta*=1.0`, `delta in {0.01, 0.02}`
- fixed profile: `closure=soft`, `operator_diagnostics=on`
- fixed conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`, `domain_adapt_strength=0.3`
- diagnostics: `run_noise_floor` enabled

Results:

| delta | mode | FRG_ratio_B | pass_B |
|---:|---|---:|---|
| 0.01 | control (`adaptive+nonlocal`) | 0.378427627139 | false |
| 0.01 | A (`domain fixed`, nonlocal on) | 0.562116370912 | false |
| 0.01 | B (`adaptive`, nonlocal off) | 0.297367824302 | false |
| 0.01 | C (`domain fixed`, nonlocal off) | 0.297738915568 | false |
| 0.02 | control (`adaptive+nonlocal`) | 0.867626846074 | true |
| 0.02 | A (`domain fixed`, nonlocal on) | 0.583846118748 | false |
| 0.02 | B (`adaptive`, nonlocal off) | 0.497420952284 | false |
| 0.02 | C (`domain fixed`, nonlocal off) | 0.573890649689 | false |

Gate effect vs control:
- `delta=0.01`:
  - `A-control = +0.183688743772`
  - `B-control = -0.081059802838`
  - `C-control = -0.080688711572`
- `delta=0.02`:
  - `A-control = -0.283780727326`
  - `B-control = -0.370205893790`
  - `C-control = -0.293736196385`

Mechanistic interpretation:
- scale-dependent sign flip is confirmed for domain gating:
  - at micro scale (`delta=0.01`), domain adaptivity depresses ratio (fixing domain helps).
  - at meso scale (`delta=0.02`), domain adaptivity is required for the controllability window (fixing domain hurts).
- nonlocal has no sign flip in this cell:
  - turning nonlocal off reduces ratio at both scales, with stronger impact at meso scale.
- meso pass is therefore a joint-gating effect:
  - only full `adaptive+nonlocal` reaches `FRG_ratio_B=0.8676` and passes.

Artifact exclusion checks:
- all runs: `detK_used_floor_frac_median_ref=0.0`.
- all runs: `FRG_noise=0.0`.
- active-mask overlaps remain high (`~0.90..0.96`).

Conclusion:
- `cell-1` shows a genuine two-scale controllability window.
- adaptive domain and nonlocal are micro/meso asymmetric controls in this regime:
  - domain gate is micro-destabilizing but meso-stabilizing,
  - nonlocal is stabilizing at both scales, especially at meso scale.
