# Goal

Build a **disciplined explore-only sweep program** that uses:

* **Paper 20** to detect and validate dt-collapse phenomenology,
* **Paper 21** to measure spark-proxy behavior and Level-A / Level-B support,
* and then identify **parameter regions** where the two align strongly enough to justify deeper follow-up.

The right target is **not** “prove split.”
The right target is:

* find **phenomenology-rich regions**,
* find **spark-sensitive regions**,
* find **joint P20/P21 regimes**,
* and isolate **candidate split-inducing parameter sets** for deeper non-promoting follow-up.

# 0. Locked dt-drop envelope anchors and transfer guidance

Use this section as the fixed context block before any sweep iteration begins.

## A. Locked envelope with known dt-drop presence

Authoritative dt source:

* hook stream `post_core_pre_closure.dt` (not coarse telemetry fallback).

Known dt-drop-generating envelope:

* `homeostat_mode=domain`
* `homeostat_target=A_active`
* `homeostat_setpoint=VALUE`
* `homeostat_gain=0.0005`
* `homeostat_cap=0.02`
* `homeostat_ema_gamma=0.02`
* `homeostat_source_balance=global`
* `homeostat_source_shape=mask_high`
* `closure_mode=soft`
* `domain_mode=adaptive`
* `nonlocal_mode=on`
* cadence lock: `domain-adapt-interval=3`

## B. Anchor windows (carryover baseline)

`cell1`:

* dip window: `[500,600]` with first dip around step `549`
* control window: `[300,400]` (expected negative)
* shift window: `[600,700]` (expected negative)

`cell4`:

* dip window: `[400,500]` with first dip around step `429`
* control window: `[250,350]` (expected negative)
* shift window: `[500,600]` (expected negative)

## C. Context sessions in 21D

* [S6 - Section-0 seal + first controlled v21 dt-collapse carryover replay](./21D-Sparks-ExperimentationLog.md#session-s6---section-0-seal--first-controlled-v21-dt-collapse-carryover-replay-2026-03-09)
* [S6R - source-label normalization + shift interpretation clarification](./21D-Sparks-ExperimentationLog.md#session-s6r---source-label-normalization--shift-interpretation-clarification-2026-03-09)
* [S7 - cell4 carryover + Route-B pair consumers on v21](./21D-Sparks-ExperimentationLog.md#session-s7---cell4-carryover--route-b-pair-consumers-on-v21-2026-03-09)
* [S31 - dt-envelope parameter-effect witness](./21D-Sparks-ExperimentationLog.md#session-s31---section-3a-dt-envelope-parameter-effect-witness-2026-03-09)
* [S33 - slope/softness regime-coverage witness](./21D-Sparks-ExperimentationLog.md#session-s33---section-3a-slopesoftness-coverage-hardening-probe-2026-03-09)

## D. Guidance for finding similar dt drops in other landscapes

1. Keep envelope and cadence locked first; vary only landscape/init field.
2. Run packet-local baseline on new landscape before sweeping spark knobs.
3. Locate candidate dip region from hook-stream dt trace, then define matched control/shift windows of equal width.
4. Require dip detection in candidate window and negative controls in both control and shift windows.
5. Run local-window offsets around candidate dip (early/late) to reject fragile single-window artifacts.
6. Promote only if deterministic rerun (`r1/r2`) is semantically stable under declared projection.
7. Only after dt windows are informative, test spark-knob sensitivity and joint P20/P21 support.
8. Keep wording explore-only: candidate phenomenology support, not formal split certification.

# 1. Core sweep question

For each parameter region, ask:

1. Does the run show **informative dt-collapse structure**?
2. Does it show **meaningful spark-path sensitivity**?
3. Does it strengthen **Level-B effective-split support** across the joint-support families?
4. Do these effects persist under controls and local perturbations?

That gives you a four-part regime test instead of one vague “interestingness” score.

# 2. Sweep architecture

Use a **three-stage funnel**.

## Stage A — Cheap region scan

Purpose: find promising regions fast.

Run a compact sweep over a few spark knobs with:

* fixed known-good envelope,
* short-to-medium runs,
* minimal but informative outputs.

Collect:

* P20 dip-window witness summaries,
* P21 Level-A summaries,
* a compact Level-B rollup,
* basic provenance/manifests.

Output:

* a triage table of regions.

## Stage B — Focused confirmation

Purpose: confirm that promising regions are real.

Take top regions from Stage A and rerun with:

* both `cell1` and `cell4`,
* dip/control/shift windows,
* local window offsets,
* deterministic reruns,
* stronger consumer stack.

Collect:

* Route-B evaluability,
* local window stability,
* confidence/context/meta consumers,
* full Section-6 Level-B report.

Output:

* candidate regime dossiers.

## Stage C — Deep candidate analysis

Purpose: inspect possible split-inducing regions.

For only the strongest Stage B regions:

* expand seeds or envelope variants if needed,
* run stronger perturbation-response analysis,
* compare nearby parameter neighborhoods,
* test whether Level-B support is robust rather than accidental.

Output:

* a small set of “candidate split-inducing regimes,” still under explore-only semantics.

# 3. Parameter families to sweep

I would separate parameters into **primary spark knobs** and **secondary envelope knobs**.

## Primary spark knobs

These are your first sweep axes.

* `spark_proxy_direct_force_scale`
* `spark_softness`
* `spark_threshold_base`
* `spark_threshold_closure_slope`

These are the cleanest Paper-21-facing parameters.

## Secondary envelope knobs

Do not sweep many of these initially. Lock most of them.

Keep fixed at first:

* `domain_adapt_interval=3`
* known homeostat envelope
* closure mode / nonlocal mode / domain mode
* seed discipline

Only later, if needed, vary one secondary axis such as:

* homeostat gain
* cap
* or envelope family choice

The reason is simple: if you vary too much at once, you will not know whether you found a spark regime or just a different envelope regime.

# 4. Recommended first sweep grid

Start small and interpretable.

## Sweep 1 — 2D primary grid

Use:

* `spark_proxy_direct_force_scale`
* `spark_threshold_base`

Hold:

* `spark_softness`
* `spark_threshold_closure_slope`
  at defaults.

Why this first:

* direct force affects immediate proxy feedback,
* threshold base affects spark activation globally,
* their interaction is likely to be visible quickly.

Example structure:

* force scale: low / default / high
* threshold base: low / default / high

That gives a 3x3 grid per cell.

## Sweep 2 — softness / slope grid

Once Sweep 1 identifies promising regions, test:

* `spark_softness`
* `spark_threshold_closure_slope`

This should be more targeted, because slope effects are regime-dependent.

## Sweep 3 — local refinement

Around the best region, use a tighter local grid or one-at-a-time perturbation.

# 5. Locked baseline

Every sweep should compare to one explicit baseline:

* locked envelope,
* known dt-collapse carryover-valid configuration,
* default spark parameter values,
* same seed policy,
* same cells.

That baseline is your anchor for:

* effect size,
* drift interpretation,
* and “interesting vs just different.”

# 6. Required outputs per run

Every run should emit enough for both P20 and P21 reading.

## Required P20 outputs

* authoritative hook stream
* dip-window summaries
* control and shift summaries
* Route-B evaluability inputs
* local window stability inputs where relevant

## Required P21 outputs

* Level-A diagnostics
* Level-B report
* spark-path provenance
* parameter provenance
* semantic scope metadata

## Required global outputs

* manifest
* run summary
* deterministic root packaging
* family/provenance audit fields

Do not make deep consumers mandatory in Stage A, but require enough to promote the run cleanly into Stage B.

# 7. Scoring / triage logic

Do not try to collapse everything into one scalar. Use a small regime label system.

For each region classify:

## A. dt-uninformative

* weak or absent dip structure
* controls/shift not useful
* or local stability fails

## B. spark-sensitive only

* parameter changes clearly affect spark-path observables
* but dt behavior remains uninformative

## C. dt-informative only

* good dip structure
* but spark-path knobs do not matter much

## D. joint P20/P21 promising

* informative dt-collapse
* clear spark sensitivity
* stronger Level-B support
* controls behave properly

## E. unstable / ambiguous

* conflicting controls
* fail-closed reports
* or inconsistent local behavior

That classification will be far more useful than a raw “top score.”

# 8. What counts as “evidence of sparks”

Keep this honest and layered.

## Stronger Paper-21 spark evidence means:

* spark knob changes produce nontrivial runtime effect,
* spark-proxy occupancy/score/interface measures respond,
* identity-channel observables respond,
* changes align with informative dt windows or stronger Level-B support.

## It does not mean:

* formal spark proven,
* basin birth certified,
* Level-C established.

So in the sweep report, explicitly separate:

* **spark-sensitive phenomenology**
* **effective-split support**
* **formal split certification** = not available

# 9. What counts as a “candidate split-inducing” regime

Use a conservative definition.

A region is only a candidate if it shows all of:

1. informative P20 dip behavior
2. clean control/shift falsification
3. stable local window behavior
4. strong Level-A spark/identity response
5. multi-family Level-B joint support
6. no fail-closed semantic or config issues

That gives you “candidate split-inducing regime” without overclaiming actual split.

# 10. Suggested campaign structure

I would organize the campaign into four artifacts.

## A. Sweep plan

Defines:

* axes
* fixed envelope
* cells
* run counts
* promotion rules

## B. Sweep matrix report

One row per run/region with:

* parameters
* P20 summary
* P21 summary
* regime label

## C. Promotion dossier

For promoted regions:

* Route-B
* stability
* Level-B family rollup
* key comparisons vs baseline

## D. Candidate regime report

Small set of best regions:

* why promoted
* what changed
* what remains unproven

# 11. Recommended first campaign

If you want a concrete first campaign, I’d do this:

## Campaign 1

Cells:

* `cell1`
* `cell4`

Axes:

* `spark_proxy_direct_force_scale`: 3 values
* `spark_threshold_base`: 3 values

Fixed:

* locked r6-style envelope
* default softness
* default closure slope
* same seed

Per run:

* authoritative hook stream
* dip/control/shift windows
* compact Level-A summary
* compact Level-B summary

Promotion rule:

* promote only runs with:

  * dt-informative dip result,
  * clean control/shift behavior,
  * nontrivial spark-path delta vs baseline

Then Campaign 2 can target:

* `spark_softness`
* `spark_threshold_closure_slope`

# 12. What not to do

Do not:

* vary all spark knobs at once in the first pass,
* mix multiple envelope families immediately,
* treat one Level-B family as decisive,
* promote based on ratio alone,
* interpret strong proxy response as formal spark.

# 13. Deliverable I’d suggest next

The clean next step is to write a **P20/P21 joint sweep plan** with:

* baseline envelope
* parameter grid
* run artifact requirements
* promotion rules
* regime labels
* output root naming convention

That would give you a stable execution framework before you launch the sweeps.

A concise one-line campaign objective could be:

**Map parameter regions where spark-proxy control surfaces, dt-collapse structure, and multi-family Level-B support align strongly enough to justify candidate split-inducing follow-up, while remaining explore-only and non-promotional.**

# 14. Detailed iteration-based execution plan (proposed)

Use this as the operational plan for P21E execution. Each iteration has an explicit exit gate and must remain explore-only.

## I0 — Campaign contract lock

Define and emit:

* sweep contract (`axes`, fixed knobs, cells, run counts),
* triage/promotion policy,
* output root naming (`outputs/p21e/Sxx-...-YYYY-MM-DD-rN`),
* deterministic comparison projection for reruns.

Lock baseline assumptions:

* authoritative dt source: `post_core_pre_closure.dt` hook stream,
* locked cadence: `domain-adapt-interval=3`,
* locked envelope family and seed policy.

Exit gate:

* contract artifacts exist and are versioned,
* no claim-lane language,
* no threshold/policy edits without new policy id + rationale.

## I1 — Baseline packet lock (cell1 + cell4)

Run locked baseline on `simulation-v21-cuda.py` with defaults:

* `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.05`
* `--spark-softness 0.08`
* `--spark-threshold-base 0.5`
* `--spark-threshold-closure-slope 0.35`
* locked homeostat envelope (`homeostat-mode=domain`, `target=A_active`, `setpoint=VALUE`, `gain=0.0005`, `cap=0.02`, `ema_gamma=0.02`, `source_balance=global`, `source_shape=mask_high`, `closure-mode=soft`, `domain-mode=adaptive`, `nonlocal-mode=on`, `domain-adapt-interval=3`).

Use dip/control/shift windows:

* `cell1`: dip `[500,600]`, control `[300,400]`, shift `[600,700]`,
* `cell4`: dip `[400,500]`, control `[250,350]`, shift `[500,600]`.

Exit gate:

* expected dip-local behavior present in baseline windows,
* control/shift stay negative,
* manifest + provenance audit present,
* deterministic rerun semantic no-diff (timestamp/path fields excluded by declared projection).

## I2 — Stage A Sweep 1 grid (cell1)

Run 3x3 grid:

* `spark_proxy_direct_force_scale`: `[0.0, 0.05, 0.10]`
* `spark_threshold_base`: `[0.45, 0.50, 0.55]`

Hold fixed:

* `spark_softness=0.08`,
* `spark_threshold_closure_slope=0.35`,
* locked envelope/cadence.

Exit gate:

* every run emits required minimal P20/P21 outputs and per-root manifest,
* minimum Stage-A artifact set is present for each run:
  * authoritative hook stream,
  * dip/control/shift summaries,
  * run summary with spark/parameter provenance,
  * compact Section-5 Level-A summary,
  * manifest,
* run roots are immutable and non-colliding.

## I3 — Stage A Sweep 1 grid (cell4)

Repeat I2 for `cell4` with the same axis values and fixed settings.

Exit gate:

* same artifact completeness and determinism contract as I2.

## I4 — Stage A matrix + triage labeling

Build sweep matrix report (one row per run) and assign one label:

* `dt-uninformative`
* `spark-sensitive only`
* `dt-informative only`
* `joint P20/P21 promising`
* `unstable / ambiguous`

Exit gate:

* triage labels assigned with explicit evidence columns (no single scalar collapse),
* promotion set selected by explicit rule, not ad hoc ranking,
* minimum promotion condition is explicit and satisfied:
  * dt window is informative,
  * control and shift windows remain negative,
  * at least one spark-sensitive runtime observable changes materially vs baseline,
  * no fail-closed semantic/config issue.

## I5 — Stage B focused confirmation packet

For promoted regions from I4, run both cells with the full consumer stack needed for promoted-region dossiers:

* Route-B evaluability,
* local window stability,
* dt context/coupling/confidence/meta,
* full Section-6 Level-B report with family rollup.

Comparator rule:

* P19 comparator is optional in Stage A and required for promoted candidate dossiers in Stage B/Stage C.

Exit gate:

* candidate dossiers emitted for each promoted region,
* controls remain non-gating and non-promoting.

## I6 — Stage B determinism + consumer compatibility

For each promoted region:

* rerun determinism packet (`r1` vs `r2` semantic projection),
* replay selected Paper-20 consumer paths on fresh v21 outputs.

Exit gate:

* deterministic semantic no-diff confirmed,
* consumer compatibility and non-promotion wording preserved.

## I7 — Stage C Sweep 2 (softness/slope targeted)

Target only top Stage-B region(s):

* `spark_softness`: `[0.06, 0.08, 0.12]`
* `spark_threshold_closure_slope`: `[0.20, 0.35, 0.50]`
* baseline `spark_threshold_base=0.5` (unless explicitly changed by contract revision).

Exit gate:

* regime-dependent slope/softness effect witness present,
* effects shown on runtime observables, not provenance-only changes.

## I8 — Stage C Sweep 3 local refinement

Around top point(s), run local neighborhood refinement:

* small OAT perturbations or 3x3 micro-grid,
* optional limited seed expansion if needed for ambiguity resolution.

Exit gate:

* local stability map produced,
* ambiguous regimes flagged fail-closed (not promoted).

## I9 — Candidate regime report (explore-only)

Emit conservative candidate report for regions meeting all six candidate-regime criteria defined in this sweep plan.

Report structure must separate:

* spark-sensitive phenomenology,
* effective-split support,
* formal split certification (`not available`).

Exit gate:

* only candidate-split-inducing wording used,
* no Level-C or claim-lane activation language.

## I10 — Unresolved-subset replay-gate execution

Execute replay-gate runtime for the unresolved carve-out produced by I9.

Execution unit and scope:

* primary decision unit: **row** (not region),
* fixed unresolved subset only (no added combos),
* deterministic rerun pair per row (`r1`, `r2`) across both cells,
* locked envelope/windows and authoritative dt source retained.

Replay checks (locked list):

* `determinism_projection_r1_r2_pass`
* `routeb_window_stability_pass`
* `section6_levelb_all_pass`
* `locked_window_interpretability_recovered`
* `consumer_compatibility_pass`

Decision semantics (locked):

* `resolved-stable` = all replay checks pass and locked-window interpretability is recovered,
* `unresolved-ambiguous` = semantic health preserved but locked-window interpretability remains mixed/borderline,
* `unstable` = incomplete artifacts, semantic/config drift, hard consumer failure, or replay-check failure.

Scheduler/isolation contract:

* deterministic device assignment log,
* combo-to-device mapping,
* one worker per assigned device,
* immutable per-combo roots,
* no reuse of partial roots on failure.

Exit gate:

* row-level replay-gate decision table emitted for entire unresolved subset,
* determinism/consumer/scheduler/completeness artifacts emitted with root manifest,
* fail-closed outcomes applied without claim-lane promotion.

## I11 — Campaign seal and index

Assemble closure surfaces:

* sweep plan artifact,
* sweep matrix report,
* promotion dossier,
* candidate regime report,
* manifest index and determinism summary.

Seal mode:

* rolling campaign seal per tranche (not a forced one-shot terminal seal unless explicitly declared).

Exit gate:

* acceptance mapping complete,
* open items explicitly listed,
* explore-only/non-promotion corridor restated.

## I12 — Topology witness interpretation audit

Interpretation-only follow-up over E-014 outputs to evaluate explanatory value of new topology witnesses.

Scope:

* no runtime policy mutation,
* no threshold changes,
* no claim-lane promotion,
* use authoritative E-014 roots only.

Primary question:

* do topology witnesses merely restate legacy Route-B/block distinctions,
* or do they add mechanistic explanatory structure for split-adjacent but fail-closed unstable behavior.

Required outputs:

* packet-level feature table (`legacy + topology`),
* legacy-signature saturation check,
* topology effects-by-cell summary,
* stepwise reason-code/topology context report,
* explanatory-value verdict artifact + root manifest.

Exit gate:

* interpretation verdict emitted with explicit scope guard,
* deterministic immutable output root + hashes present,
* next-step recommendation framed as interpretation follow-up only.

## I13 — Reconstruction bootstrap implementation hardening

Implement and harden missing reconstruction bootstrap surfaces so `P21E` can be replayed from zero without historical-root dependence.

Scope:

* implement missing `I0/I1/I2-I3` builders and dedicated `E-013` addendum builder,
* implement top-level reconstruction wrapper wiring `E-001` through `E-015` plus `S84`,
* preserve immutable-root/state-manifest discipline,
* keep all semantics in explore-only lane (no policy or threshold mutation).

Required outputs:

* implemented scripts with deterministic CLI surface,
* `py_compile` + `--help` smoke evidence,
* reconstruction wrapper with stage-state logging and resume support.

Exit gate:

* bootstrap + wrapper scripts exist and are operationally callable,
* no hidden default source roots remain in wrapper stage calls.

## I14 — Reconstruction bootstrap runtime validation

Run the reconstruction wrapper on CUDA for the bootstrap tranche (`E-001 -> E-003`) and verify emitted evidence matches canonical `21F` contracts.

Scope:

* authoritative bootstrap route only:
  * `e001-contract`,
  * `e001-baseline`,
  * `e001-determinism`,
  * `e002`,
  * `e003`,
* strict immutable-root output discipline,
* fail-closed stage event/state logging.

Required outputs:

* reconstruction state + summary artifacts,
* bootstrap stage manifests and completeness/audit reports,
* metric checks:
  * `e001` determinism pass (`pair_count=12`, projection lock),
  * `e002/e003` Stage-A completeness pass (`9/9`, `all_pass=true`).

Exit gate:

* bootstrap stages complete under wrapper control with contract-equivalent outputs,
* no silent source-root fallback or policy drift.

## I15 — Reconstruction full-chain runtime and scheduler parity validation

Extend wrapper validation across `E-004 -> E-015` and enforce explicit multi-GPU scheduling behavior for all CUDA-requiring stages.

Scope:

* full-chain wrapper runtime over canonical stage flow:
  * `e004, e005, e006, e007, e008, e009, e010, s84, e012, e013, e014-phasea, e014-phaseb, e015`,
* fail-closed retries/reversals remain logged and non-authoritative until success,
* all CUDA-heavy stages consume explicit `--cuda-devices` and emit scheduler assignment surfaces.

Required outputs:

* full-chain reconstruction state/summary with completed-stage coverage,
* deterministic scheduler artifacts for CUDA stages,
* parity checks against previously logged campaign outcomes (counts/verdicts), under explore-only semantics.

Exit gate:

* full-chain wrapper run is operational and contract-aligned,
* scheduler/device usage is explicit and auditable,
* any bookkeeping drift is documented without mutating scientific semantics.

## I16 — Reason-Code Transition vs Topology Directionality Audit

Interpretation-focused follow-up over authoritative `E-014/E-015` surfaces to test whether topology witnesses behave directionally and consistently with reason-code transitions.

Primary motivation:

* legacy gate is saturated and separates regimes at low resolution,
* topology witnesses provide continuous structure and dynamic range,
* the remaining question is directional interpretability relative to reason-code behavior.

Locked questions:

1. reason-code behavior:
   * how `routeb_missing`, `window_stability_missing`, and `front_instability_only` co-evolve with topology witnesses over time.
2. directional consistency:
   * whether topology features shift in the same qualitative direction across `cell1` and `cell4` from stable to unstable regimes.
3. minimal explanatory bundle:
   * identify the smallest useful witness bundle:
     * `component_count`,
     * `neck_width`,
     * `pinch_score`,
     * optional weaker control: largest-component fraction.

Fail-closed boundaries:

* report/interpretation only unless a later experiment explicitly authorizes runtime packets,
* no split-policy mutation in this iteration,
* no claim-lane promotion.

Exit gate:

* directional-consistency verdict and reason-code linkage emitted with deterministic artifacts,
* explicit note on what remains unresolved and what would require a later runtime experiment.

## I17 — Shadow Semantic Partition Proposal (Report-only)

Define an explicit explore-only shadow semantic partition without changing simulator behavior or existing adjudication policies.

Locked shadow labels:

* `routeb_legible_split_support`
* `interface_replacement_split_adjacent`
* `blocked_split_adjacent`

Evidence inputs:

* legacy gate surfaces (Route-B and split-block fields),
* `I16` minimal explanatory bundle:
  * `spark_neck_width_px_mean`
  * `spark_component_count_mean`
  * `spark_pinch_score_mean`
  * control: `spark_largest_component_fraction_mean`.

Fail-closed boundaries:

* report-only classification surface; no simulator execution,
* no replacement of existing operational adjudication,
* no claim-lane promotion.

Required outputs:

* shadow semantics policy/definitions artifact,
* deterministic packet-level shadow label table over authoritative evidence roots,
* fail-closed wording that marks this surface as interpretive/non-gating.

Exit gate:

* shadow semantics are explicitly defined and reproducibly evaluable on existing artifacts,
* stable candidate regime and low-softness interface-replacement regime remain separable under the proposed labels.

## I18 — Shadow Adjudication Test on Authoritative Packets (Report-only)

Apply the `I17` shadow semantics to authoritative packet sets only, with no fresh runtime generation.

Primary test goals:

* preserve the stable candidate regime under shadow labels,
* isolate the low-softness interface-replacement regime cleanly,
* prevent boundary blur between stable and blocked/split-adjacent surfaces.

Required outputs:

* per-packet shadow adjudication table,
* cross-regime separation summary,
* legacy-vs-shadow agreement/disagreement report with explicit non-gating interpretation.

Fail-closed boundaries:

* no simulator changes,
* no policy mutation to existing operational gate surfaces,
* shadow labels remain exploratory and non-authoritative for promotion decisions.

Exit gate:

* shadow adjudication results are complete and auditable on existing roots,
* separation criteria are either met or explicitly failed with reasons.

## I0-I18 script implementation map

Use this section as the concrete script plan for `P21e`. It is intentionally split into:

* `missing bootstrap scripts` that should be added so `P21e` can run from zero without historic roots,
* `existing stage/report scripts` that already implement later-stage assembly or replay.

For every script below, the required standard is:

* explicit source roots on the CLI when a script depends on prior stages,
* immutable output root,
* root manifest,
* fail-closed artifact completeness checks,
* explore-only wording,
* `py_compile` + `--help` smoke before first authoritative run.

### Bootstrap scripts (implementation status)

#### `experiments/scripts/p21e_i0_contract_lock_builder.py`

Iteration coverage:

* `I0`

Evidence status:

* `implemented (2026-03-13, smoke-validated)`

Purpose:

* emit the locked Stage-A sweep contract,
* emit the triage/promotion policy,
* emit the deterministic projection contract,
* write the local root manifest for the contract root.

Primary outputs:

* `p21e_stagea_sweep_contract_v1.{json,md}`
* `p21e_stagea_triage_promotion_policy_v1.{json,md}`
* `p21e_deterministic_projection_contract_v1.{json,md}`
* `p21e_root_manifest_v1.json`

Task list:

* define the minimal CLI: `--out-root` plus optional contract overrides that default to the locked 21E values,
* encode the locked envelope/cadence/windows directly into the contract output,
* emit declared policy ids used later by `21F`,
* forbid silent contract drift relative to 21E defaults,
* write a root manifest using the `outputs/p21e/...` schema rather than older `v21_output_hygiene.py` assumptions.

Definition of done:

* `E-001` contract surfaces can be emitted without manual JSON editing or heredoc snippets.

#### `experiments/scripts/p21e_i1_baseline_envelope_runner.py`

Iteration coverage:

* `I1`

Evidence status:

* `implemented (2026-03-13, CUDA runtime validated via S100 reconstruction run)`

Purpose:

* run the locked baseline packets for `cell1` and `cell4`,
* rerun the same packet for deterministic `r1/r2`,
* generate all required baseline packet artifacts before determinism audit.

Primary outputs:

* per-cell run dirs under `S52`,
* hook streams,
* dip/control/shift summaries,
* `v21_section5_levela_diagnostics.py` reports,
* `v21_run_summary_with_spark_provenance_v1.{json,md}`,
* `p21e_stagea_baseline_packet_summary_v1.{json,md}`,
* per-root manifests.

Task list:

* lock the full baseline runtime envelope from 21E/21F into one runner,
* run both cells under shared baseline roots with explicit packet ids,
* emit dt-lens outputs for dip/control/shift windows immediately after runtime,
* emit Section-5 Level-A diagnostics and run-summary extraction in the same pass,
* preserve deterministic `r1/r2` pairing and source projection fields for the later audit,
* record hook-stream paths and provenance fields in a machine-readable packet summary.

Definition of done:

* `E-001` baseline packet generation no longer depends on manual shell sequences in `21F`.

#### `experiments/scripts/p21e_i1_determinism_audit_runner.py`

Iteration coverage:

* `I1`

Evidence status:

* `implemented (2026-03-13, smoke-validated)`

Purpose:

* run the declared semantic projection audit across the `r1/r2` baseline packets.

Primary outputs:

* determinism audit root,
* semantic no-diff summary table,
* completeness report,
* root manifest.

Task list:

* accept explicit `--r1-root`, `--r2-root`, and `--projection-contract`,
* encode the volatile-key drop list from the contract output,
* emit pass/fail verdicts exactly in the form needed by `21F`,
* fail closed on missing packet pairs or missing declared artifacts.

Definition of done:

* `E-001` is fully scriptable from contract lock through determinism audit.

#### `experiments/scripts/p21e_stagea_grid_runner.py`

Iteration coverage:

* `I2`, `I3`

Evidence status:

* `implemented (2026-03-13, CUDA runtime validated via S100 reconstruction run)`

Purpose:

* run the Stage-A `3x3` grid for either `cell1` or `cell4` under the locked envelope.

Primary outputs:

* one immutable experiment root per cell,
* per-row run roots with `p21e_row_manifest_v1.json`,
* experiment-level matrix and triage-ready tables,
* artifact completeness report,
* experiment root manifest.

Task list:

* parameterize by `--cell cell1|cell4` and the locked `force_scale` / `threshold_base` grids,
* pull baseline anchors from `E-001` explicitly rather than implicitly,
* emit per-row `first_dip_step`, `dip_step_delta_vs_baseline`, and dip-magnitude deltas using the canonical dt-lens metric,
* preserve screening-only semantics: single-run Stage-A, no row-level `r1/r2` requirement,
* emit experiment-level `grid_matrix` and `triage_ready_table` artifacts with policy ids matching `21F`,
* enforce immutable per-row roots and root-level completeness checks.

Definition of done:

* `E-002` and `E-003` are produced by one canonical runner instead of manual per-cell execution recipes.

### Existing stage / replay / report scripts

#### `experiments/scripts/p21e_i4_matrix_triage_builder.py`

Iteration coverage:

* `I4`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* build the cross-cell Stage-A run matrix and region matrix,
* assign labels,
* emit the promotion set and axis-flatness guard report.

Task list:

* keep explicit `--cell1-root` and `--cell4-root` in all usage examples,
* preserve per-cell baseline-relative spark deltas and label logic,
* ensure the promotion-set rule remains declared rather than ad hoc,
* keep axis-flatness guard as a mandatory report, not an optional diagnostic.

Definition of done:

* given regenerated `E-002/E-003` roots, `I4` can be replayed with no hidden historical defaults.

#### `experiments/scripts/p21e_i5_stageb_dossier_builder.py`

Iteration coverage:

* `I5`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* build Stage-B promoted-region dossiers over I4-promoted regions.

Task list:

* require explicit `--e004-root`, `--cell1-root`, and `--cell4-root` in wrapper usage,
* preserve Route-B evaluability, local window stability, confidence/context/meta, and Level-B dossier surfaces,
* keep non-promotion and fail-closed semantics explicit in dossier reports,
* ensure source packet provenance is copied into the promoted dossier artifacts.

Definition of done:

* each promoted region yields a deterministic dossier root with complete two-cell packet evidence.

#### `experiments/scripts/p21e_i6_replay_determinism_runner.py`

Iteration coverage:

* `I6`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* rerun promoted dossiers for semantic determinism and consumer compatibility.

Task list:

* accept explicit `--e005-root`,
* preserve locked-window replay checks and consumer compatibility outputs,
* fail closed on packet completeness or projection mismatch,
* keep deterministic rerun summaries machine-readable for later Stage-C selection.

Definition of done:

* Stage-B promoted regions have explicit replay-grade determinism evidence before Stage C.

#### `experiments/scripts/p21e_i7_stagec_sweep2_runner.py`

Iteration coverage:

* `I7`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* run targeted softness / slope Stage-C sweep over promoted regions.

Task list:

* require explicit `--e006-root`,
* preserve the contract that baseline softness `0.08` and slope `0.35` must remain present,
* emit row-level and region-level summaries that distinguish real regime effects from bookkeeping,
* keep scheduler/device assignment trace explicit when multi-GPU is used.

Definition of done:

* promoted Stage-B regions can be expanded into a bounded targeted grid with explicit axis-effect witnesses.

#### `experiments/scripts/p21e_i8_stagec_sweep3_runner.py`

Iteration coverage:

* `I8`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* run local refinement around the most informative Stage-C region(s).

Task list:

* require explicit `--e006-root`,
* preserve local boundary mapping and ambiguity-as-data semantics,
* keep unstable-pocket detection explicit,
* emit overall completeness and boundary-resolution reports as first-class outputs.

Definition of done:

* local boundary structure is mapped without silently promoting ambiguous points.

#### `experiments/scripts/p21e_i9_candidate_regime_report_runner.py`

Iteration coverage:

* `I9`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* assemble the conservative candidate-regime report and unresolved replay-gate design.

Task list:

* require explicit `--e004-root`, `--e005-root`, `--e006-root`, `--e008-root`,
* preserve the six-criteria candidate regime logic from 21E,
* keep unresolved low-softness rows as a separate replay-gated carve-out,
* emit report index and criteria matrix with deterministic manifests.

Definition of done:

* `I9` remains report-only and introduces no fresh evidence surface or hidden selection rule.

#### `experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py`

Iteration coverage:

* `I10` runtime follow-up

Evidence status:

* `direct script evidence in 21F`

Purpose:

* execute the replay-gated unresolved subset produced by `I9`.

Task list:

* require explicit `--e009-root`,
* preserve row-level replay decisions (`resolved-stable`, `unresolved-ambiguous`, `unstable`),
* emit scheduler/device assignment and worker isolation reports,
* fail closed on missing packets, projection mismatch, or consumer replay failure.

Definition of done:

* unresolved rows are resolved or held under explicit replay-gate semantics without changing campaign scope.

#### `experiments/scripts/p21e_i10_video_examples_runner.py`

Iteration coverage:

* `I10` diagnostics

Evidence status:

* `indirect evidence via authoritative S84 root in 21F`

Purpose:

* build the four-example video pack and standard run artifacts used by later interface diagnostics.

Task list:

* preserve the locked combo set and cell pairing,
* emit both video assets and standard diagnostic packet outputs,
* keep the generated root reusable by later diagnostic builders through explicit `--source-root`.

Definition of done:

* `S84` becomes a declared diagnostic source stage rather than an implicit side artifact.

#### `experiments/scripts/p21e_i10_interface_sheet_builder.py`

Iteration coverage:

* `I10` diagnostics follow-up (`E-012`)

Evidence status:

* `direct script evidence in 21F`

Purpose:

* generate the time-aligned interface sheet from the `S84` diagnostic packet.

Task list:

* always pass explicit `--source-root`,
* emit rows, packet summary, frame-alignment table, and replacement test artifacts,
* preserve report-only semantics and explicit source-root provenance.

Definition of done:

* interface diagnostics can be replayed from any regenerated `S84` root, not just the historical one.

#### `experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py`

Iteration coverage:

* `I10` report addendum (`E-013`)

Status:

* `implemented (2026-03-13, smoke-validated)`

Evidence status:

* `dedicated script now present; ad hoc one-shot builder path is no longer required`

Purpose:

* replace the current ad hoc heredoc-style report construction used in `21F` with a dedicated report builder.

Primary outputs:

* `p21e_i10_routeb_vs_interface_regime_addendum_v1.{json,md}`
* `p21e_root_manifest_v1.json`

Task list:

* accept explicit `--e010-root` and `--e012-root`,
* encode the conservative regime distinction between Route-B-legible vs interface-replacement behavior,
* preserve report-only semantics with no fresh runtime execution,
* emit schema/policy ids currently only captured in the `21F` trace.

Definition of done:

* `E-013` becomes replayable from source roots instead of being trapped in handwritten notebook logic.

#### `experiments/scripts/p21e_i11_phasea_definition_builder.py`

Iteration coverage:

* `I11` / `E-014` Phase A

Evidence status:

* `direct script evidence in 21F`

Purpose:

* lock the topology-witness schema and policy definition surfaces.

Task list:

* always pass explicit `--source-root` when replaying from regenerated diagnostics,
* preserve instrumentation-policy binding outputs,
* keep this phase report-only and schema-lock oriented.

Definition of done:

* Phase A can be rerun cleanly whenever the instrumentation definition changes.

#### `experiments/scripts/p21e_i11_phaseb_anchor_runner.py`

Iteration coverage:

* `I11` / `E-014` Phase B

Evidence status:

* `direct script evidence in 21F`

Purpose:

* run the anchor packets that produce split-adjacent topology witnesses.

Task list:

* preserve the locked packet set and stable-vs-unstable comparison,
* emit witness completeness, scheduler table, and schema/policy binding reports,
* keep explicit multi-GPU scheduler logging as part of the artifact contract.

Definition of done:

* topology-witness packet generation is replayable with the same stable-vs-unstable comparison surface.

#### `experiments/scripts/p21e_i11_e015_interpretation_builder.py`

Iteration coverage:

* `I12` / `E-015`

Evidence status:

* `direct script evidence in 21F`

Purpose:

* interpret the explanatory value of topology witnesses over authoritative `E-014` outputs.

Task list:

* require explicit `--source-root`,
* emit packet feature table, legacy-signature saturation, topology-by-cell effects, stepwise context, and explanatory-value report,
* preserve interpretation-only scope with no promotion semantics,
* support deterministic rerun comparison when interpretation roots are regenerated.

Definition of done:

* `E-015` is a reproducible interpretation layer over `E-014`, not a one-off analysis packet.

#### `experiments/scripts/p21e_i16_reasoncode_directionality_builder.py`

Iteration coverage:

* `I16` / `E-016`

Evidence status:

* `implemented (2026-03-13, validated in 21F S102)`

Purpose:

* build deterministic reason-code transition and topology directionality reports from authoritative `E-014/E-015` roots.

Task list:

* require explicit `--e014-root`, `--e015-root`, `--out-root`,
* emit transition behavior, directional consistency matrix, minimal explanatory bundle, and interpretation verdict,
* preserve report-only semantics and immutable-root manifest discipline.

Definition of done:

* `E-016` is reproducible from regenerated evidence roots with parity-gated source provenance.

#### `experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`

Iteration coverage:

* `I17` / `E-017`

Evidence status:

* `implemented (2026-03-13, validated in 21F S105)`

Purpose:

* define and emit the report-only shadow semantic partition using legacy gates plus the `I16` minimal bundle.

Task list:

* require explicit `--e016-root` (and any additional declared source roots),
* emit policy definitions + packet-level shadow labels + non-gating semantics note,
* fail closed on missing source artifacts or undeclared field dependencies.

Definition of done:

* shadow partition is deterministic, explicit, and auditable without runtime packets.

#### `experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py`

Iteration coverage:

* `I18` / `E-018`

Evidence status:

* `implemented (2026-03-13, validated in 21F S106)`

Purpose:

* apply `I17` shadow semantics across authoritative packet sets and test separation quality without modifying operational policies.

Task list:

* require explicit declared source roots and explicit `--shadow-policy-root`,
* emit per-packet adjudication table + separation summary + legacy-vs-shadow comparison,
* preserve strictly report-only, non-gating scope.

Definition of done:

* shadow adjudication behavior is reproducible and its separation strengths/weaknesses are explicit.

### Wrapper-facing implementation order

If the goal is a future `run_p21e_reconstruction_from_scratch.sh`, the scripts should be normalized in this order:

1. `p21e_i0_contract_lock_builder.py`
2. `p21e_i1_baseline_envelope_runner.py`
3. `p21e_i1_determinism_audit_runner.py`
4. `p21e_stagea_grid_runner.py`
5. enforce explicit source-root flags in wrapper usage for `i4-i18`
6. add `p21e_i10_routeb_interface_addendum_builder.py`

After that, the top-level wrapper can be a thin orchestrator instead of a large shell script containing handwritten reconstruction logic.

## Execution constraints for all iterations

* CUDA-only for real simulation packets (no heavy CPU substitution).
* One controlled heavy packet at a time by default; parallelize only when roots/IO are guaranteed isolated.
* Do not share video/snapshot output paths across concurrent runs.
* Preserve strict source-of-truth semantics: wrapper names are convenience; provenance fields are authoritative.
* No deep Stage-B/Stage-C consumer stack is run on any region unless it was explicitly promoted from I4 or I7.

# 15. Evidence logging protocol (21F mandatory)

All experiment evidence for this campaign is tracked in:

* `experiments/papers/21F-PhenomenologyExperiments-Log.md`

Mandatory lifecycle per experiment:

1. Proposal logged first.
2. Proposal validated (or iterated) and validation logged.
3. Experiment executed, with basic interpretation and full evidence log added.
4. Result validation performed and validation log added.
5. Only then may the next experiment begin.

Operational rule:

* No experiment can be considered complete, and no next-step promotion can occur, unless its result-validation log entry exists in `21F`.
