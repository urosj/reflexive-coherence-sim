# 24F - RC System Properties Exploration

Date: 2026-04-03

Companion context:
- `experiments/papers/24E-CoherenceLoops-DiscoveryPlan.md`
- `experiments/papers/24D-CoherenceLoops-ExperimentationLog.md`
- `experiments/papers/18-ParameterSweep-GapAndPlan.md`
- `experiments/papers/18D-ParameterSweep-ExperimentationLog.md`
- `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`

## 1. Purpose

Paper 24F studies system properties of the current RC implementation by asking how selected core parameters affect observable regime behavior across a fixed landscape panel.

Unlike 24E, which is a governed discovery-program layer (wave ordering, branch discipline, and progression gates), 24F is an explanatory system-properties layer. It does not create a new truth ladder and does not replace 24E governance or stage ownership.

Working identity:

> 24F studies how the current RC system behaves across representative landscapes under controlled core-parameter variation, so that later discovery programs can rely on learned system properties rather than only branch-local luck.

## 2. Relationship to 24E

24F starts from 24E evidence, but asks a different question.

24E remains authoritative for:
- discovery-program structure and progression,
- Wave-1/Wave-2 bottleneck localization,
- bounded negative findings on semantic-to-topology conversion under specific local lines.

24F focuses on:
- response mapping of core RC controls,
- cross-landscape effect consistency/inconsistency,
- inhibition/fragility/null-effect characterization.

24F is not "more 24E". It is explanatory mapping that can later inform 24E follow-up design.

### 2.1 Paper-25 Interpretation Boundary (Non-Authoritative Add-on)

Paper-24 remains the empirical authority for findings reported in this document.

If you need conceptual interpretation of why these findings are layered/selective/non-monotone,
use:
- `experiments/papers/25I-ConservedIdentity-24InterpretedThrough25.md`
- `experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md`

Authority-order lock:
1. observed results and verdicts come from `24D/24F` (`EC1`),
2. Paper-25-era language is a bounded interpretation layer (`EC2/EC3`),
3. interpretation does not rewrite or upgrade empirical certification.

## 3. Scope lock

24F is locked to:
1. bounded system-properties exploration;
2. fixed representative landscape panel;
3. controlled parameter-family variation in small batches;
4. cross-landscape comparison of parameter effects;
5. mechanistic interpretation of current RC behavior.

24F is not:
- a claim lane,
- organismhood/autonomy proof,
- a replacement for 24E wave logic,
- or open-ended search over all families and knobs simultaneously.

## 4. Working question

Across a fixed representative landscape panel, which core parameters systematically promote, suppress, destabilize, or reshape:

- growth,
- maturation,
- differentiated parenthood,
- split semantics,
- reinforcement,
- topology-transition-related behavior?

## 5. Representative landscape panel (fixed initial panel)

24F begins with a fixed panel derived from 24E outcomes.

### 5.1 Baseline control family

Recommended:
- `cell1` baseline control

Purpose:
- stable calibration anchor for familiar parent/growth behavior.

### 5.2 Canonical periodic family

Recommended:
- `s6-periodic-seam-ring`

Purpose:
- periodic topology-sensitive family without bridge enhancement.

### 5.3 Bridge-enhanced periodic family

Recommended:
- `cell-4-s6-periodic-seam-ring` (`iii1` lineage)

Purpose:
- strongest currently discovered semantic-split-capable line in 24E.

### 5.4 Negative conversion control

Recommended:
- one bounded negative lane from `17.11Z/17.11V` (for example `z2c`)

Purpose:
- preserve explicit contrast against non-converting behavior.

## 6. Parameter-family batch structure

Run in thematic batches; avoid mixed exploratory soup.

### 6.1 24F-A1 Envelope and split-semantics sensitivity

Vary:
- `domain_adapt_interval` / envelope timing family,
- one split-related control family.

Hold fixed per comparison:
- packet/policy identity,
- landscape identity,
- comparator posture.

### 6.2 24F-A2 Core coupling batch (`xi`, `zeta`)

Vary:
- `xi`,
- `zeta`.

Measure effects on:
- growth,
- differentiation,
- fragility,
- split semantics,
- topology-transition-related metrics.

### 6.3 24F-A3 Secondary bounded controls (optional)

Only after A1/A2 interpretation is stable:
- one or two additional core controls per batch with explicit hypothesis.

### 6.4 24F-B Homeostat-off comparator batch

Purpose:
- run the same fixed panel and A1-aligned baseline condition grid, but with homeostat disabled;
- quantify what prior effects depend on homeostat feedback vs persistence without it.

Rule:
- `B` is a strict comparator batch, not a new discovery lane.
- `B` keeps panel, packet lineage, and gates aligned for clean deltas.

### 6.5 24F-C Domain-scale policy batch

Purpose:
- isolate domain-scale policy effects separately from `xi/zeta` coupling effects;
- map how domain policy changes admissibility/split-semantic expression class by family.

Rule:
- `C` is domain-policy-specific and does not alter `xi/zeta` from the selected anchor baseline.

### 6.6 24F-D Read-back sensitivity batch (case-reuse)

Purpose:
- run a read-back-specific audit by reusing selected case tuples from `A/B/C` batches,
- isolate read-back sensitivity without reopening broad discovery search.

Rule:
- `D` reuses case tuples, it does not redefine the panel.
- default placement is after `A1/A2/(A3 optional)/B/C`; earlier placement requires explicit priority override.

Execution-order lock:
1. `A1`
2. `A2`
3. `A3` (optional)
4. `B`
5. `C`
6. `D`

## 7. Property outputs (predefined)

### 7.1 Growth/parenthood
- A-growth incidence,
- B-maturation status,
- highest ladder class,
- fragile-parent frequency,
- parent retention quality.

### 7.2 Differentiation
- C status,
- differentiated-parent quality,
- internal organization quality,
- later-wave plausibility note.

### 7.3 Split semantics
- semantic split executed count,
- split epoch presence,
- split-active fraction,
- feedback-active fraction.

### 7.4 Transition outputs
- topology transition detected flag,
- probe split executed count,
- downgrade reason classes (for example `D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION`).

### 7.5 Reinforcement/inhibition
- reinforcement/suppression patterns,
- retention vs collapse tendencies,
- relevant reinforcement-observer outputs.

### 7.6 Stability/fragility
- downgrade frequencies,
- fragility classes,
- control-window failures,
- output-pack completeness filters.

## 8. Governing comparison rule

24F compares parameter effects across landscapes, not only within one landscape.

Examples:
- does `xi` increase growth in all families or only seam-like families?
- does envelope timing improve split semantics in periodic families while hurting baseline parent retention?
- does `zeta` improve differentiation while increasing fragility?

## 9. Governance discipline

24F retains disciplined execution and traceability:
1. governed/reconstructable execution for reportable findings;
2. explicit source + lineage tracking;
3. no silent promotion from exploratory pattern to claim;
4. negative-result retention;
5. bounded comparisons;
6. no second truth layer.

## 10. Suggested section skeleton

1. positioning and purpose;
2. scope and non-scope;
3. inherited evidence from 24E;
4. fixed landscape panel;
5. parameter batches;
6. property output set;
7. comparison/interpretation rules;
8. execution protocol;
9. first batch plan;
10. acceptance standard.

## 11. Acceptance standard

24F does not require "success" in the 24E progression sense.

A useful batch is successful when it yields a clear effect map, including:
- promotion effects,
- suppression effects,
- fragility tradeoffs,
- null effects.

## 12. Immediate first-batch recommendation

1. Run `24F-A1` first (envelope + split-semantic sensitivity) on the fixed panel.
2. Run `24F-A2` second (`xi`/`zeta`) on the same panel with frozen read-back baseline.
3. Optionally run `24F-A3` bounded controls if needed for ambiguity reduction.
4. Keep `24F-B` as provisional follow-on guidance; activate only if post-`A2/A3` review keeps it informative.
5. Keep `24F-C` as provisional follow-on guidance; activate only after `B` and policy-surface review.
6. Keep `24F-D` as provisional follow-on guidance; activate only with tuple ledger from completed `A/B/C`.
7. Keep batch-local hypotheses explicit and narrow.

## 13. 18* -> 24F transfer policy (v22-cuda posture)

24F reuses 18* results as priors only. It does not upgrade all 18* machinery to v22-cuda.

### 13.1 Transfer boundary

1. `18*` is useful primarily for core RC geometry-shaping and coupling priors.
2. Split/topology semantics are not transferred from `18*` as authoritative behavior claims.
3. Split/topology interpretation must use current-era machinery and evidence lineage (24E/23/24B/24C-compatible surfaces).

Rationale:
- split-related semantics and later controls were introduced after 18 (19/20+ era and later pipeline lineage), so 18-era execution is not a reliable authority for modern split/topology behavior.

### 13.2 Transfer matrix

| Source | 24F transfer status | How used in 24F |
|---|---|---|
| `18` parameter map (Rank A/B lenses, coupling families) | `carry` | Use as hypothesis generator for batch design (`xi`, `zeta`, envelope timing, core couplings). |
| `18D` findings on `xi`/`zeta` bands and local-dominance behavior | `test-first` | Treat as prior bands to re-test under v22-cuda on fixed 24F panel; no direct claim carry-over. |
| `18D` time-matched comparison caution (`steps` vs physical horizon confound) | `carry` | Enforce time/horizon comparability in 24F experiment protocol. |
| `18D` low-resolution non-discriminativity caveat (for specific mechanisms) | `carry` | Avoid over-interpreting low-resolution runs for coupling-sensitive conclusions. |
| `18`/`18A` claim-path gates and generation-specific robustness policy | `out-of-scope` | Do not port as authoritative 24F gates; 24F remains explore/explanatory mapping. |
| 18-era split/topology interpretations | `out-of-scope` | Not authoritative for 24F; use current split/topology evidence stack only. |

### 13.3 Practical transfer rules

1. Every reused 18* prior must be tagged as `prior_only`.
2. Any 24F result derived from a reused 18* prior must be reproduced on current stack before interpretation as a stable effect.
3. 18* priors may shape parameter ranges; they may not pre-classify outcomes.

### 13.4 14* transfer note (read-back audit lineage)

`14*` contributes methodological and coupling-placement priors, but not a direct `xi/zeta` response map.

What is reusable (`prior_only`):
1. read-back intervention framing via `beta_rb` (`do(beta_rb)` logic).
2. coupling placement contract:
   - `K_rb <- beta_rb * zeta_flux * (J ⊗ J)` (`zeta_eff = beta_rb * zeta_flux`).
3. read-back efficacy audit surfaces (`OCR`, `FRG`, `LCE`, related controls).

What is not directly reusable:
1. no execution-grade `xi/zeta` grid analogous to `A2` response-class goals.
2. no authority transfer of absolute beta thresholds or cross-version efficacy claims into v22-cuda.

Implication for `A2`:
- keep `RC_READBACK_BETA_RB` fixed to isolate `xi/zeta` effects in `A2`;
- if needed, schedule a separate `A2b` read-back gain interaction batch after `A2` class-shift results.

## 14. First execution block (24F-A1 lock)

24F-A1 should freeze:
1. fixed panel members and artifact IDs;
2. envelope/split-related knobs for variation;
3. comparison windows and rerun count;
4. output schema for effect-map summary;
5. negative-result retention behavior.

Expected output:
- one cross-landscape effect map with per-knob directionality (`promote`, `suppress`, `fragility_increase`, `null`, `mixed`).

## 15. Non-duplication note vs 18*

24F is not a rerun of 18*. It is a current-stack, panel-based explanatory mapping exercise informed by 18* priors.

Decision lock:
- no full 18* machinery upgrade is required to start 24F.
- selective back-port is allowed only if a specific missing measurement blocks interpretation.

## 16. 24F-A1 preregistered config block (v1, execution-grade)

Status:
- `24F-A1 prereg_status=implemented`.
- `24F-A1 execution_status=pending`.

### 16.1 Batch identity

- `batch_id`: `24f_a1_envelope_split_sensitivity_v1`
- `role`: first execution batch for system-property effect mapping (not Wave progression).

### 16.2 Frozen panel artifact set (nx512)

1. baseline control:
   - `outputs/landscapes/cell-1-nx512/init_field.npz`
2. canonical periodic:
   - `outputs/landscapes/s6-periodic-seam-ring-nx512/init_field.npz`
3. bridge-enhanced periodic (`iii1` lineage anchor):
   - `outputs/landscapes/cell-4-s6-periodic-seam-ring-nx512/init_field.npz`
4. negative conversion control:
   - `outputs/landscapes/cell-4-s6-periodic-seam-ring-wave11z-anchorridge062-nx512/init_field.npz`

### 16.3 Frozen varied knobs and ranges

`24F-A1` varies exactly two families:

1. envelope timing family (run-level):
   - `domain_adapt_interval in {3, 10, 25, 50}`
2. split-semantic sensitivity family (case-level):
   - `spark_threshold_closure_slope in {0.20, 0.35, 0.50}`

Frozen controls:
- `headless_steps=1000`
- `split_mode=execute_split` for execute phase
- policy lineage: current v22 Appendix-C split and feedback execution policies
- no landscape geometry edits within A1
- no `xi/zeta` variation in A1 (reserved for A2)

### 16.4 Packet/control policy

Use existing packet families as fixed per-cell controls:
- cell1-aligned packet: `fs0p00-tb0p50-ss0p08-sl0p35::cell1`
- cell4-aligned packet: `fs0p10-tb0p50-ss0p08-sl0p50::cell4`

Rule:
- packet family does not vary inside A1; only envelope interval and split-threshold slope vary.

### 16.5 Matrix size and reruns

Design:
- 4 landscapes x 4 intervals x 3 slopes = 48 condition cells.

Reruns:
- `n=2` reruns per condition cell.

Total execute lanes:
- `96` execute lanes (after prepare-hash parity flow).

### 16.6 Required run protocol (hash-parity protected)

Each condition cell must run:
1. prepare pass (`split_execution_prepare_only`);
2. derive first `execution_eligible` hash;
3. executehash pass (`execute_split`) with `expected_hash`;
4. retain both reruns.

This lock prevents parity-confounded interpretation in split-sensitive lines.

### 16.7 Promotion/block gates (machine-checkable)

`A1-G0` validity gate (per condition cell):
- both reruns complete (`steps_total=1000`);
- telemetry + closure rows present for both reruns;
- no missing-hash mapping in executehash config.

`A1-G1` split-entry gate (per condition cell):
- `split_executed_count >= 1` in both reruns.

`A1-G2` CD followup eligibility gate:
- passes `A1-G0` and `A1-G1`;
- plus rerun consistency on split-activity direction (no opposite-sign reversal in split-active fraction delta vs same-landscape baseline interval).

`A1-G3` global A1 success gate:
- at least one valid effect-map classification per landscape for envelope timing and split-threshold slope effects;
- negative and null effects retained explicitly (no winner-only summary).

### 16.8 Followup depth rule for A1

A1 is two-stage:

1. broad source sweep over all 48 cells (`96` rerun lanes);
2. narrow governed CD followup only for `A1-G2`-eligible cells.

CD followup cap:
- maximum `2` promoted cells per landscape (deterministic rank by stronger rerun-stable split-active fraction, then lower fragility).

### 16.9 Required A1 outputs

1. condition-level source table with:
   - landscape id,
   - interval,
   - slope,
   - rerun id,
   - split/status counters,
   - feedback-active fractions,
   - validity flags.
2. per-landscape effect-map table:
   - `promote`, `suppress`, `fragility_increase`, `null`, `mixed`.
3. cross-landscape comparison table:
   - same knob, different family response.
4. shortlist table for CD followup with explicit gate reasons.
5. retained negative/null table.

### 16.10 A1 interpretation guardrails

1. A1 is explanatory, not promotional.
2. A1 split-semantic gains are not interpreted as topology gains.
3. Any topology conclusions require current-stack CD evidence; no 18* carry-over authority.
4. If all cells fail `A1-G1`, record a clean negative for this batch (do not widen knobs in-place before review).

### 16.11 24F-A1 definition checks

| Check ID | Required assertion | Pass rule |
|---|---|---|
| `24F-A1-K1` | fixed 4-landscape panel is explicit | panel artifacts are pinned |
| `24F-A1-K2` | exact interval range is explicit | `domain_adapt_interval={3,10,25,50}` |
| `24F-A1-K3` | exact split-threshold range is explicit | `spark_threshold_closure_slope={0.20,0.35,0.50}` |
| `24F-A1-K4` | rerun count and matrix size are explicit | `48` cells, `n=2`, `96` execute lanes |
| `24F-A1-K5` | prepare->executehash parity protocol is explicit | hash-protected split execution required |
| `24F-A1-K6` | machine-checkable gates are explicit | `A1-G0..G3` all defined |
| `24F-A1-K7` | CD followup is capped and shortlist-based | max `2` promoted cells per landscape |
| `24F-A1-K8` | split/topology interpretation boundary is explicit | split gains are not topology claims |

### 16.12 Immediate next action

Generate `24F-A1` prepare config pack and executehash pack from this prereg exactly, then run source sweep on CUDA outside sandbox with 4 devices.

### 16.13 Materialized config pack anchors

Generated from:
- `experiments/scripts/p24f_a1_generate_config_pack.py`
- `experiments/scripts/p24f_a1_build_executehash_pack.py`

Pack artifacts:
- `experiments/configs/p24f_a1_prepare_da03_v1.json`
- `experiments/configs/p24f_a1_prepare_da10_v1.json`
- `experiments/configs/p24f_a1_prepare_da25_v1.json`
- `experiments/configs/p24f_a1_prepare_da50_v1.json`
- `experiments/configs/p24f_a1_executehash_template_da03_v1.json`
- `experiments/configs/p24f_a1_executehash_template_da10_v1.json`
- `experiments/configs/p24f_a1_executehash_template_da25_v1.json`
- `experiments/configs/p24f_a1_executehash_template_da50_v1.json`
- `experiments/configs/p24f_a1_condition_manifest_v1.json`
- `experiments/configs/p24f_a1_source_sweep_plan_v1.json`
- `experiments/configs/p24f_a1_config_pack_index_v1.json`

### 16.14 A1-da03 source sweep record (pre-da10)

Status:
- `A1-da03 source_status=completed_with_recovery`.
- `A1-da03 hash_gate_status=partial_pass`.
- `A1-da10 execution_status=not_started`.

Authoritative `da03` prepare state is defined by:
1. base run `r4` (`20/24` completed, 4 interrupted),
2. targeted missing-4 rerun `r1` (`4/4` completed),
3. merged summary artifact for `da03` prepare.

Anchors:
- base run root:
  - `outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4`
- missing-4 rerun root:
  - `outputs/p22/S24f-a1-da03-prepare-missing4-1000steps-2026-04-03-r1`
- merged summary (authoritative for `da03` prepare):
  - `outputs/p22/S24f-a1-da03-prepare-1000steps-2026-04-03-r4/reports/p22_j7_custom_family_source_summary_merged_v1.json`
- merged-hash build root:
  - `outputs/p22/S24f-a1-da03-prepare-merged-2026-04-03-r5`

`da03` post-merge counts:
- prepare rows: `24/24` with `returncode=0`.
- executehash mapping rows: `24`.
- `missing_mappings=0`.
- `missing_hashes=10`.
- hash-ready execute lanes: `14`.

Interpretation lock:
- interrupted-run recovery is complete for `da03`.
- hash-gate remains substantive for 10 lanes (not treated as interruption artifact).
- execute phase for `da03` must consume only non-empty `expected_hash` lanes.

### 16.15 A1-da03 execute record (non-empty-hash lanes only)

Status:
- `A1-da03 execute_status=completed`.
- `A1-da03 da10_status=not_started`.

Execute scope lock used:
1. input config: `experiments/configs/p24f_a1_execute_da03_nonemptyhash_v1.json`
2. lane count: `14` (`expected_hash` non-empty only)
3. split execution runs:
   - `outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3a`
   - `outputs/p22/S24f-a1-da03-execute-1000steps-2026-04-03-r3b`

Completion:
- `14/14` lanes with `returncode=0`.
- telemetry completion `14/14` at `normal_form_step=1000`.

Observed split-executed rerun counts (per condition cell):
- `execute_l1_cell1_baseline_da03_s020`: `2/2`
- `execute_l1_cell1_baseline_da03_s035`: `2/2`
- `execute_l1_cell1_baseline_da03_s050`: `2/2`
- `execute_l3_iii1_bridge_da03_s020`: `1/2`
- `execute_l3_iii1_bridge_da03_s035`: `1/2`
- `execute_l3_iii1_bridge_da03_s050`: `1/2`
- `execute_l4_z2c_negative_da03_s035`: `1/2`

`A1-G1` note for `da03` execute subset:
- strict rerun-stable split-entry (`2/2`) currently appears only for the `cell1` subset.
- `iii1` and `z2c(s035)` are mixed (`1/2`) in this interval.

### 16.16 A1-da10 prepare record (merged recovery)

Status:
- `A1-da10 prepare_status=completed_with_recovery`.
- `A1-da10 hash_gate_status=partial_pass`.
- `A1-da10 execute_status=not_started`.

Authoritative `da10` prepare state is defined by:
1. partition runs:
   - `outputs/p22/S24f-a1-da10-prepare-1000steps-2026-04-03-r1a`
   - `outputs/p22/S24f-a1-da10-prepare-1000steps-2026-04-03-r1b`
2. targeted missing-2 recovery:
   - `outputs/p22/S24f-a1-da10-prepare-missing2-1000steps-2026-04-03-r2`
3. merged summary:
   - `outputs/p22/S24f-a1-da10-prepare-combined-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_merged_v1.json`

`da10` post-merge counts:
- prepare rows: `24/24` with `returncode=0`.
- telemetry coverage: `24/24` with valid telemetry paths at `normal_form_step=1000`.
- executehash mapping rows: `24`.
- `missing_mappings=0`.
- `missing_hashes=8`.
- hash-ready execute lanes: `16`.

Missing-hash pattern (`da10`):
- all `l2_s6_canonical` rows (`6` lanes),
- `l4_z2c_negative` at `s035` (`2` lanes).

Interpretation lock:
- `da10` prepare matrix coverage is complete and reconstruction-clean.
- hash-gate remains substantive and lane-selective for execute entry.

### 16.17 A1-da25 prepare record

Status:
- `A1-da25 prepare_status=completed`.
- `A1-da25 hash_gate_status=partial_pass`.
- `A1-da25 execute_status=not_started`.

Authoritative `da25` prepare state is defined by:
1. prepare root:
   - `outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1`
2. prepare summary:
   - `outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json`
3. executehash outputs:
   - `experiments/configs/p24f_a1_execute_da25_v1.json`
   - `experiments/configs/p24f_a1_hashmap_da25_v1.json`

`da25` counts:
- prepare rows: `24/24` with `returncode=0`.
- run completion: `steps_total min=max=1000` across all rows.
- executehash mapping rows: `24`.
- `missing_mappings=0`.
- `missing_hashes=6`.
- hash-ready execute lanes: `18`.

Missing-hash pattern (`da25`):
- all `l2_s6_canonical` lanes (`6` total):
  - `execute_l2_s6_canonical_da25_s020_r1_700`
  - `execute_l2_s6_canonical_da25_s020_r2_700`
  - `execute_l2_s6_canonical_da25_s035_r1_700`
  - `execute_l2_s6_canonical_da25_s035_r2_700`
  - `execute_l2_s6_canonical_da25_s050_r1_700`
  - `execute_l2_s6_canonical_da25_s050_r2_700`

Interpretation lock:
- `da25` prepare matrix is complete and reconstruction-clean.
- hash-gate remains substantive and lane-selective for execute entry (`18/24` ready).

### 16.18 A1-da10 execute record (non-empty-hash lanes only)

Status:
- `A1-da10 execute_status=completed`.
- `A1-da25 execute_status=not_started`.

Execute scope lock used:
1. input config:
   - `experiments/configs/p24f_a1_execute_da10_nonemptyhash_v1.json`
2. lane count:
   - `16` (`expected_hash` non-empty only)
3. execute run root:
   - `outputs/p22/S24f-a1-da10-execute-1000steps-2026-04-03-r1`

Completion:
- lane coverage: `16/16` expected lanes observed (no missing/extra lane names).
- return codes: `16/16` with `returncode=0`.
- telemetry completion: `16/16` reached `normal_form_step=1000`.
- run summaries: `steps_total min=max=1000` across all lanes.

Observed split-executed rerun counts (per condition cell):
- `execute_l1_cell1_baseline_da10_s020`: `2/2`
- `execute_l1_cell1_baseline_da10_s035`: `2/2`
- `execute_l1_cell1_baseline_da10_s050`: `2/2`
- `execute_l3_iii1_bridge_da10_s020`: `0/2`
- `execute_l3_iii1_bridge_da10_s035`: `1/2`
- `execute_l3_iii1_bridge_da10_s050`: `0/2`
- `execute_l4_z2c_negative_da10_s020`: `0/2`
- `execute_l4_z2c_negative_da10_s050`: `2/2`

`A1-G1` note for `da10` execute subset:
- strict rerun-stable split-entry (`2/2`) appears for:
  - `cell1 s020/s035/s050`,
  - `z2c s050`.
- `iii1 s035` is mixed (`1/2`).
- `iii1 s020/s050` and `z2c s020` remain zero-split (`0/2`).

Interpretation lock:
- this is an interval-local execute record for `da10` only; no cross-interval effect-map conclusions are authorized yet.

### 16.19 A1-da25 execute record (non-empty-hash lanes only)

Status:
- `A1-da25 execute_status=completed`.
- `A1-da50 prepare_status=not_started`.

Execute scope lock used:
1. input config:
   - `experiments/configs/p24f_a1_execute_da25_nonemptyhash_v1.json`
2. lane count:
   - `18` (`expected_hash` non-empty only)
3. execute run root:
   - `outputs/p22/S24f-a1-da25-execute-1000steps-2026-04-03-r1`

Completion:
- lane coverage: `18/18` expected lanes observed (no missing/extra lane names).
- return codes: `18/18` with `returncode=0`.
- telemetry completion: `18/18` reached `normal_form_step=1000`.
- run summaries: `steps_total min=max=1000` across all lanes.

Observed split-executed rerun counts (per condition cell):
- `execute_l1_cell1_baseline_da25_s020`: `2/2`
- `execute_l1_cell1_baseline_da25_s035`: `2/2`
- `execute_l1_cell1_baseline_da25_s050`: `2/2`
- `execute_l3_iii1_bridge_da25_s020`: `0/2`
- `execute_l3_iii1_bridge_da25_s035`: `2/2`
- `execute_l3_iii1_bridge_da25_s050`: `0/2`
- `execute_l4_z2c_negative_da25_s020`: `0/2`
- `execute_l4_z2c_negative_da25_s035`: `0/2`
- `execute_l4_z2c_negative_da25_s050`: `0/2`

`A1-G1` note for `da25` execute subset:
- strict rerun-stable split-entry (`2/2`) appears for:
  - `cell1 s020/s035/s050`,
  - `iii1 s035`.
- `iii1 s020/s050` and all `z2c` cells remain zero-split (`0/2`).

Interpretation lock:
- this is an interval-local execute record for `da25` only; cross-interval effect-map interpretation remains deferred until paired review (`da03/da10/da25`, and later `da50` if run).

### 16.20 A1-da50 prepare record

Status:
- `A1-da50 prepare_status=completed`.
- `A1-da50 hash_gate_status=partial_pass`.
- `A1-da50 execute_status=not_started`.

Authoritative `da50` prepare state is defined by:
1. prepare root:
   - `outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1`
2. prepare summary:
   - `outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json`
3. executehash outputs:
   - `experiments/configs/p24f_a1_execute_da50_v1.json`
   - `experiments/configs/p24f_a1_hashmap_da50_v1.json`

`da50` counts:
- prepare rows: `24/24` with `returncode=0`.
- run completion: `steps_total min=max=1000` across all rows.
- telemetry completion: `24/24` reached `normal_form_step=1000`.
- executehash mapping rows: `24`.
- `missing_mappings=0`.
- `missing_hashes=6`.
- hash-ready execute lanes: `18`.

Missing-hash pattern (`da50`):
- all `l2_s6_canonical` lanes (`6` total):
  - `execute_l2_s6_canonical_da50_s020_r1_700`
  - `execute_l2_s6_canonical_da50_s020_r2_700`
  - `execute_l2_s6_canonical_da50_s035_r1_700`
  - `execute_l2_s6_canonical_da50_s035_r2_700`
  - `execute_l2_s6_canonical_da50_s050_r1_700`
  - `execute_l2_s6_canonical_da50_s050_r2_700`

Interpretation lock:
- `da50` prepare matrix is complete and reconstruction-clean.
- hash-gate remains substantive and lane-selective for execute entry (`18/24` ready).

### 16.21 A1-da50 execute record (non-empty-hash lanes only)

Status:
- `A1-da50 execute_status=completed`.
- `A1 all_execute_nonempty_status=completed`.

Execute scope lock used:
1. input config:
   - `experiments/configs/p24f_a1_execute_da50_nonemptyhash_v1.json`
2. lane count:
   - `18` (`expected_hash` non-empty only)
3. execute run root:
   - `outputs/p22/S24f-a1-da50-execute-1000steps-2026-04-04-r1`

Completion:
- lane coverage: `18/18` expected lanes observed (no missing/extra lane names).
- return codes: `18/18` with `returncode=0`.
- telemetry completion: `18/18` reached `normal_form_step=1000`.
- run summaries: `steps_total min=max=1000` across all lanes.

Observed split-executed rerun counts (per condition cell):
- `execute_l1_cell1_baseline_da50_s020`: `2/2`
- `execute_l1_cell1_baseline_da50_s035`: `2/2`
- `execute_l1_cell1_baseline_da50_s050`: `2/2`
- `execute_l3_iii1_bridge_da50_s020`: `0/2`
- `execute_l3_iii1_bridge_da50_s035`: `0/2`
- `execute_l3_iii1_bridge_da50_s050`: `0/2`
- `execute_l4_z2c_negative_da50_s020`: `0/2`
- `execute_l4_z2c_negative_da50_s035`: `0/2`
- `execute_l4_z2c_negative_da50_s050`: `0/2`

`A1-G1` note for `da50` execute subset:
- strict rerun-stable split-entry (`2/2`) appears only for:
  - `cell1 s020/s035/s050`.
- all `iii1` and `z2c` cells remain zero-split (`0/2`).

Interpretation lock:
- this is an interval-local execute record for `da50` only.
- cross-interval effect-map synthesis is now authorized because non-empty-hash execute records exist for `da03`, `da10`, `da25`, and `da50`.

### 16.22 A1 cross-interval synthesis (first system-properties result)

Status:
- `A1 synthesis_status=implemented`.
- `A1 source_execute_sweep_status=complete`.
- `A1 cross_interval_effect_map_status=implemented_v1`.

Scope lock:
- this synthesis is split-semantic and admissibility focused (`A1-G0/A1-G1`) and remains non-topological.
- topology-transition interpretation remains out of scope for `A1`.

#### 16.22.1 Prepare eligibility map (hash-ready vs missing-hash)

Cell values:
- `hash-ready`: lane had non-empty prepare hash and was execute-eligible.
- `missing-hash`: lane failed hash admissibility for execute.

| Family | da03_s020 | da03_s035 | da03_s050 | da10_s020 | da10_s035 | da10_s050 | da25_s020 | da25_s035 | da25_s050 | da50_s020 | da50_s035 | da50_s050 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `cell1` | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready |
| `s6` | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash | missing-hash |
| `iii1` | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready |
| `z2c` | missing-hash | hash-ready | missing-hash | hash-ready | missing-hash | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready | hash-ready |

#### 16.22.2 Strict split-entry map (`A1-G1`)

Cell values:
- `2/2`: strict rerun-stable split-entry.
- `1/2`: mixed split-entry.
- `0/2`: strict non-entry under execute eligibility.
- `NA`: not execute-eligible (missing-hash).

| Family | da03_s020 | da03_s035 | da03_s050 | da10_s020 | da10_s035 | da10_s050 | da25_s020 | da25_s035 | da25_s050 | da50_s020 | da50_s035 | da50_s050 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `cell1` | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| `s6` | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA |
| `iii1` | 1/2 | 1/2 | 1/2 | 0/2 | 1/2 | 0/2 | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| `z2c` | NA | 1/2 | NA | 0/2 | NA | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |

#### 16.22.3 Family-level interpretation table (v1)

| Family | Response class | Best interval/slope zone | Suppressed zone | Provisional interpretation |
|---|---|---|---|---|
| `cell1` | robust responder | all tested `da03/da10/da25/da50` x `s020/s035/s050` | none in `A1` execute-eligible grid | split-semantic response is robust across this envelope/slope sweep; acts as stable reference responder |
| `iii1` | narrow-window conditional responder | `da25_s035` (`2/2`) | `da50` all slopes (`0/2`), plus `s020/s050` at `da10/da25` | response depends on interval/slope window rather than broad envelope invariance |
| `z2c` | conditional / fragile responder | `da10_s050` (`2/2`), secondary `da03_s035` (`1/2`) | `da25/da50` all slopes (`0/2`) | short/mid-interval selective response with suppression at longer interval and outside best slope zone |
| `s6` | admissibility-limited holdout | none (`A1` execute ineligible) | all tested cells missing-hash | current envelope/slope set does not open execute admissibility for canonical `s6`; this is an eligibility result, not a split-semantic zero result |

#### 16.22.4 A1 outcome statement (v1)

First `24F` system-properties result:

1. `A1` rejects a uniform-response model; family response is interval/slope dependent.
2. `cell1` is the only robust split-semantic responder across the full tested envelope/slope grid.
3. `iii1` and `z2c` are conditional responders with different best windows and broad suppression zones.
4. canonical `s6` remains an admissibility holdout under this `A1` condition family.

Interpretation boundary:
- these are `A1` split-semantic/admissibility findings, not topology-transition findings.
- no claim promotion is implied.

#### 16.22.5 A1 response-class taxonomy lock (provisional)

`A1` response classes are locked as provisional taxonomy for downstream `24F` batch design:

- `robust responder`
- `narrow-window conditional responder`
- `conditional / fragile responder`
- `admissibility-limited holdout`

Interpretive caution:
- `A1` identifies where split-semantic response appears under this condition family; it does not by itself explain the mechanism of each family response.
- admissibility (`missing-hash`) and expression (`2/2`, `1/2`, `0/2`) remain distinct evidence classes.

#### 16.22.6 A2 design hooks from A1

`A2` should consume these response classes directly rather than start from a generic sweep.

Primary questions for `xi/zeta`:

1. does `xi` widen or narrow the `iii1` response window (`da25_s035`-centered in `A1`)?
2. does `zeta` shift `z2c` from conditional/fragile toward robust response, or suppress it further?
3. does canonical `s6` remain admissibility-limited, or does `xi/zeta` open execute admissibility under controlled envelope parity?

## 17. 24F-A2 preregistered config block (v1, execution-grade)

Status:
- `24F-A2 prereg_status=implemented`.
- `24F-A2 execution_status=pending`.
- `24F-A2 design_basis=24F_16.22_response_classes`.

### 17.1 Batch identity

- `batch_id`: `24f_a2_xi_zeta_response_class_sensitivity_v1`
- `role`: mechanism-sensitivity mapping for response-class transitions (not wave progression).

### 17.2 Primary A2 questions (locked)

1. does `xi`/`zeta` widen or narrow the `iii1` response window identified in `A1`?
2. does `xi`/`zeta` move `z2c` from conditional/fragile toward robust response, or suppress it further?
3. can canonical `s6` move from admissibility-limited holdout into execute-admissible status under the same envelope family?

### 17.3 Frozen panel and anchor conditions

Panel members remain the same fixed 4-family set from `A1`:
- `cell1` baseline control
- canonical `s6`
- `iii1` bridge-enhanced periodic
- `z2c` negative/control lineage

Anchor conditions (from `A1` response map):
1. `anchor_a`: `domain_adapt_interval=25`, `spark_threshold_closure_slope=0.35` (`iii1` best-window anchor)
2. `anchor_b`: `domain_adapt_interval=10`, `spark_threshold_closure_slope=0.50` (`z2c` best-window anchor)
3. `anchor_c`: `domain_adapt_interval=50`, `spark_threshold_closure_slope=0.35` (suppression-zone anchor)

### 17.4 Varied knobs and control policy

`A2` varies core coupling scales only:
- `RC_CORE_XI_SCALE in {0.4, 0.7, 1.0}`
- `RC_CORE_ZETA_SCALE in {1.0, 1.5, 2.0}`

Frozen controls:
- `RC_READBACK_BETA_RB=1.0`
- same packet/policy lineage as `A1`
- same topology-interpretation boundary as `A1` (split-semantic/admissibility only in this batch)
- no geometry edits

Implementation note:
- in `v22`, effective couplings resolve as:
  - `xi_grad = 0.2 * RC_CORE_XI_SCALE`
  - `zeta_flux = 0.001 * RC_CORE_ZETA_SCALE`
  - `zeta_flux_eff = zeta_flux * RC_READBACK_BETA_RB`

### 17.5 Matrix size and reruns

Coupling grid:
- `3 (xi) x 3 (zeta) = 9` coupling cells.

Per coupling cell:
- `3` anchor conditions x `4` families = `12` prepare cells.
- `n=2` reruns per cell.

Totals:
- prepare condition cells: `9 x 12 = 108`.
- prepare lanes (`n=2` reruns): `9 x 12 x 2 = 216`.
- execute lanes before hash filtering (max): `9 x 12 x 2 = 216`.

### 17.6 Required protocol (hash-parity protected)

For each coupling cell and anchor:
1. run prepare (`split_execution_prepare_only`);
2. derive `expected_hash`;
3. run executehash (`execute_split`) where hash is non-empty;
4. retain both reruns and all negatives.

This preserves admissibility-vs-expression separation from `A1`.

### 17.7 A2 outputs (required)

1. admissibility shift map:
   - hash-ready/missing-hash transitions vs `A1` baseline (`xi=1.0,zeta=1.0` row).
2. strict split-entry shift map:
   - `2/2`, `1/2`, `0/2`, `NA` per family/anchor/coupling cell.
3. response-class transition table:
   - robust / narrow-window conditional / conditional-fragile / admissibility-limited holdout.
4. question-answer table for `17.2`:
   - explicit yes/no/mixed outcomes for Q1-Q3 with evidence anchors.
5. retained null/negative table:
   - no winner-only reporting.
6. `17.7B` structural-observables companion pack:
   - support-shape/persistence/connectivity/coupling-alignment/dynamics/reproducibility layers from prepare-side raw fields.

### 17.7A A1↔A2 prepare-side geometry-and-pressure delta map (required companion view)

`A2` interpretation should not be reduced to `hash-ready` vs `missing-hash` only.  
For each family/anchor/coupling cell, compute paired deltas against the matched `A1` anchor baseline (`da25_s035`, `da10_s050`, `da50_s035`) in five layers:

1. admissibility margin layer:
   - not only binary admissibility, but near-gate behavior (for example: first `execution_eligible` step, `execution_eligible` step-fraction, rerun-stable near-miss status).
2. prepare morphology layer:
   - support concentration/organization before execute entry (compactness, fragmentation tendency, center count/separation, ridge/bridge persistence proxies).
3. metric-pressure layer:
   - regularization signatures (for example: `detK_clamp_hit_frac`, `detK_used_floor_frac`, `eig_shift_*`) paired with morphology changes.
4. coupling-activity layer:
   - gradient-vs-read-back activity split (for example: `gradC_rms`, `T_rb_rms`, `rb_vs_grad`, split-feedback-core coupling activity).
5. paired-anchor delta layer:
   - report `A2 - A1(anchor-matched)` deltas, not pooled cross-anchor averages.

Minimal companion output set:
1. admissibility-margin table (`A1` vs `A2`, per family/anchor/cell).
2. support-morphology table (same pairing).
3. regularization-signature table (same pairing).
4. coupling-activity split table (same pairing).
5. decision note per family/anchor/cell:
   - `boundary_informative` vs `regularization_dominant` vs `null`.

Interpretation lock:
- this companion view remains discovery-management evidence only; it does not change stage authority and does not treat near-gate movement as topology proof.

### 17.7B A1↔A2 prepare-side structural observables pack (required mechanistic companion)

Status:
- `24F-A2-17.7B design_status=implemented_v1`.
- `24F-A2-17.7B execution_status=pending_artifact_materialization`.
- `24F-A2-17.7B basis=17.14_and_17.15_results`.

Purpose:
- extend `17.7A` from scalar deltas into explicit prepare-side structure signatures that explain how coupling variation reorganizes geometry before execute.

Activation basis from current A2 results:
1. `17.14`: admissibility classes are non-uniform (`cell1` robust, canonical `s6` holdout, `iii1` near-robust, `z2c` conditional/fragile).
2. `17.15`: boundary-sensitive losses localize mainly to `z2c` (`anchor_b`, `anchor_c`) and one `iii1` edge case (`anchor_c`).
3. regularization-dominant interpretation is currently unsupported (`regularization_dominant=0`), so mechanistic effort should prioritize geometry/coupling structure rather than floor/clamp rescue analysis.

Scope lock:
1. prepare-side only; no topology claim.
2. paired `A2 - A1(anchor-matched)` deltas only.
3. no new sweep required for v1 materialization; use existing `17.14/17.15` prepare artifacts.
4. retain all negatives and holdouts (`s6` included).

Required structural layers:
1. support-shape layer:
   - radial mass profile quantiles (`r25/r50/r75/r90`),
   - shell-vs-core ratio,
   - outer-tail mass fraction,
   - peak-radius and primary width proxies.
2. ring/seam layer:
   - annularity score,
   - inner-hole fraction,
   - angular continuity,
   - seam anisotropy,
   - seam-bridge continuity/thickness proxy.
3. connectivity/fragmentation layer:
   - threshold-ladder local maxima counts,
   - top-k peak mass shares,
   - peak separation distances,
   - connected-component counts by threshold,
   - major-component bridge connectivity.
4. basin-tensor/topography layer:
   - principal-axis ratio/eccentricity/orientation stability,
   - skewness/angular dispersion,
   - ridge-length and roughness proxies (`|grad C|`, Laplacian/Hessian-derived where available).
5. coupling-support alignment layer:
   - overlap of high-support with high `gradC`,
   - overlap of high-support with high `T_rb`,
   - support-vs-activity center-of-mass offsets,
   - `rb`-vs-gradient co-localization.
6. dynamics/reproducibility layer:
   - early-time prepare trajectory features where snapshots exist (formation time, peak time, oscillation/collapse signature),
   - where snapshots do not exist, emit explicit `not_available` (no inferred proxy substitution),
   - rerun alignment metrics (overlap, center displacement, profile similarity),
   - threshold-persistence signatures.

Interpretation boundary for morphology/topography outputs:
1. local maxima, basin, and peak-count descriptors are structural summaries, not identity certifications by themselves;
2. when concentration language is interpretively loaded, use Paper-25 representation caution (`25G`) and keep claims bounded.

Family-relative normalization rule:
1. report absolute metrics and paired relative deltas against the family's matched A1 anchor baseline.
2. prohibit pooled cross-family interpretation without normalization.

Prioritized interpretation targets (v1):
1. `z2c` (`anchor_b`,`anchor_c`): boundary-sensitive loss mechanism.
2. `iii1` (`anchor_c`): narrow boundary-contact mechanism.
3. `cell1`: robust-admissible drift characterization.
4. canonical `s6`: stable holdout confirmation (inert vs near-gate geometry).

Minimal `17.7B` output set:
1. structural-observables matrix (`family x anchor x coupling-cell x rerun`) with absolute + paired-delta fields.
2. family-anchor mechanistic summary table:
   - `support_shape`,
   - `support_persistence`,
   - `support_connectivity`,
   - `coupling_support_alignment`,
   - `prepare_dynamics`,
   - `rerun_reproducibility`.
3. family-anchor exemplar panel (`minimal_audit_pack`):
   - one matched A1 baseline exemplar,
   - one A2 stable-admissible drift exemplar,
   - one A2 boundary-loss exemplar,
   - each with compact metric snapshot + short mechanism note.
4. decision-note table (per family-anchor):
   - `boundary_informative`,
   - `geometry_reorganized_no_admissibility_shift`,
   - `regularization_dominant`,
   - `null`,
   - plus short mechanism note.

Interpretation lock:
1. `17.7B` remains discovery-management mechanistic evidence and cannot upgrade stage authority.
2. prepare-side structure shifts cannot be overread as execute/topology outcomes.
3. holdout and negative rows must remain visible (no winner-only view).

### 17.8 Machine-checkable gates

`A2-G0` validity gate (per coupling cell):
- both reruns complete where executed (`steps_total=1000`);
- telemetry + closure rows present;
- hash-mapping completeness recorded with missing-hash lanes explicit.

`A2-G1` class-shift gate:
- at least one family shows rerun-stable class shift (`2/2` or admissibility transition) relative to baseline coupling cell (`xi=1.0,zeta=1.0`) at one or more anchors.

`A2-G2` question-resolution gate:
- each of Q1-Q3 is marked `resolved` or `unresolved` with explicit evidence.

`A2-G3` batch success gate:
- `A2-G0` satisfied for all coupling cells;
- `A2-G2` yields at least two resolved questions;
- null and negative findings retained explicitly.

`A2-G4` `17.7B` mechanistic-companion gate:
- `17.7B` structural-observables matrix is materialized with paired `A2-A1(anchor)` deltas for all available rows;
- family-anchor summary is present for `cell1`, canonical `s6`, `iii1`, `z2c`;
- exemplar panel (`A1 baseline`, `A2 stable-drift`, `A2 boundary-loss`) is present;
- unresolved fields from missing snapshots are explicitly labeled `not_available` rather than dropped.

### 17.9 Interpretation guardrails

1. `A2` is explanatory, not promotional.
2. `A2` remains split-semantic/admissibility focused unless explicit current-stack topology evidence is added under a separate gate.
3. admissibility transitions are not interpreted as topology transitions.
4. class transitions are treated as response-map evidence, not claim-bearing upgrades.

### 17.10 24F-A2 definition checks

| Check ID | Required assertion | Pass rule |
|---|---|---|
| `24F-A2-K1` | A2 questions Q1-Q3 are explicit and tied to A1 classes | all three questions are locked in `17.2` |
| `24F-A2-K2` | `xi/zeta` knobs and exact ranges are explicit | `RC_CORE_XI_SCALE` and `RC_CORE_ZETA_SCALE` ranges pinned |
| `24F-A2-K3` | anchor conditions are explicit and A1-derived | three anchors pinned in `17.3` |
| `24F-A2-K4` | matrix size and reruns are explicit | `108` prepare cells, `216` prepare lanes, max `216` pre-hash execute lanes, `n=2` |
| `24F-A2-K5` | hash-parity protocol is explicit | prepare -> executehash flow required |
| `24F-A2-K6` | machine-checkable gates exist | `A2-G0..G3` all defined |
| `24F-A2-K7` | admissibility-vs-expression distinction is preserved | outputs separate hash shifts from split-entry shifts |
| `24F-A2-K8` | non-promotional boundary is explicit | interpretation guardrails prevent claim drift |
| `24F-A2-K9` | `17.7B` mechanistic companion is explicitly defined and anchored to `17.14/17.15` | structural observables + output set + interpretation locks are explicit |

### 17.11 Immediate next action

Materialize `A2` config pack from this prereg, then run source sweep on CUDA outside sandbox with one task per GPU, preserving per-coupling-cell lineage and deterministic ordering.

### 17.12 Priority note

Execution priority is currently:
1. `24F-A1` (already completed in current cycle);
2. `24F-A2` core-coupling sweep (`xi/zeta`);
3. `24F-A3` optional bounded ambiguity-reduction controls;
4. `24F-B` provisional comparator guidance (activation-gated);
5. `24F-C` provisional domain-policy guidance (activation-gated);
6. `24F-D` provisional read-back guidance (activation-gated).

### 17.13 A2-extreme sentinel ablations (optional, activation-gated)

Status:
- `24F-A2ext design_status=provisional_guidance`.
- `24F-A2ext execution_status=blocked_pending_A2_core_review`.
- `24F-A2ext design_basis=A2_core_boundary_followup_only`.

Purpose:
- test whether order-of-magnitude `xi/zeta` changes reveal useful regime boundaries or mostly trigger regularization-dominant behavior.

Mechanistic rationale (v22 code surface):
1. core coupling scales:
   - `xi_grad = 0.2 * RC_CORE_XI_SCALE`
   - `zeta_flux = 0.001 * RC_CORE_ZETA_SCALE`
   - `zeta_flux_eff = zeta_flux * RC_READBACK_BETA_RB`
2. metric update terms:
   - gradient term: `xi_grad * (grad C ⊗ grad C)`
   - read-back term: `zeta_flux_eff * (J ⊗ J)`
3. large couplings can be absorbed/distorted by regularization floors/shifts:
   - `eig_shift`, `detK_floor_hit`, `detK_clamp_hit_frac`

Prediction envelope:
1. `xi >> 1`:
   - stronger gradient-forced geometry update, likely sharper local structure with higher fragility/clamp pressure.
2. `xi << 1`:
   - weaker gradient contribution, likely smoother/less differentiated geometry.
3. `zeta >> 1`:
   - stronger read-back dominance, can raise split-semantic expression but risks over-coupled/fragile behavior.
4. `zeta << 1`:
   - read-back-suppressed behavior, likely reduced split-semantic expression.

Sentinel ablation set (fixed, minimal):
1. `(xi,zeta)=(0.1,1.0)`
2. `(xi,zeta)=(1.0,0.1)`
3. `(xi,zeta)=(0.1,3.0)`
4. `(xi,zeta)=(3.0,0.1)`
5. `(xi,zeta)=(3.0,3.0)`
6. baseline comparator `(xi,zeta)=(1.0,1.0)`

Default sentinel scope:
1. families: `cell1`, `iii1` (optional `z2c` only if review requires tie-break).
2. anchors: `anchor_a`, `anchor_b`.
3. reruns: `n=2`.
4. protocol: same hash-parity flow as `A2`.

Required minimal outputs:
1. admissibility map (`hash-ready/missing-hash`) for sentinel cells.
2. strict split-entry map (`2/2`, `1/2`, `0/2`, `NA`) for sentinel cells.
3. regularization-signature table (`detK_floor_hit_frac`, `detK_clamp_hit_frac`, `eig_shift_rel_mean`).
4. one decision note: `boundary_informative` vs `regularization_dominant`.

Interpretation rule:
- `A2ext` is a scout for boundary discovery, not a replacement grid for `A2`.

Activation condition:
1. complete `A2` core synthesis first,
2. activate only if unresolved question remains about coupling-scale boundary behavior,
3. stop expansion if sentinel outcomes are dominated by regularization-floor signatures rather than stable class shifts.

### 17.14 A2 prepare sweep completion record (2026-04-06)

Status:
- `24F-A2 prepare_status=complete_v1`.
- `24F-A2 executehash_mapping_status=complete_v1`.
- `24F-A2 execute_status=pending_nonemptyhash_only`.

Execution anchors:
1. dispatch lineage:
   - `outputs/p22/S24f-a2-prepare-dispatch-2026-04-04-r1/logs/dispatch_summary.tsv`
2. per-cell prepare roots:
   - `outputs/p22/S24f-a2-prepare-<cell_slug>-1000steps-2026-04-04-r1`
3. consolidated review artifact:
   - `outputs/p22/S24f-a2-prepare-consolidated-2026-04-06-r1/reports/p24f_a2_prepare_consolidated_review_v1.json`
4. regenerated executehash maps/configs:
   - `outputs/p22/S24f-a2-prepare-<cell_slug>-1000steps-2026-04-04-r1/reports/p24f_a2_prepare_hash_map_<cell_slug>_v1.json`
   - `experiments/configs/p24f_a2_execute_<cell_slug>_v1.json`

Consolidated prepare totals:
1. prepare cells complete: `27/27`.
2. prepare lanes complete: `216/216`.
3. basic pass count: `216/216`.
4. nonzero return codes: `0`.
5. hash lanes total: `216`.
6. non-empty hash lanes: `148`.
7. missing-hash lanes: `68`.

Hash-readiness by anchor:
1. `anchor_a`: `54/72`.
2. `anchor_b`: `46/72`.
3. `anchor_c`: `48/72`.

Hash-readiness by family (overall):
1. `cell1`: `54/54`.
2. `iii1`: `52/54`.
3. `z2c`: `42/54`.
4. canonical `s6`: `0/54`.

Interim interpretation lock:
1. `cell1` remains fully execute-admissible across the full A2 prepare grid.
2. canonical `s6` remains a persistent admissibility holdout under all A2 couplings.
3. `iii1` is near-robust with sparse admissibility dropouts.
4. `z2c` remains the primary conditional/fragile lane under coupling variation.
5. this record is prepare/admissibility evidence only; no topology or promotion inference is authorized.

Immediate next action:
1. materialize non-empty-hash lane-selective execute configs from `p24f_a2_execute_<cell_slug>_v1.json`,
2. run A2 execute on selected lanes only,
3. then evaluate `A2-G1..G3` using admissibility + strict split-entry class shifts.

### 17.15 A1↔A2 prepare-side geometry-and-pressure delta map record (2026-04-06)

Status:
- `24F-A2 prepare_delta_map_status=complete_v1`.
- `24F-A2 prepare_delta_map_scope=pre_execute_companion_view`.

Primary artifact anchors:
1. JSON:
   - `outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1/reports/p24f_a2_a1_prepare_delta_map_v1.json`
2. Markdown summary:
   - `outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1/reports/p24f_a2_a1_prepare_delta_map_v1.md`
3. generator script:
   - `experiments/scripts/p24f_a2_a1_prepare_delta_map.py`

Coverage:
1. paired baseline runs loaded: `24` (`A1` matched anchors only).
2. A2 runs loaded: `216`.
3. paired run deltas: `216`.
4. paired cell-family rows: `108` (`3 anchors x 9 coupling cells x 4 families`).

Decision-note distribution (heuristic companion classifier):
1. `boundary_informative`: `78`.
2. `null`: `30`.
3. `regularization_dominant`: `0`.

Admissibility-delta highlights (`A2` minus matched `A1` baseline):
1. `cell1`:
   - `anchor_a: 18 -> 18`
   - `anchor_b: 18 -> 18`
   - `anchor_c: 18 -> 18`
   - no aggregate admissibility loss.
2. `iii1`:
   - `anchor_a: 18 -> 18`
   - `anchor_b: 18 -> 18`
   - `anchor_c: 18 -> 16` (net `-2`).
3. `z2c`:
   - `anchor_a: 18 -> 18`
   - `anchor_b: 18 -> 10` (net `-8`)
   - `anchor_c: 18 -> 14` (net `-4`).
4. canonical `s6`:
   - `anchor_a: 0 -> 0`
   - `anchor_b: 0 -> 0`
   - `anchor_c: 0 -> 0`
   - persistent admissibility holdout.

Interpretation lock:
1. this map is a prepare-side companion view for geometry/pressure deltas, not an execute outcome replacement.
2. `regularization_dominant=0` in this companion pass means no cell-family row met the current heuristic threshold for regularization-dominant interpretation.
3. no topology claim is authorized from this map.

Detailed interpretation addendum (2026-04-07):

Three-way distinction supported by the delta map:
1. stable admissibility with geometric/coupling drift.
2. stable inadmissibility with little/mixed drift.
3. boundary-sensitive admissibility loss.

Family-level read:
1. `cell1`:
   - stable-admissible across all anchors (`18 -> 18` per anchor aggregate),
   - with bounded prepare-side geometry/coupling drift in multiple cells.
2. canonical `s6`:
   - stable-inadmissible holdout (`0 -> 0` at all anchors),
   - no admissibility approach under current A2 coupling grid.
3. `iii1`:
   - broadly stable admissibility at `anchor_a` and `anchor_b`,
   - narrow boundary contact at `anchor_c` (`18 -> 16`) concentrated in one coupling cell (`anchorc_xi040_z100`).
4. `z2c`:
   - principal boundary-sensitive fragile family,
   - admissibility losses at `anchor_b` (`18 -> 10`) and `anchor_c` (`18 -> 14`),
   - no aggregate loss at `anchor_a` (`18 -> 18`).

Anchor-level read:
1. `anchor_a`:
   - admissibility classes are largely preserved while prepare geometry/coupling deltas remain detectable.
2. `anchor_b`:
   - strongest boundary regime in this map, dominated by `z2c` admissibility loss.
3. `anchor_c`:
   - intermediate boundary regime with `z2c` loss and a smaller `iii1` loss.

Mechanistic read (provisional, prepare-side only):
1. informative shifts are predominantly morphology/coupling reorganization effects, not regularization-floor artifacts.
2. regularization signatures (`detK_clamp_hit_frac`, `detK_used_floor_frac`, `eig_shift_rel_mean`) remain effectively near-zero across highlighted rows.
3. dominant deltas co-occur with changes in morphology/coupling proxies (`C_mass`, `Rg_C`, `p2r_C`, `Hn_C`, `gradC_rms`, `T_rb_rms`, `rb_vs_grad`).

Execute-phase implications:
1. `cell1`: test whether stable admissibility + drift materially changes split-semantic expression class.
2. `iii1`: test whether mostly stable prepare admissibility still masks expression sensitivity at `anchor_c`.
3. `z2c`: test whether prepare-side admissibility loss predicts execute-side expression suppression.
4. canonical `s6`: maintain as holdout unless a later mechanism family changes admissibility.
5. `A2ext` justification should prioritize unresolved boundary geometry around `z2c` and the `anchor_c` `iii1` edge case, not `cell1`/`s6`.

Next action dependency:
1. proceed with non-empty-hash execute selection for A2 using tranche activation order in `17.17`,
2. `17.7B` structural-observables companion outputs are materialized in `17.16`,
3. then use execute-side class shifts plus `17.7A/17.7B` prepare companions to resolve `A2-G1..G4`.

### 17.16 17.7B structural observables record (2026-04-07)

Status:
- `24F-A2-17.7B execution_status=complete_v1`.
- `24F-A2-17.7B scope=prepare_side_mechanistic_companion_only`.

Primary artifact anchors:
1. JSON:
   - `outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.json`
2. Markdown summary:
   - `outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.md`
3. generator script:
   - `experiments/scripts/p24f_a2_a1_prepare_structural_observables.py`

Coverage:
1. `A1` runs loaded: `24`.
2. `A2` runs loaded: `216`.
3. paired run rows: `216`.
4. paired cell-family rows: `108`.
5. family-anchor summary rows: `12`.

Fail-closed availability surface:
1. snapshot-dependent fields are explicitly emitted as `not_available`.
2. reason: prepare runs contain no field snapshots (`field_dump_path` absent/null in source summaries).

Decision-note distribution (`per_cell_summary`):
1. `geometry_reorganized_no_admissibility_shift`: `86/108`.
2. `boundary_informative`: `7/108`.
3. `null`: `15/108`.
4. `regularization_dominant`: `0/108`.

Boundary-contact rows (admissibility-loss cells):
1. `anchor_b / z2c`:
   - `xi040_z150`, `xi070_z150`, `xi100_z150`, `xi100_z200` (each `delta_non_empty_count=-2`).
2. `anchor_c / iii1`:
   - `xi040_z100` (`delta_non_empty_count=-2`).
3. `anchor_c / z2c`:
   - `xi070_z100`, `xi100_z200` (each `delta_non_empty_count=-2`).

Family-anchor highlights:
1. `cell1`:
   - remains class-preserved (`18->18`) at all anchors,
   - dominant note `geometry_reorganized_no_admissibility_shift`.
2. canonical `s6`:
   - remains holdout (`0->0`) at all anchors,
   - dominant note `geometry_reorganized_no_admissibility_shift` with moderate coupling reorganization proxy.
3. `iii1`:
   - class-preserved at `anchor_a` and `anchor_b`,
   - boundary-contact at `anchor_c` (`18->16`, dominant `boundary_informative`).
4. `z2c`:
   - class-preserved at `anchor_a`,
   - boundary-contact at `anchor_b` (`18->10`) and `anchor_c` (`18->14`), dominant `boundary_informative`.

Minimal audit panel (`minimal_audit_pack`):
1. `A1` baseline exemplar: `anchora/cell1`.
2. `A2` stable-admissible drift exemplar: `anchorb/cell1/xi040_z200`.
3. `A2` boundary-loss exemplar: `anchorb/z2c/xi040_z150`.

Gate check (`A2-G4`):
1. structural-observables matrix with paired `A2-A1(anchor)` deltas: `pass`.
2. family-anchor summary for `cell1`, canonical `s6`, `iii1`, `z2c`: `pass`.
3. exemplar panel (`A1 baseline`, `A2 stable drift`, `A2 boundary loss`): `pass`.
4. unresolved snapshot-dependent fields labeled `not_available`: `pass`.
5. `A2-G4 overall_status=pass`.

Interpretation lock:
1. this record is prepare-side mechanistic companion evidence only.
2. no execute/topology promotion inference is authorized from this record alone.

Detailed interpretation addendum (2026-04-07):

Central distinction strengthened by `17.7B`:
1. class-preserving geometry/coupling reorganization.
2. admissibility boundary contact.

Family-level mechanistic read:
1. `cell1`:
   - robust and reorganizing rather than boundary-touching,
   - `18->18` at `anchor_a/anchor_b/anchor_c`,
   - dominant `geometry_reorganized_no_admissibility_shift` with high reproducibility.
2. `iii1`:
   - mostly class-preserved under reorganization,
   - single edge boundary contact at `anchor_c` (`18->16`, one boundary-informative cell vs seven class-preserving reorganization cells).
3. `z2c`:
   - principal boundary-sensitive family,
   - reproducible boundary contact at `anchor_b` (`18->10`) and `anchor_c` (`18->14`),
   - evidence indicates boundary crossing under reorganized prepare state rather than noisy collapse.
4. canonical `s6`:
   - persistent holdout (`0->0`) across anchors,
   - not frozen/inert: moderate coupling-side reorganization is present but insufficient to enter admissibility.

Mechanistic implications from available observables:
1. regularization-dominant interpretation remains unsupported (`regularization_dominant=0/108`; near-zero regularization-pressure scores in exemplars).
2. decisive shifts are better explained by coupling/support reweighting under stable reproducibility than by gross morphology destruction.
3. high `coupling_support_alignment` reorganization often co-exists with low support-shape drift and stable class in `cell1`/most `iii1`, while `z2c` converts similar reorganization into boundary contact under specific anchors.
4. proxy evidence indicates strong readback-vs-gradient rebalance (`rb_vs_grad` family) can occur without mandatory class shift.

Execute-facing interpretation (from prepare-side only):
1. `cell1`/`iii1` class-preserved reorganization rows are the clean set for testing expression sensitivity without prepare admissibility confound.
2. `z2c` boundary-contact rows are the clean set for testing whether prepare-side boundary contact predicts expression suppression.
3. canonical `s6` remains holdout control unless a later mechanism family changes admissibility entry.

Explicit limitation:
1. snapshot-dependent ring/seam/connectivity/tensor layers remain `not_available` in this pass.
2. therefore, `17.7B` is a proxy-plus-dynamics mechanistic advance, not direct field-shape topology evidence.

### 17.17 A2 execute stratification block (mechanistic tranches, v1)

Status:
- `24F-A2 execute_stratification_status=implemented_v1`.
- `24F-A2 execute_stratification_basis=17.14_17.15_17.16`.

Purpose:
- run A2 execute lanes as a stratified mechanistic test set rather than one flat non-empty-hash pool, so each tranche answers a distinct question class.

Scope lock:
1. execute eligibility remains `non-empty-hash` only.
2. tranche assignment is based on prepare-side classing from `17.7A/17.7B`.
3. no tranche implies promotion by itself.
4. canonical `s6` remains out of A2 execute (no non-empty-hash lanes in current A2 prepare set).

Tranche definitions:
1. `T1` stable-class preserved controls:
   - inclusion: `cell1` lanes and class-preserved `iii1` lanes with dominant `geometry_reorganized_no_admissibility_shift`.
   - explicit exclusion: `iii1 anchor_c` boundary-contact edge row (`anchorc_xi040_z100`) is excluded from `T1` and reserved for `T3`.
   - question: does class-preserved prepare reorganization materially change split-semantic expression?
2. `T2` boundary-contact fragile lanes:
   - inclusion: `z2c` rows with boundary-contact signatures (`anchor_b`, `anchor_c`).
   - question: does prepare-side boundary contact predict execute suppression/degradation?
3. `T3` narrow edge-case probes:
   - inclusion: `iii1` `anchor_c` boundary-contact neighborhood (`anchorc_xi040_z100` + nearest comparators).
   - question: is this a narrow expression boundary or prepare-only edge case?
4. `T4` anchor-contrast exemplars:
   - inclusion: same family + same coupling cell across `anchor_a/anchor_b/anchor_c` where execute-eligible.
   - assignment rule: `T4` is an analytic overlay by default (reuses already executed lanes from primary tranches); if disjoint execution is chosen, rows still keep one primary tranche assignment plus `t4_overlay=true`.
   - question: does execute behavior track anchor-family prepare differences?
5. `T5` remainder completion:
   - inclusion: all remaining non-empty-hash lanes not consumed by `T1-T4`.
   - question: complete coverage after tranche-specific interpretation baselines are established.

Minimum tranche size rule (v1 provisional floor):
1. `T1`:
   - at least one `cell1` lane per anchor (`anchor_a`, `anchor_b`, `anchor_c`) plus one stable `iii1` lane per anchor where eligible.
2. `T2`:
   - include all boundary-contact `z2c` lanes from current map by default; if reduced, minimum is one boundary-contact lane per affected anchor (`anchor_b`, `anchor_c`) with explicit reason.
3. `T3`:
   - include `iii1 anchorc_xi040_z100` and at least two nearest `anchor_c` comparators.
4. `T4`:
   - at least one family-fixed coupling tuple with anchor triplet coverage (`a/b/c`) for `cell1`, and one for `z2c` where execute-eligible.
5. `T5`:
   - all remaining eligible lanes after `T1-T4` completion.

Activation order (locked):
1. `T1` control tranche.
2. `T2` fragility tranche.
3. `T3` edge-case tranche.
4. review checkpoint (`A2-E3`) before broader fill-out.
5. `T4` anchor-contrast tranche.
6. `T5` remainder tranche.

Per-tranche required outputs:
1. strict split-entry surface (`2/2`, `1/2`, `0/2`, `NA`).
2. execute-side class shift table vs matched `A1` and A2-prepare tranche label.
3. tranche interpretation note:
   - `class_preserved_expression_stable`,
   - `class_preserved_expression_shifted`,
   - `boundary_contact_expression_suppressed`,
   - `boundary_contact_expression_not_suppressed`,
   - `mixed`.
4. retained negatives/nulls.

Execute stratification checks:
1. `A2-E0` tranche assignment completeness:
   - all non-empty-hash lanes assigned to exactly one primary tranche (`T1`,`T2`,`T3`,`T5`);
   - `T4` recorded as overlay tag (`t4_overlay`) or disjoint execution mode, with no ambiguity in primary assignment.
2. `A2-E1` early control readout:
   - `T1` yields class-preserved expression baseline before fragility interpretation.
3. `A2-E2` fragility readout:
   - `T2` is evaluated separately from controls with explicit suppression/not-suppressed outcome.
4. `A2-E3` edge review checkpoint:
   - `T3` edge-case outcome is recorded before `T4/T5` expansion.
5. `A2-E4` full completion:
   - `T4/T5` complete with retained negative/null coverage.

Interpretation rule:
1. execute should be interpreted by tranche role first, then by per-lane outcome.
2. flat aggregate execute rates are secondary and must not replace tranche-level interpretation.

Operational note:
1. schedule by mechanistic tranche first, then pack each tranche into GPU-safe batches.
2. this block supersedes flat-lane ordering for A2 execute continuation.

### 17.17A A2-T1 anchor_a execution closeout note (reconstructed reports)

Status:
- `24F-A2-T1 anchor_a execution_status=complete`.
- `24F-A2-T1 anchor_a report_status=reconstructed_from_r1_plus_resume`.

Execution provenance:
1. primary run root:
   - `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1`
   - case execution completed partially (`28/36`) before runner-level report emission.
2. resume root:
   - `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1-resume-missing8-r1`
   - remaining `8/8` lanes completed with reports.
3. combined completion:
   - `36/36` expected `T1-anchora` lanes completed.
   - four lanes in primary root had missing per-case `.log` files but had completed workdirs/telemetry; reconstruction used telemetry fallback matching by (`appendix_c_split_expected_prepare_hash`, `appendix_c_split_packet_id`).

Reconstruction procedure:
1. tool:
   - `experiments/scripts/p24f_reconstruct_custom_family_reports.py`.
2. inputs:
   - case config: `experiments/configs/p24f_a2_execute_t1_anchora_v1.json`
   - source roots:
     - primary `r1`
     - resume `r1-resume-missing8-r1`.
3. outputs written to primary root:
   - `reports/p22_j7_custom_family_source_summary_v1.json`
   - `reports/p22_j7_custom_family_source_summary_v1.md`
   - `reports/p22_j7_conservation_observer_closure_rows_v1.json`
   - `p22_root_manifest_v1.json`.

Result lock:
1. `reconstructed_cases=36`
2. `all_pass=true`
3. reconstruction is data-conservative (no rerun, no synthetic stage semantics); it rebuilds report surfaces from existing logs/telemetry only.

Tranche-local interpretation (`anchor_a`, provisional):
1. `T1` already rejects a naive rule:
   - `prepare class-preserved` does not imply `execute expression-stable`.
2. under `anchor_a`:
   - `cell1_baseline` carries a broad but structured positive execute surface (`5/9` cells at `2/2`, `4/9` at `0/2`);
   - `iii1_bridge` is mostly suppressed with one narrow positive island (`xi100,z100=2/2`).
3. execute-side mean activity separation is large (`feedback_active_fraction`):
   - `cell1 ≈ 0.528889`,
   - `iii1 ≈ 0.096667`.
4. implication:
   - prepare-side viability/class preservation and execute-side expression competence are related but non-equivalent layers.

Boundary note:
1. this is a tranche-local `anchor_a` signal only.
2. cross-anchor synthesis remains blocked until `T1-anchor_b` and `T1-anchor_c` completion.

### 17.17B A2-T1 anchor_b analysis + two-anchor provisional read

Status:
- `24F-A2-T1 anchor_b analysis_status=recorded`.
- `24F-A2-T1 two_anchor_read_status=provisional_pending_anchor_c`.

Anchor_b execute snapshot:
1. coverage:
   - `cases=36`, `rows=36`, `all_pass=true`.
2. strict split-entry map:
   - `cell1_baseline`: `4/9` cells `2/2`, `5/9` cells `0/2`.
   - `iii1_bridge`: `0/9` cells `2/2`, `9/9` cells `0/2`.
3. execute activity separation:
   - `cell1 feedback_active_fraction ≈ 0.424444`
   - `iii1 feedback_active_fraction = 0.0`

Anchor shift (`anchor_a -> anchor_b`) snapshot:
1. transition counts across matched `T1` cells:
   - `2/2 -> 0/2`: `4`
   - `0/2 -> 2/2`: `2`
   - `2/2 -> 2/2`: `2`
   - `0/2 -> 0/2`: `10`
2. decisive `iii1` transition:
   - `xi100,z100`: `2/2 -> 0/2`.

Two-anchor provisional interpretation (non-final):
1. prepare/execute separation is replicated:
   - `prepare class-preserved` is insufficient to predict `execute expression` stability.
2. `cell1` behaves as an anchor-robust but region-shifting execute carrier:
   - nontrivial positive manifold under both anchors (`5/9` at `anchor_a`, `4/9` at `anchor_b`), with different positive cells.
3. `iii1` behaves as anchor-sensitive and narrow:
   - one positive island at `anchor_a`, full suppression at `anchor_b`.
4. implication:
   - anchor family appears to redistribute where execute competence exists in the coupling plane, not merely scale intensity uniformly.

Boundary lock:
1. this is a bounded two-anchor read only (`a+b`).
2. final cross-anchor synthesis remains blocked until `anchor_c` completion.
3. no tranche or family is promoted by this note.

### 17.17C A2-T1 anchor_c completion + cross-anchor (`a+b+c`) synthesis (common-key set)

Status:
- `24F-A2-T1 anchor_c execution_status=complete`.
- `24F-A2-T1 full_crossanchor_read_status=implemented_on_common_key_set`.

Anchor_c execute snapshot:
1. coverage:
   - `cases=34`, `rows=34`, `all_pass=true`.
2. strict split-entry map:
   - `cell1_baseline`: `4/9` cells `2/2`, `5/9` cells `0/2`.
   - `iii1_bridge`: `0/8` cells `2/2`, `8/8` cells `0/2`.
3. execute activity separation:
   - `cell1 feedback_active_fraction ≈ 0.424444`
   - `iii1 feedback_active_fraction = 0.0`
4. expected `T1` exclusion is preserved:
   - `iii1_bridge xi040,z100` is excluded in `anchor_c` (`T3` reserved), so `anchor_c` has `34` lanes instead of `36`.

Cross-anchor synthesis basis:
1. synthesis set uses common `T1` keys present in all three anchors (`anchor_a`,`anchor_b`,`anchor_c`):
   - `common_keys=17`.
2. one key is excluded from common synthesis because of `T3` reservation:
   - `missing_in_anchor_c=[(iii1_bridge, xi040, z100)]`.

Cross-anchor transition patterns (common keys):
1. triplet counts (`anchor_a`, `anchor_b`, `anchor_c`):
   - `('0/2','0/2','0/2')`: `7`
   - `('0/2','0/2','2/2')`: `2`
   - `('0/2','2/2','2/2')`: `2`
   - `('2/2','0/2','0/2')`: `4`
   - `('2/2','2/2','0/2')`: `2`
2. family split:
   - `cell1_baseline` shows all nontrivial anchor redistribution patterns (no single fixed positive island across all anchors).
   - `iii1_bridge` is predominantly `('0/2','0/2','0/2')` with one `('2/2','0/2','0/2')` key.

Final `T1` cross-anchor interpretation (bounded to current tranche):
1. prepare/execute separation is now established across three anchors:
   - `prepare class-preserved` does not determine execute-expression competence.
2. `cell1` behaves as an anchor-robust but region-redistributing execute carrier:
   - nontrivial positives in each anchor, with anchor-dependent location of the positive subregion.
3. `iii1` behaves as anchor-sensitive and execute-narrow:
   - one positive island only at `anchor_a`, suppressed at `anchor_b` and `anchor_c` on the common-key set.
4. anchor family is acting as a selector/redistributor of execute-competent coupling subregions rather than a uniform gain knob.

Boundary lock:
1. this synthesis is `T1`-bounded and split-semantic/expression scoped.
2. no topology claim is made here.
3. `T3` edge case remains out-of-scope for this common-key synthesis and must be handled in `T3` tranche analysis.

### 17.17D T1 closeout interpretation lock (cross-anchor, bounded)

Status:
- `24F-A2-T1 interpretation_lock_status=implemented`.
- `24F-A2-T1 interpretation_scope=split_semantic_execute_competence_non_topological`.

Core finding (locked sentence):
1. prepare class preservation is not sufficient for execute expression competence, and anchor family redistributes execute-competent subregions rather than acting as a uniform gain knob.

Completed `T1` interpretation:
1. `cell1` is anchor-robust but region-redistributing:
   - `anchor_a`: `5/9` cells `2/2`;
   - `anchor_b`: `4/9` cells `2/2`;
   - `anchor_c`: `4/9` cells `2/2`.
2. `cell1` transition triplets on common keys show redistribution rather than flat persistence or flat suppression:
   - `('0/2','2/2','2/2')`,
   - `('2/2','0/2','0/2')`,
   - `('2/2','2/2','0/2')`.
3. `iii1` is execute-narrow and anchor-sensitive on current `T1` evidence:
   - one positive island under `anchor_a`,
   - full suppression under `anchor_b`,
   - full suppression under `anchor_c` on common-key basis.
4. this yields a three-layer interpretation for current RC behavior:
   - prepare viability;
   - prepare reorganization;
   - execute expression competence.
5. `T1` is the first cross-anchor execute result where Layer-C (execute competence) is explicitly non-reducible to Layer-A/B (prepare viability/reorganization).
6. anchor family is interpreted as a structural selector/redistributor of execute-competent coupling subregions, not a scalar permissiveness knob.

Bounded long-range implication (non-promotional):
1. families that remain viable and preserve nontrivial execute competence across anchors, even with region shifts, are higher-value candidates for continued RC organism-like search discipline than families with narrow anchor-local competence only.
2. this is a discovery-management interpretation only and does not imply stage promotion by itself.

`T2` positioning from `T1` closeout:
1. `T1` answered: what happens under class-preserved prepare rows.
2. `T2` is now the direct contrast tranche: what happens when prepare-side rows already carry boundary-contact fragility signatures.

### 17.17E A2-T2 anchor_b + anchor_c execution closeout (boundary-contact contrast tranche)

Status:
- `24F-A2-T2 anchor_b execution_status=complete`.
- `24F-A2-T2 anchor_c execution_status=complete`.
- `24F-A2-T2 contrast_read_status=implemented`.

Coverage:
1. `T2-anchor_b`:
   - source-summary `cases=8`, closure rows `rows=8`, `all_pass=true`;
   - base lanes (`2 reruns each`) = `4`.
2. `T2-anchor_c`:
   - source-summary `cases=12`, closure rows `rows=12`, `all_pass=true`;
   - base lanes (`2 reruns each`) = `6`.
3. combined `T2` base-lane coverage:
   - total base lanes `10`,
   - total reruns `20`,
   - rerun-pair completeness `pass`.

Strict split-entry map (`2/2`,`1/2`,`0/2`) - `T2`:
1. `anchor_b` (`z2c` boundary-contact subset):
   - `xi040`: `z100=0/2`, `z200=0/2`;
   - `xi070`: `z100=0/2`, `z200=0/2`.
2. `anchor_c` (`z2c` boundary-contact subset):
   - `xi040`: `z100=0/2`, `z150=0/2`, `z200=0/2`;
   - `xi070`: `z150=0/2`, `z200=0/2`;
   - `xi100`: `z150=0/2`.
3. aggregate `T2` strict outcome:
   - `2/2: 0/10`,
   - `1/2: 0/10`,
   - `0/2: 10/10`.

Execute-surface summary (`T2`):
1. `split_executed_count`:
   - all reruns `=0`.
2. `feedback_active_fraction`:
   - all reruns `=0.0`,
   - all base-lane means `=0.0`.

Bounded `T2` interpretation lock:
1. `T2` confirms strong suppression in the boundary-contact `z2c` tranche under current `A2` execution conditions.
2. this is a contrast result against `T1` class-preserved rows:
   - `T1` showed nontrivial carrier behavior (`cell1`) and anchor-sensitive narrow behavior (`iii1`);
   - `T2` shows uniform suppression on boundary-contact rows.
3. current `A2` evidence supports:
   - boundary-contact prepare signature -> high-probability execute suppression (within current `z2c` tranche scope).
4. interpretation is tranche-bounded and non-topological:
   - no topology-transition claim is made from this tranche.

Operational consequence:
1. `A2-E2` (fragility readout) is satisfied with explicit suppression outcome in `T2`.
2. `T3` remains the next required tranche for edge-case isolation before broader fill-out.

### 17.17F T2 detailed interpretation addendum (contrast strength + predictive bridge)

Status:
- `24F-A2-T2 detailed_interpretation_status=recorded`.
- `24F-A2-T2 interpretation_scope=tranche_bounded_split_semantic_execute`.

Detailed interpretation lock:
1. `T2` delivers the intended fragility-side contrast to `T1` with strong tranche-level clarity:
   - strict map: `10/10` base lanes are `0/2`;
   - reruns: `0/20` with `split_executed_count>0`;
   - execute surface: `feedback_active_fraction=0.0` everywhere.
2. this is stronger than an "on-average fragility" outcome:
   - the current `T2` boundary-contact subset is uniformly suppressed.
3. `T1`/`T2` contrast pair is now explicit:
   - `T1`: class-preserved prepare rows can still express nontrivial execute competence (family/anchor-selective);
   - `T2`: boundary-contact prepare rows in current `z2c` scope collapse to uniform execute suppression.
4. this is the first strong predictive bridge from prepare signature to execute behavior in `A2`:
   - within current tranche scope, boundary-contact prepare signature predicts execute suppression with high confidence.
5. all-zero execute surface reinforces the interpretation:
   - not only strict split-entry is negative, but feedback-active regime is absent across the tranche.
6. layered RC reading is sharpened:
   - Layer A: prepare viability;
   - Layer B: prepare reorganization;
   - Layer C: execute competence;
   - Layer C outcomes separate into broad carrier (`cell1` in `T1`), narrow carrier (`iii1` in `T1`), and boundary-contact suppressed rows (`z2c` in `T2`).
7. bounded paper-safe sentence:
   - completed `T2` yields uniform execute suppression across the current boundary-contact `z2c` subset; in bounded contrast to `T1`, this supports the interim `A2` read that boundary-contact fragility is a high-probability predictor of execute suppression within present `z2c` scope.

Program consequence:
1. `T3` remains the next required tranche to resolve the narrow `iii1@anchor_c` edge mechanism.
2. no `17.12`-like widening or topology promotion is authorized by `T2` alone.

### 17.17G A2-T3 edge-case tranche closeout (`iii1@anchor_c` neighborhood)

Status:
- `24F-A2-T3 execution_status=complete`.
- `24F-A2-T3 edge_review_status=recorded`.

Scope:
1. `T3` execution remains non-empty-hash only.
2. reserved edge row `iii1 anchor_c xi040,z100` is retained as `NA-context` because expected hash is empty in both reruns.
3. executed neighborhood comparators:
   - `iii1 anchor_c xi040,z150` (`r1/r2`);
   - `iii1 anchor_c xi070,z100` (`r1/r2`).

Coverage:
1. executed cases: `4` (`2` base lanes x `2` reruns).
2. source-summary checks: `all_pass=true`.
3. telemetry/run-summary completion:
   - all `4/4` telemetry streams reached `steps_total=1000`.

Strict split-entry outcome (`2/2`,`1/2`,`0/2`) - `T3`:
1. `xi040,z150`: `0/2`.
2. `xi070,z100`: `0/2`.
3. aggregate:
   - `2/2: 0/2`,
   - `1/2: 0/2`,
   - `0/2: 2/2`.

Execute-surface readout:
1. `split_executed_count=0` for all `4` reruns.
2. `feedback_active_fraction=0.0` for all `4` reruns.

Bounded `T3` interpretation lock:
1. in the current `iii1@anchor_c` neighborhood, nearest execute-eligible comparators are uniformly suppressed.
2. the reserved edge row itself remains non-executable (`NA`) due missing expected hash, so `T3` cannot directly classify edge-row execute behavior.
3. current bounded read:
   - no evidence that the local neighborhood around the reserved edge row carries execute competence under present `A2` conditions.
4. interpretation remains tranche-bounded, split-semantic execute scope only (non-topological, non-promotional).

Checkpoint consequence:
1. `A2-E3` edge review checkpoint is satisfied:
   - `T3` edge-case outcome is explicitly recorded before `T4/T5`.
2. next step remains `T4` (anchor-contrast overlay/disjoint as configured), then `T5` remainder completion.

### 17.17H T3 detailed interpretation addendum (edge-row `NA` + dark neighborhood)

Status:
- `24F-A2-T3 detailed_interpretation_status=recorded`.
- `24F-A2-T3 interpretation_scope=tranche_bounded_split_semantic_execute`.

Detailed interpretation lock:
1. `T3` preserves two distinct facts without conflation:
   - reserved edge row `iii1 anchor_c xi040,z100` is non-executable under current `A2` hash rules (`NA-context`);
   - nearest execute-eligible neighborhood is uniformly suppressed.
2. direct edge-row execute darkness is not claimed.
3. neighborhood read is explicit:
   - `xi040,z150=0/2`,
   - `xi070,z100=0/2`,
   - `split_executed_count=0` and `feedback_active_fraction=0.0` in all reruns.
4. bounded implication:
   - current `A2` evidence provides no support for a local execute-competent pocket around the reserved edge row.
5. this sharpens current `iii1` reading:
   - execute-positive island remains observed only at `anchor_a` in current tranche evidence;
   - `anchor_b` and tested `anchor_c` neighborhood are dark.
6. checkpoint value:
   - `A2-E3` is not only procedural; it resolves the edge-neighborhood ambiguity before `T4/T5`.

Bounded paper-safe sentence:
1. `T3` does not directly classify the reserved `iii1@anchor_c xi040,z100` edge row because it remains non-executable (`NA-context`) under `A2` hash rules; however, the nearest execute-eligible neighborhood is uniformly suppressed, so current `A2` evidence provides no support for a local execute-competent island around that edge row.

### 17.17I A2-T4 anchor-contrast overlay closeout

Status:
- `24F-A2-T4 mode=overlay_reuse_existing_primary_tranches`.
- `24F-A2-T4 closeout_status=complete`.
- `24F-A2-T4 report_status=materialized`.

Primary artifact:
- `outputs/p22/S24f-a2-execute-t4-overlay-2026-04-07-r1/reports/p24f_a2_t4_anchor_contrast_overlay_v1.json`.
- `outputs/p22/S24f-a2-execute-t4-overlay-2026-04-07-r1/reports/p24f_a2_t4_anchor_contrast_overlay_v1.md`.

Coverage summary (`T4` overlay):
1. `cell1` anchor-triplet map (`a/b/c`) on common execute tuples:
   - `9` tuple rows with full triplet coverage.
2. `z2c` execute-eligible anchor pairs (`b/c`):
   - `3` tuple rows (`anchor_a` marked `NA_not_execute_eligible_in_current_tranches`).
3. `iii1` edge-neighborhood context carried forward from `T3`:
   - `2` comparator rows (`xi040,z150`, `xi070,z100`) plus `2` edge-context NA rows (`xi040,z100`).

Minimum-floor exemplars (from report):
1. `cell1` exemplar tuple:
   - `xi040,z150`: strict triplet `('0/2','2/2','2/2')`.
2. `z2c` execute-eligible exemplar tuple:
   - `xi040,z200`: strict pair `('0/2','0/2')`, `anchor_a=NA_not_execute_eligible_in_current_tranches`.

Overlay interpretation lock (`T4`):
1. anchor family behaves as a selector/redistributor for `cell1` execute competence on fixed coupling tuples (triplet map is non-uniform and not scalar-gain-like).
2. `z2c` execute-eligible anchor pairs remain uniformly suppressed in current overlay basis.
3. `T4` preserves `T3` edge-row NA discipline:
   - edge row remains context-only, not overcalled as executed dark.

Checkpoint consequence:
1. `T4` tranche requirement is satisfied in overlay mode with explicit primary-tranche reuse.
2. `A2-E4` remains pending until `T5` remainder completion.

### 17.17J A2-T5 remainder tranche closeout + `A2-E4` completion

Status:
- `24F-A2-T5 execution_status=complete`.
- `24F-A2-A2E4_status=pass`.
- `24F-A2 execute_tranche_sequence_status=T1_T2_T3_T4_T5_complete`.

Execution roots:
1. `anchor_a`:
   - `outputs/p22/S24f-a2-execute-t5-anchora-1000steps-2026-04-07-r1`.
2. `anchor_b`:
   - `outputs/p22/S24f-a2-execute-t5-anchorb-1000steps-2026-04-07-r1`.
3. `anchor_c`:
   - `outputs/p22/S24f-a2-execute-t5-anchorc-1000steps-2026-04-07-r1`.

Coverage summary (`T5`):
1. executed cases:
   - `anchor_a=18`,
   - `anchor_b=2`,
   - `anchor_c=2`,
   - total `22`.
2. closure rows:
   - total rows `22` (`11` base lanes x `2` reruns).
3. source-summary checks:
   - `all_pass=true` on all three anchor roots.

Strict split-entry outcome (`2/2`,`1/2`,`0/2`) - `T5`:
1. aggregate base-lane counts:
   - `2/2: 0/11`,
   - `1/2: 0/11`,
   - `0/2: 11/11`.
2. family/anchor composition:
   - all `T5` base lanes are `z2c_negative`,
   - `anchor_a=9` base lanes,
   - `anchor_b=1` base lane (`xi100,z100`),
   - `anchor_c=1` base lane (`xi100,z100`).

Execute-surface readout (`T5`):
1. `split_executed_count=0` for all `22` reruns.
2. `feedback_active_fraction=0.0` for all `22` reruns.

Bounded interpretation lock (`T5`):
1. remainder completion does not introduce hidden positives:
   - all remaining execute-eligible `z2c` lanes are uniformly dark.
2. this is consistent with `T2` fragility suppression and extends suppression coverage to the full remaining `z2c` pool.
3. interpretation remains tranche-bounded and non-topological.

`A2-E4` completion note:
1. `T4` overlay and `T5` remainder are both complete with retained negative/null coverage.
2. `A2-E4` is therefore satisfied.

### 17.18 A2 consolidated synthesis and closeout

Status:
- `24F-A2 consolidated_closeout_status=complete`.
- `24F-A2 overall_status=pass`.

Consolidated execution basis:
1. prepare phase (`17.14`):
   - `prepare_lanes=216`,
   - `pass_basic=216`,
   - `hash_non_empty=148`,
   - `hash_missing=68`.
2. prepare companion phases:
   - `17.15` delta map complete,
   - `17.16` structural-observables companion complete (`A2-G4=pass`).
3. execute phase (`17.17A..17.17J`):
   - unique eligible case-row coverage from primary tranche execution (`T1+T2+T5`) = `148/148`,
   - deduplicated base lanes covered = `74` (all with `2` reruns),
   - supplemental `T3` edge-neighborhood probe rows = `4` (`2` base lanes) with reserved edge row retained as `NA-context`.

Consolidated strict split-entry map (deduplicated primary coverage):
1. `cell1_baseline`:
   - base lanes: `27`,
   - `2/2: 13`,
   - `0/2: 14`.
2. `iii1_bridge`:
   - base lanes: `26`,
   - `2/2: 1` (single anchor-`a`-localized island on primary deduplicated coverage),
   - `0/2: 25`.
3. `z2c_negative`:
   - base lanes: `21`,
   - `0/2: 21`.
4. canonical `s6`:
   - no execute-eligible lanes in `A2` (`prepare holdout`).

Consolidated interpretation lock:
1. `A2` confirms a non-uniform family response model:
   - `cell1` behaves as a broad-but-structured execute carrier with anchor redistribution,
   - `iii1` behaves as anchor-sensitive/narrow execute carrier (`anchor_a`-localized positive island),
   - `z2c` behaves as execute-suppressed family across current `A2` execute-eligible scope, with boundary-contact prepare signature retained as a high-confidence suppression predictor within that family scope,
   - canonical `s6` remains an admissibility-limited holdout.
2. boundary-contact prepare signature remains a high-confidence suppression predictor in current `z2c` scope (`T2`), consistent with full execute-scope suppression observed in `T5`.
3. reserved `iii1@anchor_c xi040,z100` edge row remains explicitly unresolved as direct execute row (`NA-context`), while nearest executable neighborhood is dark.
4. no topology claim is authorized by `A2` closeout.

Gate closeout matrix:
1. `A2-G0` validity gate: `pass` (`17.14`).
2. `A2-G1` class-shift gate: `pass` (`17.15`, `17.17` family-level execute class shifts).
3. `A2-G2` question-resolution gate: `pass` (multiple resolved questions from `T1/T2/T3` outcomes).
4. `A2-G3` batch success gate: `pass` (`A2-G0`, `A2-G2`, retained negatives/nulls).
5. `A2-G4` mechanistic-companion gate: `pass` (`17.16`).

Execute stratification check closeout:
1. `A2-E0` tranche assignment completeness:
   - `pass_with_declared_edge_exception`:
   - primary coverage of eligible pool is complete (`148/148`) via `T1+T2+T5`;
   - `T3` comparator rows intentionally reuse two `iii1@anchor_c` rows as edge-neighborhood probe support because reserved edge row is non-executable.
2. `A2-E1` early control readout: `pass` (`T1`).
3. `A2-E2` fragility readout: `pass` (`T2`).
4. `A2-E3` edge review checkpoint: `pass` (`T3`).
5. `A2-E4` full completion: `pass` (`T4` + `T5`).

Operational consequence:
1. `A2` is closed as a system-properties batch.
2. next program choice should be made at batch level (`A3 optional` vs `24F-B/C/D` activation), not by reopening `A2` tranche execution.

### 17.18A A2 detailed interpretation addendum (`T1..T5`)

Status:
- `24F-A2 interpretation_addendum_status=implemented`.
- scope remains bounded to prepare/execute split-semantic behavior (`no topology claim`).

Primary addendum result:
1. `T5` closes the last `z2c` ambiguity:
   - no hidden positive pocket exists in the remaining execute-eligible `z2c` pool.
2. therefore `z2c` is now interpreted at full observed execute-eligible scope, not only at `T2` boundary-contact subset scope.

Detailed interpretation lock:
1. `T5` confirms `T2` suppression is not a tranche-selection artifact:
   - `T2` showed boundary-contact `z2c` subset suppression,
   - `T5` showed all remaining execute-eligible `z2c` rows are also uniformly dark.
2. prior open branch question is resolved:
   - `z2c anchor_a` does not recover execute competence relative to `anchor_b/c` within current `A2` scope.
3. full `A2` execute interpretation now supports:
   - prepare class preservation is not sufficient for execute competence (`T1`),
   - anchor family acts as execute-competent subregion selector/redistributor, not scalar gain (`T1`,`T4`),
   - `cell1` is the only broad execute carrier observed in current `A2` scope,
   - `iii1` remains execute-narrow and anchor-sensitive with one anchor-`a`-localized positive island on primary deduplicated coverage,
   - full observed execute-eligible `z2c` pool is uniformly suppressed (`T2` + `T5`).
4. `A2` therefore closes the viability/competence gap explicitly:
   - RC variation does not only control prepare admissibility; it also controls whether viable families have execute competence and where that competence lies in tuple space.

Bounded conclusion sentence:
> The completed stratified A2 execute program (`T1..T5`) shows that prepare-side viability class does not determine execute-side split-semantic competence. `cell1` behaves as an anchor-robust but region-redistributing execute carrier; `iii1` is execute-narrow and anchor-sensitive with a single `anchor_a`-localized positive island in current primary coverage; and the full execute-eligible `z2c` pool observed in A2 is uniformly suppressed.

### 17.19 Post-A2 analysis backlog (trajectory/mechanism deepening)

Status:
- `24F-A2-post_analysis_status=planned`.
- role: extract high-value mechanistic reads from already completed `A2` artifacts before activating `B/C/D`.

Working transition:
1. move from row-level labels (`positive/dark`) to trajectory/system characterization.
2. keep interpretation bounded to current `A2` scope (`no topology promotion`).

High-value directions:
1. time-of-first-competence geometry:
   - first onset time of execute competence,
   - persistence span,
   - regime class (`early+sustained`, `late+brief`, `intermittent`).
   - why this matters:
     - strict `2/2` rows may still represent different regimes (fast-stable vs late-thin competence).
     - expected high value for separating robust vs marginal `cell1` positives and interpreting `iii1` island stability.
2. feedback-active temporal topology:
   - episode count, mean length, longest episode, first-onset step, gap structure.
   - why this matters:
     - `feedback_active_fraction` alone is compressive; episode structure separates continuous competence from burst/noise competence.
     - this is a critical execute-side quality read for cell-like stability interpretation.
3. prepare->execute paired deltas (same base lanes):
   - morphology/coupling deltas (`C_mass`, `Rg_C`, `p2r_C`, `Hn_C`, `gradC_rms`, `T_rb_rms`, `rb_vs_grad`),
   - timing/activation deltas.
   - why this matters:
     - quantifies the prepare/execute layer split row-by-row instead of only narrating it.
     - tests whether split-functional activation materially reshapes trajectory geometry/coupling balance.
4. within-`cell1` positive-vs-dark contrast:
   - fixed-family discrimination of execute competence without cross-family confound.
   - why this matters:
     - highest-value in-scope contrast because family identity is held fixed while competence changes.
     - supports anchor-specific and pooled analyses of competence signatures.
5. anchor-contrast on fixed tuples (continuous observables):
   - extend strict map (`T4`) into trajectory-level contrasts.
   - why this matters:
     - tests anchor as selector/redistributor mechanism on trajectories, not only binary strict maps.
6. `iii1` positive-island autopsy:
   - compare the single positive island against nearest dark neighbors and cross-anchor same tuple rows.
   - why this matters:
     - treats the current `iii1` island as a critical micro-regime case study.
     - isolates what differentiates narrow competence from neighboring suppression.
7. closure/conservation contrast by tranche:
   - compare `T1` positive/dark, `T2/T5` suppressed `z2c`, and `iii1` island.
   - why this matters:
     - checks whether competence separation is primarily geometry/coupling-driven or also closure/conservation-separated.
8. rerun symmetry quality beyond strict `2/2`:
   - measure within-pair quantitative similarity for timing/episodes/coupling balance.
   - why this matters:
     - distinguishes strongly reproducible competence from threshold-level repeatability.
9. `z2c` internal darkness stratification:
   - distinguish dead-flat dark rows vs near-threshold dark rows.
   - why this matters:
     - informs recovery vs abandonment decisions for later batches (`A3/B/C`) by identifying whether suppression is absolute or near-threshold.
10. `A2` regime atlas materialization:
   - classify each base lane into stable regime classes (`prepare holdout`, `viable+dark`, `narrow carrier`, `broad carrier`, `anchor-redistributed`, `boundary-contact suppressed`, `NA-context edge`).
   - why this matters:
     - turns tranche outputs into one compact lane-level map suitable for next-batch design decisions.
   - discipline lock:
     - atlas is descriptive-summary authoritative only;
     - lane classes may summarize but must not override tranche-authoritative outcomes.
11. split-functional effect estimate:
   - compare execute-positive vs execute-dark divergence among similar prepare signatures.
   - why this matters:
     - estimates functional impact of split activation on trajectory divergence without overclaiming causality.
   - discipline lock:
     - quasi-causal / bounded counterfactual-style read only;
     - no causal promotion without dedicated intervention design.
12. family-specific coupling laws (bounded interpretable rules):
   - summarize current per-family response structure for downstream `B/C/D` design.
   - why this matters:
     - provides compact interpretable bridge rules from `A2` to provisional follow-on batch activation.

Family-specific interpretation targets:
1. `cell1`:
   - test whether broad carrier behavior is stable competence vs mixed robust/marginal subclasses.
2. `iii1`:
   - resolve whether the single positive island is sustained micro-regime or thin late transient.
3. `z2c`:
   - resolve whether dark rows are uniformly inert or contain near-threshold activity classes.
4. canonical `s6`:
   - remain as prepare holdout reference; do not overinterpret execute absence.

Priority lock (top-five first pass):
1. within-`cell1` positive-vs-dark contrast.
2. `iii1` positive-island autopsy.
3. time-structured feedback-active analysis.
4. prepare->execute paired-delta analysis.
5. `z2c` dark-row internal stratification.

Expected artifact set (`17.19`):
1. `A2` trajectory timing table (`first_onset`, persistence/episodes, rerun pairing quality).
2. within-family contrast tables (`cell1`, `iii1`, `z2c`).
3. paired prepare->execute delta table (lane-keyed).
4. compact `A2` regime atlas (lane-class map + counts).
5. decision note for next-batch activation (`A3 optional` vs `B/C/D`) informed by `17.19` outputs.

Concise framing sentence:
> `A2` already established who is broad/narrow/suppressed/holdout. `17.19` extracts why at trajectory level: onset, persistence, rerun symmetry, prepare->execute divergence, and within-family positive-vs-dark contrasts.

### 17.19A Priority-1 artifact record: within-`cell1` positive-vs-dark contrast (`v1`)

Status:
- `24F-A2-17.19-P1 status=complete_v1`.
- `24F-A2-17.19-P1 scope=cell1_execute_contrast_only`.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-cell1-contrast-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_contrast_v1.json`
2. `outputs/p22/S24f-a2-17_19-cell1-contrast-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_contrast_v1.md`
3. source closure inputs:
   - `outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
   - `outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`
   - `outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json`

Coverage/results (`cell1` only):
1. lanes/runs:
   - base lanes `27`,
   - run rows `54`.
2. strict split-entry:
   - `2/2: 13`,
   - `0/2: 14`,
   - `1/2: 0`.
3. per-anchor strict counts:
   - `anchor_a: 2/2=5, 0/2=4`,
   - `anchor_b: 2/2=4, 0/2=5`,
   - `anchor_c: 2/2=4, 0/2=5`.

Contrast readout (positive minus dark lane means):
1. `feedback_active_fraction_mean`: `+0.953846`.
2. `feedback_core_coupling_applied_fraction_mean`: `+0.953846`.
3. `split_executed_count_total`: `+2.0`.
4. `cumulative_daughter_count_max_mean`: `+2.0`.
5. `cumulative_support_budget_used_max_mean`: `+2.0`.

Anchor-triplet redistribution pattern (`a,b,c` strict tuples):
1. `('2/2','0/2','0/2')`: `3`.
2. `('0/2','2/2','2/2')`: `2`.
3. `('0/2','0/2','2/2')`: `2`.
4. `('2/2','2/2','0/2')`: `2`.

Bounded interpretation lock (`17.19-P1`):
1. within fixed family `cell1`, execute competence is structured and anchor-redistributed, not uniformly on/off.
2. this result is descriptive contrast only; it does not override tranche-authoritative outcomes.
3. no topology claim is authorized by this artifact.

Detailed interpretation lock (`17.19A`):
1. `17.19` priority-1 succeeds at the intended fixed-family contrast:
   - family identity is held fixed (`cell1`) while execute competence separates cleanly.
2. the contrast is strong and regime-like rather than weakly graded:
   - `13` positive (`2/2`) lanes vs `14` dark (`0/2`) lanes,
   - positive-minus-dark `feedback_active_fraction_mean=+0.953846`.
3. `cell1` broad-carrier status is now refined:
   - broad does not mean uniformly competent,
   - broad means sizable structured competence region plus dark region within the same family.
4. anchor selector/redistributor behavior is retained:
   - per-anchor totals (`5/9`, `4/9`, `4/9`) and triplet pattern structure remain non-scalar.
5. interpretive consequence:
   - this is the cleanest in-family execute competence contrast in current `A2` scope and supports trajectory-class deepdive before `17.19` priority-2.

### 17.19B Priority-1 deepdive record: `cell1` next-question analysis (`v1`)

Status:
- `24F-A2-17.19-P1-deepdive status=complete_v1`.
- question answered: what else besides `feedback_active_fraction` separates `13` positive from `14` dark `cell1` lanes.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-cell1-deepdive-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_deepdive_v1.json`
2. `outputs/p22/S24f-a2-17_19-cell1-deepdive-2026-04-08-r1/reports/p24f_17_19_cell1_positive_dark_deepdive_v1.md`

Coverage/integrity:
1. `cell1` base lanes: `27`.
2. runs: `54`.
3. telemetry parsed: `54/54`.
4. prepare structural linkage: `54/54`.
5. strict split counts retained: `13` positive (`2/2`), `14` dark (`0/2`), `0` mixed.

Deepdive findings:
1. timing/onset separation:
   - positives show first split-executed step mean `46.1538`,
   - positives show first feedback-active step mean `47.1538`,
   - dark lanes have no onset events (`null` by construction).
2. episode topology separation:
   - positive runs: one sustained feedback-active episode (`episode_count=1.0`, `episode_longest=953.846`),
   - dark runs: zero episodes (`episode_count=0`, `episode_longest=0`).
3. rerun symmetry:
   - positive and dark lane pairs are fully symmetric on measured deepdive timing/episode fields (mean abs diffs `0.0` where defined).
4. prepare->execute linkage (selected fields):
   - `prepare_a2_rb_vs_grad_mean` separation is small (`delta=-0.000653`),
   - `prepare_delta_rel_rb_vs_grad_mean` is modest (`delta=+0.012604`),
   - `prepare_a2_first_exec_eligible_step` and `prepare_a2_p2r_C_mean` differ only slightly.
5. bounded read:
   - strongest separation is execute-side timing/episode structure, not large pre-existing prepare-feature separation on the selected prepare metrics.

Bounded interpretation lock (`17.19B`):
1. within `cell1`, positive vs dark appears as a stable trajectory-class split:
   - sustained split-feedback-active regime vs no-episode regime.
2. this deepdive is descriptive and quasi-causal-style only; no causal promotion is authorized.
3. tranche-authoritative outcomes remain controlling.

Detailed interpretation addendum (`17.19B`):
1. `17.19B` materially extends `17.19A`:
   - positive/dark separation is not only scalar (`feedback_active_fraction`) but temporal/topological in execute trajectory.
2. positive-class regime characterization (`cell1`):
   - first split-executed step mean `~46.15`,
   - first feedback-active step mean `~47.15`,
   - one sustained feedback-active episode on average,
   - longest episode mean `~953.846`.
3. dark-class regime characterization (`cell1`):
   - no onset event,
   - no episodes,
   - zero longest-episode length.
4. rerun-class stability:
   - measured timing/episode fields are pair-stable; this does not read as marginal threshold jitter in current artifact scope.
5. prepare-side negative read (selected observables):
   - `prepare_a2_rb_vs_grad_mean` separation is small,
   - `prepare_delta_rel_rb_vs_grad_mean` is modest,
   - `prepare_a2_first_exec_eligible_step` and `prepare_a2_p2r_C_mean` differ only slightly.
6. bounded system reading:
   - current strongest separator is execute-stage trajectory-class entry/sustainment, not a large pre-existing split on selected prepare observables.
7. concise locked formulation:
   - `cell1` currently behaves as a broad structured carrier with reproducible internal bifurcation into sustained-competence vs no-competence execute regimes.
8. next-question lock before priority-2:
   - identify the execute-stage gate variable that controls entry into sustained feedback-active regime when prepare-side selected metrics are only weakly separating.

### 17.19C Priority-2 artifact record: `iii1` positive-island autopsy (`v1`)

Status:
- `24F-A2-17.19-P2 status=complete_v1`.
- scope: single-island autopsy within `iii1` execute-eligible `A2-T1` rows.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-iii1-island-autopsy-2026-04-08-r1/reports/p24f_17_19_iii1_positive_island_autopsy_v1.json`
2. `outputs/p22/S24f-a2-17_19-iii1-island-autopsy-2026-04-08-r1/reports/p24f_17_19_iii1_positive_island_autopsy_v1.md`

Coverage/integrity:
1. lanes/runs:
   - base lanes `26`,
   - runs `52`.
2. strict classes:
   - `2/2: 1`,
   - `0/2: 25`,
   - `1/2: 0`.
3. telemetry/prepare linkage:
   - telemetry parsed `52/52`,
   - prepare linkage `52/52`.

Primary island identification:
1. primary competence island:
   - `anchora xi100 z100` (`2/2`).
2. same tuple across anchors:
   - `anchora xi100 z100`: `2/2`,
   - `anchorb xi100 z100`: `0/2`,
   - `anchorc xi100 z100`: `0/2`.
3. nearest dark neighbors in `anchora`:
   - `xi070 z100` (distance `30`),
   - `xi100 z150` (distance `50`),
   - `xi040 z100` (distance `60`),
   - `xi070 z150` (distance `80`),
   - all strict `0/2`.

Autopsy contrasts:
1. island vs nearest dark neighbors:
   - execute timing/episode metrics split cleanly (`feedback_active_fraction_trace delta=+0.87`, episode count/length deltas strongly positive),
   - selected prepare features are mixed/smaller and non-decisive on their own.
2. island vs same tuple on other anchors (`b/c` only):
   - execute split remains decisive (`2/2` vs `0/2` contexts),
   - selected prepare features differ but do not alone explain sustained execute competence.

Edge-context note:
1. retained `T3` edge context from manifest:
   - `anchorc xi040 z100` remains non-executable (`expected_hash_nonempty=false`) and is preserved as context rather than promoted row.

Bounded interpretation lock (`17.19C`):
1. `iii1` remains a narrow competence family under current `A2` scope:
   - one localized island plus dark neighborhood and dark cross-anchor same tuple.
2. the island appears as execute-stage trajectory selection rather than simple neighborhood interpolation on selected prepare metrics.
3. descriptive autopsy only; no tranche override, no topology/causal promotion.

Detailed interpretation addendum (`17.19C`):
1. this is a strong priority-2 result and sharpens the `iii1` family reading:
   - the sole `iii1` positive island is best interpreted as an execute-stage trajectory-selection event, not a smooth neighborhood continuation from selected prepare metrics.
2. island identity is singular and localized:
   - exactly one positive island in the execute-eligible `A2-T1` `iii1` pool (`anchora xi100 z100=2/2`);
   - the other `25` base lanes are strict `0/2`.
3. same-tuple cross-anchor dependence is explicit:
   - `anchora xi100 z100=2/2`,
   - `anchorb xi100 z100=0/2`,
   - `anchorc xi100 z100=0/2`.
4. execute-stage separation against nearest dark neighbors is strong:
   - `feedback_active_fraction_trace delta=+0.87`,
   - `feedback_episode_count delta=+1.0`,
   - `feedback_episode_longest delta=+870`,
   - `split_executed_step_count delta=+1.0`.
5. selected prepare-side contrasts remain mixed/small and non-decisive on their own:
   - island vs nearest dark neighbors:
     - `prepare_a2_rb_vs_grad_mean delta=-0.000639`,
     - `prepare_a2_first_exec_eligible_step delta=-5`,
     - `prepare_a2_p2r_C_mean delta=-0.0411`;
   - same-tuple cross-anchor includes cases where prepare eligibility timing is identical (`130`) while execute class differs (`2/2` vs `0/2`).
6. bounded family interpretation:
   - `iii1` is a narrow competence family in current `A2` scope;
   - island behavior is localized and better explained as execute-stage micro-regime selection than as prepare-side interpolation on selected features.
7. contrast to `17.19B` remains explicit:
   - `cell1` shows broad internal execute bifurcation;
   - `iii1` shows one anchor-localized micro-regime island with dark neighbors and dark cross-anchor same tuple.
8. residual execute-side means on dark anchors do not alter strict class:
   - dark anchors may retain nonzero residual means in some summaries, but strict outcome remains `0/2`;
   - this supports regime separation (sustained decisive episode vs non-sustained activity).
9. `T3` edge-context discipline is preserved:
   - `anchorc xi040 z100` remains `NA-context` (`expected_hash_nonempty=false`) and is not promoted as executed dark.
10. concise locked formulation:
   - `17.19C` shows that the sole `iii1` competence island (`anchora xi100 z100`) is surrounded by dark same-anchor neighbors and collapses to dark at the same tuple under other anchors; this supports a localized execute-stage micro-regime reading rather than simple neighborhood interpolation from selected prepare observables.
11. next-priority implication lock:
   - results reinforce the priority queue toward time-structured execute analysis, prepare->execute paired deltas, and `z2c` dark-row internal stratification.

### 17.19D Priority-3 artifact record: time-structured feedback-active analysis (`v1`)

Status:
- `24F-A2-17.19-P3 status=complete_v1`.
- scope: primary `A2` execute coverage only (`T1+T2+T5` deduplicated); descriptive trajectory analysis.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1/reports/p24f_17_19_a2_time_structured_feedback_v1.json`
2. `outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1/reports/p24f_17_19_a2_time_structured_feedback_v1.md`

Coverage/integrity:
1. primary coverage totals:
   - base lanes `74`,
   - runs `148`.
2. strict lane distribution:
   - `2/2: 14`,
   - `0/2: 60`,
   - `1/2: 0`.
3. telemetry integrity:
   - parsed `148/148`,
   - missing telemetry `0`,
   - all checks pass.

Time-structured regime outputs:
1. lane regime distribution:
   - `sustained_single_episode: 14`,
   - `no_feedback_regime: 60`.
2. strict-status regime mapping (run-level):
   - `2/2` runs (`n=28`) are all `sustained_single_episode`,
   - `0/2` runs (`n=120`) are all `no_feedback_regime`.
3. onset and persistence for active runs:
   - `first_split_step_mean=52.142857`,
   - `first_feedback_step_mean=53.142857`,
   - `feedback_onset_lag_mean=1.0`,
   - `feedback_episode_longest_mean=947.857143`,
   - `feedback_gap_count_mean=0.0`.
4. family-level timing signatures:
   - `cell1`: active split onsets clustered at steps `30` (`12` runs) and `60` (`14` runs), with `26` sustained runs and `28` no-feedback runs.
   - `iii1`: active split onset at step `130` (`2` runs), with `2` sustained runs and `50` no-feedback runs.
   - `z2c`: no split onset and no feedback-active episodes across `42` runs.

Bounded interpretation lock (`17.19D`):
1. current `A2` execute trajectories are cleanly bifurcated:
   - sustained single-episode competence vs no-feedback darkness.
2. no intermittent or multi-episode burst class appears in this primary `A2` coverage.
3. active rows consistently show one-step split->feedback lag and long persistence once activated.
4. this remains descriptive/quasi-causal bounded:
   - no tranche override,
   - no topology or causal promotion.

Operational implication lock:
1. priority-3 confirms trajectory-structure separation as a primary discriminator.
2. next `17.19` priorities should focus on:
   - lane-keyed prepare->execute paired deltas (`priority-4`),
   - `z2c` internal dark-row stratification (`priority-5`),
   using this timing/episode regime split as the reference surface.

Detailed interpretation addendum (`17.19D`):
1. priority-3 upgrades execute interpretation from binary map to temporal regime taxonomy:
   - current primary `A2` execute coverage expresses a two-regime structure only (`sustained_single_episode` vs `no_feedback_regime`).
2. no intermediate classes are observed in this coverage:
   - no burst-only, intermittent, multi-episode, or `1/2` partial rerun class appears.
3. active runs are long-lived competence regimes, not marginal activations:
   - split onset then feedback onset with mean lag `+1` step,
   - longest-episode mean near full-horizon (`~947.86`) with zero gap count.
4. family separation is strengthened by onset timing:
   - `cell1` accesses competence broadly with earlier onset clusters (`30/60`);
   - `iii1` accesses competence only through a late narrow island (`130`);
   - `z2c` remains absent from competence regime classes.
5. bounded cross-priority consistency:
   - aligns with `17.19B` (`cell1` internal execute bifurcation),
   - refines `17.19C` (`iii1` island as late-onset sustained micro-regime),
   - reinforces `z2c` suppression read with trajectory-class evidence.
6. bounded system sentence:
   - current `A2` primary execute behavior is not a broad quality spectrum; it is a clean bifurcation where families differ by whether/when they can access sustained competence.
7. discipline lock is preserved:
   - descriptive/quasi-causal only,
   - no tranche override,
   - no topology/causal promotion.
8. next-step lock:
   - `priority-4` should target prepare->execute predictors of entry into sustained single-episode regime;
   - `priority-5` should stratify dark-class internals, especially within `z2c`.

### 17.19E Priority-4 artifact record: prepare->execute paired-delta analysis (`v1`)

Status:
- `24F-A2-17.19-P4 status=complete_v1`.
- scope: lane-keyed paired deltas on primary `A2` execute coverage (`T1+T2+T5`).

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.json`
2. `outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.md`

Coverage/integrity:
1. paired coverage totals:
   - run rows `148`,
   - base lanes `74`.
2. linkage integrity:
   - execute telemetry parsed `148/148`,
   - prepare linkage `148/148`,
   - strict distribution preserved (`2/2=14`, `0/2=60`).

Primary sustained-vs-dark paired-delta outputs:
1. prepare-side separators:
   - `prepare_first_exec_eligible_step`: sustained `52.142857`, dark `79.833333` (`sustained_minus_dark=-27.690476`),
   - `prepare_exec_eligible_fraction`: sustained `0.011214`, dark `0.006917` (`+0.004298`),
   - `prepare_late_decay_ratio`: sustained `0.377008`, dark `0.433972` (`-0.056963`),
   - `prepare_oscillation_sign_changes_norm`: sustained `0.078078`, dark `0.122873` (`-0.044795`).
2. morphology paired deltas (`exec_mean - prepare_mean`):
   - `C_mass`: sustained `-9.748624`, dark `-16.250253` (less contraction in sustained),
   - `C_max`: sustained `-0.016199`, dark `-0.043963` (less peak loss in sustained),
   - `Rg_C`: sustained `+0.174467`, dark `-0.533551` (spread increase vs contraction split),
   - `p2r_C`: sustained `-0.073918`, dark `-0.257081` (smaller concentration loss in sustained).
3. timing offsets for sustained class:
   - `delta_first_split_minus_prepare_first_exec_eligible_step=0.0`,
   - `delta_first_feedback_minus_prepare_first_exec_eligible_step=1.0`.

Family-level paired-delta surfaces:
1. `cell1`:
   - mixed run classes (`26` sustained / `28` dark),
   - moderate contraction deltas with positive `Rg_C` shift.
2. `iii1`:
   - narrow sustained pocket (`2` sustained / `50` dark),
   - stronger contraction and negative `Rg_C` shift on family average.
3. `z2c`:
   - all dark (`42`),
   - no split/feedback timing offsets;
   - nonzero morphology deltas confirm dark-class is not equivalent to static/no-change morphology.

Bounded interpretation lock (`17.19E`):
1. sustained-regime entry aligns with earlier prepare eligibility, higher prepare admissible fraction, and lower prepare decay/oscillation burden.
2. paired morphology deltas indicate sustained rows preserve/support structure better than dark rows (especially `C_mass/C_max/Rg_C/p2r_C` surfaces).
3. dark-class persistence is not a pure zero-change condition (`z2c` shows morphological drift without competence entry).
4. descriptive/quasi-causal bounded only:
   - no tranche override,
   - no topology/causal promotion.

Operational implication lock:
1. priority-4 provides predictor surfaces for sustained-regime entry needed by post-A2 design.
2. next `17.19` step should execute `priority-5` (`z2c` dark-row internal stratification) using these paired-delta predictors as reference.

Detailed interpretation addendum (`17.19E`):
1. priority-4 provides the first explicit prepare->execute bridge in current `A2` scope:
   - sustained execute competence is not arbitrary at execute time;
   - it aligns with earlier and cleaner prepare-side readiness.
2. strongest prepare-side separators (sustained vs dark):
   - earlier prepare eligibility (`52.14` vs `79.83`, delta `-27.69`),
   - higher prepare eligible fraction (`0.01121` vs `0.00692`),
   - lower late decay (`0.377` vs `0.434`),
   - lower oscillation burden (`0.0781` vs `0.1229`).
3. paired morphology deltas reinforce conversion-quality separation:
   - sustained rows contract less (`C_mass`, `C_max`, `p2r_C` less negative),
   - sustained rows expand/redistribute support (`Rg_C` positive) where dark rows contract (`Rg_C` negative).
4. timing handoff is tightly structured for sustained rows:
   - `first_split - prepare_first_exec_eligible_step = 0`,
   - `first_feedback - prepare_first_exec_eligible_step = 1`.
5. family-level sharpening:
   - `cell1`: mixed convert/non-convert family with positive `Rg_C` execute-minus-prepare shift on average.
   - `iii1`: narrow converter with stronger average contraction and negative `Rg_C` shift.
   - `z2c`: all-dark class still shows morphology evolution, so suppression is a dynamical class, not stasis.
6. bounded synthesis sentence:
   - sustained competence is associated with earlier cleaner prepare readiness and an execute transition that better preserves mass/peakedness while shifting toward spread-supporting redistribution.
7. cross-priority consistency:
   - complements `17.19D` two-regime taxonomy by showing the sustained class is partly foreshadowed in prepare rather than purely spontaneous.
8. discipline lock preserved:
   - descriptive/quasi-causal bounded only,
   - no tranche override,
   - no topology/causal promotion.
9. next-step lock:
   - `priority-5` should test whether `z2c` dark rows are uniformly far from this readiness->sustained conversion path or contain near-threshold recoverable substructure.

### 17.19F Priority-5 artifact record: `z2c` dark-row internal stratification (`v1`)

Status:
- `24F-A2-17.19-P5 status=complete_v1`.
- scope: `z2c` dark rows only (`strict 0/2`, `run_regime=no_feedback_regime`) under primary `A2` execute coverage.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1/reports/p24f_17_19_a2_z2c_dark_stratification_v1.json`
2. `outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1/reports/p24f_17_19_a2_z2c_dark_stratification_v1.md`

Coverage/integrity:
1. dark-class coverage:
   - runs `42`,
   - lanes `21`.
2. integrity checks:
   - telemetry parsed `42/42`,
   - all rows strict dark (`0/2`) and no-feedback regime,
   - checks `all_pass=true`.

Stratification rules (`v1`):
1. dark activity class:
   - `dead_flat_dark`: `action_packet_admissible_steps == 0`,
   - `residual_dark_low`: `1..6`,
   - `residual_dark_high`: `>=7`.
2. readiness band:
   - readiness-distance score from `17.19E` predictor surface (`prepare_first_exec_eligible_step`, `prepare_exec_eligible_fraction`, `prepare_late_decay_ratio`, `prepare_oscillation_sign_changes_norm`);
   - lower score => closer to sustained-readiness profile;
   - bands by quantiles (`q33=0.693021`, `q66=1.164510`).

Primary outputs:
1. dark activity distribution:
   - `dead_flat_dark: 6`,
   - `residual_dark_low: 16`,
   - `residual_dark_high: 20`.
2. readiness-band distribution:
   - `near_threshold_dark: 14`,
   - `mid_distance_dark: 14`,
   - `far_distance_dark: 14`.
3. activity-by-readiness cross counts:
   - `dead_flat_dark`: `{far=6, mid=0, near=0}`,
   - `residual_dark_low`: `{near=8, mid=6, far=2}`,
   - `residual_dark_high`: `{near=6, mid=8, far=6}`.

Dark-class process notes:
1. all `z2c` rows remain split/event inactive (`semantic_non_none_steps=0`, `split_execution_eligible_steps=0`, `event_seedable_steps=0`).
2. residual activity is confined to packet-admissibility traces and associated action/event reason surfaces (for example `prepare_hash_mismatch_execute`, `seedable_not_positive`, `preview_admissibility_required`), without transition into split/feedback competence.

Bounded interpretation lock (`17.19F`):
1. `z2c` dark class is not uniform:
   - it splits into dead-flat and residual dark subtypes.
2. dead-flat rows are exclusively far-distance from sustained-readiness profile.
3. near-threshold dark rows are exclusively residual (no dead-flat members), indicating a potentially distinct recoverability tier.
4. descriptive/quasi-causal bounded only:
   - no tranche override,
   - no topology/causal promotion.

Operational implication lock:
1. top-five `17.19` priority set is now complete (`P1..P5`).
2. post-`17.19` decision work should treat `z2c` as internally stratified:
   - dead-flat far-distance rows as low-priority recovery targets,
   - near-threshold residual rows as the only plausible bounded recovery subset if follow-on is authorized.

Detailed interpretation addendum (`17.19F`):
1. decisive ambiguity resolved:
   - `z2c` darkness is not uniform; it splits into dead-flat dark and residual dark subtypes.
2. tranche-level execute conclusion unchanged:
   - full `z2c` pool in current `A2` execute coverage remains dark (`42/42` strict `0/2`, no-feedback regime).
3. internal class structure materially informative:
   - `dead_flat_dark=6`,
   - `residual_dark_low=16`,
   - `residual_dark_high=20`,
   - most rows are dark-with-residual upstream activity rather than inert.
4. strongest structural lock from activity x readiness cross:
   - dead-flat class appears only in far-distance band (`6/6 far, 0 mid, 0 near`),
   - near-threshold band contains residual-only rows (`low/high`, none dead-flat).
5. bounded taxonomy lock for downstream planning:
   - class A: dead-flat far-distance dark -> low-priority recovery candidates under current evidence,
   - class B: residual near-threshold dark -> only plausible bounded recovery subset if follow-on is authorized,
   - class C: residual mid/far -> intermediate dark strata requiring explicit authorization before recovery-oriented work.
6. process-surface lock:
   - all rows remain split/event inactive (`semantic_non_none_steps=0`, `split_execution_eligible_steps=0`, `event_seedable_steps=0`);
   - residual structure persists only in packet-admissibility and action/event reason surfaces (for example `prepare_hash_mismatch_execute`, `seedable_not_positive`, `preview_admissibility_required`), without transition into split/feedback competence.
7. cross-priority integration lock:
   - `17.19F` completes the post-`A2` mechanism package by adding dark-class internal structure to prior findings:
     - `P1/P1b`: `cell1` internal sustained-vs-dark bifurcation,
     - `P2`: localized `iii1` micro-regime island,
     - `P3`: two-regime execute taxonomy,
     - `P4`: prepare-readiness -> sustained-regime bridge,
     - `P5`: `z2c` dark stratification (dead-flat vs residual, with near-threshold concentrated in residual strata).
8. bounded synthesis sentence:
   - `z2c` is execute-suppressed in current `A2` scope, but suppression is internally stratified; dead-flat rows concentrate in far-readiness distance while near-threshold rows retain residual upstream activity and define the only bounded recovery-relevant subset.
9. discipline lock preserved:
   - descriptive/quasi-causal bounded only,
   - no tranche override,
   - no topology/causal promotion.

### 17.19G Post-priority extension artifact: fixed-tuple anchor contrast (`v1`)

Status:
- `24F-A2-17.19-G status=complete_v1`.
- role: fixed-tuple anchor-selector analysis on continuous observables (`family + xi + z` held fixed; anchor varied).

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1/reports/p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.json`
2. `outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1/reports/p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.md`
3. builder script:
   - `experiments/scripts/p24f_a2_build_1719_anchor_fixed_tuple_contrast.py`

Scope lock:
1. analysis-only extension from completed `17.19E` + `17.19F` artifacts; no new simulation execution.
2. primary contrast unit is fixed tuple (`family, xi, z`) across anchors.
3. interpretation is descriptive/quasi-causal bounded only:
   - no tranche override,
   - no topology/causal promotion.

Coverage/integrity:
1. run/lane/tuple coverage:
   - runs `148`,
   - lanes `74`,
   - tuples `27`,
   - full-ABC tuples `21`.
2. family tuple coverage:
   - `cell1=9`, `iii1=9`, `z2c=9`.
3. expected asymmetry checks pass:
   - `iii1@anchorc` lane count `8`,
   - `z2c` anchor lane counts `9/5/7` (`a/b/c`).
4. `z2c` enrichment join:
   - `17.19F` run join `42/42` (`p5_joined_z2c_runs_42=true`).
5. artifact checks:
   - `all_pass=true`.

Primary outputs:
1. family selector summaries (`full_abc` tuples):
   - `cell1`: selector-events `9/9`; strict triplets:
     - `2/2|0/2|0/2:3`,
     - `2/2|2/2|0/2:2`,
     - `0/2|2/2|2/2:2`,
     - `0/2|0/2|2/2:2`;
     anchor positive rates:
     - `a=0.556`, `b=0.444`, `c=0.444`.
   - `iii1`: selector-events `1/8`; strict triplets:
     - `2/2|0/2|0/2:1`,
     - `0/2|0/2|0/2:7`;
     anchor positive rates:
     - `a=0.125`, `b=0.0`, `c=0.0`.
   - `z2c`: selector-events `0/4`; strict triplets:
     - `0/2|0/2|0/2:4`;
     anchor positive rates:
     - `a=0.0`, `b=0.0`, `c=0.0`.
2. pairwise fixed-tuple transition surfaces:
   - `a->b` (`23` tuples):
     - transitions `{0/2->0/2:15, 0/2->2/2:2, 2/2->0/2:4, 2/2->2/2:2}`,
     - mean `feedback_active_fraction` delta (`b-a`) `-0.0787`,
     - mean first-split-step delta (`b-a`, where defined) `+15`.
   - `a->c` (`24` tuples):
     - transitions `{0/2->0/2:14, 0/2->2/2:4, 2/2->0/2:6}`,
     - mean `feedback_active_fraction` delta (`c-a`) `-0.0754`.
   - `b->c` (`21` tuples):
     - transitions `{0/2->0/2:15, 0/2->2/2:2, 2/2->0/2:2, 2/2->2/2:2}`,
     - mean `feedback_active_fraction` delta (`c-b`) `0.0`.
3. fixed-tuple island anchor autopsy retained:
   - `iii1 xi100 z100` strict triplet is `2/2|0/2|0/2`,
   - `anchor_a` remains sustained (`split=130`, `feedback=131`, `episode_longest=870`, `feedback_active_fraction=0.87`),
   - `anchor_b/c` remain dark (`0.0` feedback-active, no split onset).
4. `z2c` fixed-tuple contrasts retain dark-class stratification context via `17.19F` join:
   - strict status remains dark across all observed fixed tuples;
   - near/mid/far readiness-band and residual/dead-flat class distributions are carried per anchor lane for bounded follow-on targeting.

Bounded interpretation lock (`17.19G`):
1. anchor family acts as a fixed-tuple selector/redistributor, not a scalar gain:
   - strong status-transition asymmetry appears under `a->b` and `a->c` despite fixed tuple identity.
2. `cell1` remains broad selector-sensitive carrier:
   - all full tuples show selector events (`9/9`) with structured cross-anchor redistribution.
3. `iii1` remains narrow selector-sensitive carrier:
   - one fixed-tuple island (`2/2|0/2|0/2`) and otherwise dark full tuples.
4. `z2c` remains dark in fixed-tuple view:
   - no selector-event positives in full tuples; enrichment confirms internal dark stratification without competence conversion.
5. continuous-observable implication:
   - anchor contrast is expressed both in strict status transitions and in continuous trajectory surfaces (`feedback_active_fraction`, onset timing where defined, morphology deltas), supporting a trajectory-selection reading rather than a pure binary mask.

Operational implication lock:
1. `17.19G` closes the highest-value fixed-tuple anchor mechanism read requested post-`P1..P5`.
2. next extension should be `17.19H` (`split-functional effect estimate`) as the remaining primary mechanism question.

Detailed interpretation addendum (`17.19G`):
1. fixed-tuple selector result strengthened:
   - with `family + xi + z` held fixed, anchor still changes strict and continuous outcomes in structured ways;
   - this supports anchor as a fixed-tuple selector/redistributor, not a scalar gain knob.
2. `cell1` lock strengthened:
   - selector-events `9/9` across full `a/b/c` tuples;
   - triplet surface (`2/2|0/2|0/2`, `2/2|2/2|0/2`, `0/2|2/2|2/2`, `0/2|0/2|2/2`) confirms full cross-anchor redistribution rather than local noise.
3. `iii1` lock sharpened:
   - full tuples `8`, selector-events `1`;
   - single island pattern remains `2/2|0/2|0/2`, with the rest `0/2|0/2|0/2`;
   - fixed-tuple cross-anchor continuity remains consistent with narrow localized competence.
4. `z2c` lock retained:
   - full tuples `4`, selector-events `0`, all `0/2|0/2|0/2`;
   - anchor variation does not convert `z2c` into competence in current scope.
5. pairwise transition interpretation:
   - `a->b` and `a->c` contain both gains and losses with negative mean feedback deltas relative to `a`;
   - `b->c` aggregate feedback delta is `0.0`, supporting a bounded read that `a` is the distinct selector regime while `b/c` are more similar in aggregate.
6. island autopsy continuity:
   - `iii1 xi100 z100` remains continuous-observable aligned with strict class:
     - `anchor_a`: sustained (`split=130`, `feedback=131`, longest episode `870`, fraction `0.87`);
     - `anchor_b/c`: dark (`0.0` feedback-active, no split onset).
7. `z2c` dark-class continuity:
   - fixed-tuple dark status remains compatible with `17.19F` internal stratification;
   - no competence conversion, but residual-vs-dead-flat structure remains available for bounded follow-on targeting.
8. bounded synthesis sentence:
   - `17.19G` upgrades anchor interpretation from family-level to fixed-tuple-level evidence: anchor selects/redistributes local competence regimes where competence is available (`cell1`, narrow `iii1` island) and does not rescue families that remain execute-suppressed (`z2c`).
9. discipline lock preserved:
   - descriptive/quasi-causal bounded only;
   - no tranche override;
   - no topology/causal promotion.

### 17.19H Post-priority extension artifact: split-functional effect estimate (`v1`)

Status:
- `24F-A2-17.19-H status=complete_v1`.
- role: bounded quasi-causal counterfactual-style estimate using matched prepare signatures.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-split-functional-effect-2026-04-08-r1/reports/p24f_17_19_a2_split_functional_effect_estimate_v1.json`
2. `outputs/p22/S24f-a2-17_19-split-functional-effect-2026-04-08-r1/reports/p24f_17_19_a2_split_functional_effect_estimate_v1.md`
3. builder script:
   - `experiments/scripts/p24f_a2_build_1719_split_functional_effect_estimate.py`

Scope lock:
1. analysis-only extension from completed `17.19E` paired run rows; no new simulation execution.
2. treated/control definition:
   - treated: `run_regime=sustained_single_episode` and `strict_status=2/2`,
   - control: `run_regime=no_feedback_regime` and `strict_status=0/2`.
3. matching protocol (bounded counterfactual style):
   - `k=3` nearest controls per treated row,
   - distance features: `prepare_first_exec_eligible_step`, `prepare_exec_eligible_fraction`, `prepare_late_decay_ratio`, `prepare_oscillation_sign_changes_norm`,
   - hierarchical pool selection: `same_family_anchor -> same_family -> global`,
   - feature scaling by full-set std.
4. interpretation remains quasi-causal bounded only:
   - no causal promotion without dedicated intervention design.

Coverage/integrity:
1. run coverage:
   - total runs `148`,
   - treated runs `28`,
   - control runs `120`.
2. matching coverage:
   - matched pairs `84` (`28 x 3`),
   - all treated rows matched,
   - match group distribution: `{same_family_anchor:84}`.
3. distance quality:
   - mean `0.0699`,
   - median `0.1048`,
   - `p90=0.1330`,
   - max `0.2096`.
4. balance quality:
   - mean abs SMD before matching: `0.6502`,
   - mean abs SMD after matching: `0.0069`,
   - per-feature abs-SMD improved on all four prepare features.
5. artifact checks:
   - `all_pass=true`.

Primary outputs:
1. overall ATT (treated minus matched controls):
   - `feedback_active_fraction_trace: +0.9479`,
   - `feedback_episode_longest: +947.86`,
   - `delta_mean_C_mass_exec_minus_prepare_mean: -0.0586`,
   - `delta_mean_C_max_exec_minus_prepare_mean: +0.00341`,
   - `delta_mean_Rg_C_exec_minus_prepare_mean: +0.0293`,
   - `delta_mean_p2r_C_exec_minus_prepare_mean: +0.0454`.
2. family ATT:
   - `cell1` (`n=26 treated`):
     - `feedback_active_fraction_trace: +0.9538`,
     - `feedback_episode_longest: +953.85`,
     - morphology deltas: `C_mass=-0.1648`, `C_max=+0.00372`, `Rg_C=-0.0405`, `p2r_C=+0.0500`.
   - `iii1` (`n=2 treated`):
     - `feedback_active_fraction_trace: +0.87`,
     - `feedback_episode_longest: +870`,
     - morphology deltas: `C_mass=+1.3212`, `C_max=-0.000595`, `Rg_C=+0.9371`, `p2r_C=-0.0143`.

Bounded interpretation lock (`17.19H`):
1. with prepare signatures matched tightly, sustained split-functional rows still diverge strongly from dark rows on execute competence outcomes (`feedback-active fraction`, `episode-longest`), supporting a bounded functional-impact reading.
2. prepare readiness mismatch is not the dominant explanation in this matched artifact:
   - balance quality is near-zero after matching (`mean abs SMD ~0.0069`).
3. morphology divergence signal is present but family-dependent:
   - aggregate signs are small/mixed,
   - `iii1` treated support is very small (`n=2`) and must remain bounded/non-promotional.
4. this artifact is quasi-causal bounded only:
   - no causal claim promotion;
   - no tranche override.

Operational implication lock:
1. `17.19H` closes the requested split-functional effect estimate step.
2. next extension should be `17.19I` (`A2` regime atlas materialization) for decision-grade compression before post-`17.19` branch planning.

Detailed interpretation addendum (`17.19H`):
1. strongest bounded extension claim:
   - this artifact provides high-value bounded evidence that sustained split-functional activation is not reducible to better prepare signatures alone.
2. matching-quality lock:
   - prepare-side matching on four readiness features remains the decisive validity anchor:
     - mean abs SMD improves from `0.6502` to `0.0069`,
     - post-match treated/control imbalance on those features is near-zero.
3. post-match competence divergence lock:
   - despite tight prepare matching, treated-minus-control execute divergence remains near-maximal:
     - `feedback_active_fraction_trace=+0.9479`,
     - `feedback_episode_longest=+947.86`.
4. bounded mechanism implication:
   - prepare readiness remains prerequisite-like, but does not fully explain sustained-vs-dark execute divergence under current matched surfaces.
   - sustained split-functional regime contributes additional trajectory divergence within current `A2` scope.
5. morphology-effect qualification lock:
   - strongest estimated effect is on execute competence regime, not on large uniform morphology magnitude shifts;
   - morphology ATT is smaller and mixed-sign in aggregate.
6. family-specific boundedness:
   - `cell1` (`n=26`) carries most evidence weight and remains strongly consistent with the regime-impact estimate.
   - `iii1` (`n=2`) is directionally consistent but must remain explicitly small-sample bounded/non-promotional.
7. cross-priority consistency lock:
   - aligns with `17.19D` (two execute regimes), `17.19E` (prepare-readiness bridge), and `17.19G` (fixed-tuple anchor selection),
   - now adds matched-surface evidence that execute divergence is not exhausted by the current prepare predictors.
8. concise bounded synthesis sentence:
   - among runs matched tightly on current prepare-readiness signatures, sustained split-functional rows still diverge sharply from dark controls on execute competence outcomes; this supports a bounded quasi-causal functional-impact reading within present `A2` evidence.
9. discipline lock preserved:
   - quasi-causal bounded only,
   - no causal promotion without dedicated intervention design,
   - no tranche override.

### 17.19I Post-priority extension artifact: `A2` regime atlas materialization (`v1`)

Status:
- `24F-A2-17.19-I status=complete_v1`.
- role: decision-grade lane map compression after `P1..P5` and `G/H` extensions.

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json`
2. `outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.md`
3. builder script:
   - `experiments/scripts/p24f_a2_build_1719_regime_atlas.py`

Scope lock:
1. analysis-only extension from completed `P3/P5/G` plus prepare structural and `T3` edge-context records; no new simulation execution.
2. atlas rows include:
   - execute-covered lanes,
   - prepare-holdout lanes (canonical `s6`),
   - explicit `NA-context` edge row.
3. authority lock (from `17.19` item 10):
   - atlas is descriptive summary only,
   - lane classes may summarize but must not override tranche-authoritative outcomes.

Coverage/integrity:
1. atlas composition:
   - total rows `102`,
   - execute lanes `74`,
   - prepare-holdout lanes `27`,
   - `NA-context` edge rows `1`.
2. required class presence check:
   - `prepare_holdout`, `anchor_redistributed_positive`, `narrow_carrier`, `viable_dark`,
   - `boundary_contact_suppressed`, `residual_dark_near_threshold`, `dead_flat_dark`, `na_context_edge`.
3. artifact checks:
   - `all_pass=true`.

Primary class distribution:
1. global:
   - `prepare_holdout: 27`
   - `anchor_redistributed_positive: 13`
   - `narrow_carrier: 1`
   - `viable_dark: 43`
   - `boundary_contact_suppressed: 7`
   - `residual_dark_near_threshold: 7`
   - `dead_flat_dark: 3`
   - `na_context_edge: 1`
2. by family:
   - `cell1`: `anchor_redistributed_positive=13`, `viable_dark=14`
   - `iii1`: `narrow_carrier=1`, `viable_dark=25`, `na_context_edge=1`
   - `z2c`: `boundary_contact_suppressed=7`, `residual_dark_near_threshold=7`, `dead_flat_dark=3`, `viable_dark=4`
   - `s6`: `prepare_holdout=27`
3. by anchor:
   - `anchor_a`: positive redistribution retained (`5`) with residual-near-threshold dark subset present (`5`).
   - `anchor_b`: dark concentration includes dead-flat subset (`3`) and boundary-contact subset (`2`).
   - `anchor_c`: boundary-contact concentration is strongest (`5`) with explicit `NA-context` edge retained (`1`).

Bounded interpretation lock (`17.19I`):
1. atlas confirms post-`A2` family taxonomy in one surface:
   - `cell1`: broad redistributed carrier + dark complement,
   - `iii1`: narrow carrier + dominant dark complement + explicit edge-context row,
   - `z2c`: execute-suppressed family split into boundary-contact, residual-near-threshold, dead-flat, and residual-other dark rows,
   - `s6`: prepare holdout.
2. atlas adds decision-grade compression, not new truth claims:
   - class labels are summary conveniences tied to prior tranche/artifact evidence.
3. authority lock preserved:
   - no tranche override,
   - no topology/causal promotion.

Operational implication lock:
1. `17.19I` closes the planned `17.19` regime-atlas materialization step.
2. post-`17.19` path should now move to batch-level decision note (`A3 optional` vs `B/C/D`) using the atlas plus `17.19H` as primary synthesis anchors.

Detailed interpretation addendum (`17.19I`):
1. atlas value lock:
   - `17.19I` compresses the post-`A2` evidence into one decision-grade lane map without changing claim authority.
2. family taxonomy is now explicit on a single surface:
   - `cell1`: `13` `anchor_redistributed_positive`, `14` `viable_dark`,
   - `iii1`: `1` `narrow_carrier`, `25` `viable_dark`, `1` `na_context_edge`,
   - `z2c`: `7` `boundary_contact_suppressed`, `7` `residual_dark_near_threshold`, `3` `dead_flat_dark`, `4` `viable_dark`,
   - `s6`: `27` `prepare_holdout`.
3. preservation quality lock:
   - atlas does not flatten dark strata,
   - retains `s6` holdout explicitly (not hidden in execute-only summaries),
   - retains the `iii1` edge row explicitly as `na_context_edge`.
4. planning-grade implication lock:
   - broad competence emphasis remains centered on `cell1`,
   - constrained micro-regime analysis remains centered on `iii1`,
   - bounded recovery targeting, if authorized, should prioritize `z2c residual_dark_near_threshold` over `dead_flat_dark` rows,
   - `s6` holdout and `z2c dead_flat_dark` remain weakest recovery targets in current scope.
5. anchor-neighborhood lock:
   - `anchor_a` retains positive redistribution and residual-near-threshold dark subset,
   - `anchor_b` concentrates dead-flat dark subset,
   - `anchor_c` concentrates boundary-contact subset and retains explicit edge-context row.
6. bounded synthesis sentence:
   - `17.19I` is a planning-grade taxonomy surface, not a new truth layer: it operationalizes existing `A2` findings for the `A3 optional` vs `B/C/D` decision bridge.
7. discipline lock preserved:
   - descriptive-summary authority only,
   - no tranche override,
   - no topology/causal promotion.

### 17.19J Post-`17.19` synthesis: family-specific coupling laws + next-batch decision bridge (`v1`)

Status:
- `24F-A2-17.19-J status=complete_v1`.
- role: convert post-`A2` evidence into bounded family-specific coupling laws and an order-locked activation bridge (`A3 optional -> B -> C -> D`).

Artifact anchors:
1. `outputs/p22/S24f-a2-17_19-coupling-laws-bridge-2026-04-08-r1/reports/p24f_17_19_a2_coupling_laws_decision_bridge_v1.json`
2. `outputs/p22/S24f-a2-17_19-coupling-laws-bridge-2026-04-08-r1/reports/p24f_17_19_a2_coupling_laws_decision_bridge_v1.md`
3. builder script:
   - `experiments/scripts/p24f_a2_build_1719_coupling_laws_decision_bridge.py`

Scope lock:
1. analysis-only synthesis from completed `17.19G`, `17.19H`, `17.19I`; no new simulation execution.
2. output type:
   - bounded coupling-law summaries per family,
   - governance-safe decision bridge for next-batch activation order.
3. authority lock:
   - planning-grade synthesis only,
   - no tranche override,
   - no topology/causal promotion.

Coverage/integrity:
1. input integrity:
   - `G/H/I all_pass=true`.
2. synthesis integrity:
   - coupling laws emitted: `5`,
   - decision options emitted: `4` (`A3_optional`, `B`, `C`, `D`),
   - recommendation set: yes.
3. artifact checks:
   - `all_pass=true`.

Family-specific coupling laws (`17.19J`):
1. `CELL1-L1`:
   - broad but structured anchor-redistributed carrier law (broad does not imply uniform competence).
   - evidence:
     - selector-event ratio on full tuples `1.0`,
     - strong matched split-functional effect retained (`feedback_active_fraction ATT ~ +0.9538`, `episode_longest ATT ~ +953.85`),
     - atlas class split `13` redistributed-positive / `14` viable-dark.
2. `III1-L1`:
   - anchor-localized narrow carrier law.
   - evidence:
     - full tuples `8`, selector-events `1`,
     - one island triplet `2/2|0/2|0/2`,
     - small-sample bounded family effect support (`n=2` treated).
3. `Z2C-L1`:
   - stratified execute-suppressed law.
   - evidence:
     - full tuples `4`, selector-events `0`,
     - atlas split:
       - boundary-contact `7`,
       - residual-near-threshold `7`,
       - dead-flat `3`,
       - viable-dark `4`.
4. `S6-L1`:
   - prepare holdout law under current condition family.
   - evidence:
     - atlas `prepare_holdout=27`.
5. `XFAM-L1`:
   - cross-family anchor law (`anchor_a` distinct selector regime).
   - evidence:
     - `a->b` feedback delta `-0.0787`,
     - `a->c` feedback delta `-0.0754`,
     - `b->c` feedback delta `0.0`.

Decision bridge (`A3 optional` vs `B/C/D`):
1. order lock retained:
   - `A3 optional -> B -> C -> D`.
2. option scoring/evidence (bounded planning aid):
   - `A3_optional`: score `60`, eligible now, ambiguity-reduction only.
   - `B`: score `90`, eligible now (after explicit `A3` decision record).
   - `C`: score `80`, blocked until `B` completes (order lock).
   - `D`: score `35`, blocked until `A/B/C` tuple bank is complete.
3. recommendation:
   - `recommended_now=B`,
   - `A3 decision default=skip_default`,
   - rationale:
     - `B` outranks `A3_optional` because `A3` is now ambiguity-reduction only, while `B` directly tests the highest-value next contrast class under the locked sequence.
   - bridge note:
     - record `A3=skip_default`,
     - activate `B` next,
     - keep `C` pre-registered but blocked by order,
     - keep `D` blocked until `A/B/C` are complete.

Bounded interpretation lock (`17.19J`):
1. this is a synthesis/bridge layer, not a new empirical truth layer.
2. family laws summarize prior artifacts (`G/H/I`) and retain their boundedness.
3. decision bridge is governance-safe guidance only and does not auto-activate downstream batches.

Operational implication lock:
1. `17.19` package is now complete through decision bridge (`A..J` with top priorities + post-priority extensions).
2. immediate governance action is to record the `A3` decision (`skip_default` vs override) and then proceed under the locked sequence.

## 18. 24F-B guided follow-on design block (provisional)

Status:
- `24F-B design_status=provisional_guidance_subset_first`.
- `24F-B execution_status=blocked_pending_A3_decision_record`.
- `24F-B activation_dependency=A2_complete_and_A3_decision_recorded`.
- `24F-B role=homeostat_off_comparator_on_A2_regime_classes`.
- `24F-B expansion_policy=full_matrix_only_if_subset_signal_positive`.
- `24F-B dispatch_mode=family_separate_4run`.

### 18.1 Batch identity

- `batch_id`: `24f_b_homeostat_off_subset_first_v2`
- `role`: homeostat-off comparator executed first on an `A2/17.19`-informed subset, with optional broad expansion only if subset evidence justifies it.
- phase lock:
  - `B1`: curated subset pass (first and required),
  - `B2`: optional full-matrix expansion (conditional on `B1` expansion gate).

### 18.2 Purpose

`24F-B` asks whether high-value `A2` regime classes are robust when homeostat feedback is disabled.

Question set:
1. which `A2`-discovered competence classes remain class-stable under homeostat-off?
2. which curated classes show class-changing effects large enough to justify full-matrix expansion?
3. does homeostat-off alter broad carrier (`cell1`), narrow island (`iii1`), and residual-dark recovery candidates (`z2c`) differently?

### 18.3 Subset selection lock (`B1`)

Selection source:
- `17.19I` regime atlas + `17.19G/H` tuple evidence.

Curated subset buckets (first pass):
1. `B1-BKT1 cell1_positive_carrier`:
   - include all `cell1` lanes classified as `anchor_redistributed_positive` (`n=13`).
2. `B1-BKT2 cell1_dark_complements`:
   - include all `cell1` lanes classified as `viable_dark` (`n=14`).
3. `B1-BKT3 iii1_island_and_local_comparators`:
   - include `iii1 narrow_carrier` island lane (`n=1`) plus nearest dark comparators (`n=4`).
   - comparator rule (deterministic):
     - rank `iii1 viable_dark` lanes by tuple distance from island on `(xi,z)` (Manhattan),
     - tie-break by anchor priority (`anchor_a` first), then `xi`, then `z`.
4. `B1-BKT4 z2c_residual_near_threshold_only`:
   - include all `z2c residual_dark_near_threshold` lanes (`n=7`).

First-pass exclusions:
- `z2c dead_flat_dark` lanes are excluded from `B1`.
- other non-residual `z2c` dark strata are excluded from `B1`.
- canonical `s6` holdout rows are excluded from `B1`.

### 18.3A Family-separated run packaging (`4` runs)

To maximize early visibility, `B1` executes as four independent run roots:
1. `B1-R1-cell1-core`:
   - includes `BKT1 + BKT2` (`13 + 14 = 27` cells).
2. `B1-R2-iii1-core`:
   - includes `BKT3` (`5` cells).
3. `B1-R3-z2c-core`:
   - includes `BKT4` (`7` cells).
4. `B1-R4-s6-sentinel`:
   - monitoring-only holdout sentinel (`27` s6 cells) to keep family-separated visibility.
   - `R4` is non-blocking for core class-change gates (`B-SG2/B-SG3`), but must be logged.

### 18.4 Varied controls (B-specific)

Primary intervention:
- `homeostat_mode=off` for all `B1` lanes.

Frozen controls:
- preserve `RC_CORE_XI_SCALE=1.0`, `RC_CORE_ZETA_SCALE=1.0`, `RC_READBACK_BETA_RB=1.0`.
- no geometry edits.
- keep packet/policy/landscape lineage unchanged from matched `A2` baseline lanes.
- keep hash-parity protocol unchanged (`prepare -> expected_hash -> executehash`).

### 18.5 Matrix size and reruns

`B1` totals (subset-first):
- condition cells: `13 + 14 + 5 + 7 = 39`.
- reruns per cell: `n=2`.
- prepare lanes: `39 x 2 = 78`.
- execute lanes pre-hash: `39 x 2 = 78`.
- execute lanes after hash filter: non-empty-hash only, with explicit `NA` retention.

Family-separated dispatch totals (`B1` core + `R4` sentinel):
- launched condition cells: `39 + 27 = 66`.
- launched lanes at `n=2`: `132` prepare lanes and up to `132` pre-hash execute lanes.
- analytical priority remains `B1` core (`39` cells); `R4` is sentinel-only.

`B2` optional totals (full matrix expansion; conditional):
- align to full panel matrix (`48` cells, `n=2`, `96` pre-hash execute lanes) only if `B1` expansion gate passes.

### 18.6 Required protocol

Per selected `B1` condition cell:
1. run prepare (`split_execution_prepare_only`);
2. derive `expected_hash`;
3. run executehash only for non-empty-hash lanes;
4. retain `missing-hash` lanes as admissibility evidence.

`R4` sentinel protocol:
1. same prepare -> expected-hash -> executehash flow.
2. if all `s6` lanes are missing-hash, close `R4` as prepare-side holdout confirmation (no forced execute fallback).

Comparator alignment lock:
- each `B1` lane must link to:
  - matched `A2` lane key (`family, anchor, xi, z, rerun`),
  - regime-atlas class label from `17.19I`.

### 18.7 Required outputs

1. `B1` prepare eligibility map (`hash-ready/missing-hash`) with aligned `A2` comparator columns.
2. `B1` strict split-entry map (`2/2`, `1/2`, `0/2`, `NA`) with aligned `A2` comparator columns.
3. bucket-shift table (`A2` -> `B1`) per curated bucket (`BKT1..BKT4`).
4. family-level effect table:
   - `preserved`, `degraded`, `suppressed`, `mixed`, `null`.
5. expansion decision note:
   - `expand_to_B2_full_matrix=true|false`,
   - evidence reasons linked to gates.
6. explicit retained negatives and suppressed cells.
7. per-run interim summary surface:
   - emit `R1`, `R2`, `R3`, `R4` standalone summaries to enable early-read interpretation without waiting for all runs.

### 18.8 Activation checks and expansion gates

`B-SG0` validity gate:
- completed lanes have `steps_total=1000`, telemetry + closure present.
- hash mapping complete with missing-hash lanes explicit.

`B-SG1` subset-coverage gate:
- all `B1` bucket targets are present with exact planned counts:
  - `BKT1=13`, `BKT2=14`, `BKT3=5`, `BKT4=7`.

`B-SG1b` family-run dispatch gate:
- four run roots exist and are tracked independently:
  - `R1=cell1-core`, `R2=iii1-core`, `R3=z2c-core`, `R4=s6-sentinel`.
- `R4` may be marked `sentinel_complete` or `sentinel_deferred`; this does not block `B-SG2/B-SG3`.

`B-SG2` differential-signal gate (class-changing evidence):
- pass if any of the following holds:
  1. `cell1` positive-vs-dark strict-positive-rate contrast changes by `>=0.20` vs `A2` baseline;
  2. `iii1` island tuple class changes vs baseline, or any `BKT3` dark comparator becomes non-dark (`1/2` or `2/2`);
  3. any `BKT4` (`z2c residual_near_threshold`) lane becomes non-dark (`1/2` or `2/2`) or shows mean `feedback_active_fraction_trace > 0.05`.

`B-SG3` expansion gate:
- `B2` full-matrix expansion is eligible only if:
  - `B-SG0` and `B-SG1` pass for all `B1` lanes,
  - and `B-SG2` passes.

`B-SG4` subset closeout gate:
- `B1` may be closed without `B2` only if:
  - `B-SG0` and `B-SG1` pass,
  - `B-SG2` fails,
  - and non-expansion rationale is explicitly recorded.

`B-SG5` batch success gate:
- either:
  - `B1` closeout path (`B-SG4`) is satisfied,
  - or `B2` is executed and passes its validity/comparator gates;
- null/negative outcomes retained.

### 18.9 Interpretation guardrails

1. `B` is a comparator batch; it is not a promotion lane.
2. `B1` subset findings are authoritative for first-pass interpretation; do not infer full-panel behavior unless `B2` is activated.
3. suppression under homeostat-off is an effect-map finding, not a verdict upgrade/downgrade.
4. class conclusions must be reported bucket-first (`BKT1..BKT4`) before pooled family rates.
5. report `R4` (`s6` sentinel) separately from core class-change conclusions.

### 18.10 24F-B definition checks

| Check ID | Required assertion | Pass rule |
|---|---|---|
| `24F-B-K1` | `B` is explicitly defined as homeostat-off comparator with subset-first execution | role and phase lock are explicit in `18.1-18.2` |
| `24F-B-K2` | `B1` curated subset buckets are explicit and deterministic | bucket definitions and comparator rule are explicit in `18.3` |
| `24F-B-K3` | homeostat-off intervention is explicit and isolated | `homeostat_mode=off` with frozen other controls in `18.4` |
| `24F-B-K4` | `B1` size and rerun count are explicit | `39` cells, `78` prepare, `78` pre-hash execute, `n=2` in `18.5` |
| `24F-B-K5` | `B2` full-matrix expansion is explicitly conditional | `B2` only via `B-SG3` in `18.5` and `18.8` |
| `24F-B-K6` | hash-parity protocol is explicit | prepare -> executehash flow defined in `18.6` |
| `24F-B-K7` | `A2` comparator alignment is mandatory for subset lanes | lane-key + atlas-class alignment is explicit in `18.6` |
| `24F-B-K8` | machine-checkable subset and expansion gates are explicit | `B-SG0..B-SG5` are defined |
| `24F-B-K9` | non-promotional scope boundary is explicit | guardrails in `18.9` |
| `24F-B-K10` | family-separated 4-run dispatch is explicit | `18.3A` and `B-SG1b` define `R1..R4` packaging and status handling |

### 18.11 Activation condition

`24F-B1` may be activated only after:
1. `A2` synthesis is complete,
2. `A3` is either completed or explicitly skipped,
3. and a short prior-review note confirms `B` still addresses an unresolved comparator question.
4. activation record includes `family_separate_4run=true` and `R1..R4` run-root ids.

`24F-B2` (full matrix) may be activated only if:
1. `B-SG3` passes,
2. expansion is explicitly recorded as higher-value than direct transition to `C`,
3. and the same governance discipline is retained.

### 18.12 `B1-R1` interim prepare geometry signal (`cell1`, `A2 -> B`) (`v1`)

Status:
- `24F-B1-R1-prepare-compare status=complete_v1`.
- role: first `B`-phase interim signal on `cell1` prepare geometry/pressure before execute closeout.

Artifact anchors:
1. `outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_prepare_geometry_compare_v1.json`
2. `outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_prepare_geometry_compare_v1.md`
3. builder:
   - `experiments/scripts/p24f_b1_r1_a2_prepare_geometry_compare.py`

Scope lock:
1. compare-only: `A2(homeostat=domain)` vs `B1-R1(homeostat=off)` on matched `cell1` lane keys.
2. prepare-side geometry/coupling/pressure read only.
3. no execute/topology promotion.

Coverage/integrity:
1. matched lane rows: `27`.
2. matched run pairs: `54`.
3. checks: `all_pass=true`.

Result summary:
1. admissibility surface is preserved:
   - `delta_non_empty_total=0` at `anchora`, `anchorb`, and `anchorc`.
2. class distribution is dominated by:
   - `geometry_reorganized_no_admissibility_shift` (`25/27`) with `2/27` `null`.
3. anchor sensitivity is strongly non-uniform:
   - `anchorb`:
     - support-shape score `0.1073`,
     - coupling-support reorg score `1.4346`,
     - prepare-dynamics shift score `0.1437`,
     - regularization shift effectively zero.
   - `anchora`:
     - support-shape `0.0268`,
     - coupling-support reorg `0.1924`,
     - prepare-dynamics shift `0.0164`,
     - regularization shift zero.
   - `anchorc`:
     - support-shape `0.00922`,
     - coupling-support reorg `0.1923`,
     - prepare-dynamics shift `0.00443`,
     - regularization shift zero.
4. aggregate means:
   - support-shape `0.04775`,
   - coupling-support reorg `0.60643`,
   - prepare-dynamics shift `0.05485`,
   - regularization shift `~0`.

Bounded interpretation lock:
1. for `cell1` in this first `B` step, `homeostat_mode=off` is not acting as a prepare-eligibility destroyer.
2. the dominant effect is geometry/coupling reorganization with admissibility preserved.
3. the effect is anchor-dependent, with `anchorb` as the dominant prepare-sensitive anchor.
4. the signal is structural (geometry/coupling redistribution), not regularization-driven.
5. this supports subset-first `B` strategy as high-value and discriminative.

Operational implication lock:
1. inside `B1-R1`, prioritize `cell1 anchorb` as the highest-value early execute follow-up read.
2. keep `anchora`/`anchorc` as lower-perturbation comparators.
3. retain this as interim `B` evidence only until execute closeout is complete.

### 18.13 `B1-R1` execute closeout (`cell1`, `A2 -> B`) (`v1`)

Status:
- `24F-B1-R1-execute-compare status=complete_v1`.
- role: first execute-stage `B` comparator closeout on the `cell1` core subset.

Artifact anchors:
1. `outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json`
2. `outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.md`
3. builder:
   - `experiments/scripts/p24f_b1_r1_a2_execute_compare.py`

Scope lock:
1. compare-only: `A2(homeostat=domain)` vs `B1-R1(homeostat=off)` on matched `cell1` execute lane keys.
2. execute-competence read only (`split_semantic`/feedback regime surface); no topology promotion.
3. `R1` subset only; no extrapolation to `R2/R3/R4`.

Coverage/integrity:
1. run rows: `54` (`27` lanes x `2` reruns).
2. lane rows: `27` (`9` per anchor).
3. checks: `all_pass=true`.

Result summary:
1. `B1-R1` strict execute surface is fully positive:
   - strict totals: `2/2=27`,
   - per anchor: `anchora=9/9`, `anchorb=9/9`, `anchorc=9/9`.
2. feedback-active surface remains high across anchors:
   - mean `appendix_c_split_feedback_active_fraction`:
     - `anchora=0.94`,
     - `anchorb=0.98`,
     - `anchorc=0.97`.
3. matched `A2 -> B1-R1` transition surface:
   - `2/2 -> 2/2`: `13`,
   - `0/2 -> 2/2`: `14`,
   - `2/2 -> 0/2`: `0`.
4. fixed-tuple selector surface collapses under `B1-R1`:
   - full tuples: `9`,
   - selector events in `A2`: `9/9`,
   - selector events in `B1-R1`: `0/9`,
   - all `B1-R1` triplets become `2/2|2/2|2/2`.

Bounded interpretation lock:
1. for `cell1` in current `R1` scope, `homeostat_mode=off` is class-changing at execute:
   - all previously dark `A2` lanes lift to strict `2/2`,
   - all previously positive `A2` lanes remain strict `2/2`.
2. for `cell1`, anchor-redistributed execute competence observed in `A2` collapses to uniform competence under `B1-R1`.
3. this is an execute-competence comparator result only; it does not upgrade topology transition claims.

Operational implication lock:
1. `R1` provides a strong subset signal (`B-SG2` evidence present for `cell1` class shift).
2. proceed with family-separated `R2`/`R3` reads to determine whether `homeostat=off`:
   - broadens narrow-carrier behavior (`iii1`),
   - or changes stratified suppression structure (`z2c residual-near-threshold`).
3. keep `R4` as sentinel-only (`s6`) and preserve non-promotional comparator discipline.

### 18.14 `B1-R2` execute closeout (`iii1`, `A2 -> B`) (`v1`)

Status:
- `24F-B1-R2-execute-compare status=complete_v1`.
- role: second family-separated `B` execute comparator closeout on `iii1` core subset.

Artifact anchors:
1. `outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json`
2. `outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.md`
3. builder:
   - `experiments/scripts/p24f_b1_r2_a2_execute_compare.py`

Scope lock:
1. compare-only: `A2(homeostat=domain)` vs `B1-R2(homeostat=off)` on selected `iii1` lane keys (`n=5`).
2. selected subset is fixed by `R2` manifest:
   - island lane (`narrow_carrier`) + nearest dark comparators (`n=4`).
3. execute-competence read only (`split_semantic`/feedback regime surface); no topology promotion.

Coverage/integrity:
1. selected lanes: `5` (`anchora=2`, `anchorb=2`, `anchorc=1`), reruns `n=2`.
2. execute run rows: `10`.
3. hash-build parity:
   - `anchora rows=4 missing_hashes=0`,
   - `anchorb rows=4 missing_hashes=0`,
   - `anchorc rows=2 missing_hashes=0`.
4. checks: `all_pass=true`.

Result summary:
1. `B1-R2` strict execute surface is fully positive on selected lanes:
   - strict totals: `2/2=5`.
2. matched `A2 -> B1-R2` transitions:
   - `0/2 -> 2/2`: `4`,
   - `2/2 -> 2/2`: `1`,
   - `2/2 -> 0/2`: `0`.
3. island tuple cross-anchor broadening:
   - tuple `(xi100,z100)` in `A2`: `2/2|0/2|0/2`,
   - tuple `(xi100,z100)` in `B1-R2`: `2/2|2/2|2/2`.
4. anchor means (run-level feedback-active fraction):
   - `anchora=0.89`,
   - `anchorb=0.96`,
   - `anchorc=0.86`.

Bounded interpretation lock:
1. in selected `iii1` scope, `homeostat=off` is class-changing at execute:
   - all four dark comparator lanes lift to strict `2/2`,
   - the original island lane remains strict `2/2`.
2. the `A2` narrow-island anchor pattern broadens across anchors on the selected tuple neighborhood under `B1-R2`.
3. this remains an execute-competence comparator result only; it does not upgrade topology transition claims.

Operational implication lock:
1. `R2` provides a second positive subset signal (`B-SG2`) alongside `R1`.
2. proceed to `R3` (`z2c residual_near_threshold`) before any `B2` expansion decision.
3. keep `R4` sentinel independent and non-blocking for class-change gates.

### 18.15 `B1-R3` execute closeout (`z2c residual_near_threshold`, `A2 -> B`) (`v1`)

Status:
- `24F-B1-R3-execute-compare status=complete_v1`.
- role: third family-separated `B` execute comparator closeout on `z2c residual_dark_near_threshold` subset.

Artifact anchors:
1. `outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json`
2. `outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.md`
3. builder:
   - `experiments/scripts/p24f_b1_r3_a2_execute_compare.py`

Scope lock:
1. compare-only: `A2(homeostat=domain)` vs `B1-R3(homeostat=off)` on selected `z2c residual_dark_near_threshold` lane keys (`n=7`).
2. selected subset is fixed by `R3` manifest:
   - `anchora=5`, `anchorc=2`, `anchorb=0`.
3. execute run was sharded for parallel dispatch:
   - `anchora` split into `3` shards (`4+3+3` runs),
   - `anchorc` one shard (`4` runs),
   - same matched lane-key scope preserved.
4. execute-competence read only (`split_semantic`/feedback regime surface); no topology promotion.

Coverage/integrity:
1. selected lanes: `7`, reruns `n=2` (`14` run rows total).
2. hash-build parity:
   - `anchora rows=10 missing_hashes=0`,
   - `anchorc rows=4 missing_hashes=0`.
3. checks: `all_pass=true`.

Result summary:
1. `B1-R3` strict execute surface:
   - strict totals:
     - `2/2=5`,
     - `1/2=1`,
     - `0/2=1`.
2. matched `A2 -> B1-R3` transitions:
   - `0/2 -> 2/2`: `5`,
   - `0/2 -> 1/2`: `1`,
   - `0/2 -> 0/2`: `1`.
3. anchor-local strict shape:
   - `anchora`: `2/2=3`, `1/2=1`, `0/2=1`.
   - `anchorc`: `2/2=2`.
4. run-level feedback-active means:
   - `anchora=0.616`,
   - `anchorc=0.90`.

Bounded interpretation lock:
1. in selected `z2c residual_near_threshold` scope, `homeostat=off` yields substantial but non-uniform lift from an all-dark `A2` baseline.
2. selected `z2c` rows remain internally heterogeneous under `B1-R3`:
   - full competence (`2/2`), partial competence (`1/2`), and dark (`0/2`) coexist.
3. this remains an execute-competence comparator result only; it does not upgrade topology transition claims.

Operational implication lock:
1. `R3` confirms that `z2c` residual class is not fixed-dark under `homeostat=off`, but it also does not collapse to uniformly positive behavior.
2. combined `R1+R2+R3` now provide class-changing evidence across all core buckets with different response signatures:
   - `R1`: full lift (`cell1`),
   - `R2`: full lift (`iii1` selected scope),
   - `R3`: mixed lift (`z2c residual`).
3. proceed to `R4` sentinel logging and then perform `B1` integrated gate read (`B-SG2/B-SG3`) before any `B2` decision.

### 18.16 `B1-R4` sentinel closeout (`s6`, prepare-holdout confirmation) (`v1`)

Status:
- `24F-B1-R4-sentinel status=complete_v1`.
- role: non-blocking `s6` sentinel closeout under `homeostat=off`.

Artifact anchors:
1. `outputs/p22/S24f-b1-r4-s6-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
2. `outputs/p22/S24f-b1-r4-s6-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
3. `outputs/p22/S24f-b1-r4-s6-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json`
4. hash maps:
   - `outputs/p22/S24f-b1-r4-s6-execute-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchora_prepare_hash_map_v1.json`
   - `outputs/p22/S24f-b1-r4-s6-execute-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorb_prepare_hash_map_v1.json`
   - `outputs/p22/S24f-b1-r4-s6-execute-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorc_prepare_hash_map_v1.json`

Scope lock:
1. sentinel-only closeout (`R4` non-blocking for `B-SG2/B-SG3`).
2. prepare-holdout confirmation path only; no execute promotion.
3. no topology/claim-lane promotion.

Coverage/integrity:
1. prepare coverage:
   - `anchora=18`, `anchorb=18`, `anchorc=18` (`54` total runs).
2. prepare checks:
   - all three summaries report `all_pass=true`.
3. hash-build parity:
   - `anchora rows=18, missing_hashes=18`,
   - `anchorb rows=18, missing_hashes=18`,
   - `anchorc rows=18, missing_hashes=18`.

Result summary:
1. `R4` sentinel remained pure prepare holdout under `homeostat=off`.
2. execute eligibility count is zero:
   - non-empty expected-hash rows: `0/54`,
   - missing-hash rows: `54/54`.
3. no execute lanes are authorized for `R4`.

Bounded interpretation lock:
1. within current `B1` condition family, canonical `s6` remains a prepare-side holdout sentinel even when homeostat is disabled.
2. this sentinel result is consistent with prior `A2` holdout classification and does not alter core `R1-R3` class-change reads.
3. `R4` remains monitoring evidence only and must be reported separately from core bucket conclusions.

Operational implication lock:
1. `R4` is closed as `sentinel_complete`.
2. proceed to integrated `B1` gate read (`B-SG2/B-SG3`) using core runs `R1-R3`.
3. do not run `R4` execute fallback because sentinel closeout condition is satisfied (`all missing-hash`).

### 18.17 `B1` integrated gate read closeout (`R1..R4`, `B-SG0..B-SG5`) (`v1`)

Status:
- `24F-B1-integrated-gate-read status=complete_v1`.
- decision state: `B2_eligible_decision_required`.

Artifact anchors:
1. `outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports/p24f_b1_integrated_gate_read_v1.json`
2. `outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports/p24f_b1_integrated_gate_read_v1.md`
3. builder:
   - `experiments/scripts/p24f_b1_build_integrated_gate_read.py`

Scope lock:
1. integrate `R1..R4` results into machine-checkable `B-SG0..B-SG5`.
2. comparator/gate read only; no topology or promotion-lane claims.
3. preserve `R4` as sentinel-only, non-core class-change evidence.

Gate result summary:
1. validity/coverage:
   - `B-SG0=true`,
   - `B-SG1=true`,
   - `B-SG1b=true`.
2. differential signal:
   - `B-SG2=true` (all three criteria pass):
     - `cell1` class-contrast delta: `1.0`,
     - `iii1` dark-comparator non-dark present: `true`,
     - `z2c residual` non-dark present: `true` (`feedback_mean=0.6971`).
3. expansion path:
   - `B-SG3=true` (`B2` expansion eligible),
   - `B-SG4=false` (subset-closeout path not selected because `B-SG2=true`),
   - `B-SG5=false` (no `B2` execution yet).

Integrated coverage/evidence notes:
1. subset coverage equals plan:
   - `BKT1=13`, `BKT2=14`, `BKT3=5` (`island=1`, `dark comparators=4`), `BKT4=7`.
2. sentinel coverage:
   - `R4` remains `sentinel_complete` (`all missing-hash`).
3. hash/accounting completeness:
   - `hash_maps_complete=true`,
   - `hash_missing_mappings_total=0`,
   - `hash_rows_total=118`.

Bounded interpretation lock:
1. `B1` subset produced nontrivial class-changing comparator signal across all core buckets (`R1/R2/R3`), while `R4` remains holdout sentinel and non-blocking.
2. under current gate policy, this read authorizes expansion eligibility (`B-SG3=true`) but does not auto-run `B2`.
3. this closeout remains stage-local to admissibility/execute-competence mapping and does not alter topology-stage authority.

Operational implication lock:
1. `B1` subset tranche execution is complete and integrated.
2. next decision is branch-level:
   - either activate `B2` (eligible expansion path),
   - or explicitly record a governance decision to defer/skip `B2` despite eligibility.
3. no additional `B1` lane reruns are required for gate completeness.

Detailed interpretation addendum:
1. closeout-strength lock:
   - this integrated read is a strong closeout because coverage/validity and differential signal both hold at machine-checkable gate level.
2. gate-chain lock:
   - `B-SG2=true` implies `B-SG3=true` in this policy frame; therefore `B2` is explicitly eligible.
3. eligibility-vs-activation lock:
   - `B-SG3=true` authorizes expansion but does not auto-activate it; branch decision remains explicit governance work.
4. multi-bucket signal lock:
   - class-change signal is cross-bucket (`cell1`, `iii1`, `z2c residual`) and therefore not reducible to a single-family anomaly.
5. sentinel-role lock:
   - `R4/s6` remains sentinel-only and non-blocking; it constrains overread ("not everything turns on") without vetoing eligibility.
6. bounded synthesis lock:
   - disabling homeostasis under this subset produces non-uniform but sufficient class-changing comparator signal to authorize expansion eligibility.
7. decision handoff lock:
   - next action is not additional gate interpretation; it is explicit branch choice (`activate B2` vs `defer/skip despite eligibility`).

### 18.18 `B1` full A2↔B1 internal-dynamics synthesis (`v1`)

Status:
- `24F-B1-18.18 status=complete_v1`.
- role: post-`B1` comparative synthesis across prepare geometry, readback/coupling, admissibility, and execute transitions.

Artifact anchors:
1. synthesis JSON:
   - `outputs/p22/S24f-b1-18_18-internal-dynamics-synthesis-2026-04-08-r1/reports/p24f_b1_18_18_internal_dynamics_synthesis_v1.json`
2. synthesis markdown:
   - `outputs/p22/S24f-b1-18_18-internal-dynamics-synthesis-2026-04-08-r1/reports/p24f_b1_18_18_internal_dynamics_synthesis_v1.md`
3. builder:
   - `experiments/scripts/p24f_b1_build_18_18_internal_dynamics_synthesis.py`

Scope lock:
1. full internal-dynamics synthesis from already executed `A2`/`B1` artifacts only.
2. stage-local comparator interpretation only; no topology or promotion-lane authority drift.
3. `B2` remains explicit decision branch (`eligible`, not auto-run).

Layered synthesis outputs:
1. prepare-side geometry reorganization map:
   - matched run pairs: `132`,
   - matched lane rows: `66`,
   - missing pairs: `0`.
   - family outcomes:
     - `cell1`: `25` reorganized-no-shift, `2` null; `delta_non_empty_total=0`,
     - `iii1`: `3` reorganized-no-shift, `2` null; `delta_non_empty_total=0`,
     - `z2c`: `7` reorganized-no-shift; `delta_non_empty_total=0`,
     - `s6`: `27` reorganized-no-shift; `delta_non_empty_total=0`.
2. readback/coupling-balance map:
   - strongest anchor-local reorganization remains `cell1:anchorb`:
     - `mean_coupling_support_reorg_score=1.4346`,
     - `mean_readback_balance_delta.rb_vs_grad_mean=-0.01154`,
     - `mean_readback_balance_delta.T_rb_rms_mean=0.002085`,
     - `mean_readback_balance_delta.gradC_rms_mean=0.04799`.
   - regularization remains non-dominant across families (`mean_regularization_shift_score` near zero).
3. execute transition atlas (`A2 -> B1`):
   - `cell1`: `13` `stable_positive` + `14` `dark_to_positive`,
   - `iii1`: `1` `stable_positive` + `4` `dark_to_positive`,
   - `z2c`: `5` `dark_to_positive` + `1` `dark_to_partial` + `1` `persistent_dark`,
   - `s6`: `54` `persistent_holdout` (`prepare_holdout->missing_hash`).
4. family-law rewrite (`B-aware`):
   - `CELL1-L2`: broad-but-structured carrier; expands to uniform selected-scope competence under `homeostat=off`,
   - `III1-L2`: narrow `A2` carrier with clear expansion sensitivity under `B1`,
   - `Z2C-L2`: suppressed in `A2` yet recoverable in residual subset, still internally heterogeneous,
   - `S6-L2`: persistent holdout sentinel across `A2/B1`.
5. predictor adaptation memo (`24G` bridge):
   - keep:
     - `prepare_holdout (s6)`,
     - `broad_structured_carrier (cell1)`.
   - split/reclassify:
     - `iii1 narrow_carrier -> expansion-sensitive branch`,
     - `z2c suppressed -> residual-recoverable vs persistent-dark`.
   - objective modes:
     - retain `broad_stability`,
     - add `discovery_sensitive`,
     - add `holdout_filter`.

Machine-check closeout:
1. `B1SYN-K1` integrated gate context present with `B-SG3=true`.
2. `B1SYN-K2` prepare compare pack complete with no missing-pair drift.
3. `B1SYN-K3` execute atlas includes all four families.
4. `B1SYN-K4` family-law synthesis materialized for all four families.
5. `B1SYN-K5` `24G` adaptation memo materialized.
6. synthesis checks: `all_pass=true`.

Bounded interpretation lock:
1. `B1` class-change signal is now mechanistically tied to a full internal-dynamics map rather than tranche-local outcomes only.
2. under `homeostat=off`, admissibility is largely preserved in the tested lanes while internal geometry/coupling organization reweights and execute competence transitions non-uniformly by family.
3. `s6` remains an explicit holdout sentinel; this constrains overread while not invalidating core multi-bucket lift evidence.

Operational implication lock:
1. `B2` remains eligible by gate and now has comparative-mechanistic basis for expansion-shape design.
2. next step is branch design (which `B2` expansion shape to activate), not additional `B1` selective reruns.
3. `24G` updates should consume this memo as bounded guidance, preserving quasi-causal discipline.

Detailed interpretation addendum (2026-04-09):
1. regime-reallocator lock:
   - `homeostat=off` is not a blunt global unlock; it behaves as a selective regime reallocator.
   - observed pattern: prepare admissibility is mostly preserved, internal geometry/coupling reorganizes, and execute competence reallocates by family/subset.
2. prepare-preservation lock:
   - across matched families in `18.18`, `delta_non_empty_total=0` with dominant `geometry_reorganized_no_admissibility_shift`.
   - this indicates `homeostat=off` generally keeps rows in-play at prepare rather than disabling admissibility.
3. structured-nonuniversal lock:
   - `s6` confirms non-universality: prepare reorganizes yet remains holdout (`persistent_holdout` in execute eligibility terms).
   - therefore the mechanism is not “everything turns on.”
4. anchor/family specificity lock:
   - strongest prepare-side mover remains `cell1:anchorb` with large coupling/readback redistribution and near-zero regularization shift.
   - interpretation remains structural (coherence-organization reweighting), not clamp/floor rescue.
5. conversion-rule lock:
   - primary effect is a changed viability->competence conversion:
     - many rows viable-but-dark in `A2` become competent in `B1`,
     - indicating homeostasis participates in selecting which coherent organizations can stabilize into execute competence.
6. family-law refinement lock:
   - `cell1`: broad structured carrier with broadened competence under `homeostat=off`,
   - `iii1`: expansion-sensitive (not only narrow-island),
   - `z2c`: suppressed baseline but recoverable residual subset with retained heterogeneity,
   - `s6`: persistent holdout sentinel.
7. predictor bridge lock:
   - `A2`-trained predictor limits on `iii1`/`z2c` are consistent with newly exposed condition-sensitive expansion/recovery classes.
   - memo update (`broad_stability` + `discovery_sensitive` + `holdout_filter`) remains the correct bounded adaptation.
8. concise synthesis lock:
   - `homeostat=off` acts as selective release/reallocation of internal coherence constraints:
     - prepare viability preserved,
     - geometry/readback-coupling reorganized,
     - execute competence broadened/unlocked in some families/subsets,
     - true holdouts retained.

## 19. 24F-C guided follow-on design block (provisional; domain-scale policy only)

Status:
- `24F-C design_status=implemented_v1`.
- `24F-C execution_status=complete_v1`.
- `24F-C activation_dependency=satisfied_via_24F-B1_18_18_review`.
- `24F-C role=domain_scale_policy_sensitivity`.

### 19.1 Batch identity

- `batch_id`: `24f_c_domain_scale_policy_sensitivity_v1`
- `role`: isolate domain-scale policy effects while keeping `xi/zeta` fixed.

### 19.2 Purpose

`24F-C` asks how domain-scale policy choices change admissibility and split-semantic expression across the fixed panel.

Question set:
1. which families are policy-sensitive on execute admissibility (`missing-hash` <-> `hash-ready`)?
2. which families are policy-sensitive on strict split-entry (`2/2`, `1/2`, `0/2`) once admissible?
3. does domain policy broaden/narrow the conditional responder windows identified in `A1`?

### 19.3 Frozen panel and anchor conditions

Panel remains fixed:
- `cell1`, canonical `s6`, `iii1`, `z2c`.

Anchors (from `A1` synthesis):
1. `anchor_a`: `domain_adapt_interval=25`, `spark_threshold_closure_slope=0.35`
2. `anchor_b`: `domain_adapt_interval=10`, `spark_threshold_closure_slope=0.50`
3. `anchor_c`: `domain_adapt_interval=50`, `spark_threshold_closure_slope=0.35`

### 19.4 Varied knobs and frozen controls

Varied policy cells:
1. `policy_cell_1`: `domain_mode=adaptive`, `domain_adapt_strength=0.15`
2. `policy_cell_2`: `domain_mode=adaptive`, `domain_adapt_strength=0.30` (A1-equivalent baseline)
3. `policy_cell_3`: `domain_mode=adaptive`, `domain_adapt_strength=0.45`
4. `policy_cell_4`: `domain_mode=fixed` (domain adaptation disabled)

Frozen controls:
- `RC_CORE_XI_SCALE=1.0`
- `RC_CORE_ZETA_SCALE=1.0`
- `RC_READBACK_BETA_RB=1.0`
- same packet/policy lineage as `A1`
- no geometry edits

### 19.4A Core v22 policy surface (fixed vs tunable)

Current v22 domain-scale policy uses:
1. live-field inputs:
   - `structured_density` and `grad_rms`.
2. fixed normalizers/weights/clamps in pressure construction:
   - `pressure_t = 0.5*clamp(structured_density/0.25,0,1) + 0.5*clamp(grad_rms/1.0,0,1)`.
3. scale rule:
   - `scale_delta = DOMAIN_SCALE_GAIN * domain_adapt_strength * pressure_t`.
4. code constant:
   - `DOMAIN_SCALE_GAIN = 0.15`.
5. cadence gate:
   - updates only when `step % domain_adapt_interval == 0`.

Interpretation lock for `C`:
- this block is provisional so policy-cell choices may be revised after `A2/B` if results suggest that fixed-normalizer/weight assumptions, not only `domain_adapt_strength` or cadence, dominate observed behavior.

### 19.5 Matrix size and reruns

Policy grid:
- `4` policy cells.

Per policy cell:
- `3` anchors x `4` families = `12` prepare cells.
- `n=2` reruns per cell.

Totals:
- prepare lanes: `4 x 12 = 48`.
- execute lanes before hash filtering: `48 x 2 = 96`.

### 19.6 Required protocol (hash-parity protected)

For each policy cell and anchor:
1. run prepare (`split_execution_prepare_only`);
2. derive `expected_hash`;
3. run executehash where hash is non-empty;
4. retain both reruns and all negatives.

### 19.7 Required outputs

1. domain-policy admissibility map:
   - hash-ready/missing-hash transitions vs `A1` baseline policy cell (`adaptive`, `strength=0.30`).
2. domain-policy strict split-entry map:
   - `2/2`, `1/2`, `0/2`, `NA` per family/anchor/policy cell.
3. response-class transition table (`A1` -> `C`) per family.
4. policy-sensitivity summary:
   - `promote`, `suppress`, `fragility_increase`, `null`, `mixed`.
5. retained null/negative table.

### 19.8 Activation checks (if activated)

`C-G0` validity gate:
- executed lanes complete at `steps_total=1000`;
- telemetry + closure rows present;
- hash-mapping completeness explicit.

`C-G1` admissibility-shift gate:
- at least one family shows a rerun-stable admissibility shift vs baseline policy cell.

`C-G2` expression-shift gate:
- at least one execute-admissible family shows rerun-stable split-entry class shift vs baseline policy cell.

`C-G3` batch success gate:
- `C-G0` complete for all policy cells;
- at least one of `C-G1`/`C-G2` is satisfied;
- null and negative outcomes retained explicitly.

### 19.9 Interpretation guardrails

1. `C` is domain-policy sensitivity mapping, not promotion.
2. admissibility shifts and expression shifts must be reported separately.
3. `C` remains split-semantic/admissibility scoped unless a separate topology gate is added.

### 19.10 24F-C definition checks

| Check ID | Required assertion | Pass rule |
|---|---|---|
| `24F-C-K1` | `C` is explicitly domain-scale-policy-only | role/purpose are explicit in `19.1-19.2` |
| `24F-C-K2` | panel and anchor conditions are explicit and A1-derived | families + anchor set pinned in `19.3` |
| `24F-C-K3` | policy cells are explicit and include adaptive + fixed modes | `19.4` defines the four policy cells |
| `24F-C-K4` | `xi/zeta` and read-back are frozen | controls pinned in `19.4` |
| `24F-C-K5` | matrix size and reruns are explicit | `48` prepare, `96` pre-hash execute, `n=2` in `19.5` |
| `24F-C-K6` | hash-parity protocol is explicit | prepare -> executehash flow in `19.6` |
| `24F-C-K7` | admissibility and expression outputs are separated | both maps required in `19.7` |
| `24F-C-K8` | machine-checkable gates are explicit | `C-G0..C-G3` all defined |

### 19.11 Activation condition

`24F-C` may be activated only after:
1. `B` synthesis is complete,
2. a policy-surface review confirms the selected `C` cells still target the dominant unresolved mechanism,
3. and activation is explicitly recorded as still informative vs a revised `C` cell set.

### 19.12 24F-C execution + policy-synthesis closeout (`v1`) (2026-04-09)

Status:
- `24F-C-19.12 status=complete_v1`.
- gate state: `C-G0=true`, `C-G1=true`, `C-G2=true`, `C-G3=true`.

Artifact anchors:
1. prepare hash-eligibility artifact:
   - `outputs/p22/S24f-c-prepare-dispatch-2026-04-09-r1/reports/p24f_c_prepare_executehash_eligibility_v1.json`
2. execute dispatch + lane accounting:
   - `outputs/p22/S24f-c-execute-dispatch-2026-04-09-r1/logs/dispatch_summary.tsv`
3. policy synthesis artifact:
   - `outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.json`
   - `outputs/p22/S24f-c-19_12-policy-synthesis-2026-04-09-r1/reports/p24f_c_19_12_policy_synthesis_v1.md`
4. builder:
   - `experiments/scripts/p24f_c_build_19_12_policy_synthesis.py`

Execution integrity note:
1. execute interruption left four cells with lane-complete telemetry but partial reports (`2` rows).
2. lane-only missing-case reruns were completed and reports were reconstructed from logs/telemetry for:
   - `pc3_adapt045_anchorc`,
   - `pc4_fixed000_anchora`,
   - `pc4_fixed000_anchorb`,
   - `pc4_fixed000_anchorc`.
3. post-reconstruction state:
   - all `12/12` execute cells have `8` closure rows each (`96` total),
   - telemetry sidecars are clean (`orphan_sidecars=0`).

Coverage summary:
1. matrix coverage:
   - `4` policy cells x `3` anchors x `4` families x `2` reruns.
2. prepare eligibility:
   - `96` prepare lanes total,
   - `76/96` non-empty-hash lanes.
3. execute coverage:
   - `12/12` run cells complete/pass,
   - `96/96` execute rows present.

Policy-effect map (`pc2_adapt030` baseline):
1. `cell1`:
   - admissibility unchanged (`2/2` in all cells),
   - strict split-entry unchanged (`2/2` in all cells),
   - label: `null`.
2. `iii1`:
   - admissibility unchanged (`2/2` in all cells),
   - strict split-entry unchanged (`2/2` in all cells),
   - label: `null`.
3. `s6`:
   - baseline remains dark at `anchor_a/b/c` under `pc2`,
   - policy unlocks appear at:
     - `anchor_b`: `pc3` and `pc4` (`0/2 -> 2/2`),
     - `anchor_c`: `pc4` (`0/2 -> 2/2`),
   - label: `promote`.
4. `z2c`:
   - baseline suppression is localized to `anchor_b` under `pc2` (`0/2`),
   - policy restores `anchor_b` at:
     - `pc1`, `pc3`, `pc4` (`0/2 -> 2/2`),
   - all other anchor/policy cells remain `2/2`,
   - label: `promote`.

Gate closeout:
1. `C-G0=true`:
   - complete execute telemetry/rows at `steps_total=1000`,
   - hash mapping explicitly materialized.
2. `C-G1=true`:
   - rerun-stable admissibility shifts exist (`s6`, `z2c`).
3. `C-G2=true`:
   - rerun-stable strict split-entry shifts exist (`s6`, `z2c`).
4. `C-G3=true`:
   - validity + shift criteria satisfied with retained negatives/nulls (`10` rows retained).

Bounded interpretation lock:
1. domain-scale policy is not a blunt global unlock in this batch.
2. policy acts as a selective regime reallocator:
   - prepare admissibility is preserved for most cells,
   - execute competence reallocates by family and anchor.
3. non-universality is explicit:
   - `s6` remains dark in multiple cells (e.g., all `anchor_a` policy cells),
   - only specific policy/anchor combinations unlock `s6` and `z2c`.
4. this remains stage-local (`admissibility/split-semantic`) and does not alter topology-stage authority.

Detailed interpretation addendum (extended, 2026-04-09):
1. robust-family lock:
   - `cell1` and `iii1` are policy-robust in this sweep:
     - admissibility remains `2/2` across all policy cells and anchors,
     - strict split-entry remains `2/2` across all policy cells and anchors.
   - implication: domain-scale policy is not the dominant limiting factor for these already-competent families under current envelope/coupling posture.
2. constrained-family lock:
   - policy sensitivity is concentrated in constrained families/subsets (`s6`, `z2c`), not globally distributed.
   - `s6` unlocks are localized (`anchor_b` at `pc3/pc4`, `anchor_c` at `pc4`), while `anchor_a` remains dark.
   - `z2c` sensitivity is concentrated at `anchor_b`, where baseline `pc2` dark state is restored to `2/2` by `pc1/pc3/pc4`.
3. anchor-conditioned lock:
   - policy effects are anchor-specific, not only family-specific; anchor identity conditions where competence shifts can occur.
4. non-monotone policy lock:
   - observed shifts are not monotone in adaptive strength (`0.15 -> 0.30 -> 0.45`) and are not explainable as a simple scalar-gain continuum.
   - `pc4_fixed000` behaves as a qualitatively distinct regime in this batch (not merely “adaptive strength = 0” endpoint).
5. regime-allocation lock:
   - best system-level interpretation is regime allocation/reallocation:
     - policy changes which local family-anchor pockets can stabilize into execute competence,
     - rather than uniformly increasing or decreasing competence across the panel.
6. `B1` vs `C` contrast lock:
   - compared with `B1` (`homeostat=off`) broader release behavior, `C` appears narrower and more surgical:
     - broad families stay stable,
     - constrained pockets are selectively unlocked.
7. downstream bridge lock:
   - `24F-D` should prioritize tuple reuse from these policy-sensitive pockets for readback-specific probing.
   - predictor updates should be policy-conditioned where class transitions depend on policy cell despite stable families elsewhere.

Detailed interpretation addendum (cadence-focused, 2026-04-09):
1. cadence mapping lock:
   - `anchor_b` represents more frequent adaptation (`domain_adapt_interval=10`),
   - `anchor_a` medium cadence (`25`),
   - `anchor_c` less frequent adaptation (`50`).
2. cadence-robust family lock:
   - `cell1` and `iii1` remain `2/2` across all anchors/policy cells; no class-level cadence preference appears in this batch.
   - implication: cadence does not determine competence class for already-competent families under this `C` sweep.
3. cadence-sensitive family lock (`z2c`):
   - strongest cadence sensitivity is localized to `anchor_b`:
     - baseline `pc2` is dark (`0/2`) only there,
     - `pc1/pc3/pc4` restore the same anchor pocket to `2/2`.
   - interpretation: more frequent adaptation can host a policy-sensitive bottleneck in constrained families/subsets.
4. conditional cadence-policy lock (`s6`):
   - `s6` shows no simple cadence monotonicity:
     - unlocks occur at `anchor_b` (`pc3/pc4`) and `anchor_c` (`pc4`),
     - `anchor_a` remains dark across all policy cells.
   - interpretation: `s6` is edge-condition compatible, not medium-baseline compatible.
5. non-monotone policy surface lock:
   - domain-policy effects are not ordered by simple “more vs less adaptation” rules.
   - middle adaptive baseline (`pc2`) can be worse than both lower/higher adaptive strengths and fixed mode in constrained pockets.
6. fixed-policy distinction lock:
   - `pc4_fixed000` behaves as a distinct regime class in this batch, not merely the `adapt_strength=0` endpoint.
7. anchor-probe lock:
   - `anchor_b` is the dominant policy-sensitivity probe anchor in `C`; most class-changing events concentrate there.
8. retained-negative value lock:
   - negative rows are mechanistically informative (not bookkeeping), defining persistent dark sectors and localized suppression pockets.
9. concise cadence conclusion:
   - `C` supports a regime-allocation view: cadence/policy changes selectively reassign which family-anchor pockets stabilize into execute competence, rather than globally scaling competence.

Operational implication lock:
1. `24F-C` is closed as complete for the guided provisional block.
2. downstream planning should consume `C` as domain-policy sensitivity evidence for:
   - `24F-D` tuple reuse/readback checks,
   - predictor bridge updates where policy-conditioned class shifts matter.
3. no additional `24F-C` reruns are required for gate completeness.

## 20. 24F-D guided follow-on design block (provisional)

Status:
- `24F-D design_status=implemented_v1_provisional_guidance`.
- `24F-D execution_status=reuse_first_phase_ready`.
- `24F-D activation_dependency=satisfied_via_A2_B_C_19_12_complete`.
- `24F-D design_basis=A_B_C_artifact_reuse_then_conditional_intervention`.

### 20.1 Batch identity

- `batch_id`: `24f_d_readback_case_reuse_v1`
- `role`: read-back comparative sensitivity map using reused case tuples first, with optional targeted intervention.

### 20.2 Purpose

`24F-D` maps read-back sensitivity across families using existing `A/B/C` artifacts first (`beta_rb=1.0` baseline), then runs targeted read-back interventions only if unresolved questions remain.

Question:
1. across fixed case tuples, how do read-back-linked observables and competence classes vary under existing `beta_rb=1.0` conditions across experiments/policies?
2. for unresolved tuples only, does changing read-back gain (`beta_rb`) alter admissibility and/or split-semantic expression in class-informative ways?

### 20.3 Reused-case input rule (A/B/C ledger)

Case tuples must be selected from prior batch outputs and labeled by response class.

Required tuple classes:
1. robust responder tuple
2. conditional responder tuple
3. suppressed tuple
4. admissibility-limited holdout tuple (prepare-side anchor)

Preferred source order:
1. primary targets: `C` policy-sensitive boundary tuples (`z2c@anchorb`, `s6` unlock-vs-dark contrasts);
2. secondary targets: `B` expansion-sensitive tuples (`iii1` B-expanded subset);
3. tertiary controls: robust/null families (`cell1`, policy-stable `iii1`) as calibration only.

Current `D-v1` prioritized reuse pack:
1. primary bucket (`z2c@anchorb`, policy-sensitive recovery boundary):
   - dark baseline: `z2c / anchorb / pc2_adapt030`,
   - recovered positives: `z2c / anchorb / pc1_adapt015`, `pc3_adapt045`, `pc4_fixed000`.
2. secondary bucket (`s6`, holdout-to-unlock contrasts):
   - dark controls: `s6 / anchorb / pc2_adapt030`, `s6 / anchorc / pc2_adapt030`, plus at least one `s6 / anchora / any pc` persistent-dark row,
   - unlocks: `s6 / anchorb / pc3_adapt045`, `s6 / anchorb / pc4_fixed000`, `s6 / anchorc / pc4_fixed000`.
3. tertiary bucket (`iii1`, optional B-aware expansion sensitivity):
   - one `A2` island tuple + one/two `B1` expanded tuples (if needed after primary/secondary reads).
4. optional robust controls:
   - one `cell1` stable-positive tuple,
   - one `iii1` policy-stable positive tuple.

Legacy `A`-seed tuple suggestions remain fallback-only when prioritized `B/C` tuples are unavailable.

### 20.3A `D-v1` concrete reuse pack (locked order)

Core pack (`z2c@anchorb`, policy-sensitive recovery boundary):
1. `z2c / anchorb / pc2_adapt030` (`dark baseline`)
2. `z2c / anchorb / pc1_adapt015` (`recovered positive`)
3. `z2c / anchorb / pc3_adapt045` (`recovered positive`)
4. `z2c / anchorb / pc4_fixed000` (`recovered positive`)

Holdout-to-unlock pack (`s6` contrasts):
5. `s6 / anchorb / pc2_adapt030` (`dark baseline`)
6. `s6 / anchorb / pc3_adapt045` (`unlocked`)
7. `s6 / anchorb / pc4_fixed000` (`unlocked`)
8. `s6 / anchorc / pc2_adapt030` (`dark baseline`)
9. `s6 / anchorc / pc4_fixed000` (`unlocked`)

Optional robust controls (calibration only, non-primary):
10. one `cell1` stable-positive tuple
11. one `iii1` stable-positive tuple

Execution priority lock:
1. evaluate items `1-9` first in `D0` reuse phase.
2. include `10-11` only as calibration controls, not as primary intervention targets.
3. no promotion of robust-null families to primary `D1` intervention scope unless primary/secondary buckets fail to resolve the read-back question.

### 20.4 Varied knob and frozen controls

Read-back policy mode:
1. default reuse mode (`D0`):
   - reuse existing `beta_rb=1.0` artifacts from `A/B/C` as baseline comparator.
2. optional intervention mode (`D1`):
   - run only `RC_READBACK_BETA_RB in {0.0, 2.0}` for flagged unresolved tuples.
3. `beta_rb=1.0` reruns are not required by default and are allowed only for parity repair (missing/invalid baseline artifact for a selected tuple).

Frozen controls:
- preserve source tuple envelope and slope (`domain_adapt_interval`, `spark_threshold_closure_slope`)
- preserve source tuple family and packet lineage
- preserve `RC_CORE_XI_SCALE` and `RC_CORE_ZETA_SCALE` at source tuple values
- no geometry edits

### 20.5 Matrix size and reruns

For `N` selected tuple conditions:
1. `D0` reuse phase:
   - new CUDA lanes: `0` (artifact-only synthesis).
2. `D1` conditional intervention phase (only if triggered):
   - prepare lanes: `N_resolve x 2` (`beta=0.0,2.0`),
   - execute lanes pre-hash: `N_resolve x 2 x 2` (`n=2` reruns).
3. optional parity-repair add-on:
   - `+N_resolve x 1` prepare and `+N_resolve x 1 x 2` execute for `beta=1.0` only when baseline artifact parity is missing.

Initial `D-v1` target:
- `D0`: tuple-ledger synthesis on prioritized buckets (`z2c@anchorb` primary, `s6` unlock-vs-dark secondary, optional `iii1/cell1` controls).
- `D1`: run only for unresolved tuples with explicit trigger reason.

### 20.6 Required protocol

`D0` (required, reuse-first):
1. materialize tuple ledger with exact source artifact lineage (`A/B/C`, family/anchor/policy/packet/env controls).
2. build baseline comparative map from existing `beta_rb=1.0` rows:
   - admissibility class,
   - strict split-entry class,
   - read-back vs gradient/coupling observables where available.
3. classify each tuple as:
   - `resolved_without_intervention`,
   - `requires_intervention`.

`D1` (conditional, trigger-only):
1. run prepare for flagged tuples at `beta=0.0` and `beta=2.0`;
2. derive hash and run executehash where hash is non-empty;
3. keep all `missing-hash` outcomes explicit;
4. retain both reruns and negative outcomes;
5. compare against reused (or parity-repaired) `beta=1.0` baseline.

### 20.7 Required outputs

1. tuple-ledger baseline table (`D0` required):
   - reused artifact provenance and control parity per tuple.
2. baseline read-back comparative table (`D0` required):
   - `hash-ready/missing-hash`, `2/2|1/2|0/2|NA`, and read-back/coupling observables at reused `beta=1.0`.
3. unresolved tuple decision table (`D0` required):
   - `resolved_without_intervention` vs `requires_intervention` with explicit reason.
4. intervention delta table (`D1` conditional):
   - per-tuple `beta=0.0/1.0/2.0` admissibility + expression shifts and sensitivity deltas.
5. retained null/negative table (always required).
6. bucket-level interpretation table (required):
   - primary (`z2c@anchorb`) and secondary (`s6` unlock-vs-dark) conclusions must be stated before tertiary control reads.

### 20.8 Activation checks (if activated)

`D-G0` validity gate:
- tuple ledger complete with explicit source lineage for all selected tuples;
- reused baseline (`beta=1.0`) artifacts are present/usable or explicitly marked missing with reason;
- if `D1` is activated, new lanes complete at `steps_total=1000` with telemetry/closure + hash mapping explicit.

`D-G1` comparative-signal gate (`D0`):
- prioritized-bucket contrasts are materialized from reused baseline artifacts:
  - primary `z2c@anchorb` boundary set present,
  - secondary `s6` unlock-vs-dark set present,
  - with at least one interpretable read-back/competence contrast in either bucket.

`D-G2` escalation-decision gate (`D0`):
- unresolved set is explicitly classified:
  - `no_intervention_required`, or
  - `intervention_required` with tuple list + trigger reasons.

`D-G3` batch success gate:
- `D-G0`, `D-G1`, and `D-G2` satisfied;
- and either:
  1. `intervention_required=false` (reuse-only closeout), or
  2. `intervention_required=true` and `D1` intervention results are completed and recorded.

### 20.9 Interpretation guardrails

1. `D` is read-back efficacy mapping, not claim promotion.
2. `D` remains split-semantic/admissibility-focused unless a separate topology gate is added.
3. admissibility changes (`missing-hash` <-> `hash-ready`) are interpreted separately from expression changes (`2/2`, `1/2`, `0/2`).

### 20.10 24F-D definition checks

| Check ID | Required assertion | Pass rule |
|---|---|---|
| `24F-D-K1` | D uses reused case tuples from prior batches | tuple ledger + source anchors explicit |
| `24F-D-K2` | reuse-first baseline policy is explicit | `beta_rb=1.0` reused by default, intervention-only for unresolved tuples |
| `24F-D-K3` | intervention knob range is explicit | conditional `RC_READBACK_BETA_RB={0.0,2.0}` (plus parity-repair `1.0` only if needed) |
| `24F-D-K4` | source tuple controls are frozen | envelope/slope/family/packet preserved |
| `24F-D-K5` | hash-parity protocol is explicit for intervention mode | prepare -> executehash required when `D1` activated |
| `24F-D-K6` | admissibility and expression outputs are separated | both tables required in outputs |
| `24F-D-K7` | machine-checkable gates are explicit | `D-G0..D-G3` all defined |
| `24F-D-K8` | non-promotional boundary is explicit | guardrails prevent authority drift |
| `24F-D-K9` | tuple targeting prioritizes policy-sensitive boundaries | `z2c@anchorb` primary and `s6` unlock-vs-dark secondary are explicit in `20.3` |

### 20.11 Activation condition

`24F-D` activation policy:
1. `D0` (reuse-first) may activate once `A2`, `B`, and `C` are complete and tuple ledger is materialized from actual outputs.
2. `D1` (new CUDA intervention) activates only if `D-G2` records `intervention_required=true` and targeted tuples are explicitly approved in the session note.
3. absent `intervention_required=true`, `D` closes as reuse-only without new CUDA runs.

### 20.12 `24F-D0` tuple-ledger materialization (`v1`) (2026-04-09)

Status:
- `24F-D0 status=complete_v1`.
- reuse mode: `artifact_only` (`new_cuda_runs=0`).

Artifact anchors:
1. tuple-ledger JSON:
   - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.json`
2. tuple-ledger markdown:
   - `outputs/p22/S24f-d-d0-tuple-ledger-2026-04-09-r1/reports/p24f_d0_tuple_ledger_v1.md`
3. builder:
   - `experiments/scripts/p24f_d_build_d0_tuple_ledger.py`

Coverage summary:
1. entries materialized: `13` (locked `20.3A` pack + comparator-tightening rows).
2. decision partition:
   - `requires_intervention=11` (primary/secondary buckets),
   - `resolved_without_intervention=2` (optional robust controls).
3. provenance lock:
   - all entries mapped to concrete `24F-C` condition ids + prepare/execute roots + per-rerun telemetry/log references.
4. baseline lock:
   - `readback_beta_rb_reused=1.0` for all tuples (`reuse-first`; no intervention lanes yet).

Tuple-readout lock:
1. primary bucket (`z2c@anchorb`) captures dark baseline + three recovered positives.
2. secondary bucket (`s6` unlock-vs-dark) captures two dark baselines + three unlock tuples + explicit dark comparators (`anchorc/pc3_adapt045`, `anchora/pc2_adapt030`).
3. optional controls (`cell1`, `iii1`) are retained as stable-positive calibrators.

Operational implication lock:
1. `D-G0` tuple-ledger component is satisfied.
2. next `D0` step is comparative interpretation (`D-G1`, `D-G2`) from this ledger.
3. `D1` (`beta=0.0/2.0`) remains conditional on explicit `intervention_required=true` outcome from the `D0` interpretation phase.

Detailed interpretation addendum (`D0`, extended, 2026-04-09):
1. partition-quality lock:
   - `13` total tuples split into `11` intervention-required + `2` resolved controls is the expected shape for a comparator-tightened reuse-first intervention ledger.
2. primary-bucket lock (`z2c@anchorb`):
   - ledger captures one dark baseline (`pc2`) and three recovered positives (`pc1/pc3/pc4`) with strong recovered feedback means (`0.960/0.980/0.930`).
   - this remains the cleanest `D` substrate for testing readback-gain involvement in class recovery.
3. secondary-bucket lock (`s6` unlock-vs-dark):
   - ledger captures dark baselines (`anchorb/pc2`, `anchorc/pc2`) and localized unlocks (`anchorb/pc3`, `anchorb/pc4`, `anchorc/pc4`).
   - this is the correct holdout-to-competence contrast family for `D`.
4. control-demotion lock:
   - `cell1` and `iii1` controls are correctly retained as calibration references (`resolved_without_intervention`) rather than primary discovery targets.
5. boundary-first interpretation lock:
   - strongest readback questions are concentrated on class-change boundaries (recovered `z2c`, unlocked `s6`), not robust-null families.
6. pre-intervention tightening checks (recommended):
   - explicit persistent-dark `s6@anchora/pc2_adapt030` row is now materialized.
   - explicit `s6@anchorc/pc3_adapt045` dark near-neighbor is now materialized.
   - intervention execution order remains explicit: `z2c@anchorb` first, then `s6@anchorb`, then `s6@anchorc`, controls last.
   - per-tuple `intervention_question` fields are now emitted for all ledger entries.
7. concise closeout lock:
   - `D0` is accepted as a strong source-of-truth reuse ledger; only minor comparator materialization tightening is recommended before treating secondary bucket as fully final for `D1`.

### 20.13 A–D readback influence atlas (`v1`) (2026-04-09)

Status:
- `24F-D-20.13 status=complete_v1`.
- `mode=artifact_synthesis_only` (`new_cuda_runs=0`).

Artifact anchors:
1. atlas JSON:
   - `outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports/p24f_d_20_13_readback_influence_atlas_v1.json`
2. atlas markdown:
   - `outputs/p22/S24f-d-20_13-readback-influence-atlas-2026-04-09-r1/reports/p24f_d_20_13_readback_influence_atlas_v1.md`
3. builder:
   - `experiments/scripts/p24f_d_build_readback_influence_atlas.py`

Scope lock:
1. cross-batch synthesis over existing execute artifacts from `A2`, `B1`, and `C`, with `D0` bucket weighting/labels.
2. `D0` source ledger is comparator-tightened (`13` entries; `11` intervention-required + `2` controls).
3. ranking target:
   - cases where readback-shift proxies co-occur with geometry-evolution proxies and competence transitions.
4. stage boundary preserved:
   - split-semantic/admissibility/readback inference only; no topology promotion.

Atlas coverage:
1. comparison rows:
   - total `150` run-level matched comparisons.
2. unique candidate rows:
   - `75` rerun-collapsed candidates.
3. comparison blocks:
   - `A2 -> B1` (`homeostat` shift): `78`,
   - `C policy vs pc2 baseline`: `72`.

Mechanism bucket read:
1. label counts:
   - `readback_geometry_coupled=38`,
   - `mixed_or_null=112`.
2. strongest policy-sensitive candidates (top unique):
   - `z2c@anchorb`: `pc3`, `pc1`, `pc4` vs `pc2` baseline (highest scores),
   - `s6@anchorb`: `pc3` vs `pc2` baseline (high score),
   - aligning with `20.3A` primary/secondary targeting.
3. strongest cross-batch homeostat-shift candidates:
   - `cell1@anchorb` and `cell1@anchorc` `A2->B1` tuple slices,
   - followed by selected `iii1@anchorb` expansion-sensitive slices.

Family-anchor summary highlights:
1. `z2c::anchorb`:
   - highest mean influence score (`4.7833`) and highest max (`4.9`).
2. `s6::anchorb`:
   - strongest `s6` locus (`max=4.508`), with `anchora` remaining flat-dark (`max=0.0`).
3. `cell1`:
   - broad `A2->B1` coupled candidates centered at `anchorb/anchorc`.
4. `iii1`:
   - strongest influence concentration at `anchorb`, weaker/mixed elsewhere.

Method note (proxy lock):
1. current atlas uses available execute-side readback/geometry proxies:
   - `feedback_core_coupling_applied_fraction`,
   - `feedback_active_fraction`,
   - `cumulative_support_budget_used_max`,
   - `cumulative_daughter_count_max`,
   plus regime transition labels.
2. direct `rb_vs_grad`/`T_rb_rms`/`gradC_rms` execute-time fields are not universally available in closure rows and remain future extension targets.

Bounded interpretation lock:
1. atlas supports a systems-level shift from “which cells are positive” to “where readback most plausibly co-shapes geometry + competence transitions.”
2. highest-confidence readback-influence candidates are concentrated in:
   - `z2c@anchorb` policy-sensitive recovery boundary,
   - `s6` unlock-vs-dark `anchorb` contrasts,
   - and `cell1 anchorb/c` homeostat-shift slices.
3. this is quasi-causal prioritization for intervention planning, not a causal proof.

Operational implication lock:
1. `D-G1` comparative-signal requirement is strongly supported by atlas output.
2. `D-G2` escalation decision should prioritize intervention only on top atlas candidates from primary/secondary buckets.
3. robust controls (`cell1`, `iii1` stable positives) remain calibration rows unless primary/secondary ambiguity persists.

Detailed interpretation addendum (`20.13`, extended, 2026-04-09):
1. synthesis-quality lock:
   - atlas prioritization is not a rediscovery of “all positives”; strongest ranks cluster at readback-sensitive regime boundaries.
   - this supports the intended systems-question shift: from binary positivity to readback-linked geometry/competence transition loci.
2. partial-space lock:
   - only a subset is labeled `readback_geometry_coupled` (`38`) while `112` rows remain `mixed_or_null`.
   - readback-sensitive coupling is therefore selective rather than globally distributed.
3. primary-boundary lock (`z2c@anchorb`):
   - `z2c@anchorb` remains the clearest recovery boundary in the atlas and in policy contrasts (`pc2` dark vs `pc1/pc3/pc4` recovered).
   - this is the highest-priority `D` intervention locus for testing readback contribution to recovery.
4. holdout-unlock lock (`s6@anchorb`):
   - `s6@anchorb` is the strongest holdout-to-unlock readback target.
   - `s6@anchora` remains flat-dark (`max=0.0`), preserving a high-quality persistent-dark comparator.
5. broad-carrier geometry lock (`cell1`):
   - `cell1@anchorb/anchorc` remain top cross-batch homeostat-shift readback-geometry candidates.
   - interpretation: strong readback-linked geometry reorganization in a competence-capable family, not primary class-boundary discovery.
6. tertiary expansion lock (`iii1`):
   - selected `iii1@anchorb` slices remain useful expansion-sensitive probes, but lower-priority than `z2c@anchorb` and `s6@anchorb`.
7. intervention-order lock (atlas-informed):
   - ranked order remains:
     1. `z2c@anchorb` recovery boundary,
     2. `s6@anchorb` unlock-vs-dark boundary,
     3. `s6@anchorc` near-neighbor contrasts,
     4. `cell1@anchorb/anchorc` robust-family geometry/readback probes,
     5. selected `iii1@anchorb` secondary probes.
8. non-proof lock:
   - `20.13` remains proxy-based quasi-causal prioritization (`feedback_core_coupling_applied_fraction`, feedback/regime/support proxies), not direct causal proof.
   - result is decision-grade for targeting, not topology-stage or causal-promotion evidence.
9. concise conclusion lock:
   - `20.13` validates `D0` boundary-first targeting and produces a coherent readback-sensitive intervention roadmap centered on `z2c@anchorb` and `s6@anchorb`.
