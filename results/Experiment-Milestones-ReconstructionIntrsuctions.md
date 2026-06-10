# Experiment Milestones Reconstruction Instructions (Papers 12-24)

Purpose:
- provide copy/paste reconstruction steps from scratch where possible,
- avoid unnecessary dependence on historical `outputs/`,
- focus on reproducing proof-level outcomes rather than byte-identical historical numbers.

Scope:
- these instructions are derived from the current paper trace and current scripts in this repo,
- no commands were executed while preparing this document,
- where the paper trace still depends on multi-stage artifact wiring, that dependency is stated explicitly rather than flattened.

## 0) Global Bootstrap (Run Once)

```bash
# Run from the repository root.

python -m venv venv
./venv/bin/pip install -U pip
./venv/bin/pip install -r requirements-cuda.txt

mkdir -p outputs/landscapes
for cell in 0 1 2 3 4; do
  for n in 64 128 512; do
    ./venv/bin/python experiments/scripts/build_coherence_landscape.py \
      --spec "configs/landscapes/cell-${cell}.json" \
      --nx "${n}" --ny "${n}" --dx 0.1 \
      --out "outputs/landscapes/cell-${cell}-nx${n}"
  done
done
```

Optional sanity checks:

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py
./venv/bin/python -m pytest -q tests/test_landscape_spec_contract.py tests/test_init_field_loader.py
```

## Global Reconstruction Rules

- `Semantic equivalence, not byte identity`: success means reproducing the same claim-relevant semantics, contract status, and evidence direction, not matching every floating-point value from the historical paper run.
- `Immutable roots`: do not reuse an existing `outputs/...` root. Later papers, especially `P20-P21`, assume immutable per-root manifests and fail-closed provenance.
- `CUDA expectation`: heavy simulation packets in `P19-P21` are effectively CUDA-first in the paper trace. CPU-only replay is not treated as equivalent evidence for those stages.
- `Manifest discipline`: when a paper log records root manifests or output manifests, treat those as part of the evidence, not optional housekeeping.
- `PYTHONPATH discipline`: some validation and packaging commands in the paper trace explicitly use `PYTHONPATH=.`. Preserve that when the paper log does so.
- `Authoritative-root names are not sacred`: if you regenerate the same stage in a fresh root with the same locked contract and semantic result, that is acceptable. What matters is the stage contract and evidence payload, not reproducing names like `S62-...-r1`.

## Paper 12 (v16 Runtime Closure)

Reconstruction status: `from-zero reproducible`
Proof target:
- rerun the canonical v16 closure packet and recover the baseline, ablation, and gate summaries.

```bash
bash experiments/scripts/run_v16_iteration7_all.sh
```

Primary proof artifacts:
- `outputs/v16-iter1-baseline/summary.md`
- `outputs/v16-ablations/summary.md`
- `outputs/v16-iter6-gate/summary.md`

Equivalence rule:
- exact telemetry values may drift,
- the closure story should remain the same: baseline runs, ablations separate behavior, and gate summaries exist with the same semantic interpretation.

---

## Paper 13 (Field Persistence Separation)

Reconstruction status: `from-zero reproducible for main claim`
Proof target:
- reproduce the smoke baseline where rows remain `undetermined`,
- reproduce the adaptive probes that separate implosion-like from contractile behavior,
- rerun the tightened classifier on those artifacts.

1) Reproduce smoke baseline where rows remain `undetermined`:

```bash
OUT_DIR=outputs/p13b-field-persistence-smoke-iter4-sec6-rerun9 \
INCLUDE_ADAPTIVE_STRESS=1 \
EXPECTED_MIN_MASK_UPDATE_EVENTS=1 \
EXPECTED_MIN_MASK_CHURN_MAX=0.01 \
./experiments/scripts/run_field_persistence_smoke.sh
```

2) Reproduce adaptive probes used for mode separation:

```bash
./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-adapt-churn-probe4 \
  --steps 200 --nx 256 --ny 256 --dx 0.1 --seed 1 \
  --snapshot-interval 5 --storage-mode memory \
  --field-interval 5 --field-downsample 1 \
  --sim-extra-args "--closure-mode soft --domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 5 --domain-adapt-strength 0.3 --activity 0.65" \
  --domain-modes adaptive --nonlocal-modes on --continue-on-error

./venv/bin/python experiments/scripts/run_field_persistence_ablation.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --out-dir outputs/p13b-adapt-churn-probe5 \
  --steps 200 --nx 256 --ny 256 --dx 0.1 --seed 1 \
  --snapshot-interval 5 --storage-mode memory \
  --field-interval 5 --field-downsample 1 \
  --sim-extra-args "--closure-mode soft --domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 50 --domain-adapt-strength 0.3 --activity 0.65" \
  --domain-modes adaptive --nonlocal-modes on --continue-on-error
```

3) Reclassify with tightened classifier semantics:

```bash
./venv/bin/python experiments/scripts/classify_field_failure_mode.py \
  --artifact-dir outputs/p13b-adapt-churn-probe4/adaptive-nonlocal-on-baseline \
  --update-field-scores --emit-report

./venv/bin/python experiments/scripts/classify_field_failure_mode.py \
  --artifact-dir outputs/p13b-adapt-churn-probe5/adaptive-nonlocal-on-baseline \
  --update-field-scores --emit-report
```

Equivalence rule:
- exact field scores may drift,
- the important reconstruction target is the same qualitative split between undetermined smoke behavior and adaptive failure-mode separation.

---

## Paper 14 (FRG Suite Semantics Split)

Reconstruction status: `from-zero reproducible`
Proof target:
- rerun the FRG suites smoke matrix and recover the semantic split artifacts.

```bash
bash experiments/scripts/run_readback_frg_suites_matrix_smoke.sh
```

Optional larger matrix:

```bash
bash experiments/scripts/run_readback_iteration6_matrix.sh
```

Primary proof artifacts:
- `outputs/readback-baseline/frg-suites-matrix-smoke/suiteA/.../scores.json`
- `outputs/readback-baseline/frg-suites-matrix-smoke/suiteB/.../tierC_scores.json`

Equivalence rule:
- exact scores may drift,
- suite-level semantic separation and the contract split between score families should remain intact.

---

## Paper 15 (Coherence Landscape Efficacy Window)

Reconstruction status: `from-zero reproducible for core efficacy packet`
Proof target:
- regenerate the canonical efficacy pack,
- regenerate the blend-ablation map,
- recover the same OCR-limited efficacy interpretation.

1) Canonical efficacy pack:

```bash
bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh
```

2) Regime-map blend ablation (cell-4):

```bash
bash experiments/scripts/run_landscape_iteration5_blend_ablation.sh
```

3) Cross-cell blend ablations:

```bash
for cell in 1 2 3 4; do
  INIT_FIELD="outputs/p15-iter5-efficacy/compiled-fields/cell-${cell}-nx128-ny128/init_field.npz" \
  OUT_ROOT="outputs/p15-iter5-blend-ablation-cell-${cell}" \
  bash experiments/scripts/run_landscape_iteration5_blend_ablation.sh
done
```

Primary proof artifacts:
- `outputs/p15-iter5-efficacy/summary/comparison_metrics.tsv`
- `outputs/p15-iter5-efficacy/summary/comparison_summary.json`
- `outputs/p15-iter5-efficacy/summary/comparison_panel.png`
- `outputs/p15-iter5-blend-ablation/summary.tsv`

Equivalence rule:
- exact efficacy numbers may drift,
- the core result should remain the same: pipeline reproducible, efficacy OCR-limited under the locked profile, with cell-4 strongest on the non-OCR gates.

---

## Paper 16 (Rotation Interventions)

Reconstruction status: `partial`
Proof target:
- reproduce the two adaptive-envelope reruns that support the adaptive-rescue story,
- recover the same bounded intervention interpretation.

1) Cell-1 adaptive envelope rerun:

```bash
PYTHON_BIN=venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1 \
CONDITIONS='cell-1=outputs/landscapes/cell-1-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
WARMUP_STEPS=200 OMEGAS=0.5 SIGMAS=0.05 MEMORY_GAMMAS=0.05 INCLUDE_R2B=1 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode off --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

2) Cell-4 adaptive envelope rerun:

```bash
CUDA_VISIBLE_DEVICES=1 \
PYTHON_BIN=venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1 \
CONDITIONS='cell-4=outputs/landscapes/cell-4-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
WARMUP_STEPS=200 OMEGAS=0.5 SIGMAS=0.05 MEMORY_GAMMAS=0.05 INCLUDE_R2B=1 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode on --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

Current gap:
- the prior-imploder closure packet is still not reduced to a single canonical reconstruction command in the same way as the two reruns above.

Equivalence rule:
- exact metrics may drift,
- the adaptive-rescue lane should remain bounded and non-universal, matching the paper’s limited validity claim.

---

## Paper 17 (Homeostasis Bounded-Validity Lane)

Reconstruction status: `from-zero reproducible`
Proof target:
- rerun the staged v18/v17 packets used to establish the bounded-validity lane.

```bash
bash experiments/scripts/run_v18_iter2_imploder_harness.sh

./venv/bin/python experiments/scripts/run_v18_iter2_value_sweep.py \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4

./venv/bin/python experiments/scripts/run_v18_iter2_candidate_generalization.py \
  --conditions cell-0,cell-1 \
  --setpoint-anchor source_init \
  --cuda-devices 0,1,2,3 \
  --parallel-workers 4

bash experiments/scripts/run_v18_iteration4_matrix.sh
bash experiments/scripts/run_v17_iteration5_matrix.sh
```

Optional cross-paper join:

```bash
./venv/bin/python experiments/scripts/run_v17_iteration5_p13_p14_compare.py \
  --matrix-root <ITER5_MATRIX_ROOT>
```

Equivalence rule:
- exact thresholds may drift,
- the bounded-validity interpretation should survive: the lane is real but conditional, not general closure.

---

## Paper 18 (Lens-RB512 Parameter Sweep Phenomenology)

Reconstruction status: `partial`
Proof target:
- rebuild a comparable lens sweep manifest,
- rerun the explore pipeline on a locked envelope,
- recover the same phenomenology ranking logic.

1) Create a reconstruction manifest for `xi/zeta` sweep on `cell-4` at `512`:

```bash
mkdir -p results/repro-manifests
cat > results/repro-manifests/p18-paper18-lens512-xi-zeta-v1.json <<'JSON'
{
  "schema_id": "p18_campaign_manifest_v1",
  "campaign_id": "p18-paper18-lens512-xi-zeta-v1",
  "campaign_kind": "core_only",
  "baseline_health_policy_id": "p18_baseline_health_claim_512_dx0p1_steps2000_v1",
  "analysis_bundle": {
    "window_policy_id": "rhs_windowing_v1_equal10_over_total_steps",
    "scalar_policy_id": "p18_scalars_v1",
    "slope_method_id": "p18_slope_v1_ols_on_window_means",
    "crossover_persistence_id": "p18_crossover_v1_2_consecutive_windows"
  },
  "envelope": {
    "sim_script": "simulations/active/simulation-v18-cuda.py",
    "cell": "cell-4",
    "init_field": "outputs/landscapes/cell-4-nx512/init_field.npz",
    "nx": 512,
    "ny": 512,
    "dx": 0.1,
    "steps_fast": 1200,
    "steps_long": 3200,
    "allow_mixed_envelopes": false
  },
  "acceptance": {
    "rule_id": "p18_rank_v1_tcross_then_tail_slope_then_readback_guard"
  },
  "threshold_bundle": {
    "bundle_id": "p18_thresholds_v1"
  },
  "policy_bundle": {
    "bundle_id": "p18_policy_ids_v1"
  },
  "discretization": {
    "comparability_mode": "comparable",
    "rescaling_note": ""
  },
  "fixed_knobs": {
    "closure_mode": "soft",
    "nonlocal_mode": "on",
    "domain_mode": "fixed"
  },
  "baseline": {
    "row_spec": {
      "xi_grad_scale": 1.0,
      "zeta_flux_scale": 1.0
    },
    "seeds": [1, 42]
  },
  "sweep": {
    "knob_specs": [
      { "knob": "xi_grad_scale", "family": "core", "values": [0.4, 0.5, 0.6] },
      { "knob": "zeta_flux_scale", "family": "core", "values": [1.0, 1.5, 2.0] }
    ],
    "seeds": [1, 42]
  },
  "promotion": {
    "stage1_horizon_steps": 1200,
    "stage2_horizon_steps": 3200,
    "max_stage2_rows_per_seed": 2,
    "ranking_rule_id": "p18_rank_v1_tcross_then_tail_slope_then_readback_guard"
  },
  "boundary_probe": {
    "probe_policy_id": "p18_probe_v1",
    "enabled": true
  },
  "crosspaper": {
    "mode": "provisional",
    "required_papers": [13, 14, 15, 16]
  },
  "tolerances": {
    "baseline_health": {
      "R_tail_over_init": { "abs": 0.08, "rel": 0.08 },
      "p2r_tail_over_init": { "abs": 0.08, "rel": 0.08 },
      "J_clamp_hit_fraction": { "abs": 0.01, "rel": 0.25 },
      "dt_adv_fallback_fraction": { "abs": 0.01, "rel": 0.25 }
    }
  }
}
JSON
```

2) Run explore pipeline on this manifest:

```bash
bash experiments/p18/scripts/run_p18_explore.sh \
  --execution-backend simulator \
  --manifest results/repro-manifests/p18-paper18-lens512-xi-zeta-v1.json \
  --policy experiments/p18/manifests/p18_nightly_policy_v1.json \
  --sim-python-bin ./venv/bin/python \
  --simulator-storage-mode memory \
  --simulator-snapshot-interval 100
```

Current gap:
- the full `E1-E8` paper-grade replay path still is not collapsed into a single canonical reconstruction wrapper.

Equivalence rule:
- exact ranking numbers may drift,
- the key target is the same ordering logic and boundary-screening phenomenology under the locked manifest.

---

## Paper 19 (Scale-Free Variables + Readback Causality)

Reconstruction status: `partial-strong`
Proof target:
- reproduce the scale-free calibration packet,
- reproduce the causal control packet that compares `RB_on`, `RB_off`, and geometry-frozen mediation,
- if aiming for paper-grade parity, also reconstruct the lever sweep and long-horizon confirmation rather than relying on the causal packet alone.

1) Calibration sweep (current canonical entrypoint):

```bash
./venv/bin/python experiments/scripts/run_v19_calibration_sweep.py \
  --calib-id section3-sweep-plan \
  --out-root outputs/v19-calibration-s3 \
  --execute \
  --cuda-devices 0
```

2) Long-horizon causal controls with witness outputs:

```bash
./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py \
  --run-id v19-knob-s42-rb-persistence-repro-v1 \
  --out-root outputs \
  --seeds 1,42,99 \
  --cuda-devices 0,1 \
  --steps 2000 \
  --nx 512 --ny 512 --dx 0.1 \
  --snapshot-interval 50 \
  --storage-mode memory \
  --field-interval 10 \
  --field-downsample 4 \
  --tail-window 200 \
  --init-field outputs/landscapes/cell-1-nx512/init_field.npz \
  --metric-blend-on 0.05 \
  --k-iso-eps 1e-3 \
  --include-shuffle-control
```

Primary proof artifacts:
- `outputs/v19-knob-s42-rb-persistence-repro-v1/s42_readback_persistence_summary_v1.json`

Evidence-critical but not yet collapsed to single reconstruction wrappers in this document:
- `S40` lever isolation for `metric_blend` and `k_iso_eps`,
- `S41` long-horizon confirmation of candidate profiles,
- `S42` causal controls above.

Equivalence rule:
- exact magnitudes may drift,
- the key semantic outcomes should persist:
- `relative_spd` regularization remains the active invariant,
- `metric_blend` behaves as the main geometry-activity dial,
- `k_iso_eps` exhibits a transition region near the working envelope,
- `RB_on` vs `RB_off` remains near-null in the tested H2 regime,
- geometry-frozen mediation remains the dominant shift.

---

## Paper 20 (Explore-Only Basin Phenomenology Program)

Reconstruction status: `partial from zero`
Proof target:
- regenerate the multi-input Section-1 feature manifest,
- carry that through clustering and thresholding,
- then rebuild the non-promoting synthesis and final closeout artifacts from semantically equivalent regenerated roots.

Important reconstruction rule:
- `P20` does not start from a single `P19` summary. Section-1 in the paper trace consumes at least two `--summary-json` inputs, one cell-level packet for `cell-4` and one for `cell-1`.

Suggested prereq reconstruction packet for `P20` inputs:

```bash
./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py \
  --run-id v19-p20-cell4-repro-v1 \
  --out-root outputs \
  --seeds 1,42,99 \
  --cuda-devices 0,1 \
  --steps 2000 \
  --nx 512 --ny 512 --dx 0.1 \
  --snapshot-interval 50 \
  --storage-mode memory \
  --field-interval 10 \
  --field-downsample 4 \
  --tail-window 200 \
  --init-field outputs/landscapes/cell-4-nx512/init_field.npz \
  --metric-blend-on 0.05 \
  --k-iso-eps 1e-3

./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py \
  --run-id v19-p20-cell1-repro-v1 \
  --out-root outputs \
  --seeds 1,42,99 \
  --cuda-devices 0,1 \
  --steps 2000 \
  --nx 512 --ny 512 --dx 0.1 \
  --snapshot-interval 50 \
  --storage-mode memory \
  --field-interval 10 \
  --field-downsample 4 \
  --tail-window 200 \
  --init-field outputs/landscapes/cell-1-nx512/init_field.npz \
  --metric-blend-on 0.05 \
  --k-iso-eps 1e-3
```

Note:
- the historical paper trace used specific `S49a/S49b` roots and a broader cell-1 packet. For reconstruction, semantically equivalent regenerated summaries are acceptable, but you still need at least two Section-1 inputs.

Stage 1: Section-1 feature contract packet

```bash
./venv/bin/python experiments/scripts/v20_section1_contracts.py inventory \
  --summary-json outputs/v19-p20-cell4-repro-v1/s42_readback_persistence_summary_v1.json \
  --summary-json outputs/v19-p20-cell1-repro-v1/s42_readback_persistence_summary_v1.json \
  --out outputs/v20-repro/section1/reports/telemetry_key_inventory_v1.json

./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-contract \
  --out outputs/v20-repro/section1/reports/gic_feature_vector_contract_v1.json

./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-smoke \
  --summary-json outputs/v19-p20-cell4-repro-v1/s42_readback_persistence_summary_v1.json \
  --summary-json outputs/v19-p20-cell1-repro-v1/s42_readback_persistence_summary_v1.json \
  --max-pairs 3 \
  --out outputs/v20-repro/section1/reports/feature_vector_build_smoke_v1.json

./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest \
  --summary-json outputs/v19-p20-cell4-repro-v1/s42_readback_persistence_summary_v1.json \
  --summary-json outputs/v19-p20-cell1-repro-v1/s42_readback_persistence_summary_v1.json \
  --out outputs/v20-repro/section1/reports/gic_feature_manifest.json
```

Stage 2: clustering and threshold bundle

```bash
./venv/bin/python experiments/scripts/v20_section2_clustering.py \
  --feature-manifest outputs/v20-repro/section1/reports/gic_feature_manifest.json \
  --out-dir outputs/v20-repro/section2

./venv/bin/python experiments/scripts/v20_section2b_thresholds.py calibrate-freeze \
  --feature-manifest outputs/v20-repro/section1/reports/gic_feature_manifest.json \
  --gic-assignments outputs/v20-repro/section2/reports/gic_assignments.json \
  --gic-stability outputs/v20-repro/section2/reports/gic_stability_summary.json \
  --out-dir outputs/v20-repro/section2b
```

Stage graph after Section 2B:

- `Section 3A/3B/3C`: build the three guardrail reports that later enabled consumers require.
- `Section 4B`: build redistribution / noisefloor assets used by synthesis consumers.
- `Section 6A/6B/6C`: build anchors, replay evidence, perturb results, and perturb-return metrics.
- `Section 7B`: build populated directionality / spark-flow / pre-switch / history outputs.
- `Section 8B`: build SCI outputs and cross-landscape SCI summary.
- `Section 5B basin cards`: requires feature manifest, assignments, stability, threshold bundle, all three guardrails, redistribution ledger, Section-7B outputs, perturb-return metrics, SCI, stability-gain summary, and optional dt context.
- `Section 9A synthesis`: requires threshold bundle, assignments, redistribution ledger, basin cards, Section-7B summary, SCI summary, predictive model metrics, LOO model metrics, and optional dt context.
- `Section 10B final closeout`: requires threshold bundle, pre-coding summary, Section-0 inventory, Section-7B summary, Section-8B summary, Section-9A summary, Section-9B summary, AC matrix path, and manifests.

Current gap:
- `P20` still needs a single canonical orchestrator or at least an explicit dependency-DAG wrapper. The stage scripts are real, but the paper-grade evidence path is not linear enough to summarize as “then continue with...” without losing crucial wiring.

Equivalence rule:
- exact cluster memberships, calibration numbers, and root names may drift,
- the closeout semantics should not:
- explore-only framing remains explicit,
- no promotion or global monotone-RB claim appears,
- fail-closed `partial_computed` outputs remain explicit where evidence is insufficient,
- the final closeout should still preserve the same deferred boundary if switch-edge support is absent.

---

## Paper 21 (v21 Spark-Proxy / Split-Adjacent Phenomenology)

Reconstruction status: `replayable from prior generated stage`
Proof target:
- regenerate the baseline lock and determinism envelope,
- regenerate the Stage-A grids for `cell1` and `cell4`,
- then replay the later dossier / determinism / sweep / report builders from those regenerated roots.

Important status distinction:
- `E-004` onward is scriptable today,
- `from-zero` reconstruction is not yet packaged because `E-001/E-002/E-003` bootstrap generation is still missing a canonical runner.

Bootstrap stages that must exist before later replay:

- `E-001`: I0 contract lock + I1 baseline packets + determinism audit.
- `E-002`: `cell1` Stage-A `3x3` screening grid under the locked envelope.
- `E-003`: `cell4` Stage-A `3x3` screening grid under the locked envelope.

What is replayable today once bootstrap roots exist:

```bash
./venv/bin/python experiments/scripts/p21e_i4_matrix_triage_builder.py \
  --cell1-root <E002_ROOT> \
  --cell4-root <E003_ROOT> \
  --out-root outputs/p21e/S62-e004-i4-crosscell-matrix-triage-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i5_stageb_dossier_builder.py \
  --e004-root outputs/p21e/S62-e004-i4-crosscell-matrix-triage-REPRO-r1 \
  --cell1-root <E002_ROOT> \
  --cell4-root <E003_ROOT> \
  --out-root outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py \
  --e005-root outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-REPRO-r1 \
  --out-root outputs/p21e/S70-e006-i6-stageb-replay-determinism-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i7_stagec_sweep2_runner.py \
  --e006-root outputs/p21e/S70-e006-i6-stageb-replay-determinism-REPRO-r1 \
  --out-root outputs/p21e/S71-e007-i7-stagec-sweep2-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i8_stagec_sweep3_runner.py \
  --e006-root outputs/p21e/S70-e006-i6-stageb-replay-determinism-REPRO-r1 \
  --out-root outputs/p21e/S74-e008-i8-stagec-sweep3-REPRO-r1 \
  --cuda-devices 0,1,2,3 --max-workers 4

./venv/bin/python experiments/scripts/p21e_i9_candidate_regime_report_runner.py \
  --e004-root outputs/p21e/S62-e004-i4-crosscell-matrix-triage-REPRO-r1 \
  --e005-root outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-REPRO-r1 \
  --e006-root outputs/p21e/S70-e006-i6-stageb-replay-determinism-REPRO-r1 \
  --e008-root outputs/p21e/S74-e008-i8-stagec-sweep3-REPRO-r1 \
  --out-root outputs/p21e/S78-e009-i9-candidate-regime-report-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py \
  --e009-root outputs/p21e/S78-e009-i9-candidate-regime-report-REPRO-r1 \
  --out-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-REPRO-r1 \
  --cuda-devices 0,1,2,3 --max-workers 4

./venv/bin/python experiments/scripts/p21e_i10_interface_sheet_builder.py \
  --source-root <S84_SOURCE_ROOT> \
  --out-root outputs/p21e/S86-e012-i10-interface-sheet-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i11_phasea_definition_builder.py \
  --source-root <S84_SOURCE_ROOT> \
  --out-root outputs/p21e/S90-e014-i11-phasea-schema-lock-REPRO-r1

./venv/bin/python experiments/scripts/p21e_i11_phaseb_anchor_runner.py \
  --out-root outputs/p21e/S91-e014-i11-phaseb-anchor-packets-REPRO-r1 \
  --cuda-devices 0,1,2,3 --max-workers 4

./venv/bin/python experiments/scripts/p21e_i11_e015_interpretation_builder.py \
  --source-root outputs/p21e/S91-e014-i11-phaseb-anchor-packets-REPRO-r1 \
  --out-root outputs/p21e/S92-e015-i11-interpretation-audit-REPRO-r1
```

Current gap:
- `E-001/E-002/E-003` bootstrap generation is still not reduced to a single canonical runner in the same style as later stages.
- the current replayable builders still default to historical authoritative roots if source-root flags are not passed, so always pass source-root arguments explicitly during reconstruction.
- the `S84` source packet for the interface-sheet / Phase-A builders must also be reconstructed or regenerated before those later report-only stages are replayed.

Equivalence rule:
- exact per-row numbers may drift,
- the important reconstruction targets are stage semantics:
- locked envelope and window anchors remain fixed,
- explore-only wording remains explicit,
- promoted subsets come from declared rules rather than ad hoc ranking,
- determinism and replay checks pass where the paper trace requires them,
- later reports preserve the same stable-vs-high-interface regime distinctions and unresolved boundaries.

---

## Paper 22 (v22 Witness-to-Split Pipeline)

Reconstruction status: `staged wrapper implemented; decisive replay path scriptable for fresh-root replay (f->j default path); legacy reused-root audit exists but is non-canonical`

Proof target:
- reproduce the decisive `I-Exec` long-horizon split-execution packet (`700` steps, pinned `21E` envelope),
- reproduce the decisive `J-Exec` long-horizon feedback-coupled closure packet (`700` steps),
- reproduce the post-closure identity-impact companion analysis from regenerated roots.

Important status distinction:
- a staged wrapper now exists:
  - `experiments/scripts/run_p22_reconstruction_from_scratch.sh`
- default wrapper flow starts at `f` because stage `e` depends on prior `Phase-C/I18` roots unless those are provided explicitly.

Canonical wrapper entrypoint:

```bash
./experiments/scripts/run_p22_reconstruction_from_scratch.sh \
  --cuda-devices 0,1,2,3 \
  --from-stage f --to-stage j \
  --out-root "outputs/p22/reconstruction-$(date -u +%Y%m%d-%H%M%S)"
```

If replaying stage `e` as well:

```bash
./experiments/scripts/run_p22_reconstruction_from_scratch.sh \
  --cuda-devices 0,1,2,3 \
  --from-stage e --to-stage j \
  --phasec-root <PHASEC_ROOT> \
  --i18-root <I18_ROOT> \
  --out-root "outputs/p22/reconstruction-$(date -u +%Y%m%d-%H%M%S)"
```

Recommended decisive replay packet (`I7 + J7 + identity addendum`):

```bash
RUN_ID="$(date -u +%Y%m%d-%H%M%S)"
P22_ROOT="outputs/p22/recon-${RUN_ID}"

./venv/bin/python experiments/scripts/p22_i7_authoritative_execution_long_horizon.py \
  --gpu-ids 0,1,2,3 \
  --out-root "${P22_ROOT}/i7"

./venv/bin/python experiments/scripts/p22_j7_conservation_observer_closure_runner.py \
  --cuda-devices 0,1,2,3 \
  --headless-steps 700 \
  --out-root "${P22_ROOT}/j7"

./venv/bin/python experiments/scripts/p22_j_identity_impact_analysis.py \
  --j7-summary "${P22_ROOT}/j7/reports/p22_j7_conservation_observer_closure_summary_v1.json" \
  --out-root "${P22_ROOT}/j7-identity"
```

Optional addenda:

1) Post-split readback probe (per cell):

```bash
./venv/bin/python experiments/scripts/p22_j_readback_postsplit_effect_runner.py \
  --cell cell1 --envelope s141 \
  --headless-steps 700 --cadence 10 \
  --cuda-devices 0,1,2,3 \
  --out-root "${P22_ROOT}/j-readback-cell1"

./venv/bin/python experiments/scripts/p22_j_readback_postsplit_effect_runner.py \
  --cell cell4 --envelope s141 \
  --headless-steps 700 --cadence 10 \
  --cuda-devices 0,1,2,3 \
  --out-root "${P22_ROOT}/j-readback-cell4"
```

2) Long-horizon extension (`1000` steps) + identity impact:

```bash
./venv/bin/python experiments/scripts/p22_j7_conservation_observer_closure_runner.py \
  --cuda-devices 0,1,2,3 \
  --headless-steps 1000 \
  --out-root "${P22_ROOT}/j7-1000"

./venv/bin/python experiments/scripts/p22_j_identity_impact_analysis.py \
  --j7-summary "${P22_ROOT}/j7-1000/reports/p22_j7_conservation_observer_closure_summary_v1.json" \
  --out-root "${P22_ROOT}/j7-1000-identity"
```

Stage-wise appendix replay entrypoints (no historical-root defaults if `--out-root` is set):
- `F-A`: `p22_f0_semantic_layering_lock.py`, `p22_f0_appendix_c_action_policy_lock.py`, `p22_w1_strict_gate_validation.py`, `p22_appendix_f_preview_runner.py`, `p22_appendix_f_w3_invariance_runner.py`.
- `G-A`: `p22_g0_semantic_boundary_lock.py`, `p22_g0_appendix_c_action_policy_lock.py`, `p22_g1_runtime_wiring_validation.py`, `p22_g2_strict_seedable_gate_validation.py`, `p22_g3_observer_dual_track_validation.py`, `p22_g4_mechanical_boundedness_validation.py`, `p22_g5_appendix_ga_closure_runner.py`.
- `H-A`: `p22_h0_split_era_instrumentation_boundary_lock.py`, `p22_h1_instrumentation_policy_lock.py`, `p22_h2_runtime_wiring_validation.py`, `p22_h3_strict_dual_track_validation.py`, `p22_h4_semantic_reinterpretation_runner.py`, `p22_h4_semantic_reinterpretation_closure.py`, `p22_h4_determinism_boundedness_runner.py`, `p22_h5_appendix_ha_closure_runner.py`.
- `I-A`: `p22_i0_true_split_boundary_lock.py` through `p22_i7_authoritative_execution_long_horizon.py`.
- `J-E`: `p22_j0_split_feedback_geometry_boundary_lock.py` through `p22_j7_conservation_observer_closure_runner.py`, plus `p22_j_identity_impact_analysis.py`.

Legacy audit packet (2026-03-25, non-canonical for new-machine reconstruction):
- legacy root (audit reference only; do not depend on this root):
  - `outputs/p22/reconstruction-20260324-132956-auth-gpu`
- reconstructed stage state summary:
  - `outputs/p22/reconstruction-20260324-132956-auth-gpu/reconstruction_summary.json`
- decisive repaired/replayed summaries (all `checks.all_pass=true`):
  - `g/g2-runtime-wiring/reports/p22_g1_runtime_wiring_validation_summary_v1.json`
  - `g/g3-strict-seedable-gate/reports/p22_g2_strict_seedable_gate_validation_summary_v1.json`
  - `g/g4-observer-dual-track/reports/p22_g3_observer_dual_track_validation_summary_v1.json`
  - `i/i2-runtime-wiring/reports/p22_i2_runtime_wiring_validation_summary_v1.json`
  - `j/j5-bounded-feedback/reports/p22_j5_bounded_feedback_execution_runner_summary_v1.json`
  - `j/j6-post-feedback/reports/p22_j6_post_feedback_divergence_validation_summary_v1.json`
  - `j/j7-conservation-observer/reports/p22_j7_conservation_observer_closure_summary_v1.json`
  - `j/j8-identity-impact/reports/p22_j_identity_impact_summary_v1.json`

Current gap:
- stage `e` remains dependency-sensitive (`Phase-C/I18` source roots must be provided or regenerated) and therefore is not part of the default from-scratch `f->j` path.

Equivalence rule:
- exact per-step values may drift,
- the decisive reconstruction targets are:
  - bounded true split execution in `I7`,
  - bounded feedback-coupled post-split divergence in `J7`,
  - deterministic matched rerun behavior,
  - dark prohibited/probe lanes in authoritative accounting,
  - additive/non-overriding lower-layer truth semantics.

---

## Paper 23 (Basin-Split Validation Main Reconstruction)

Reconstruction status: `canonical wrapper implemented for main P23 stacks (prelock + adapt3 + adapt50 + cross-checkpoint comparison), sourced from reproduced P22 roots`

Proof target:
- rebuild the main P23 observer stack from P22-produced 1000-step roots:
  - `P0 -> P1 -> P1b -> P1c -> P1d`,
  - `P2 -> P3 -> P4 -> P5 -> P6`,
  - `P1e-v3 -> P1viz-a/b -> P1f-a -> P1f-b`,
  - cross-envelope checkpoint comparison (`adapt3` vs `adapt50`).

Canonical wrapper:
- `experiments/scripts/run_p23_reconstruction_from_scratch.sh`

Prerequisite source roots (from P22 replay):

```bash
RUN_ID="$(date -u +%Y%m%d-%H%M%S)"
P22_SRC_ROOT="outputs/p22/p23-source-${RUN_ID}"

./venv/bin/python experiments/scripts/p22_j7_conservation_observer_closure_runner.py \
  --cuda-devices 0,1,2,3 \
  --headless-steps 1000 \
  --domain-adapt-interval 3 \
  --readback-field-dump --readback-field-interval 1 --no-video \
  --out-root "${P22_SRC_ROOT}/adapt3-1000"

./venv/bin/python experiments/scripts/p22_j7_conservation_observer_closure_runner.py \
  --cuda-devices 0,1,2,3 \
  --headless-steps 1000 \
  --domain-adapt-interval 50 \
  --readback-field-dump --readback-field-interval 1 --no-video \
  --out-root "${P22_SRC_ROOT}/adapt50-1000"
```

Canonical P23 reconstruction entrypoint:

```bash
./experiments/scripts/run_p23_reconstruction_from_scratch.sh \
  --adapt3-p22-root "${P22_SRC_ROOT}/adapt3-1000" \
  --adapt50-p22-root "${P22_SRC_ROOT}/adapt50-1000" \
  --out-root "outputs/p23/reconstruction-$(date -u +%Y%m%d-%H%M%S)"
```

Paper-facing evidence tiers (recommended):

1. `core` (Tier 1; load-bearing P23 spine)
```bash
./experiments/scripts/run_p23_reconstruction_from_scratch.sh \
  --evidence-tier core \
  --adapt3-p22-root "${P22_SRC_ROOT}/adapt3-1000" \
  --adapt50-p22-root "${P22_SRC_ROOT}/adapt50-1000" \
  --out-root "outputs/p23/reconstruction-core-$(date -u +%Y%m%d-%H%M%S)"
```
2. `closure` (Tier 2; honest interpretation closure)
```bash
./experiments/scripts/run_p23_reconstruction_from_scratch.sh \
  --evidence-tier closure \
  --adapt3-p22-root "${P22_SRC_ROOT}/adapt3-1000" \
  --adapt50-p22-root "${P22_SRC_ROOT}/adapt50-1000" \
  --out-root "outputs/p23/reconstruction-closure-$(date -u +%Y%m%d-%H%M%S)"
```
3. `extended` (Tier 3; P24-ready stack; default)
```bash
./experiments/scripts/run_p23_reconstruction_from_scratch.sh \
  --evidence-tier extended \
  --adapt3-p22-root "${P22_SRC_ROOT}/adapt3-1000" \
  --adapt50-p22-root "${P22_SRC_ROOT}/adapt50-1000" \
  --out-root "outputs/p23/reconstruction-extended-$(date -u +%Y%m%d-%H%M%S)"
```

Fully integrated from-scratch entrypoint (includes P22 source runs first):

```bash
./experiments/scripts/run_p23_reconstruction_from_scratch.sh \
  --from-stage p22-sources --to-stage cross \
  --evidence-tier extended \
  --p22-cuda-devices 0,1,2,3 \
  --p22-headless-steps 1000 \
  --out-root "outputs/p23/reconstruction-$(date -u +%Y%m%d-%H%M%S)"
```

Optional (include `P7/P8` sidecars when identity summaries are available):

```bash
./experiments/scripts/run_p23_reconstruction_from_scratch.sh \
  --adapt3-p22-root "${P22_SRC_ROOT}/adapt3-1000" \
  --adapt50-p22-root "${P22_SRC_ROOT}/adapt50-1000" \
  --adapt3-identity-summary-path "<ADAPT3_IDENTITY_SUMMARY_JSON>" \
  --adapt50-identity-summary-path "<ADAPT50_IDENTITY_SUMMARY_JSON>" \
  --out-root "outputs/p23/reconstruction-$(date -u +%Y%m%d-%H%M%S)"
```

Wrapper stage order:
- `prelock`
- `adapt3`
- `adapt50`
- `cross`

Wrapper artifacts:
- `reconstruction_state.jsonl`
- `reconstruction_summary.json`
- per-stage immutable roots under:
  - `<out-root>/prelock`
  - `<out-root>/adapt3`
  - `<out-root>/adapt50`
  - `<out-root>/cross`

Tier semantics:
- `core`: reconstructs `P0..P5` only (minimum paper-defining P23 evidence spine).
- `closure`: reconstructs `core + P6` and optionally `P7/P8` when identity summary paths are supplied.
- `extended`: reconstructs `closure + P1e-v3 + P1viz + P1f + cross-envelope checkpoint comparison`.

Recorded full-stack replay root (2026-03-30):
- `outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2`
- stage summary:
  - `outputs/p23/S995-smoke-p23-reconstruction-full-main-2026-03-30-r2/reconstruction_summary.json`
- key stage summaries:
  - `adapt3/p1d-taxonomy-readout/reports/p23_taxonomy_readout_summary_v1.json`
  - `adapt3/p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_summary_v1.json`
  - `adapt3/p1viz-ab-checkpoint-and-plate/reports/p23_p1viz_b_checkpoint_panel_summary_v1.json`
  - `adapt3/p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json`
  - `adapt50/p1d-taxonomy-readout/reports/p23_taxonomy_readout_summary_v1.json`
  - `adapt50/p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_summary_v1.json`
  - `adapt50/p1viz-ab-checkpoint-and-plate/reports/p23_p1viz_b_checkpoint_panel_summary_v1.json`
  - `adapt50/p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json`
  - `cross/p1-full-checkpoint-comparison/reports/p23_p1_full_checkpoint_comparison_summary_v1.json`

Current gap:
- `P7/P8` replay is intentionally optional in the wrapper because identity sidecar roots are not always regenerated in the same replay packet as `S202/S213`-style J7 field-dump roots.

Equivalence rule:
- exact row-by-row numeric values may drift,
- the required reconstruction invariants are:
  - all stage summaries remain green (`checks.all_pass=true`),
  - deterministic ordering/hash contracts remain stable within each stage,
  - direct-surface provenance remains available when field-dump source roots are provided,
  - non-certifying / explore-only semantics remain explicit.

---

## Paper 24 (Coherence Loops Governed Discovery Family)

Reconstruction status: `partial from zero (governed-core reconstructible; full 24F/24G replay still needs normalization for portable roots)`

Proof target:
- reconstruct a fresh, authoritative governed-campaign packet (`24A/24B/24D` surfaces) from regenerated `P22/P23` roots, with startup preflight parity and fail-closed stage governance;
- establish a fresh `P24F` replay path that does not depend on historical `outputs/*` paths;
- preserve `P24` explore-only semantics while producing the empirical packet needed for `P25*` reinterpretation layers.

### 24.1 Build fresh startup packets (no historical roots)

`run_p24_governed_campaign.py` requires a startup packet whose upstream paths/hashes match your newly generated `P22/P23` roots. Build fresh packet JSON files; do not reuse historical packet paths.

Example skeleton (adapt50):

```bash
RUN_ID="$(date -u +%Y%m%d-%H%M%S)"
P24_BOOT="outputs/p24/reconstruction-${RUN_ID}-bootstrap"
mkdir -p "${P24_BOOT}"

# Use roots produced in Paper-22/23 reconstruction sections above.
P22_A50_ROOT="<NEW_P22_ADAPT50_ROOT>"
P23_ROOT="<NEW_P23_RECON_ROOT>"

A50_SUM_0="${P22_A50_ROOT}/reports/p22_j7_conservation_observer_closure_summary_v1.json"
A50_SUM_1="${P23_ROOT}/adapt50/p1d-taxonomy-readout/reports/p23_taxonomy_readout_summary_v1.json"
A50_SUM_2="${P23_ROOT}/adapt50/p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_summary_v1.json"
A50_SUM_3="${P23_ROOT}/adapt50/p1f-a-reinforcement-observer/reports/p23_p1f_reinforcement_observer_summary_v1.json"
A50_SUM_4="${P23_ROOT}/adapt50/p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json"
PBH="$(sha256sum experiments/policies/p24/p24_policy_bundle_v1.json | awk '{print $1}')"

jq -n \
  --arg r0 "${P22_A50_ROOT}" \
  --arg r1 "${P23_ROOT}/adapt50/p1d-taxonomy-readout" \
  --arg r2 "${P23_ROOT}/adapt50/p1e-v3-primitive-composition-observer" \
  --arg r3 "${P23_ROOT}/adapt50/p1f-a-reinforcement-observer" \
  --arg r4 "${P23_ROOT}/adapt50/p1f-b-reinforcement-regime" \
  --arg p0 "${A50_SUM_0}" \
  --arg p1 "${A50_SUM_1}" \
  --arg p2 "${A50_SUM_2}" \
  --arg p3 "${A50_SUM_3}" \
  --arg p4 "${A50_SUM_4}" \
  --arg h0 "sha256:$(sha256sum "${A50_SUM_0}" | awk '{print $1}')" \
  --arg h1 "sha256:$(sha256sum "${A50_SUM_1}" | awk '{print $1}')" \
  --arg h2 "sha256:$(sha256sum "${A50_SUM_2}" | awk '{print $1}')" \
  --arg h3 "sha256:$(sha256sum "${A50_SUM_3}" | awk '{print $1}')" \
  --arg h4 "sha256:$(sha256sum "${A50_SUM_4}" | awk '{print $1}')" \
  --arg pbh "${PBH}" \
  '{
    inherited_root_ids: [$r0,$r1,$r2,$r3,$r4],
    upstream_summary_paths: [$p0,$p1,$p2,$p3,$p4],
    upstream_summary_hashes: [$h0,$h1,$h2,$h3,$h4],
    selected_cells: ["cell1","cell4"],
    selected_envelopes: ["adapt50"],
    selected_tier: "extended",
    selected_prior_band: "p24_axis1_prior_band_a",
    selected_prior_registry_policy_id: "p24_axis1_prior_registry_v1",
    selected_prior_source_ids: ["p14","p18","p19"],
    selected_comparator_package: "experiments/configs/p24_comparator_package_minimum_v1.json",
    selected_comparator_package_id: "p24_cmp_pkg_example_v1",
    selected_window_profile: "p24_window_checkpoint_contract_v1",
    selected_checkpoint_profile: "p24_window_checkpoint_contract_v1",
    selected_canonicalization_profile_id: "p24_stage_canonicalization_v1",
    selected_search_budget_profile_id: "p24_search_budget_profile_v1",
    expansion_context: {
      axis_radius_by_family: {axis_I:0,axis_II:0,axis_III:0},
      free_axis_count: 0,
      stop_trigger_reason_codes: [],
      rollback_target_band_id: "",
      frozen_band_id: ""
    },
    campaign_horizon_steps: 1000,
    allow_probe_split_diagnostics: false,
    policy_bundle_hash: $pbh
  }' > "${P24_BOOT}/startup_packet_adapt50_v1.json"
```

Repeat analogously for adapt3 using fresh `adapt3` roots/summaries.

Startup parity check (must pass before campaign execution):

```bash
./venv/bin/python experiments/scripts/p24_startup_replay_helper.py \
  --startup-packet-path "${P24_BOOT}/startup_packet_adapt50_v1.json" \
  --out-report-path "${P24_BOOT}/reports/p24_startup_parity_adapt50_v1.json"
```

### 24.2 Reconstruct governed campaign core (`24A/24B/24D`)

Select row ids from fresh `P23` taxonomy rows:

```bash
P23_A50_ROWS="${P23_ROOT}/adapt50/p1d-taxonomy-readout/reports/p23_taxonomy_readout_rows_v1.jsonl"
jq -r '.row_id' "${P23_A50_ROWS}" | head -n 20
```

Run authoritative campaign mode on fresh roots (example `adapt50`, depth `F`):

```bash
ROW_ID_A50="<ROW_ID_FROM_NEW_P23>"

./venv/bin/python experiments/scripts/run_p24_governed_campaign.py \
  --campaign-id "p24-recon-${RUN_ID}-adapt50" \
  --out-root "outputs/p24/reconstruction-${RUN_ID}-adapt50" \
  --mode campaign \
  --target-stage-depth F \
  --startup-packet-path "${P24_BOOT}/startup_packet_adapt50_v1.json" \
  --row-id "${ROW_ID_A50}" \
  --taxonomy-rows-path "${P23_ROOT}/adapt50/p1d-taxonomy-readout/reports/p23_taxonomy_readout_rows_v1.jsonl" \
  --primitive-rows-path "${P23_ROOT}/adapt50/p1e-v3-primitive-composition-observer/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl" \
  --reinforcement-rows-path "${P23_ROOT}/adapt50/p1f-a-reinforcement-observer/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl" \
  --reinforcement-regime-summary-path "${P23_ROOT}/adapt50/p1f-b-reinforcement-regime/reports/p23_p1f_reinforcement_regime_summary_v1.json" \
  --activation-evidence-rows-path "${P22_A50_ROOT}/reports/p22_j7_conservation_observer_closure_rows_v1.json" \
  --persistence-summary-path "${P23_ROOT}/adapt50/p4-persistence-remerge/reports/p23_persistence_remerge_summary_v1.json" \
  --daughter-localization-summary-path "${P23_ROOT}/adapt50/p3-daughter-localization/reports/p23_daughter_localization_summary_v1.json"
```

Run the same for adapt3 with the adapt3 startup packet and adapt3 roots.

Recommended post-run checks:
- `experiments/scripts/p24_verdict_rederivation_check.py`
- `experiments/scripts/p24_log_lint.py`
- `experiments/scripts/p24_last_mile_audit.py`

### 24.3 P24F/P24G reconstruction status for P25-ready base

Portable today (from-zero capable with fresh roots):
- `24F-A2` prepare sweep dispatch: `experiments/scripts/p24f_a2_run_prepare_sweep.sh`
- `24F-C` prepare/execute dispatch: `experiments/scripts/p24f_c_run_prepare_sweep.sh`, `experiments/scripts/p24f_c_run_execute_sweep.sh`
- `24G` dataset/model tooling with explicit input args:
  - `p24f_predictive_build_feature_dataset.py`
  - `p24f_predictive_train_execute_behavior_predictor.py`
  - `p24f_predictive_train_organism_lead_scorer.py`

Current normalization gap (still historical-root-biased by default):
- `24F-B1` integrated synthesis builders:
  - `p24f_b1_build_integrated_gate_read.py`
  - `p24f_b1_build_18_18_internal_dynamics_synthesis.py`
- `24F-D` reuse-atlas builders:
  - `p24f_d_build_d0_tuple_ledger.py`
  - `p24f_d_build_readback_influence_atlas.py`
- no single canonical wrapper yet for full `24F A2->B1->C->D` replay from fresh machine roots.

Equivalence rule:
- success is semantic reconstruction of governed outputs and bounded system-properties conclusions from fresh roots, not byte-identical reproduction of historical `S24f-*` runs;
- no reconstruction step should depend on preexisting historical `outputs/*` content.

---

## Trace Completeness Summary

- `P12-P15`: genuinely from-zero reproducible from current repo state.
- `P16-P18`: partially reconstructable, but some paper-grade packets are still not collapsed into single canonical reruns.
- `P19`: reconstructable for the main causal-control result, but still not fully normalized into a single paper-grade replay packet.
- `P20`: stage scripts exist, but the evidence path is a dependency graph, not a linear script sequence.
- `P21`: reconstruction wrapper exists (`run_p21e_reconstruction_from_scratch.sh`); full-chain authoritative replay remains partially validated (bootstrap stages green, downstream full-chain still pending).
- `P22`: staged reconstruction wrapper exists; default `f->j` replay is runnable from fresh roots, with explicit stage-`e` dependency caveat. A reused-root replay exists as a legacy audit reference only.
- `P23`: staged reconstruction wrapper now exists for the main dual-envelope stack (`prelock/adapt3/adapt50/cross`) and can consume regenerated P22 roots directly.
- `P24`: governed campaign core is reconstructible from fresh `P22/P23` roots, but full `24F/24G` replay still needs normalization for historical-root-free B1/D synthesis paths.

## Gap Register

- `P16`: prior-imploder closure packet still needs a canonical runner.
- `P18`: full `E1-E8` replay still needs one-click codification.
- `P19`: `S40` lever sweep and `S41` long-horizon confirmation need canonical reconstruction wrappers if the paper is to be replayed as one packet rather than as a mixed trace.
- `P20`: still needs either `run_p20_reconstruction_from_scratch.sh` or an equivalent dependency-aware orchestrator.
- `P21`: wrapper exists; remaining gap is authoritative full-chain validation beyond the currently validated bootstrap subset.
- `P22`: wrapper exists; remaining caveat is explicit stage-`e` dependency handling (`--phasec-root` / `--i18-root`) when replaying `e->j`.
- `P23`: wrapper exists for main stacks; optional `P7/P8` replay still depends on supplying regenerated identity sidecar summary roots.
- `P24`: no canonical from-scratch wrapper yet for full `24F A2->B1->C->D` + `24G` replay with fresh roots; several B1/D synthesis builders still default to historical root paths.

Recommended next hardening step:
- add/close the remaining `P20` dependency-aware wrapper path (`run_p20_reconstruction_from_scratch.sh`).
- keep `P22` stage-`e` dependency wiring explicit in operator docs (`--phasec-root` / `--i18-root`) and treat any previously recorded reused-root `f->j` packet as audit reference only, not as canonical reconstruction input.
- add a `P24` reconstruction wrapper and path-parameterized B1/D synthesis builders so `P25*`-supporting P24 artifacts can be regenerated on new machines without historical-root dependence.
