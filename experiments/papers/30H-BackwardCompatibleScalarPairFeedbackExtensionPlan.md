# Paper 30H - v23 Backward-Compatible Scalar-Pair Feedback Extension Plan

Date: 2026-05-26

Status: P30 extension planning document, v23 fork initialized from v22, H1-H9
completed through Step 49ZZ. The split-local two-center map, signed
differential split-local two-center map, and split-primary orientation sources
are available as v23-only opt-in surfaces. Step 49ZO validated the comparative
mechanism-axis panel and classified all tested axes as bounded
single-bipolar difference without local two-center multiplication. H8 defines
and implements local C/polarity coupling as probe-only machinery in v23:
invocable for substrate expressivity experiments, but explicitly
non-admissible as native RC proof evidence. H9 follow-ups through Step 49ZV
show that the probe class is source-susceptibility, amplitude-conditioned, and
support-coupled; it survives trace amplitudes down to max_delta_C = 0.0030 at
radius 8 / sigma 2.4. Step 49ZV closes this as a probe-exposed property class
and marks further numeric pivots as calibration-only for the current ladder.
Step 49ZW defines the next branch as natural geometry/regime design without
explicit probe support. Step 49ZX runs the first no-probe CUDA pilot and shows
that natural prepare eligibility and no-feedback execute_split telemetry are
reachable, but produce zero matched C-field delta without a coupling layer. No
new v23 feature is added by 49ZW or 49ZX. Step 49ZY then uses the existing
non-probe split-feedback coupling layer on the same 49ZX selected rows and
observes matched post-activation C-field deltas in all rows, including
controls. Step 49ZZ classifies those C deltas as broad signed body/distributed
responses with source/control overlap and control-competitive amplitude. No
new v23 feature is added by 49ZY or 49ZZ. Non-promoting.

Companion to:

```text
experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md
experiments/papers/30A-CoherenceEcologyAndLandscapeSurvivability-ImplementationChecklist.md
experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md
```

## Purpose

Step 49ZD established a precise implementation boundary in unchanged v22:

```text
staged C restart:
  restores scalar C0 only
  recomputes the metric/operator/flux path
  does not restore source delta-J pair relation

existing split feedback:
  builds a bounded coefficient map
  multiplies Jx/Jy by that coefficient map
  is not targeted at the scalar C pair object
```

This explains the 49ZC observation:

```text
scalar pair proxy survives checkpoint storage
-> C restart rereads it as early polarity, not source delta-J pair relation
-> split feedback acts on flux coefficients, not the scalar pair object
-> source rows resolve as scars, not pair preservation/multiplication
```

30H defines the plan for a v23 fork that can test the next question:

```text
Can split feedback be made to act on a scalar-pair object while preserving all
existing v22 behavior as the v23 default?
```

The answer should be yes, but only if this is implemented as an opt-in new
feedback mode/layer in v23. Existing v22 scripts, policies, defaults, and
result interpretations remain valid because v22 is left unchanged.

## Versioning Decision

The scalar-pair feedback intervention belongs in v23, not v22.

```text
v22:
  frozen implementation boundary for P24-P30 and Step 49ZD
  current masked_flux_coefficients_v1 semantics
  unchanged scripts continue to target simulation-v22-cuda.py

v23:
  starts as a byte-identical copy of v22
  preserves old behavior by default
  adds scalar_pair_feedback_v1 only as an explicit opt-in mode
  becomes the only target for scalar-pair feedback implementation work
```

Initial fork:

```text
source:
  simulations/active/simulation-v22-cuda.py

fork:
  simulations/active/simulation-v23-cuda.py

initial sha256:
  eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1
```

Step 49ZD remains a statement about unchanged v22. Future scalar-pair feedback
experiments must explicitly name v23.

Implementation state:

```text
v22 remains unchanged:
  simulations/active/simulation-v22-cuda.py
  sha256 eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1

v23 H1-H2 compatibility scaffold sha256:
  simulations/active/simulation-v23-cuda.py
  sha256 493d72501ca9570ab04b911173dbb238543a016d3dd31d985e8156b60746a887

v23 current H3-H4 sha256:
  simulations/active/simulation-v23-cuda.py
  sha256 fa88a2b4e1b7b1d5776953c264fbc0dc59027fe9b684356700ffc4a5695ae603

new v23 policy surface:
  experiments/policies/v23/appendix_c_split/p23_appendix_c_split_feedback_scalar_pair_policy_v1.json

H1-H2 audit:
  outputs/p30/30h-h1-h2-v23-compatibility-audit-v1/p30_30h_h1_h2_v23_compatibility_audit_summary.json

H3-H4 audit:
  outputs/p30/30h-h3-h4-scalar-pair-feedback-implementation-audit-v1/p30_30h_h3_h4_scalar_pair_feedback_audit_summary.json

H5 old-mode compatibility audit:
  outputs/p30/30h-h5-v23-old-mode-compatibility-v1/p30_30h_h5_v23_old_mode_compatibility_summary.json

H6 / Step 49ZE scalar-pair feedback probe:
  outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1/p30_step49ze_scalar_pair_feedback_probe_summary.json

H7 / Step 49ZM v23 split-local two-center extension audit:
  outputs/p30/30h-h7-v23-two-center-extension-audit-v1/p30_30h_h7_v23_two_center_extension_audit_summary.json

Step 49ZN split-local two-center feedback validation:
  outputs/p30/step49zn-split-local-two-center-feedback-validation-v1/p30_step49zn_split_local_two_center_feedback_validation_summary.json
```

## Extension Boundary

This is not a promotion of Step 49 results.

Allowed:

```text
design a backward-compatible scalar-pair feedback intervention;
test whether a new opt-in coupling can preserve or transform scalar pair
structure after split;
classify any observed result as a P30 diagnostic operator intervention.
```

Blocked:

```text
retroactively reinterpreting 49Y-49ZD as recurrent polarity generation;
claiming identity, reproduction, basin objecthood, abundance, learning, or
collapse from the new layer;
changing the semantics of existing v22 split-feedback mode;
making old policies require new fields;
changing old script outputs by default.
```

## Backward-Compatibility Contract

The extension must obey this contract before it is allowed into
`simulation-v23-cuda.py`.

```text
BC1 v22 frozen:
  simulation-v22-cuda.py is not edited for scalar-pair feedback.

BC2 v23 default behavior unchanged:
  Existing CLI invocations and existing policy files, when pointed at v23, must
  execute the same old-mode code path as v22 unless scalar_pair_feedback_v1 is
  explicitly selected.

BC3 old feedback mode unchanged:
  masked_flux_coefficients_v1 remains the default and its implementation is
  not behaviorally changed.

BC4 old policies validate unchanged:
  Missing new scalar-pair policy fields must be interpreted as disabled/no-op.

BC5 no disabled-mode tensor side effects:
  If the new mode is not selected, the extension must not touch live tensors,
  call random functions, alter hooks, or change digest construction.

BC6 no old telemetry semantic changes:
  Existing hook keys and summary fields retain their meaning. New telemetry is
  emitted only for the new opt-in mode, or emitted as explicitly disabled
  fields only if old downstream scripts ignore them and a compatibility test
  proves no output change.

BC7 old scripts remain authoritative:
  Existing P24-P30 runners keep their current behavior by continuing to target
  simulation-v22-cuda.py unless explicitly migrated.

BC8 new behavior is policy-gated:
  The scalar-pair coupling requires an explicit policy id/path and explicit
  mode selection. It cannot activate from a default.

BC9 old evidence remains true:
  Step 49ZD continues to describe unchanged v22. v23 scalar-pair feedback is a
  later intervention, not a reinterpretation of previous runs.
```

## Proposed New Mode

Current mode:

```text
masked_flux_coefficients_v1
```

Proposed new opt-in mode name:

```text
scalar_pair_feedback_v1
```

Alternative acceptable names:

```text
scalar_pair_coupled_flux_v1
scalar_pair_preserving_feedback_v1
```

The important distinction is not the name. The important distinction is that
this is a new mode, not a modification of `masked_flux_coefficients_v1`.

## Implementation Surfaces

Primary file:

```text
simulations/active/simulation-v23-cuda.py
```

Existing code surfaces observed by 49ZD:

```text
compiled C restart:
  load_compiled_init_field(...)
  --init-field-key C0
  --init-flux-hints off
  metric reinitialized after C load

split feedback:
  _build_split_feedback_maps(...)
  _schedule_split_feedback_latch(...)
  _split_feedback_core_state_for_step(...)
  compute_flux(... split_feedback_core_state=...)
  Jx = Jx * coeff_map_t
  Jy = Jy * coeff_map_t
```

New policy surface:

```text
experiments/policies/v23/appendix_c_split/
```

New runner surface:

```text
experiments/scripts/p30_run_step49ze_*.py
```

New outputs:

```text
outputs/p30/step49ze-*/
```

The exact next step name is intentionally deferred until implementation is
approved. `49ZE` is the natural next Step 49 label if this branch continues.

## Proposed Policy Contract

The new policy should extend the split-feedback policy schema with optional
fields. Old policies must not need these fields.

Candidate policy block:

```json
{
  "feedback_mode_contract": {
    "mode": "scalar_pair_feedback_v1"
  },
  "feedback_coefficient_map_contract": {
    "mode": "scalar_pair_feedback_v1",
    "coupling_beta": 0.15
  },
  "scalar_pair_feedback_contract": {
    "enabled": true,
    "source_surface": "live_C",
    "anchor_surface": "live_C",
    "pair_detector": "high_C_component_pair_v1",
    "min_component_pixels": 12,
    "min_pair_separation_px": 4.0,
    "max_pair_separation_px": 180.0,
    "target_action": "pair_local_flux_coefficient_map",
    "fail_closed_if_pair_not_detected": true
  }
}
```

Implementation note:

```text
The runtime reads coupling_beta from feedback_coefficient_map_contract, matching
the existing v22 parser path. H3-H4 therefore makes the v23 policy
self-contained by placing coupling_beta there rather than inside
scalar_pair_feedback_contract.

H4 also requires source_surface == anchor_surface. This deliberately narrows the
first implementation so detector and map anchor refer to the same scalar
surface. checkpoint_C0 can still be used later by setting both fields to
checkpoint_C0 in a future policy variant.
```

Initial implementation should keep the action conservative:

```text
detect scalar pair structure in C;
construct a coefficient map anchored to the two scalar components;
apply bounded positive flux modulation around that pair object;
emit diagnostics showing whether the pair object was detected and where the
map was applied.
```

It should not directly copy, duplicate, or rewrite `C`. The first safe version
should remain a flux-coupling intervention so it is comparable with the
existing split-feedback family.

## Proposed Code Shape

The old path must remain structurally intact:

```python
if APPENDIX_C_SPLIT_FEEDBACK_MODE == "masked_flux_coefficients_v1":
    maps = _build_split_feedback_maps(...)
elif APPENDIX_C_SPLIT_FEEDBACK_MODE == "scalar_pair_feedback_v1":
    maps = _build_scalar_pair_feedback_maps(...)
else:
    fail_closed_or_noop(...)
```

The new mode should be isolated behind new helper functions:

```text
_build_scalar_pair_feedback_maps(...)
_detect_scalar_pair_components(...)
scalar-pair policy defaults
scalar-pair telemetry payload
```

H3-H4 implementation note:

```text
The two behavioral helpers were implemented as named functions.
Policy defaults remain constant-backed near the other Appendix-C feedback
defaults.
Telemetry payload emission is inline in _resolve_appendix_c_split_feedback so
it stays colocated with the split-feedback gate and fail-closed reasons.
```

Disabled mode must avoid extra work:

```text
No scalar pair detection.
No additional tensor allocation.
No changes to coefficient-map digest construction.
No extra RNG or digest salt consumption.
No old hook field changes.
```

## First Diagnostic Target

The first new executable target should not ask for recurrence yet.

Initial property:

```text
scalar_pair_targeted_split_feedback_consequence
```

Question:

```text
When scalar-pair-targeted feedback is explicitly enabled, does the source
branch still resolve as a single-bipolar scar, or does it express a new
post-split class?
```

Classification ladder:

```text
execute_split event
-> split-feedback field delta
-> scalar-pair feedback target detected
-> localized scalar-pair-coupled consequence
-> pair relation preserved / transformed / erased / scarred
-> recurrent polarity generation remains future
```

Allowed result classes:

```text
scalar_pair_feedback_no_target_detected
scalar_pair_feedback_target_detected_no_geometric_change
scalar_pair_feedback_targeted_scar_resolution
scalar_pair_feedback_pair_relation_preserved_candidate
scalar_pair_feedback_pair_relation_transformed_candidate
scalar_pair_feedback_pair_multiplication_candidate
scalar_pair_feedback_control_competitive_non_promoting
```

## Test Plan

### Compatibility Tests

Before any new P30 run:

```text
1. Run static/default compatibility test:
   existing old policy files load without requiring new fields.

2. Run no-op path test:
   with old mode/default mode, scalar-pair helpers are not invoked.

3. Run command compatibility test:
   existing 49Y-style command lines still construct and execute without edits.

4. Run telemetry compatibility test:
   old mode emits the same old hook semantics.

5. Run parser compatibility test:
   existing P30 classifiers can parse old-mode outputs.
```

### Behavioral Smoke Tests

After compatibility tests pass:

```text
1. Dry-run new policy:
   ensure scalar_pair_feedback_v1 policy gates parse correctly.

2. Minimal CUDA smoke:
   one source row, one control row, short steps, scalar-pair mode enabled.

3. Target detection audit:
   confirm target-detected and target-not-detected cases are explicit.

4. Matched old/new comparison:
   old masked_flux_coefficients_v1 versus new scalar_pair_feedback_v1 over the
   same selected rows.

5. Classifier-first result:
   classify what occurred before proposing a second sweep.
```

## Implementation Checklist

### Phase H1 - Freeze Current Boundary

- [x] Record 49ZD as the implementation boundary motivating the extension.
- [x] Confirm no open Step 49 result claims recurrent polarity generation.
- [x] Identify old-mode policy files used by 48F/49Y.
- [x] Define a minimal compatibility fixture from existing 49Y commands.
- [x] Decide whether old-mode telemetry must be byte-identical or
      schema-compatible. Prefer schema-compatible plus no changed hook meanings.

### Phase H2 - Policy And CLI Compatibility

- [x] Add optional scalar-pair policy fields with disabled defaults.
- [x] Keep `masked_flux_coefficients_v1` as default.
- [x] Ensure old feedback policy JSON validates unchanged.
- [x] Add explicit mode validation for `scalar_pair_feedback_v1`.
- [x] Add fail-closed reason for unknown scalar-pair policy fields if the new
      mode is selected.
- [x] Add no-op defaults when new fields are absent and old mode is active.

H1-H2 completion record:

```text
script:
  experiments/scripts/p30_run_30h_h1_h2_v23_compatibility_audit.py

output root:
  outputs/p30/30h-h1-h2-v23-compatibility-audit-v1/

summary:
  outputs/p30/30h-h1-h2-v23-compatibility-audit-v1/p30_30h_h1_h2_v23_compatibility_audit_summary.json

config mirror:
  experiments/configs/p30_30h_h1_h2_v23_compatibility_audit_summary_v1.json

status:
  h1_h2_complete

validation:
  py_compile simulation-v23-cuda.py and audit script passed
  v23 scalar_pair_feedback_v1 policy JSON parsed
  audit checks passed 15 / 15
```

Interpretation:

```text
H1 freezes v22 as the implementation boundary for Step 49ZD.
H2 adds the v23 scalar_pair_feedback_v1 policy surface.
masked_flux_coefficients_v1 remains the default.
old v22 feedback policy requires no scalar-pair fields.
scalar_pair_feedback_v1 is explicit opt-in only.
the CLI surface remains policy-driven through the existing feedback
  policy-id/path arguments; no old command must add scalar-pair flags.
scalar_pair_feedback_v1 cannot silently use the old hashed coefficient map;
  it has a separate scalar-pair branch.
```

### Phase H3 - Isolated Scalar-Pair Detection

- [x] Add `_detect_scalar_pair_components(...)` behind new mode only.
- [x] Detect pair candidates on scalar C, not raw J.
- [x] Emit pair target diagnostics only in new mode.
- [x] Fail closed if pair detection is required and no pair is found.
- [x] Keep detector thresholds policy-configurable.
- [x] Add source/control labels only in runner outputs, not inside v23 runtime
      semantics.

### Phase H4 - Scalar-Pair Coupled Feedback Map

- [x] Add `_build_scalar_pair_feedback_maps(...)`.
- [x] Construct bounded positive coefficient maps.
- [x] Anchor map to detected scalar pair components.
- [x] Preserve mass/invariant projection behavior inherited from v22.
- [x] Keep action as flux modulation first; do not directly rewrite C.
- [x] Emit coefficient-map digest for the new mode separately from old mode.

H3-H4 completion record:

```text
script:
  experiments/scripts/p30_run_30h_h3_h4_scalar_pair_feedback_audit.py

output root:
  outputs/p30/30h-h3-h4-scalar-pair-feedback-implementation-audit-v1/

summary:
  outputs/p30/30h-h3-h4-scalar-pair-feedback-implementation-audit-v1/p30_30h_h3_h4_scalar_pair_feedback_audit_summary.json

config mirror:
  experiments/configs/p30_30h_h3_h4_scalar_pair_feedback_implementation_audit_summary_v1.json

status:
  h3_h4_complete

validation:
  py_compile simulation-v23-cuda.py and audit scripts passed
  v23 scalar_pair_feedback_v1 policy JSON parsed
  H1-H2 compatibility audit remains passing
  H3-H4 implementation audit checks passed 20 / 20
```

Implementation interpretation:

```text
H3:
  scalar-pair detection is isolated behind scalar_pair_feedback_v1.
  it reads scalar C, not raw J.
  it extracts high-C connected components with policy-configurable thresholds.
  it fails closed before coupling if no eligible pair is detected.

H4:
  scalar-pair feedback now builds a local coefficient map from the detected
  pair centroids/radii.
  the map is bounded and positive.
  coupling_beta is explicit in feedback_coefficient_map_contract.
  source_surface and anchor_surface are required to match in this first H4
  implementation.
  the action still couples through Jx/Jy flux modulation only.
  no direct C rewrite is introduced.
  legacy masked_flux_coefficients_v1 remains present as a separate branch.

Claim ceiling:
  H3-H4 makes the new v23 mode implementation-ready for H5-H6.
  It does not claim pair preservation, polarity multiplication, recurrent
  polarity generation, identity persistence, or basin reproduction.
```

### Phase H5 - Compatibility Verification

- [x] Compile v23 and new tests.
- [x] Confirm v22 remains byte-unchanged after the v23 fork.
- [x] Run existing parser/classifier smoke tests.
- [x] Run old-mode 49Y-style dry run.
- [x] Confirm old-mode command requires no changes.
- [x] Confirm old-mode policy requires no new fields.
- [x] Confirm old-mode results remain semantically unchanged.

H5 completion record:

```text
script:
  experiments/scripts/p30_run_30h_h5_v23_old_mode_compatibility.py

output root:
  outputs/p30/30h-h5-v23-old-mode-compatibility-v1/

summary:
  outputs/p30/30h-h5-v23-old-mode-compatibility-v1/p30_30h_h5_v23_old_mode_compatibility_summary.json

manifest:
  outputs/p30/30h-h5-v23-old-mode-compatibility-v1/p30_30h_h5_v23_old_mode_compatibility_manifest.json

config mirror:
  experiments/configs/p30_30h_h5_v23_old_mode_compatibility_summary_v1.json

status:
  h5_complete

validation:
  py_compile simulation-v23-cuda.py and H5 script passed
  one old-mode 49Y-style v23 CUDA row completed
  H5 compatibility audit checks passed 15 / 15
```

H5 result:

```text
source row:
  49y_feedback_49v_g2_prepare_49v_src02_49R_y3180_northcap46_seed2731_cand280_ba5ca695_g2fromst_step1_lineage_aware_inherited_selector_like_candidate_a4854183

v23 command:
  same old 49Y masked-flux feedback policy surface
  simulator swapped to simulations/active/simulation-v23-cuda.py
  fresh H5 output directories

observed:
  returncode 0
  execute_split at step 1
  feedback active from step 2 through step 120
  feedback core coupling from step 2 through step 120
  appendix_c_split_feedback_mode = masked_flux_coefficients_v1
  feedback coupling beta = 0.15
  no scalar-pair telemetry keys emitted in old mode
  v22 sha remains eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1

interpretation:
  H5 verifies old-mode compatibility in v23.
  It does not test scalar_pair_feedback_v1 and does not classify geometry.
```

### Phase H6 - First New P30 Probe

- [x] Write `p30_run_step49ze_scalar_pair_feedback_probe.py`.
- [x] Use the same source/control rows as 49Y/49ZC first.
- [x] Run matched old-mode/new-mode rows.
- [x] Emit automatic post-result classification.
- [x] Classify endpoint semantics before proposing any sweep.
- [x] Keep claim boundary P30 diagnostic only.

H6 completion record:

```text
script:
  experiments/scripts/p30_run_step49ze_scalar_pair_feedback_probe.py

output root:
  outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1/

summary:
  outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1/p30_step49ze_scalar_pair_feedback_probe_summary.json

manifest:
  outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1/p30_step49ze_scalar_pair_feedback_probe_manifest.json

config mirror:
  experiments/configs/p30_step49ze_scalar_pair_feedback_probe_summary_v1.json

status:
  h6_complete_scalar_pair_probe_non_promoting

validation:
  py_compile simulation-v23-cuda.py and H6 script passed
  six v23 CUDA rows completed
  H6 checks passed 10 / 10
```

H6 panel:

```text
rows:
  one 49Y/49ZC source row with checkpoint scalar-pair proxy
  one premature-lineage control without checkpoint scalar-pair proxy

modes per row:
  no_feedback
  old_masked_flux_feedback
  scalar_pair_feedback

policy:
  p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49ze_v1
  scalar_pair_feedback_v1
  coupling_beta = 0.15
```

H6 result:

```text
runs:
  6 / 6 pass

old mode:
  source old masked-flux row core-coupled
  control old masked-flux row core-coupled
  no scalar-pair telemetry emitted in old mode

scalar-pair mode:
  source scalar-pair row detected target and core-coupled
    detected at step 1
    selected separation 144.924 px
    selected balance 0.494
    endpoint delta class:
      resolved_single_bipolar_transform_without_pair_multiplication
    max post-activation delta:
      0.002547

  control scalar-pair row also detected target and core-coupled
    detected at step 10
    selected separation 132.465 px
    selected balance 0.961
    endpoint delta class:
      polarity_bearing_scar
    max post-activation delta:
      0.009301

automatic classes:
  specificity_class:
    step49ze_scalar_pair_feedback_control_competitive_detection

  endpoint_class:
    scalar_pair_feedback_endpoint_scalar_pair_proxy_present_non_promoting

  baseline_execution_class:
    no_feedback_control_baseline_did_not_execute_split_boundary
```

Interpretation:

```text
H6 proves that the v23 scalar_pair_feedback_v1 branch is executable, emits
mode-specific scalar-pair telemetry, detects scalar C pair objects, builds a
bounded local coefficient map, and couples into the PDE substrate.

It does not prove source specificity. The scalar-pair detector also selected a
premature-lineage control that had no checkpoint scalar-pair proxy in 49ZC.

It also does not prove pair multiplication or recurrent polarity generation.
The source scalar-pair row resolved as a single bipolar transform without pair
multiplication, while the control scalar-pair row resolved as a polarity-bearing
scar.

The no-feedback control row did not execute its split in the matched H6 panel.
That is recorded as a baseline boundary, not hidden. The old/new feedback rows
for that control did execute and remain useful for the old-versus-scalar
comparison, but the no-feedback control baseline is not a clean executed-split
baseline.
```

Post-H6 fixed-v23 repeat search:

```text
Step 49ZF did not change v23. It repeated the Step 49Y search surface with the
fixed v23 scalar_pair_feedback_v1 branch:

  same four 49Y staged C-initialized selected rows
  matched v23 no-feedback rows
  matched v23 scalar_pair_feedback_v1 rows

Output:
  outputs/p30/step49zf-v23-lineage-aware-scalar-pair-search-v1/

Verdict:
  step49zf_v23_repeat_search_geometry_observed_no_pairlike_discrimination_non_promoting

Result:
  8 / 8 CUDA rows passed
  no-feedback execute rows: 4 / 4
  source scalar detections: 2 / 2
  control scalar detections: 2 / 2
  source pair-delta rows: 0 / 2
  control pair-delta rows: 0 / 2
  source and control scalar-feedback rows both resolved as
    resolved_single_bipolar_transform_without_pair_multiplication
```

49ZF reinforces the H6 detector boundary. The scalar-pair feedback branch is
executable and geometrically consequential, but full-field high-C detection is
control-competitive. Under the 49Y search surface, v23 scalar-pair feedback
acts as a broad polarity/scar-resolution operator, not as source-specific pair
preservation or pair multiplication.

Next boundary:

```text
Do not run a broad scalar-pair sweep yet.

The next object should classify or constrain why the current scalar-pair
detector is broad, using H6 and 49ZF. The first detector is too broad; the next
step should explain or change why scalar_pair_feedback_v1 selects the
premature-lineage control:
  full-field high-C component-pair detection selects background/control
  structure as well as the intended source object.

The next v23 step should either:
  constrain the detector with source/neck/packet-local support, or
  first classify detector surfaces over existing H6/49ZF fields and 49ZC rows
  before adding more CUDA.

The first validation criterion for a constrained detector is source/control
specificity: retain the source row while stopping selection of the
premature-lineage control. Pair multiplication is a later rung.
```

Post-49ZF detector support classification:

```text
Step 49ZG completed the classification-only detector/support audit over 49ZC,
49ZE/H6, and 49ZF artifacts.

Runner:
  experiments/scripts/p30_run_step49zg_scalar_pair_detector_support_classifier.py

Output:
  outputs/p30/step49zg-scalar-pair-detector-support-classifier-v1/

Verdict:
  step49zg_checkpoint_local_scalar_pair_proxy_source_specific_but_live_full_field_and_endpoint_scalar_pair_surfaces_control_competitive_constrain_detector_before_next_cuda_non_promoting

Classification:
  checkpoint-local scalar C pair proxy:
    source: 2 / 2
    control: 0 / 2
    class: source_specific_candidate

  endpoint scalar C pair proxy:
    source: 2 / 2
    control: 2 / 2
    class: control_competitive

  live full-field scalar_pair_feedback_v1 detector:
    source: 2 / 2
    control: 2 / 2
    class: control_competitive

  pair-multiplication-like delta:
    source: 0 / 2
    control: 0 / 2
    class: not_detected_on_either_role

Result:
  The v23 scalar-pair feedback implementation works, but its first detector
  surface is too broad. The next v23 CUDA validation, if run, should constrain
  detector support first. The first gate is source/control specificity, not
  pair multiplication.

Candidate next implementation/design surfaces:
  checkpoint-local scalar-pair support
  source-local or packet-local live_C support
  diagnostic crowding/sparse-component rejection

No v23 code was changed by 49ZG.
```

Checkpoint-C0 constrained detector validation:

```text
Step 49ZH tested the first constrained detector option available without any
v23 code change:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0

Runner:
  experiments/scripts/p30_run_step49zh_checkpoint_c0_constrained_detector_validation.py

Output:
  outputs/p30/step49zh-checkpoint-c0-constrained-detector-validation-v1/

Verdict:
  step49zh_checkpoint_c0_detector_still_control_competitive_non_promoting

Result:
  8 / 8 CUDA rows passed
  11 / 11 checks passed

Gate:
  source_detected_control_rejected_before_pair_multiplication
  passed: false

Source rows:
  detected: 2 / 2
  pair-delta rows: 0 / 2
  geometry: resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2

Premature controls:
  detected: 2 / 2
  fail-closed: 0 / 2
  pair-delta rows: 0 / 2
  geometry: resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2

Interpretation:
  checkpoint_C0 as a surface is insufficient. The runtime detector predicate
  is still full-field high-C component-pair detection. It finds eligible pairs
  in the crowded premature-control checkpoint_C0 surface.

Implementation boundary:
  v23 already supported this surface switch.
  49ZH did not change simulation-v23-cuda.py.
  The next change, if any, is not another surface switch; it is a constrained
  detector predicate or support ROI.
```

Detector predicate/support ROI classification:

```text
Step 49ZI classified detector predicates over the existing 49ZH checkpoint_C0
fields. It ran no CUDA and changed no runtime code.

Runner:
  experiments/scripts/p30_run_step49zi_detector_predicate_roi_classifier.py

Output:
  outputs/p30/step49zi-detector-predicate-roi-classifier-v1/

Verdict:
  step49zi_detector_predicate_classifier_finds_min_component_pixels_policy_candidate_current_full_field_detector_control_competitive_non_promoting

Current checkpoint_C0 detector:
  source: 2 / 2
  control: 2 / 2
  class: control_competitive

Selected existing-policy candidate:
  min_component_pixels = 512

Offline replay class:
  source: 2 / 2
  control: 0 / 2
  class: source_specific_candidate

Reason:
  source rows have large coherent high-C components
  controls have many smaller crowded high-C components

Implementation implication:
  No v23 code change is needed for the next validation. The candidate is
  expressible through the existing scalar_pair_feedback_contract:

    source_surface = checkpoint_C0
    anchor_surface = checkpoint_C0
    min_component_pixels = 512

The candidate is not promoted until a CUDA validation confirms the gate:
  source_detected_control_rejected_before_pair_multiplication
```

Policy-only min-component-pixels validation:

```text
Step 49ZJ validated the 49ZI candidate with v23 CUDA. It changed no v22 or
v23 code. The detector constraint was expressed entirely through the existing
scalar_pair_feedback_contract:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512

Runner:
  experiments/scripts/p30_run_step49zj_min_component_pixels_validation.py

Output:
  outputs/p30/step49zj-min-component-pixels-validation-v1/

Verdict:
  step49zj_min_component_pixels_detector_gate_passed_geometry_classified_non_promoting

Runs/checks:
  8 / 8 CUDA rows passed
  13 / 13 checks passed

Detector gate:
  source_detected_control_rejected_before_pair_multiplication
  passed = true

Source scalar-pair feedback:
  detected: 2 / 2
  field-delta rows: 2 / 2
  consequence:
    resolved_single_bipolar_transform_without_pair_multiplication: 2 / 2

Premature-control scalar-pair feedback:
  detected: 0 / 2
  fail-closed: 2 / 2
  field-delta rows: 0 / 2
```

Implementation implication:

```text
The v23 extension has enough policy surface to express the first
source-specific scalar-pair detector gate. No additional runtime code is
needed for that rung.

The remaining problem is not detector specificity for this selected panel. It
is the geometry consequence of a source-specific coupling map. 49ZJ produced a
real, source-specific field consequence, but it did not produce pair
multiplication.

The next step should classify the 49ZJ consequence before adding another
intervention.
```

Post-gate geometry consequence classification:

```text
Step 49ZK classified the 49ZJ source-specific consequence. It ran no CUDA and
changed no runtime code.

Runner:
  experiments/scripts/p30_run_step49zk_post_gate_geometry_consequence_classifier.py

Output:
  outputs/p30/step49zk-post-gate-geometry-consequence-classifier-v1/

Verdict:
  step49zk_source_specific_axis_reweighting_classified_without_pair_multiplication_non_promoting

Overall class:
  source_specific_heterogeneous_pair_axis_reweighting_without_multiplication

Source rows:
  pair-axis reweighting: 2 / 2
  pole-anchored axis reweighting: 1 / 2
  neck-proximal axis reweighting: 1 / 2
  local pair multiplication: 0 / 2

Controls:
  fail-closed with no induced field delta: 2 / 2

Scale boundary:
  median detected scalar-pair separation: 143.6627947907594 px
  median carrier-pair / split-daughter separation ratio: 71.83139739534377
```

Implementation implication:

```text
The current v23 scalar_pair_feedback_v1 mode can now express a source-specific
detector gate using existing policy knobs. The remaining gap is not detector
specificity on this selected panel.

The remaining gap is geometry: the feedback map reweights the carrier-scale
pair axis. It does not create two local pair centers.

The next v23 change, if any, should be justified as a new geometry-coupling
mode or coefficient-map option, not as a detector fix.
```

Neck-to-two-pole intervention design:

```text
Step 49ZL defined the next intended geometry object and implementation
boundary. It ran no CUDA and changed no runtime code.

Runner:
  experiments/scripts/p30_run_step49zl_neck_to_two_pole_intervention_design.py

Output:
  outputs/p30/step49zl-neck-to-two-pole-intervention-design-v1/

Verdict:
  step49zl_neck_to_two_pole_design_requires_new_v23_opt_in_map_non_promoting

Declared property:
  neck_to_two_pole_transform

Candidate mechanism:
  split_local_two_center_feedback_map

Preserve from 49ZJ:
  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  threshold_quantile = 0.985
  min_component_pixels = 512
  max_components_considered = 16
  detector gate = source_detected_control_rejected_before_pair_multiplication

Change from 49ZJ:
  current target_action:
    pair_local_flux_coefficient_map

  new target_action candidate:
    split_local_two_center_flux_coefficient_map
```

Implementation implication:

```text
Current v23 cannot validate the 49ZL mechanism by policy alone.

The reason is explicit:
  scalar_pair_feedback_v1 exists
  pair_local_flux_coefficient_map exists
  split_local_two_center target does not exist
  H4 currently requires target_action == pair_local_flux_coefficient_map

So the next runtime work, if accepted, should be an additive opt-in v23
extension:

  keep pair_local_flux_coefficient_map behavior unchanged
  add split_local_two_center_flux_coefficient_map as a new allowed target
  emit telemetry identifying the map class
  keep old v23 policies backward compatible
```

## 49ZM / H7 - Split-Local Two-Center Map Extension

Status: implemented in v23; static checks complete; CUDA validation pending.

This is not v24. `simulation-v23-cuda.py` is the current experimental fork for
30H scalar-pair feedback work. v22 remains frozen for existing P24-P30 and
Step 49ZD results.

Purpose:

```text
Add one new opt-in scalar_pair_feedback_v1 target action:

  split_local_two_center_flux_coefficient_map

without changing the existing default:

  pair_local_flux_coefficient_map
```

Backward-compatibility contract:

```text
Existing behavior must remain unchanged unless a policy explicitly selects:

  target_action = split_local_two_center_flux_coefficient_map

Legacy/default path:
  target_action absent
  or target_action = pair_local_flux_coefficient_map

must continue to use the current carrier-scale pair-local map:
  selected scalar-pair component centroids
  current union/neck weighting
  current coupling_beta semantics
  current fail-closed behavior
```

New opt-in path:

```text
target_action:
  split_local_two_center_flux_coefficient_map

declared property:
  neck_to_two_pole_transform

candidate mechanism:
  split_local_two_center_feedback_map

detector gate:
  keep 49ZJ detector predicate
  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512

map footprint:
  center on the split-local daughter/neck region
  use scalar-pair axis only as orientation
  create two local coefficient-map centers
  do not use the carrier-scale scalar-pair component centroids as the centers
```

Implementation shape:

```text
Add constants/defaults:
  target action enum for split_local_two_center_flux_coefficient_map
  two-center sigma default
  two-center half-separation default
  two-center axis source default

Extend policy parser:
  allow target_action = split_local_two_center_flux_coefficient_map
  allow new optional two-center map keys

Extend map builder:
  if target_action == pair_local_flux_coefficient_map:
    run existing map code unchanged

  if target_action == split_local_two_center_flux_coefficient_map:
    require split primary daughter targets
    compute split-local midpoint
    orient local two centers by the detected scalar-pair axis
    build a two-center coefficient map around the split-local centers

Extend telemetry:
  emit scalar_pair target_action
  emit scalar_pair map_class
  emit split-local two-center map parameters when active/scheduled
```

Validation after implementation:

```text
Static / compatibility:
  py_compile simulation-v23-cuda.py
  verify old target_action remains default
  verify pair_local_flux_coefficient_map remains accepted
  verify split_local_two_center_flux_coefficient_map is accepted only as opt-in

CUDA validation:
  rerun same 49ZJ selected source/control panel

Gates:
  controls fail closed
  source rows detect
  source rows express split-local two-center geometry rather than
  carrier-axis reweighting
```

Implementation record:

```text
runtime file:
  simulations/active/simulation-v23-cuda.py

audit runner:
  experiments/scripts/p30_run_30h_h7_v23_two_center_extension_audit.py

output root:
  outputs/p30/30h-h7-v23-two-center-extension-audit-v1/

summary:
  outputs/p30/30h-h7-v23-two-center-extension-audit-v1/p30_30h_h7_v23_two_center_extension_audit_summary.json

config mirror:
  experiments/configs/p30_30h_h7_v23_two_center_extension_audit_summary_v1.json

verdict:
  h7_v23_split_local_two_center_extension_static_checks_passed

checks:
  12 / 12 passed
```

Implemented behavior:

```text
Existing/default path:
  target_action absent
  or target_action = pair_local_flux_coefficient_map

  continues to use the existing carrier-scale scalar-pair map:
    selected component centroids
    existing union/neck weighting
    existing coupling_beta semantics
    existing scalar-pair fail-closed behavior

New opt-in path:
  target_action = split_local_two_center_flux_coefficient_map

  requires valid action primary daughter targets
  fails closed if those targets are missing or invalid
  uses the detected scalar-pair axis as orientation
  centers the intervention on the split-local daughter/neck midpoint
  places two local coefficient-map centers around that midpoint
  includes target_action, primary_targets, and two-center parameters in the
  coefficient-map digest for this new target only
  emits split-local map telemetry when this target is scheduled
```

Compatibility result:

```text
v22:
  unchanged by H7
  does not define split_local_two_center_flux_coefficient_map

v23:
  py_compile passed
  default scalar-pair target remains pair_local_flux_coefficient_map
  base v23 scalar-pair policy remains pair_local_flux_coefficient_map
  base v23 scalar-pair policy has no two-center override

Claim:
  implementation availability only. No CUDA geometry result and no promotion
  claim yet.
```

## 49ZN - Split-Local Two-Center Feedback Validation

Status: CUDA validation complete; non-promoting.

Step 49ZN used the H7 implementation without changing v23 again. It held the
49ZJ detector gate fixed and changed only the feedback target action:

```text
source_surface = checkpoint_C0
anchor_surface = checkpoint_C0
min_component_pixels = 512
target_action = split_local_two_center_flux_coefficient_map
two_center_sigma_px = 3.0
two_center_half_separation_px = 8.0
```

Runner:

```text
experiments/scripts/p30_run_step49zn_split_local_two_center_feedback_validation.py
```

Output:

```text
outputs/p30/step49zn-split-local-two-center-feedback-validation-v1/
```

Verdict:

```text
step49zn_split_local_two_center_map_bounded_bipolar_difference_non_promoting
```

Result:

```text
runs:
  8 / 8 passed

checks:
  14 / 14 passed

detector gate:
  source_detected_control_rejected_before_pair_multiplication = true
  source detections = 2 / 2
  control detections = 0 / 2
  control fail-closed rows = 2 / 2

map gate:
  source_two_center_map_scheduled_control_not_scheduled = true
  source split-local two-center map rows = 2 / 2
  control split-local two-center map rows = 0 / 2

geometry:
  observed_geometry_class =
    split_local_two_center_map_resolved_single_bipolar_difference_without_pair_multiplication

  source field-delta rows = 2 / 2
  source local-pair delta rows = 0 / 2
  source resolved-single-bipolar rows = 2 / 2
  max source post-activation field delta = 0.000436197267845273
```

Interpretation:

```text
49ZN proves that the new v23 opt-in target action is not merely accepted by the
parser. It reaches the source rows, schedules the split-local two-center map,
and creates a bounded PDE field consequence while controls fail closed.

However, the observed consequence is not local two-center geometry. Both source
rows resolve as single-bipolar difference without local-pair multiplication.

This should be recorded as a new observed class:

  source_specific_split_local_two_center_map_bounded_bipolar_difference_without_two_center_resolution

The current two-center map changes where the coefficient footprint is applied,
but a symmetric multiplicative coefficient-map footprint still does not by
itself create two resolved local poles. The likely missing object is a
mechanistic selector/coupling distinction, not another broad search:

  two local attenuation centers are not the same thing as two signed/polarity
  centers.
```

Next:

```text
49ZN already includes the classification step. The next step should use that
classification to define a mechanism-axis refinement, and any next runner
should again emit post-result classification as part of the run.

Candidate axes:

  multiplicative attenuation versus signed/differential forcing
  two-center spacing/sigma relative to local split scale
  whether the split-local C/J state already contains a resolvable two-pole seed
  whether map placement follows scalar-pair axis but misses local phase
```

## Decision Boundary Before Coding

Before editing `simulation-v23-cuda.py`, decide explicitly:

```text
Are we only testing sensitivity of current v22 feedback?
  Then do not modify v22. Run an old-mode feedback beta/timing audit.

Are we testing scalar-pair-targeted feedback?
  Then modify v23 only, and only as a new opt-in mode with the compatibility
  contract above.
```

This distinction matters. Step 49ZD says current v22 does not target the scalar
pair object. A beta sweep can test robustness of scar resolution, but it cannot
answer whether scalar-pair-targeted feedback would preserve or transform the
pair relation.

## Claim Ceiling

Even if the new opt-in layer produces pair preservation or pair multiplication,
the first allowed wording remains:

```text
bounded scalar-pair-targeted feedback consequence under a declared P30
intervention mode.
```

Still blocked:

```text
native recurrent polarity generation;
identity;
reproduction;
abundance;
basin objecthood;
learning;
collapse.
```

Those claims require later ladders with replication, controls, staged
recurrence, active/local nulls, and endpoint-specific gates.

## Step 49ZO - Comparative Mechanism-Axis Extension and Validation

49ZO followed the 49ZN observed class:

```text
source_specific_split_local_two_center_map_bounded_bipolar_difference_without_two_center_resolution
```

The point was to avoid prematurely choosing one suspected axis. 49ZO therefore
expanded v23 only where needed to compare the candidate axes directly.

Backward-compatible v23 additions:

```text
new opt-in target_action:
  split_local_differential_two_center_flux_coefficient_map

new opt-in two_center_axis_source values:
  split_primary_axis
  split_primary_axis_perpendicular

unchanged defaults:
  feedback mode defaults remain masked_flux_coefficients_v1
  scalar_pair_feedback_v1 default target_action remains pair_local_flux_coefficient_map
  existing split_local_two_center_flux_coefficient_map remains opt-in
  v22 remains unchanged
```

The signed differential action still acts through the split-feedback J
coefficient layer, but allows one local center to attenuate and the other to
amplify within bounded coefficients. This tests signed/differential coefficient
mode without introducing a direct C-write or semantic override.

Runner:

```text
experiments/scripts/p30_run_step49zo_mechanism_axis_refinement.py
```

Output:

```text
outputs/p30/step49zo-mechanism-axis-refinement-v1/
```

Verdict:

```text
step49zo_comparative_axis_panel_no_two_center_resolution_non_promoting
```

Panel:

```text
baseline_49zn:
  symmetric split-local two-center attenuation, scalar-pair axis

spacing_sigma:
  compact/sharp split-local centers
  wide/sharp split-local centers

coupling_mode:
  signed differential split-local two-center coefficient map

orientation_phase:
  split-primary-axis centers
  split-primary-axis-perpendicular centers

pre_existing_seed:
  source/control row-group comparison over the integrated classifications
```

Result:

```text
runs:
  20 / 20 passed

checks:
  18 / 18 passed

classified variants:
  6

local-pair delta variants:
  0 / 6

bounded single-bipolar variants:
  6 / 6
```

Interpretation:

```text
The bounded single-bipolar consequence is robust across the tested axes. It is
not explained away by the original half-separation/sigma, by scalar-pair-axis
orientation alone, or by symmetric attenuation alone. Within the current J
coefficient-feedback layer, even signed differential and split-primary
placement remain bounded single-bipolar rather than local two-center.

This keeps the implementation boundary precise:

  scalar-pair detector/scheduler specificity is achievable;
  bounded split-local feedback consequence is achievable;
  local pair multiplication is not achieved by these J coefficient-map axes.
```

Next implementation boundary:

```text
Do not treat another small spacing/orientation tweak as the default next move.
If the goal remains local polarity multiplication, the next design question is
whether to classify the single-bipolar scar family more deeply or add a new
opt-in coupling surface that acts on local C/polarity structure rather than
only scaling Jx/Jy.
```

## H8 - Probe-Only Boundary for Local C/Polarity Coupling

Status:

```text
h8_probe_only_local_c_polarity_coupling_contract_and_v23_runtime_defined
```

H8 began as a documentation and protocol checkpoint. It is now also the v23
implementation checkpoint for a local C/polarity coupling probe. The
implementation does not promote probe output into native RC evidence; it makes
the admissibility boundary executable by requiring explicit probe authority,
emitting probe-only telemetry, and applying the intervention only through a new
opt-in feedback mode.

49ZO shows that the tested split-feedback surfaces still operate through
bounded coefficient maps on the flux field:

```text
Jx, Jy -> coefficient_map * Jx, Jy
```

This is a useful and clean intervention layer, but its observed consequence is
stable bounded single-bipolar difference, not local two-center multiplication.
The possible next implementation object is therefore qualitatively different:
a local C/polarity coupling surface.

This must not be treated as a proof mechanism.

The role of local C/polarity coupling would be exploratory:

```text
Use an explicitly artificial, bounded, policy-gated intervention to ask what
kind of local polarity geometry the PDE substrate can support if the relevant
local state variable is coupled directly.
```

It is a probing instrument, not native evidence. If such a probe produces a
two-pole transform or polarity multiplication, the allowed conclusion is only:

```text
The substrate can express this geometry under a declared probe intervention.
```

The disallowed conclusion is:

```text
The unmodified RC PDE naturally reproduces, preserves identity, generates
abundance, forms basins, learns, collapses, or expresses agency.
```

### Theory Compatibility

This is compatible with the RC theory program only if it is framed as an
intervention probe.

The theory-facing use is:

```text
probe:
  discover which local C/polarity geometry is expressible

readback:
  classify what precondition made the geometry possible

naturalization:
  design a regime where the same precondition arises without the probe

withdrawal:
  reduce/remove the probe and test whether the geometry remains

native evidence:
  allowed only after no-probe regimes repeatedly express the same class
```

Therefore the probe is not a shortcut to proof. It is a way to learn what to
design for.

### Required Claim Boundary

Any future local C/polarity coupling extension must emit a claim boundary at
policy, telemetry, row, summary, and paper-record levels.

Required labels:

```text
intervention_authority:
  p30_probe_only_intervention

proof_admissibility:
  non_admissible_for_native_rc_claims

result_authority:
  substrate_expressivity_probe_only

native_rc_evidence:
  false

allowed_claim:
  bounded local C/polarity probe consequence under declared intervention

blocked_claims:
  native recurrent polarity generation
  identity
  reproduction
  abundance
  basin objecthood
  learning
  collapse
  agency
```

The output verdict must include a probe/non-proof signal. Acceptable verdict
fragments:

```text
probe_only
intervention_probe
non_admissible_for_native_claims
substrate_expressivity_probe
```

Disallowed verdict fragments unless there is a later no-probe naturalization
ladder:

```text
native
proof
identity_established
reproduction_established
abundance_established
basin_established
collapse_established
learning_established
```

### Required Policy Shape

If implemented, local C/polarity coupling must be a new opt-in policy surface,
not a silent extension of existing feedback modes.

Candidate policy contract:

```text
feedback_mode_contract:
  selected_mode: local_c_polarity_probe_v1
  allowed_modes:
    - local_c_polarity_probe_v1

probe_authority_contract:
  authority: p30_probe_only_intervention
  proof_admissibility: non_admissible_for_native_rc_claims
  native_rc_evidence: false
  result_authority: substrate_expressivity_probe_only
  intended_use: substrate_expressivity_probe
  naturalization_required_before_native_claim: true

local_c_polarity_probe_contract:
  enabled: true
  source_surface: checkpoint_C0 or live_C
  target_surface: local_C or local_polarity_proxy
  detector_mode: split_primary_local_polarity_v1
  intervention_mode: bounded_signed_local_C_delta_v1
  max_delta_C: declared finite bound
  support_radius_px: declared finite bound
  sigma_px: declared finite bound
  activation_step: split_commit_plus_declared_latency
  no_retroactive_modification: true
  fail_closed_if_detector_missing: true
```

The exact fields can change when implemented, but the authority fields above
are not optional.

### Implementation Checkpoints

H8 implementation is deliberately split into checkpoints so later audits can
tell which boundary failed without re-reading the whole runtime.

```text
H8A - policy and claim-boundary parsing

Add a new v23-only feedback mode:
  local_c_polarity_probe_v1

The mode is accepted only when the policy also declares:
  probe_authority_contract.authority = p30_probe_only_intervention
  proof_admissibility = non_admissible_for_native_rc_claims
  native_rc_evidence = false
  result_authority = substrate_expressivity_probe_only
  naturalization_required_before_native_claim = true

If these fields are missing or contradictory, the runtime must fail closed
before the run can be misread as native evidence.
```

```text
H8B - split-primary local-polarity detector

Use the execute-split primary daughter targets as the local coordinate frame.
The detector reads either live_C or checkpoint_C0 and computes a bounded
two-lobe local polarity summary:
  lobe_mean_a
  lobe_mean_b
  signed_lobe_delta
  polarity_sign
  center_separation_px
  support_pixel_count

Detector absence is fail-closed for the H8 mode.
```

```text
H8C - bounded local C delta map

Build a signed local C delta from two gaussian lobes on the split-primary
centers. The delta is normalized and clamped by max_delta_C. The support
radius, sigma, source surface, target surface, and polarity sign are included
in a support digest.
```

```text
H8D - core application boundary

The local C/polarity probe does not scale Jx/Jy. It applies a bounded local C
delta after the RK2 C update and before invariant projection, then projection
re-enforces the mass invariant. This makes the mechanism different from the
H7 J-coefficient surfaces and keeps the comparison explicit.
```

```text
H8E - telemetry and summary labels

Every run using the probe must emit:
  appendix_c_local_c_polarity_probe_enabled
  appendix_c_local_c_polarity_probe_authority
  appendix_c_local_c_polarity_probe_proof_admissibility
  appendix_c_local_c_polarity_probe_native_rc_evidence
  appendix_c_local_c_polarity_probe_result_authority
  appendix_c_local_c_polarity_probe_intervention_mode
  appendix_c_local_c_polarity_probe_support_digest
  appendix_c_local_c_polarity_probe_delta_bound
  appendix_c_local_c_polarity_probe_applied

Run summaries must include the same claim boundary:
  probe_only = true
  native_rc_evidence = false
  proof_admissibility = non_admissible_for_native_rc_claims
```

```text
H8F - backward-compatibility guard

Legacy and scalar-pair modes remain selected exactly as before unless a policy
explicitly selects local_c_polarity_probe_v1. v22 is not changed. H8 changes
are v23-only, disabled by default, and require policy-gated opt-in.
```

H8 runtime implementation record:

```text
runtime file:
  simulations/active/simulation-v23-cuda.py

implemented mode:
  local_c_polarity_probe_v1

implemented detector_mode:
  split_primary_local_polarity_v1

implemented intervention_mode:
  bounded_signed_local_C_delta_v1

application point:
  after RK2 C update
  before invariant projection

validation:
  py_compile simulations/active/simulation-v23-cuda.py passed
  git diff --check on v23 and 30H passed

claim:
  implementation availability only.
  No CUDA probe panel has been run for H8 yet.
  No native RC claim is made by this implementation.
```

### Required Telemetry

Any run using this probe must emit telemetry sufficient to prevent later
misuse:

```text
appendix_c_local_c_polarity_probe_enabled
appendix_c_local_c_polarity_probe_authority
appendix_c_local_c_polarity_probe_proof_admissibility
appendix_c_local_c_polarity_probe_native_rc_evidence
appendix_c_local_c_polarity_probe_intervention_mode
appendix_c_local_c_polarity_probe_source_surface
appendix_c_local_c_polarity_probe_target_surface
appendix_c_local_c_polarity_probe_detector_mode
appendix_c_local_c_polarity_probe_support_digest
appendix_c_local_c_polarity_probe_delta_bound
appendix_c_local_c_polarity_probe_applied
appendix_c_local_c_polarity_probe_fail_closed
appendix_c_local_c_polarity_probe_fail_closed_reason
```

The summary JSON must also include:

```text
claim_boundary:
  probe_only: true
  native_rc_evidence: false
  proof_admissibility: non_admissible_for_native_rc_claims
  naturalization_required_before_native_claim: true
```

### Required Output Naming

Output roots, policy ids, summary schemas, and row classes must carry the probe
boundary.

Required naming pattern:

```text
stepXX-local-c-polarity-probe-...
p30_stepXX_local_c_polarity_probe_...
policy_p30_stepXX_local_c_polarity_probe_only_...
stepXX_probe_only_local_c_polarity_intervention
stepXX_probe_output_not_native_rc_evidence
```

The term `probe` must appear in the output root or artifact stem.

### Required Experimental Controls

A local C/polarity probe result is uninterpretable without controls. The first
usable panel must include:

```text
no_feedback:
  same selected rows, no intervention

j_coefficient_feedback:
  current v23 J-only coefficient map comparator

local_c_polarity_probe:
  new probe intervention

premature_or_active_controls:
  rows that should fail closed or express a separate class

post_result_classification:
  integrated in the runner, not deferred
```

If the probe expresses a two-pole transform, the next step is not promotion.
The next step is mechanism readback:

```text
What local C/polarity precondition did the probe exploit?
Can that precondition be created by geometry/regime alone?
Does the effect remain when the probe is weakened or removed?
```

### Ladder Placement

The local C/polarity probe belongs below native proof ladders:

```text
read-only local polarity classification
-> probe-only bounded local C/polarity coupling
-> post-probe geometry classification
-> mechanism readback
-> naturalization design
-> withdrawal / no-probe validation
-> native RC claim consideration
```

Only the withdrawal/no-probe stages can contribute to native RC claims. Probe
stages can contribute only to:

```text
substrate expressivity maps
mechanism hypotheses
geometry design targets
naturalization candidates
```

This section is therefore a guardrail: the extension can be invoked, but every
artifact it produces must make clear that it is experimental probe evidence,
not proof evidence.

## H9 / Step 49ZP - First Local C/Polarity Probe Validation

Status: completed; non-promoting probe-only validation.

H9 is not a separate implementation-only audit. It was run as Step 49ZP so the
implementation validation stayed attached to the 49ZN/49ZO scientific lineage.

Runner:

```text
experiments/scripts/p30_run_step49zp_local_c_polarity_probe_validation.py
```

Output:

```text
outputs/p30/step49zp-local-c-polarity-probe-validation-v1/
```

Verdict:

```text
step49zp_probe_only_local_pair_candidate_observed_non_promoting
```

Validation result:

```text
runs:
  4 / 4 passed

checks:
  16 / 16 passed

probe runtime validation:
  passed

observed geometry class:
  probe_only_local_pair_like_transform_candidate_control_competitive
```

H9 confirms that the H8 runtime boundary is executable:

```text
feedback mode:
  local_c_polarity_probe_v1

authority:
  p30_probe_only_intervention

proof admissibility:
  non_admissible_for_native_rc_claims

native_rc_evidence:
  false

result authority:
  substrate_expressivity_probe_only

application:
  after execute_split
  bounded local C delta
  support digest emitted for applied probe rows
```

Observed geometry:

```text
source rows:
  probe applied = 2 / 2
  local-pair delta rows = 2 / 2
  single-bipolar rows = 0 / 2

premature-control rows:
  probe applied = 1 / 2
  local-pair delta rows = 0 / 2
  single-bipolar rows = 2 / 2
```

Interpretation:

```text
49ZP/H9 validates the probe machinery and gives a useful substrate-expressivity
target: direct local C/polarity coupling can expose local-pair-like post-split
geometry in the selected source rows.

The result remains non-promoting. It is explicitly probe-only and
control-competitive. It does not establish native recurrent polarity
generation, identity, reproduction, abundance, basin objecthood, learning,
collapse, or agency.
```

Next implementation/science boundary:

```text
Do not promote the probe result.

Next classify what the local C/polarity probe exploited, then test weakened or
withdrawn probe variants. Native evidence requires a later no-probe
naturalization ladder that reproduces the class without probe authority.
```

## H9 Follow-Up / Step 49ZQ - Probe Mechanism Readback

Status: completed; classification-only; non-promoting.

49ZQ is the required policy-ladder readback after a successful probe. It asks
what the H8/H9 local C/polarity probe exploited before any withdrawal or
naturalization attempt.

Output:

```text
outputs/p30/step49zq-probe-mechanism-readback-classifier-v1/
```

Verdict:

```text
step49zq_source_state_susceptibility_classifier_supports_withdrawal_ladder
```

Mechanism class:

```text
probe_exposes_checkpoint_pair_susceptibility_with_control_scar_response
```

Interpretation:

```text
49ZQ separates probe support from source susceptibility. The selected source
rows had checkpoint scalar-pair proxy and resolved the probe into local-pair
delta geometry. A premature-control row received probe support but resolved as
single-bipolar scar. Therefore support placement alone is insufficient.
```

## H9 Follow-Up / Step 49ZR - Probe Withdrawal Ladder

Status: completed; probe-only amplitude-withdrawal test; non-promoting.

49ZR follows from 49ZQ. It keeps detector/support fixed and weakens only the
bounded local C delta amplitude.

Output:

```text
outputs/p30/step49zr-probe-withdrawal-ladder-v1/
```

Verdict:

```text
step49zr_source_pair_class_amplitude_threshold_observed_non_promoting
```

Overall class:

```text
source_pair_class_has_probe_amplitude_threshold
```

Result:

```text
runs:
  16 / 16 passed

checks:
  12 / 12 passed

surviving variants:
  1 / 4

weakest surviving variant:
  delta_005_full_support

weakest surviving max_delta_C:
  0.005
```

Variant ladder:

```text
0.01:
  49ZP full probe source local-pair response observed

0.005:
  source local-pair response survives
  controls remain no-pair

0.0025:
  source local-pair response collapses
  controls remain no-pair

0.001:
  source local-pair response absent

0.0005:
  source local-pair response absent
```

Interpretation:

```text
49ZR shows that the H8 probe does not require full 0.01 amplitude, but it also
does not naturalize. The local-pair-like class survives to 0.005 and collapses
by 0.0025. This is an amplitude-threshold substrate-expressivity class.
```

Next boundary:

```text
Do not move directly to no-probe native claims. First bracket the threshold
between 0.005 and 0.0025. Then test support withdrawal at the weakest
surviving amplitude.
```

## H9 Follow-Up / Step 49ZS - Amplitude Threshold Ablation

Status: completed; probe-only threshold ablation; non-promoting.

49ZS brackets the 49ZR threshold before changing support. This is the policy
reason for the ablation: the weakest surviving amplitude is the least
authorized known intervention where the source local-pair-like class remains
alive. Support withdrawal should be tested there, not at a strong 0.01 probe
that may dominate the support question, and not at a collapsed 0.0025 probe
where the class is already gone.

Output:

```text
outputs/p30/step49zs-amplitude-threshold-ablation-v1/
```

Verdict:

```text
step49zs_source_pair_class_amplitude_threshold_observed_non_promoting
```

Overall class:

```text
source_pair_class_has_probe_amplitude_threshold
```

Result:

```text
runs:
  16 / 16 passed

checks:
  13 / 13 passed

full-survival variants:
  delta_0045_full_support
  delta_0040_full_support

partial-survival variants:
  delta_0035_full_support
  delta_0030_full_support

weakest full-survival max_delta_C:
  0.0040
```

Interpretation:

```text
49ZS sharpens the threshold. Full source-panel survival reaches 0.0040.
Below that, survival becomes source-fragile: one source row still expresses
local-pair-like geometry at 0.0035 and 0.0030, but the other does not.
```

Next boundary:

```text
Use 0.0040 as the support-withdrawal pivot. 0.0035 may be retained as a
fragile-source comparator. This remains probe-only and cannot support native
RC claims without later support withdrawal and no-probe naturalization.
```

## H9 Follow-Up / Step 49ZT - Support Withdrawal at Threshold

Status: completed; probe-only support-withdrawal test; non-promoting.

49ZT keeps the 49ZS weakest full-survival amplitude fixed:

```text
max_delta_C = 0.0040
```

and withdraws only the local support scale:

```text
support_radius_px
sigma_px
```

Output:

```text
outputs/p30/step49zt-support-withdrawal-at-threshold-v1/
```

Verdict:

```text
step49zt_source_pair_class_support_threshold_observed_non_promoting
```

Overall class:

```text
source_pair_class_has_support_threshold
```

Result:

```text
runs:
  16 / 16 passed

checks:
  14 / 14 passed

full-survival variants:
  1 / 4

weakest surviving support:
  support_radius_px = 8.0
  sigma_px = 2.4
```

Variant ladder:

```text
radius 8 / sigma 2.4:
  source local-pair rows = 2 / 2
  controls local-pair rows = 0 / 2

radius 6 / sigma 1.8:
  source local-pair rows = 0 / 2
  controls local-pair rows = 0 / 2

radius 4 / sigma 1.2:
  source local-pair rows = 0 / 2
  controls local-pair rows = 0 / 2

radius 3 / sigma 0.9:
  source local-pair rows = 0 / 2
  controls local-pair rows = 0 / 2
```

Interpretation:

```text
The H8 local C/polarity probe class is support-thresholded. It survives mild
support withdrawal, but it does not yet survive compact support. This still
belongs to the probe-only ladder and remains non-admissible for native RC
claims.
```

Next boundary:

```text
Either bracket support between radius 8 and radius 6, or use radius 8 /
sigma 2.4 as the next trace-probe pivot. No no-probe native claim follows from
49ZT.
```

## H9 Follow-Up / Step 49ZU - Trace Probe at Radius 8

Status: completed; probe-only trace-amplitude test; non-promoting.

49ZU keeps the weakest surviving 49ZT support footprint fixed:

```text
support_radius_px = 8.0
sigma_px = 2.4
```

and weakens only the local C/polarity probe amplitude below the 49ZS/49ZT
anchor:

```text
max_delta_C = 0.00375
max_delta_C = 0.00350
max_delta_C = 0.00325
max_delta_C = 0.00300
```

Output:

```text
outputs/p30/step49zu-trace-probe-at-radius8-v1/
```

Verdict:

```text
step49zu_source_pair_class_survives_trace_probe_non_promoting
```

Overall class:

```text
source_pair_class_survives_all_tested_trace_probe
```

Result:

```text
runs:
  16 / 16 passed

checks:
  16 / 16 passed

full-survival variants:
  4 / 4

weakest surviving trace amplitude:
  max_delta_C = 0.0030
  support_radius_px = 8.0
  sigma_px = 2.4
```

Variant ladder:

```text
max_delta_C = 0.00375:
  source local-pair rows = 2 / 2
  controls local-pair rows = 0 / 2

max_delta_C = 0.00350:
  source local-pair rows = 2 / 2
  controls local-pair rows = 0 / 2

max_delta_C = 0.00325:
  source local-pair rows = 2 / 2
  controls local-pair rows = 0 / 2

max_delta_C = 0.00300:
  source local-pair rows = 2 / 2
  controls local-pair rows = 0 / 2
```

Interpretation:

```text
49ZU shows that the 49ZS 0.0040 amplitude threshold is support-conditioned,
not global. At radius 8 / sigma 2.4, the source local-pair-like response
survives all tested trace amplitudes down to 0.0030 while the premature
controls remain no-pair.

This is useful for the probe ladder because it separates amplitude from support
only by observation, not by assumption. The current class is support-coupled
trace-probe survivability, not no-probe naturalization.
```

Next boundary:

```text
Superseded by Step 49ZV closure. Use max_delta_C = 0.0030 at radius 8 /
sigma 2.4 as evidence for support-coupled trace-probe survivability, not as a
requirement for another numeric pivot. No native recurrent polarity generation
claim follows from 49ZU.
```

## H9 Follow-Up / Step 49ZV - Probe Ladder Closure

Status: completed; classification-only evidence-sufficiency closure;
non-promoting.

49ZV does not add another v23 feature and does not run CUDA. It classifies the
49ZP-ZU probe ladder as sufficient for the current P30 probe-exposed property
class.

Output:

```text
outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1/
```

Verdict:

```text
step49zv_probe_ladder_sufficient_for_current_p30_property_non_promoting
```

Overall class:

```text
support_coupled_source_susceptibility_trace_probe_survivability
```

Evidence sufficiency:

```text
sufficient_for_probe_exposed_property_closure
```

Closure decision:

```text
close_49zp_to_49zu_numeric_probe_pivot_ladder
```

Interpretation:

```text
The H8/H9 local C/polarity probe ladder has enough evidence for a bounded
probe-exposed class: checkpoint-pair source susceptibility, control scar/no-pair
response, amplitude/support coupling, and trace-probe survival at radius 8 /
sigma 2.4 down to max_delta_C = 0.0030.

Further amplitude/support pivots are calibration-only for this ladder. They are
not required for the current P30 classification.
```

Next boundary:

```text
The next branch must be qualitative if it is pursued at all: detector-only
expression, one-shot probe validation, or natural geometry/regime design that
expresses the same susceptibility without explicit probe support. No native
recurrent polarity generation claim follows from 49ZV.
```

## H9 Follow-Up / Step 49ZW - Natural Geometry/Regime Design

Status: completed; design-only branch definition; non-promoting.

49ZW adds no v23 feature and runs no CUDA. It records the shift from probe
calibration to natural geometry/regime design.

Output:

```text
outputs/p30/step49zw-natural-geometry-regime-design-without-probe-support-v1/
```

Verdict:

```text
step49zw_natural_geometry_regime_design_branch_defined_non_promoting
```

Branch decision:

```text
start_natural_geometry_regime_design_branch
```

Disallowed as naturalization evidence:

```text
local_c_polarity_probe_v1
post_split_explicit_C_delta
probe_only_support_lobes
scalar_pair_feedback_target_action_as_proof_of_natural_geometry
any intervention whose telemetry authority is probe_only
```

Design interpretation:

```text
The 49ZV class becomes a design target, not an intervention to repeat. The next
branch asks whether authored pre-split geometry and ordinary PDE regime choices
can cultivate checkpoint-local source susceptibility without post-split probe
support.
```

First CUDA candidate:

```text
49ZX - No-Probe Natural Susceptibility Geometry Pilot
```

Boundary:

```text
49ZW is design-only. It makes no native recurrent polarity generation claim and
does not change v23.
```

## H9 Follow-Up / Step 49ZX - No-Probe Natural Susceptibility Pilot

Status: completed; no-probe CUDA pilot; non-promoting.

49ZX adds no v23 feature and does not invoke any v23 probe-only coupling. It
uses the naturalization boundary declared in 49ZW:

```text
no local_c_polarity_probe_v1
no post-split explicit C delta
no split feedback
no probe-only telemetry as naturalization evidence
```

Output:

```text
outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1/
```

Verdict:

```text
step49zx_no_probe_precondition_without_post_split_difference_non_promoting
```

Overall class:

```text
no_probe_precondition_present_event_telemetry_without_post_split_difference
```

Highest no-probe rung:

```text
N1
```

Result:

```text
checks: 11 / 11
prepare rows: 10 / 10
execute rows: 4 / 4
prepare selector precondition rows: 13
prepare endpoint scalar-pair rows: 10 / 10
execute reached rows: 4 / 4
field-delta comparison available rows: 4 / 4
no-probe post-split field-delta rows: 0 / 4
execute endpoint scalar-pair rows: 4 / 4
```

Interpretation:

```text
49ZX shows that no-probe authored geometry can reach split-eligible
preconditions and execute_split telemetry. It also shows that this is still
not a post-split PDE consequence. All four matched prepare/execute C-field
comparisons are exactly zero:

  max_abs_delta_C = 0.0
  l1_delta_C = 0.0
  rms_delta_C = 0.0

Therefore endpoint scalar-pair proxies after execute are not evidence of
split-generated geometry; they are endpoint geometry along the unchanged
trajectory.
```

Boundary:

```text
49ZX is a useful naturalization boundary result. It separates natural prepare
eligibility from execute_split telemetry and from post-split PDE consequence.
It makes no native recurrent polarity generation claim and does not change
v23.
```

## H9 Follow-Up / Step 49ZY - Non-Probe PDE-Coupled Consequence

Status: completed; non-probe split-feedback consequence test; non-promoting.

49ZY adds no v23 feature. It uses the existing Appendix-C split-feedback
flux-coupling layer on the same selected 49ZX rows and compares each feedback
run against the matched 49ZX no-feedback execute baseline.

Output:

```text
outputs/p30/step49zy-non-probe-pde-coupled-consequence-test-v1/
```

Verdict:

```text
step49zy_non_probe_coupled_field_difference_observed_non_promoting
```

Overall class:

```text
non_probe_pde_coupled_field_difference_geometry_unclassified
```

Highest relation to no-probe ladder:

```text
N2_coupled
```

Result:

```text
checks: 9 / 9
runs: 4 / 4
feedback core rows: 4 / 4
field-delta rows: 4 / 4
source field-delta rows: 2 / 2
control field-delta rows: 2 / 2
specificity class: control_competitive_coupled_difference
max post-activation C delta: 0.003755509853363037
```

Interpretation:

```text
49ZY confirms that the 49ZX boundary is a coupling boundary. Without feedback,
execute_split telemetry leaves the matched C field unchanged. With existing
non-probe split-feedback coupling, the matched C field changes in all selected
rows.

This is not local_c_polarity_probe_v1 and not a v23-only probe result. It is
also not natural no-feedback geometry, because split feedback is still an
explicit intervention layer.

The result is control-competitive in the tested panel: both mature selector
rows and pre-mature controls show C-field deltas.
```

Boundary:

```text
49ZY makes no native recurrent polarity generation, reproduction, identity,
abundance, basin objecthood, learning, collapse, or agency claim. It does not
change v23.
```

## H9 Follow-Up / Step 49ZZ - Coupled C-Delta Geometry Classifier

Status: completed; analysis-only; non-promoting.

49ZZ adds no v23 feature and runs no CUDA. It classifies the 49ZY
feedback-induced scalar C deltas using existing 49ZY field dumps and matched
49ZX no-feedback baselines.

Output:

```text
outputs/p30/step49zz-coupled-c-delta-geometry-classifier-v1/
```

Verdict:

```text
step49zz_coupled_c_delta_geometry_control_competitive_non_promoting
```

Overall class:

```text
control_competitive_coupled_C_delta_geometry
```

Result:

```text
checks: 7 / 7
shape specificity: source_control_overlapping_shape_family
amplitude specificity: control_amplitude_competitive_or_stronger
source max C delta: 0.0022062063217163086
control max C delta: 0.003755509853363037
```

Interpretation:

```text
49ZZ shows that the existing non-probe split-feedback consequence is not a
split-local polarity geometry. The C delta is broad body-scale/distributed,
signed-balanced, and multi-component. Controls overlap the source shape family
and are amplitude-competitive or stronger.
```

Boundary:

```text
49ZZ makes no native recurrent polarity generation, reproduction, identity,
abundance, basin objecthood, learning, collapse, or agency claim. It does not
change v23.
```
