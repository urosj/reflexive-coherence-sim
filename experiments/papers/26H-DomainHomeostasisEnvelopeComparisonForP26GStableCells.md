# Paper 26H - Domain/Homeostasis Envelope Comparison for P26G Stable Cells

Date: 2026-05-10

Companion to:

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`
- `experiments/papers/26G-ClaimUpgradeSeedFamiliesForPDE-RC.md`
- `experiments/papers/26G-FunctionalGeometryTutorialFromAbstractCellsToStablePDECells.md`
- `experiments/configs/p26g_promoted_stable_cell_alias_manifest_v1.json`

## 1. Role

Paper 26H asks what happens when the P26G stable cell geometries are run under different domain and homeostasis envelopes.

P26G established stable fixed-domain PDE-native cell equivalents:

```text
cell-1-stable             == 30-AC
cell-2-stable             == B6
cell-3-stable             == B8
cell-4-stable             == B10
cell-3-stable-withtransit == B17
cell-4-stable-withtransit == B21
```

Those results were obtained under a fixed P26G/P25 envelope. 26H does not redesign these seeds. It varies the runtime/domain envelope around them.

Core question:

```text
Are P26G stable cells stable only under the fixed-domain P26G envelope,
or do they preserve structure under adaptive-domain and homeostasis envelopes?
```

Secondary question:

```text
If the stable cells preserve structure, how do normal-form, spark-proxy, and transit
surfaces shift under those envelopes without becoming instability or claim signals?
```

The distinction matters. A formal spark/dt-drop-like response is treated here as an
instability diagnostic, not as a desired property of a stable cell. For P26G stable
aliases, the stronger result is that the cells absorb or dissipate the 21E-style
adaptive/homeostatic pressure while remaining structurally stable.

## 2. Non-Goals

26H does not:

- change P26G source geometry,
- tune the stable aliases,
- change Appendix-C detectors,
- change Paper-25 claim gates,
- introduce new solver semantics,
- claim formal spark, collapse, commitment, semantic transfer, or graph-equivalent routing.

The result remains an envelope-comparison result.

If adaptive/homeostasis envelopes produce stronger phenomena, the correct language is:

```text
envelope-sensitive candidate phenomenology
```

not:

```text
P26G geometry proves spark/collapse/transport.
```

## 3. Baseline and Comparison Envelopes

### E0 - P26G Fixed Baseline

Purpose:

Establish exact replay parity with the P26G stable-cell closure envelope.

Envelope:

```text
simulation-v22-cuda.py
closure-mode=soft
nonlocal-mode=on
domain-mode=fixed
homeostat-mode=off
v_guard_claim_gate_enabled=true
Appendix-C event/action/split gates enabled
normal-form witness enabled
```

Expected role:

- retained-control stability reference,
- transit-signal reference for B17/B21,
- no dt-drop expectation by default.

### E1 - 21E dt-drop Adaptive/Homeostat Envelope

Purpose:

Transfer the known Paper-21E dt-drop-generating envelope onto the P26G stable cells.

Envelope lock from 21E:

```text
homeostat-mode=domain
homeostat-target=A_active
homeostat-setpoint=VALUE
homeostat-gain=0.0005
homeostat-cap=0.02
homeostat-ema-gamma=0.02
homeostat-source-balance=global
homeostat-source-shape=mask_high
closure-mode=soft
domain-mode=adaptive
domain-adapt-strength=0.30
domain-adapt-interval=3
nonlocal-mode=on
```

Notes:

- `domain-adapt-interval=3` is the cadence lock associated with known dt-drop behavior.
- 21E names the authoritative dt source as `post_core_pre_closure.dt`, not coarse telemetry fallback.
- 21D execution records pin `domain-adapt-strength=0.30` for the corresponding 21E runs.

Expected role:

- test whether the known 21E instability envelope destabilizes the promoted stable cells,
- test whether transit variants become more transport-aligned or more leaky,
- remain explore-only and non-promoting.

### E2 - Adaptive Domain Without Homeostasis

Purpose:

Isolate the adaptive-domain cadence from the homeostat source term.

Envelope:

```text
closure-mode=soft
nonlocal-mode=on
domain-mode=adaptive
domain-adapt-strength=0.30
domain-adapt-interval=3
homeostat-mode=off
```

Interpretation:

If E2 changes behavior relative to E0, the domain adaptation itself is sufficient to perturb stability/transit. If E1 changes behavior but E2 does not, homeostasis is the likely active modifier.

### E3 - Homeostasis Without Adaptive Domain

Purpose:

Isolate the homeostat source term from adaptive-domain cadence.

Envelope:

```text
closure-mode=soft
nonlocal-mode=on
domain-mode=fixed
homeostat-mode=domain
homeostat-target=A_active
homeostat-setpoint=VALUE
homeostat-gain=0.0005
homeostat-cap=0.02
homeostat-ema-gamma=0.02
homeostat-source-balance=global
homeostat-source-shape=mask_high
```

Interpretation:

If E3 changes behavior relative to E0 while E2 does not, the homeostat term rather than domain cadence is the likely active modifier.

### E4 - Adaptive/Homeostat With Slow Cadence

Purpose:

Test the user's observed contrast that `domain-adapt-interval=50` does not produce the same dt-drop behavior as the 21E `interval=3` envelope.

Envelope:

```text
same as E1 except:
domain-adapt-interval=50
```

Interpretation:

E4 is the cadence counterexample lane. It should prevent accidental attribution of dt-drop behavior to "adaptive domain" in general when the observed behavior depends on fast cadence.

## 4. First Comparison Matrix

Use the promoted aliases, not the long P26G source filenames:

```text
cell-1-stable.json
cell-2-stable.json
cell-3-stable.json
cell-4-stable.json
cell-3-stable-withtransit.json
cell-4-stable-withtransit.json
```

Stage A minimal matrix:

```text
6 seeds x 5 envelopes x 1 runtime seed = 30 runs
```

Recommended runtime seed:

```text
2701
```

Rationale:

Stage A is an envelope-discovery pass. It should identify which cells/envelopes are worth promoting to three-seed comparison before spending the full 90-run matrix.

Stage-A result recorded after execution:

```text
30 / 30 rows passed.
All six promoted P26G stable aliases remained runtime-stable across all five envelopes.
No dt-drop candidate was observed.
Appendix-C event/action/split eligibility remained zero across all envelopes.
```

Interpretation:

This is a positive stable-cell result. The 21E-style fast adaptive-domain/homeostat
envelope, including `domain-adapt-interval=3`, did not force the P26G stable aliases
into the instability regime. The absence of dt-drop/spark is therefore expected for
successful stable cells. What changes across envelopes are normal-form/spark-proxy
diagnostic surfaces, not claim-promoting event surfaces.

Stage B promoted matrix:

```text
promoted cell/envelope pairs x seeds 2701,2702,2703
```

Promotion criteria from Stage A:

- no catastrophic runtime failure,
- emitted hook stream includes `post_core_pre_closure.dt`,
- retained-control aliases do not immediately leak under Appendix-C gates unless the purpose is explicitly to study envelope-induced leakage,
- dt-drop candidate window or transport-signal shift is measurable,
- result is interpretable under a declared envelope contrast.

## 5. Metrics

26H should collect four surfaces.

### Stability Surface

- Appendix-C event/action/split fractions,
- first leakage step if leakage appears,
- tail-window component support preservation,
- comparison against E0 fixed baseline.

### dt-Drop Surface

- authoritative `post_core_pre_closure.dt`,
- first dip step,
- dip magnitude,
- candidate dip window,
- matched control and shift windows,
- local window stability.

21E window priors:

- original `cell1`: dip `[500,600]`, control `[300,400]`, shift `[600,700]`,
- original `cell4`: dip `[400,500]`, control `[250,350]`, shift `[500,600]`.

For P26G stable aliases these windows are priors only. 26H must discover or verify alias-local windows before promotion.

### Spark-Proxy / Normal-Form Surface

- normal-form witness summary,
- spark-proxy occupancy/score/interface fields when available,
- whether spark-sensitive surfaces move with E1/E2/E3/E4,
- explicit non-promotion boundary.

### Transit Surface

For `cell-3-stable`, `cell-4-stable`, `cell-3-stable-withtransit`, and `cell-4-stable-withtransit`:

- localized channel flux alignment,
- signed tail flux,
- directional consistency,
- hub/branch sign consistency for cell-4-like seeds,
- comparison against P26G Step 33-E/F/G audits.

## 6. Expected Outcomes

Possible outcomes:

```text
fixed_only_stability
adaptive_domain_preserves_stability
adaptive_domain_fast_cadence_preserves_stability
adaptive_domain_induces_leakage
homeostasis_preserves_stability
homeostasis_induces_leakage
fast_cadence_no_instability_preserved
fast_cadence_dt_drop_instability_candidate
slow_cadence_no_dt_drop_counterexample
transit_signal_strengthened_non_promoting
transit_signal_reversed_or_mixed
```

Best useful result:

```text
P26G stable cells remain structurally stable under adaptive/homeostasis envelopes,
including the 21E-style fast adaptive-domain envelope, without entering dt-drop/spark
instability or Appendix-C event/action/split activation.
```

Useful negative result:

```text
P26G stable cells are fixed-envelope stable only.
Adaptive/homeostasis envelopes perturb them into leakage or erase transit signatures.
```

Both outcomes are valuable. The first opens a stronger PDE-RC envelope program. The second bounds the P26G stable cells as fixed-domain building blocks.

## 6A. Executed Stage-A and Stage-B Result

Stage A executed:

```text
6 promoted aliases x 5 envelopes x seed 2701 = 30 rows
```

Result:

```text
30 / 30 pass
0 dt-drop candidates
0 Appendix-C event/action/split activation
```

Stage B promoted a bounded replicate panel:

```text
aliases: cell-1-stable, cell-3-stable-withtransit, cell-4-stable-withtransit
envelopes: E0, E1, E2, E4
seeds: 2701, 2702, 2703
total: 36 rows
```

Result:

```text
36 / 36 pass
0 dt-drop candidates
0 Appendix-C event/action/split activation
```

Interpretation:

P26H confirms that the promoted P26G stable-cell aliases are not merely fixed-domain
artifacts. The selected aliases preserve runtime stability across seeds under fixed
domain, fast adaptive-domain/homeostat pressure, fast adaptive-domain without
homeostasis, and the slow-cadence counterexample.

The missing dt-drop/spark result is positive in this context. A spark or dt-drop
would be an instability diagnostic, while these seeds were designed as stable
functional cell geometries. The 21E-style envelope applies pressure; the P26G cells
absorb or dissipate it without entering the instability regime.

The fast adaptive envelopes still matter. Across the Stage-B replicate panel:

- `E1` and `E2` strongly suppress the normal-form mu-positive fraction relative to
  `E0` and `E4`,
- `E1` and `E2` expand spark-proxy pixel support without becoming formal spark,
- `E4` behaves differently from interval-3 envelopes and preserves higher
  mu-positive normal-form fractions.

This is controlled envelope-sensitive deformation, not event activation.

## 7. Claim Boundary

26H must preserve this wording discipline:

- dt-drop is a runtime/envelope phenomenon, not a formal spark proof,
- spark-proxy response is not formal spark,
- transit-aligned flux is not semantic transfer,
- hub/branch directionality is not graph routing,
- homeostasis-induced behavior is not automatically source-authored by the landscape.

The P25/P26 default remains:

```text
non_promoting_envelope_sensitivity_evidence
```

## 8. Recommended Implementation Steps

1. Define `p26h_domain_homeostasis_envelope_comparison_plan_v1.json`.
2. Add a P26H runner that consumes promoted aliases and envelope IDs.
3. Run Stage A `30`-run matrix at `512x512`, `600` steps, seed `2701`.
4. Summarize stability, dt-drop, spark-proxy, and transit surfaces.
5. Promote only selected cell/envelope pairs to Stage B three-seed runs.
6. Update P26 policy bundle with P26H plan and outcomes.

No P26H run should be used as claim promotion unless a later Paper-25-governed audit explicitly authorizes that upgrade.
