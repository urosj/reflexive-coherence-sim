# Paper 26G Handoff - Resume Point After A10 Step 30B

Date: 2026-05-05

Companion to:
- `experiments/papers/26G-ClaimUpgradeSeedFamiliesForPDE-RC.md`
- `experiments/papers/26A-LandscapeRepresentationInPDE-RC-ImplementationChecklist.md`
- `experiments/papers/26E-RetrospectiveAndPositioningForPDE-RCGeometry.md`

## Current State

Paper 26G is searching for PDE-native seed families that can improve the after-26F state without changing the solver, Appendix-C detectors, Paper-25 gates, or P26 contracts.

The active family is:

```text
Family A - stabilized Route-B spindle variant
```

The active candidate is:

```text
A10 - basin-ecology Route-B positive
```

Source and compiled field:

```text
configs/landscapes/p26g-family-a10-basin-ecology-routeb-positive-v1.json
outputs/p26/p26g-family-a10-basin-ecology-fields-512/positive/init_field.npz
```

The best current status is:

```text
claim_upgrade_blocked_by_retained_control_leakage_after_positive_discrimination_pass
```

This is a real improvement over A5-A9 and over the earlier A4 Step-30 result.
A10 now preserves positive-vs-holdout discrimination through the Step-30 perturbation panel, but it is still not claim-promoting because retained control leaks under perturbation.

## What A10 Proved

A10 passed the positive-only robustness filter across:

- seeds `2701`, `2702`, `2703`,
- perturbations `-2.5%`, baseline, `+5%`,
- 600 steps,
- `512x512`, `dx=0.1`,
- `simulations/active/simulation-v22-cuda.py`,
- unchanged Appendix-C event/action/split detectors.

Summary artifact:

```text
experiments/configs/p26g_family_a10_positive_robustness_screen_summary_v1.json
```

All nine positive triplets had nonzero event/action/split fractions.

Weakest passing point:

```text
-2.5% / seed 2702
event/action/split = 0.013333 / 0.003333 / 0.003333
```

Main interpretation:

```text
The daughter regions behave more like local basin ecologies than point anchors.
Distributed reserve support can stabilize underloaded and overloaded positive-lane cases better than a single anchor/corridor adjustment.
```

A10 also passed retained baseline validation:

```text
experiments/configs/p26g_family_a10_retained_baseline_summary_v1.json
```

Baseline result:

- control event/action/split stayed `0.0 / 0.0 / 0.0` for seeds `2701`, `2702`, `2703`,
- holdout event/action/split stayed `0.0 / 0.0 / 0.0` for seeds `2701`, `2702`, `2703`,
- positive beat holdout for all three seeds.

A10 then completed full Step-30B P20 robustness:

```text
experiments/configs/p26g_claim_upgrade_campaign_summary_a10_v1.json
```

Step-30B result:

- all 18 CUDA runs passed,
- positive beat holdout on event/action/split for all seeds under `-2.5%` and `+5%`,
- holdout remained zero for all seeds and perturbations,
- retained control leaked under perturbation.

## What A10 Has Not Proved

A10 has not yet proved:

- retained-control robustness under P20 perturbation,
- Paper-25 claim upgrade readiness,
- collapse, commitment, formal spark, semantic transfer, or PyGRC-equivalent event semantics.

The positive-only screen and retained baseline are now passed.
The full Step-30B panel is not passed because retained-control leakage violates the P20 robustness gate.

## Important Prior Lessons

Step 24B and 26F established:

```text
geometry support is necessary but not sufficient;
C0 mass must match the authored geometry support window.
```

Step 29-E through 29-J added:

```text
robustness is envelope-defined, not just baseline-defined.
geometry composition is nonlinear under the reflexive PDE loop.
small reserve-support changes can repair one seed and regress another.
```

The successful A10 design should therefore be treated as an evolved basin/loading configuration, not as a universal motif proof.

## Next Goal

Historical handoff goal before Steps 30-C through 31:

```text
claim_upgrade_blocked_by_retained_control_leakage_after_positive_discrimination_pass
```

to:

```text
candidate_continuation_support_review_ready
```

Current status after Step 30-Full-30AC and Step 31:

```text
candidate_continuation_support_review_ready reached
Step 31 produced
pass_non_promoting retained
```

The retained-control envelope blocker is resolved for Family A10/30AC.
The remaining blocker is interpretive/P25 authority, not control leakage.

## Completed Since Previous Handoff

- A10 retained field root was assembled:
  - `outputs/p26/p26g-family-a10-basin-ecology-retained-fields-512/`
- A10 retained baseline validation was run:
  - `outputs/p26/p26g-family-a10-basin-ecology-retained-baseline-v1/campaign_manifest.json`
  - `experiments/configs/p26g_family_a10_retained_baseline_summary_v1.json`
- A10 Step-30B robustness panel was run:
  - `outputs/p26/p26g-step30-b-a10-basin-ecology-p20-robustness-v1/campaign_manifest.json`
  - `experiments/configs/p26g_claim_upgrade_campaign_summary_a10_v1.json`

## Immediate Next Steps

This section is retained as the pre-30AC handoff path.
It is superseded by the Step 30-Z through 30-AE mechanism record, full Step-30 A10/30AC panel, and Step 31 audit refresh below.

### 1. Analyze retained-control leakage

The next step should not keep tuning A10 positive geometry as if positive geometry were still the blocker.

Step-30B shows:

- A10 positive remains detector-legible under perturbation,
- retained holdout remains zero,
- retained control leaks under perturbation.

Recommended next checklist step:

```text
Step 30-C - Retained-Control Leakage Analysis
```

Purpose:

```text
Determine whether control leakage is caused by the retained control field itself, the perturbation envelope, Appendix-C detector sensitivity to generic cell-1 activity, or a mismatch between control semantics and P20 amplitude perturbation review.
```

### 2. Decide whether to author a control-envelope step or stop 26G

The honest options are:

- author a retained-control redesign and rerun Step-30B,
- define a stricter or different retained-control policy in a later paper/step,
- record the fixed-control leakage as the current PDE limitation and stop before Step 31,
- activate Family B/C only if the question is motif generalization, not control leakage repair.

### 3. Only if retained-control leakage is resolved, refresh bridge/audits

Then run Step 31:

- after-26G descriptor event bridge,
- Step-10 representation failure audit,
- Step-11 claim-readiness audit,
- Step-16 e2e verification,
- P26 policy bundle registration.

Expected best near-term status:

```text
candidate_continuation_support_review_ready
```

Still forbidden without independent Paper-25 promotion:

- collapse,
- commitment,
- formal spark,
- semantic transfer,
- graph-equivalent event semantics.

## Suggested Next Checklist Step

Add or execute:

```text
Step 30-C - Retained-Control Leakage Analysis
```

Purpose:

```text
Explain why retained control leaks under P20 perturbation after A10 fixed positive-vs-holdout discrimination.
```

Recommended artifacts:

```text
experiments/configs/p26g_step30c_retained_control_leakage_analysis_v1.json
```

Step 30-C is now complete.
It classified the blocker as:

```text
retained_control_leakage_isolated_after_a10_positive_discrimination_pass
```

The analysis shows:

- baseline retained control is clean,
- A10 positive and retained holdout pass the Step-30B perturbation surfaces,
- retained control leaks only after amplitude perturbation,
- the next move should not be more A10 positive-geometry tuning.

If Step 30-C identifies a control redesign path, then proceed to:

```text
Step 30-D - Retained-Control Repair Or Envelope Decision
```

Recommended artifacts:

```text
configs/landscapes/p26g-family-a10-retained-control-*.json
experiments/configs/p26g_step30d_retained_control_decision_v1.json
```

Step 30-D is now complete as a rejected diagnostic attempt.
The simple route-B-inert control candidate was not acceptable:

```text
configs/landscapes/p26g-family-a10-routeb-inert-control-v1.json
experiments/configs/p26g_step30d_retained_control_decision_v1.json
```

Reason:

- it is not equivalent to the original `cell-1` control because it removes the nucleus/envelope condition,
- it leaks at baseline, so it also fails as a practical route-B-inert control.

The next open step is:

```text
Step 30-E - Cell-1-Equivalent Retained-Control Repair
```

This step must preserve the control role more strictly:

- keep cell-like carrier,
- keep an internal nucleus/envelope condition or explicitly equivalent internal structure,
- avoid Route-B two-daughter affordance,
- avoid silently swapping to `cell-0`.

Step 30-E is now closed as a diagnostic/rejection step.
It tried canonical `cell-3` as a possible richer control comparison:

```text
configs/landscapes/cell-3.json
experiments/configs/p26g_step30e_cell3_control_screen_v1.json
```

It was rejected:

- `cell-3` leaks at baseline,
- it leaks under both `-2.5%` and `+5%`,
- its organelles and valley channels appear too route-like for the Appendix-C Route-B detector.

This supports a stronger conclusion:

```text
The retained control should not be chosen by moving up or down the legacy cell ladder.
It should be engineered as a GRC-v3-like asymmetric cell-1-equivalent control.
```

The next open step is therefore:

```text
Step 30-F - GRCV3-Like Asymmetric Cell-1 Control
```

Design target:

- richer than legacy gaussian/blob `cell-1`,
- equivalent to `cell-1` in carrier/nucleus/envelope role,
- asymmetric and role-bearing,
- no route/channel affordances,
- no two-daughter split affordance,
- strict zero event/action/split under baseline, `-2.5%`, and `+5%`.

Result:

- candidate authored:
  - `configs/landscapes/p26g-family-a10-grcv3-asymmetric-cell1-control-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30f-grcv3-asym-cell1-control-fields-512/control/init_field.npz`,
- control-only screen:
  - `outputs/p26/p26g-step30f-grcv3-asym-cell1-control-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30f_grcv3_like_asymmetric_cell1_control_v1.json`.

Step 30-F is closed as a diagnostic rejection:

- `-2.5%` loading is clean for all three seeds,
- baseline leaks slightly,
- `+5%` loading leaks strongly, with worst event/action/split `0.098333/0.040000/0.040000` on seed `2702`,
- classification:
  - `grcv3_like_asymmetric_cell1_rejected_positive_mass_loading_leaks_routeb`.

Unexpected split-like control leakage:

- The candidate has no authored daughter basins.
- The candidate has no authored valley/channel route.
- The candidate has no authored initial flux.
- The candidate has no intended two-daughter split affordance.
- Despite that, `+5%` loading produced nonzero Appendix-C split-proxy fractions in all three seeds:
  - seed `2701`: split `0.010000`,
  - seed `2702`: split `0.040000`,
  - seed `2703`: split `0.015000`.
- Interpretation boundary:
  - these are detector-legible split proxies in a retained-control lane,
  - they are not semantic split, collapse, spark, or commitment claims.
- Technical lesson:
  - a single asymmetric carrier plus one nucleus/envelope role structure can self-organize into two-support Route-B-legible runtime geometry under positive mass loading,
  - avoiding explicit split primitives is not enough,
  - the next retained-control iteration needs geometry/mass co-tuning specifically against emergent split-proxy formation.

Interpretation:

- The candidate is closer to a valid `cell-1` replacement than `cell-0` because it preserves carrier, nucleus-like region, and envelope-like boundary.
- It avoids the explicit route/channel affordances that made `cell-3` leaky.
- It still fails because richer geometry plus positive mass loading becomes Route-B legible.
- The next control loop should explicitly co-tune control geometry and mass, following the 29-H through 29-J lesson rather than only enriching `cell-1` geometry.

Step 30-G - Cell-1-Equivalent Geometry/Mass Leakage Repair
```

Purpose:

- start from the 30-F asymmetric cell-1-equivalent retained control,
- preserve carrier/nucleus/envelope role structure,
- reduce the 30-F split-proxy leak by damping mass, nucleus offset, anisotropy, angular modulation, and envelope/internal-band contrast,
- keep A10 positive, holdout, detectors, solver, Appendix-C gates, and Paper-25 gates unchanged.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-grcv3-asymmetric-cell1-control-30g-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30g-cell1-geometry-mass-repair-fields-512/control/init_field.npz`,
- control-only screen:
  - `outputs/p26/p26g-step30g-cell1-geometry-mass-repair-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30g_cell1_equivalent_geometry_mass_repair_v1.json`.

Result:

- Step 30-G is rejected.
- `-2.5%` now leaks on seed `2702` with event/action/split `0.060000/0.046667/0.046667`.
- Baseline leaks on all three seeds, peaking at `0.070000/0.046667/0.046667`.
- `+5%` still leaks on all three seeds, peaking at `0.088333/0.041667/0.041667`.
- Classification:
  - `geometry_mass_damping_rejected_widened_split_proxy_leakage`.

Interpretation:

- Simple global damping is not a monotone repair.
- Peak event decreased slightly versus 30-F, but peak split increased and leakage widened into baseline and one negative-loading corner.
- The retained-control leakage is probably controlled by an interaction among carrier support, nucleus/envelope geometry, and mass envelope rather than by a single "too much mass" knob.
- The next repair should isolate variables around 30-F:
  - remove or weaken the internal containment band only,
  - recenter the nucleus only,
  - change envelope contrast only,
  - change carrier mass only,
  - then choose the direction that suppresses split-proxy formation.

Step 30-H - Shock-Absorbing Cell-1 Control
```

Hypothesis:

- The one-nucleus retained control may need perturbation-buffer geometry.
- The goal is not simply lower mass or weaker asymmetry.
- The control should redistribute perturbation pressure instead of letting the field organize into two Route-B-legible support lobes.
- This is a "shock absorber" interpretation of cell-1 equivalence: carrier + nucleus + envelope + perturbation buffer.

Design:

- Start from 30-F, not 30-G.
- Preserve one carrier, one nucleus-like role region, and one envelope-like boundary.
- Avoid authored daughters, route valleys, channels, and initial flux.
- Add:
  - continuous low-contrast outer pressure-absorbing sheath,
  - compliant nuclear envelope,
  - weak counter-pressure support opposite the nucleus offset,
  - diffusion band around the counter-pressure support.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-grcv3-shock-absorbing-cell1-control-30h-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30h-shock-absorbing-cell1-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30h-shock-absorbing-cell1-screen-v1/campaign_manifest.json`,
- supplemental duplicate corner:
  - `outputs/p26/p26g-step30h-shock-absorbing-cell1-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30h_shock_absorbing_cell1_control_v1.json`.

Result:

- Step 30-H is rejected.
- `+5%` loading improved strongly:
  - all three seeds are only `0.003333/0.001667/0.001667` event/action/split.
- `-2.5%` loading failed strongly:
  - split ranges from `0.050000` to `0.066667`.
- Baseline seed `2702` failed strongly:
  - event/action/split `0.098333/0.066667/0.066667`.
- Classification:
  - `shock_absorber_suppressed_positive_loading_but_introduced_negative_loading_split_proxy`.

Interpretation:

- The shock-absorber idea is partly supported because positive-loading split leakage was almost eliminated.
- The current design is polarity-biased: it handles positive pressure but becomes split-proxy legible under negative/relief pressure.
- The weak localized counter-pressure support may become a second support under relief even though it is not authored as a daughter.
- A valid next design should keep the continuous sheath idea but avoid localized counter-support:
  - sheath-only bidirectional buffer,
  - phase-reversed sheath,
  - or a smoother annular compliance field without a support pad.

Step 30-I - Dual-Buffer Cell-1 Control
```

Hypothesis:

- Step 30-H showed the outer sheath can suppress positive-loading leakage.
- Step 30-H also showed that localized counter-support becomes dangerous under relief.
- Therefore negative pressure should be handled by internal tightening around the nucleus, not opposite-side reinforcement.
- The intended duality is:
  - outer compliance for positive pressure,
  - inner cohesion for negative relief.

Design:

- Keep the outer pressure-absorbing sheath from 30-H.
- Remove the localized counter-pressure support.
- Remove the counter-pressure diffusion pad.
- Add a continuous annular tightening collar around the nucleus.
- Preserve carrier/nucleus/envelope role structure.
- Avoid authored daughters, channels, valleys, and initial flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-grcv3-dual-buffer-cell1-control-30i-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30i-dual-buffer-cell1-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30i-dual-buffer-cell1-screen-v1/campaign_manifest.json`,
- supplemental missing corner:
  - `outputs/p26/p26g-step30i-dual-buffer-cell1-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30i_dual_buffer_cell1_control_v1.json`.

Result:

- Step 30-I is rejected.
- `-2.5%` improves compared to 30-H:
  - max split `0.035000`, down from `0.066667`.
- Baseline improves compared to 30-H:
  - max split `0.028333`, down from `0.066667`.
- `+5%` regresses compared to 30-H:
  - max split `0.016667`, up from `0.001667`.
- All perturbation regimes still have nonzero event/action/split.
- Classification:
  - `dual_buffer_balanced_polarity_but_retained_control_still_leaks`.

Interpretation:

- The design direction is more balanced than 30-H.
- Internal tightening is a better negative-pressure response than opposite-side reinforcement.
- The current collar/sheath balance is still too detector-legible.
- The next repair should tune this architecture:
  - reduce outer-sheath mass/modulation to recover positive-loading suppression,
  - smooth or strengthen the inner collar carefully to preserve negative-loading improvement,
  - avoid localized support pads and avoid global damping.

Step 30-J - Prediction-Driven Dual-Buffer Tuning
```

Prediction:

- 30-I has the right architecture but wrong collar/sheath balance.
- Keep the dual-buffer architecture.
- Smooth the outer sheath and membrane to recover 30-H-like `+5%` behavior.
- Keep a widened/smoothed inner collar to preserve 30-I's negative-relief improvement.
- Slightly recenter the nucleus to reduce baseline separatrix sensitivity.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-grcv3-dual-buffer-cell1-control-30j-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30j-dual-buffer-tuning-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30j-dual-buffer-tuning-screen-v1/campaign_manifest.json`,
- supplemental missing corner:
  - `outputs/p26/p26g-step30j-dual-buffer-tuning-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30j_prediction_driven_dual_buffer_tuning_v1.json`.

Result:

- Step 30-J is rejected by the strict retained-control gate.
- `+5%` improved relative to 30-I:
  - max split `0.008333`, down from `0.016667`.
- Baseline improved relative to 30-I:
  - max split `0.016667`, down from `0.028333`.
- `-2.5%` became seed-corner brittle:
  - seed `2701`: event/action/split `0.095000/0.051667/0.051667`,
  - seeds `2702` and `2703`: clean.
- Classification:
  - `prediction_partly_confirmed_but_seed2701_negative_loading_brittleness_blocks_control`.

Interpretation:

- The prediction was partly confirmed.
- The design model is now regime-predictive:
  - outer-sheath smoothing improved positive loading,
  - reduced modulation/recentering improved baseline peak,
  - but relief robustness remains seed-corner brittle.
- This is no longer random search; it is nonlinear corner tuning.
- Next direction:
  - preserve 30-J sheath/membrane changes,
  - target only the `-2.5%`, seed `2701` failure,
  - likely restore a small amount of inner-collar cohesion or nucleus offset without reopening `+5%`.

Step 30-K - Targeted Inner-Collar Tuning
```

Prediction:

- 30-J's remaining blocker was localized to `-2.5%`, seed `2701`.
- Keep 30-J sheath, membrane, nucleus placement, and outer pressure geometry unchanged.
- Change only the inner collar:
  - coherence `0.765/0.725 -> 0.775/0.730`,
  - outer radius `0.235 -> 0.245`,
  - anisotropy and modulation unchanged.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-grcv3-dual-buffer-cell1-control-30k-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30k-inner-collar-tuning-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30k-inner-collar-tuning-screen-v1/campaign_manifest.json`,
- supplemental missing corner:
  - `outputs/p26/p26g-step30k-inner-collar-tuning-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30k_targeted_inner_collar_tuning_v1.json`.

Result:

- Step 30-K is rejected.
- Baseline is fully clean across all three seeds.
- `-2.5%` seed `2701` remains leaky:
  - event/action/split `0.095000/0.048333/0.048333`.
- `-2.5%` seeds `2702` and `2703` remain clean.
- `+5%` seeds `2701` and `2702` are clean.
- `+5%` seed `2703` reopens:
  - event/action/split `0.085000/0.035000/0.035000`.
- Classification:
  - `targeted_collar_tuning_rejected_edge_leakage_shifted_not_resolved`.

Interpretation:

- Inner-collar-only tuning is insufficient.
- It confirms baseline cleanliness is achievable in this architecture.
- The remaining problem is coupled edge-corner brittleness:
  - negative relief seed `2701`,
  - positive loading seed `2703`.
- Further repair, if attempted, should be a narrow two-knob compromise rather than a single collar knob.
- This is strong evidence that retained-control engineering has reached nonlinear corner-balancing, not random geometry search.

Step 30-L - Distributed Compliance Cell-1 Control
```

Structural decision:

- 30-J and 30-K shifted leakage between edge corners instead of eliminating it.
- This indicates a missing structural compliance mechanism, not just a bad single parameter.
- Step 30-L replaced the dual sheath/collar architecture with distributed low-contrast bands.

Design:

- Preserve one carrier, one nucleus-like role region, and one envelope-like boundary.
- Remove strong collar behavior.
- Remove localized counter-support.
- Remove angular modulation bumps.
- Add weak graded compliance bands from nucleus to membrane:
  - low-contrast nuclear envelope,
  - inner compliance band,
  - middle compliance band,
  - outer compliance band,
  - pre-membrane compliance sheath,
  - smooth membrane.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30l-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30l-distributed-compliance-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30l-distributed-compliance-screen-v1/campaign_manifest.json`,
- supplemental missing corner:
  - `outputs/p26/p26g-step30l-distributed-compliance-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30l_distributed_compliance_cell1_control_v1.json`.

Result:

- Step 30-L is rejected.
- Peak split reduced to `0.033333`, lower than 30-K's `0.048333`.
- `+5%` is mostly controlled:
  - seeds `2701` and `2702` are clean,
  - seed `2703` is low at `0.010000/0.005000/0.005000`.
- `-2.5%` leaks across all seeds:
  - max event/action/split `0.053333/0.033333/0.033333`.
- Baseline leaks broadly at low level:
  - split around `0.010000-0.011667`.
- Classification:
  - `distributed_compliance_rejected_peak_reduced_but_leakage_broadened`.

Interpretation:

- The structural pivot helped: edge peaks are smaller and sharp corner-swapping is reduced.
- It also made the control too permissive: low-level baseline and relief leakage spread across seeds.
- The likely missing design is distributed compliance plus stronger central identity or stricter outer containment.
- This confirms retained-control modernization is a structural PDE-geometry problem, not merely fine parameter tuning.

Step 30-M - Distributed Compliance With Central Identity Lock
```

Hypothesis:

- 30-L reduced peak edge brittleness but made baseline and relief leakage broad.
- Add central identity lock while preserving distributed compliance:
  - stronger nucleus,
  - stronger nuclear envelope,
  - stronger inner compliance band,
  - slightly reduced outer permissiveness.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30m-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30m-central-identity-lock-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30m-central-identity-lock-screen-v1/campaign_manifest.json`,
- supplemental missing corner:
  - `outputs/p26/p26g-step30m-central-identity-lock-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30m_distributed_compliance_central_identity_lock_v1.json`.

Result:

- Step 30-M is rejected.
- Peak split improves:
  - 30-L max split `0.033333`,
  - 30-M max split `0.021667`.
- Relief improves:
  - 30-L `-2.5%` max split `0.033333`,
  - 30-M `-2.5%` max split `0.013333`.
- Baseline remains nonzero and slightly worsens at peak:
  - 30-L `0.011667`,
  - 30-M `0.015000`.
- Positive loading worsens:
  - 30-L `+5%` max split `0.005000`,
  - 30-M `+5%` max split `0.021667`.
- Classification:
  - `central_identity_lock_rejected_peak_reduced_but_positive_loading_reopened`.

Interpretation:

- Central identity is a useful missing structure.
- It reduces relief leakage and lowers the overall peak.
- But strengthening central identity plus reducing outer permissiveness reopens positive-loading leakage.
- The next compromise should preserve some central identity gain while restoring enough outer compliance to keep `+5%` controlled.
- The current structural model:
  - distributed compliance reduces edge brittleness,
  - central identity reduces relief leakage,
  - outer compliance controls pressure loading.

Step 30-N - Distributed Compliance / Central Identity Compromise
```

Hypothesis:

- 30-M showed central identity reduces relief leakage but reduced outer permissiveness reopens `+5%`.
- 30-N restores more outer compliance and weakens central identity to an intermediate level.
- Goal:
  - recover `+5%` behavior,
  - keep some relief gain,
  - avoid broad baseline leakage.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30n-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30n-identity-compliance-compromise-fields-512/control/init_field.npz`,
- primary screen:
  - `outputs/p26/p26g-step30n-identity-compliance-compromise-screen-v1/campaign_manifest.json`,
- supplemental missing corner:
  - `outputs/p26/p26g-step30n-identity-compliance-compromise-screen-plus050-seed2703-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30n_distributed_compliance_identity_compromise_v1.json`.

Result:

- Step 30-N is rejected.
- `+5%` is fully clean across all three seeds.
- Baseline improves relative to 30-M:
  - max split `0.010000`.
- `-2.5%` regresses relative to 30-M:
  - max split `0.033333`,
  - roughly back to 30-L relief levels.
- Classification:
  - `identity_compliance_compromise_rejected_positive_loading_fixed_relief_regressed`.

Interpretation:

- Restoring outer compliance fixed pressure loading.
- Weakening central identity lost relief control.
- This confirms the structural model:
  - outer compliance controls pressure loading,
  - central identity controls relief,
  - distributed compliance controls peak brittleness.
- A future candidate should combine:
  - 30-N outer compliance,
  - 30-M central identity,
  - without 30-M's reduced outer permissiveness.
- That means central identity and outer pressure compliance need to be decoupled rather than moved together.

Step 30-O - Decoupled Central Identity / Outer Compliance Test
```

Hypothesis:

- 30-N outer compliance appeared to control `+5%` pressure loading.
- 30-M central identity appeared to control `-2.5%` relief leakage.
- 30-O tested whether these two controls could be combined directly:
  - preserve 30-N outer compliance,
  - restore 30-M central identity,
  - keep distributed compliance,
  - keep zero angular modulation,
  - add no localized counter-support,
  - add no daughter/channel/flux primitives.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-distributed-compliance-cell1-control-30o-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30o-decoupled-identity-compliance-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30o-decoupled-identity-compliance-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30o_decoupled_identity_outer_compliance_v1.json`.

Result:

- Step 30-O is rejected.
- The decoupling prediction failed.
- `+5%` remained bounded but not strictly clean:
  - max split `0.008333`.
- Baseline remained nonzero:
  - max split `0.013333`.
- `-2.5%` worsened:
  - max split `0.038333`,
  - worse than 30-N (`0.033333`),
  - much worse than 30-M (`0.013333`).
- Classification:
  - `decoupled_identity_outer_compliance_rejected_relief_worsened_despite_pressure_control`.

Interpretation:

- Central identity and outer compliance are not independent knobs in the evolved PDE field.
- Preserving outer compliance mostly preserved pressure-loading behavior, but restoring central identity changed the relief mode rather than recovering 30-M's relief control.
- The prior model was directionally useful but too linear:
  - distributed compliance reduces peak brittleness,
  - outer compliance helps pressure loading,
  - central identity can help relief,
  - but their composition is nonlinear and substrate-coupled.
- The next useful design should not simply combine best scalar settings from 30-M and 30-N.
- A stronger retained-control candidate needs a different structural move:
  - redistribute relief pressure without creating daughter-like supports,
  - smooth radial gradients without becoming too permissive,
  - keep a single-nucleus identity that does not transiently organize into two detector-legible supports.

Step 30-P - Distributed Identity Gradient Control
```

Hypothesis:

- 30-O suggested that a stiff nucleus inside a compliant carrier can become a relief-sensitive separatrix generator.
- Step 30-P tested this as a learning run, not merely a pass/fail search.
- Design move:
  - lower peak nucleus stiffness,
  - widen the identity-bearing core,
  - smooth coherence drops across the envelope and compliance bands,
  - reduce anisotropy,
  - recenter the nucleus,
  - preserve outer pressure compliance,
  - add no localized support, daughter basin, channel, angular modulation, or flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-distributed-identity-gradient-cell1-control-30p-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30p-distributed-identity-gradient-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30p-distributed-identity-gradient-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30p_distributed_identity_gradient_control_v1.json`.

Result:

- Step 30-P is rejected.
- Relief peak improved relative to 30-O:
  - 30-O `-2.5%` max split `0.038333`,
  - 30-P `-2.5%` max split `0.026667`.
- `+5%` pressure loading remained low:
  - max split `0.005000`.
- Baseline regressed sharply:
  - baseline max split `0.048333`,
  - seed `2702`: event/action/split `0.088333/0.048333/0.048333`,
  - seed `2703`: event/action/split `0.056667/0.035000/0.035000`.
- Classification:
  - `distributed_identity_gradient_rejected_baseline_two_support_legibility`.

Interpretation:

- The hard-center/separatrix hypothesis is partially supported.
- Smoothing the central identity reduced relief leakage and preserved pressure-loading control.
- But the distributed identity gradient became too permissive at rest.
- New nonlinear pattern:
  - hard identity stabilizes baseline but can fail under relief,
  - distributed identity improves relief/pressure behavior but can become intrinsically two-support legible at baseline.
- The next design, if attempted, should restore baseline anchoring without returning to a hard central obstacle.
- This likely requires a separate inert baseline anchor or mass sink that is not shaped like a daughter support and does not create a route-like interface.

Step 30-Q - Distributed Identity With Inert Baseline Anchor
```

Hypothesis:

- 30-P showed that distributed identity improves relief and pressure behavior but destroys baseline inertness.
- Step 30-Q tested whether a weak symmetric anchor can restore baseline inertness without becoming a hard-center relief separatrix.
- Design move:
  - preserve the 30-P distributed identity gradient,
  - add a compact circular inert anchor at the center,
  - use no offset and no anisotropy in the anchor,
  - preserve outer pressure compliance,
  - add no localized counter-support, daughter basin, channel, angular modulation, or flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-distributed-identity-inert-anchor-cell1-control-30q-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30q-distributed-identity-inert-anchor-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30q-distributed-identity-inert-anchor-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30q_distributed_identity_inert_anchor_control_v1.json`.

Result:

- Step 30-Q is rejected.
- Relief improved relative to 30-P:
  - 30-P `-2.5%` max split `0.026667`,
  - 30-Q `-2.5%` max split `0.018333`.
- Baseline improved but remained leaky:
  - 30-P baseline max split `0.048333`,
  - 30-Q baseline max split `0.038333`,
  - seed `2703` remained strongly detector-legible at rest.
- Pressure loading regressed:
  - 30-P `+5%` max split `0.005000`,
  - 30-Q `+5%` max split `0.018333`.
- Classification:
  - `inert_anchor_rejected_partial_baseline_relief_gain_pressure_reopened`.

Interpretation:

- The inert-anchor hypothesis is partially supported.
- A compact symmetric anchor can improve relief and baseline peaks.
- But the compact anchor also acts as a pressure-loading focus.
- This shows baseline anchoring is possible in principle, but it must be isolated from pressure amplification.
- Next plausible direction:
  - replace compact anchor with a broad low-gradient plateau or annular inert moat,
  - avoid a high-coherence central point,
  - keep distributed identity and outer pressure compliance.

Step 30-R - Cell-Like Nuclear Membrane Control
```

Hypothesis:

- 30-Q showed compact anchoring can improve baseline/relief peaks but becomes a pressure-loading focus.
- A plateau might work, but it is more artificial than the observed/naturalistic cell geometry.
- Step 30-R therefore tested a nucleus with its own soft membrane boundary:
  - one carrier,
  - one soft nuclear interior,
  - a mild nuclear membrane,
  - an outer nuclear compliance band,
  - no daughter basin,
  - no route channel,
  - no localized counter-support,
  - no angular modulation,
  - no flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-nuclear-membrane-cell1-control-30r-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30r-nuclear-membrane-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30r-nuclear-membrane-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30r_cell_like_nuclear_membrane_control_v1.json`.

Result:

- Step 30-R is rejected.
- Baseline improved strongly:
  - 30-P baseline max split `0.048333`,
  - 30-Q baseline max split `0.038333`,
  - 30-R baseline max split `0.011667`.
- Relief remained bounded but nonzero:
  - 30-R `-2.5%` max split `0.025000`.
- Pressure loading reopened strongly:
  - 30-R `+5%` max split `0.043333`,
  - seed `2702` event/action/split `0.093333/0.043333/0.043333`.
- Classification:
  - `nuclear_membrane_rejected_baseline_fixed_pressure_loading_reopened`.

Interpretation:

- The nuclear-membrane hypothesis is partially supported.
- The naturalistic nucleus boundary is the best baseline-identity primitive so far.
- It is better for baseline than pure distributed identity or compact inert anchor.
- But the membrane/ring boundary becomes pressure-legible under positive loading.
- New retained-control model:
  - nuclear membrane solves much of baseline identity,
  - distributed identity helps relief/pressure smoothing,
  - compact anchor helps baseline/relief but focuses pressure,
  - nuclear membrane avoids compact point focus but creates a pressure-facing ring.
- If another iteration is attempted, preserve the nuclear membrane and modify only pressure buffering outside it:
  - broader cytoplasmic damping shell,
  - softer membrane exterior contrast,
  - or shifted pressure compliance away from the nuclear ring.

Step 30-S - Pressure-Buffered Nuclear Membrane Control
```

Hypothesis:

- 30-R showed that the nuclear membrane is the best baseline-identity primitive so far.
- 30-R failed because the membrane/ring boundary became `+5%` pressure-legible.
- Step 30-S preserved the nuclear membrane and changed only the pressure-buffering architecture around it:
  - softened nuclear membrane contrast,
  - broadened perinuclear pressure buffer,
  - added a wider cytoplasmic pressure-damping shell,
  - preserved outer cell pressure compliance,
  - added no daughter basin,
  - added no route channel,
  - added no localized counter-support,
  - added no angular modulation,
  - added no flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-pressure-buffered-nuclear-membrane-cell1-control-30s-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30s-pressure-buffered-nuclear-membrane-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30s-pressure-buffered-nuclear-membrane-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30s_pressure_buffered_nuclear_membrane_control_v1.json`.

Result:

- Step 30-S is rejected under the strict zero-control gate.
- It is the best balanced late-loop retained-control candidate so far.
- Pressure loading was fixed relative to 30-R:
  - 30-R `+5%` max split `0.043333`,
  - 30-S `+5%` max split `0.003333`.
- Baseline identity was preserved:
  - 30-R baseline max split `0.011667`,
  - 30-S baseline max split `0.011667`.
- Relief improved:
  - 30-R `-2.5%` max split `0.025000`,
  - 30-S `-2.5%` max split `0.015000`.
- Overall peak improved:
  - 30-Q max split `0.038333`,
  - 30-R max split `0.043333`,
  - 30-S max split `0.015000`.
- Classification:
  - `pressure_buffered_nuclear_membrane_rejected_strict_gate_but_best_balanced_control`.

Interpretation:

- The pressure-buffered nuclear membrane hypothesis is mostly supported.
- This is strong evidence that the late-loop structural model is correct:
  - nuclear membrane geometry supplies baseline identity,
  - exterior pressure buffering prevents positive loading from making the membrane ring-legible,
  - residual low-level baseline/relief leakage remains.
- The next refinement, if attempted, should be narrow:
  - keep the 30-S architecture,
  - do not change pressure buffering substantially,
  - target residual baseline/relief leakage only,
  - likely through slight resting-identity strengthening or low-level cytoplasmic drift reduction.
- This is mechanism-guided geometry engineering rather than random search.

Step 30-T - Residual-Tuned Nuclear Membrane Control
```

Hypothesis:

- 30-S mostly worked but retained low-level baseline and relief leakage.
- Step 30-T preserved all 30-S radii and the pressure-buffer layout.
- It applied only a mild upward coherence shift through:
  - soft nuclear interior,
  - nuclear membrane exterior,
  - perinuclear buffer,
  - cytoplasmic pressure damping shell,
  - outer cytoplasmic gradient.
- The goal was to reduce residual drift without reopening `+5%`.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-residual-tuned-nuclear-membrane-cell1-control-30t-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30t-residual-tuned-nuclear-membrane-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30t-residual-tuned-nuclear-membrane-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30t_residual_tuned_nuclear_membrane_control_v1.json`.

Result:

- Step 30-T is rejected under the strict zero-control gate.
- It is the best balanced late-loop retained-control candidate so far.
- Relief improved:
  - 30-S `-2.5%` max split `0.015000`,
  - 30-T `-2.5%` max split `0.010000`.
- Pressure loading improved:
  - 30-S `+5%` max split `0.003333`,
  - 30-T `+5%` max split `0.001667`.
- Baseline peak did not improve:
  - 30-S baseline max split `0.011667`,
  - 30-T baseline max split `0.011667`,
  - seed `2701` remained the blocking baseline corner.
- Overall peak improved:
  - 30-S max split `0.015000`,
  - 30-T max split `0.011667`.
- Classification:
  - `residual_tuned_nuclear_membrane_rejected_baseline_peak_persists_but_relief_pressure_improve`.

Interpretation:

- The narrow coherence tune worked for relief and pressure.
- It did not solve the baseline seed-2701 mode.
- The remaining blocker is probably not simple weak identity.
- More likely it is a seed-sensitive resting mode tied to:
  - nucleus area,
  - slight center offset,
  - low-order elliptic bias,
  - or residual cytoplasmic drift.
- Deferred later test already noted:
  - smaller nucleus area, closer to original `cell-1`.
- If another immediate iteration is attempted, it should not simply strengthen coherence again.
  It should target baseline seed `2701` specifically while preserving 30-T's pressure/relief gains.

Step 30-U - Full-Area Nested Cell Symmetry Cleanup
```

Hypothesis:

- 30-T remained blocked by a baseline seed-2701 resting mode.
- Before shrinking nucleus area, Step 30-U tested whether full-area nested-cell stability could be recovered by removing low-order asymmetry:
  - preserve full nucleus area,
  - preserve all 30-T radii,
  - preserve all 30-T coherence levels,
  - center the nucleus exactly,
  - reduce elliptic bias across membrane and buffer stack,
  - neutralize orientations.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-full-area-nested-cell-symmetry-cleanup-30u-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30u-full-area-nested-cell-symmetry-cleanup-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30u-full-area-nested-cell-symmetry-cleanup-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30u_full_area_nested_cell_symmetry_cleanup_v1.json`.

Result:

- Step 30-U is rejected under the strict zero-control gate.
- The symmetry-cleanup hypothesis is contradicted.
- Baseline worsened:
  - 30-T baseline max split `0.011667`,
  - 30-U baseline max split `0.030000`,
  - all three baseline seeds became detector-legible.
- Relief did not improve overall:
  - 30-T `-2.5%` max split `0.010000`,
  - 30-U `-2.5%` max split `0.011667`.
- Pressure loading worsened:
  - 30-T `+5%` max split `0.001667`,
  - 30-U `+5%` max split `0.006667`.
- Overall peak worsened:
  - 30-T max split `0.011667`,
  - 30-U max split `0.030000`.
- Classification:
  - `full_area_symmetry_cleanup_rejected_centering_circularization_worsened_baseline`.

Interpretation:

- The residual baseline blocker is not simply low-order asymmetry.
- The slight offset and elliptic bias in 30-T were likely stabilizing imperfections.
- Perfect radial symmetry appears to permit a broader resting split mode.
- Full-area nested-cell stability remains possible, but not through simple centering/circularization.
- Smaller nucleus area is now more justified as a later test, because the full-area symmetry cleanup failed.
- Another alternative is to preserve 30-T's controlled asymmetry and target baseline seed `2701` with a smaller local change rather than removing asymmetry globally.

Step 30-V - Controlled-Asymmetry Nuclear Membrane Control
```

Hypothesis:

- 30-U showed exact centering/circularization worsened baseline.
- 30-T's small offset and elliptic bias were probably stabilizing.
- Step 30-V returned to 30-T and increased controlled asymmetry slightly:
  - nucleus offset from `[0.500, 0.503]` to `[0.498, 0.505]`,
  - mild outer cytoplasmic/pressure-sheath anisotropy increase,
  - no new primitives,
  - no angular modulation,
  - no route/channel/flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-controlled-asymmetry-nuclear-membrane-cell1-control-30v-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30v-controlled-asymmetry-nuclear-membrane-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30v-controlled-asymmetry-nuclear-membrane-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30v_controlled_asymmetry_nuclear_membrane_control_v1.json`.

Result:

- Step 30-V is rejected under the strict zero-control gate.
- Controlled-asymmetry hypothesis is partially supported.
- Baseline improved strongly:
  - 30-T baseline max split `0.011667`,
  - 30-V baseline max split `0.005000`,
  - baseline seed `2701` reached split `0.000000`.
- Relief worsened:
  - 30-T `-2.5%` max split `0.010000`,
  - 30-V `-2.5%` max split `0.020000`,
  - seed `2701` became the relief blocker.
- Pressure loading worsened:
  - 30-T `+5%` max split `0.001667`,
  - 30-V `+5%` max split `0.020000`.
- Overall peak worsened:
  - 30-T max split `0.011667`,
  - 30-V max split `0.020000`.
- Classification:
  - `controlled_asymmetry_rejected_baseline_pinned_but_relief_pressure_reopened`.

Interpretation:

- Controlled asymmetry can pin the baseline mode.
- The 30-V asymmetry amplitude/phase is too strong or too pressure-facing.
- The useful region is bracketed:
  - 30-T is balanced but baseline-leaky,
  - 30-V pins baseline but overdrives relief/pressure.
- A later candidate should either:
  - interpolate asymmetry between 30-T and 30-V,
  - or apply asymmetry only to the baseline-pinning layer while leaving the outer pressure sheath closer to 30-T.
- This reinforces the larger lesson:
  - stable full-area nested-cell building blocks likely require controlled asymmetry,
  - not perfect symmetry,
  - but the asymmetry must be isolated from pressure/relief affordances.

Step 30-W - Membrane-Only Cell-0 Retained-Control Fallback
```

Hypothesis:

- Original Step 30 only needs a non-leaky retained control.
- The nested-cell building-block goal is richer than the immediate retained-control gate.
- Step 30-W tested whether a simpler membrane-only `cell-0` with late-30* pressure-buffered membrane geometry can serve as a retained-control fallback:
  - no nucleus,
  - no nuclear membrane,
  - one smooth cell interior,
  - cytoplasmic pressure-buffer shells,
  - outer cell membrane/sheath,
  - no daughter/channel/flux.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-membrane-only-cell0-control-30w-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30w-membrane-only-cell0-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30w-membrane-only-cell0-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30w_membrane_only_cell0_control_v1.json`.

Result:

- Step 30-W is rejected under the strict zero-control gate.
- The membrane-only fallback is not accepted.
- Baseline worsened relative to 30-T:
  - 30-T baseline max split `0.011667`,
  - 30-W baseline max split `0.018333`.
- Relief did not improve:
  - 30-T `-2.5%` max split `0.010000`,
  - 30-W `-2.5%` max split `0.010000`.
- Pressure loading remained low but did not improve:
  - 30-T `+5%` max split `0.001667`,
  - 30-W `+5%` max split `0.003333`.
- Overall peak worsened:
  - 30-T max split `0.011667`,
  - 30-W max split `0.018333`.
- Classification:
  - `membrane_only_cell0_rejected_baseline_identity_worse_than_nested_cell`.

Interpretation:

- The nucleus/nuclear membrane is not only a leakage source.
- In the best late-loop candidates it also supplies baseline identity.
- Removing it avoids nuclear-ring pressure failure, but it makes baseline identity worse.
- A membrane-only `cell-0` does not serve as a retained-control fallback under the current strict envelope.
- The strongest current retained-control path remains:
  - pressure-buffered nuclear membrane,
  - with controlled asymmetry interpolation,
  - or a later smaller-nucleus-area test.

Step 30-X - Biological Nuclear-Mass Allocation Control
```

Hypothesis:

- 30-W showed the nucleus/nuclear membrane is necessary for baseline identity.
- 30-T remained the best balanced nested-cell candidate.
- Compiled support analysis showed:
  - 30-T nucleus area share `0.104680`,
  - 30-T nucleus effective support share `0.112518`.
- Biology-inspired heuristic suggested testing toward:
  - about `0.10` nucleus area share,
  - about `0.15` nucleus effective support share.
- Step 30-X preserved 30-T architecture and mild asymmetry, but shifted support toward the nucleus.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-biological-nuclear-mass-allocation-cell1-control-30x-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30x-biological-nuclear-mass-allocation-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30x-biological-nuclear-mass-allocation-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30x_biological_nuclear_mass_allocation_control_v1.json`.

Compiled support measurement:

- 30-X nucleus area share:
  - `0.104680`.
- 30-X nucleus effective support share:
  - `0.124035`.
- The target was not fully reached, but the compiled field moved in the intended direction without making an extreme hard-nucleus candidate.

Result:

- Step 30-X is rejected under the strict zero-control gate.
- Biological-allocation hypothesis is not confirmed.
- Baseline worsened:
  - 30-T baseline max split `0.011667`,
  - 30-X baseline max split `0.023333`.
- Relief worsened:
  - 30-T `-2.5%` max split `0.010000`,
  - 30-X `-2.5%` max split `0.021667`.
- Pressure loading worsened:
  - 30-T `+5%` max split `0.001667`,
  - 30-X `+5%` max split `0.020000`.
- Overall peak worsened:
  - 30-T max split `0.011667`,
  - 30-X max split `0.023333`.
- Classification:
  - `biological_nuclear_mass_allocation_rejected_nucleus_overweighting_activates_leakage`.

Interpretation:

- The nucleus is necessary, but overweighting it activates leakage.
- For this fixed-substrate PDE control, the useful nucleus support share appears closer to 30-T's `~11%` than the biology-inspired `15%` target.
- Biological analogy is useful for hypothesis generation, but cannot be copied directly into PDE support allocation.
- Naturalistic proportions must be empirically calibrated against:
  - double-well field mechanics,
  - fixed Euclidean substrate,
  - Appendix-C detector legibility.
- Next likely levers:
  - interpolate controlled asymmetry between 30-T and 30-V,
  - or test smaller nucleus area with 30-T-like support share,
  - but do not simply increase nucleus mass again.

Step 30-Y - Solid Nuclear Membrane Control
```

Hypothesis:

- 30-X showed that adding nucleus support mass is the wrong direction.
- The alternative missing-property hypothesis was that the retained control needs a tougher internal nuclear boundary:
  - resistant enough to preserve identity under baseline and pressure,
  - not simply heavier,
  - and still not an authored two-daughter/channel/flux affordance.
- Step 30-Y returned to 30-T-like support allocation and changed mainly the nuclear membrane:
  - 30-T broad soft nuclear membrane `0.110 -> 0.164`,
  - 30-Y narrow high-contrast nuclear membrane `0.110 -> 0.140`,
  - nucleus effective support remains close to 30-T, not 30-X.

Artifacts:

- source:
  - `configs/landscapes/p26g-family-a10-solid-nuclear-membrane-cell1-control-30y-v1.json`,
- compiled field:
  - `outputs/p26/p26g-step30y-solid-nuclear-membrane-fields-512/control/init_field.npz`,
- CUDA screen:
  - `outputs/p26/p26g-step30y-solid-nuclear-membrane-screen-v1/campaign_manifest.json`,
- record:
  - `experiments/configs/p26g_step30y_solid_nuclear_membrane_control_v1.json`.

Compiled support measurement:

- 30-Y nucleus area share:
  - `0.104680`.
- 30-Y nucleus effective support share:
  - `0.113471`.
- Nuclear membrane ring mean:
  - `0.609076`.
- Perinuclear mean:
  - `0.564733`.

Result:

- Step 30-Y is rejected under the strict zero-control gate.
- Solid nuclear membrane hypothesis is partially confirmed.
- Baseline improved:
  - 30-T baseline max split `0.011667`,
  - 30-Y baseline max split `0.006667`.
- Relief worsened:
  - 30-T `-2.5%` max split `0.010000`,
  - 30-Y `-2.5%` max split `0.018333`.
- Pressure loading remained bounded:
  - 30-T `+5%` max split `0.001667`,
  - 30-Y `+5%` max split `0.001667`.
- Overall peak worsened:
  - 30-T max split `0.011667`,
  - 30-Y max split `0.018333`.
- Classification:
  - `solid_nuclear_membrane_partial_success_rejected_by_relief_brittleness`.

Interpretation:

- The membrane ring in this step is the nucleus membrane, not the outer cell membrane.
- Making the nuclear membrane tough is not equivalent to adding nucleus mass:
  - baseline and `+5%` behavior improved or stayed controlled,
  - but `-2.5%` relief exposed seed-2702 brittleness.
- This supports a sharper structural model:
  - internal boundary resistance is a real retained-control property,
  - but a too-solid nuclear membrane becomes a relief-sensitive separatrix.
- The next control hypothesis should search for a tough-but-compliant nuclear membrane rather than:
  - increasing nucleus mass,
  - removing the nucleus,
  - perfect symmetrization,
  - or simple linear interpolation.

Step 30-Z Through 30-AE - Retained-Control Mechanism Resolution
```

Context:

- 30-Y showed that a solid nuclear membrane is partly right:
  - baseline improved,
  - pressure stayed bounded,
  - relief became brittle.
- The inferred missing property was not more mass or smaller nucleus alone.
- The retained control needed:
  - nucleus identity,
  - hard inner nuclear membrane,
  - restored/compliant perinuclear buffer,
  - pressure-damping cytoplasm,
  - no late anisotropic pressure lobe.

Mechanism batch 1:

- 30-Z: graded tough nuclear membrane.
  - relief and baseline: zero,
  - `+5%`: one-step deterministic startup blip remained,
  - status: strong mechanism success, not final adoption.
- 30-AA: smaller nucleus with same support role.
  - baseline reopened to max split `0.013333`,
  - status: rejected.
- 30-AB: hard inner membrane with restored perinuclear buffer.
  - relief and baseline: zero,
  - `+5%`: one-step deterministic startup blip remained,
  - status: strong mechanism success.

Residual mechanism:

- The remaining `+5%` blip in 30-Z and 30-AB:
  - occurred at step `1`,
  - occurred at the same location across seeds,
  - was therefore deterministic geometry/pressure-lobe behavior, not stochastic retained-control instability.

Mechanism batch 2:

- 30-AC: circularized cytoplasmic pressure shell and outer cytoplasmic gradient.
  - all nine control corners: event/action/split `0.0 / 0.0 / 0.0`,
  - status: accepted and adopted.
- 30-AD: dephased/rotated cytoplasmic and pressure-sheath anisotropy.
  - all nine control corners: event/action/split `0.0 / 0.0 / 0.0`,
  - status: accepted as mechanism confirmation, not adopted because it changes more of the pressure architecture.
- 30-AE: damped cytoplasmic shell support.
  - `+5%` max split `0.040000`,
  - status: rejected.

Adoption:

- Adopted retained control:
  - `configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json`.
- Mechanism summary:
  - `experiments/configs/p26g_step30z_to_30ae_retained_control_mechanism_summary_v1.json`.

Design rule learned:

- A stable one-nucleus PDE cell is not just a Gaussian blob and not just a hard center.
- It is a coupled property bundle:
  - nucleus identity anchor,
  - hard inner nuclear membrane,
  - restored perinuclear buffer,
  - pressure-damping cytoplasm,
  - circularized or carefully dephased outer pressure shell.
- This is the likely primitive for later cell-4-like designs:
  - each component should be a nucleus-plus-buffer unit,
  - multiple components should live inside a shared pressure shell that does not itself create two-daughter affordances.

Step 30-Full-30AC - Full A10 P20 Robustness Validation
```

Artifacts:

- adopted field root:
  - `outputs/p26/p26g-family-a10-basin-ecology-retained-control30ac-fields-512`,
- full panel:
  - `outputs/p26/p26g-step30-full-a10-control30ac-p20-robustness-v1/campaign_manifest.json`,
- full summary:
  - `experiments/configs/p26g_step30_full_control30ac_robustness_summary_v1.json`.

Result:

- Full all-lane Step-30 panel passed.
- Control remained zero in all nine cases:
  - event/action/split `0.0 / 0.0 / 0.0`.
- Holdout remained zero in all nine cases:
  - event/action/split `0.0 / 0.0 / 0.0`.
- Positive remained nonzero in all nine cases:
  - positive max event/action/split `0.101667 / 0.038333 / 0.038333`.
- Minimum positive-over-holdout margin:
  - event `0.013333`,
  - action `0.003333`,
  - split `0.003333`,
  - case: `-2.5%`, seed `2702`.

Status:

- Retained-control leakage blocker is resolved.
- A10 positive-vs-holdout discrimination is preserved.
- Step 31 is now allowed.
- Classification:
  - `candidate_continuation_support_review_ready`.

Boundary:

- This is not a semantic split/collapse/spark/commitment proof.
- It is the first clean P26G full perturb/return robustness pass for A10 with:
  - zero retained control,
  - zero retained holdout,
  - positive detector-legible candidate signal.

## Execution Notes

CUDA runs should be launched outside the sandbox.
Use all four GPUs when available:

```text
--max-workers 4 --cuda-devices 0 1 2 3
```

The existing runner is:

```text
experiments/scripts/p26f_run_step24_p20_perturb_return_panel.py
```

Baseline validation is already complete.
For reproducing it, use:

```text
--perturbations 0.0
```

Step-30B robustness is already complete.
For reproducing it, use:

```text
--perturbations -0.025 0.05
```

Do not modify:

- `simulation-v22-cuda.py`,
- Appendix-C thresholds,
- detector semantics,
- Paper-25 gates,
- P26 schemas,
- descriptor authority boundaries.

## Current Decision Tree

The first three branches have now been resolved:

```text
A10 retained baseline passed.
A10 Step-30B did not fail by positive suppression.
A10 Step-30-Full-30AC resolved retained-control leakage.
```

Therefore the active branch is no longer control-envelope repair.
It is now the downstream audit branch:

```text
Run Step 31 bridge/audit refresh.
Request Paper-25 review only for candidate_continuation_support_review_ready.
```

Step 31 has been produced:

```text
experiments/configs/p26g_p20_perturb_return_attachment_a10_control30ac_v1.json
experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_26g_v1.json
experiments/configs/p26_representation_failure_audit_after_26g_v1.json
experiments/configs/p26_claim_readiness_audit_after_26g_v1.json
experiments/configs/p26_e2e_pipeline_canonical_positive_after_26g_v1.json
```

Step 31 validator result:

```text
all four after-26G artifacts validate with 0 errors
```

## Current Bottom Line

A10 with the 30-AC retained control is the best Family-A candidate so far.
It is the first A-series candidate to clear the full all-lane Step-30 perturb/return panel:

- retained control stayed zero,
- retained holdout stayed zero,
- positive stayed detector-legible,
- positive beat holdout in every matched perturbation/seed case.

The current formal outcome is:

```text
pass_non_promoting
candidate_continuation_support_review_ready
candidate_event_evidence_non_promoting
```

The P20 retained-control leakage blocker is resolved for Family A.
The remaining blocker is interpretive, not geometric: P25 still does not authorize stronger event language from fixed-detector, descriptor-localized PDE evidence alone.

## Multi-Component Cell Design Note

The late Step-30 search also produced a reusable design hypothesis for future cell-with-nucleus and cell-4-like controls:

```text
experiments/configs/p26g_multi_component_cell_design_hypothesis_after_30ac_v1.json
```

Core inference:

- legacy `cell-4` is a useful component sketch, but its organelles are bare basins plus thin membranes connected by low-coherence valleys,
- legacy `cell-4` is not a three-nucleus object; it has one central nucleus plus three organelle/mitochondrion basins, a routing junction, and channels,
- 30AC shows that the central retained identity anchor needs a full unit: identity core, hard inner membrane, restored pressure buffer, and circularized or dephased shared pressure shell,
- the organelle basins should be redesigned as pressure-handling components, not as additional independent nuclei,
- future cell-4-like designs should first test no-route buffered components before adding corridors,
- valleys should be treated as late additions because they can import graph-like routing semantics and create leakage.

This note is not a runtime claim.
It is a design record for the next multi-component retained-control loop.

## Step 33-A Multi-Component Control Search

The first cell-4-like retained-control search has been recorded here:

```text
experiments/configs/p26g_step33a_cell4_like_control_search_summary_v1.json
experiments/papers/26G-Step33A-Cell4LikeControlSearchHistory.md
```

No passing cell-4-like control was found in A1-A16. The best near-miss is:

```text
configs/landscapes/p26g-step33a9-cell4-internal-component-absorbers-control-v1.json
```

A9 keeps all `-2.5%` and nominal control runs clean, but still leaks under `+5%` pressure. The important result is structural: component-internal absorbers are better than bare organelle basins, subcritical whole-component pockets, outer compliance moats, global shell softening, or local shock patches.

Observed failure mode:

- A9 does not globally break up.
- Its remaining leakage is sparse and hotspot-like under `+5%`.
- Local hotspot diffusers reduce individual leaks but relocate pressure or create nominal artifacts.

Current design inference:

- A9 showed that local absorber patches were not enough for the old component interpretation.
- Step 33-B then corrected the branch after confirming that legacy `cell-4` has one central nucleus plus three organelle basins, not three nuclei.
- The tri-nucleus B1-B5 ablations showed that splitting or multiplying the 30AC nucleus creates detector-legible multiplicity, while soft satellite nuclei become too permissive under `+5%` pressure.
- B6 is now the passing corrected cell-4-like retained-control baseline.

```text
configs/landscapes/p26g-step33b6-central-nucleus-three-organelle-baffles-control-v1.json
outputs/p26/p26g-step33b6-central-nucleus-three-organelle-baffles-control-screen-v1/campaign_manifest.json
experiments/configs/p26g_step33b_corrected_cell4_organelle_baffle_summary_v1.json
```

B6 preserves the 30AC central nucleus and pressure shell, then adds three low-contrast organelle pressure baffles without routing junctions or valleys. All nine retained-control corners passed strict `0/0/0` event/action/split at 600 steps.

Next useful branch:

- use B8 as the retained-control baseline for cell-3-like loop-channel structure,
- B7 showed that ordinary shallow channels are still too route-like,
- B8 showed that subthreshold channel imprints preserve the three Cell-3 path relations while staying strict-zero under the sampled screen,
- next test late additions one at a time,
- first add a pressure-neutral routing-junction analogue without strengthening the B8 channels,
- then test a single weak corridor beyond the B8 imprint regime,
- only then consider full cell-4 channel structure,
- do not promote routing, transfer, spark, or collapse language from B6 alone.

Step 33-C record:

```text
configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json
outputs/p26/p26g-step33b8-subthreshold-cell3-loop-channels-control-screen-v1/campaign_manifest.json
experiments/configs/p26g_step33c_cell3_loop_channel_upgrade_summary_v1.json
```

Step 33-D then completed the stable cell-4-like retained-control upgrade:

```text
configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json
outputs/p26/p26g-step33b10-subthreshold-cell4-hub-branches-control-screen-v1/campaign_manifest.json
experiments/configs/p26g_step33d_cell4_routing_hub_upgrade_summary_v1.json
```

B9 first showed that a pressure-neutral routing hub alone passed the 120-step probe. B10 then added the four hub-branch imprints and passed the full 600-step nine-corner retained-control screen with strict `0/0/0` event/action/split.

Current retained-control baseline:

- B6: stable cell-2-like organelle-baffle control,
- B8: stable cell-3-like loop-channel imprint control,
- B10: stable cell-4-like routing-hub-and-branch imprint control.

Step 33-E promotion audit:

```text
experiments/scripts/p26g_analyze_stable_cell_transport_structure.py
experiments/configs/p26g_step33e_stable_cell_transport_structure_audit_summary_v1.json
outputs/p26/p26g-step33e-stable-cell-transport-structure-audit-v1/cell3_b8_transport_structure_audit.json
outputs/p26/p26g-step33e-stable-cell-transport-structure-audit-v1/cell4_b10_transport_structure_audit.json
```

Step 33-E checked the saved 600-step fields before promotion:

- B8: `stable_structure_preserved_under_relaxation`, `mean_transport_aligned_non_directed`.
- B10: `stable_structure_preserved_under_relaxation`, `partial_transport_aligned_mixed_paths`.
- Both retain zero Appendix-C event/action/split leakage.
- B8's channels are flux-aligned on average, but not directionally loop-transporting.
- B10's inherited Cell-3 channels remain aligned, while hub branches are mixed and not robustly active-routing-like.

Step 33-F directed-transport iteration:

```text
experiments/scripts/p26g_generate_b8_directed_transport_variants.py
experiments/configs/p26g_step33f_b8_directed_transport_iteration_summary_v1.json
```

Step 33-F kept B8 and tested B11-B18 as geometry-only directed-transport variants. The best result was:

```text
configs/landscapes/p26g-step33b17-serial-east-south-bias-cell3-control-v1.json
outputs/p26/p26g-step33b17-serial-east-south-bias-cell3-transport-probe-v1/campaign_manifest.json
outputs/p26/p26g-step33f-b8-directed-transport-iteration-v1/b17_transport_structure_audit.json
```

B17 result:

- `stable_structure_preserved_under_relaxation`.
- `robust_transport_aligned_non_directed`.
- zero Appendix-C leakage in the nominal seed-2701 600-step probe.
- intended positive signed tail flux on all three authored paths.
- directional consistency remains low (`max 0.097223`), so it is not transport-active yet.

Current directed-transport lesson:

- stronger/biased channels can improve corridor alignment,
- return closure is currently too detector-legible and leaks,
- source-local rectifier geometry is the likely next design direction,
- do not call B17 directed transport or loop transport yet.

Step 33-G B10-derived branch-alignment iteration:

```text
experiments/scripts/p26g_generate_b10_branch_alignment_variants.py
experiments/configs/p26g_step33g_b10_branch_alignment_iteration_summary_v1.json
```

Step 33-G kept B10 and tested B19-B22 as hub/branch alignment variants. The best result was:

```text
configs/landscapes/p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json
outputs/p26/p26g-step33b21-hub-pressure-rectifier-cell4-transport-probe-v1/campaign_manifest.json
outputs/p26/p26g-step33g-b10-branch-alignment-iteration-v1/b21_transport_structure_audit.json
```

B21 result:

- `stable_structure_preserved_under_relaxation`.
- `partial_transport_aligned_mixed_paths`.
- zero Appendix-C leakage in the nominal seed-2701 600-step probe.
- strongest localized branch-direction signal on the hub-to-south branch (`directional_consistency=0.427087`).
- branch signs are not yet role-consistent, so it is not routed transport.

Current B10 lesson:

- B21 is the useful B10 analogue to B17.
- Broad branch biasing leaks quickly.
- Mild asymmetric hub/rectifier geometry is the most promising direction.
- Next iteration should tune B21 so nucleus-to-hub and hub-to-south agree without leakage.

Interpretive boundary:

- these are stable retained-control geometries,
- the channels and branches are subthreshold PDE imprints, not active transport declarations,
- do not promote semantic routing, transfer, spark, collapse, or graph-equivalent behavior from B10 alone.
