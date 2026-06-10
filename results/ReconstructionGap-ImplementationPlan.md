# Reconstruction Gap Implementation Plan

Purpose:

- define the implementation scope required to close the reconstruction gaps identified in [Experiment-Milestones-ReconstructionIntrsuctions.md](./Experiment-Milestones-ReconstructionIntrsuctions.md),
- separate high-priority reproducibility infrastructure from lower-priority normalization work,
- give a concrete build order for turning the current paper trail into a more complete from-zero reconstruction path.

This is an implementation plan for reproducibility infrastructure.
It is not a plan to change scientific claims, thresholds, or interpretation standards.

## 1. Target Outcome

The target repository state is:

- `P12-P15`: remain directly from-zero reproducible.
- `P16-P19`: canonical entrypoints exist for the currently fragmented but evidence-critical packets.
- `P20`: one dependency-aware from-zero reconstruction wrapper exists.
- `P21`: one from-zero reconstruction wrapper exists, backed by explicit bootstrap scripts for `E-001/E-003` and a dedicated builder for the `E-013` addendum.
- `P22`: one staged reconstruction wrapper exists for the decisive appendix ladder (`E/F/G/H/I/J`) with explicit resume support and immutable roots.
- `P23`: one staged main-stack reconstruction wrapper exists (`prelock/adapt3/adapt50/cross`) consuming reproduced P22 roots.
- `P24`: one from-zero reconstruction wrapper exists for governed-campaign core plus the minimum `24F/24G` packet needed for `P25*` interpretation reuse, with startup packets generated from supplied fresh roots (not historical output ids).
- all reconstruction wrappers use explicit source roots and manifests rather than hidden historical defaults.

## 2. Gap Inventory

Current gaps, carried forward from the reconstruction instructions:

- `P16`: prior-imploder closure packet lacks a canonical runner.
- `P18`: full `E1-E8` replay is not collapsed into a single reconstruction entrypoint.
- `P19`: `S40` lever sweep and `S41` long-horizon confirmation are evidence-critical but not normalized into canonical rerun wrappers.
- `P20`: stage scripts exist, but the evidence path is a dependency graph rather than a single orchestrated from-zero route.
- `P21`: later stages are scriptable, but `E-001/E-003` bootstrap is not packaged, and `E-013` still depends on an ad hoc one-shot builder rather than a dedicated script.
- `P22`: staged wrapper is now implemented; remaining gap is authoritative full-chain validation and stage-`e` dependency hardening.
- `P23`: main-stack wrapper is now implemented; optional `P7/P8` replay remains dependent on supplied identity sidecar roots.
- `P24`: governed campaign core is reconstructible, but there is no canonical from-zero wrapper for full `24F A2->B1->C->D` + `24G` regeneration, and several B1/D synthesis builders still default to historical root paths.

## 3. Success Criteria

The gap is considered closed only if all of the following are true:

- a new user can reconstruct the intended evidence from the current repo without depending on hardcoded historical output roots,
- wrapper scripts always pass explicit source-root arguments to downstream builders,
- immutable root discipline is enforced,
- manifests and completeness reports are treated as part of the reconstruction contract,
- later-stage report builders are fed semantically equivalent regenerated roots rather than historical defaults,
- documentation points to the canonical wrapper entrypoints rather than manual stage lists.

## 4. Non-Negotiable Design Rules

- `Semantic equivalence, not byte identity`: wrappers must target claim-relevant semantics and artifact contracts, not exact historical floating-point reproduction.
- `No hidden defaults`: wrapper scripts must never rely on stage builders silently defaulting to historical roots.
- `Immutable roots only`: reruns go to fresh roots; failed attempts remain part of trace and are not reused.
- `Manifest-first reproducibility`: every authoritative reconstruction stage must emit a root manifest and, where applicable, a completeness report.
- `Explore-only scope preserved`: no wrapper may silently upgrade language from explore-only to claim-lane language.

## 5. Workstreams

### A. Shared Reconstruction Infrastructure

Priority:

- `critical`

Deliverables:

- `experiments/scripts/_reconstruction_common.sh`
- common helper utilities for:
  - repo-root / python-bin resolution,
  - immutable-root assertions,
  - stage logging,
  - resume-state tracking,
  - explicit source-root recording,
  - post-stage artifact existence checks.

Tasks:

- implement a consistent wrapper skeleton used by `P20`, `P21`, and `P22`,
- define a simple reconstruction state manifest format,
- define a small set of shell helpers rather than duplicating orchestration logic across wrappers.

Acceptance:

- both future wrappers can source the same helper file,
- all stage transitions can be recorded in a machine-readable reconstruction state file.

### B. Paper 16 Normalization

Priority:

- `medium`

Deliverable:

- `experiments/scripts/run_p16_prior_imploder_closure.sh`

Tasks:

- collapse the prior-imploder probe sequence from `16D` into a canonical rerun packet,
- make input landscape / seed / envelope / output-root contract explicit,
- emit one authoritative summary artifact and manifest path for the closure story.

Acceptance:

- `P16` no longer has a major reconstruction gap beyond expected numeric drift.

### C. Paper 18 Normalization

Priority:

- `medium`

Deliverable:

- `experiments/scripts/run_p18_reconstruction_from_scratch.sh`

Tasks:

- wrap manifest construction, nightly explore execution, and post-run report collection,
- encode the minimum paper-grade `E1-E8` route needed for reconstruction,
- keep cross-paper prerequisites and policy ids explicit.

Acceptance:

- `P18` no longer depends on manual manifest editing as its only canonical reconstruction path.

### D. Paper 19 Normalization

Priority:

- `high`

Deliverables:

- `experiments/scripts/run_p19_s40_lever_sweeps.sh`
- `experiments/scripts/run_p19_s41_long_horizon_confirm.sh`
- optionally `experiments/scripts/run_p19_reconstruction_core.sh`

Tasks:

- convert `S40` lever isolation into a single reproducible runner,
- convert `S41` long-horizon confirmation into a single reproducible runner,
- preserve the existing `S42` causal-control runner as the causal core,
- document how the three packets jointly support the paper-grade `P19` reconstruction story.

Acceptance:

- `P19` reconstruction no longer overstates what one script covers,
- `S40`, `S41`, and `S42` each have explicit canonical entrypoints.

### E. Paper 20 From-Zero Wrapper

Priority:

- `critical`

Primary deliverable:

- `experiments/scripts/run_p20_reconstruction_from_scratch.sh`

Secondary optional deliverable:

- `experiments/scripts/run_p20_stage_checks.sh`

Required scope:

- generate or accept the two required `P19` input summaries,
- build Section 1 contract artifacts,
- build clustering and threshold bundle,
- build required guardrails,
- build noisefloor / redistribution assets,
- build perturbation scaffold / replay evidence / standard tranche outputs,
- build populated Section 7 outputs,
- build SCI outputs,
- build enabled basin cards,
- build synthesis and predictive diagnostics,
- build final closeout.

Wrapper requirements:

- support `--python-bin`, `--cuda-devices`, `--run-id`, `--out-root`, `--from-stage`, `--to-stage`, `--resume-manifest`, `--cell1-summary`, `--cell4-summary`,
- feed every downstream stage with explicit regenerated roots,
- record every generated root and manifest into a reconstruction state file,
- never assume historical roots such as `r3`, `r15`, or `r5`.

Implementation notes:

- this wrapper is orchestration over existing stage scripts, not a rewrite of the `v20_*` builder layer,
- the wrapper should treat `P20` as a dependency DAG and hide that complexity behind a staged orchestrator.

Acceptance:

- a user can start from landscapes plus fresh `P19` inputs and reconstruct a semantically equivalent `P20` evidence packet,
- the final closeout still preserves explore-only / non-promoting semantics and the same deferred boundary where evidence remains insufficient.

### F. Paper 21 Bootstrap + Wrapper

Priority:

- `critical`

Primary deliverables:

- `experiments/scripts/p21e_i0_contract_lock_builder.py`
- `experiments/scripts/p21e_i1_baseline_envelope_runner.py`
- `experiments/scripts/p21e_i1_determinism_audit_runner.py`
- `experiments/scripts/p21e_stagea_grid_runner.py`
- `experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py`
- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh`

Existing script integration:

- later-stage builders already exist for `i4-i11`,
- the wrapper must always call them with explicit source-root flags,
- the wrapper must also explicitly handle the `S84` diagnostic packet used by later `I10/I11` diagnostics.

Required wrapper stage flow:

1. `e001-contract`
   - run `p21e_i0_contract_lock_builder.py`
2. `e001-baseline`
   - run `p21e_i1_baseline_envelope_runner.py`
3. `e001-determinism`
   - run `p21e_i1_determinism_audit_runner.py`
4. `e002`
   - run `p21e_stagea_grid_runner.py --cell cell1`
5. `e003`
   - run `p21e_stagea_grid_runner.py --cell cell4`
6. `e004`
   - run `p21e_i4_matrix_triage_builder.py`
7. `e005`
   - run `p21e_i5_stageb_dossier_builder.py`
8. `e006`
   - run `p21e_i6_replay_determinism_runner.py`
9. `e007`
   - run `p21e_i7_stagec_sweep2_runner.py`
10. `e008`
   - run `p21e_i8_stagec_sweep3_runner.py`
11. `e009`
   - run `p21e_i9_candidate_regime_report_runner.py`
12. `e010`
   - run `p21e_i10_unresolved_replay_gate_runner.py`
13. `s84`
   - run `p21e_i10_video_examples_runner.py`
14. `e012`
   - run `p21e_i10_interface_sheet_builder.py`
15. `e013`
   - run `p21e_i10_routeb_interface_addendum_builder.py`
16. `e014-phasea`
   - run `p21e_i11_phasea_definition_builder.py`
17. `e014-phaseb`
   - run `p21e_i11_phaseb_anchor_runner.py`
18. `e015`
   - run `p21e_i11_e015_interpretation_builder.py`

Wrapper requirements:

- support `--python-bin`, `--cuda-devices`, `--run-id`, `--out-root`, `--from-stage`, `--to-stage`, `--resume-manifest`,
- pass explicit source roots to every stage that consumes prior artifacts,
- separate authoritative regenerated roots from non-authoritative failed attempts,
- record all source roots, policy ids, and completeness artifacts into a reconstruction state file.

Acceptance:

- `P21` can be reconstructed from zero without historic roots,
- `E-013` is no longer trapped in one-shot notebook logic,
- later `I10-I12` diagnostics can be replayed against regenerated `S84`, `S86`, `S91`, and `S92` roots.

### G. Paper 22 Reconstruction Wrapper

Priority:

- `high`

Deliverable:

- `experiments/scripts/run_p22_reconstruction_from_scratch.sh`

Required scope:

- support staged replay for at least:
  - `e` (Appendix E-A closure packet),
  - `f` (Appendix F-A policy + preview + invariance),
  - `g` (Appendix G-A seedable closure),
  - `h` (Appendix H-A instrumentation closure),
  - `i` (Appendix I-A long-horizon split execution),
  - `j` (Appendix J-E long-horizon feedback closure + identity addendum).
- support `--from-stage` / `--to-stage` / `--resume-manifest`.
- require immutable output roots and explicit policy/path provenance in stage summaries.
- preserve explore-only wording and fail-closed semantics in generated reconstruction summaries.

Acceptance:

- wrapper exists and emits stage-trace artifacts (`reconstruction_state.jsonl`, `reconstruction_summary.json`) with authoritative vs non-authoritative path labeling.
- at least one authoritative full-chain CUDA reconstruction run is recorded in reconstruction docs with immutable root + summary.
- stage `e` source-root dependency behavior is explicitly documented (`--phasec-root`, `--i18-root`) and validated.

Status update (2026-03-25):

- accepted for default `f->j` authoritative replay on:
  - `outputs/p22/reconstruction-20260324-132956-auth-gpu`
- decisive repaired/replayed packets (`G1/G2/G3/I2/J5/J6/J7/J8`) are green on that root.
- `e->j` remains dependency-sensitive by design and still requires explicit `--phasec-root` / `--i18-root`.

### H. Documentation Closure

Priority:

- `critical`

Deliverables:

- update [Experiment-Milestones-ReconstructionIntrsuctions.md](./Experiment-Milestones-ReconstructionIntrsuctions.md)
- update [21E-PehnomenonolgyExperiments.md](../experiments/papers/21E-PehnomenonolgyExperiments.md) if implementation details shift
- add wrapper entrypoints and stage-flow notes to relevant paper docs where needed

Tasks:

- replace manual stage lists with wrapper entrypoints once wrappers exist,
- downgrade or remove “partial” labels where gaps are actually closed,
- keep direct-vs-indirect-vs-missing evidence labels in `21E` aligned with implementation status.

Acceptance:

- the reconstruction instructions become an operator-facing guide rather than a gap ledger.

### I. Paper 24 From-Zero Reconstruction Wrapper + P25-Ready Packet

Priority:

- `critical`

Primary deliverable:

- `experiments/scripts/run_p24_reconstruction_from_scratch.sh`

Secondary deliverables:

- `experiments/scripts/p24_build_startup_packet_from_roots.py`
- path-parameterized updates for:
  - `experiments/scripts/p24f_b1_build_integrated_gate_read.py`
  - `experiments/scripts/p24f_b1_build_18_18_internal_dynamics_synthesis.py`
  - `experiments/scripts/p24f_d_build_d0_tuple_ledger.py`
  - `experiments/scripts/p24f_d_build_readback_influence_atlas.py`

Required scope:

- accept explicit fresh `P22/P23` roots and emit startup packets with computed summary hashes,
- run governed campaign cores (`adapt3`, `adapt50`) in campaign mode with explicit row ids and source paths,
- emit startup parity reports, campaign preflight/stage plans/summaries/manifests, and audit/rederivation outputs,
- orchestrate minimum `24F` replay packet from fresh roots:
  - `A2` prepare sweep,
  - `C` prepare+execute sweep,
  - rebuild `B1/C/D` synthesis artifacts from explicit provided roots (no hardcoded historical defaults),
- produce `24G` dataset/model artifacts from explicit input paths (policy-gated, bounded),
- emit one reconstruction state/summary surface equivalent to other wrappers.

Wrapper requirements:

- support `--python-bin`, `--cuda-devices`, `--run-id`, `--out-root`, `--from-stage`, `--to-stage`, `--resume-manifest`,
- support explicit root args for:
  - `--p22-adapt3-root`, `--p22-adapt50-root`,
  - `--p23-root`,
  - optional explicit `--p24f-prepare-root` / `--p24f-execute-root` overrides,
- no reliance on preexisting historical `outputs/*` roots anywhere in default path,
- preserve explore-only/non-promotional semantics and authority ordering.

Acceptance:

- a new machine can regenerate the minimal `P24` empirical packet required for `P25*` reinterpretation (`24D/24F/24G` surfaces) from fresh upstream roots only,
- B1/D synthesis and `24G` surfaces are reproducible via explicit input roots, not hidden default paths,
- reconstruction docs point to one canonical P24 wrapper entrypoint.

## 6. Implementation Order

Recommended order:

1. build shared reconstruction helpers,
2. build `P21` bootstrap scripts (`I0`, `I1`, `I2/I3`) and the `E-013` addendum builder,
3. build `run_p21e_reconstruction_from_scratch.sh`,
4. build `P19` normalization wrappers for `S40` and `S41`,
5. build `run_p20_reconstruction_from_scratch.sh`,
6. build `run_p22_reconstruction_from_scratch.sh`,
7. normalize `P16`,
8. normalize `P18`,
9. build `P24` from-zero wrapper + path-parameterized `24F-B1/D` synthesis layer,
10. update reconstruction documentation to point to the new canonical wrappers.

Reason for this order:

- `P21` has the highest structural gap because later stages already exist but bootstrap is missing,
- `P20` depends on a reliable upstream reproducibility story and benefits from the same shared wrapper infrastructure,
- `P22` has high user-facing value because decisive closure evidence is spread across many stage runners and policy locks,
- `P19` normalization improves `P20` input quality and closes an evidence-labeling gap,
- `P24` is needed to regenerate the empirical base that `P25*` interpretation depends on, without historical-root dependence,
- `P16` and `P18` are important but not blocking the `P20/P21/P22` closure target.

## 7. Wrapper Interface Standard

Both top-level wrappers should converge on the same surface:

```text
--python-bin
--cuda-devices
--run-id
--out-root
--from-stage
--to-stage
--resume-manifest
--dry-run
```

Stage-specific pass-through options should be narrow and explicit rather than open-ended.

Each wrapper should emit:

- `reconstruction_state.json`
- `reconstruction_summary.md`
- one recorded output root per completed stage
- one recorded manifest path per completed stage
- final success/failure summary with stage-by-stage status

## 8. Validation Plan

Each new wrapper or builder should be validated at three levels:

### A. Interface validation

- `py_compile` for Python entrypoints,
- `--help` for all new CLI surfaces,
- shellcheck-compatible structure for shell wrappers where practical.

### B. Artifact-contract validation

- required artifact files exist,
- required schema ids and policy ids are present,
- immutable root and manifest rules are enforced,
- completeness reports fail closed on missing inputs.

### C. Semantic validation

- rebuilt outputs preserve the same claim-relevant semantics described in the paper trace,
- wrappers do not silently introduce new language, thresholds, or promotion rules,
- direct-vs-indirect dependencies are explicit.

## 9. Risks

- `P20` risk: orchestration complexity is higher than it appears because many stage scripts require dense artifact wiring.
- `P21` risk: bootstrap script design could drift from the paper-logged contract if it is implemented too loosely.
- `P19` risk: a wrapper that only covers `S42` would continue to underrepresent the evidence basis.
- `Documentation` risk: if wrappers land before docs are updated, users will keep following stale manual instructions.

## 10. Definition of Done

The reconstruction gap is considered closed when:

- `results/Experiment-Milestones-ReconstructionIntrsuctions.md` points primarily to canonical wrapper entrypoints for `P20` and `P21`,
- the same reconstruction instructions include a canonical staged wrapper entrypoint for `P22`,
- the same reconstruction instructions include a canonical from-zero wrapper entrypoint for `P24`,
- `P19` no longer overstates reconstruction coverage,
- `P21E` lists no missing critical bootstrap surface for from-zero execution,
- `E-013` is implemented as a dedicated builder,
- historical-root defaults are no longer necessary for authoritative reconstruction of `P20`, `P21`, or `P22`.

## 11. Critical Path vs Optional Normalization

Critical path for closing the main reconstruction gap:

1. shared reconstruction helpers,
2. `P21` bootstrap scripts,
3. `P21` top-level wrapper,
4. `P19` `S40/S41` normalization,
5. `P20` top-level wrapper,
6. `P22` staged top-level wrapper,
7. `P24` from-zero wrapper + path-parameterized `24F-B1/D` synthesis builders,
8. documentation updates.

Important but non-blocking normalization:

1. `P16` prior-imploder closure runner,
2. `P18` one-click reconstruction wrapper.

Interpretation rule:

- the reconstruction gap identified in the current instructions is not considered closed until `P20` and `P21` are from-zero reconstructible from canonical wrappers,
- `P22` is considered partially closed only while decisive packets are scriptable; full closure requires a canonical staged wrapper for the appendix ladder,
- `P24` is considered open until its `24F/24G` supporting packet can be rebuilt from fresh roots without historical `outputs/*` defaults,
- `P16` and `P18` should still be normalized, but they are not on the shortest path to closing the main late-program reproducibility gap.

## 12. Absolute-Path Portability Workstream

Purpose:

- ensure scripts emit repo-relative paths in machine artifacts intended for sharing,
- isolate low-risk formatting changes from hash-coupled path fields,
- prevent accidental reintroduction of user-local absolute roots in reconstruction outputs.

Risk scenarios:

- `Scenario 1 (lower risk)`: direct formatting substitution from absolute to repo-relative path in report/manifests where path values are not part of claim-critical hash identity.
- `Scenario 2A (higher risk)`: path fields participate directly in envelope/hash/digest identity; migration requires controlled canonicalization and validation updates.
- `Scenario 2B (higher risk)`: path fields alter the raw bytes of downstream JSON/MD/CSV artifacts that are later hashed by manifests or completeness ledgers; migration requires path canonicalization before artifact hashing is finalized.

Priority script inventory (explicit):

- `high` (hash/identity-coupled path fields or artifact-byte hash coupling):
  - `experiments/scripts/run_v17_iteration5_matrix.py`
  - `experiments/scripts/run_v18_iteration4_matrix.py`
  - `experiments/scripts/run_p18_campaign.py`
  - `experiments/scripts/run_p18_nightly_smoke.py`
  - `experiments/scripts/p21e_i10_interface_sheet_builder.py`
  - `experiments/scripts/p21e_i11_phasea_definition_builder.py`
  - `experiments/scripts/p21e_i11_e015_interpretation_builder.py`
- `medium` (cross-script path references; usually no hard hash coupling but broad downstream use):
  - `simulations/active/simulation-v17-cuda.py`
  - `simulations/active/simulation-v18-cuda.py`
  - `simulations/active/simulation-v19-cuda.py`
  - `simulations/active/simulation-v21-cuda.py`
  - `experiments/scripts/run_readback_tierB.py`
  - `experiments/scripts/run_v19_calibration_sweep.py`
  - `experiments/scripts/build_v19_calibration_bundle.py`
  - `experiments/scripts/reconcile_v19_twoaxis_calibration.py`
  - `experiments/scripts/analyze_v19_section4_bundle.py`
  - `experiments/scripts/run_v19_readback_persistence_controls.py`
  - `experiments/scripts/run_v18_iter2_value_sweep.py`
  - `experiments/scripts/run_v18_iter2_candidate_generalization.py`
  - `experiments/scripts/run_v18_phase_core1_sweep.py`
  - `experiments/scripts/run_v17_iteration5_p13_p14_compare.py`
  - `experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py`
  - `experiments/scripts/p21e_i6_replay_determinism_runner.py`
  - `experiments/scripts/p21e_i7_stagec_sweep2_runner.py`
  - `experiments/scripts/p21e_i8_stagec_sweep3_runner.py`
  - `experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py`
  - `experiments/scripts/p21e_i10_video_examples_runner.py`

Implementation requirements:

- define one shared serializer helper for path emission (`repo-relative` in artifacts, with optional absolute internally),
- for `Scenario 2A`, separate semantic projections from path-bearing bookkeeping before hash computation,
- for `Scenario 2B`, canonicalize path-bearing fields before writing artifacts whose bytes will later be hashed by manifests,
- keep backward-compatible readers where existing artifacts may still contain absolute paths,
- add a repository check to fail on newly generated absolute paths under `outputs/` and `experiments/results/` for reconstruction deliverables,
- add a repository check to fail if canonical reconstruction JSON/MD/CSV artifacts contain user-local absolute roots,
- require manifest path keys to be repo-relative before `artifact_hashes` / `artifact_hashes_sha256` maps are finalized.

Acceptance:

- reconstruction-critical script outputs are portable across users without local root rewriting,
- hash- and digest-based checks remain coherent after path canonicalization,
- no new absolute user-local paths appear in canonical reconstruction artifacts.
