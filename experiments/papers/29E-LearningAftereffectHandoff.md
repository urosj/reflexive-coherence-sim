# Paper 29E - Learning Aftereffect Handoff

Status:

```text
current_boundary_after_step32
```

Date:

```text
2026-05-18
```

Current boundary:

```text
pressure_scaffold_delayed_branch_active_null_positive_local_null_blocked
```

Next direction:

```text
Close Paper 29 as a methods-plus-boundary result and continue with Paper 30:
Coherence Ecology and Landscape Survivability.
```

## 1. Current Boundary

Paper 29 now has machinery and early pocket-specific evidence, but it should not
yet emit a broad candidate geometric learning claim.

Current safe claim:

```text
P29 has two-seed plus active-null-pocket control support that evolved high-C
pockets can differ from both authored target masks and active-null pockets under
matched C-initialized replay conditions.
```

Still blocked:

```text
candidate geometric learning
mechanism closure
G5 persistent aftereffect
G6 functional retuning
G7 learning-profile dynamics
cognitive or semantic learning
explicit memory module claim
agency / choice / spark / collapse / PyGRC-equivalent event semantics
```

The current result is best described as:

```text
evolved-pocket specificity, not paper-level learning closure.
```

## 2. What Is Supported So Far

Completed support:

```text
Step 17 seed 2701:
  evolved S3 high-C pocket beats authored target mask.

Step 18 seed 2702:
  evolved S3 high-C pocket again beats authored target mask.

Step 19 seed 2702:
  active-null pockets are responsive and can emit G3,
  but they fail G4 while the evolved east pocket emits G4.

Step 20 seed 2703:
  evolved S3 high-C pocket emits G3/G4,
  authored target fails G3/G4,
  active-null pockets emit G3 but fail G4.

Step 21:
  G5/G6 diagnostics replicate on the G4-positive evolved-pocket rows as
  support-depth / active-null-specific retuning.

Step 20B:
  moderate-membrane source pocket reproduces evolved-pocket specificity in
  seed 2703, but this is not yet cross-seed generality for that source path.
```

Important distinction:

```text
authored target:
  designed / source-defined / P28-qualified scaffold.

evolved pocket:
  field-derived high-C basin-like substructure inside or near the scaffold.

active-null pocket:
  comparable high-C/readback-active pocket from active-null regions.
```

Current evidence says the behaviorally responsive object is the evolved pocket,
not necessarily the full authored scaffold.

## 3. Required Next Support Before Stronger Language

Before using candidate geometric learning language, run at least one of these:

```text
Priority A:
  repeat the full evolved-pocket vs authored vs active-null-pocket control on
  seed 2703.

Priority B:
  repeat the full pocket-control sequence on a different source pocket/profile.
```

Seed-replication action:

```text
Run seed 2703 first, using the same strongest condition:
  cell_4_stable_withtransit
  E1 adaptive/homeostatic envelope
  east_organelle_pressure_baffle
  curvature_strength_weighted_load
  13E.1_fixed_absolute
  pulse_fraction 0.05
  S3 top-10 C pocket
```

Reason:

```text
This is the cleanest way to determine whether the evolved-pocket result is a
repeatable source/envelope phenomenon rather than a two-seed accident.
```

Status:

```text
completed on 2026-05-18.

Summary:
  outputs/p29/step20-evolved-pocket-support-v1/seed2703/p29_step20_seed2703_evolved_pocket_support_summary_v1.json
```

Secondary branch:

```text
Step 20B - Different Pocket-Source Support Probe
```

Purpose:

```text
Test whether evolved-pocket specificity is unique to the current
east_organelle_pressure_baffle / curvature_strength_weighted_load pocket, or
whether other pocket sources also produce G3/G4 against authored and active-null
pocket controls.
```

Candidate order:

```text
1. east_organelle_moderate_membrane
   Reason:
     already supportive as the companion target in Step 17/18/19.

2. axis_ramp_load S3 pocket on east_organelle_pressure_baffle
   Reason:
     tests whether direction-shaped engagement produces a different evolved
     pocket result.

3. mass_redistribution_dipole S3 pocket on east_organelle_pressure_baffle
   Reason:
     more invasive, but closer to flow-shaped reinforcement.

4. valley/corridor pocket
   Reason:
     scientifically interesting, but lower priority because current P28/P29
     support is weaker than the east-organelle stack.
```

Comparator structure remains unchanged:

```text
evolved pocket
vs authored target
vs active-null pockets
```

Do not interpret a new pocket source as candidate geometric learning unless:

```text
the evolved pocket emits G4,
the authored target does not explain the result,
and active-null pockets do not reproduce the G4 margin.
```

Recommended order:

```text
Step 20A:
  seed-2703 replication of the current strongest pocket.

Step 20B:
  different pocket-source probe, starting with east_organelle_moderate_membrane.
  Status: completed for seed 2703.

Step 20C:
  one shaped-source pocket at a time, starting with axis_ramp_load before dipole.
```

## 4. Seed-2703 Run Sequence

Use a new root:

```text
outputs/p29/step20-evolved-pocket-support-v1/seed2703
```

### 4.1 Generate the S3 Source State

Run the fixed-absolute chain:

```bash
./venv/bin/python experiments/scripts/p29_run_step13e_checkpoint_chain_probe.py \
  --out-root outputs/p29/step20-evolved-pocket-support-v1/seed2703/13e1_curvature_fixed \
  --alias cell_4_stable_withtransit \
  --target-region east_organelle_pressure_baffle \
  --pulse-profile curvature_strength_weighted_load \
  --pulse-fraction 0.05 \
  --schedule 13E.1_fixed_absolute \
  --seed 2703 \
  --transitions 3 \
  --headless-steps 600 \
  --field-interval 50 \
  --field-downsample 4 \
  --cuda-device 0 \
  --execute \
  --analyze
```

Expected output:

```text
13e1_curvature_fixed/p29_step13e_checkpoint_chain_manifest_v1.json
P_at_S2/native_c_checkpoints/...step600...npz
```

The `P_at_S2` checkpoint is the S3 source state for pocket extraction and
micro-panel replay.

### 4.2 Build the Evolved-Pocket Mask

Run Step 16 pocket extraction using the seed-2703 chain manifests.

Implementation correction:

```text
The current Step 16 script consumes the Step-13E chain manifest, not the
individual pair manifests.
```

Template:

```bash
./venv/bin/python experiments/scripts/p29_build_step16_basin_pocket_map_inspection.py \
  --manifests \
    outputs/p29/step20-evolved-pocket-support-v1/seed2703/13e1_curvature_fixed/p29_step13e_checkpoint_chain_manifest_v1.json \
  --out-dir outputs/p29/step20-evolved-pocket-support-v1/seed2703/step16-pocket-map \
  --summary-json outputs/p29/step20-evolved-pocket-support-v1/seed2703/step16-pocket-map/p29_step16_basin_pocket_map_inspection_summary_v1.json \
  --summary-md outputs/p29/step20-evolved-pocket-support-v1/seed2703/step16-pocket-map/p29_step16_basin_pocket_map_inspection_summary_v1.md \
  --mask-dir outputs/p29/step20-evolved-pocket-support-v1/seed2703/step16-pocket-map/masks \
  --top-pocket-fraction 0.10
```

Required masks:

```text
east_organelle_pressure_baffle S3 top-10 C pocket
west_organelle_pressure_baffle S3 top-10 C active-null pocket
south_organelle_pressure_baffle S3 top-10 C active-null pocket
```

If the current Step 16 script does not save active-null masks automatically,
generate them from the Step 16 summary before running active-null pocket rows,
using the same top-10 C extraction rule.

### 4.3 Run the Evolved-Pocket Row

Use:

```text
initial field:
  seed-2703 S3 checkpoint from P_at_S2

perturb mask:
  east_organelle_pressure_baffle S3 top-10 C pocket

fixed pulse mass:
  the fixed pulse mass recorded by the seed-2703 13E.1 chain
```

Template:

```bash
./venv/bin/python experiments/scripts/p29_run_step7_replay_harness.py \
  --out-root outputs/p29/step20-evolved-pocket-support-v1/seed2703/pocket_curvature_fixedS3_top10 \
  --alias cell_4_stable_withtransit \
  --initial-field-override <seed2703_S3_checkpoint_npz> \
  --initial-state-role S3 \
  --target-region east_organelle_pressure_baffle \
  --perturb-mask-npz <seed2703_east_pressure_S3_top10_pocket_npz> \
  --perturb-mask-key mask \
  --pulse-profile curvature_strength_weighted_load \
  --fixed-pulse-mass <seed2703_fixed_pulse_mass> \
  --seeds 2703 \
  --headless-steps 600 \
  --field-interval 50 \
  --field-downsample 4 \
  --cuda-devices 0 1 2 3 \
  --stage-parallel \
  --execute
```

Implementation correction:

```text
Do not combine --stage-parallel with --max-workers > 1. The current harness
rejects that combination.
```

Then run Step 8, Step 9, Step 10, and Step 11 analyzers for the manifest.

### 4.4 Run the Authored-Target Comparator

Same source state and fixed pulse mass, but without the perturb-mask override:

```bash
./venv/bin/python experiments/scripts/p29_run_step7_replay_harness.py \
  --out-root outputs/p29/step20-evolved-pocket-support-v1/seed2703/authored_mask_curvature_fixedS3 \
  --alias cell_4_stable_withtransit \
  --initial-field-override <seed2703_S3_checkpoint_npz> \
  --initial-state-role S3 \
  --target-region east_organelle_pressure_baffle \
  --pulse-profile curvature_strength_weighted_load \
  --fixed-pulse-mass <seed2703_fixed_pulse_mass> \
  --seeds 2703 \
  --headless-steps 600 \
  --field-interval 50 \
  --field-downsample 4 \
  --cuda-devices 0 1 2 3 \
  --max-workers 4 \
  --stage-parallel \
  --execute
```

Expected comparison:

```text
evolved pocket should beat authored target on G3/G4 target-active margin if the
pocket-specific hypothesis replicates.
```

### 4.5 Run Active-Null Pocket Controls

Run both active-null pocket rows from the same S3 source state and fixed pulse
mass:

```text
west_organelle_pressure_baffle S3 top-10 C pocket
south_organelle_pressure_baffle S3 top-10 C pocket
```

Use the same Step 7 template as the evolved-pocket row, changing only:

```text
out-root
perturb-mask-npz
```

Expected comparison:

```text
active-null pockets may emit G3,
but they should fail G4 if evolved-pocket specificity replicates.
```

## 5. Analyzer Order for Each Row

For every Step 7 manifest, run:

```text
Step 8: G0-G2 state/response/geometry-mediated diagnostics
Step 9: G3/G4 regional and active-null gates
Step 10: G5/G6 gate check
Step 11: bounded report summary
```

Do not interpret a row manually before Step 11 exists. Human summary must be
derived from the G-rung statuses.

Current known issue:

```text
Step 11 can report audit_failed because of optional/schema tooling while still
writing Step 8/9/10 summaries. Treat this as an audit-tooling issue only if the
underlying Step 8/9/10 evidence artifacts exist and are valid.
```

## 6. Promotion Rules After the Next Runs

If seed 2703 repeats the pattern:

```text
evolved pocket:
  G3 emitted
  G4 emitted

authored target:
  G3/G4 failed or materially weaker

active-null pockets:
  G3 possible
  G4 failed
```

then Paper 29 can freeze:

```text
evolved-pocket specificity is replicated across three seeds under the
curvature-strength fixed-absolute S3 condition.
```

Still do not claim:

```text
candidate geometric learning
G6 flux/operator mechanism closure
```

until the next section is satisfied.

## 7. G5/G6 Status

Step 21 has now run the G5/G6 synthesis over the G4-positive evolved-pocket
rows.

Result:

```text
Verdict:
  evolved_pocket_G5_G6_support_depth_retuning_replicated_non_promoting

Summary:
  outputs/p29/step21-evolved-pocket-g5-g6-synthesis-v1/p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.json
```

Supported:

```text
G5 diagnostic persistence proxy on evolved-pocket rows.
G6 support-depth / active-null-specific retuning on evolved-pocket rows.
```

Current best interpretation:

```text
Paper 29 establishes a replicated authored-scaffold-internal geometric
aftereffect/susceptibility: prior field engagement leaves localized subregions
inside the authored scaffold that persistently alter later response under
matched C-initialized replay. Evolved high-C pockets are one positive
localization, but Step 23 shows same-area authored controls can also emit G4, so
unique evolved-pocket superiority, cognitive learning, semantic memory, and
mechanism closure remain blocked.
```

Still not supported:

```text
G6 flux-response retuning.
G6 operator-retuning.
mechanism closure.
cognitive or semantic learning.
```

Next G5/G6 strengthening branch:

```text
Step 22 - delayed-window / decay / reversal probe
```

Scope:

```text
only rows that already passed G4:
  seed 2701 evolved pocket
  seed 2702 evolved pocket
  seed 2703 evolved pocket
```

Required additions:

```text
delayed-window readback or decay/reversal schedule,
same active-null pocket controls,
same C_initialized_replay_only authority,
explicit separation of support-depth retuning from flux/operator retuning.
```

Do not use G5/G6 language for authored masks unless authored masks emit G4
under the same active-null policy.

## 8. Current Stop State

No CUDA process is required to remain running for this handoff.

Last accepted result:

```text
Step 20:
  seed 2703 replicates evolved-pocket specificity against authored-target and
  active-null-pocket comparators.
```

Next branch to start with:

```text
Either:
  Step 20B replication on seeds 2701 and 2702,
or:
  Step 22 - delayed-window / decay / reversal probe.
```

Latest support root:

```text
outputs/p29/step20-evolved-pocket-support-v1/seed2703
```

## 9. Step 23 Size-Bias Update

Latest Step 23 result:

```text
same_area_authored_controls_emit_G4_blocks_unique_evolved_pocket_superiority
```

Summary:

```text
outputs/p29/step23-pocket-size-selection-bias-v1/seed2703/p29_step23_pocket_size_selection_bias_summary_v1.json
```

Consequence:

```text
Do not resume with language that the evolved high-C pocket is uniquely superior.
The safer object is authored-scaffold-internal localized susceptibility.
```

Next valid branch:

```text
Step 24 - fingerprint-compatible continuation probe.
```

## 10. Step 24 Fingerprint-Compatible Update

Latest Step 24 result:

```text
fingerprint_compatible_authored_scaffold_subregions_emit_G4_non_promoting
```

Summary:

```text
outputs/p29/step24-fingerprint-continuation-v1/seed2703/p29_step24_fingerprint_continuation_summary_v1.md
```

Key result:

```text
All four fingerprint-compatible replay rows emitted G4.

pressure_fingerprint_geometry_only:
  pressure target-active margin +0.669611

pressure_fingerprint_geometry_times_laterC:
  pressure target-active margin +0.745827

moderate_fingerprint_geometry_only:
  moderate target-active margin +0.155314

moderate_fingerprint_geometry_times_laterC:
  moderate target-active margin +0.637413
```

Important interpretation change:

```text
Geometry-only fingerprint masks had zero overlap with the high-C evolved pocket
but still emitted G4. This blocks same-object-persistence language and
strengthens the authored-scaffold-internal susceptibility interpretation.
```

Current best interpretation:

```text
Paper 29 currently supports an authored-scaffold-internal localized geometric
aftereffect/susceptibility. High-C evolved pockets are one positive
localization, but fingerprint-compatible subregions selected from the original
authored geometry can also expose the aftereffect. Unique evolved-pocket
superiority, same-object persistence, candidate cognitive learning, semantic
memory, and mechanism closure remain blocked.
```

Recommended next branch:

```text
Step 25 - cross-seed fingerprint-compatible susceptibility replication.

Primary:
  pressure_fingerprint_geometry_only
  pressure_fingerprint_geometry_times_laterC

Secondary:
  moderate_fingerprint_geometry_times_laterC

Caution:
  moderate_fingerprint_geometry_only, because the primary moderate target
  margin barely clears the strong 0.15 margin.
```

## 11. Step 25 Cross-Seed Fingerprint Update

Latest Step 25 result:

```text
fingerprint_compatible_pressure_branch_replicates_across_seeds_non_promoting
```

Summary:

```text
outputs/p29/step25-fingerprint-cross-seed-replication-v1/p29_step25_fingerprint_cross_seed_replication_summary_v1.md
```

Key result:

```text
The primary pressure-fingerprint branch replicated on seeds 2701 and 2702.
Combined with Step 24 seed2703, this gives three-seed support.
```

Margins:

```text
pressure target row:
  seed2701 geometry_only +0.706814
  seed2701 geometry_times_laterC +0.634557
  seed2702 geometry_only +0.673272
  seed2702 geometry_times_laterC +0.875440

moderate target row:
  seed2701 geometry_only +0.750351
  seed2701 geometry_times_laterC +0.463432
  seed2702 geometry_only +0.918670
  seed2702 geometry_times_laterC +0.528154
```

Current best interpretation:

```text
Paper 29 now has cross-seed support for pressure-branch
fingerprint-compatible authored-scaffold susceptibility. This is the strongest
current P29 branch. It still does not support same-object persistence,
cognitive learning, semantic memory, or mechanism closure.
```

Recommended next branch:

```text
Step 26 - choose one:

1. moderate-source fingerprint replication,
   to test source-branch generality;

2. delayed-window / decay / reversal testing on the pressure-fingerprint
   branch, to move beyond support-depth specificity toward stronger G5/G6
   temporal-aftereffect structure.
```

## 12. Step 26 Delayed-Window Update

Latest Step 26 result:

```text
delayed_pressure_fingerprint_susceptibility_mixed_or_failed
```

Summary:

```text
outputs/p29/step26-delayed-window-pressure-fingerprint-v1/p29_step26_delayed_window_probe_summary_v1.md
```

Key result:

```text
pressure target rows:
  G4 emitted 5 / 6 after delay600
  delayed margin min +0.046065
  delayed margin mean +0.077743
  delayed-minus-immediate mean -0.639843
```

Policy split:

```text
geometry_only:
  pressure target G4 emitted 3 / 3 after delay600

geometry_times_laterC:
  pressure target G4 emitted 2 / 3 after delay600
```

Current interpretation:

```text
Step 26 supports weak fixed-area delayed response after delay600, but it does
not establish that the same evolved structure persisted or decayed. It remains a
fixed-area delayed replay diagnostic until structure tracking passes.
```

Step 27 result:

```text
fixed_mask_delay_claim_blocked_tracking_required

rows: 6
fixed-mask delay interpretation allowed: 0
tracked best-match required: 6
trackable under best-match: 6
```

Step 27 summary:

```text
outputs/p29/step27-structure-tracking-gate-v1/p29_step27_structure_tracking_gate_summary_v1.md
```

Updated interpretation:

```text
The fixed masks lose too much mass/support after delay600 to support
same-object delay claims. Step 26 should therefore not be described as stable
memory, same-object persistence, or same-object decay.

The positive result is that all rows remain trackable under delayed best-match
masks, so the temporal branch should continue with tracking rather than fixed
areas.
```

Recommended next branch:

```text
Step 28 - tracked best-match delayed replay:
  build delayed best-match masks inside the authored scaffold;
  rerun or reanalyze the pressure branch using those tracked structures;
  preserve active-null controls;
  only then reconsider G5/G6 persistence or functional-retuning language.

Alternative:
  moderate-source fingerprint replication, if source-branch generality is more
  important than temporal structure.
```

## 13. Step 28 Tracked Delayed Replay Update

Latest Step 28 result:

```text
tracked_delayed_active_null_signal_with_shifted_null_conflict_non_promoting
```

Summary:

```text
outputs/p29/step28-tracked-best-match-delayed-replay-v1/p29_step28_tracked_delayed_replay_summary_v1.md
```

Key result:

```text
rows: 6
G4 emitted: 0
active-null margin pass: 3
tracked margin min +0.035815
tracked margin mean +0.065786
```

Selector split:

```text
geometry_times_C_best:
  active-null margin pass 3 / 3
  tracked margin min +0.085912
  tracked margin mean +0.091825

high_C_best:
  active-null margin pass 0 / 3
  tracked margin min +0.035815
  tracked margin mean +0.039747
```

Current interpretation:

```text
Step 28 confirms that the delayed pressure branch is not simply gone: tracked
geometry-times-C compatible pockets beat tracked active-null pockets in all
three seeds. However, every row fails the shifted/local-null G3 gate, so the
ladder does not emit full G3/G4 and cannot move to G5/G6.
```

Recommended next branch:

```text
Step 29 - shifted/local-null audit for tracked delayed pockets:
  inspect whether the shifted local null is sampling the same basin/channel,
  a nearby compatible pocket, or a downsampled-mask artifact;
  update the local-null policy if justified;
  otherwise keep the tracked delayed result non-promoting.
```

## 14. Step 29 Local-Null Audit Update

Latest Step 29 result:

```text
tracked_shifted_local_null_valid_target_margin_insufficient
```

Summary:

```text
outputs/p29/step29-local-null-audit-v1/p29_step29_local_null_audit_summary_v1.md
```

Key result:

```text
rows: 6
confounded shifted/local nulls: 0
valid but margin insufficient: 6
valid passing shifted/local nulls: 0
```

Current interpretation:

```text
The Step-28 local-null conflict is a valid blocker. The shifted nulls are not
obvious same-pocket, high-C-pocket, or higher-C-context artifacts. The tracked
geometry-times-C delayed branch remains active-null-positive, but it is not
locally specific enough to emit G3/G4.
```

Recommended next branch:

```text
Step 30 - temporal-branch decision:
  either close delay600 as active-null-positive but local-null-blocked,
  or search a different target/null family where tracked delayed pockets pass
  both active-null and shifted/local-null gates.

Do not move to G5/G6 from the current delay600 pressure branch.
```

## 15. Step 30 Structured Target Search Update

Latest Step 30 result:

```text
structured_aftereffect_candidates_found_requires_rerun
```

Summary:

```text
outputs/p29/step30-structured-aftereffect-target-search-v1/p29_step30_structured_aftereffect_target_search_summary_v1.md
```

Key result:

```text
candidate rows: 30
structured candidates: 15
active-positive but local-blocked: 15
local-positive but active-blocked: 0
```

Top discovery rows:

```text
response_top candidates:
  seed2703 target-minus-shifted +1.593155, target-minus-active +1.712032
  seed2701 target-minus-shifted +1.541826, target-minus-active +1.665213
  seed2702 target-minus-shifted +1.478708, target-minus-active +1.595437
```

Preferred rerun candidates:

```text
response_times_affinity candidates:
  seed2701 target-minus-shifted +1.182289, target-minus-active +1.331724
  seed2702 target-minus-shifted +0.980326, target-minus-active +1.096896
  seed2703 target-minus-shifted +0.911907, target-minus-active +1.042133
```

Current interpretation:

```text
Step 30 finds pockets with more local structure than the Step-28 tracked masks.
This supports continuing with a targeted rerun. It does not emit G3/G4 because
the candidate masks were selected post hoc from observed response fields.
```

Recommended next branch:

```text
Step 31 - rerun Step-30 response_times_affinity candidate masks as actual
perturbation masks for seeds 2701, 2702, and 2703.

Acceptance:
  shifted/local-null margin passes after rerun;
  active-null margin passes after rerun;
  no G5/G6 unless G3/G4 passes from rerun evidence.
```

## 16. Step 31 Structured Candidate Rerun Update

Latest Step 31 result:

```text
structured_candidate_rerun_active_positive_local_null_blocked
```

Summary:

```text
outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.md
```

Key result:

```text
rows: 3
G3 emitted: 0
G4 emitted: 0
active-null margin pass: 3
target-minus-shifted min -1.243193
target-minus-active min +0.127093
```

Current interpretation:

```text
The Step-30 candidate was not predictive of local specificity. When rerun as
the actual perturbation mask, it still beat active nulls but failed shifted
local nulls strongly in all three seeds.
```

Recommended next branch:

```text
Step 32 - close or redirect:
  close the pressure-scaffold delayed branch as active-null-positive but
  local-null-blocked, or redirect to a different target/scaffold class.

Do not move to G5/G6 from the current pressure-scaffold delayed branch.
```

## 17. Step 32 Current Boundary Closeout

Current closeout verdict:

```text
pressure_scaffold_delayed_branch_active_null_positive_local_null_blocked
```

What is frozen:

```text
The current pressure-scaffold delayed branch should not be continued toward
G5/G6.
```

Why:

```text
Step 28:
  tracked delayed geometry-times-C pockets beat active nulls but fail G3.

Step 29:
  shifted/local nulls are valid blockers, not obvious null-construction
  artifacts.

Step 31:
  prospective response-times-affinity candidate rerun still beats active nulls
  but fails shifted/local nulls strongly in all three seeds.
```

Current safe claim:

```text
P29 has a working geometric-aftereffect testing framework and has found
active-null-positive pressure-scaffold susceptibility.
```

Current blocked claims:

```text
G3 region-specific delayed aftereffect
G4 active-null-replicated delayed aftereffect
G5 persistence
G6 functional retuning
candidate geometric learning
stable memory
cognitive or semantic learning
```

Next-session options:

```text
Option A:
  close Paper 29 as a methods-plus-boundary result.

Option B:
  start a new branch with a different target/scaffold class selected by a
  pre-response structural rule. Do not continue mining the current pressure
  scaffold for promotion.
```

## 18. P29/P30 Bridge Added From Paper 30

Paper 30 Step 14 revealed a mechanism contrast with P29:

```text
P29:
  evolved-pocket / scaffold-internal susceptibility behavior;
  concentration/localization is the positive branch.

P30:
  coherent-background lane ecology;
  the best gap-reservoir case spreads/redistributes support while improving
  target-vs-near-ring balance.
```

The most visible difference is background coherence, but protocol history also
differs. The next comparison should therefore run both bridge directions:

```text
Step 15A:
  P30-style background operating map applied to P29 evolved-pocket and
  authored-scaffold comparisons.

Step 15B:
  P29 replay/aftereffect protocol with controlled nonzero background levels.
```

Bridge classification:

```text
pocket_contraction;
redistributive_lane_rescue;
broad_mask_growth_without_contraction;
pocket_depletion_or_spill;
reservoir_or_background_takeover;
neutral_or_inert.
```

Boundary:

```text
This bridge may explain the P29/P30 mechanism split.
It must not promote candidate geometric learning, P29 G5/G6 closure, or P30
landscape readiness by itself.
```

Initial Step-15 bridge result from Paper 30:

```text
background_history_bridge_emitted_non_promoting

15A_p30_bg0p25_authored_mask:
  redistributive_lane_rescue

15A_p30_bg0p25_evolved_pocket:
  broad_mask_growth_without_contraction

15B_p29_history_raw_evolved_pocket:
  pocket_depletion_or_spill

15B_p29_history_bg0p25_floor_evolved_pocket:
  neutral_or_inert
```

Interpretation:

```text
The first bridge supports background coherence as a major difference between
P29 pocket localization and P30 spreading/redistribution. However, the P29-side
bridge was a controlled-history continuation, not a full replay/perturbation
harness rerun. The next P29-relevant branch should run the actual P29 protocol
with controlled background floors before updating any G-rung claims.
```

Paper 30 Step 16 full-replay bridge result:

```text
full_p29_replay_background_control_bridge_emitted_non_promoting

raw full replay:
  full_replay_neutral_or_inert

bg=0.10 floor:
  full_replay_pocket_depletion_or_spill

bg=0.25 floor:
  full_replay_background_or_auxiliary_takeover

bg=0.45 floor:
  full_replay_neutral_or_inert
```

Interpretation for Paper 29:

```text
The full C-initialized P29 replay harness does not show that uniform coherent
background floors recover clean evolved-pocket contraction or G-rung-ready
local aftereffect. Uniform floors change the support ecology, but the result is
spill, auxiliary takeover, or contrast suppression rather than reinforced
pocket behavior.

Future Paper 29 candidates should therefore not assume that adding background
coherence is sufficient. The more relevant search direction is structured
support: evolved pockets, authored/evolved scaffold pairs, shaped reservoirs,
and active-null pockets with comparable support regimes.
```

Paper 30 Step 17 synthesis:

```text
uniform_background_not_sufficient_structured_substrate_required
```

Paper 29 implication:

```text
Do not use uniform background coherence as the next assumed fix for G3/G4+
aftereffect recovery. P29 should return only after P30 identifies structured
support regimes that preserve local target/pocket behavior and remain
comparable against active nulls.
```

Paper 30 Step 18 structured-support probe:

```text
structured_support_candidate_found_non_promoting
```

Paper 29 implication:

```text
The first structured-support probe still does not reopen P29 G-rung claims.
Immediate shoulders, gap rings, and authored scaffold shoulders remain
non-promoting. A shifted-pocket pair produced a small target-preserving hint,
but it needs seed replication and paired active-null audit before it can become
a P29 candidate substrate.
```

Paper 30 Step 19 shifted-pocket-pair replication/null audit:

```text
shifted_pocket_pair_source_protocol_dependent_mixed_non_promoting
```

Paper 29 implication:

```text
The shifted-pocket-pair hint does not yet reopen P29. Seed2702 using
uniform_region_load was negative across all placements, while seed2703 using
curvature_strength_weighted_load was weakly positive across all placements.
This is a source/protocol-dependent mixed result, not a seed-robust substrate.
Before P29 can use paired-pocket support, P30 must run matched pulse-profile
controls to separate source-state effects from stimulus-shape effects.
```

Still blocked:

```text
P29 G-rung emission from paired-pocket support;
candidate geometric learning from Step 19;
landscape readiness from shifted-pocket support;
active-null replicated P29 aftereffect claim.
```

Paper 30 Step 20 matched pulse-profile disentanglement:

```text
pulse_profile_dominant_curvature_weighted_candidate_non_promoting
```

Paper 29 implication:

```text
The Step-19 mixed result is now better explained by stimulus shape than by
placement alone. Curvature-strength-weighted loading made seed2702
target-preserving, while uniform loading made seed2703 non-promoting. This does
not reopen P29 G-rung claims, but it says future P29 replay candidates should
not treat "add mass to the pocket" as the relevant perturbation. The stimulus
profile must be compatible with the evolved curvature/readback organization.
```

Still blocked:

```text
candidate geometric learning from Step 20;
G3/G4 from shifted-pocket-pair support;
active-null replicated aftereffect;
P29 substrate readiness.
```

Paper 30 Step 21 carrier/stimulus compatibility audit:

```text
carrier_compatible_stimulus_profile_is_primary_current_pattern
```

Paper 29 implication:

```text
The relevant P29 perturbation is not "add mass to the target." The current
evidence says the stimulus must match the coherence carrier selected by the
PDE. Curvature-strength-weighted loading preserves the shifted-pocket target in
8/8 rows, while uniform loading preserves it in 0/8 rows. This remains
non-promoting, but it explains why generic reinforcement-style mass addition
has been a poor model for this PDE substrate.
```

Still blocked:

```text
candidate geometric learning from carrier-compatible stimulation alone;
G3/G4 without matched local/active carrier-null controls;
P29 substrate readiness;
general claim that curvature-weighted loading is sufficient.
```

Paper 30 Step 22 carrier-compatible stimulation validation:

```text
carrier_compatible_stimulation_supported_non_promoting
```

Paper 29 implication:

```text
The carrier-compatible stimulation hypothesis now has bounded rerun support:
curvature-strength-weighted loading preserved the east shifted-pocket target in
both tested seeds, while uniform, inverse-curvature submask, and shuffled
curvature submask controls did not. This strengthens the case that future P29
perturbations must be carrier-compatible rather than generic mass additions.
```

Still blocked:

```text
candidate geometric learning from Step 22;
P29 G3/G4 without explicit local/active carrier-null execution;
P29 substrate readiness;
general claim that curvature-weighted loading is sufficient across placements,
landscapes, envelopes, or pulse schedules.
```
