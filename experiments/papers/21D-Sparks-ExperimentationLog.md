# 21D - Sparks Experimentation Log

Date: 2026-03-09

Companion to:
- `experiments/papers/21-Sparks-GapAndPlan.md`
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

## Purpose

Record execution-side findings for Paper-21 (`v21`, explore-only), including:
1. identity-safe simulator migration from `v19` to `v21`,
2. compatibility-layer operation against Paper-20 consumer machinery,
3. spark-proxy semantic discipline and non-promotion boundaries,
4. deterministic artifact production and evidence traceability.

This document is experimentation-only (no normative checklist semantics).

## Scope Contract

Paper-21D runs under strict scope discipline:
1. Explore-only boundaries are hard-locked; no claim-lane widening.
2. Paper-20 evidence roots and `v20` historical artifacts are immutable.
3. Deterministic outputs only:
- immutable output roots (`...-YYYY-MM-DD-rN`),
- per-root manifest required.
4. Any threshold/policy mutation requires:
- new policy id,
- rationale,
- explicit trace entry in `21D`.
5. Spark language remains three-level and non-conflated:
- formal paper spark,
- simulator spark proxy,
- phenomenology language.
6. Real simulation execution uses CUDA; heavy CPU simulation is disallowed.
7. One controlled heavy run packet at a time unless explicitly proven safe.

Session numbering rule for this paper:
- Session IDs are local to Paper-21 (`S1`, `S2`, ...).
- Cross-paper links use explicit references (for example "see 20D S104"), not shared numbering.

---

## Session S1 - Paper-21 Kickoff, Watchlist Lock, and 21D Trace Initialization (2026-03-09)

### Goal

Open the Paper-21 execution lane with a dedicated `21D` trace file, lock implementation discipline against 21A sections 12/13, and pin carried-over Paper-20 canonical roots for compatibility checks.

### Changed Files

- `experiments/papers/21D-Sparks-ExperimentationLog.md` (created)

### Exact Commands

1. `pwd && ls -la`
2. `rg --files`
3. `rg -n "^#{1,6} |^## |^12|^13|Implementation Gotchas|watchlist|Watchlist" experiments/papers/21-Sparks-GapAndPlan.md experiments/papers/21A-Sparks-ImplementationChecklist.md experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
4. `sed -n '1,260p' experiments/papers/21-Sparks-GapAndPlan.md`
5. `sed -n '1,320p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
6. `sed -n '1,220p' experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
7. `ls -1 experiments/papers | rg '^21D-.*ExperimentationLog\\.md$' || true`
8. `sed -n '410,520p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
9. `sed -n '730,820p' experiments/papers/21-Sparks-GapAndPlan.md`
10. `git status --short`
11. `ls -1 experiments/papers | rg '^21D-.*ExperimentationLog\\.md$' || true`
12. `date +%F`
13. `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD`
14. `git status --short`

### Key Outcomes

1. `21D` trace infrastructure is now established with Paper-20-style execution logging.
2. 21A sections 12/13 were explicitly re-read and are treated as companion controls for all subsequent sessions.
3. Carried-over canonical Paper-20 roots were pinned for P21 compatibility/migration sanity:
- closeout root:
  - `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5`
- dt-collapse branch roots:
  - `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1`
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1`
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1`
  - `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2`
  - `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3`
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15`
4. No simulator semantics, thresholds, or policies were changed in S1.
5. No output-root-producing simulation run was executed in S1.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial action attempted before edit start:
- Attempt: proceed directly with implementation edits.
- Reversal: halted because the worktree was already dirty (`21` and `21A` modified) and requested user direction.
- Resolution: resumed only after explicit user confirmation to proceed while preserving those edits untouched.

### Persistent Artifact Evidence Paths

1. New trace artifact:
- `experiments/papers/21D-Sparks-ExperimentationLog.md`
2. Pinned compatibility reference roots:
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5`
- `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1`
- `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1`
- `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1`
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r15`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- preserved; no `v19`/`v21` identity mixing introduced.
2. Semantic boundary:
- preserved; no formal-spark or split-certification language introduced.
3. Migration hygiene:
- only trace infrastructure added; no runner/simulator behavior mutation.

### Branch State Lock

Workspace lock snapshot at S1 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree (pre-existing + S1):
- `M experiments/papers/21-Sparks-GapAndPlan.md` (pre-existing)
- `M experiments/papers/21A-Sparks-ImplementationChecklist.md` (pre-existing)
- `A experiments/papers/21D-Sparks-ExperimentationLog.md` (S1 addition)
3. Produced output roots + manifests:
- none (doc-only session)

### Next Session Entry Point

S2 target:
1. Implement Phase 1 simulator identity fork:
- `simulations/active/simulation-v21-cuda.py` from `simulation-v19-cuda.py`.
2. Emit explicit runtime identity/provenance tuple for `v21` on authoritative outputs.
3. Add minimal tests/smokes for identity boundary and required compatibility keys before any heavy runs.

---

## Session S2 - Pre-Coding Guardrails Audit (Must Complete First) Baseline Check (2026-03-09)

### Goal

Start Paper-21 execution from the required Pre-Coding Guardrails gate and audit what is already implemented versus missing before any Phase-1 simulator fork edits.

### Changed Files

- `experiments/papers/21D-Sparks-ExperimentationLog.md` (appended S2 audit)

### Exact Commands

1. `rg -n "v21_|sim_family|sim_script|spark_semantics|split_semantics|schema_drift|direct_runner_path_guard|hidden_forcing|contract_compat|required_keys|explore_lane_boundary|identity_boundary" tests experiments/scripts simulations/active || true`
2. `rg -n "Pre-Coding Guardrails|Must Complete First|v21_" experiments/papers/21A-Sparks-ImplementationChecklist.md`
3. `ls -1 tests | rg '^test_.*v21|v20|compare_cross_family|homeostat|schema' || true`
4. `ls -1 simulations/active | sort`
5. `rg -n "v21_|simulation-v21-cuda.py|spark_semantics|split_semantics|split_claim|hidden_forcing|performance_baseline|schema_drift|direct_runner_path_guard|required_keys_compat|contract_compat|explore_lane_boundary|identity_boundary" tests experiments/scripts simulations/active experiments/papers || true`
6. `nl -ba experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '500,580p'`
7. `nl -ba experiments/papers/21A-Sparks-ImplementationChecklist.md | sed -n '56,114p'`
8. `sed -n '1,260p' tests/test_v20_pre_coding_guardrails_smoke.py`
9. `rg -n -e "--sim-script" -e "simulation-v19-cuda.py" -e "ArgumentParser" -e "add_argument\\(" experiments/scripts/run_v19_readback_persistence_controls.py experiments/scripts/v20_section6c_perturb_tranche.py tests/test_v20_section6c_perturb_tranche.py`
10. `rg -n "simulation-v19-cuda.py" experiments/scripts/v20_* tests/test_v20_* | sed -n '1,220p'`
11. `rg -n "rb_term_metric_update_norm_tail200_mean|rb_term_metric_update_norm_early200_mean|rb_injection_norm_tail200_mean|sim_device|guard_schema_version|metric_reg_mode|K_reg_mode|post_core_pre_closure|post_g_postblend|post_K_raw|run_summary" simulations/active/simulation-v19-cuda.py experiments/scripts/readback_schema.py`
12. `sed -n '1,240p' experiments/scripts/readback_schema.py`
13. `rg --files tests experiments/scripts | rg 'v21|21A|21D|simulation-v21|pre_coding_guardrails.*v21' || true`
14. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_p18_manifest_simulator_lane.py tests/test_v20_section6c_perturb_tranche.py`
15. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py`
16. `git status --short && git rev-parse --abbrev-ref HEAD && git rev-parse HEAD`

### Key Outcomes

Pre-Coding Guardrails status audit (`21A` section "Must Complete First"):
1. `v21_sim_identity_boundary_smoke`: **NOT DONE**
- no `simulation-v21-cuda.py` exists yet in `simulations/active`.
- no dedicated v21 identity-boundary smoke found.
2. `v21_explore_lane_boundary_smoke`: **NOT DONE (v21-specific)**
- v20 explore guard utilities/tests exist, but no v21-specific lane-boundary smoke artifact was found.
3. `v21_contract_compat_smoke`: **NOT DONE**
- required stage contract exists in `v19` runtime, but no v21 compatibility smoke was found.
4. `v21_required_keys_compat_smoke`: **NOT DONE**
- required keys are present in `v19` (`rb_*`, `sim_device`, `guard_schema_version`, `metric_reg_mode`, `K_reg_mode`), but no v21 smoke exists.
5. Contractual type validation on required stages/summary: **NOT DONE (v21-specific)**
- generic schema tooling exists, but no explicit v21 contract-type smoke exists.
6. `v21_schema_drift_smoke`: **NOT DONE**
7. `v21_small_compatibility_smoke_suite`: **NOT DONE**
8. `v21_hidden_forcing_guard_smoke`: **NOT DONE**
9. `v21_spark_semantics_lock_smoke`: **NOT DONE**
- no runtime emission of `spark_semantics` / `split_semantics` found in active simulator.
10. `v21_split_claim_boundary_smoke`: **NOT DONE**
11. `v21_direct_runner_path_guard_smoke`: **NOT DONE (and currently failing by inspection)**
- `experiments/scripts/v20_section6c_perturb_tranche.py` still hardcodes `simulation-v19-cuda.py`.
12. `v21_performance_baseline_smoke`: **NOT DONE**

Baseline checks that are already healthy and reusable:
1. `run_v19_readback_persistence_controls.py` already supports CLI simulator selection (`--sim-script`).
2. `p18_manifest` simulator-lane inference includes v21 lane parsing and tests pass.
3. Existing v20 pre-coding guardrail suite is green:
- `tests/test_v20_pre_coding_guardrails_smoke.py` -> `15 passed`.
4. Focused smoke packet is green:
- `tests/test_p18_manifest_simulator_lane.py` + `tests/test_v20_section6c_perturb_tranche.py` -> `10 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Search command formulation error:
- Attempt: one `rg` call used a malformed pattern where `--sim-script` was parsed as an option.
- Reversal: reran search using `-e` patterns with explicit escaping.
- Outcome: completed guardrail evidence inventory without ambiguity.

### Persistent Artifact Evidence Paths

1. Audit trace:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (S2 entry)
2. Structural evidence paths used by audit:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `simulations/active/`
- `experiments/scripts/v20_section6c_perturb_tranche.py`
- `experiments/scripts/run_v19_readback_persistence_controls.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `tests/test_v20_section6c_perturb_tranche.py`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- preserved; no simulator-family mutation applied during audit.
2. Semantic boundary:
- preserved; no spark/split wording policy or threshold mutation applied.
3. Migration hygiene:
- blocker surfaced explicitly (`v20_section6c` hardcoded v19 path), no silent workaround applied.

### Branch State Lock

Workspace lock snapshot at S2 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree (pre-existing + S1/S2):
- `M experiments/papers/21-Sparks-GapAndPlan.md` (pre-existing)
- `M experiments/papers/21A-Sparks-ImplementationChecklist.md` (pre-existing)
- `A experiments/papers/21D-Sparks-ExperimentationLog.md` (S1+S2)
3. Produced output roots + manifests:
- none (audit-only session)

### Next Session Entry Point

S3 target (Pre-Coding Guardrails implementation wave 1):
1. Implement `v21_direct_runner_path_guard_smoke` first by patching `v20_section6c_perturb_tranche.py` to accept `--sim-script` and updating its contract test.
2. Fork `simulation-v21-cuda.py` and add identity-boundary smoke (`sim_family`/`sim_script`).
3. Add minimal v21 compatibility smokes for required stages + required keys/types on a small packet.

---

## Session S3 - Phase -1 Pre-Coding Guardrails Implementation (2026-03-09)

### Goal

Implement and validate the full Paper-21A Pre-Coding Guardrails gate as Phase `-1`, then mark completed checklist items in `21A` with explicit test evidence.

### Changed Files

- `simulations/active/simulation-v21-cuda.py` (new v21 fork with identity/provenance + explicit spark forcing control)
- `experiments/scripts/v20_section6c_perturb_tranche.py` (`--sim-script` CLI path parameterization)
- `experiments/scripts/v21_guardrails.py` (new pre-coding guardrail helpers)
- `tests/test_v21_pre_coding_guardrails_smoke.py` (new v21 guardrail smoke suite)
- `tests/test_v20_section6c_perturb_tranche.py` (runner path guard compatibility updates)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (Pre-Coding Guardrails checkboxes marked complete)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (S3 trace entry)

### Exact Commands

1. `nl -ba simulations/active/simulation-v19-cuda.py | sed -n '1,140p'`
2. `nl -ba experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '1760,1925p'`
3. `sed -n '1,260p' tests/test_v20_section6c_perturb_tranche.py`
4. `cp simulations/active/simulation-v19-cuda.py simulations/active/simulation-v21-cuda.py`
5. `sha256sum simulations/active/simulation-v19-cuda.py | awk '{print $1}'`
6. `rg -n "LINEAGE_DECLARATION|spark_semantics|split_semantics|sim_family|sim_script_name" simulations/active/simulation-v21-cuda.py | sed -n '1,120p'`
7. `rg -n "lineage|LINEAGE" simulations/active/simulation-v21-cuda.py | sed -n '1,200p'`
8. `nl -ba experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '1,220p'`
9. `rg -n "class RunSpec|@dataclass|def _run_simulation|SIM_ARGS_BASE|run-tranche|run-standard-tranche" experiments/scripts/v20_section6c_perturb_tranche.py`
10. `nl -ba experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '220,360p'`
11. `rg -n "RunSpec\\(|sim_script|matrix_spec|records_payload|run_spec" experiments/scripts/v20_section6c_perturb_tranche.py`
12. `nl -ba experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '620,845p'`
13. `nl -ba experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '840,1040p'`
14. `sed -n '1,320p' experiments/scripts/v20_guardrails.py`
15. `sed -n '1,260p' tests/test_v20_section1_contracts.py`
16. `sed -n '1,260p' tests/test_v20_output_hygiene.py`
17. `cp`/patch wave on `experiments/scripts/v20_section6c_perturb_tranche.py` (multiple `apply_patch` edits for `--sim-script` path flow)
18. `rg -n "sim_script=|--sim-script|DEFAULT_SIM_SCRIPT_RELATIVE|_resolve_sim_script|sim_script" experiments/scripts/v20_section6c_perturb_tranche.py | sed -n '1,220p'`
19. `tail -n 120 tests/test_v20_section6c_perturb_tranche.py`
20. patch update for `tests/test_v20_section6c_perturb_tranche.py`
21. `head -n 25 tests/test_v20_section6c_perturb_tranche.py`
22. patch wave on `simulations/active/simulation-v21-cuda.py` (identity/provenance/forcing semantics)
23. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1518,1545p'`
24. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1008,1076p'`
25. patch updates for hook metadata + run_summary metadata
26. added `experiments/scripts/v21_guardrails.py`
27. added `tests/test_v21_pre_coding_guardrails_smoke.py`
28. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v21_pre_coding_guardrails_smoke.py`
29. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_p18_manifest_simulator_lane.py tests/test_v20_pre_coding_guardrails_smoke.py`
30. `git status --short`
31. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v21_pre_coding_guardrails_smoke.py tests/test_p18_manifest_simulator_lane.py tests/test_v20_pre_coding_guardrails_smoke.py`
32. `nl -ba experiments/papers/21A-Sparks-ImplementationChecklist.md | sed -n '59,112p'`
33. `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD`
34. `git status --short`
35. `ls -1 simulations/active | rg '^simulation-v21-cuda\\.py$' && ls -1 experiments/scripts | rg '^v21_guardrails\\.py$' && ls -1 tests | rg '^test_v21_pre_coding_guardrails_smoke\\.py$'`

### Key Outcomes

1. `v21` simulator fork created:
- `simulations/active/simulation-v21-cuda.py` now exists.
- identity tuple switched to `sim_family="v21"`, `sim_version="v21"`, parent family `v19`.
- explicit lineage metadata added (`semantic_state`, `explore_lane_note`, spark/split semantics).

2. Explicit spark forcing provenance implemented in `v21`:
- same-step forcing now uses explicit parameter `SPARK_PROXY_DIRECT_FORCE_SCALE`.
- forcing mode and scale are emitted in hook metadata and run summary.
- semantic provenance fields emitted:
  - `spark_semantics="proxy_instability"`
  - `split_semantics="none"`

3. Direct runner blocker removed:
- `experiments/scripts/v20_section6c_perturb_tranche.py` now accepts `--sim-script`.
- simulation launch now uses resolved `spec.sim_script` (not hardcoded v19 path).
- standard and run-tranche flows both carry simulator path through.

4. Pre-coding guardrail suite for Paper-21 added:
- `experiments/scripts/v21_guardrails.py`
- `tests/test_v21_pre_coding_guardrails_smoke.py`
- guardrail checks implemented for:
  - identity boundary,
  - explore-lane claim-surface drift detection,
  - stage/key/type compatibility,
  - schema drift,
  - small compatibility suite,
  - hidden forcing provenance,
  - spark semantics lock,
  - split-claim boundary,
  - direct runner path guard,
  - performance baseline smoke.

5. Checklist update completed:
- Pre-Coding Guardrails items in `21A` section are marked complete (`[x]`).

6. Tests:
- `tests/test_v20_section6c_perturb_tranche.py + tests/test_v21_pre_coding_guardrails_smoke.py` -> `18 passed`.
- `tests/test_p18_manifest_simulator_lane.py + tests/test_v20_pre_coding_guardrails_smoke.py` -> `19 passed`.
- combined packet (`37` tests) -> `37 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Patch-context mismatch during runner migration patch:
- Attempt: single large `apply_patch` update failed due line-context drift.
- Reversal: split the edit into smaller targeted patches and re-applied successfully.

2. Unexpected unrelated worktree change outside project tree:
- Observation: `../../../../Obsidian/SentientLife/Self/26-03/2026-03-09.md` appeared modified.
- Resolution: paused and requested direction; resumed only after explicit user instruction to ignore outside-project changes.

### Persistent Artifact Evidence Paths

1. Implementation artifacts:
- `simulations/active/simulation-v21-cuda.py`
- `experiments/scripts/v21_guardrails.py`
- `experiments/scripts/v20_section6c_perturb_tranche.py`
- `tests/test_v21_pre_coding_guardrails_smoke.py`
- `tests/test_v20_section6c_perturb_tranche.py`
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`

2. Verification suite references:
- `tests/test_v20_section6c_perturb_tranche.py`
- `tests/test_v21_pre_coding_guardrails_smoke.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- enforced by new v21 identity smoke and runtime metadata additions.
2. Semantic boundary:
- simulator spark proxy semantics are explicit; formal spark wording lock is tested.
3. Migration hygiene:
- direct runner hardcoded v19 path removed via explicit `--sim-script`; no silent policy/threshold mutation.

### Branch State Lock

Workspace lock snapshot at S3 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree (pre-existing + S1/S2/S3):
- `M ../../../../Obsidian/SentientLife/Self/26-03/2026-03-09.md` (outside-project; user-approved ignore)
- `M experiments/papers/21-Sparks-GapAndPlan.md` (pre-existing)
- `M experiments/papers/21A-Sparks-ImplementationChecklist.md` (pre-existing + S3 checkbox updates)
- `M experiments/scripts/v20_section6c_perturb_tranche.py` (S3)
- `M tests/test_v20_section6c_perturb_tranche.py` (S3)
- `A experiments/papers/21D-Sparks-ExperimentationLog.md` (S1/S2/S3)
- `A experiments/scripts/v21_guardrails.py` (S3)
- `A simulations/active/simulation-v21-cuda.py` (S3)
- `A tests/test_v21_pre_coding_guardrails_smoke.py` (S3)
3. Produced output roots + manifests:
- none (code/tests/docs session)

### Next Session Entry Point

S4 target (Section-0 execution wave after Phase -1 gate):
1. complete/verify Section-0 lineage/identity acceptance with runtime packet evidence (small CUDA smoke),
2. emit deterministic small `v21` output root + manifest,
3. run compatibility consumer read pass on that packet and log pass/fail deltas against Paper-20 references.

---

## Session S4 - Section-0 Runtime Evidence Pass (CUDA Packet + Ablation + Consumer Read) (2026-03-09)

### Goal

Execute the first real `v21` CUDA packet evidence wave after Phase `-1` gate:
1. prove summary-surface semantic lock on emitted summaries/reports,
2. prove same-step forcing ablatability on real packets (`scale=0.05` vs `0.0`),
3. prove Paper-20 consumer-path compatibility on real `v21` output packet,
4. enforce deterministic output roots with per-root manifests.

### Changed Files

- `experiments/scripts/v21_guardrails.py` (summary-payload semantic lock added)
- `tests/test_v21_pre_coding_guardrails_smoke.py` (summary-surface lock test added)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (S4 trace entry)
- output roots:
  - `outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1`
  - `outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1`
  - `outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1`
  - `outputs/landscapes/cell-1-nx128-s4`

### Exact Commands

1. `sed -n '1,260p' experiments/scripts/run_v19_readback_persistence_controls.py`
2. `rg -n "summary.json|matrix_spec.json|run_summary|sim_family|sim_script|sim_device|rb_term_metric_update_norm_tail200_mean|rb_injection_norm_tail200_mean" experiments/scripts/run_v19_readback_persistence_controls.py`
3. `sed -n '260,560p' experiments/scripts/run_v19_readback_persistence_controls.py`
4. patch: add `assert_summary_payload_semantics_lock` to `experiments/scripts/v21_guardrails.py`
5. patch: add summary-surface semantic lock test to `tests/test_v21_pre_coding_guardrails_smoke.py`
6. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_pre_coding_guardrails_smoke.py`
7. `mkdir -p outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1 outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1 outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1`
8. CUDA run (default force scale):
   - `RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1/hooks RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=2 RC_READBACK_FIELD_INTERVAL=5 CUDA_VISIBLE_DEVICES=0 ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 20 --nx 64 --ny 64 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 100 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3 --homeostat-mode off > outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1/run.log 2>&1; tail -n 80 outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1/run.log`
9. CUDA run (ablation `scale=0`):
   - `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0 RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1/hooks RC_READBACK_FIELD_DUMP=1 RC_READBACK_FIELD_DOWNSAMPLE=2 RC_READBACK_FIELD_INTERVAL=5 CUDA_VISIBLE_DEVICES=0 ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 20 --nx 64 --ny 64 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 100 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3 --homeostat-mode off > outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1/run.log 2>&1; tail -n 80 outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1/run.log`
10. `./venv/bin/python - <<'PY' ...` (extract run-summary + metadata contract fields for both direct-force roots)
11. `./venv/bin/python experiments/scripts/build_coherence_landscape.py --spec configs/landscapes/cell-1.json --nx 128 --ny 128 --dx 0.1 --out outputs/landscapes/cell-1-nx128-s4`
12. CUDA consumer-path run:
    - `./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --sim-script simulations/active/simulation-v21-cuda.py --out-root outputs --run-id v21-pre-coding-s4-consumer-compat-2026-03-09-r1 --seeds 1 --cuda-devices 0 --steps 20 --nx 128 --ny 128 --dx 0.1 --snapshot-interval 20 --storage-mode memory --field-interval 10 --field-downsample 4 --tail-window 10 --base-profile on_only --operator-diagnostics-interval 10 --domain-adapt-strength 0.3 --domain-adapt-interval 3 --k-iso-eps 0.001 --metric-blend-on 0.05 --init-field outputs/landscapes/cell-1-nx128-s4/init_field.npz --init-field-key C0 > outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/run_launcher.log 2>&1; tail -n 120 outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/run_launcher.log`
13. `./venv/bin/python - <<'PY' ...` (run `v21_guardrails` checks on real consumer packet, including summary text/payload locks)
14. `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for each new root)
15. `find outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1 -maxdepth 2 -type f | sort`
16. `find outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1 -maxdepth 2 -type f | sort`
17. `find outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1 -maxdepth 3 -type f | sort | sed -n '1,80p'`
18. `cat outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1/v21_root_manifest_v1.json | sed -n '1,120p'`
19. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v20_section6c_perturb_tranche.py tests/test_p18_manifest_simulator_lane.py tests/test_v20_pre_coding_guardrails_smoke.py`

### Key Outcomes

1. Summary-surface semantic lock is now explicitly covered beyond metadata:
- added recursive text scan helper (`assert_summary_payload_semantics_lock`) and passing/failing tests.
- real consumer packet summary surfaces (`s42_readback_persistence_summary_v1.json` + `.md`) passed semantic lock checks.

2. True ablatability check on real CUDA packets:
- default run emitted `spark_proxy_direct_force_scale = 0.05` in hook metadata and run summary.
- ablation run emitted `spark_proxy_direct_force_scale = 0.0` in both locations.
- both packets remained CUDA (`sim_device = "cuda"`).
- no alternate same-step forcing path was observed in source-based forcing guard checks (from S3) and runtime provenance echoed the resolved scale.

3. Consumer-shape compatibility on real packet output:
- Paper-20 consumer wrapper `run_v19_readback_persistence_controls.py` successfully consumed `simulation-v21-cuda.py` packet and produced:
  - `matrix_spec.json`
  - `s42_readback_persistence_summary_v1.json`
  - `s42_readback_persistence_summary_v1.md`
- in produced packet:
  - `matrix_spec.sim_script = simulations/active/simulation-v21-cuda.py`
  - run-summary metadata preserved `sim_family="v21"`, `sim_script=...v21...`, `spark_semantics="proxy_instability"`, `split_semantics="none"`.

4. Wrapper-name vs family-name drift check:
- wrapper remained historical (`run_v19_*`) as expected,
- simulator family identity remained runtime-provenance-driven (`sim_family="v21"`), not wrapper-name-driven.

5. Deterministic root hygiene:
- all new S4 roots use immutable naming (`...-2026-03-09-r1`),
- each root now has `v21_root_manifest_v1.json` + `file_hashes.sha256`.

6. Regression safety packet:
- targeted regression suite (`v21 + section6c + p18 manifest + v20 pre-coding`) passed (`38 passed`).
7. Scope interpretation lock:
- S4 proves compatibility and control-surface correctness, not phenomenological equivalence to `v19`.

### Failed Attempt / Reversal (Mandatory Trace)

1. No failed execution requiring reversal in S4.

### Persistent Artifact Evidence Paths

1. Direct-force default packet:
- `outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1`
- `outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1/v21_root_manifest_v1.json`
2. Direct-force zero packet:
- `outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1`
- `outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1/v21_root_manifest_v1.json`
3. Consumer compatibility packet:
- `outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1`
- `outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/s42_readback_persistence_summary_v1.json`
- `outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/s42_readback_persistence_summary_v1.md`
- `outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/v21_root_manifest_v1.json`
4. Supporting init root:
- `outputs/landscapes/cell-1-nx128-s4`
- `outputs/landscapes/cell-1-nx128-s4/v21_root_manifest_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- preserved on real packet output (`sim_family=v21`, `sim_script=simulation-v21-cuda.py`).
2. Semantic boundary:
- metadata + summary/report text both passed formal-language lock checks.
3. Migration hygiene:
- consumer wrapper successfully uses CLI sim identity and writes v21 provenance without patch-local hacks.
4. Performance interpretation:
- retained as advisory smoke; no hard promotion gate attached in S4.

### Branch State Lock

Workspace lock snapshot at S4 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Produced output roots + manifests:
- `outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `e62df4df012e5a85f87ddecb205cf609078e4773229778ef3dbfe5794a634e30`
- `outputs/v21-pre-coding-s4-direct-force-zero-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `6ef5a0721154fe52ce9f445d233598ea621f362adb9dabd4c6e5de3e0359426a`
- `outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `cec520bd07860e671f2d06f66cd4afdef7957d8a58015fcd2c1706db77c4b1be`
- `outputs/landscapes/cell-1-nx128-s4`
  - `v21_root_manifest_v1.json` sha256: `26f22d9e433d3321c13e68af8b8d2d288dbfdc44813293d521f504f3bf658c76`

### Next Session Entry Point

S5 target:
1. finalize Section-0 acceptance note with explicit mapping from S4 runtime evidence to each Section-0 acceptance bullet,
2. begin Phase-2/runner-consumer migration hardening sweep (remaining direct-path assumptions beyond section6c),
3. stage first dt-collapse envelope replay on `v21` using r6 cadence lock (`domain-adapt-interval=3`) and emit packet-local dip-window check artifacts,
4. add packet-local numeric ablation confirmation for `spark_proxy_direct_force_scale=0.0` (inspect a same-step forcing witness surface and verify zero-valued direct-force contribution, not provenance-only).

---

## Session S5 - Numeric Same-Step Forcing Witness Lock (CUDA Packet Ablation) (2026-03-09)

### Goal

Tighten the S4 ablation claim by proving a packet-local numeric witness of same-step direct spark forcing:
1. add runtime witness surfaces for the direct-force delta term,
2. verify on real CUDA packets that `spark_proxy_direct_force_scale=0.0` yields zero-valued witness statistics,
3. preserve explore-only semantics and Paper-20 compatibility surfaces.

### Changed Files

- `simulations/active/simulation-v21-cuda.py` (added direct-force witness metrics on `post_core_pre_closure` + `run_summary` aggregation)
- `experiments/scripts/v21_guardrails.py` (added `assert_direct_force_ablation_numeric_witness`)
- `tests/test_v21_pre_coding_guardrails_smoke.py` (added numeric witness smoke)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (marked completed items in sections 0, 2, and 3 where evidence exists)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (S5 trace entry)
- output roots:
  - `outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1`
  - `outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1`

### Exact Commands

1. `git status --short`
2. `rg -n "SPARK_PROXY_DIRECT_FORCE_SCALE|Vprime_with_sparks_and_identity|post_core_pre_closure|run_summary|spark_proxy_direct_force" simulations/active/simulation-v21-cuda.py`
3. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1500,1605p'`
4. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1825,1915p'`
5. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '3650,3815p'`
6. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '4310,4515p'`
7. `rg -n "homeostat_.*_hist|_hist = \[\]|post_core_pre_closure|def on_readback_hook|hook_name|hook_missing_steps|READBACK_" simulations/active/simulation-v21-cuda.py`
8. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '3300,3655p'`
9. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '3810,4310p'`
10. `nl -ba tests/test_v21_pre_coding_guardrails_smoke.py | sed -n '1,260p'`
11. `nl -ba experiments/scripts/v21_guardrails.py | sed -n '1,360p'`
12. `nl -ba experiments/papers/21A-Sparks-ImplementationChecklist.md | sed -n '1,320p'`
13. `tail -n 260 experiments/papers/21D-Sparks-ExperimentationLog.md`
14. `rg -n "init-field|init_field|--init|spark_score|spark_pixels" simulations/active/simulation-v21-cuda.py`
15. `find outputs/v21-pre-coding-s4-direct-force-default-2026-03-09-r1 -maxdepth 3 -type f | sort`
16. `./venv/bin/python - <<'PY' ...` (inspect S4 hook-stage layout)
17. patch `simulations/active/simulation-v21-cuda.py` (direct-force witness fields + histories + summary aggregates)
18. patch `experiments/scripts/v21_guardrails.py` (numeric witness assertion)
19. patch `tests/test_v21_pre_coding_guardrails_smoke.py` (numeric witness smoke)
20. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v20_section6c_perturb_tranche.py tests/test_p18_manifest_simulator_lane.py tests/test_v20_pre_coding_guardrails_smoke.py`
21. patch `tests/test_v21_pre_coding_guardrails_smoke.py` (fixture add: `spark_proxy_direct_force_scale`)
22. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v20_section6c_perturb_tranche.py tests/test_p18_manifest_simulator_lane.py tests/test_v20_pre_coding_guardrails_smoke.py`
23. `mkdir -p outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1 outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1`
24. CUDA run (default direct force):
   - `RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1/hooks CUDA_VISIBLE_DEVICES=0 ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 40 --nx 128 --ny 128 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 200 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3 --homeostat-mode off --init-mode field --init-field outputs/landscapes/cell-1-nx128-s4/init_field.npz --init-field-key C0 --init-flux-hints off > outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1/run.log 2>&1; tail -n 80 outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1/run.log`
25. CUDA run (zero-scale ablation):
   - `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0 RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1/hooks CUDA_VISIBLE_DEVICES=0 ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 40 --nx 128 --ny 128 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 200 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3 --homeostat-mode off --init-mode field --init-field outputs/landscapes/cell-1-nx128-s4/init_field.npz --init-field-key C0 --init-flux-hints off > outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1/run.log 2>&1; tail -n 80 outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1/run.log`
26. `./venv/bin/python - <<'PY' ...` (extract run_summary + per-step witness counts for both S5 roots, invoke `assert_direct_force_ablation_numeric_witness`)
27. `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for both S5 roots)
28. `sha256sum outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1/v21_root_manifest_v1.json`
29. `find outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1 -maxdepth 2 -type f | sort`
30. `find outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1 -maxdepth 2 -type f | sort`
31. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v20_section6c_perturb_tranche.py tests/test_p18_manifest_simulator_lane.py tests/test_v20_pre_coding_guardrails_smoke.py`

### Key Outcomes

1. Runtime numeric witness surface added for same-step direct forcing:
- stage-level (`post_core_pre_closure`):
  - `spark_proxy_direct_force_l1`
  - `spark_proxy_direct_force_abs_max`
- run-summary aggregates:
  - `spark_proxy_direct_force_l1_mean`
  - `spark_proxy_direct_force_l1_p95`
  - `spark_proxy_direct_force_abs_max_mean`
  - `spark_proxy_direct_force_abs_max_p95`
  - `spark_proxy_direct_force_step_witness_stage="post_core_pre_closure"`

2. Real CUDA packet numeric confirmation (same seed/init field, 40 steps):
- default root (`scale=0.05`):
  - `spark_proxy_direct_force_l1_mean = 0.002054928755387664`
  - `spark_proxy_direct_force_l1_p95 = 0.003982383687980473`
  - `spark_proxy_direct_force_abs_max_mean = 0.04562115371227264`
  - per-step non-zero witness count: `40/40`
- ablation root (`scale=0.0`):
  - `spark_proxy_direct_force_l1_mean = 0.0`
  - `spark_proxy_direct_force_l1_p95 = 0.0`
  - `spark_proxy_direct_force_abs_max_mean = 0.0`
  - `spark_proxy_direct_force_abs_max_p95 = 0.0`
  - per-step non-zero witness count: `0/40`

3. Guardrail coverage extended:
- `assert_direct_force_ablation_numeric_witness` enforces key presence, witness stage lock, non-negativity, and zero-scale zero-witness fail-closed behavior.
- corresponding smoke test added and passing.

4. Regression packet remains green after witness addition:
- `tests/test_v21_pre_coding_guardrails_smoke.py`
- `tests/test_v20_section6c_perturb_tranche.py`
- `tests/test_p18_manifest_simulator_lane.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- result: `39 passed`.

5. Scope interpretation remains unchanged:
- S5 strengthens control-surface correctness and compatibility evidence only;
- it does not assert phenomenological equivalence to `v19`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Fixture contract miss on first test packet:
- Attempt: ran updated pytest packet immediately after adding witness assertion.
- Failure: `test_v21_direct_force_numeric_witness_smoke` failed because synthetic `run_summary` fixture missed `spark_proxy_direct_force_scale`.
- Reversal: patched fixture to include the missing key and reran tests.
- Outcome: packet passed (`39 passed`).

### Persistent Artifact Evidence Paths

1. Default witness root:
- `outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1`
- `outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1/hooks/simulation-v21-cuda-seed-1-1773049511-66179.jsonl`
- `outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1/v21_root_manifest_v1.json`

2. Zero-scale witness root:
- `outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1`
- `outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1/hooks/simulation-v21-cuda-seed-1-1773049531-66526.jsonl`
- `outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1/v21_root_manifest_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- preserved (`sim_family=v21`, script provenance unchanged, CUDA packet roots identity-distinct).
2. Semantic boundary:
- preserved (numeric witness names remain simulator/control-surface language, no Level-C promotion wording).
3. Migration hygiene:
- compatibility surfaces retained; no claim-lane policy/threshold bundle mutation.
4. Spark semantics distinction:
- maintained across metadata, summaries, and new witness fields (proxy/control semantics only).

### Branch State Lock

Workspace lock snapshot at S5 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Produced output roots + manifests:
- `outputs/v21-pre-coding-s5-direct-force-witness-default-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `de1ad13f0f2a9c37e60bee11445f36fe125baf2e1f1e89323d4543620ee06d39`
- `outputs/v21-pre-coding-s5-direct-force-witness-zero-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `356bf1c546f4201fd7167225ef003a5e68e929b6b1b4efebf95d03660eeaf229`

### Next Session Entry Point

S6 target:
1. finish Section-0 acceptance lock by explicitly mapping each acceptance bullet to concrete evidence paths,
2. continue Phase-2 runner/consumer hardening audit for remaining direct path assumptions,
3. start controlled v21 dt-collapse envelope replay with r6 cadence lock (`domain-adapt-interval=3`) and dip-window checks.

---

## Session S6 - Section-0 Seal + First Controlled v21 dt-Collapse Carryover Replay (2026-03-09)

### Goal

Execute S6 in two parts:
1. Seal `21A` Section-0 acceptance mapping with explicit evidence links to S3/S4/S5.
2. Begin first controlled science-side replay on `v21` under locked r6 cadence (`domain-adapt-interval=3`) and emit packet-local dip-window artifacts as consumer-path + phenomenology carryover checks (non-promoting).

### Changed Files

- `experiments/papers/21D-Sparks-ExperimentationLog.md` (S6 trace entry)
- output roots:
  - `outputs/v21-section0-seal-2026-03-09-r1`
  - `outputs/v21-homeostat-on-dt-check-2026-03-09-r1`
  - `outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r1`
  - `outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r1`
  - `outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r1`
  - `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1`

### Exact Commands

1. `rg -n "dt-collapse|dip window|dip-window|post_core_pre_closure\.dt|A_active|domain-adapt-interval|routeb|window-stability|cell1|cell4" experiments/scripts experiments/papers tests simulations/active | sed -n '1,240p'`
2. `ls -1 experiments/scripts | rg 'v20|dt|collapse|route|window|section9|section10|readback' | sort`
3. `find outputs -maxdepth 2 -type d | rg 'v20-gic-dt-collapse|v21-pre-coding|landscapes' | sort`
4. `find outputs/v20-homeostat-on-dt-check-2026-03-06-r6 -maxdepth 4 -type f | sort`
5. `sed -n '1,240p' outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell1/run.log`
6. `sed -n '1,240p' outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell4/run.log`
7. `cat outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell1/telemetry/homeostat_config.json`
8. `sed -n '1,320p' outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
9. `mkdir -p outputs/v21-section0-seal-2026-03-09-r1/reports`
10. `./venv/bin/python - <<'PY' ...` (first Section-0 seal attempt; failed due wrong run_summary path)
11. `find outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1 -maxdepth 5 -type f | sort | sed -n '1,240p'`
12. `sed -n '1,320p' outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/s42_readback_persistence_summary_v1.json`
13. `sed -n '1,260p' outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/matrix_spec.json`
14. `sed -n '1,260p' outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/RB_on/seed-1/manifest.json`
15. `./venv/bin/python - <<'PY' ...` (write `section0_acceptance_seal_v1.json` + `.md`)
16. `mkdir -p outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry`
17. controlled CUDA replay:
   - `CUDA_VISIBLE_DEVICES=0 RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry /usr/bin/time -f 'wall_seconds=%e' ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 700 --nx 512 --ny 512 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 700 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3 --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE --homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02 --homeostat-source-shape mask_high --homeostat-source-balance global --identity-cap-fraction 0.25 --identity-birth-gate-fraction 0.9 --metric-blend 0.05 --detk-min 1e-6 --eig-min 1e-6 --k-iso-eps 0.001 --init-mode field --init-field outputs/landscapes/cell-1-nx512/init_field.npz --init-field-key C0 --init-flux-hints off > outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log 2>&1; tail -n 120 outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log`
18. dip window lens:
   - `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log --s0 500 --s1 600 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r1`
19. control window lens:
   - `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log --s0 300 --s1 400 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r1`
20. shift window lens:
   - `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log --s0 600 --s1 700 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r1`
21. `sed -n '1,260p' outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r1/reports/dt_collapse_summary_v1.json`
22. `sed -n '1,260p' outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r1/reports/dt_collapse_summary_v1.json`
23. `sed -n '1,260p' outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r1/reports/dt_collapse_summary_v1.json`
24. `mkdir -p outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1/reports && ./venv/bin/python - <<'PY' ...` (write `v21_dt_collapse_cell1_carryover_check_v1.json` + `.md`)
25. `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for all S6 roots)
26. `sha256sum outputs/v21-section0-seal-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-homeostat-on-dt-check-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1/v21_root_manifest_v1.json`
27. `find outputs/v21-homeostat-on-dt-check-2026-03-09-r1 -maxdepth 3 -type f | sort`
28. `find outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1 -maxdepth 3 -type f | sort`
29. `sed -n '1,320p' outputs/v21-section0-seal-2026-03-09-r1/reports/section0_acceptance_seal_v1.json`
30. `sed -n '1,320p' outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell1_carryover_check_v1.json`

### Key Outcomes

Part 1 - Section-0 seal:
1. Produced explicit acceptance mapping artifact:
- `outputs/v21-section0-seal-2026-03-09-r1/reports/section0_acceptance_seal_v1.json`
- maps each Section-0 acceptance criterion to:
  - S3 guardrail test evidence,
  - S4 consumer/runtime evidence,
  - S5 numeric witness evidence.
2. Section-0 acceptance criteria mapped as `pass`:
- metadata separability by provenance (`v21` identity tuple + script provenance),
- non-passability as `v19` (identity tuple + semantic provenance + direct-force witness honesty).
3. Explicitly recorded non-sealed open item:
- Section-0 checkbox: default cross-family compare block remains open (not claimed sealed in S6 Part 1).

Part 2 - first controlled science-side replay on `v21` (cell1):
1. Ran one controlled CUDA packet with locked r6 envelope and cadence:
- `domain-adapt-interval=3`,
- `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`,
- `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`,
- `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`,
- `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`.
2. Replay packet status:
- CUDA confirmed (`Using device: cuda`),
- authoritative hook stream emitted (`post_core_pre_closure.dt` available),
- wall time: `43.78s`.
3. Emitted explicit dip-window artifacts (consumer path reused: `v20_dt_collapse_lens.py`) for cell1 prereg windows:
- dip `[500,600]`, control `[300,400]`, shift `[600,700]`.
4. Carryover results from v21 packet:
- dip window: `first_dip_step=549`, `duration=6`, `dt_dip_detected=true`, ratio `12.056138515447504`,
- control window: `first_dip_step=null`, `dt_dip_detected=false`, ratio `1.0`,
- shift window: `first_dip_step=null`, `dt_dip_detected=false`, ratio `9.772314230580843`.
5. Carryover check artifact verdict:
- `carryover_consistent_cell1` with `all_pass=true` in hard checks.
6. Scope framing lock:
- S6 establishes consumer-path and phenomenology carryover under explore semantics,
- not formal spark/tension promotion.
- This is still not a claim of full phenomenological equivalence of `v21` to `v19` across all envelopes.

### Failed Attempt / Reversal (Mandatory Trace)

1. Section-0 seal artifact first attempt path mismatch:
- Attempt: build seal using non-existent S4 path `.../run_summary.json`.
- Failure: `FileNotFoundError`.
- Reversal: switched to existing S4 artifacts (`RB_on/seed-1/manifest.json`, `matrix_spec.json`, `s42_readback_persistence_summary_v1.json`) and regenerated the seal.
- Outcome: Part-1 artifact generation succeeded.

### Persistent Artifact Evidence Paths

1. Section-0 seal:
- `outputs/v21-section0-seal-2026-03-09-r1/reports/section0_acceptance_seal_v1.json`
- `outputs/v21-section0-seal-2026-03-09-r1/reports/section0_acceptance_seal_v1.md`

2. Controlled replay packet:
- `outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log`
- `outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry/simulation-v21-cuda-seed-1-1773050249-72926.jsonl`

3. Dip-window artifacts:
- `outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r1/reports/dt_collapse_summary_v1.json`

4. Carryover check artifact:
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell1_carryover_check_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell1_carryover_check_v1.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- preserved (`sim_script=simulation-v21-cuda.py`, v21-only replay root naming/provenance).
2. Semantic boundary:
- preserved; outputs are framed as simulator-side carryover checks only (non-promoting, no Level-C language).
3. Migration hygiene:
- reused Paper-20 consumer/lens machinery without mutating historical `v20` artifacts.
4. Cadence lock:
- preserved (`domain-adapt-interval=3`) with domain/homeostat envelope matched to r6-known branch.

### Branch State Lock

Workspace lock snapshot at S6 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Produced output roots + manifests:
- `outputs/v21-section0-seal-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `af7798adda09ea26100f0f0b15f9c98583e0bae975c65fb91ada034a4be609b0`
- `outputs/v21-homeostat-on-dt-check-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `444040f1566afe2c0fc3cb1ff04879861a84a064f1a7a63da93df847f9920c01`
- `outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `dee4c68f81f0a8d74fdbe64d94b1c20cbb487680ca4a0705d7b180e8d6985103`
- `outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `366e63edf0f2d37f602c9d46a0fcbe530fa59f4ff656fc24d8387e5aa7ff4395`
- `outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `21f527c3b1c99a912bf429f994fa80e99f668bb455930a22ddc40482105a00e5`
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `e738deab1a07eacbdd9c9518d949ef59d0c0c2f8b902a4c6b7dad101562d8129`

### Next Session Entry Point

S7 target:
1. extend controlled replay to `cell4` under the same locked r6 envelope,
2. emit cell4 dip/control/shift artifacts and a paired cell1+cell4 carryover report,
3. run selected Paper-20 dt-collapse context/coupling consumers on the v21 packet set to validate non-gating, non-promotion compatibility at pair level.

---

## Session S6R - Source Label Normalization + Shift Interpretation Clarification (2026-03-09)

### Goal

Apply post-S6 clarity corrections without changing scientific payload:
1. normalize dt source labeling to explicit `hook_stream` on carryover windows,
2. explicitly document shift-window interpretation (high ratio with no dip event is expected and non-problematic),
3. run deterministic rerun projection diff (`r1` vs `r2`) and report semantic diff/no-diff explicitly.

### Changed Files

- `experiments/papers/21D-Sparks-ExperimentationLog.md` (S6R trace entry)
- output roots:
  - `outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2`
  - `outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2`
  - `outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2`
  - `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2`

### Exact Commands

1. `mkdir -p outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2 outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2 outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2 outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2`
2. `rg -n "^\[TELEMETRY\] hook_stream=" outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/run.log`
3. `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry/simulation-v21-cuda-seed-1-1773050249-72926.jsonl --s0 500 --s1 600 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2`
4. `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry/simulation-v21-cuda-seed-1-1773050249-72926.jsonl --s0 300 --s1 400 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2`
5. `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry/simulation-v21-cuda-seed-1-1773050249-72926.jsonl --s0 600 --s1 700 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2`
6. `./venv/bin/python - <<'PY' ...` (regenerate carryover artifact with explicit shift note + scope guard + rerun projection diff report)
7. `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for all r2 roots)
8. `sed -n '1,320p' outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/reports/v21_dt_collapse_cell1_carryover_check_v1.json`
9. `sed -n '1,260p' outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/reports/v21_dt_collapse_cell1_carryover_check_v1.md`
10. `sed -n '1,320p' outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/reports/v21_dt_collapse_cell1_rerun_projection_diff_v1.json`
11. `sha256sum outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/v21_root_manifest_v1.json`
12. `find outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2 -maxdepth 3 -type f | sort`

### Key Outcomes

1. Source labeling normalization completed:
- all three window summaries now report `source_kind="hook_stream"` (explicit authoritative stream),
- carryover `window_results.*.source_kind` now also uses `hook_stream` consistently.

2. Shift-window interpretation clarified in human-facing report:
- markdown now explicitly states: large ratio with `dt_dip_detected=false` and `duration=0` is expected because detector is not ratio-only.

3. Scope non-generalization wording reinforced:
- carryover artifact now includes explicit packet-local/envelope-local scope guard and non-promotion note.

4. Deterministic rerun comparison (`r1` -> `r2`) reported explicitly:
- semantic projection fields (`dt_collapse_ratio_baseline_over_min`, `first_dip_step`, `duration_below_threshold_steps`, `dt_fraction_below_0p8_baseline`, `candidate_class_counts`) are unchanged across all three windows,
- `semantic_projection_all_same = true`,
- only source wiring labels changed (`hook_stream_from_run_log` -> `hook_stream`, `source_run_log_path` present -> null).

### Failed Attempt / Reversal (Mandatory Trace)

1. No failed execution requiring reversal in S6R.

### Persistent Artifact Evidence Paths

1. Label-normalized window artifacts:
- `outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2/reports/dt_collapse_summary_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2/reports/dt_collapse_summary_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2/reports/dt_collapse_summary_v1.json`

2. Updated carryover report:
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/reports/v21_dt_collapse_cell1_carryover_check_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/reports/v21_dt_collapse_cell1_carryover_check_v1.md`

3. Rerun projection diff:
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2/reports/v21_dt_collapse_cell1_rerun_projection_diff_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity boundary:
- preserved; no simulator-family identity mutation.
2. Semantic boundary:
- preserved; updates are clarity/label normalization only, still non-promoting.
3. Migration hygiene:
- no historical `v20` artifact rewrite; rerun outputs emitted to new immutable `r2` roots.

### Branch State Lock

Workspace lock snapshot at S6R close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Produced output roots + manifests:
- `outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2`
  - `v21_root_manifest_v1.json` sha256: `9e163e4952c7c5f3b2510b91da43ac3f9d50bf46de9106f5bf06059d91073ff4`
- `outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2`
  - `v21_root_manifest_v1.json` sha256: `203bef35c6f45e58b1c031e6d529ee4b9b8614c921d9e911004ca0059633cbb9`
- `outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2`
  - `v21_root_manifest_v1.json` sha256: `f9b9413ab68424768a16ff5c1b87a4e849a87a20f6a9df41ffdc6b2e55d3ee2e`
- `outputs/v21-gic-dt-collapse-r6-cell1-carryover-check-2026-03-09-r2`
  - `v21_root_manifest_v1.json` sha256: `ce980cd9ec8ba99dd0d40bd8b0959576bced9763b5fbcec9f63fc207fef1c261`

### Next Session Entry Point

S7 target remains:
1. extend controlled replay to `cell4` under locked r6 envelope,
2. emit `cell4` dip/control/shift artifacts,
3. build paired cell1+cell4 carryover summary using the label-normalized (`hook_stream`) convention.

## Session S7 - Cell4 Carryover + Route-B Pair Consumers on v21 (2026-03-09)

### Goal

Close S7 by extending the locked-r6 carryover replay from cell1 to cell4, then proving Paper-20 consumer compatibility on real v21 Route-B packet outputs (evaluability, local window stability, meta synthesis, confidence, and context ingestion witness) with deterministic root manifests.

Explicit scope lock carried forward:
- S7 proves compatibility and control-surface correctness, not phenomenological equivalence to `v19`.

### Changed Files

- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (S7-completed checkboxes marked)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this S7 entry)
- new/updated S7 output roots under `outputs/` (listed below)

### Exact Commands

1. `./venv/bin/python - <<'PY' ...` (generate)
   - `outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell4_carryover_check_v1.json`
   - `outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell4_carryover_check_v1.md`
   - `outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_paired_carryover_check_v1.json`
   - `outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_paired_carryover_check_v1.md`
   - `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
   - `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.md`

2. `set -euo pipefail; ... for off in -20 -10 0 10 20; do ./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range ... --hook-stream ... --out-dir outputs/v21-gic-dt-collapse-r6-cell{1,4}-{dip,control,shift}-<s0>-<s1>-2026-03-09-r1; done`
   - generated 30 neighborhood window summaries/rows from authoritative hook streams.

3. `./venv/bin/python - <<'PY' ...` (build Route-B local window stability report)
   - `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/reports/dt_collapse_routeb_window_stability_v1.json`
   - `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/reports/dt_collapse_routeb_window_stability_v1.md`

4. `./venv/bin/python - <<'PY' ...` (regenerate Route-B evaluability report with corrected `source_path_hash_sha256` based on actual hook stream files)
   - rewrote:
     - `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
     - `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.md`

5. `./venv/bin/python experiments/scripts/v20_dt_collapse_confidence_layer.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/reports/dt_collapse_routeb_window_stability_v1.json --bootstrap-resamples 4000 --permutation-resamples 4000 --random-seed 20260309 --out-dir outputs/v21-gic-dt-collapse-confidence-2026-03-09-r1`

6. `./venv/bin/python experiments/scripts/v20_dt_collapse_meta_synthesis.py build-report --legacy-s89-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --legacy-s93e-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/reports/dt_collapse_routeb_window_stability_v1.json --out-dir outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r1`

7. `./venv/bin/python - <<'PY' ...` (context consumer witness via `v20_dt_collapse_context.build_context_index`)
   - `outputs/v21-gic-dt-collapse-context-2026-03-09-r1/reports/dt_collapse_context_index_witness_v1.json`
   - `outputs/v21-gic-dt-collapse-context-2026-03-09-r1/reports/dt_collapse_context_index_witness_v1.md`

8. `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` across all S7 roots)
   - manifests written for 41 roots total.

9. `./venv/bin/python - <<'PY' ...` (build S7 manifest index)
   - `outputs/v21-gic-dt-collapse-s7-manifest-index-2026-03-09-r1/reports/v21_s7_manifest_index_v1.json`
   - `outputs/v21-gic-dt-collapse-s7-manifest-index-2026-03-09-r1/reports/v21_s7_manifest_index_v1.md`
   - + root manifest/hash index for the index root itself.

10. Verification reads/checks:
- `sed -n '1,280p' outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell4_carryover_check_v1.json`
- `sed -n '1,260p' outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_paired_carryover_check_v1.json`
- `sed -n '1,280p' outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `sed -n '1,320p' outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/reports/dt_collapse_routeb_window_stability_v1.json`
- `sed -n '1,260p' outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r1/reports/dt_collapse_meta_synthesis_v1.json`
- `sed -n '1,260p' outputs/v21-gic-dt-collapse-confidence-2026-03-09-r1/reports/dt_collapse_confidence_layer_v1.json`
- `sed -n '1,260p' outputs/v21-gic-dt-collapse-context-2026-03-09-r1/reports/dt_collapse_context_index_witness_v1.json`
- `sha256sum outputs/v21-gic-dt-collapse-s7-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-homeostat-on-dt-check-2026-03-09-r2/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-confidence-2026-03-09-r1/v21_root_manifest_v1.json outputs/v21-gic-dt-collapse-context-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Cell4 carryover lock passed on v21 packet:
- dip `[400,500]`: `first_dip_step=429`, `duration=7`, `dt_dip_detected=true`, ratio `8.688166141492118`.
- control `[250,350]`: no dip, ratio `0.9999999999999997`.
- shift `[500,600]`: no dip, ratio `5.573808352141102`.
- hard checks: all pass.

2. Paired carryover (cell1+cell4) passed:
- four pair axes all `informative_axis=true`.
- scope/semantic lock carried in payload and markdown:
  - compatibility + control-surface correctness,
  - no phenomenological-equivalence claim,
  - non-promoting semantics.

3. Route-B evaluability and local window stability built from real v21 packet outputs:
- evaluability `key_findings` all positive (`cell1_routeb_informative=true`, `cell4_routeb_informative=true`, `timeshift_falsification_pass=true`).
- local neighborhood stability (`offsets=[-20,-10,0,10,20]`) passed:
  - dip families positive across offsets,
  - control/shift families negative across offsets,
  - `routeb_local_window_stability_pass=true`.

4. Paper-20 consumer compatibility on v21 reports confirmed:
- S103 confidence layer consumer succeeded:
  - `computed_pair_count=4`, `all_pairs_positive_mean_diff=true`.
  - one row intentionally `indeterminate` (`cell1_dip_vs_shift`) under descriptive CI/permutation criteria; preserved as non-promoting watch signal.
- S102 meta synthesis consumer succeeded:
  - `cross_branch_transition_hard_check_pass=true`.
- context ingestion witness succeeded via `v20_dt_collapse_context.build_context_index`:
  - `computed_rows_present_hard_check_pass=true`.

5. Deterministic discipline:
- manifests written for all S7 roots (41 total),
- dedicated S7 manifest index emitted with per-root manifest hashes.

6. Policy/threshold governance:
- no threshold/policy-id mutation in this session.
- all new ids are additive `v21_*` report policy ids for explore artifacts only.

### Failed Attempt / Reversal (Mandatory Trace)

1. Meta synthesis run first failed due wrong S89 hypothesis path.
- Failed command used:
  - `--legacy-s89-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-collapse-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- Failure:
  - `FileNotFoundError` (`.../dt_collapse_hypothesis_assessment_v1.json` absent in that root).
- Reversal:
  - switched to correct path:
    - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- Outcome:
  - meta synthesis rerun succeeded in immutable root `outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r1`.

### Persistent Artifact Evidence Paths

Primary S7 artifacts:
1. Cell4 controlled replay packet:
- `outputs/v21-homeostat-on-dt-check-2026-03-09-r2/cell4/run.log`
- `outputs/v21-homeostat-on-dt-check-2026-03-09-r2/cell4/telemetry/simulation-v21-cuda-seed-1-1773051407-82838.jsonl`

2. Cell4 carryover:
- `outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell4_carryover_check_v1.json`
- `outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_cell4_carryover_check_v1.md`

3. Paired carryover:
- `outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_paired_carryover_check_v1.json`
- `outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/reports/v21_dt_collapse_paired_carryover_check_v1.md`

4. Route-B reports:
- `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/reports/dt_collapse_routeb_window_stability_v1.json`

5. Consumer outputs on v21 reports:
- `outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r1/reports/dt_collapse_meta_synthesis_v1.json`
- `outputs/v21-gic-dt-collapse-confidence-2026-03-09-r1/reports/dt_collapse_confidence_layer_v1.json`
- `outputs/v21-gic-dt-collapse-context-2026-03-09-r1/reports/dt_collapse_context_index_witness_v1.json`

6. Neighborhood window packet roots (30 total; all with manifests):
- pattern: `outputs/v21-gic-dt-collapse-r6-cell{1,4}-{dip,control,shift}-<s0>-<s1>-2026-03-09-r1`

7. S7 manifest index:
- `outputs/v21-gic-dt-collapse-s7-manifest-index-2026-03-09-r1/reports/v21_s7_manifest_index_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Summary-surface semantic lock:
- all new human-facing S7 markdown/json artifacts carry explicit non-promotion scope wording and the S7 scope sentence.

2. Three-level spark semantics distinction:
- maintained in S7 helper/report payloads via explicit `spark_semantics_lock` fields where Route-B reports are emitted.

3. Direct-force ablatability integrity:
- no new forcing-path mutation introduced; S5 numeric witness remains authoritative for zero-force runtime delta witness.

4. Wrapper-name vs family-name drift:
- provenance remains source of truth (`sim_script=simulation-v21-cuda.py` on packet source); no filename-based family inference introduced.

5. Performance interpretation:
- S7 adds consumer-path compatibility evidence only; no new performance policy threshold set.

### Branch State Lock

Workspace lock snapshot at S7 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. S7 manifest index:
- `outputs/v21-gic-dt-collapse-s7-manifest-index-2026-03-09-r1`
  - `v21_root_manifest_v1.json` sha256: `3abfcc1cb4caf54ac6ffb676ae86088ef10887c54dab9b8d906bec811a07e148`
  - indexed roots: `41`
4. Key root manifest hashes:
- `outputs/v21-homeostat-on-dt-check-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `2d31aa40eed432a41fa98c59ad8e425e14b9948b5dd47b81a2fd064ea429fb07`
- `outputs/v21-gic-dt-collapse-r6-cell4-carryover-check-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0f04bd801cd56615ff68e25338292299d64728579c8af6c75424d42b0c4da80e`
- `outputs/v21-gic-dt-collapse-r6-paired-carryover-check-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `1982ee8d1b86ad7baade4f5cf1e5b709541ec4f1483d680e8a04dc9a52d65570`
- `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `a3f5066f9f06a1fa2c741029c612b4329062761eb2d9fff9114d1af30829b43a`
- `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `798b431c22eca90a1bbb02a284ea72e75f3d9ddb01277e26c4fe9b1e0047a895`
- `outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0b08207daf5c92d34a0060e9c3b2a05f264b3db9407eeb3c529e1c61854cac4e`
- `outputs/v21-gic-dt-collapse-confidence-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `d6fed34a46594f101ca9df05e3ed42cf574844a3dbc014d30a94174fcdfc9d2b`
- `outputs/v21-gic-dt-collapse-context-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `a143c2d4cd19b3d54f33ecbf5ff389a36868974008bc70b76302619abfa33029`

### Next Session Entry Point

S8 candidate focus:
1. tighten context-ingestion witness shape to avoid non-cell derived keys in `by_cell` (cosmetic compatibility hardening),
2. decide whether to promote S7 Route-B evaluability/stability builders from ad-hoc heredoc to versioned script entrypoints,
3. continue Paper-20 consumer-path checks toward Section-7/Section-9 synthesis integration on v21 packets.

## Session S8 - Cleanup/Promotions + Section-1 Contract Gate (2026-03-09)

### Goal

1. Complete S8 cleanup/promotions:
- promote S7 ad-hoc Route-B builders into versioned scripts,
- tighten context-index shaping to keep only canonical `cellN` keys.
2. Implement Section-1 (Artifact Compatibility Contract) on proven packet/report surfaces:
- publish explicit contract artifact,
- run explicit compatibility gate over real v21 hook streams + consumer reports.

Scope lock:
- compatibility/control-surface correctness only,
- not a claim of phenomenological equivalence to `v19`.

### Changed Files

Code/tests/docs:
- `experiments/scripts/v20_dt_collapse_context.py`
- `tests/test_v20_dt_collapse_context.py`
- `experiments/scripts/v21_dt_collapse_routeb_evaluability.py` (new)
- `experiments/scripts/v21_dt_collapse_routeb_window_stability.py` (new)
- `experiments/scripts/v21_section1_compat_contract.py` (new)
- `tests/test_v21_dt_collapse_routeb_reports.py` (new)
- `tests/test_v21_section1_compat_contract.py` (new)
- `experiments/papers/21B-v21-ExploreCompatibilityContract.md` (new)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (Section-1 items checked)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read/inspect context and guardrail surfaces:
- `sed -n '1,320p' tests/test_v20_dt_collapse_context.py`
- `sed -n '1,300p' experiments/scripts/v20_dt_collapse_context.py`
- `sed -n '1,320p' tests/test_v21_pre_coding_guardrails_smoke.py`

2. Targeted tests after code additions:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v20_dt_collapse_context.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section1_compat_contract.py tests/test_v21_pre_coding_guardrails_smoke.py`

3. Promoted Route-B evaluability script run:
- `./venv/bin/python experiments/scripts/v21_dt_collapse_routeb_evaluability.py build-report --cell1-dip-summary outputs/v21-gic-dt-collapse-r6-cell1-500-600-2026-03-09-r2/reports/dt_collapse_summary_v1.json --cell1-control-summary outputs/v21-gic-dt-collapse-r6-cell1-300-400-2026-03-09-r2/reports/dt_collapse_summary_v1.json --cell1-shift-summary outputs/v21-gic-dt-collapse-r6-cell1-600-700-2026-03-09-r2/reports/dt_collapse_summary_v1.json --cell4-dip-summary outputs/v21-gic-dt-collapse-r6-cell4-400-500-2026-03-09-r1/reports/dt_collapse_summary_v1.json --cell4-control-summary outputs/v21-gic-dt-collapse-r6-cell4-250-350-2026-03-09-r1/reports/dt_collapse_summary_v1.json --cell4-shift-summary outputs/v21-gic-dt-collapse-r6-cell4-500-600-2026-03-09-r1/reports/dt_collapse_summary_v1.json --out-dir outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2`

4. Promoted Route-B window-stability script runs:
- initial (produced `r2`, then reversed due offset duplication issue)
- corrected rerun:
  - `./venv/bin/python experiments/scripts/v21_dt_collapse_routeb_window_stability.py build-report [30x --summary ...] --out-dir outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3`

5. Consumer reruns on promoted reports:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_confidence_layer.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --bootstrap-resamples 4000 --permutation-resamples 4000 --random-seed 20260309 --out-dir outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3`
- `./venv/bin/python experiments/scripts/v20_dt_collapse_meta_synthesis.py build-report --legacy-s89-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --legacy-s93e-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --out-dir outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3`
- `./venv/bin/python - <<'PY' ...` (context witness build into `outputs/v21-gic-dt-collapse-context-2026-03-09-r3`)

6. Section-1 contract artifacts:
- `./venv/bin/python experiments/scripts/v21_section1_compat_contract.py emit-contract --out-dir outputs/v21-section1-compat-contract-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section1_compat_contract.py run-gate --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry/simulation-v21-cuda-seed-1-1773050249-72926.jsonl --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r2/cell4/telemetry/simulation-v21-cuda-seed-1-1773051407-82838.jsonl --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3/reports/dt_collapse_confidence_layer_v1.json --hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --context-witness-report outputs/v21-gic-dt-collapse-context-2026-03-09-r3/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/v21-section1-compat-gate-2026-03-09-r3`

7. Section-1 manifest/index lock generation:
- `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for final Section-1 roots)
- `./venv/bin/python - <<'PY' ...` (write `outputs/v21-section1-manifest-index-2026-03-09-r2/reports/v21_section1_manifest_index_v1.json`)

### Key Outcomes

S8 cleanup/promotions:
1. Context shaping fix:
- `v20_dt_collapse_context.build_context_index` now filters to canonical `cellN` keys only.
- on promoted packet set: context witness rows are now `['cell0', 'cell1', 'cell4']` (no synthetic keys from meta summary field names).

2. Route-B builder promotions completed:
- deterministic script entrypoints now exist:
  - `v21_dt_collapse_routeb_evaluability.py`
  - `v21_dt_collapse_routeb_window_stability.py`
- unit coverage added and passing.

Section-1 implementation:
3. Explicit contract published:
- `v21_explore_compatibility_contract_v1` emitted with:
  - required stage surfaces,
  - required run-summary key/type contract,
  - alias policy,
  - hook-stream semantics,
  - known non-goals,
  - explicit empty `contract_exceptions` list.

4. Explicit compatibility gate emitted over proven surfaces:
- `v21_explore_compatibility_gate_v1` (`r3`) hard checks all pass.
- packet-level checks passed on both hook streams:
  - required stages present,
  - required key/type checks pass,
  - `sim_family='v21'`, semantic provenance fields valid.
- routeb/stability shape checks pass,
- consumer context projection present and computed,
- context witness computed rows check passes.

5. Consumer flow against promoted surfaces (`r3`) is healthy:
- window stability pass: `true`,
- meta cross-branch transition hard check: `true`,
- confidence computed pair count: `4`.

6. Section-1 checklist state advanced:
- all Section-1 checkboxes marked complete in `21A` based on generated artifacts + gate evidence.

### Failed Attempt / Reversal (Mandatory Trace)

1. Route-B window-stability `r2` false-negative outcome due CLI offset duplication.
- Cause:
  - `argparse` `append` with list default duplicated expected offsets when explicit `--expected-offset` values were provided.
- Symptom:
  - `routeb_local_window_stability_pass=false` in `r2` despite correct rows.
- Reversal:
  - patched parser logic to default `None` + ordered de-dup in script,
  - reran to immutable corrected root:
    - `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3`
  - reran dependent consumer roots to `r3` (`confidence`, `meta`, `context`, `section1 gate`).

2. Two parallel race failures while building dependent artifacts.
- Cause:
  - parallel execution attempted reads before producer completion.
- Symptom:
  - `FileNotFoundError` on just-produced confidence/meta artifacts.
- Reversal:
  - reran context/gate sequentially; succeeded.

### Persistent Artifact Evidence Paths

Promoted S8 script outputs:
- `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json`

Consumer outputs on corrected promoted surfaces:
- `outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3/reports/dt_collapse_confidence_layer_v1.json`
- `outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3/reports/dt_collapse_meta_synthesis_v1.json`
- `outputs/v21-gic-dt-collapse-context-2026-03-09-r3/reports/dt_collapse_context_index_witness_v1.json`

Section-1 artifacts:
- contract:
  - `outputs/v21-section1-compat-contract-2026-03-09-r1/reports/v21_explore_compatibility_contract_v1.json`
- gate (final):
  - `outputs/v21-section1-compat-gate-2026-03-09-r3/reports/v21_explore_compatibility_gate_v1.json`

Section-1 manifest index (final):
- `outputs/v21-section1-manifest-index-2026-03-09-r2/reports/v21_section1_manifest_index_v1.json`

Doc artifact:
- `experiments/papers/21B-v21-ExploreCompatibilityContract.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Summary/report semantic lock:
- promoted scripts and contract/gate artifacts remain explicit non-promoting explore semantics.

2. Three-level spark distinction:
- preserved in promoted routeb/stability outputs via explicit `spark_semantics_lock` blocks.

3. Consumer compatibility drift watch:
- context ingestion now suppresses non-cell derived keys; consumer row keys are constrained to `cellN` forms.

4. Policy/threshold governance:
- no threshold changes in this session.
- new policy ids introduced and traced with rationale:
  - `v21_explore_compat_contract_v1` (Section-1 contract declaration),
  - `v21_explore_compatibility_gate_v1` (Section-1 compatibility gate).

### Branch State Lock

Workspace lock snapshot at S8 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Final Section-1 manifest index:
- `outputs/v21-section1-manifest-index-2026-03-09-r2`
  - `v21_root_manifest_v1.json` sha256: `b7f5bee9e0069767ce5e6cfc20b74d9fdfe07106ffab676670279a294e1f46a9`
  - indexed roots: `7`
4. Key final manifest hashes:
- `outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `04af53fd3f00900b69c26c43311f36728ff703a47b3a05cce84bcdb3879de3dd`
- `outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `60666932053e5a7784083fb434a5a1f07dd82645545a4b121078607dbbdee3ac`
- `outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `81be0518b3eb9848d97b68705e4a67f2fe68b10594aedd369c265bb8ccf43bd5`
- `outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `236f6af2cac81434a23d13c45efc64d47e1b955017253cc4cbe7c8bce59b5086`
- `outputs/v21-gic-dt-collapse-context-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `f0bb4ab2f5daf359525a899a7f3c175f8e9dcd33d7791956a2effc416c73b565`
- `outputs/v21-section1-compat-contract-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `9e483b25e49911e77de4b51c23f9f182b205589863db9ff3772d54635680291f`
- `outputs/v21-section1-compat-gate-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `89b4a6d9df3dd7df2250069ce32b5f1c1cbe5c1487b9780ca74f45df926d92b3`

### Next Session Entry Point

S9 target:
1. extend Section-7 consumer integration checks (output-hygiene compatibility policy for v21 manifests/doc note),
2. audit remaining `v20_*` direct simulator-path assumptions and close Section-2 checklist gaps,
3. keep Section-1 gate as reusable precondition for subsequent v21 migration work.

## Session S9 - Section-2 Closure + Section-7 Integration Hardening (2026-03-09)

### Goal

1. Close Section-2 migration patch gaps with explicit evidence:
- audit remaining `v20_*` entrypoints for simulator-path assumptions,
- resolve naming decision with a neutral `run_v21_*` wrapper,
- record naming debt and operator delta guidance.
2. Extend Section-7 integration checks:
- verify output-hygiene/manifest tooling on `v21` roots,
- verify Section-1/Section-6/Section-7 consumer compatibility over representative `v21` packet/report surfaces.
3. Apply new output root convention for this session:
- place new roots under `outputs/S9/...` to keep top-level `outputs/` less crowded.

### Changed Files

Code/tests/docs:
- `experiments/scripts/run_v21_readback_persistence_controls.py` (new)
- `tests/test_run_v21_readback_persistence_controls.py` (new)
- `experiments/scripts/v21_section2_runner_audit.py` (new)
- `tests/test_v21_section2_runner_audit.py` (new)
- `experiments/scripts/v21_output_hygiene.py` (new)
- `tests/test_v21_output_hygiene.py` (new)
- `experiments/scripts/v21_section7_consumer_compat.py` (new)
- `tests/test_v21_section7_consumer_compat.py` (new)
- `experiments/papers/21C-v21-OperatorDeltaNotes.md` (new)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (Section-2/Section-7 and naming-debt rows updated)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation tests (S9 additions + touched guards):
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_run_v21_readback_persistence_controls.py tests/test_v21_section2_runner_audit.py tests/test_v21_output_hygiene.py tests/test_v21_section7_consumer_compat.py tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v21_section1_compat_contract.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_dt_collapse_context.py`
- rerun after Section-7 checker fix:
  - `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section7_consumer_compat.py tests/test_v21_section2_runner_audit.py tests/test_v21_output_hygiene.py tests/test_run_v21_readback_persistence_controls.py`

2. Section-2 audit artifact:
- `./venv/bin/python experiments/scripts/v21_section2_runner_audit.py run-audit --out-dir outputs/S9/v21-section2-runner-audit-2026-03-09-r1`

3. Output-hygiene compatibility artifacts for `v21`:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py list --out-json outputs/S9/v21-output-hygiene-2026-03-09-r1/reports/v21_output_roots_inventory_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/v21-section1-compat-gate-2026-03-09-r3 --source experiments/papers/21B-v21-ExploreCompatibilityContract.md --artifact outputs/v21-section1-compat-gate-2026-03-09-r3/reports/v21_explore_compatibility_gate_v1.json --out outputs/S9/v21-output-hygiene-2026-03-09-r1/reports/v21_output_manifest_for_section1_gate_v1.json`

4. Section-1 consumer on representative `v21` packet root:
- `./venv/bin/python experiments/scripts/v20_section1_contracts.py inventory --summary-json outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1/s42_readback_persistence_summary_v1.json --out outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/reports/v20_section1_inventory_on_v21_packet_v1.json`

5. Section-7 consumer compatibility report (first attempt + corrected rerun):
- first attempt:
  - `./venv/bin/python experiments/scripts/v21_section7_consumer_compat.py build-report --section1-inventory-report outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/reports/v20_section1_inventory_on_v21_packet_v1.json --section2-runner-audit-report outputs/S9/v21-section2-runner-audit-2026-03-09-r1/reports/v21_section2_runner_audit_v1.json --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3/reports/dt_collapse_confidence_layer_v1.json --context-report outputs/v21-gic-dt-collapse-context-2026-03-09-r3/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/S9/v21-section7-consumer-compat-2026-03-09-r1`
- corrected rerun:
  - `./venv/bin/python experiments/scripts/v21_section7_consumer_compat.py build-report --section1-inventory-report outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/reports/v20_section1_inventory_on_v21_packet_v1.json --section2-runner-audit-report outputs/S9/v21-section2-runner-audit-2026-03-09-r1/reports/v21_section2_runner_audit_v1.json --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3/reports/dt_collapse_confidence_layer_v1.json --context-report outputs/v21-gic-dt-collapse-context-2026-03-09-r3/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/S9/v21-section7-consumer-compat-2026-03-09-r2`

6. Root manifest generation for all new S9 roots + S9 manifest index:
- `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for S9 roots, then emit `outputs/S9/v21-s9-manifest-index-2026-03-09-r1/reports/v21_s9_manifest_index_v1.json` + markdown + index-root manifest)

7. Verification reads:
- `./venv/bin/python - <<'PY' ...` (print key schema/hard-check fields from S9 reports)
- `sha256sum outputs/S9/v21-section2-runner-audit-2026-03-09-r1/v21_root_manifest_v1.json outputs/S9/v21-output-hygiene-2026-03-09-r1/v21_root_manifest_v1.json outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/v21_root_manifest_v1.json outputs/S9/v21-section7-consumer-compat-2026-03-09-r2/v21_root_manifest_v1.json outputs/S9/v21-s9-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

Section-2 closure:
1. Remaining `v20_*` simulator-path assumptions audited via `v21_section2_runner_audit_v1`:
- required entrypoints all exist,
- required entrypoints all parametric,
- `v20` blocking hardcoded path count = `0`.

2. Naming resolution implemented:
- new neutral wrapper: `run_v21_readback_persistence_controls.py` (defaults `--sim-script` to `simulation-v21-cuda.py`),
- legacy `run_v19_*` producer retained for compatibility with explicit `--sim-script` override policy.

3. Naming debt/operator guidance documented:
- `21C-v21-OperatorDeltaNotes.md` added with explicit usage rule and historical-doc boundary.

Section-7 hardening:
4. Output-hygiene/manifest compatibility proven on `v21` roots:
- inventory emitted (`v21_output_roots_inventory_v1`),
- `v21_output_manifest_v1` emitted for `outputs/v21-section1-compat-gate-2026-03-09-r3`.

5. Section-1/6/7 consumer compatibility report (`v21_section7_consumer_compatibility_v1`) passes on representative `v21` packet/report surfaces (`r2`):
- Section-1 inventory on `v21` packet: pass (`n_run_rows=1`, missing-required=`0`),
- Section-6 entrypoint parametric hard check: pass,
- Section-7 report checks (evaluability/stability/meta/confidence/context): pass,
- overall `all_pass=true` in corrected root `r2`.

6. Checklist state advanced:
- Section-2 open rows completed,
- Section-7 open rows completed,
- Priority section naming-debt nice-to-add completed.

### Failed Attempt / Reversal (Mandatory Trace)

1. First Section-7 consumer-compat run (`outputs/S9/v21-section7-consumer-compat-2026-03-09-r1`) returned `all_pass=false`.
- Cause:
  - checker expected context schema id `dt_collapse_context_index_witness_v1`,
  - observed canonical context schema was `v21_dt_collapse_context_index_witness_v1`.
- Reversal:
  - patched checker to accept both legacy and v21 schema ids,
  - updated unit test,
  - reran to immutable corrected root:
    - `outputs/S9/v21-section7-consumer-compat-2026-03-09-r2` (`all_pass=true`).

### Persistent Artifact Evidence Paths

S9 primary roots:
- `outputs/S9/v21-section2-runner-audit-2026-03-09-r1/reports/v21_section2_runner_audit_v1.json`
- `outputs/S9/v21-output-hygiene-2026-03-09-r1/reports/v21_output_roots_inventory_v1.json`
- `outputs/S9/v21-output-hygiene-2026-03-09-r1/reports/v21_output_manifest_for_section1_gate_v1.json`
- `outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/reports/v20_section1_inventory_on_v21_packet_v1.json`
- `outputs/S9/v21-section7-consumer-compat-2026-03-09-r2/reports/v21_section7_consumer_compatibility_v1.json`
- `outputs/S9/v21-s9-manifest-index-2026-03-09-r1/reports/v21_s9_manifest_index_v1.json`

S9 root manifest hashes:
- `outputs/S9/v21-section2-runner-audit-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `049d35813da4cbec13718f00bb001dbc58a36ec05c3043b926017f71258d75a3`
- `outputs/S9/v21-output-hygiene-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `e209037e9b5b1c1796cac22a533c233987bab980affdc313a23e2ba2959c1a83`
- `outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `57a6d34737e979b14ff1ce7efbfa53a77bfae58f143a97ac63051c2b917df0ed`
- `outputs/S9/v21-section7-consumer-compat-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `aac54585cc75ca0aebf26a886df79144bfa2bbb5b939636e5ecc45cf3faf8486`
- `outputs/S9/v21-s9-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `d929884acef22d3f1ed90b1b7ec1dd666f95e83715a956b036b296021b5c8793`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only boundary:
- preserved; no claim-lane widening or threshold-policy mutation.

2. Identity/provenance discipline:
- wrapper naming drift resolved by explicit alias policy + explicit `--sim-script` rule.

3. Semantic lock discipline:
- no promotion wording introduced; all new artifacts remain compatibility/control-surface scoped.

4. Backward-compatibility allowance visibility:
- noted explicitly in `21C`: `dt_source_kind_allowed = ["hook_stream", "hook_stream_from_run_log"]` remains an intentional migration allowance, with future tightening path recorded.

### Branch State Lock

Workspace lock snapshot at S9 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. S9 output-root convention:
- new session roots emitted under `outputs/S9/...`.
4. S9 manifest index:
- `outputs/S9/v21-s9-manifest-index-2026-03-09-r1`
  - indexed roots: `4`

### Next Session Entry Point

S10 target:
1. begin Section-3 remaining audit item (`direct spark-path constants/thresholds` inventory with classification table),
2. keep Section-1 compatibility gate and S9 Section-7 report as preconditions for further migration work,
3. continue using `outputs/S*/...` session-prefix layout.

## Session S10 - Section-3 Spark-Path Constants Inventory + Family-Provenance Hygiene (2026-03-09)

### Goal

1. Execute Section-3 remaining audit item:
- inventory direct spark-path constants/thresholds,
- classify each as:
  - exposed runtime parameter,
  - frozen detector default,
  - diagnostics-only threshold.
2. Incorporate S9 closeout cautions into implementation:
- keep context schema-id allowance local/explicit in Section-7 checker,
- keep wrapper policy explicit and provenance-authoritative in operator notes,
- harden output hygiene with family/provenance auditing beyond manifest presence.

Transition framing (carried as explicit sentence in S10 artifacts):
- From S10 onward, compatibility groundwork is no longer the main open risk; semantic interpretation of spark-path mechanics is.

### Changed Files

Code/tests/docs:
- `experiments/scripts/v21_section3_spark_path_inventory.py` (new)
- `tests/test_v21_section3_spark_path_inventory.py` (new)
- `experiments/scripts/v21_output_hygiene.py` (added `family-audit` command)
- `tests/test_v21_output_hygiene.py` (family-audit coverage added)
- `experiments/scripts/v21_section7_consumer_compat.py` (local schema-id allowance made explicit)
- `tests/test_v21_section7_consumer_compat.py` (allowance assertion)
- `experiments/papers/21C-v21-OperatorDeltaNotes.md` (wrapper policy sharpened)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (Section-3 audit row checked)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Focused source inspection for spark-path constants/provenance surfaces:
- `rg -n "SPARK|spark|split|threshold|THRESHOLD|EPS|cap|CUTOFF|MASK|proxy" simulations/active/simulation-v21-cuda.py | sed -n '1,260p'`
- `rg -n "add_argument\(|argparse|--spark|spark-proxy|split-semantics|direct-force|homeostat|threshold" simulations/active/simulation-v21-cuda.py | sed -n '1,320p'`
- `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '840,930p'`
- `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1528,1778p'`
- `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '2588,2705p'`
- `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '4410,4588p'`

2. Validation tests for S10 additions/hardening:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S10 artifact builds:
- `./venv/bin/python experiments/scripts/v21_section3_spark_path_inventory.py build-report --out-dir outputs/S10/v21-section3-spark-path-inventory-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py family-audit --output-dir outputs/v21-pre-coding-s4-consumer-compat-2026-03-09-r1 --out outputs/S10/v21-output-family-audit-2026-03-09-r1/reports/v21_output_family_audit_v1.json`

4. S10 root-manifest + index lock:
- `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` for S10 roots and `outputs/S10/v21-s10-manifest-index-2026-03-09-r1`)

5. Verification reads:
- `./venv/bin/python - <<'PY' ...` (print schemas/hard checks for S10 reports)
- `sha256sum outputs/S10/v21-section3-spark-path-inventory-2026-03-09-r1/v21_root_manifest_v1.json outputs/S10/v21-output-family-audit-2026-03-09-r1/v21_root_manifest_v1.json outputs/S10/v21-s10-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

Section-3 closure:
1. Direct spark-path inventory emitted (`v21_section3_spark_path_inventory_v1`) with full classification split:
- exposed runtime parameters: `2`,
- frozen detector defaults: `5`,
- diagnostics-only thresholds: `1`.

2. Section-3 hard checks all pass:
- all inventory evidence tokens present,
- all required classifications nonempty,
- no unknown top-level numeric spark-threshold assignments outside allowlist.

3. Section-3 checklist row completed in `21A`:
- “Audit other direct spark-path constants and thresholds ...” is now checked with artifact evidence.

S9 caution integration:
4. Section-7 context schema-id dual acceptance is now explicit and local:
- allowance is pinned in code as `CONTEXT_SCHEMA_ID_ALLOWED`,
- payload exposes scope lock:
  - `allowance_scope = section7_context_consumer_compat_only`,
  - `allowance_expansion_policy = fail_closed_without_policy_bump`.

5. Wrapper policy clarified in `21C` using explicit wording:
- new work defaults to `run_v21_*`,
- legacy `run_v19_*` retained only for compatibility/historical workflows,
- provenance fields remain authoritative, not wrapper filename.

6. Output-hygiene now has family/provenance check (`v21_output_family_audit_v1`), not just manifest structure:
- representative packet root audit passed,
- witness counts:
  - `sim_family_witness_count=1`,
  - `sim_script_name_witness_count=1`,
- non-v21 witness sets empty.

### Failed Attempt / Reversal (Mandatory Trace)

S10 had no failed run requiring artifact-root reversal.

### Persistent Artifact Evidence Paths

S10 primary roots:
- `outputs/S10/v21-section3-spark-path-inventory-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.json`
- `outputs/S10/v21-section3-spark-path-inventory-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.md`
- `outputs/S10/v21-output-family-audit-2026-03-09-r1/reports/v21_output_family_audit_v1.json`
- `outputs/S10/v21-s10-manifest-index-2026-03-09-r1/reports/v21_s10_manifest_index_v1.json`

S10 root manifest hashes:
- `outputs/S10/v21-section3-spark-path-inventory-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `b5d77a8bc6876cd6ea811aecd7198889fb48b3d165e8630912175e9c316e55f0`
- `outputs/S10/v21-output-family-audit-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `cf89b6a416cf8f7e625ec6b4344b4d7fe920b441cb667578deaed88f68786550`
- `outputs/S10/v21-s10-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `8c1b0e983c3fa4b4ade288f6fdd54a6a3a4e59521a1e1c3ac9f6f5ee698f0f32`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary discipline:
- S10 inventory/report framing is explicit non-promoting interpretive hygiene.

2. Policy governance:
- no threshold/policy mutation to simulator behavior in S10,
- new policy ids are additive audit/report policy ids only:
  - `v21_section3_spark_path_constant_inventory_v1`,
  - `v21_output_family_audit_v1`.

3. Allowance boundary discipline:
- legacy/v21 context schema dual-acceptance remains local and explicit in Section-7 checker only.

4. Output-root hygiene:
- S10 roots emitted under `outputs/S10/...` per session-prefix convention.

### Branch State Lock

Workspace lock snapshot at S10 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. S10 manifest index:
- `outputs/S10/v21-s10-manifest-index-2026-03-09-r1`
  - indexed roots: `2`

### Next Session Entry Point

S11 target:
1. begin Section-4 naming/semantic discipline audit (bare `spark` field audit and qualification map),
2. keep Section-1 gate + S9 Section-7 compatibility + S10 Section-3 inventory as preconditions,
3. maintain session-prefixed output roots (`outputs/S*/...`).

## Session S11 - Section-3A Future-Work Addendum for Formula Parameterization (2026-03-09)

### Goal

Apply a targeted follow-up on S10:
1. add explicit Section-3A future-work planning for formula-shaped spark defaults,
2. include the hard-coded formula in both checklist and artifact surfaces,
3. keep policy semantics unchanged (planning/documentation only; no simulator behavior mutation).

### Changed Files

- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (new Section `3A` future-work block)
- `experiments/scripts/v21_section3_spark_path_inventory.py` (added `future_work_3a` payload + markdown section)
- `tests/test_v21_section3_spark_path_inventory.py` (assert `future_work_3a` fields)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Edit/inspection commands:
- `sed -n '200,290p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `sed -n '1,260p' experiments/scripts/v21_section3_spark_path_inventory.py`
- `sed -n '1,220p' tests/test_v21_section3_spark_path_inventory.py`

2. Validation tests:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section3_spark_path_inventory.py`

3. Re-emit Section-3 inventory artifact with 3A block:
- `./venv/bin/python experiments/scripts/v21_section3_spark_path_inventory.py build-report --out-dir outputs/S11/v21-section3-spark-path-inventory-2026-03-09-r1`

4. S11 manifest lock generation:
- `./venv/bin/python - <<'PY' ...` (write `v21_root_manifest_v1.json` + `file_hashes.sha256` and `outputs/S11/v21-s11-manifest-index-2026-03-09-r1`)

5. Verification reads:
- `./venv/bin/python - <<'PY' ...` (read `future_work_3a` + formula fields from S11 inventory JSON)
- `sha256sum outputs/S11/v21-section3-spark-path-inventory-2026-03-09-r1/v21_root_manifest_v1.json outputs/S11/v21-s11-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Section `3A` added to checklist as explicit future-work lane for spark-path parameterization.
- includes hard-coded formula:
  - `spark_threshold = 0.5 - 0.35 * closure_softness_local`
- includes proposed parameterization knobs:
  - `spark_threshold_base`,
  - `spark_threshold_closure_slope`.

2. Section-3 inventory artifact now includes machine-readable `future_work_3a` block.
- verified fields present in emitted JSON root (`S11`),
- hard checks remain green (`all_pass=true`).

3. No runtime or threshold policy was changed in simulator behavior.
- this session adds planning/provenance structure only.

### Failed Attempt / Reversal (Mandatory Trace)

S11 had no failed attempt or reversal.

### Persistent Artifact Evidence Paths

- `outputs/S11/v21-section3-spark-path-inventory-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.json`
- `outputs/S11/v21-section3-spark-path-inventory-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.md`
- `outputs/S11/v21-s11-manifest-index-2026-03-09-r1/reports/v21_s11_manifest_index_v1.json`

S11 root manifest hashes:
- `outputs/S11/v21-section3-spark-path-inventory-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `6816aa7dd98737f1b409f52ab22ac0c2012131e700dd7eb8fa1245f723b79921`
- `outputs/S11/v21-s11-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `09b3cf0d4527a1f6c5b176f0686c1aaaaf20d282be6b78fe5f5b23945a244df5`

### Section-12 / 13 Watchlist Check (Applied)

1. No silent policy changes:
- preserved; no simulator threshold/policy mutation.

2. Semantic boundary discipline:
- preserved; this is explicit future-work planning, not claim-surface expansion.

3. Deterministic artifact discipline:
- immutable S11 roots + manifest index emitted under `outputs/S11/...`.

### Branch State Lock

Workspace lock snapshot at S11 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. S11 manifest index:
- `outputs/S11/v21-s11-manifest-index-2026-03-09-r1`
  - indexed roots: `1`

### Next Session Entry Point

S12 target:
1. continue Section-4 naming/semantic discipline audit,
2. carry forward Section-3 + Section-3A artifacts as interpretation guardrails,
3. keep using `outputs/S*/...` session-prefix roots.

## Session S12 - Section-4 Semantic Naming Discipline + Interpretation Scope Metadata Closure (2026-03-09)

### Goal

1. Implement Section-4 semantic naming discipline audit as a fail-closed artifact.
2. Enforce summary/report semantic lock on human-facing surfaces.
3. Close remaining Section-4 checklist item by adding explicit `level/target` interpretation metadata on interpretation-bearing report surfaces.

### Changed Files

- `experiments/scripts/v21_section4_semantic_naming_audit.py` (new; later tightened with interpretation-scope hard check)
- `tests/test_v21_section4_semantic_naming_audit.py` (new; includes banned/unresolved/missing-interpretation-scope cases)
- `experiments/scripts/v21_dt_collapse_routeb_evaluability.py` (adds `interpretation_scope` + markdown echo)
- `experiments/scripts/v21_dt_collapse_routeb_window_stability.py` (adds `interpretation_scope` + markdown echo)
- `experiments/scripts/v21_section7_consumer_compat.py` (adds `interpretation_scope` + markdown echo)
- `tests/test_v21_dt_collapse_routeb_reports.py` (asserts `interpretation_scope.level/target`)
- `tests/test_v21_section7_consumer_compat.py` (asserts `interpretation_scope.level/target`)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (Section-4 `level/target` item checked)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

Initial S12 implementation/run wave:
1. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_section7_consumer_compat.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`
2. `./venv/bin/python experiments/scripts/v21_section4_semantic_naming_audit.py build-report --out-dir outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r1`
3. `./venv/bin/python experiments/scripts/v21_section4_semantic_naming_audit.py build-report --out-dir outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r2`
4. `./venv/bin/python experiments/scripts/v21_section4_semantic_naming_audit.py build-report --out-dir outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r3`
5. `./venv/bin/python - <<'PY' ...` (write root manifests + hash indexes and `outputs/S12/v21-s12-manifest-index-2026-03-09-r1`)

S12 closure wave for remaining Section-4 item:
6. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`
7. `./venv/bin/python experiments/scripts/v21_section4_semantic_naming_audit.py build-report --out-dir outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r4`
8. `./venv/bin/python - <<'PY' ...` (write `r4` root manifest and `outputs/S12/v21-s12-manifest-index-2026-03-09-r2`)
9. `sha256sum outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r4/v21_root_manifest_v1.json outputs/S12/v21-s12-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`

### Key Outcomes

1. Section-4 semantic naming audit artifact implemented (`v21_section4_semantic_naming_audit_v1`) with hard checks:
- no banned claim-like/event-like identifier names,
- bare `spark*` identifier decisions complete,
- three-way semantics tokens present,
- interpretation-scope `level/target` metadata present on required interpretation surfaces.

2. Summary/report lock strengthened:
- interpretation-bearing report builders now emit `interpretation_scope` with:
  - `level = "A"`,
  - `target = 1`,
  - non-promotion scope marker.

3. Section-4 checklist closure:
- `21A` Section-4 final open item (“Add level/target metadata ...”) is now checked.
- Section-4 is now fully checked end-to-end.

4. Validation:
- focused suite passed (`21 passed` in closure run).
- final S12 audit root `r4` hard checks all pass (`all_pass=true`).

### Failed Attempt / Reversal (Mandatory Trace)

1. S12 audit root `r1` failed (`all_pass=false`):
- cause: scan scope initially too broad for naming intent.
- reversal: tightened scanner to runtime/report identifier literals.

2. S12 audit root `r2` failed (`all_pass=false`):
- cause: bare `spark*` detector flagged reviewed historical/diagnostic names as unresolved.
- reversal: tightened bare-spark criteria and expanded explicit reviewed allowlist.

3. S12 audit root `r3` passed (`all_pass=true`) for original Section-4 checks.
4. Closure wave produced `r4` pass (`all_pass=true`) after adding interpretation-scope hard check and report-surface `level/target` metadata.

### Persistent Artifact Evidence Paths

Primary S12 report roots:
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r1/reports/v21_section4_semantic_naming_audit_v1.json`
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r2/reports/v21_section4_semantic_naming_audit_v1.json`
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r3/reports/v21_section4_semantic_naming_audit_v1.json`
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r4/reports/v21_section4_semantic_naming_audit_v1.json`

S12 manifest indexes:
- `outputs/S12/v21-s12-manifest-index-2026-03-09-r1/reports/v21_s12_manifest_index_v1.json`
- `outputs/S12/v21-s12-manifest-index-2026-03-09-r2/reports/v21_s12_manifest_index_v1.json`

S12 root manifest hashes (closure wave):
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r4/v21_root_manifest_v1.json`
  - sha256: `b48ab9d758f39d50f42061bf814e11badcb271371c22b68507b46d20be5b34c1`
- `outputs/S12/v21-s12-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `ef122d87374d738a22920a0b2a7070dcccdc6b311f6e5d52a1f93192996fecff`

### Section-12 / 13 Watchlist Check (Applied)

1. Summary/report semantic lock:
- enforced on interpretation-bearing report surfaces with explicit `interpretation_scope` metadata.

2. Three-level spark semantics distinction:
- preserved (`formal paper spark` vs `simulator spark proxy` vs `phenomenology language`), now coupled with interpretation scope metadata.

3. No silent policy changes:
- no simulator threshold/cadence mutation was introduced in S12.
- S12 changes are naming/provenance/report-surface discipline only.

4. Output determinism discipline:
- immutable S12 roots preserved (`r1`..`r4`) with per-root manifests and session manifest indexes.

### Branch State Lock

Workspace lock snapshot at S12 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. S12 output-root convention:
- session roots emitted under `outputs/S12/...`.

### Next Session Entry Point

S13 target:
1. begin Section-5 Level-A diagnostics cleanup (observability improvements) on the now-closed Section-4 semantic discipline base,
2. keep Section-1/2/3/4 gates as fixed preconditions,
3. continue session-prefixed immutable root discipline (`outputs/S13/...`).

## Session S12A - Section-4 Asymmetric Semantic Surface Clarification (2026-03-09)

### Goal

Make the observed asymmetry explicit in the Section-4 audit contract:
1. Route-B report builders must carry full three-way semantic tokens.
2. Section-7 compatibility report is interpretation-scope-required but intentionally three-way-vocabulary-optional.

### Changed Files

- `experiments/scripts/v21_section4_semantic_naming_audit.py`
  - added explicit required vs optional three-way-token file policy
  - added asymmetry note in JSON and markdown outputs
- `tests/test_v21_section4_semantic_naming_audit.py`
  - added explicit test for required three-way-token failure on Route-B required file

### Exact Commands

1. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py`
2. `./venv/bin/python experiments/scripts/v21_section4_semantic_naming_audit.py build-report --out-dir outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r5`
3. `./venv/bin/python - <<'PY' ...` (write `r5` root manifest and `outputs/S12/v21-s12-manifest-index-2026-03-09-r3`)
4. `sha256sum outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r5/v21_root_manifest_v1.json outputs/S12/v21-s12-manifest-index-2026-03-09-r3/v21_root_manifest_v1.json`

### Key Outcomes

1. Audit policy now encodes the asymmetric semantic surface explicitly:
- required three-way-token files:
  - `experiments/scripts/v21_dt_collapse_routeb_evaluability.py`
  - `experiments/scripts/v21_dt_collapse_routeb_window_stability.py`
- optional file for three-way tokens:
  - `experiments/scripts/v21_section7_consumer_compat.py`
- interpretation-scope requirement remains active for Section-7.

2. New S12 evidence root `r5` confirms:
- `three_way_semantics_required_files_missing = []`
- `three_way_semantics_optional_files = ["experiments/scripts/v21_section7_consumer_compat.py"]`
- `three_way_semantics_tokens_present_hard_check_pass = true`
- `all_pass = true`

3. Validation:
- focused test run passes (`9 passed`).

### Failed Attempt / Reversal (Mandatory Trace)

S12A had no failed attempt or reversal.

### Persistent Artifact Evidence Paths

- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r5/reports/v21_section4_semantic_naming_audit_v1.json`
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r5/reports/v21_section4_semantic_naming_audit_v1.md`
- `outputs/S12/v21-s12-manifest-index-2026-03-09-r3/reports/v21_s12_manifest_index_v1.json`

S12A root manifest hashes:
- `outputs/S12/v21-section4-semantic-naming-audit-2026-03-09-r5/v21_root_manifest_v1.json`
  - sha256: `45c81082846d495ca7a539f3a772154a8d98a3a285030cf2f7b52c37188255f1`
- `outputs/S12/v21-s12-manifest-index-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `ad7674622d4fea90b960e43f9e65fef0e81268ba32bc53f8fe510e0707086ea8`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic drift risk:
- reduced; asymmetry is now explicit policy, not implicit inference.

2. Three-way semantic distinction:
- preserved and scoped to the intended interpretation-bearing Route-B report surfaces.

3. Deterministic artifact discipline:
- immutable `S12` root `r5` and updated manifest index `r3` emitted.

### Branch State Lock

Workspace lock snapshot at S12A close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.

### Next Session Entry Point

S13 target remains unchanged:
1. begin Section-5 Level-A diagnostics cleanup,
2. keep Sections 1-4 gates fixed and re-usable,
3. continue session-prefixed immutable root discipline (`outputs/S13/...`).

## Session S13 - Section-5 Level-A Diagnostics Cleanup + Conservation/Projection Smoke Gate (2026-03-09)

### Goal

Implement the first Section-5 closure wave on `v21`:
1. add explicit Level-A spark-proxy + identity observability summaries,
2. separate direct-vs-indirect spark feedback surfaces in provenance,
3. add coherence conservation/projection observability and a fail-closed smoke gate,
4. validate on a real small CUDA packet.

### Changed Files

- `simulations/active/simulation-v21-cuda.py`
  - added Level-A observability run-summary fields:
    - spark-proxy occupancy/persistence/interface concentration,
    - identity-channel aggregates (`n_active`, `I_mass`, `I_cont_mass`, births/prunes),
    - explicit direct/indirect spark-proxy feedback witness stages,
    - coherence conservation/projection observability metrics.
  - added policy id:
    - `COHERENCE_PROJECTION_OBSERVABILITY_POLICY_ID = "v21_coherence_projection_observability_v1"`
  - added post-closure hook fields:
    - `closure_births`,
    - `closure_prunes`.
- `experiments/scripts/v21_section5_levela_diagnostics.py` (new Section-5 report + smoke gate)
- `tests/test_v21_section5_levela_diagnostics.py` (new)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - Section-5 rows checked,
  - Section-11 second-wave row `coherence conservation / projection observability` checked.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

Source audit / context collection:
1. `rg -n "## \\*\\*5\\)|...|coherence_conservation_error|projection|..." experiments/papers/21A-Sparks-ImplementationChecklist.md simulations/active/simulation-v21-cuda.py experiments/scripts tests`
2. `sed -n '294,390p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
3. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1220,1308p'`
4. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '1688,1868p'`
5. `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '3440,4408p'`
6. `sed -n '1,260p' simulations/helpers/field_persistence_metrics.py`

Implementation + validation:
7. `python -m py_compile experiments/scripts/v21_section5_levela_diagnostics.py simulations/active/simulation-v21-cuda.py`
8. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section7_consumer_compat.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

S13 packet runs:
9. `mkdir -p outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/hooks && RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/hooks RC_ANIMATION_OUTPUT_PATH=outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/simulation_output.mp4 ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 40 --nx 128 --ny 128 --snapshot-interval 200 --storage-mode memory --closure-mode soft --nonlocal-mode on --domain-mode adaptive --domain-adapt-interval 3 --domain-adapt-strength 0.3 --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE --homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02 --homeostat-source-balance global --homeostat-source-shape mask_high --seed 1 > outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/run.log 2>&1; tail -n 60 outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/run.log`
10. (escalated CUDA rerun) `mkdir -p outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/hooks && RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/hooks RC_ANIMATION_OUTPUT_PATH=outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/simulation_output.mp4 ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 40 --nx 128 --ny 128 --snapshot-interval 200 --storage-mode memory --closure-mode soft --nonlocal-mode on --domain-mode adaptive --domain-adapt-interval 3 --domain-adapt-strength 0.3 --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE --homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02 --homeostat-source-balance global --homeostat-source-shape mask_high --seed 1 > outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/run.log 2>&1; tail -n 60 outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/run.log`

S13 Section-5 report + manifests:
11. `telemetry=$(find outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/hooks -maxdepth 1 -name '*.jsonl' | head -n 1); ./venv/bin/python experiments/scripts/v21_section5_levela_diagnostics.py build-report --telemetry-jsonl "$telemetry" --out-dir outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r1`
12. `./venv/bin/python - <<'PY' ...` (write per-root manifests + `outputs/S13/v21-s13-manifest-index-2026-03-09-r1`)
13. `sha256sum outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/v21_root_manifest_v1.json outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/v21_root_manifest_v1.json outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r1/v21_root_manifest_v1.json outputs/S13/v21-s13-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Section-5 observability instrumentation added to authoritative `run_summary` without mutating claim-lane semantics:
- spark-proxy observability:
  - occupancy/persistence (`spark_proxy_active_*`),
  - score summaries,
  - interface concentration.
- identity-channel observability:
  - `n_active`, `I_mass`, `I_cont_mass` step summaries,
  - births/prunes summaries.
- direct/indirect feedback separation:
  - explicit direct/indirect witness-stage fields.
- coherence invariance observability:
  - `coherence_conservation_error_abs_*`,
  - projection provenance fields including policy id and applied fraction.

2. Added Section-5 smoke gate artifact (`v21_section5_levela_diagnostics_v1`) with hard checks:
- required fields present + type-checked,
- semantic lock + identity checks,
- CUDA check,
- direct/indirect surface separation check,
- conservation/projection observability fail-closed check.

3. S13 report result:
- `all_pass = true` on CUDA packet root `r2`.
- key witness:
  - `sim_device_cuda_hard_check_pass = true`,
  - `conservation_projection_observability_hard_check_pass = true`.

4. Checklist status:
- Section-5 rows marked complete in `21A`.
- Section-11 second-wave `coherence conservation / projection observability` marked complete.

### Failed Attempt / Reversal (Mandatory Trace)

1. `r1` packet run succeeded technically but violated execution constraint:
- observed device: `cpu` (CUDA unavailable in sandbox context).
- reversal: treat `r1` as failed for S13 execution-policy compliance; rerun outside sandbox.

2. `r2` rerun (escalated) restored required execution regime:
- observed device: `cuda` (`NVIDIA GeForce RTX 5060 Ti`),
- retained as authoritative S13 packet evidence.

### Persistent Artifact Evidence Paths

S13 packet roots:
- `outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1`
- `outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2`
  - telemetry:
    - `outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/hooks/simulation-v21-cuda-seed-1-1773058487-145212.jsonl`

S13 report root:
- `outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r1/reports/v21_section5_levela_diagnostics_v1.json`
- `outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r1/reports/v21_section5_levela_diagnostics_v1.md`

S13 manifest index:
- `outputs/S13/v21-s13-manifest-index-2026-03-09-r1/reports/v21_s13_manifest_index_v1.json`

S13 root manifest hashes:
- `outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `02f3daeee3d6ccc80cde98664a6bc42730f331545d15f842b9b042a0c3d222a0`
- `outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `5e6d42ef2a44a38b7b52345ea4f60f86dfbe9f76ef82f7215a9d1531b5b15dd1`
- `outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0c97fa825dfb0f8b6dbb6dd1030da11581646d0afa99a7400dbcc311b818fd99`
- `outputs/S13/v21-s13-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `8b1ac5553f8b584601dec1e954488bbefa19adecfafacf22bbb119814e0cb5a5`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity/provenance discipline:
- preserved (`sim_family=v21`, script identity preserved; no `v19` claim-lane mutation).

2. Semantic discipline:
- maintained as Level-A observability only; explicit scope guard remains non-promoting.

3. Direct-force ablatability / feedback separation:
- direct forcing kept explicit (`spark_proxy_direct_force_*`),
- indirect closure-side effects exposed via separate witness stages and identity diagnostics.

4. Conservation/projection observability:
- explicit conservation error + projection provenance now emitted and gate-checked.

5. No silent policy change:
- additive policy-id introduction only for observability provenance:
  - `v21_coherence_projection_observability_v1`
- no threshold-bundle or claim-policy widening.

### Branch State Lock

Workspace lock snapshot at S13 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. S13 output-root convention:
- roots emitted under `outputs/S13/...`.

### Next Session Entry Point

S14 target:
1. begin Section-6 Level-B effective split diagnostics scaffolding (`level_b_split_config_v1.json` + fail-closed wiring),
2. keep Section-5 report gate as precondition for further semantics work,
3. continue session-prefixed immutable root + manifest discipline (`outputs/S14/...`).

## Session S13A - Section-5 Interpretation Guardrail Wording Lock (2026-03-09)

### Goal

Lock two interpretation cautions directly into Section-5 report surfaces:
1. `coherence_projection_applied_fraction` is an observability/provenance witness, not an innocuousness guarantee across regimes.
2. `spark_proxy_active_step_fraction` on the small packet is a plumbing witness, not a representative phenomenology summary.

### Changed Files

- `experiments/scripts/v21_section5_levela_diagnostics.py`
  - added explicit `inference` guardrail booleans:
    - `projection_observability_only_not_innocuousness_claim = true`
    - `small_packet_plumbing_witness_only_not_phenomenology_summary = true`
  - added markdown section `Interpretation Guardrails` with explicit wording.
- `tests/test_v21_section5_levela_diagnostics.py`
  - asserts both new inference guardrail booleans.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py`
2. `telemetry=$(find outputs/S13/v21-section5-levela-smoke-packet-2026-03-09-r2/hooks -maxdepth 1 -name '*.jsonl' | head -n 1); ./venv/bin/python experiments/scripts/v21_section5_levela_diagnostics.py build-report --telemetry-jsonl "$telemetry" --out-dir outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2`
3. `./venv/bin/python - <<'PY' ...` (write updated S13 root manifests and `outputs/S13/v21-s13-manifest-index-2026-03-09-r2`)
4. `sha256sum outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/v21_root_manifest_v1.json outputs/S13/v21-s13-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`

### Key Outcomes

1. Section-5 report now carries explicit machine-readable and human-readable caution framing to prevent over-interpretation.
2. New report root `r2` passes all hard checks (`all_pass=true`).
3. Updated S13 manifest index includes both diagnostics roots (`r1` and `r2`) with immutable hashes.

### Failed Attempt / Reversal (Mandatory Trace)

S13A had no failed attempt or reversal.

### Persistent Artifact Evidence Paths

- `outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json`
- `outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.md`
- `outputs/S13/v21-s13-manifest-index-2026-03-09-r2/reports/v21_s13_manifest_index_v1.json`

S13A root manifest hashes:
- `outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `d1b0d1d440ca8c71ad6ad0e686e9a19a7f4362029efb02d66df6335289af56a1`
- `outputs/S13/v21-s13-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `ba5f8590cc5ddd18dc5887a8eaf4a804d1d4f52fdec95383ceefaf6efc8c2de3`

### Section-12 / 13 Watchlist Check (Applied)

1. Summary/report semantic lock:
- strengthened by explicit interpretation guardrail wording in Section-5 artifact outputs.

2. Non-promotion discipline:
- preserved; S13A is wording/provenance hardening only.

### Branch State Lock

Workspace lock snapshot at S13A close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.

### Next Session Entry Point

S14 target remains unchanged:
1. begin Section-6 Level-B scaffolding (`level_b_split_config_v1.json` + fail-closed semantics),
2. keep Section-5 diagnostics gate as prerequisite,
3. continue immutable session-prefixed output roots.

## Session S14 - Section-6 Level-B Scaffold (Config + Fail-Closed Report + Provenance Echo) (2026-03-09)

### Goal

Implement the first Section-6 scaffold wave:
1. publish a short Level-B operational definition,
2. add `level_b_split_config_v1.json`,
3. build deterministic Level-B report artifact with explicit non-Level-C wording,
4. enforce fail-closed behavior for missing/ambiguous config and front-instability-only cases,
5. echo config identity/hash in Level-B provenance.

### Changed Files

- `experiments/policies/v21/level_b/level_b_split_config_v1.json` (new)
- `experiments/scripts/v21_section6_levelb_split_report.py` (new)
- `tests/test_v21_section6_levelb_split_report.py` (new)
- `experiments/papers/21C-v21-OperatorDeltaNotes.md` (added Level-B operational definition section)
- `experiments/papers/21A-Sparks-ImplementationChecklist.md` (Section-6 scaffold rows checked; Section-11 Level-B scaffold hardening row checked)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `rg -n "## \\*\\*6\\)|level_b_split_config_v1|Level-B|effective split|split-like|non-Level-C|fail-closed" experiments/papers/21A-Sparks-ImplementationChecklist.md experiments/papers/21-Sparks-GapAndPlan.md experiments/papers/21C-v21-OperatorDeltaNotes.md experiments/scripts tests`
- `sed -n '332,384p' experiments/papers/21-Sparks-GapAndPlan.md`
- `sed -n '620,672p' experiments/papers/21-Sparks-GapAndPlan.md`

2. Validation tests:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. Positive Level-B scaffold report build:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S14/v21-section6-levelb-split-report-2026-03-09-r1`

4. Deliberate fail-closed witness (bad config schema):
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report ... --levelb-config outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/level_b_split_config_bad.json --out-dir outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/report > .../fail.log 2>&1`
- expected failure captured with `exit_code=1` and schema error in `fail.log`.

5. S14 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `v21_root_manifest_v1.json` + `outputs/S14/v21-s14-manifest-index-2026-03-09-r1`)
- `sha256sum outputs/S14/v21-section6-levelb-split-report-2026-03-09-r1/v21_root_manifest_v1.json outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/v21_root_manifest_v1.json outputs/S14/v21-s14-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Section-6 scaffold implemented with explicit config-driven semantics:
- `level_b_split_config_v1.json` is now required input for Level-B report generation.
- config identity is echoed in report provenance (`config_id`, path, file hash, canonical hash).

2. Deterministic Level-B report artifact emitted:
- schema: `v21_section6_levelb_split_report_v1`
- includes:
  - interpretation scope (`level=B`, `target=1`, non-promotion),
  - criteria evaluation,
  - verdict status,
  - non-promotion contract.

3. Fail-closed semantics confirmed:
- ambiguous config schema is rejected with hard failure (no silent fallback),
- front-instability-only cases are explicitly fail-closed in both code path and tests.

4. Checklist progress:
- Section-6 rows checked:
  - operational definition,
  - `level_b_split_config_v1.json`,
  - deterministic non-Level-C report artifact,
  - fail-closed semantics,
  - config identity echo.
- Section-11 hardening row checked:
  - ``level_b_split_config_v1.json`, fail-closed Level-B diagnostics, and provenance echo.``
- migration closeout rows checked:
  - Level-B scaffolding exists,
  - emitted Level-B reporting loads and echoes config.

### Failed Attempt / Reversal (Mandatory Trace)

No accidental failed attempt required reversal in S14.

Deliberate negative witness (intentional):
1. bad config schema run produced expected fail-closed error:
- `ValueError: levelb_config: unexpected schema_id='wrong_schema'; expected='level_b_split_config_v1'`
- exit code recorded as `1`.

### Persistent Artifact Evidence Paths

S14 positive root:
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S14 fail-closed witness root:
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/level_b_split_config_bad.json`
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/fail.log`
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/exit_code.txt`

S14 manifest index:
- `outputs/S14/v21-s14-manifest-index-2026-03-09-r1/reports/v21_s14_manifest_index_v1.json`

S14 root manifest hashes:
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `b5d2d2eacefb2d481599da517a845352d6b1e2c69137d37caa47356eeb1b88c9`
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `457bba1b6f6a1703b07ebd0d911856db4bf46cf9831f9278925a0df8c4c45d22`
- `outputs/S14/v21-s14-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `ed0bc1e24b5721511fe5f6f8c2ea894ca3a267d43a24ea47ad5eaade530bddbc`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- Level-B report is explicitly non-Level-C and non-promoting.

2. Naming/promotion drift:
- no formal spark/basin-birth event language introduced.

3. Fail-closed behavior:
- config ambiguity/mismatch is hard-failed and evidenced.

4. Deterministic output discipline:
- session-prefixed immutable roots + manifests + manifest index emitted under `outputs/S14/...`.

### Branch State Lock

Workspace lock snapshot at S14 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. S14 output-root convention:
- roots emitted under `outputs/S14/...`.

### Next Session Entry Point

S15 target:
1. continue Section-6 metric enrichment (two-lobe, neck/pinch, asymmetry, persistence/re-merge diagnostics),
2. retain fail-closed config-gated Level-B reporting as mandatory base,
3. keep Section-5/S13 interpretation guardrails active in all Level-B summaries.

## Session S14B - Determinism Reseal and Fail-Closed Witness Refresh (2026-03-09)

### Goal

Seal S14 with a fresh immutable rerun packet under `outputs/S14/...-r2`, then prove deterministic equivalence against `r1` on semantic payload projection (timestamp excluded), while preserving fail-closed config discipline.

### Exact Commands

1. Validation gate:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

2. Positive rerun root:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S14/v21-section6-levelb-split-report-2026-03-09-r2`

3. Deliberate fail-closed witness refresh:
- write bad config:
  - `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/level_b_split_config_bad.json`
- execute and capture expected failure:
  - `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/level_b_split_config_bad.json --out-dir outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/report > outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/fail.log 2>&1`
  - `echo $? > outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/exit_code.txt`

4. Deterministic semantic diff check:
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result: `{"semantic_projection":"drop_generated_at_utc","no_diff":true}`

5. S14 r2 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write `file_hashes.sha256` and `v21_root_manifest_v1.json` for both r2 roots; emit `outputs/S14/v21-s14-manifest-index-2026-03-09-r2`)
- `sha256sum outputs/S14/v21-section6-levelb-split-report-2026-03-09-r2/v21_root_manifest_v1.json outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/v21_root_manifest_v1.json outputs/S14/v21-s14-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`

### Key Outcomes

1. S14 gate remains green:
- compile pass; test suite pass (`29 passed`).

2. Fresh immutable S14 positive root (`r2`) emitted with all hard checks passing:
- `section11_checks.all_pass = true`.

3. Deterministic equivalence confirmed for rerun:
- semantic payload projection comparison (`generated_at_utc` removed) shows `no_diff=true` between `r1` and `r2`.

4. Fail-closed discipline re-confirmed:
- bad config schema still hard-fails with:
  - `ValueError: levelb_config: unexpected schema_id='wrong_schema'; expected='level_b_split_config_v1'`
  - `exit_code=1`.

### Failed Attempt / Reversal (Mandatory Trace)

No accidental failed attempt required reversal in S14B.

Deliberate negative witness (intentional):
- bad-schema config execution was expected to fail closed and did fail closed (`exit_code=1`).

### Persistent Artifact Evidence Paths

S14 positive rerun root:
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.md`

S14 fail-closed rerun witness root:
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/level_b_split_config_bad.json`
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/fail.log`
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/exit_code.txt`

S14 r2 manifest index:
- `outputs/S14/v21-s14-manifest-index-2026-03-09-r2/reports/v21_s14_manifest_index_v1.json`

S14B root manifest hashes:
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `b3a8c0acabc17516693a343d6aa0c4db6648f940625bc0ab46a9f2a616d42550`
- `outputs/S14/v21-section6-levelb-failclosed-bad-config-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `fd13b38894818e2e4eff45445bc25660f29b5864c7c2faa9b699da1acbe74973`
- `outputs/S14/v21-s14-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `3586bac1778e08f8e6b634286a61ab6992ea45ece4f4ccd746438fe8909ce104`

### Branch State Lock

Workspace lock snapshot at S14B close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new session artifacts emitted under `outputs/S14/...`.

## Session S14C - Section-6 Hardening Pass (Canonical Identity + Closed-Schema Fail-Closed + Surface Parity) (2026-03-09)

### Goal

Harden Section-6 report generation against config drift/corruption and strengthen report-surface clarity:
1. canonical config identity hash as explicit provenance identity basis,
2. fail-closed behavior for partial config corruption (missing keys, wrong types, unexpected keys, impossible ranges),
3. explicit front-instability-only rejection on markdown surface,
4. operational (non-ontological) Level-B verdict vocabulary,
5. provenance/scope echo parity across JSON + markdown.

### Policy Change (Explicit)

- report policy id changed from:
  - `v21_section6_levelb_split_report_gate_v1`
  - to `v21_section6_levelb_split_report_gate_v2`

Rationale:
- hardening changes report gate semantics (stricter config validation + identity basis clarity), so policy id must advance.
- thresholds were not changed.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added closed-schema config validator and strict type/range checks,
  - added canonical identity hash basis fields,
  - added operational verdict field `effective_split_behavior_status`,
  - updated markdown with provenance/scope parity and explicit `front_instability_only` line.
- `tests/test_v21_section6_levelb_split_report.py`
  - expanded corruption/fail-closed test coverage and canonical-hash stability checks.
- `experiments/papers/21C-v21-OperatorDeltaNotes.md`
  - documented S14C hardening delta + policy id bump.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

2. Positive hardened report artifact:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S14/v21-section6-levelb-split-report-2026-03-09-r3`

3. Corruption matrix fail-closed witness root:
- `./venv/bin/python - <<'PY' ...` created and executed six bad-config cases under:
  - `outputs/S14/v21-section6-levelb-failclosed-corruption-matrix-2026-03-09-r1`
  - cases:
    - `missing_required_key_criteria`
    - `wrong_type_boolean_criteria`
    - `unexpected_top_level_key`
    - `unexpected_criteria_key`
    - `impossible_threshold_range`
    - `fail_closed_rule_disabled`
  - all cases intentionally expected to fail closed.

4. Projection diff disclosure (`r2` vs `r3`):
- `./venv/bin/python - <<'PY' ...` compare JSON payloads with `generated_at_utc` removed:
  - result:
    - `{"comparison":"r2_vs_r3_drop_generated_at_utc","no_diff":false}`
    - `{"differing_top_level_keys":["config_provenance","levelb_verdict","policy_id"]}`
  - interpretation:
    - expected semantic delta due to intentional S14C hardening + policy id bump.

5. S14C manifest/index lock:
- `./venv/bin/python - <<'PY' ...` wrote per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, then:
  - `outputs/S14/v21-s14-hardening-manifest-index-2026-03-09-r1`
- `sha256sum outputs/S14/v21-section6-levelb-split-report-2026-03-09-r3/v21_root_manifest_v1.json outputs/S14/v21-section6-levelb-failclosed-corruption-matrix-2026-03-09-r1/v21_root_manifest_v1.json outputs/S14/v21-s14-hardening-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Canonical-hash identity lock:
- report now echoes:
  - `config_hash_identity_basis = canonical_json_sorted_keys`
  - `config_hash_sha256_identity` (canonical JSON hash)
  - file hash retained as secondary witness.

2. Partial-corruption fail-closed behavior:
- all six corruption cases fail closed (`all_cases_fail_closed=true`).

3. Human-facing front-instability lock:
- markdown now includes explicit `front_instability_only` line and explicit fail-closed guard sentence.

4. Operational verdict vocabulary:
- report now includes:
  - `effective_split_behavior_status = criteria_met_effective_split_behavior | criteria_not_met_effective_split_behavior`
  - `vocabulary_contract = operational_non_ontological`
- legacy status field retained for compatibility.

5. Surface parity:
- JSON and markdown both surface config identity + interpretation scope (`level`, `target`, `non_promotion`).

### Failed Attempt / Reversal (Mandatory Trace)

No accidental failed attempt required reversal in S14C.

Deliberate negative witnesses (intentional):
- corruption matrix runs were expected to fail and did fail closed (all exit codes non-zero).

### Persistent Artifact Evidence Paths

S14C positive hardened root:
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r3/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r3/reports/v21_section6_levelb_split_report_v1.md`

S14C fail-closed corruption matrix root:
- `outputs/S14/v21-section6-levelb-failclosed-corruption-matrix-2026-03-09-r1/reports/v21_section6_levelb_failclosed_corruption_matrix_v1.json`
- `outputs/S14/v21-section6-levelb-failclosed-corruption-matrix-2026-03-09-r1/reports/v21_section6_levelb_failclosed_corruption_matrix_v1.md`
- case logs/configs in same root.

S14C manifest index:
- `outputs/S14/v21-s14-hardening-manifest-index-2026-03-09-r1/reports/v21_s14_manifest_index_v1.json`

S14C root manifest hashes:
- `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `e26e1273eed2099ba9caa6246d0cd78d070f5495f57ed2e0b3f5cc379e470d60`
- `outputs/S14/v21-section6-levelb-failclosed-corruption-matrix-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `8fa23926c66f470dbf5a0bf8d6a213d1719b9e9df0512fd0c366d8ef02f2b974`
- `outputs/S14/v21-s14-hardening-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `7f6fc95a4f058b743da392e72dd4e1c62ea7594d726d3898c7458ab088369445`

### Branch State Lock

Workspace lock snapshot at S14C close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S14/...`.

### Next Session Entry Point

S15 target:
1. start first Section-6 metric enrichment primitive (persistent two-lobe organization),
2. keep S14C strict config-validation and canonical identity checks as mandatory precondition,
3. preserve non-promotion wording and operational-only Level-B vocabulary.

## Session S15 - Section-6 First Metric Enrichment (Persistent Two-Lobe Organization) (2026-03-09)

### Goal

Implement the first Section-6 metric enrichment primitive without changing thresholds/policy semantics:
1. add persistent two-lobe organization metrics to Section-6 report payload/markdown,
2. keep report non-promoting and operational (not ontological),
3. emit immutable session-prefixed artifacts under `outputs/S15/...` with manifest lock.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added `levelb_split_metrics.persistent_two_lobe_organization` diagnostics (per-cell + aggregate),
  - added hard-check presence flag: `persistent_two_lobe_metrics_present_hard_check_pass`,
  - added watchlist key: `persistent_two_lobe_not_observed_any_cell`,
  - extended markdown with explicit two-lobe metric summary + operational scope guard.
- `tests/test_v21_section6_levelb_split_report.py`
  - added two-lobe metric assertions (presence/values),
  - added missing-family-stability warn-path test,
  - retained fail-closed + canonical identity tests.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add persistent two-lobe organization metrics.`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `sed -n '1,320p' experiments/scripts/v21_dt_collapse_routeb_evaluability.py`
- `sed -n '1,340p' experiments/scripts/v21_dt_collapse_routeb_window_stability.py`
- `cat outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `cat outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S15 artifact build:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1`

4. Projection diff disclosure:
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S14/v21-section6-levelb-split-report-2026-03-09-r3/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S14_r3_vs_S15_r1_drop_generated_at_utc","no_diff":false}`
    - differing top-level keys: `["levelb_split_metrics","section11_checks","section12_watchlist"]`

5. S15 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, emit `outputs/S15/v21-s15-manifest-index-2026-03-09-r1`)
- `sha256sum outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1/v21_root_manifest_v1.json outputs/S15/v21-s15-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Section-6 now includes explicit persistent two-lobe diagnostics:
- per-cell:
  - `dip_positive_fraction`,
  - `control_negative_fraction`,
  - `shift_negative_fraction`,
  - `two_lobe_persistence_score`,
  - `persistent_two_lobe_organization_observed`.
- aggregate:
  - mean/min/max score,
  - all-cells observed flag,
  - timeshift-falsification carryover witness.

2. Hard checks remain pass:
- `section11_checks.all_pass = true`,
- plus explicit `persistent_two_lobe_metrics_present_hard_check_pass = true`.

3. No threshold or policy semantics change in S15:
- `policy_id` remains `v21_section6_levelb_split_report_gate_v2`,
- enrichment is additive diagnostics only (non-gating).

4. Checklist progress:
- Section-6 row completed:
  - `Add persistent two-lobe organization metrics.`

### Failed Attempt / Reversal (Mandatory Trace)

Accidental failed attempt during initial patch:
1. syntax error introduced:
- `SyntaxError: '(' was never closed` in `v21_section6_levelb_split_report.py` (`_build_markdown` section).
2. reversal/fix:
- corrected `two_lobe` assignment expression and reran validation.
3. post-fix verification:
- compile pass,
- section-6 tests pass,
- full target suite pass.

### Persistent Artifact Evidence Paths

S15 positive root:
- `outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S15 manifest index:
- `outputs/S15/v21-s15-manifest-index-2026-03-09-r1/reports/v21_s15_manifest_index_v1.json`

S15 root manifest hashes:
- `outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `dccb7d492842741a27f13788e7add464d6bd4b5c4a768d8b6082948110071191`
- `outputs/S15/v21-s15-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `86488815a7da8d0b3285ebbad7c897e0f2a348a54b3f77dd951cefb52b2f4aa9`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic guard:
- report remains explicitly Level-B/non-Level-C and non-promoting.

2. Operational vocabulary lock:
- diagnostics stay in criteria/behavior terms; no formal spark/basin-birth certification language introduced.

3. Interpretability caution:
- persistent two-lobe metrics are explicitly labeled operational diagnostics, not certification.

### Branch State Lock

Workspace lock snapshot at S15 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new session artifacts emitted under `outputs/S15/...`.

### Next Session Entry Point

S16 target:
1. implement second Section-6 enrichment primitive (neck/pinch persistence),
2. keep S15 two-lobe diagnostics as required companion context,
3. retain strict fail-closed config validation and operational/non-promoting wording.

## Session S16 - Section-6 Second Metric Enrichment (Neck/Pinch Persistence) (2026-03-09)

### Goal

Implement the second Section-6 enrichment primitive as an additive, non-gating diagnostic:
1. add neck/pinch persistence metrics to Level-B report surfaces,
2. keep two-lobe + neck/pinch explicitly joint supporting diagnostics,
3. prevent standalone proxy drift toward Level-C semantics.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added `levelb_split_metrics.neck_pinch_persistence` (per-cell + aggregate),
  - wired joint-support dependency (`routeb` + `two_lobe`) into neck/pinch observed flag,
  - added `standalone_levelc_proxy_forbidden` markers in neck/pinch metrics,
  - added hard-check presence flag: `neck_pinch_metrics_present_hard_check_pass`,
  - added watchlist key: `neck_pinch_not_observed_any_cell`,
  - extended markdown with neck/pinch section and explicit joint-diagnostics scope guard sentence.
- `tests/test_v21_section6_levelb_split_report.py`
  - updated window fixture with dip-family row surfaces for neck/pinch diagnostics,
  - added neck/pinch pass assertions,
  - added missing-surface warn-path assertions,
  - added joint-support requirement test (`neck_pinch_requires_joint_two_lobe_support`),
  - updated markdown checks for neck/pinch section and joint-support wording.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add neck / pinch persistence metrics.`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `sed -n '1,320p' experiments/scripts/v21_section6_levelb_split_report.py`
- `sed -n '320,620p' experiments/scripts/v21_section6_levelb_split_report.py`
- `sed -n '1,360p' tests/test_v21_section6_levelb_split_report.py`
- `sed -n '360,720p' tests/test_v21_section6_levelb_split_report.py`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S16 artifact build:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1`

4. Projection diff disclosure (`S15` -> `S16`):
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S15/v21-section6-levelb-two-lobe-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S15_r1_vs_S16_r1_drop_generated_at_utc","no_diff":false}`
    - differing top-level keys: `["levelb_split_metrics","section11_checks","section12_watchlist"]`

5. S16 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, emit `outputs/S16/v21-s16-manifest-index-2026-03-09-r1`)
- `sha256sum outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1/v21_root_manifest_v1.json outputs/S16/v21-s16-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Neck/pinch persistence diagnostics are now present and explicit:
- per-cell:
  - `neck_pinch_persistence_score`,
  - `first_dip_step_span_steps`,
  - `first_dip_step_stable`,
  - `joint_support_required`,
  - `neck_pinch_persistence_observed`.
- aggregate:
  - mean/min/max score,
  - all-cells observed flag,
  - `joint_two_lobe_and_neck_pinch_support_required = true`,
  - `standalone_levelc_proxy_forbidden = true`.

2. Joint-support semantics lock is explicit in both machine and human surfaces:
- neck/pinch observed requires joint support from routeb + two-lobe diagnostics.
- markdown scope guard now states:
  - two-lobe and neck/pinch are joint supporting diagnostics,
  - neither is a standalone Level-C proxy.

3. Hard checks remain pass:
- `section11_checks.all_pass = true`,
- with both:
  - `persistent_two_lobe_metrics_present_hard_check_pass = true`,
  - `neck_pinch_metrics_present_hard_check_pass = true`.

4. No threshold/policy change in S16:
- `policy_id` remains `v21_section6_levelb_split_report_gate_v2`,
- enrichment is additive diagnostics only.

5. Checklist progress:
- Section-6 row completed:
  - `Add neck / pinch persistence metrics.`

### Failed Attempt / Reversal (Mandatory Trace)

No accidental failed attempt or reversal occurred in S16.

### Persistent Artifact Evidence Paths

S16 positive root:
- `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S16 manifest index:
- `outputs/S16/v21-s16-manifest-index-2026-03-09-r1/reports/v21_s16_manifest_index_v1.json`

S16 root manifest hashes:
- `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `97ab9f686e0e2b8a0a3c5246d8b17ad8a196eea40133f9df582515555658605c`
- `outputs/S16/v21-s16-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `a1ca69c07842f6e2606727d25f69b5eaf27015cea2c88a04e9cb944619c03f86`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- neck/pinch remains Level-B phenomenology diagnostics only; no Level-C certification language.

2. Joint-diagnostics boundary:
- two-lobe and neck/pinch are presented as companion evidence, never standalone proof.

3. Interpretability caution:
- small-packet interpretation caution remains active (`small_packet_interpretation_risk = warn`).

### Branch State Lock

Workspace lock snapshot at S16 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new session artifacts emitted under `outputs/S16/...`.

### Next Session Entry Point

S17 target:
1. implement third Section-6 enrichment primitive (side-specific perturb-response asymmetry),
2. keep two-lobe + neck/pinch as explicit joint-support context,
3. retain non-promotion and fail-closed semantics under policy `v21_section6_levelb_split_report_gate_v2`.

## Session S16A - Summary-Surface Readability Reseal (Two-Lobe vs Neck/Pinch Line Prefixes) (2026-03-09)

### Goal

Prevent compact markdown over-reading by disambiguating per-cell summary lines:
1. prefix two-lobe per-cell lines with `two_lobe_*`,
2. prefix neck/pinch per-cell lines with `neck_pinch_*`,
3. reseal artifacts under new immutable `r2` root and confirm semantic JSON no-diff (timestamp excluded).

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - markdown-only readability hardening:
    - `two_lobe_{cell}` label prefix,
    - `neck_pinch_{cell}` label prefix.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`

2. S16 rerun root:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2`

3. Deterministic JSON projection check:
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result: `{"comparison":"S16_r1_vs_S16_r2_drop_generated_at_utc","no_diff":true}`

4. S16A manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, emit `outputs/S16/v21-s16-manifest-index-2026-03-09-r2`)
- `sha256sum outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2/v21_root_manifest_v1.json outputs/S16/v21-s16-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`

### Key Outcomes

1. Human-facing summary ambiguity reduced:
- per-cell metric lines now remain explicitly typed by diagnostic family (`two_lobe_*` vs `neck_pinch_*`).

2. Runtime semantics unchanged:
- JSON payload projection check confirms no semantic diff between `S16 r1` and `S16 r2` after dropping generation timestamp.

3. Hard checks remain pass:
- report generation returns `all_pass=true` in `r2`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S16A.

### Persistent Artifact Evidence Paths

S16A positive rerun root:
- `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.md`

S16A manifest index:
- `outputs/S16/v21-s16-manifest-index-2026-03-09-r2/reports/v21_s16_manifest_index_v1.json`

S16A root manifest hashes:
- `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `1b9fdab51a9e28276a2c6662c6d4d97f81e0de22fa2ee53c62b070e66b7f0044`
- `outputs/S16/v21-s16-manifest-index-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `f5d20b3aaa3f058107691270f3aedae5e10de56b38a5b0ba39309acb10cf744b`

### Branch State Lock

Workspace lock snapshot at S16A close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S16/...`.

## Session S17 - Section-6 Third Metric Enrichment (Side-Specific Perturb-Response Asymmetry) (2026-03-09)

### Goal

Implement side-specific perturb-response asymmetry as the third Section-6 enrichment primitive while preserving joint-support semantics:
1. add asymmetry metrics as additive Level-B diagnostics,
2. require joint support context (`routeb` + `two_lobe` + `neck_pinch`) for asymmetry observed flags,
3. keep all wording operational/non-promoting and non-Level-C.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added `levelb_split_metrics.side_specific_perturb_response_asymmetry` with per-cell + aggregate metrics,
  - added joint-support requirement and `standalone_levelc_proxy_forbidden` markers,
  - added hard-check presence flag: `asymmetry_metrics_present_hard_check_pass`,
  - added watchlist key: `asymmetry_not_observed_any_cell`,
  - extended markdown with asymmetry section and `asymmetry_{cell}` prefixed rows,
  - added explicit scope-guard line: asymmetry is joint-support diagnostics, not standalone Level-C proxy.
- `tests/test_v21_section6_levelb_split_report.py`
  - extended window fixture with control/shift rows for asymmetry surfaces,
  - added asymmetry pass assertions,
  - added asymmetry warn-path assertions under missing window stability surfaces,
  - extended joint-support test to verify asymmetry suppression when two-lobe support is broken for one cell,
  - updated markdown checks for asymmetry section/rows.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add side-specific perturb-response asymmetry metrics.`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `rg -n "Section-6|asymmetry|perturb-response|side-specific|Level-B" experiments/papers/21A-Sparks-ImplementationChecklist.md experiments/papers/21-Sparks-GapAndPlan.md experiments/papers/21C-v21-OperatorDeltaNotes.md`
- `sed -n '320,380p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `sed -n '620,760p' experiments/papers/21-Sparks-GapAndPlan.md`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S17 artifact build:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S17/v21-section6-levelb-perturb-asymmetry-2026-03-09-r1`

4. Projection diff disclosure (`S16` -> `S17`):
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S16/v21-section6-levelb-neck-pinch-metrics-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S17/v21-section6-levelb-perturb-asymmetry-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S16_r2_vs_S17_r1_drop_generated_at_utc","no_diff":false}`
    - differing top-level keys: `["levelb_split_metrics","section11_checks","section12_watchlist"]`

5. S17 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, emit `outputs/S17/v21-s17-manifest-index-2026-03-09-r1`)
- `sha256sum outputs/S17/v21-section6-levelb-perturb-asymmetry-2026-03-09-r1/v21_root_manifest_v1.json outputs/S17/v21-s17-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Side-specific perturb-response asymmetry diagnostics are now present:
- per-cell:
  - `shift_minus_control_ratio_contrast`,
  - `shift_minus_control_low_dt_fraction_contrast`,
  - joint-support witnesses (`routeb_informative`, `two_lobe_support_observed`, `neck_pinch_support_observed`),
  - `side_specific_perturb_response_asymmetry_observed`.
- aggregate:
  - contrast mean/min/max and inter-cell span,
  - `all_cells_side_specific_asymmetry_observed`,
  - `joint_two_lobe_neck_pinch_and_asymmetry_support_required = true`,
  - `standalone_levelc_proxy_forbidden = true`.

2. Joint-support boundary remains explicit:
- asymmetry observed requires joint support from `routeb` + `two_lobe` + `neck_pinch`.
- markdown keeps family-prefixed compact rows:
  - `two_lobe_*`,
  - `neck_pinch_*`,
  - `asymmetry_*`.

3. Hard checks remain pass:
- `section11_checks.all_pass = true`,
- with `asymmetry_metrics_present_hard_check_pass = true`.

4. No threshold/policy change in S17:
- `policy_id` remains `v21_section6_levelb_split_report_gate_v2`,
- S17 is additive diagnostics only.

5. Checklist progress:
- Section-6 row completed:
  - `Add side-specific perturb-response asymmetry metrics.`

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S17.

### Persistent Artifact Evidence Paths

S17 positive root:
- `outputs/S17/v21-section6-levelb-perturb-asymmetry-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S17/v21-section6-levelb-perturb-asymmetry-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S17 manifest index:
- `outputs/S17/v21-s17-manifest-index-2026-03-09-r1/reports/v21_s17_manifest_index_v1.json`

S17 root manifest hashes:
- `outputs/S17/v21-section6-levelb-perturb-asymmetry-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `85ef9426f70cfae721ab533a2e0cfa0b388bb98d7fd653901311fd1a27bf18ee`
- `outputs/S17/v21-s17-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `6b7b4c787e7c91becf8ba99263273de3f40cb0835ea009ce4a55c4a2f9fb6e2d`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- asymmetry metrics are Level-B phenomenology diagnostics only.

2. Joint-support boundary:
- asymmetry cannot stand alone; it is tied to two-lobe and neck/pinch context in both machine and markdown surfaces.

3. Summary-surface readability:
- metric-family prefixes remain enforced in compact markdown rows to reduce over-reading risk.

### Branch State Lock

Workspace lock snapshot at S17 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S17/...`.

### Next Session Entry Point

S18 target:
1. implement fourth Section-6 enrichment primitive (interface-localized spark/identity concentration),
2. preserve joint-support interpretation across two-lobe + neck/pinch + asymmetry families,
3. retain policy `v21_section6_levelb_split_report_gate_v2` non-promotion and fail-closed semantics.

## Session S18 - Section-6 Fourth Metric Enrichment (Interface-Localized Spark/Identity Concentration) (2026-03-09)

### Goal

Implement interface-localized spark/identity concentration diagnostics as the fourth Section-6 family while controlling summary sprawl:
1. add a joint-support concentration family (non-gating),
2. preserve joint-support semantics across all four families,
3. keep compact markdown scannable via family-prefixed lines and a small family rollup.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added `levelb_split_metrics.interface_localized_spark_identity_concentration`,
  - concentration metrics sourced from Section-5 signals:
    - `spark_proxy_interface_concentration_mean`,
    - `identity_proxy_band_ratio_mean`,
    - `spark_proxy_active_step_fraction`,
  - added joint-support requirement:
    - `routeb` + `two_lobe` + `neck_pinch` + `asymmetry`,
  - added hard-check presence flag: `interface_concentration_metrics_present_hard_check_pass`,
  - added watchlist key: `interface_concentration_not_observed_any_cell`,
  - markdown updated with:
    - `Diagnostic Family Rollup`,
    - `Interface-Localized Spark/Identity Concentration Metrics`,
    - `Per-Cell Diagnostic Lines (Family-Prefixed)` header.
- `tests/test_v21_section6_levelb_split_report.py`
  - extended Section-5 fixture payload with `spark_proxy_interface_concentration_mean`,
  - added pass assertions for interface concentration family,
  - added warn-path assertions under missing window stability context,
  - extended joint-support suppression test to cover interface concentration family,
  - added markdown assertions for new rollup/section/prefixed lines.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add interface-localized spark/identity concentration metrics.`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `sed -n '1,320p' experiments/scripts/v21_section5_levela_diagnostics.py`
- `cat outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json`
- `cat outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.md`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S18 artifact build:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r1`

4. Readability reseal:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report ... --out-dir outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2`
- JSON projection check:
  - `./venv/bin/python - <<'PY' ...` compare:
    - `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
    - `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result: `{"comparison":"S18_r1_vs_S18_r2_drop_generated_at_utc","no_diff":true}`

5. S18 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, emit `outputs/S18/v21-s18-manifest-index-2026-03-09-r1`)
- `sha256sum outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r1/v21_root_manifest_v1.json outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2/v21_root_manifest_v1.json outputs/S18/v21-s18-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Fourth diagnostic family is live and explicit:
- `interface_localized_spark_identity_concentration` now appears in Level-B report payloads with per-cell + aggregate witnesses.

2. Joint-support lock preserved:
- interface concentration observed status requires joint support from all previously established families.
- `standalone_levelc_proxy_forbidden = true` is explicit for this family.

3. Summary sprawl control applied:
- new markdown `Diagnostic Family Rollup` added,
- per-cell lines moved under `Per-Cell Diagnostic Lines (Family-Prefixed)` to keep mixed-family summaries parseable.

4. Hard checks pass:
- `section11_checks.all_pass = true`,
- `interface_concentration_metrics_present_hard_check_pass = true`.

5. Checklist progress:
- Section-6 row completed:
  - `Add interface-localized spark/identity concentration metrics.`

### Failed Attempt / Reversal (Mandatory Trace)

Accidental failed attempt in S18:
1. initial section-6 unit test failure:
- `test_build_report_passes_when_levelb_criteria_met` failed because fixture lacked `spark_proxy_interface_concentration_mean`.
2. reversal/fix:
- added `spark_proxy_interface_concentration_mean` to `_section5_payload` fixture helper in tests.
3. post-fix verification:
- section-6 tests pass,
- full target suite pass.

### Persistent Artifact Evidence Paths

S18 initial root:
- `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S18 resealed root:
- `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.md`

S18 manifest index:
- `outputs/S18/v21-s18-manifest-index-2026-03-09-r1/reports/v21_s18_manifest_index_v1.json`

S18 root manifest hashes:
- `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0dfeb5252b6988d784db1dc1f91179c377ba978357dc6134f003fb882ac865bf`
- `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `8ab3abde5b7da056e2fbd5cf96ed5bfe62a416caec84f2e3708977aa8519a012`
- `outputs/S18/v21-s18-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `6de8ab2bb85e49035b5056c18dceb91d9eef660ea5dad0c5816ad046e79cccf9`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- interface concentration metrics are Level-B phenomenology diagnostics only.

2. Joint-support boundary:
- this family is explicitly non-standalone and tied to prior families.

3. Summary-surface readability:
- family rollup + prefixed per-cell lines preserve compact readability under four-family coexistence.

### Branch State Lock

Workspace lock snapshot at S18 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S18/...`.

### Next Session Entry Point

S19 target:
1. implement fifth Section-6 enrichment primitive (post-trigger persistence / re-merge lifetime metrics),
2. keep four-family joint-support interpretation lock active,
3. retain non-promotion/fail-closed semantics under policy `v21_section6_levelb_split_report_gate_v2`.

## Session S19 - Section-6 Fifth Metric Enrichment (Post-Trigger Persistence / Re-Merge Lifetime) (2026-03-09)

### Goal

Implement post-trigger persistence / re-merge lifetime as the fifth Section-6 diagnostic family:
1. add persistence-vs-remerge discriminability metrics from dip/control/shift duration surfaces,
2. keep strict joint-support semantics across prior families,
3. preserve compact readability under five-family coexistence.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added `levelb_split_metrics.post_trigger_persistence_remerge_lifetime`,
  - per-cell metrics include:
    - `dip_duration_positive_fraction`,
    - control/shift false-persistence fractions,
    - `persistence_discriminability_score`,
    - `post_trigger_persistence_lifetime_steps_*`,
    - `post_trigger_persistence_remerge_lifetime_observed`,
  - aggregate metrics include:
    - score mean/min/max,
    - lifetime mean/min/max,
    - all-cells observed flag,
    - `joint_support_required = true`,
    - `standalone_levelc_proxy_forbidden = true`,
  - added hard-check presence flag:
    - `persistence_remerge_metrics_present_hard_check_pass`,
  - added watchlist key:
    - `persistence_remerge_not_observed_any_cell`,
  - markdown updated:
    - family rollup now includes persistence/remerge line,
    - added dedicated persistence/remerge summary section,
    - added `persistence_remerge_{cell}` prefixed per-cell lines,
    - added scope-guard line for persistence/remerge non-standalone semantics.
- `tests/test_v21_section6_levelb_split_report.py`
  - added pass assertions for persistence/remerge family,
  - added warn-path assertions under missing context,
  - extended joint-support suppression test to persistence/remerge family,
  - added markdown assertions for persistence/remerge section and prefixed rows.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add post-trigger persistence / re-merge lifetime metrics.`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

2. S19 artifact build:
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1`

3. Projection diff disclosure (`S18` -> `S19`):
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S18/v21-section6-levelb-interface-concentration-2026-03-09-r2/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S18_r2_vs_S19_r1_drop_generated_at_utc","no_diff":false}`
    - differing top-level keys: `["levelb_split_metrics","section11_checks","section12_watchlist"]`

4. S19 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json`, emit `outputs/S19/v21-s19-manifest-index-2026-03-09-r1`)
- `sha256sum outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1/v21_root_manifest_v1.json outputs/S19/v21-s19-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

### Key Outcomes

1. Fifth diagnostic family is now active:
- `post_trigger_persistence_remerge_lifetime` emitted with per-cell and aggregate persistence/remerge witnesses.

2. Joint-support lock remains explicit and strict:
- persistence/remerge observed requires support from all prior families + routeb.
- `standalone_levelc_proxy_forbidden = true` retained.

3. Summary readability remains controlled under five-family coexistence:
- family rollup stays concise,
- per-cell lines remain family-prefixed.

4. Hard checks pass:
- `section11_checks.all_pass = true`,
- `persistence_remerge_metrics_present_hard_check_pass = true`.

5. Checklist progress:
- Section-6 row completed:
  - `Add post-trigger persistence / re-merge lifetime metrics.`

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S19.

### Persistent Artifact Evidence Paths

S19 positive root:
- `outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S19 manifest index:
- `outputs/S19/v21-s19-manifest-index-2026-03-09-r1/reports/v21_s19_manifest_index_v1.json`

S19 root manifest hashes:
- `outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `534088a7192800d63584e74f3c265bebf6e90abc9b7456d4b8db7de6e008345d`
- `outputs/S19/v21-s19-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `35036f7855b8a899fb80794d800d953528d5522721e6ec4d82eb287c68570d16`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- persistence/remerge remains Level-B phenomenology diagnostics only.

2. Joint-support boundary:
- this family is explicitly non-standalone and tied to prior families.

3. Summary-surface readability:
- family rollup + prefixed per-cell lines remain in force.

### Branch State Lock

Workspace lock snapshot at S19 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S19/...`.

### Next Session Entry Point

S20 target:
1. implement sixth Section-6 enrichment primitive (identity-mediated stabilization signatures),
2. keep five-family joint-support interpretation lock active,
3. retain non-promotion/fail-closed semantics under policy `v21_section6_levelb_split_report_gate_v2`.

## Session S20 - Section-6 Sixth Metric Enrichment (Identity-Mediated Stabilization Signatures) (2026-03-09)

### Goal

Implement identity-mediated stabilization signatures as the sixth Section-6 diagnostic family while preserving report coherence:
1. keep family rollup compact,
2. keep joint-support logic readable in JSON and markdown,
3. prevent any standalone family from acting as a Level-C proxy.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added `levelb_split_metrics.identity_mediated_stabilization_signatures`,
  - added `levelb_split_metrics.joint_support_contract`,
  - added hard check:
    - `identity_stabilization_metrics_present_hard_check_pass`,
  - added watchlist key:
    - `identity_stabilization_not_observed_any_cell`,
  - markdown updated with:
    - compact family rollup line for identity stabilization,
    - dedicated identity-stabilization section,
    - explicit joint-support contract section,
    - family-prefixed per-cell lines for identity stabilization.
- `tests/test_v21_section6_levelb_split_report.py`
  - expanded Section-5 fixture with `identity_prunes_step_total`,
  - added pass-path assertions for identity stabilization + joint-support contract,
  - added warn-path assertions for identity stabilization watchlist behavior,
  - extended broken-support test to verify identity stabilization suppression,
  - added markdown assertions for identity section, rollup key, and per-cell family-prefixed identity lines.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add identity-mediated stabilization signatures`.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context + inspection:
- `git status --short`
- `rg -n "identity_mediated_stabilization|Joint Support Contract|identity_stabilization" experiments/scripts/v21_section6_levelb_split_report.py tests/test_v21_section6_levelb_split_report.py`
- `ls -1 outputs | rg '^S(19|20)$' || true`
- `sed -n '1,260p' tests/test_v21_section6_levelb_split_report.py`
- `sed -n '260,620p' tests/test_v21_section6_levelb_split_report.py`
- `sed -n '680,930p' experiments/scripts/v21_section6_levelb_split_report.py`
- `sed -n '930,1165p' experiments/scripts/v21_section6_levelb_split_report.py`
- `sed -n '1165,1295p' experiments/scripts/v21_section6_levelb_split_report.py`
- `rg -n "identity_prunes_step_total|identity_births_step_total|key_metrics" experiments/scripts/v21_section5_levela_diagnostics.py`
- `rg -n "S20|Section 6|identity-mediated|stabilization" experiments/papers/21A-Sparks-ImplementationChecklist.md experiments/papers/21-Sparks-GapAndPlan.md`
- `sed -n '312,360p' experiments/papers/21A-Sparks-ImplementationChecklist.md`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S20 artifact build:
- `mkdir -p outputs/S20`
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1`

4. Projection diff disclosure (`S19` -> `S20`):
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S19/v21-section6-levelb-persistence-remerge-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S19_r1_vs_S20_r1_drop_generated_at_utc","no_diff":false,"differing_top_level_keys":["levelb_split_metrics","section11_checks","section12_watchlist"]}`

5. S20 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write `file_hashes.sha256` and `v21_root_manifest_v1.json` for S20 report root and S20 manifest-index root)
- `sha256sum outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1/v21_root_manifest_v1.json outputs/S20/v21-s20-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

6. Checklist + evidence spot-check:
- `./venv/bin/python - <<'PY' ...` (print `all_pass`, identity aggregate status, joint-support family count, identity watchlist state)
- checklist edit: Section-6 identity-mediated stabilization row marked complete.

### Key Outcomes

1. Sixth Section-6 family is now active and explicit:
- `identity_mediated_stabilization_signatures` emits global inputs, per-cell witnesses, and aggregate status.

2. Joint-support readability and discipline are explicit in both JSON and markdown:
- `joint_support_contract.required_families_in_order` now enumerates all six families.
- `standalone_family_proxy_forbidden = true` remains explicit.

3. Compact rollup preserved:
- one-line family rollup key for identity stabilization added without replacing other families.

4. Hard checks pass:
- `section11_checks.all_pass = true`,
- `identity_stabilization_metrics_present_hard_check_pass = true`.

5. Regression safety remains green:
- Section-6 suite: `12 passed`.
- broader v21 regression slice: `38 passed`.

6. Checklist progress:
- Section-6 item `Add identity-mediated stabilization signatures` is now checked in `21A`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S20.

### Persistent Artifact Evidence Paths

S20 positive root:
- `outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S20 manifest index:
- `outputs/S20/v21-s20-manifest-index-2026-03-09-r1/reports/v21_s20_manifest_index_v1.json`
- `outputs/S20/v21-s20-manifest-index-2026-03-09-r1/reports/v21_s20_manifest_index_v1.md`

S20 root manifest hashes:
- `outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `c01cf9932c88418a902e81c7fed27ac017a6660ff6adf57c32addd413a3d5313`
- `outputs/S20/v21-s20-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `29db35c457fe2088aaca9e746aab9754812a092fa3abef5b1a0040f591bf9b14`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- identity-mediated stabilization remains Level-B phenomenology diagnostics only.

2. Joint-support boundary:
- identity stabilization is explicitly non-standalone and requires all prior family supports.

3. Summary coherence:
- compact family rollup retained,
- no single family replaces joint-support framing,
- family-prefixed per-cell lines remain enforced.

### Branch State Lock

Workspace lock snapshot at S20 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S20/...`.

### Next Session Entry Point

S21 target:
1. continue Section-6 coherence hardening with existing six-family contract,
2. keep family rollup compact and non-dominant,
3. preserve explicit joint-support semantics across JSON + markdown surfaces.

## Session S21 - Section-6 Summary-Surface Coherence Guard (2026-03-09)

### Goal

Harden Section-6 summary coherence as a guard phase (no new metric family):
1. pin six-family JSON rollup/order + joint-support contract,
2. pin markdown compactness and family-prefixed per-cell readability,
3. keep non-promotion and Level-B/Target-1 narrative discipline explicit.

### Changed Files

- `experiments/scripts/v21_section6_levelb_split_report.py`
  - added shared constant `SECTION6_FAMILY_ORDER` and reused it in `joint_support_contract.required_families_in_order`,
  - added markdown `Watchlist` section with explicit:
    - `small_packet_interpretation_risk`,
    - `front_instability_only_risk`,
  - added `standalone_levelc_proxy_forbidden = true` to two-lobe per-cell + aggregate payloads for family-level consistency.
- `tests/test_v21_section6_levelb_split_report.py`
  - added `test_summary_surface_coherence_contract_is_pinned` to pin:
    - fixed six-family order,
    - six-family presence,
    - joint-support contract keys,
    - non-standalone prohibition across families,
    - markdown compact rollup/joint-support/per-cell structure,
    - family-prefixed per-cell lines (2 per family),
    - non-promotion wording + no per-family mini-verdict drift.
  - extended markdown coverage to require `small_packet_interpretation_risk` visibility.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - added and checked Section-6 row:
    - `Add Section-6 summary-surface coherence guard`.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `rg -n "rollup|coherence|family-prefixed|small_packet|watchlist|Section 6|S21" experiments/papers/21A-Sparks-ImplementationChecklist.md experiments/papers/21-Sparks-GapAndPlan.md tests/test_v21_section6_levelb_split_report.py`
- `sed -n '420,520p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `sed -n '520,760p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `sed -n '1,220p' experiments/scripts/v21_section6_levelb_split_report.py`
- `sed -n '420,620p' tests/test_v21_section6_levelb_split_report.py`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S21 artifact build:
- `mkdir -p outputs/S21`
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py build-report --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --section5-levela-report outputs/S13/v21-section5-levela-diagnostics-2026-03-09-r2/reports/v21_section5_levela_diagnostics_v1.json --levelb-config experiments/policies/v21/level_b/level_b_split_config_v1.json --out-dir outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1`

4. Projection diff disclosure (`S20` -> `S21`):
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S20/v21-section6-levelb-identity-stabilization-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - `outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S20_r1_vs_S21_r1_drop_generated_at_utc","no_diff":false,"differing_top_level_keys":["levelb_split_metrics"]}`

5. S21 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write `file_hashes.sha256` and `v21_root_manifest_v1.json` for S21 report root and S21 manifest-index root)
- `sha256sum outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/v21_root_manifest_v1.json outputs/S21/v21-s21-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`

6. Coherence visibility spot-check:
- `rg -n "## Watchlist|small_packet_interpretation_risk|## Diagnostic Family Rollup|## Joint Support Contract|## Per-Cell Diagnostic Lines \(Family-Prefixed\)" outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`
- `find outputs/S21 -maxdepth 3 -type f | sort`

### Key Outcomes

1. S21 coherence guard is active:
- JSON and markdown surface constraints are now pinned by dedicated tests.

2. Summary-surface balance is explicitly guarded:
- compact rollup remains single-section,
- joint-support contract is pinned in order and semantics,
- per-cell lines remain family-prefixed and balanced across six families.

3. Narrative discipline is preserved:
- Level-B/Target-1 + non-promotion wording stays explicit,
- standalone Level-C proxy prohibition remains visible,
- small-packet warning is now visible in markdown summary surface.

4. Hard checks pass:
- `section11_checks.all_pass = true` on S21 artifact,
- section-6 suite: `13 passed`,
- broader v21 regression slice: `39 passed`.

5. Checklist progress:
- new Section-6 coherence-guard row is complete in `21A`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S21 guard test failure:
- `test_summary_surface_coherence_contract_is_pinned` failed on missing aggregate key `standalone_levelc_proxy_forbidden` for the two-lobe family.
2. Reversal/fix:
- patched two-lobe per-cell and aggregate payloads to emit `standalone_levelc_proxy_forbidden = true`.
3. Post-fix verification:
- section-6 suite and broader regression slice both pass.

### Persistent Artifact Evidence Paths

S21 positive root:
- `outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md`

S21 manifest index:
- `outputs/S21/v21-s21-manifest-index-2026-03-09-r1/reports/v21_s21_manifest_index_v1.json`
- `outputs/S21/v21-s21-manifest-index-2026-03-09-r1/reports/v21_s21_manifest_index_v1.md`

S21 root manifest hashes:
- `outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `2bc4b52ec23e67e3e8de28bdd34e03dea78167f9e94be3bf62a7f039cd782bb1`
- `outputs/S21/v21-s21-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `e8aac4faa70c71b4d080be47df832b130ba043f88b183128f05ae67f02317e49`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- no Level-C promotion language added; Section-6 remains Level-B phenomenology.

2. Coherence boundary:
- summary compactness and family balance are now contract-tested.

3. Operational boundary:
- this session is a guard/hardening step only (no additional enrichment family added).

### Branch State Lock

Workspace lock snapshot at S21 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S21/...`.

### Next Session Entry Point

S22 target:
1. keep S21 coherence guard as a mandatory gate for any further Section-6 changes,
2. proceed only with changes that preserve compact rollup and non-dominant family narrative,
3. require explicit policy/schema bump before any contract-level summary-surface expansion.

## Session S22 - Section-6 Packet-Level Summary Coherence Gate (2026-03-09)

### Goal

Operationalize S21 as a reusable packet-level gate:
1. fail-closed checker for Section-6 JSON/markdown coherence surfaces,
2. deterministic rerun witness for gate output,
3. lock S22 artifacts under session-prefixed roots and manifests.

### Changed Files

- `experiments/scripts/v21_section6_summary_coherence_gate.py` (new)
  - added `build-report` flow over existing Section-6 report JSON + markdown,
  - hard checks pin:
    - fixed six-family JSON metric keyset,
    - ordered `joint_support_contract.required_families_in_order`,
    - family-level standalone-proxy prohibition in aggregate + per-cell surfaces,
    - markdown compact structure (single rollup/joint-support/per-cell block),
    - family-prefixed per-cell lines and per-family balance,
    - required non-promotion/Level-B narrative tokens,
    - small-packet warning visibility.
- `experiments/scripts/v21_section6_levelb_split_report.py`
  - two-lobe family now emits `standalone_levelc_proxy_forbidden = true` in per-cell and aggregate surfaces for uniform contract semantics across all six families.
- `tests/test_v21_section6_summary_coherence_gate.py` (new)
  - pass-path test on balanced Section-6 surface,
  - fail-closed test for JSON family-order drift,
  - fail-closed test for markdown per-cell prefix drift.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-6 row:
    - `Add packet-level Section-6 coherence gate report`.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context + targeting:
- `rg -n "\[ \]|\[x\]" experiments/papers/21A-Sparks-ImplementationChecklist.md | sed -n '1,260p'`
- `rg -n "Session S2[0-2]|S22" experiments/papers/21D-Sparks-ExperimentationLog.md`
- `ls experiments/scripts | rg '^v21_.*(gate|guard|section6|section7|section5)'`
- `sed -n '1,280p' experiments/scripts/v21_guardrails.py`
- `sed -n '280,560p' experiments/scripts/v21_guardrails.py`
- `sed -n '328,352p' experiments/papers/21A-Sparks-ImplementationChecklist.md`

2. Validation:
- `python -m py_compile experiments/scripts/v21_section6_summary_coherence_gate.py experiments/scripts/v21_section6_levelb_split_report.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_summary_coherence_gate.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S22 gate builds:
- `mkdir -p outputs/S22`
- `./venv/bin/python experiments/scripts/v21_section6_summary_coherence_gate.py build-report --section6-report-json outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json --section6-report-md outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md --out-dir outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section6_summary_coherence_gate.py build-report --section6-report-json outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.json --section6-report-md outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1/reports/v21_section6_levelb_split_report_v1.md --out-dir outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r2`

4. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r1/reports/v21_section6_summary_coherence_gate_v1.json`
  - `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r2/reports/v21_section6_summary_coherence_gate_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S22_r1_vs_S22_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`

5. S22 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S22 r1/r2 + S22 manifest-index root)
- `sha256sum outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r1/v21_root_manifest_v1.json outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r2/v21_root_manifest_v1.json outputs/S22/v21-s22-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S22 -maxdepth 3 -type f | sort`
- `./venv/bin/python - <<'PY' ...` (spot-check `hard_checks.all_pass` for r1/r2)

### Key Outcomes

1. S22 introduces a standalone packet-level coherence gate artifact:
- `v21_section6_summary_coherence_gate_v1` now enforces summary-surface balance as a first-class checked report.

2. JSON/markdown coherence is now fail-closed at packet level:
- family-order drift, keyset drift, standalone-proxy drift, or markdown prefix/structure drift all fail hard checks.

3. Determinism confirmed for gate report generation:
- r1 vs r2 semantic projection (`generated_at_utc` removed) shows `no_diff=true`.

4. Regression safety remains green:
- new gate tests: `3 passed`,
- combined v21 slice: `42 passed`.

5. Checklist progress:
- Section-6 packet-level coherence gate row is now complete in `21A`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S22.

### Persistent Artifact Evidence Paths

S22 positive roots:
- `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r1/reports/v21_section6_summary_coherence_gate_v1.json`
- `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r1/reports/v21_section6_summary_coherence_gate_v1.md`
- `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r2/reports/v21_section6_summary_coherence_gate_v1.json`
- `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r2/reports/v21_section6_summary_coherence_gate_v1.md`

S22 manifest index:
- `outputs/S22/v21-s22-manifest-index-2026-03-09-r1/reports/v21_s22_manifest_index_v1.json`
- `outputs/S22/v21-s22-manifest-index-2026-03-09-r1/reports/v21_s22_manifest_index_v1.md`

S22 root manifest hashes:
- `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `819dc1962c7c6ffd5947a4900af2e99f3b290bf923f99a6b59b8d89b12ae9e72`
- `outputs/S22/v21-section6-summary-coherence-gate-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `03ff0a1c6b1e43f34bb11bfd313c06704ac99ccb34c69145bc37bce58cb8e7d3`
- `outputs/S22/v21-s22-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `5308bbb11cef188b60e4e74abd7d6d5723820cc2fb34c71528af4d8130e76f3a`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity/semantic boundary:
- no new claim semantics introduced; gate remains Level-B non-promotion control.

2. Summary coherence boundary:
- balance/readability constraints now machine-checked on emitted packet surfaces.

3. Operational discipline:
- S22 is a guard phase; no new metric family was added.

### Branch State Lock

Workspace lock snapshot at S22 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S22/...`.

### Next Session Entry Point

S23 target:
1. keep S22 gate mandatory for all Section-6 edits,
2. move to next open non-Section-6 migration risk (claim-lane CI boundary or consumed-shape drift hardening),
3. retain explicit policy/schema bump rule for any future summary-contract widening.

## Session S23 - Section-8 Claim-Lane Boundary Gate (CI-Enforced, Fail-Closed) (2026-03-09)

### Goal

Move to Paper-21A Section-8 (deliberately deferred claim lane) by adding an automated, fail-closed boundary gate:
1. keep `v19` claim surfaces sealed,
2. block `v21` contamination in claim manifests/lineage,
3. block `v19/p19` claim policy-id reuse on `v21` source/output surfaces,
4. make checks CI-friendly via deterministic tests and report artifacts.

### Changed Files

- `experiments/scripts/v21_section8_claim_lane_boundary.py` (new)
  - emits `v21_section8_claim_lane_boundary_v1` report,
  - checks claim-surface lock integrity against:
    - p18 manifests,
    - `experiments/policies/lineage/v19/*.json`,
    - `experiments/policies/calibration/v19/golden/*.json`,
  - checks no `v21` artifact references appear in claim surfaces,
  - checks `v21` simulator source does not carry `v19/p19` claim policy IDs,
  - checks no `claim_lane_id` contamination in `v21` source and scanned explore outputs,
  - checks scanned explore outputs for disallowed claim-policy-id contamination.
- `tests/test_v21_section8_claim_lane_boundary.py` (new)
  - pass-path boundary test,
  - fail-closed tests for:
    - `v19` claim policy id in `v21` source,
    - `v21` token in claim surfaces,
    - `claim_lane_id` contamination in explore outputs,
    - claim-surface snapshot drift vs lock.
- `experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json` (new)
  - snapshot lock over Section-8 protected claim surfaces,
  - canonical snapshot hash anchored for silent-drift detection.
- `simulations/active/simulation-v21-cuda.py`
  - policy-id rename (no behavior change):
    - `V_GUARD_CLAIM_GATE_POLICY_ID`
    - from `v19_v_guard_claim_gate_pending_calibration`
    - to `v21_v_guard_claim_gate_disabled_explore_v1`
  - rationale: eliminate `v19` claim-policy-id leakage on `v21` explore provenance while preserving `v_guard_claim_gate_enabled = false` semantics.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - Section-8 rows checked:
    - no `v21` claim lane,
    - no `v19` calibration-bundle reuse as `v21` authority,
    - no silent widening of `v19` manifests/lineage,
    - CI-enforced claim-lane boundary checks,
  - Section-11 blocker row checked:
    - `claim-lane CI enforcement`,
  - Initial exit criterion checked:
    - `v19` claim lane remains sealed and unchanged.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context + scope targeting:
- `sed -n '360,430p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `sed -n '1,280p' tests/test_v21_pre_coding_guardrails_smoke.py`
- `rg -n "claim-lane|claim lane|v19_claim_surface|assert_v19_claim_surface_unchanged|build_v19_claim_surface_snapshot|CI" experiments/scripts tests .github .gitlab-ci.yml || true`
- `sed -n '1,260p' experiments/scripts/v20_guardrails.py`
- `sed -n '260,520p' experiments/scripts/v20_guardrails.py`
- `rg -n "V_GUARD_CLAIM_GATE_POLICY_ID|claim_gate" simulations/active/simulation-v21-cuda.py | sed -n '1,220p'`
- `rg -n "claim" simulations/active/simulation-v21-cuda.py | sed -n '1,260p'`

2. Lock generation:
- `./venv/bin/python - <<'PY' ...` (write `experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json`)

3. Validation:
- `python -m py_compile experiments/scripts/v21_section8_claim_lane_boundary.py simulations/active/simulation-v21-cuda.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section8_claim_lane_boundary.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

4. S23 gate builds:
- `mkdir -p outputs/S23`
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py build-report --explore-output-root outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1 --out-dir outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py build-report --explore-output-root outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1 --out-dir outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r2`

5. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
  - `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S23_r1_vs_S23_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`

6. S23 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S23 r1/r2 + S23 manifest-index root)
- `sha256sum outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r1/v21_root_manifest_v1.json outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r2/v21_root_manifest_v1.json outputs/S23/v21-s23-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S23 -maxdepth 3 -type f | sort`
- `./venv/bin/python - <<'PY' ...` (spot-check `hard_checks.all_pass` and lock hash on r1/r2)

### Key Outcomes

1. Section-8 boundary is now CI-enforced with explicit fail-closed checks.
2. `v21` simulator claim-gate policy-id leakage was removed via new policy id:
- `v21_v_guard_claim_gate_disabled_explore_v1`.
3. `v19` claim surfaces now have an explicit lock file and hash anchor.
4. S23 gate artifacts pass all hard checks on deterministic reruns.
5. Section-8 checklist and first-wave/exit guard rows were updated accordingly.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S23.

### Persistent Artifact Evidence Paths

Section-8 lock artifact:
- `experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json`
  - `snapshot_hash_sha256`: `sha256:76883b75e48c0a064bcbb1884126cda87a37929dcaf22331b33917bd1d40b61b`

S23 positive roots:
- `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.md`
- `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.md`

S23 manifest index:
- `outputs/S23/v21-s23-manifest-index-2026-03-09-r1/reports/v21_s23_manifest_index_v1.json`
- `outputs/S23/v21-s23-manifest-index-2026-03-09-r1/reports/v21_s23_manifest_index_v1.md`

S23 root manifest hashes:
- `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `f8b7ad0467a67f6e5c24e5eb2b6fb3cf097759ef913b6f8546345c7314e92c77`
- `outputs/S23/v21-section8-claim-lane-boundary-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `b6352f785a5d1a22ffee1de9c5e87153070398c8805b341d447769f437e81073`
- `outputs/S23/v21-s23-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `26533df81dcb9f8677da66fa9be5e4a96e0beaf51f5bf637bb8182d840b2a5ab`

### Section-12 / 13 Watchlist Check (Applied)

1. Identity/semantic boundary:
- Section-8 changes enforce non-promotion and claim-lane separation; no Level-C expansion was introduced.

2. Migration hygiene:
- claim-surface lock prevents silent widening of `v19` claim manifests/lineage surfaces.

3. Scope discipline:
- this session implements boundary automation; no phenomenology enrichment changes were added.

### Branch State Lock

Workspace lock snapshot at S23 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S23/...`.

### Next Session Entry Point

S24 target:
1. preserve Section-8 gate as mandatory guard in ongoing v21 work,
2. move to remaining deferred checklist items (e.g., Section-3A formula externalization or Section-9 bridge scoping) only under explicit policy/version discipline,
3. keep lock/hash manifest discipline for every new session root.

## Session S24 - Section-8 Boundary Hardening (Source+Artifact Coverage, Exact IDs, Explicit Drift Reasons) (2026-03-09)

### Goal

Apply routine hardening on top of S23 Section-8 gate:
1. cover both source and emitted artifact/report surfaces,
2. keep forbidden claim-policy checks exact-id fail-closed,
3. make lock/hash drift failures explicit and readable,
4. keep `v21` claim-gate policy-id scope pinned to explore-only boundary semantics.

### Changed Files

- `experiments/scripts/v21_section8_claim_lane_boundary.py`
  - expanded explore-surface scanner to include `.json`, `.jsonl`, `.md`, `.txt` (source + report/summary surfaces),
  - added exact-id collector for forbidden claim policy ids from claim-surface JSON files,
  - kept contamination detection on exact policy-id equality (no substring fallback),
  - added explicit scope pin check:
    - `V_GUARD_CLAIM_GATE_POLICY_ID == v21_v_guard_claim_gate_disabled_explore_v1`,
  - added hard checks:
    - `v21_claim_gate_policy_scope_hard_check_pass`,
    - `explore_output_roots_non_empty_hard_check_pass`,
  - added explicit `fail_closed_reasons` list with specific boundary failure reasons,
  - updated scan summary key:
    - `explore_surface_units_scanned`.
- `tests/test_v21_section8_claim_lane_boundary.py`
  - strengthened pass-path expectations (scope pin + empty fail reasons),
  - added/extended fail-closed tests for:
    - source scope drift,
    - markdown/text contamination by forbidden claim policy ids,
    - explicit lock-drift reason text.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked new Section-8 hardening row:
    - source+artifact coverage,
    - exact-id checks,
    - explicit lock-drift fail reasons,
    - scope-pinned `v21` guard policy id.
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section8_claim_lane_boundary.py simulations/active/simulation-v21-cuda.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section8_claim_lane_boundary.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

2. S24 artifact builds:
- `mkdir -p outputs/S24`
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py build-report --explore-output-root outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1 --out-dir outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py build-report --explore-output-root outputs/S21/v21-section6-summary-coherence-guard-2026-03-09-r1 --out-dir outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2`

3. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare:
  - `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
  - `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json`
  - projection: drop `generated_at_utc`
  - result:
    - `{"comparison":"S24_r1_vs_S24_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`

4. S24 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S24 r1/r2 + S24 manifest-index root)
- `sha256sum outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/v21_root_manifest_v1.json outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/v21_root_manifest_v1.json outputs/S24/v21-s24-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S24 -maxdepth 3 -type f | sort`
- `./venv/bin/python - <<'PY' ...` (spot-check hard checks and scan summary on r1)

### Key Outcomes

1. Section-8 boundary now checks both source and emitted artifact/report text surfaces.
2. Forbidden claim-policy detection remains exact-id and fail-closed (no loose substring-only gating).
3. Claim-surface lock drift now emits explicit fail-closed reason text:
- `claim-lane surface drift detected (lock mismatch)`.
4. `v21` claim-gate policy id is scope-pinned in the gate hard checks.
5. Deterministic S24 rerun is semantically stable (`no_diff=true` after timestamp removal).

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S24.

### Persistent Artifact Evidence Paths

S24 positive roots:
- `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.md`
- `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.md`

S24 manifest index:
- `outputs/S24/v21-s24-manifest-index-2026-03-09-r1/reports/v21_s24_manifest_index_v1.json`
- `outputs/S24/v21-s24-manifest-index-2026-03-09-r1/reports/v21_s24_manifest_index_v1.md`

S24 root manifest hashes:
- `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0bcd6e02aa192f69c4e504146bbd4aa8d3d697b33ecc2ecc1291f7b136af397e`
- `outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `1ba7f2400fde468ba9f0895560e2969e71f4e416a4ee34aab936218f35d890b9`
- `outputs/S24/v21-s24-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `3ac270fa577b230a89da7994df698d3c0ec6c434871f01571dd34abb78c92e27`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- no Level-C/claim-lane promotion logic was introduced.

2. Boundary automation:
- source, manifests, lineage/calibration surfaces, and emitted artifact/report surfaces are now jointly scanned.

3. Scope pin discipline:
- `v21` claim-gate policy id is boundary-scoped and machine-checked.

### Branch State Lock

Workspace lock snapshot at S24 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S24/...`.

### Next Session Entry Point

S25 target:
1. keep Section-8 gate + S24 hardening checks mandatory,
2. move to next deferred block under explicit policy discipline (Section-3A or Section-9),
3. retain per-session deterministic rerun disclosure and manifest locking.

## Session S25 - Section-8 Sealed + Section-9 Kickoff (Level-C Bridge Minimum Evidence Scope) (2026-03-09)

### Goal

1. Seal Section-8 fully with explicit closure evidence.
2. Move to Section-9 by defining minimum Level-C bridge evidence in an explicit scoping artifact.

### Changed Files

Section-8 seal artifacts and checks:
- `experiments/policies/v21/claim_lane_templates/v21_claim_lane_template_index_v1.json` (new)
- `experiments/policies/v21/claim_lane_templates/v21_claim_policy_ids_template_v1.json` (new)
- `experiments/policies/v21/claim_lane_templates/v21_claim_threshold_bundle_template_v1.json` (new)
- `experiments/policies/v21/claim_lane_templates/v21_claim_calibration_bundle_template_v1.json` (new)
- `experiments/policies/v21/claim_lane_templates/v21_claim_lineage_freeze_template_v1.json` (new)
- `experiments/policies/v21/claim_lane_templates/v21_claim_nightly_golden_mapping_template_v1.json` (new)
- `experiments/policies/v21/claim_lane_templates/v21_claim_campaign_validation_path_template_v1.json` (new)
- `experiments/scripts/v21_section8_seal.py` (new)
- `tests/test_v21_section8_seal.py` (new)

Section-9 kickoff artifacts:
- `experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json` (new)
- `experiments/scripts/v21_section9_levelc_bridge_scope.py` (new)
- `tests/test_v21_section9_levelc_bridge_scope.py` (new)

Checklist/log updates:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - Section-8 final row checked (template namespace exists).
  - Section-9 first row checked (minimum evidence defined).
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section8_seal.py experiments/scripts/v21_section9_levelc_bridge_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

2. S25 report builds:
- `mkdir -p outputs/S25`
- `./venv/bin/python experiments/scripts/v21_section8_seal.py build-report --section8-gate-report outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --section8-gate-report-rerun outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json --out-dir outputs/S25/v21-section8-seal-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section8_seal.py build-report --section8-gate-report outputs/S24/v21-section8-boundary-hardening-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --section8-gate-report-rerun outputs/S24/v21-section8-boundary-hardening-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json --out-dir outputs/S25/v21-section8-seal-2026-03-09-r2`
- `./venv/bin/python experiments/scripts/v21_section9_levelc_bridge_scope.py build-report --out-dir outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section9_levelc_bridge_scope.py build-report --out-dir outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r2`

3. Determinism disclosures:
- `./venv/bin/python - <<'PY' ...` compare Section-8 seal r1 vs r2 (drop `generated_at_utc`)
  - result: `{"comparison":"S25_section8_seal_r1_vs_r2","no_diff":true,"differing_top_level_keys":[]}`
- `./venv/bin/python - <<'PY' ...` compare Section-9 scope r1 vs r2 (drop `generated_at_utc`)
  - result: `{"comparison":"S25_section9_scope_r1_vs_r2","no_diff":true,"differing_top_level_keys":[]}`

4. S25 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for all S25 roots + S25 manifest-index root)
- `sha256sum outputs/S25/v21-section8-seal-2026-03-09-r1/v21_root_manifest_v1.json outputs/S25/v21-section8-seal-2026-03-09-r2/v21_root_manifest_v1.json outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/v21_root_manifest_v1.json outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r2/v21_root_manifest_v1.json outputs/S25/v21-s25-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S25 -maxdepth 3 -type f | sort`
- `./venv/bin/python - <<'PY' ...` (spot-check Section-8 seal `section8_open_item_count=0` and Section-9 scope evidence-family count)

### Key Outcomes

1. Section-8 is now explicitly sealed:
- Section-8 checklist open-item count in seal report is `0`.
- Seal report hard checks pass.
- Inactive, separately versioned claim-lane template namespace now exists without activating claim lane semantics.

2. Section-9 has started with explicit minimum evidence scope:
- `level_c_bridge_min_evidence_v1` policy defines required evidence families and output-root separation pattern.
- Section-9 scope report hard checks pass.

3. Determinism is confirmed for both new report families:
- Section-8 seal r1/r2: semantic no-diff.
- Section-9 scope r1/r2: semantic no-diff.

4. Regression safety remains green:
- focused new tests: `4 passed`.
- broader v21 slice: `66 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S25.

### Persistent Artifact Evidence Paths

Section-8 seal roots:
- `outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json`
- `outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.md`
- `outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json`
- `outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.md`

Section-9 scope roots:
- `outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json`
- `outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.md`
- `outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r2/reports/v21_section9_levelc_bridge_scope_v1.json`
- `outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r2/reports/v21_section9_levelc_bridge_scope_v1.md`

S25 manifest index:
- `outputs/S25/v21-s25-manifest-index-2026-03-09-r1/reports/v21_s25_manifest_index_v1.json`
- `outputs/S25/v21-s25-manifest-index-2026-03-09-r1/reports/v21_s25_manifest_index_v1.md`

S25 root manifest hashes:
- `outputs/S25/v21-section8-seal-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `da734c6f58bb4ed87fba4ef88670a76aa6a3d4c8d4c1a37e370f3477e012d390`
- `outputs/S25/v21-section8-seal-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `02c8508d8b2db089a87c78bb345c4922304ea309ac0716da1a7af3f372b9e5a0`
- `outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `a2f38629ce9ae273d92b406e035e3a6ebba0f40f1f077ad95b3a127277bdcfcd`
- `outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `30e836fe689ef82c8448dace69ff6c9a0cd359cec0282e23424d5666799520b0`
- `outputs/S25/v21-s25-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `40eda5f7ad3a0c7e7c9cf89aaa89232776cb31b5335848c68ab65b0d4f04e689`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic boundary:
- Section-8 seal and Section-9 scope remain non-promotional and explore-only.

2. Boundary discipline:
- separate, inactive claim-lane templates are explicit but not activated.

3. Scope hygiene:
- Section-9 work is scoping-only; no Level-C certification behavior was introduced.

### Branch State Lock

Workspace lock snapshot at S25 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S25/...`.

### Next Session Entry Point

S26 target:
1. continue Section-9 row 2 feasibility evaluation for explicit split-certification logic,
2. keep Section-8 seal and boundary gates mandatory,
3. retain deterministic rerun + manifest locking discipline on all new Section-9 artifacts.

## Session S26 - Section-9 Split-Certification Feasibility (Scoping Only, Section-8 Precondition Active) (2026-03-09)

### Goal

Advance Section-9 row 2 while keeping Section-8 as an active precondition:
1. evaluate explicit split-certification feasibility in the smooth-reflexive lane,
2. enforce Section-8 seal precondition in the Section-9 feasibility gate,
3. enforce strict Level-C bridge output-root separation,
4. keep bridge prerequisites as prerequisites (not substitutes for Level-C proof).

### Changed Files

Section-9 S26 feasibility implementation:
- `experiments/scripts/v21_section9_split_certification_feasibility.py` (new)
  - consumes:
    - Section-8 seal report,
    - Section-9 minimum-evidence scope report,
    - Level-C bridge minimum-evidence policy,
    - `simulation-v21-cuda.py` source text,
  - enforces hard checks for:
    - Section-8 seal precondition (`all_pass` + open-item count zero),
    - Section-9 scope precondition,
    - bridge-policy schema/scoping,
    - prerequisite-family completeness,
    - prerequisite wording not treated as Level-C proof,
    - output-root separation pattern (`outputs/S*/v21-levelc-bridge-*`),
    - feasibility verdict emission and honesty.
  - emits scoping-only verdict and blockers;
  - currently reports:
    - `feasibility_verdict = not_feasible_without_new_certification_layer`,
    - blocker: `explicit_split_certification_logic_not_implemented`.
- `tests/test_v21_section9_split_certification_feasibility.py` (new)
  - pass-path test,
  - fail-closed tests for:
    - Section-8 precondition failure,
    - output-root separation failure.

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-9 row:
    - `Evaluate whether explicit split-certification logic is feasible in the smooth-reflexive lane.`
  - checked Section-9 row:
    - `Keep any Level-C bridge outputs separate from the initial v21 explore packet family.`

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section9_split_certification_feasibility.py experiments/scripts/v21_section8_seal.py experiments/scripts/v21_section9_levelc_bridge_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

2. S26 artifact builds:
- `mkdir -p outputs/S26`
- `./venv/bin/python experiments/scripts/v21_section9_split_certification_feasibility.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --out-dir outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section9_split_certification_feasibility.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --out-dir outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r2`

3. Determinism disclosures:
- initial compare (drop timestamp only):
  - `./venv/bin/python - <<'PY' ...`
  - result:
    - `{"comparison":"S26_r1_vs_S26_r2_drop_generated_at_utc","no_diff":false,"differing_top_level_keys":["inputs"]}`
- corrected semantic projection compare (drop timestamp + `inputs.output_root` identity field):
  - `./venv/bin/python - <<'PY' ...`
  - result:
    - `{"comparison":"S26_r1_vs_S26_r2_drop_generated_at_utc_and_inputs.output_root","no_diff":true,"differing_top_level_keys":[]}`

4. S26 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S26 r1/r2 + S26 manifest-index root)
- `sha256sum outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/v21_root_manifest_v1.json outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r2/v21_root_manifest_v1.json outputs/S26/v21-s26-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S26 -maxdepth 3 -type f | sort`
- `./venv/bin/python - <<'PY' ...` (spot-check precondition/output-separation/prerequisite semantics/verdict)

### Key Outcomes

1. Section-9 row 2 is now implemented and evidence-backed as scoping-only feasibility.
2. Section-8 seal is now an explicit, machine-checked precondition in S26 feasibility reports.
3. Level-C bridge output-root separation is hard-checked and passed in S26 roots.
4. Bridge prerequisites are explicitly treated as minimum scoping prerequisites, not Level-C proof.
5. Current honest feasibility result is negative (as expected for present branch state):
- split-certification logic is not yet implemented, so Level-C bridge remains not feasible without new certification layer.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial deterministic comparison was over-strict on root identity fields:
- Attempt: compare S26 r1 vs r2 dropping only `generated_at_utc`.
- Result: `no_diff=false` due intentional `inputs.output_root` difference across immutable roots.
2. Reversal/fix:
- reran semantic-projection diff dropping both `generated_at_utc` and `inputs.output_root`.
- Result: `no_diff=true`.

### Persistent Artifact Evidence Paths

S26 positive roots:
- `outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/reports/v21_section9_split_certification_feasibility_v1.json`
- `outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/reports/v21_section9_split_certification_feasibility_v1.md`
- `outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r2/reports/v21_section9_split_certification_feasibility_v1.json`
- `outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r2/reports/v21_section9_split_certification_feasibility_v1.md`

S26 manifest index:
- `outputs/S26/v21-s26-manifest-index-2026-03-09-r1/reports/v21_s26_manifest_index_v1.json`
- `outputs/S26/v21-s26-manifest-index-2026-03-09-r1/reports/v21_s26_manifest_index_v1.md`

S26 root manifest hashes:
- `outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `c457377d95313d8fb796d258a8000b38da91e8d71f14fbeaafa9117f87beb012`
- `outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `039551831fe5a9db689267a58e7144f74f5e1bc9eaabb04d54cf959af995599f`
- `outputs/S26/v21-s26-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `84e4e9704fc38e618006c787cbb5e73e64acafee266f6fe7317ee430b044b566`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-9 remains bridge-scoping (non-claiming).
2. Required evidence families remain prerequisites, not substitutes for Level-C proof.
3. Output-root separation is hard-checked under `v21-levelc-bridge-*` roots.
4. Section-8 seal remains active precondition for Section-9 feasibility reporting.

### Branch State Lock

Workspace lock snapshot at S26 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S26/...`.

### Next Session Entry Point

S27 target:
1. continue Section-9 row 3 (basin-count/topology transition diagnostics scoping),
2. keep Section-8 seal and Section-9 separation checks mandatory,
3. preserve scoping-only language and deterministic manifest discipline.

## Session S27 - Section-9 Topology/Basin-Transition Diagnostics Scoping (Bridge-Only, Section-8 Precondition Active) (2026-03-09)

### Goal

Advance Section-9 row 3 while preserving the Section-8 boundary as an active precondition:
1. add a versioned topology/basin-transition diagnostics scoping policy,
2. add a Section-9 S27 scoping gate that is fail-closed on policy/schema/wording discipline,
3. keep Level-C bridge outputs strictly separated under `outputs/S*/v21-levelc-bridge-*`,
4. keep bridge work explicitly non-promotional and non-claiming.

### Changed Files

Section-9 S27 implementation:
- `experiments/policies/v21/level_c_bridge/level_c_bridge_topology_transition_scope_v1.json` (new)
  - defines bridge-only topology diagnostics scope, allowed proxy surfaces, required metadata fields, output-root pattern, versioning contract, and explicit non-goals.
- `experiments/scripts/v21_section9_topology_transition_scope.py` (new)
  - consumes:
    - Section-8 seal report,
    - Section-9 level-c bridge scope report,
    - bridge minimum-evidence policy,
    - topology-transition scope policy,
  - enforces hard checks for:
    - Section-8 precondition (`schema_id`, `all_pass`, open-item count zero),
    - Section-9 scope precondition (`schema_id`, `all_pass`),
    - bridge-policy schema/status + topology family presence,
    - prerequisites-not-substitutes wording lock,
    - topology policy schema/status exactness,
    - topology scope guard (`bridge_scoping_only=true`, `non_promotion=true`),
    - proxy-surface discipline (count + proxy naming),
    - required metadata field presence,
    - topology non-goals completeness,
    - versioning-contract completeness,
    - required output-root pattern + emitted root separation.
- `tests/test_v21_section9_topology_transition_scope.py` (new)
  - pass-path test,
  - fail-closed tests for:
    - incomplete topology non-goals,
    - non-proxy surface naming.

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-9 row:
    - `Add basin-count approximation or support-topology transition diagnostics only if they can be versioned honestly.`

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section9_topology_transition_scope.py experiments/scripts/v21_section9_split_certification_feasibility.py experiments/scripts/v21_section9_levelc_bridge_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_seal.py`

2. S27 artifact builds:
- `mkdir -p outputs/S27`
- `./venv/bin/python experiments/scripts/v21_section9_topology_transition_scope.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --bridge-policy experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json --topology-policy experiments/policies/v21/level_c_bridge/level_c_bridge_topology_transition_scope_v1.json --out-dir outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section9_topology_transition_scope.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --bridge-policy experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json --topology-policy experiments/policies/v21/level_c_bridge/level_c_bridge_topology_transition_scope_v1.json --out-dir outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r2`

3. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare S27 r1 vs r2 dropping `generated_at_utc` and `inputs.output_root`
  - result: `{"comparison":"S27_r1_vs_S27_r2_drop_generated_at_utc_and_inputs.output_root","no_diff":true,"differing_top_level_keys":[]}`

4. S27 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S27 r1/r2 + S27 manifest-index root)
- `sha256sum outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/v21_root_manifest_v1.json outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r2/v21_root_manifest_v1.json outputs/S27/v21-s27-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S27 -maxdepth 3 -type f | sort`
- `jq '.hard_checks,.summary' outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/reports/v21_section9_topology_transition_scope_v1.json`

5. Broader regression slice:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

### Key Outcomes

1. Section-9 row 3 is now implemented as bridge-scoping only with explicit versioned policy and fail-closed checks.
2. Section-8 seal remains an active precondition in S27 and passes.
3. Output-root separation remains hard and passed under `outputs/S27/v21-levelc-bridge-*`.
4. Required-evidence-family semantics remain prerequisites, not substitutes for Level-C proof.
5. S27 hard checks are all-pass and topology scoping is marked ready without introducing claim-lane semantics.
6. Regression safety remains green:
- focused Section-9/Section-8 set: `10 passed`.
- broader v21 slice: `72 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S27.

### Persistent Artifact Evidence Paths

S27 topology scope roots:
- `outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/reports/v21_section9_topology_transition_scope_v1.json`
- `outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/reports/v21_section9_topology_transition_scope_v1.md`
- `outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r2/reports/v21_section9_topology_transition_scope_v1.json`
- `outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r2/reports/v21_section9_topology_transition_scope_v1.md`

S27 manifest index:
- `outputs/S27/v21-s27-manifest-index-2026-03-09-r1/reports/v21_s27_manifest_index_v1.json`
- `outputs/S27/v21-s27-manifest-index-2026-03-09-r1/reports/v21_s27_manifest_index_v1.md`

S27 root manifest hashes:
- `outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `fe52486119cea29984a6181482f774d14b270921fd505a267f99abd885193ef1`
- `outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `7cb7067a97fe97bedb961f24c0d09fd229c9fa493da641c04e766aa3889541d4`
- `outputs/S27/v21-s27-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `57834c8100fc2812b1577c0027f7441faee9f5c1fd1055693381d265ff279874`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-9 remains bridge-scoping, not bridge-claiming.
2. Required evidence families remain minimum prerequisites only.
3. Output-root separation remains strict and enforced.
4. Section-8 seal remains active precondition, not historical-only relic.

### Branch State Lock

Workspace lock snapshot at S27 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S27/...`.

### Next Session Entry Point

S28 target:
1. continue Section-9 row 4 (stronger critical-point diagnostics scoping) only with explicit semantics + tests,
2. keep Section-8 seal and Section-9 separation checks mandatory,
3. preserve bridge-scoping-only language and deterministic manifest discipline.

## Session S28 - Section-9 Critical-Point Diagnostics Scoping (Bridge-Only, Section-8 Precondition Active) (2026-03-09)

### Goal

Advance Section-9 row 4 while preserving Section-8 as active precondition and Section-9 bridge-only discipline:
1. add a versioned critical-point diagnostics scoping policy,
2. add a fail-closed S28 gate with explicit/testable semantics,
3. enforce strict proxy naming and non-goal visibility on human-facing outputs,
4. keep output-root separation exclusive under `outputs/S*/v21-levelc-bridge-*`.

### Changed Files

Section-9 S28 implementation:
- `experiments/policies/v21/level_c_bridge/level_c_bridge_critical_point_scope_v1.json` (new)
  - defines bridge-only critical-point diagnostics scope, strict proxy surface list, required metadata, strict output-root separation contract, versioning contract, and explicit non-goals.
- `experiments/scripts/v21_section9_critical_point_scope.py` (new)
  - consumes:
    - Section-8 seal report,
    - Section-9 level-c bridge scope report,
    - bridge minimum-evidence policy,
    - critical-point scope policy,
  - enforces hard checks for:
    - Section-8 precondition (`schema_id`, `all_pass`, open-item count zero),
    - Section-9 scope precondition (`schema_id`, `all_pass`),
    - bridge-policy schema/status + critical-point family presence,
    - prerequisites-not-substitutes wording lock,
    - critical-policy schema/status exactness,
    - scope guard (`bridge_scoping_only=true`, `non_promotion=true`),
    - strict proxy naming (`critical_*_proxy`),
    - required metadata exact set,
    - non-goals completeness,
    - non-goals visibility in summary/markdown,
    - versioning-contract completeness,
    - required output-root pattern and forbidden-pattern lock,
    - emitted root is not in forbidden output families.
- `tests/test_v21_section9_critical_point_scope.py` (new)
  - pass-path test,
  - fail-closed tests for:
    - relaxed/broadened proxy naming,
    - forbidden output-pattern drift,
  - human-facing check:
    - markdown includes explicit non-goals section and non-goal sentences.

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-9 row:
    - `Add stronger critical-point diagnostics only if their semantics are explicit and testable.`

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation:
- `python -m py_compile experiments/scripts/v21_section9_critical_point_scope.py experiments/scripts/v21_section9_topology_transition_scope.py experiments/scripts/v21_section9_split_certification_feasibility.py experiments/scripts/v21_section9_levelc_bridge_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_critical_point_scope.py tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_seal.py`

2. S28 artifact builds:
- `mkdir -p outputs/S28`
- `./venv/bin/python experiments/scripts/v21_section9_critical_point_scope.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --bridge-policy experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json --critical-policy experiments/policies/v21/level_c_bridge/level_c_bridge_critical_point_scope_v1.json --out-dir outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section9_critical_point_scope.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --bridge-policy experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json --critical-policy experiments/policies/v21/level_c_bridge/level_c_bridge_critical_point_scope_v1.json --out-dir outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r2`

3. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare S28 r1 vs r2 dropping `generated_at_utc` and `inputs.output_root`
  - result: `{"comparison":"S28_r1_vs_S28_r2_drop_generated_at_utc_and_inputs.output_root","no_diff":true,"differing_top_level_keys":[]}`

4. S28 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S28 r1/r2 + S28 manifest-index root)
- `sha256sum outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/v21_root_manifest_v1.json outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r2/v21_root_manifest_v1.json outputs/S28/v21-s28-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S28 -maxdepth 3 -type f | sort`
- `jq '.hard_checks,.summary' outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/reports/v21_section9_critical_point_scope_v1.json`

5. Broader regression slice:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_critical_point_scope.py tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

### Key Outcomes

1. Section-9 row 4 is now implemented as bridge-scoping only with explicit/testable critical-point semantics.
2. Critical proxy naming is locked narrowly (`critical_*_proxy`) and enforced fail-closed.
3. Non-goals are now explicit in both JSON summary and markdown human-facing output.
4. Versioning contract is strict and fail-closed for critical-point policy expansion drift.
5. Output-root separation remains exclusive and enforced via required/forbidden pattern checks.
6. S28 hard checks are all-pass with no claim-lane promotion behavior.
7. Regression safety remains green:
- focused Section-9/Section-8 set: `14 passed`.
- broader v21 slice: `76 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt or reversal occurred in S28.

### Persistent Artifact Evidence Paths

S28 critical-point scope roots:
- `outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/reports/v21_section9_critical_point_scope_v1.json`
- `outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/reports/v21_section9_critical_point_scope_v1.md`
- `outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r2/reports/v21_section9_critical_point_scope_v1.json`
- `outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r2/reports/v21_section9_critical_point_scope_v1.md`

S28 manifest index:
- `outputs/S28/v21-s28-manifest-index-2026-03-09-r1/reports/v21_s28_manifest_index_v1.json`
- `outputs/S28/v21-s28-manifest-index-2026-03-09-r1/reports/v21_s28_manifest_index_v1.md`

S28 root manifest hashes:
- `outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `98cdce462d06deb75b477095cab59b0b3fb9882beb1fb9836609c17d03d56066`
- `outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `3d7f8b1ded8d7b68094d6c9f04e5c12d59dbf11de1ba7678a8a4246f2ee0f379`
- `outputs/S28/v21-s28-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `07c5c7d13899e09f438a3fe2970230aa59c26573b68e794f4141df633d664956`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-9 remains bridge-scoping, not bridge-claiming.
2. Proxy naming discipline is narrow and versioned.
3. Non-goals stay visible on human-facing markdown/report surfaces.
4. Versioning contract remains strict and fail-closed.
5. Output-root separation remains exclusive to bridge roots.
6. Section-8 seal remains active precondition.

### Branch State Lock

Workspace lock snapshot at S28 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S28/...`.

### Next Session Entry Point

S29 target:
1. close Section-9 acceptance mapping against rows 1-5 and S25-S28 evidence,
2. retain bridge-scoping-only language and active Section-8 precondition,
3. prepare explicit handoff note for any future claim-lane wave as separate versioned program.

## Session S29 - Section-9 Seal and Acceptance Mapping Closure (Bridge-Only, Section-8 Precondition Active) (2026-03-09)

### Goal

Seal Section-9 by mapping every checklist row (1-5) to explicit S25-S28 evidence while keeping Section-8 as active precondition:
1. add an S29 seal report that is fail-closed on checklist/report/root drift,
2. enforce bridge-scoping-only semantics and non-promotion wording,
3. keep output-root separation exclusive for bridge artifacts,
4. produce deterministic reruns and manifest-locked roots.

### Changed Files

Section-9 S29 seal implementation:
- `experiments/scripts/v21_section9_seal.py` (new)
  - consumes:
    - Section-8 seal report (S25),
    - Section-9 scope report (S25),
    - Section-9 split-feasibility report (S26),
    - Section-9 topology scope report (S27),
    - Section-9 critical-point scope report (S28),
    - Section-9 checklist rows in `21A`,
  - emits acceptance mapping rows 1-5 with evidence paths and pass flags,
  - enforces hard checks for:
    - Section-8 precondition (`schema_id`, `all_pass`, open-item count zero),
    - schema-id exactness for all Section-9 inputs,
    - all input reports hard-check pass,
    - checklist completeness for all required Section-9 rows,
    - per-row acceptance mapping pass,
    - bridge output-root required-pattern + forbidden-pattern checks,
    - output-root separation for the S29 seal root itself.
- `tests/test_v21_section9_seal.py` (new)
  - pass-path test,
  - fail-closed tests for:
    - unchecked Section-9 row,
    - non-bridge/non-separated output root,
    - Section-8 precondition failure.

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation (initial):
- `python -m py_compile experiments/scripts/v21_section9_seal.py experiments/scripts/v21_section9_critical_point_scope.py experiments/scripts/v21_section9_topology_transition_scope.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_seal.py tests/test_v21_section9_critical_point_scope.py tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_seal.py`

2. S29 artifact builds:
- `mkdir -p outputs/S29`
- `./venv/bin/python experiments/scripts/v21_section9_seal.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --section9-feasibility-report outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/reports/v21_section9_split_certification_feasibility_v1.json --section9-topology-report outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/reports/v21_section9_topology_transition_scope_v1.json --section9-critical-report outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/reports/v21_section9_critical_point_scope_v1.json --checklist experiments/papers/21A-Sparks-ImplementationChecklist.md --out-dir outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section9_seal.py build-report --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --section9-scope-report outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json --section9-feasibility-report outputs/S26/v21-levelc-bridge-split-cert-feasibility-2026-03-09-r1/reports/v21_section9_split_certification_feasibility_v1.json --section9-topology-report outputs/S27/v21-levelc-bridge-topology-transition-scope-2026-03-09-r1/reports/v21_section9_topology_transition_scope_v1.json --section9-critical-report outputs/S28/v21-levelc-bridge-critical-point-scope-2026-03-09-r1/reports/v21_section9_critical_point_scope_v1.json --checklist experiments/papers/21A-Sparks-ImplementationChecklist.md --out-dir outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2`

3. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare S29 r1 vs r2 dropping `generated_at_utc` and `inputs.output_root`
  - result: `{"comparison":"S29_r1_vs_S29_r2_drop_generated_at_utc_and_inputs.output_root","no_diff":true,"differing_top_level_keys":[]}`

4. S29 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for S29 r1/r2 + S29 manifest-index root)
- `sha256sum outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1/v21_root_manifest_v1.json outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/v21_root_manifest_v1.json outputs/S29/v21-s29-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S29 -maxdepth 3 -type f | sort`
- `jq '.hard_checks,.summary,.checklist' outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1/reports/v21_section9_seal_v1.json`

5. Broader regression slice:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section9_seal.py tests/test_v21_section9_critical_point_scope.py tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py tests/test_v21_pre_coding_guardrails_smoke.py`

### Key Outcomes

1. Section-9 is now sealed by an explicit acceptance mapping report that covers all rows 1-5 against S25-S28 artifacts.
2. Section-8 seal remains active precondition and is enforced in S29 hard checks.
3. Section-9 checklist rows are all checked and mapped (`section9_rows_checked=5`, `section9_open_row_count=0`).
4. Bridge-only scope/non-promotion semantics remain explicit in summary/report surfaces.
5. Output-root separation remains exclusive and enforced across inspected S25-S28 bridge roots.
6. S29 hard checks are all-pass and acceptance mapping is complete.
7. Regression safety remains green:
- focused Section-9/Section-8 set: `18 passed`.
- broader v21 slice: `80 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S29 test pass-path failed because the bridge-root matcher was too strict for existing S25 naming:
- Attempt: `OUT_ROOT_RE = ^outputs/S\d+/v21-levelc-bridge-[a-z0-9-]+$`
- Result: false negative on valid scope root `outputs/S25/v21-section9-levelc-bridge-scope-...`.
2. Reversal/fix:
- Updated matcher to allow the existing bridge-compatible scope prefix:
  - `^outputs/S\d+/v21-(section9-)?levelc-bridge-[a-z0-9-]+$`
- Reran focused tests and all passed.

### Persistent Artifact Evidence Paths

S29 seal roots:
- `outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1/reports/v21_section9_seal_v1.json`
- `outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1/reports/v21_section9_seal_v1.md`
- `outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json`
- `outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.md`

S29 manifest index:
- `outputs/S29/v21-s29-manifest-index-2026-03-09-r1/reports/v21_s29_manifest_index_v1.json`
- `outputs/S29/v21-s29-manifest-index-2026-03-09-r1/reports/v21_s29_manifest_index_v1.md`

S29 root manifest hashes:
- `outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `76c69bc2842befe7c0db5543870c93b530c51be9759fdcefb354c78e4acef79b`
- `outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `a389f2f2072c36af4952c8946fe5d962bc44746e505b874f7b713e69077c8d96`
- `outputs/S29/v21-s29-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `39569dd43255e5454c2c3e373285fb73342bae83f9811b7f5a924db809d10138`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-9 stays bridge-scoping, not bridge-claiming.
2. Required evidence families remain prerequisites, not substitutes for Level-C proof.
3. Output-root separation remains hard and exclusive for bridge evidence.
4. Section-8 seal remains active precondition, not historical-only relic.

### Branch State Lock

Workspace lock snapshot at S29 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S29/...`.

### Next Session Entry Point

S30 target:
1. start Section-11/priority-order closeout mapping (remaining open items outside Section-9),
2. keep Section-8/Section-9 seals active as prerequisite gates,
3. preserve bridge-scoping-only language with explicit non-promotion constraints.

## Session S30 - Section-3A Formula Parameterization Implementation (2026-03-09)

### Goal

Complete Section-3A by moving spark-threshold formula defaults from implicit literals to explicit, policy-versioned runtime controls while preserving baseline behavior:
1. externalize closure-local spark-threshold affine coefficients,
2. add explicit policy id + canonical hash provenance,
3. emit resolved coefficients in authoritative runtime surfaces,
4. add fail-closed tests for baseline equivalence and formula-wiring drift.

### Changed Files

Section-3A policy/helper/runtime:
- `experiments/policies/v21/spark/spark_threshold_affine_formula_v1.json` (new)
  - new policy id: `v21_spark_threshold_affine_formula_v1`.
  - explicit formula expression and resolved defaults.
- `simulations/helpers/v21_spark_threshold_formula.py` (new)
  - canonical defaults and formula expression,
  - fail-closed coefficient validation,
  - canonical payload/hash helpers.
- `simulations/active/simulation-v21-cuda.py` (updated)
  - new CLI controls:
    - `--spark-threshold-base` (default `0.5`),
    - `--spark-threshold-closure-slope` (default `0.35`),
  - new fail-closed validation for coefficient ranges,
  - spark-threshold computation now parameterized:
    - `spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local`,
  - new authoritative provenance echo in both snapshot metadata and `run_summary`:
    - `spark_threshold_policy_id`,
    - `spark_threshold_policy_hash`,
    - `spark_threshold_policy_hash_canonicalization`,
    - `spark_threshold_formula`,
    - `spark_threshold_base`,
    - `spark_threshold_closure_slope`.

Section-3/4 guardrail alignment:
- `experiments/scripts/v21_guardrails.py` (updated)
  - required `run_summary` key/type contract now includes Section-3A formula provenance keys.
- `experiments/scripts/v21_section3_spark_path_inventory.py` (updated)
  - `spark_threshold_affine_formula` reclassified to `exposed_runtime_parameter`,
  - token evidence updated for externalized controls/provenance,
  - 3A status moved from future-work to `implemented_s30` summary.
- `experiments/scripts/v21_section4_semantic_naming_audit.py` (updated)
  - allowlist updated for newly introduced Section-3A spark-threshold provenance identifiers.

Section-3A audit/testing:
- `experiments/scripts/v21_section3a_formula_parameterization.py` (new)
  - Section-3A audit report generator with hard checks for:
    - source formula wiring,
    - policy schema/id/expression/defaults,
    - canonical hash stability,
    - baseline default equivalence,
    - fail-closed invalid-coefficient handling,
    - run_summary + snapshot provenance token presence.
- `tests/test_v21_spark_threshold_formula_helper.py` (new)
- `tests/test_v21_section3a_formula_parameterization.py` (new)
- `tests/test_v21_section3_spark_path_inventory.py` (updated)
- `tests/test_v21_pre_coding_guardrails_smoke.py` (updated)

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked all Section-3A rows:
    - externalization,
    - policy id/versioning,
    - provenance echo,
    - fail-closed tests.

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Compile + focused validation:
- `python -m py_compile simulations/helpers/v21_spark_threshold_formula.py experiments/scripts/v21_section3a_formula_parameterization.py experiments/scripts/v21_section3_spark_path_inventory.py experiments/scripts/v21_guardrails.py simulations/active/simulation-v21-cuda.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_spark_threshold_formula_helper.py tests/test_v21_section3a_formula_parameterization.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_pre_coding_guardrails_smoke.py`

2. Broader regression slice:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_spark_threshold_formula_helper.py tests/test_v21_section3a_formula_parameterization.py tests/test_v21_section3_spark_path_inventory.py tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v21_section9_seal.py tests/test_v21_section9_critical_point_scope.py tests/test_v21_section9_topology_transition_scope.py tests/test_v21_section9_split_certification_feasibility.py tests/test_v21_section8_seal.py tests/test_v21_section9_levelc_bridge_scope.py tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section6_summary_coherence_gate.py tests/test_v21_section6_levelb_split_report.py tests/test_v21_section5_levela_diagnostics.py tests/test_v21_dt_collapse_routeb_reports.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section4_semantic_naming_audit.py tests/test_v21_output_hygiene.py tests/test_v21_section2_runner_audit.py tests/test_run_v21_readback_persistence_controls.py`

3. S30 artifact builds:
- `mkdir -p outputs/S30`
- `./venv/bin/python experiments/scripts/v21_section3a_formula_parameterization.py build-report --sim-source simulations/active/simulation-v21-cuda.py --formula-policy experiments/policies/v21/spark/spark_threshold_affine_formula_v1.json --out-dir outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section3a_formula_parameterization.py build-report --sim-source simulations/active/simulation-v21-cuda.py --formula-policy experiments/policies/v21/spark/spark_threshold_affine_formula_v1.json --out-dir outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r2`
- `./venv/bin/python experiments/scripts/v21_section3_spark_path_inventory.py build-report --sim-source simulations/active/simulation-v21-cuda.py --out-dir outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section3_spark_path_inventory.py build-report --sim-source simulations/active/simulation-v21-cuda.py --out-dir outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r2`

4. Determinism disclosures:
- `./venv/bin/python - <<'PY' ...` compare S30 3A r1 vs r2 dropping `generated_at_utc`
  - result: `{"comparison":"S30_section3a_r1_vs_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`
- `./venv/bin/python - <<'PY' ...` compare S30 Section-3 inventory refresh r1 vs r2 dropping `generated_at_utc`
  - result: `{"comparison":"S30_section3_inventory_r1_vs_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`

5. S30 manifest/index lock:
- `./venv/bin/python - <<'PY' ...` (write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for all S30 roots + S30 manifest-index root)
- `sha256sum outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r1/v21_root_manifest_v1.json outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r2/v21_root_manifest_v1.json outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r1/v21_root_manifest_v1.json outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r2/v21_root_manifest_v1.json outputs/S30/v21-s30-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S30 -maxdepth 3 -type f | sort`
- `jq '.hard_checks,.summary' outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r1/reports/v21_section3a_formula_parameterization_v1.json`
- `jq '.hard_checks,.future_work_3a' outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.json`

### Key Outcomes

1. Section-3A is implemented with explicit runtime coefficients and policy-traced provenance.
2. New threshold-policy id was introduced (`v21_spark_threshold_affine_formula_v1`) with canonical hash discipline.
3. Baseline behavior is preserved when defaults remain unchanged (`max_abs_delta=0.0` in 3A audit).
4. Fail-closed validation now rejects invalid coefficient ranges.
5. Authoritative runtime surfaces now include resolved formula coefficients + policy/hash metadata.
6. Section-3 inventory now records formula parameterization as implemented (`scope=implemented_s30`).
7. Regression safety remains green:
- focused Section-3A set: `22 passed`.
- broader slice: `87 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S30 report build failed due import path issue:
- Attempt: run `v21_section3a_formula_parameterization.py` directly.
- Failure: `ModuleNotFoundError: No module named 'simulations'`.
- Reversal/fix: added repo-root `sys.path` injection at script start.

2. Initial token checks were over-strict for multiline argparse declarations:
- Attempt: token match used `parser.add_argument("--spark-threshold-...")` string.
- Failure: false missing-token detection in tests/inventory.
- Reversal/fix: token checks switched to robust argument-literal tokens (`"--spark-threshold-base",`, `"--spark-threshold-closure-slope",`).

3. Section-4 semantic audit initially flagged unresolved new spark-threshold provenance identifiers:
- Failure: unresolved bare spark ids (`spark_threshold_policy_id`, `spark_threshold_policy_hash`, etc.).
- Reversal/fix: added these identifiers to reviewed allowlist in `v21_section4_semantic_naming_audit.py`.

### Persistent Artifact Evidence Paths

S30 Section-3A roots:
- `outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r1/reports/v21_section3a_formula_parameterization_v1.json`
- `outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r1/reports/v21_section3a_formula_parameterization_v1.md`
- `outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r2/reports/v21_section3a_formula_parameterization_v1.json`
- `outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r2/reports/v21_section3a_formula_parameterization_v1.md`

S30 Section-3 refresh roots:
- `outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.json`
- `outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r1/reports/v21_section3_spark_path_inventory_v1.md`
- `outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r2/reports/v21_section3_spark_path_inventory_v1.json`
- `outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r2/reports/v21_section3_spark_path_inventory_v1.md`

S30 manifest index:
- `outputs/S30/v21-s30-manifest-index-2026-03-09-r1/reports/v21_s30_manifest_index_v1.json`
- `outputs/S30/v21-s30-manifest-index-2026-03-09-r1/reports/v21_s30_manifest_index_v1.md`

S30 root manifest hashes:
- `outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `599af5814f28e4bc501061582f2b73ec7980910481d6e3f8197700cfb49e27d0`
- `outputs/S30/v21-section3a-formula-parameterization-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `1507c20f79deb951fe9c3304aaf9cf72c019c65cb52181e3bea674254ae8275f`
- `outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `1b7b8552e906ce7878ec8a7f371276b85fbecdc391c0155c6993e8c017c7d5ec`
- `outputs/S30/v21-section3-spark-path-inventory-refresh-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `6152b0883801c787c2d4716cb0905aa1458740c5da22499e4dbbe0dda4879ef1`
- `outputs/S30/v21-s30-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `20439029297f0a8536d97d075d279f34a00209722bf861dc4fec413a9defc2ff`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-3A parameterization is operational hardening only; no claim-lane widening.
2. Spark semantics remain proxy-scoped (`spark_semantics=proxy_instability`).
3. Policy/version changes are explicit and trace-linked (new policy id + canonical hash).
4. Summary/report surfaces remain non-promotional and provenance-explicit.

### Branch State Lock

Workspace lock snapshot at S30 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S30/...`.

### Next Session Entry Point

S31 target:
1. optional closeout audit for remaining open checklist items outside Section-3A/Section-9,
2. keep Section-8 and Section-9 seals active as prerequisites,
3. maintain strict provenance-first language for any further parameter-surface changes.

## Session S31 - Section-3A DT-Envelope Parameter Effect Witness (2026-03-09)

### Goal

Address the open Section-3A runtime-effect gap by re-running parameterization tests on the authoritative locked dt-drop envelope used by prior carryover checks:
1. reuse r6 cadence + homeostat settings (`domain-adapt-interval=3`, `homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_source_shape=mask_high`, `homeostat_source_balance=global`),
2. run both `cell1` and `cell4` packets with coefficient perturbations,
3. evaluate effects on runtime metrics and authoritative dip windows (`cell1 [500,600]`, `cell4 [400,500]`),
4. keep witness scope explicit: compatibility/control-surface correctness only, not phenomenological equivalence certification.

### Changed Files

New Section-3A dt-envelope witness script:
- `experiments/scripts/v21_section3a_parameter_effect_witness_dt.py` (new)
  - schema/policy:
    - `schema_id=v21_section3a_parameter_effect_witness_dt_v1`,
    - `policy_id=v21_section3a_parameter_effect_witness_dt_gate_v1`,
  - consumes two roots:
    - run packets root (telemetry hook streams with `run_summary`),
    - dt-window summaries root (`v20_dt_collapse_lens` outputs),
  - hard checks:
    - all runs loaded,
    - all runs `sim_device=cuda`,
    - formula policy id match,
    - baseline dip anchors (`cell1 first_dip_step=549`, `cell4 first_dip_step=429`),
    - nontrivial effect detected,
    - dt-window effect detected,
  - explicit summary statement:
    - `S31 proves compatibility/control-surface sensitivity on the locked dt-drop envelope; it does not certify phenomenological equivalence to v19.`

New tests:
- `tests/test_v21_section3a_parameter_effect_witness_dt.py` (new)
  - pass-path with dt-window and runtime effects,
  - fail-path on dip-anchor mismatch.

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - Section-3A row added and checked:
    - runtime effect witness on locked dt-drop envelope (`cell1`/`cell4` dip windows),
    - non-promoting interpretation scope.

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context recovery for authoritative envelope/windows:
- `rg -n "homeostat_mode|domain-adapt-interval|post_core_pre_closure\.dt|cell1|cell4|S31" experiments/papers/21D-Sparks-ExperimentationLog.md`
- `sed -n '1,220p' experiments/papers/21B-v21-ExploreCompatibilityContract.md`

2. Controlled CUDA packet matrix (single device, sequential; no parallel heavy jobs):
- `set -euo pipefail; ROOT=outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1; ... run_one cell1 baseline 0.5 0.35 ... run_one cell1 base_high 0.85 0.35 ... run_one cell1 base_low 0.35 0.35 ... run_one cell1 slope_low 0.5 0.05 ... run_one cell1 slope_high 0.5 0.5 ... run_one cell4 baseline 0.5 0.35 ... run_one cell4 base_high 0.85 0.35 ... run_one cell4 base_low 0.35 0.35 ... run_one cell4 slope_low 0.5 0.05 ... run_one cell4 slope_high 0.5 0.5`
  - shared simulator args (per run):
    - `--headless --headless-steps 700 --nx 512 --ny 512 --dx 0.1 --seed 1`
    - `--closure-mode soft --nonlocal-mode on`
    - `--domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3`
    - `--homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE`
    - `--homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02`
    - `--homeostat-source-shape mask_high --homeostat-source-balance global`
    - `--identity-cap-fraction 0.25 --identity-birth-gate-fraction 0.9`
    - `--metric-blend 0.05 --detk-min 1e-6 --eig-min 1e-6 --k-iso-eps 0.001`
    - `--init-mode field --init-field outputs/landscapes/cell-{1|4}-nx512/init_field.npz --init-field-key C0 --init-flux-hints off`
    - per-run coefficients: `--spark-threshold-base`, `--spark-threshold-closure-slope`
  - env:
    - `CUDA_VISIBLE_DEVICES=0`
    - `RC_READBACK_HOOKS=1`
    - `RC_READBACK_TELEMETRY_BASE_DIR=<run>/telemetry`

3. Hook index artifact:
- `python - <<'PY' ...` write `outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/reports/run_index_v1.json`

4. Dip-window lens extraction (authoritative hook stream source):
- `set -euo pipefail; RUN_ROOT=outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1; OUT_ROOT=outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1; ...`
- per run:
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --hook-stream <hook.jsonl> --s0 500 --s1 600 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir <cell1/label>`
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --hook-stream <hook.jsonl> --s0 400 --s1 500 --w-pre 20 --w-post 10 --k-dt 2.0 --k-geom 2.0 --k-metric 2.0 --detg-floor 1e-30 --out-dir <cell4/label>`

5. New script/tests compile and focused tests:
- `python -m py_compile experiments/scripts/v21_section3a_parameter_effect_witness_dt.py tests/test_v21_section3a_parameter_effect_witness_dt.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section3a_parameter_effect_witness_dt.py`

6. S31 dt-envelope witness report builds (`r1`/`r2`):
- `./venv/bin/python experiments/scripts/v21_section3a_parameter_effect_witness_dt.py --runs-root outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1 --dt-root outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1 --out-dir outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section3a_parameter_effect_witness_dt.py --runs-root outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1 --dt-root outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1 --out-dir outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2`
- `jq '.summary,.hard_checks,.watchlist' outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_dt_v1.json`

7. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare report `r1` vs `r2` dropping `generated_at_utc`
  - result: `{"comparison":"S31_dt_effect_report_r1_vs_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`

8. Root manifests + S31 manifest index:
- `python - <<'PY' ...` write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for:
  - `outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1`
  - `outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1`
  - `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1`
  - `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2`
  - plus `outputs/S31/v21-s31-manifest-index-2026-03-09-r1`
- `sha256sum outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/v21_root_manifest_v1.json outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1/v21_root_manifest_v1.json outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/v21_root_manifest_v1.json outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2/v21_root_manifest_v1.json outputs/S31/v21-s31-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S31 -maxdepth 3 -type f | sort`

### Key Outcomes

1. Section-3A runtime effect witness is now packet-local and aligned with authoritative dt-drop setup from initial instructions.
2. Controlled CUDA packet matrix completed (`10` sequential runs, no runtime errors).
3. Dip-window extraction succeeded for every run/cell using hook stream as dt authority.
4. New S31 dt-envelope witness report passed all hard checks (`all_pass=true`) in both `r1` and `r2`:
- baseline anchors held exactly:
  - `cell1 first_dip_step=549`,
  - `cell4 first_dip_step=429`.
- effect detection passed:
  - `nontrivial_effect_row_count=4`,
  - `dt_window_effect_row_count=4`,
  - `slope_effect_row_count=1`.
5. Non-promotion framing is explicit in report surfaces:
- `phenomenology_equivalence_certified=false`,
- witness statement explicitly says this is not v19 equivalence certification.
6. Deterministic report rerun succeeded (`r1` vs `r2` no diff after timestamp drop).
7. Section-3A checklist now includes the dt-envelope runtime effect witness row and is checked.

### Failed Attempt / Reversal (Mandatory Trace)

1. Prior Section-3A effect witness packet (before this session) used a small generic regime and produced no observed metric deltas despite coefficient variation.
- Failure mode: insufficiently sensitive/representative packet for the Section-3A effect claim.
2. Reversal in S31:
- switched to the authoritative locked dt-drop envelope from earlier successful carryover sessions,
- added dip-window keyed witness (`cell1 [500,600]`, `cell4 [400,500]`) tied to hook-stream dt source,
- upgraded witness output to explicitly separate control-surface correctness from phenomenology equivalence.

### Persistent Artifact Evidence Paths

S31 run packet root:
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/reports/run_index_v1.json`

S31 dip-window root:
- `outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1/cell1/baseline/reports/dt_collapse_summary_v1.json`
- `outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1/cell1/base_high/reports/dt_collapse_summary_v1.json`
- `outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1/cell4/baseline/reports/dt_collapse_summary_v1.json`
- `outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1/cell4/base_high/reports/dt_collapse_summary_v1.json`

S31 witness reports:
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_dt_v1.json`
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_dt_v1.md`
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2/reports/v21_section3a_parameter_effect_witness_dt_v1.json`
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2/reports/v21_section3a_parameter_effect_witness_dt_v1.md`

S31 manifest index:
- `outputs/S31/v21-s31-manifest-index-2026-03-09-r1/reports/v21_s31_manifest_index_v1.json`
- `outputs/S31/v21-s31-manifest-index-2026-03-09-r1/reports/v21_s31_manifest_index_v1.md`

S31 root manifest hashes:
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `ef34f0b2379ab6639747c245674388a2f36598293118a0e75e2cd3a481ff556f`
- `outputs/S31/v21-section3a-effect-witness-dt-windows-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `bf369bc633628bc33f28a29f78835e263899d6603166f3ba0a2dc87d54ec6464`
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `1b40bc24da4d6ffdf195dcdc2eabe4838eb5c8b3f42f9d6ca1c5040b666c20a2`
- `outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `4fee7c762fb5498b6404739fe191f15d0b2adc7c49349427d82c3dd05ed43eea`
- `outputs/S31/v21-s31-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `f9aab0b2baefc745062e0ebb31069602cde6996e6e90b39e3a7a2d7e35591fc7`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level semantics boundary preserved:
- formal spark claims not used,
- simulator spark remains proxy-scoped,
- phenomenology language stays observational/non-promoting.
2. Witness framing kept explicit:
- control-surface correctness + compatibility evidence,
- not a v19 phenomenology-equivalence certification.
3. Hook-stream dt authority preserved (`post_core_pre_closure.dt` via dt-lens source policy).
4. No threshold/policy changes were introduced in simulator behavior for this session; only witness/evidence surfacing changed (new witness policy id/version in reporting script).

### Branch State Lock

Workspace lock snapshot at S31 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S31/...`.

### Next Session Entry Point

S32 target:
1. decide whether to tighten/replace legacy Section-3A generic witness with dt-envelope witness as the canonical runtime-effect gate,
2. if desired, add a closure-softness-targeted slope-sensitivity micro-probe to strengthen slope-family effect coverage,
3. keep Section-8/Section-9 seals and non-promotion semantics active while extending Section-3A evidence.

## Session S32 - Section-3A Canonical Gate Promotion + Legacy Deprecation Seal (2026-03-09)

### Goal

Operationalize the S31 decision as an explicit governance seal:
1. promote dt-envelope witness as canonical Section-3A runtime-effect gate,
2. mark legacy generic witness surface as deprecated/non-canonical,
3. emit deterministic seal artifacts and manifests under `outputs/S32/...`.

### Changed Files

Canonical gate status script:
- `experiments/scripts/v21_section3a_gate_status.py` (new)
  - schema/policy:
    - `schema_id=v21_section3a_gate_status_v1`,
    - `policy_id=v21_section3a_gate_status_policy_v1`,
  - validates canonical gate binding:
    - canonical schema/policy (`v21_section3a_parameter_effect_witness_dt_v1` / `..._gate_v1`),
    - legacy deprecation witness presence and supersession mapping,
  - emits explicit summary statement:
    - canonicalized to dt-envelope witness; legacy generic remains compatibility-only/non-canonical.

Legacy witness deprecation surfacing:
- `experiments/scripts/v21_section3a_parameter_effect_witness.py` (updated)
  - added explicit deprecation block:
    - `status=deprecated_noncanonical`,
    - `superseded_by_schema_id=v21_section3a_parameter_effect_witness_dt_v1`,
    - `superseded_by_policy_id=v21_section3a_parameter_effect_witness_dt_gate_v1`,
    - `canonical_gate=false`.
  - markdown now includes deprecation/canonical markers.

Tests:
- `tests/test_v21_section3a_gate_status.py` (new)
- `tests/test_v21_section3a_parameter_effect_witness.py` (updated)
  - now asserts deprecation metadata is present and canonical supersession is explicit.

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - Section-3A now explicitly states canonical gate ids:
    - `v21_section3a_parameter_effect_witness_dt_v1`,
    - `v21_section3a_parameter_effect_witness_dt_gate_v1`,
  - legacy generic witness explicitly marked deprecated/non-canonical.

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discovery/readback:
- `rg -n "v21_section3a_parameter_effect_witness_v1|parameter_effect_witness|S31|runtime-effect|canonical" experiments/papers/21A-Sparks-ImplementationChecklist.md experiments/papers/21D-Sparks-ExperimentationLog.md experiments/papers/21-Sparks-GapAndPlan.md tests experiments/scripts`
- `sed -n '1,260p' experiments/papers/21A-Sparks-ImplementationChecklist.md`
- `sed -n '1,260p' tests/test_v21_section3a_parameter_effect_witness.py`

2. Compile + focused tests:
- `python -m py_compile experiments/scripts/v21_section3a_parameter_effect_witness.py experiments/scripts/v21_section3a_gate_status.py tests/test_v21_section3a_parameter_effect_witness.py tests/test_v21_section3a_gate_status.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section3a_parameter_effect_witness.py tests/test_v21_section3a_parameter_effect_witness_dt.py tests/test_v21_section3a_gate_status.py`

3. Build S32 legacy deprecation artifacts + canonical gate status:
- normalize legacy inputs from S31 cell1 packet:
  - `set -euo pipefail; SRC=outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell1; NORM=outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1; ... cp <hook.jsonl> <label>/telemetry.jsonl`
- legacy witness rerun (`r1`/`r2`):
  - `./venv/bin/python experiments/scripts/v21_section3a_parameter_effect_witness.py build-report --run baseline=<...>/baseline --run base_up=<...>/base_high --run base_down=<...>/base_low --run slope_up=<...>/slope_high --run slope_down=<...>/slope_low --out-dir outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1`
  - same command with `--out-dir ...-r2`
- canonical gate status seal (`r1`/`r2`):
  - `./venv/bin/python experiments/scripts/v21_section3a_gate_status.py --canonical-report outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_dt_v1.json --legacy-report outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_v1.json --out-dir outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1`
  - same command with legacy `r2` and out-dir `...-r2`
- inspect outputs:
  - `jq '.deprecation,.summary,.hard_checks' outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_v1.json`
  - `jq '.summary,.gate_status,.hard_checks' outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1/reports/v21_section3a_gate_status_v1.json`

4. Determinism disclosures:
- `./venv/bin/python - <<'PY' ...` compare legacy `r1` vs `r2` dropping `generated_at_utc`
  - result: `{"comparison":"S32_legacy_r1_vs_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`
- `./venv/bin/python - <<'PY' ...` compare gate status `r1` vs `r2` dropping `generated_at_utc`
  - result: `{"comparison":"S32_gate_r1_vs_r2_drop_generated_at_utc","no_diff":false,...}` (expected path-level difference)
- semantic projection compare:
  - drop `generated_at_utc` + `inputs.legacy_report_path`
  - result: `{"comparison":"S32_gate_r1_vs_r2_drop_generated_at_utc_and_inputs.legacy_report_path","no_diff":true,...}`

5. Root manifests + S32 manifest index:
- `python - <<'PY' ...` write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for:
  - `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1`
  - `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1`
  - `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r2`
  - `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1`
  - `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r2`
  - plus `outputs/S32/v21-s32-manifest-index-2026-03-09-r1`
- `sha256sum outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/v21_root_manifest_v1.json outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1/v21_root_manifest_v1.json outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r2/v21_root_manifest_v1.json outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1/v21_root_manifest_v1.json outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r2/v21_root_manifest_v1.json outputs/S32/v21-s32-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S32 -maxdepth 3 -type f | sort`

### Key Outcomes

1. Section-3A canonical gate promotion is now explicit and machine-checkable.
2. Legacy generic witness surface now carries explicit deprecation/supersession metadata.
3. New gate-status seal passed all hard checks (`all_pass=true`) in `r1` and `r2`.
4. Section-3A checklist now explicitly encodes:
- canonical runtime-effect gate ids,
- legacy non-canonical/deprecated status.
5. Determinism checks passed on semantic projection surfaces.
6. Focused regression slice stayed green (`7 passed`).

### Failed Attempt / Reversal (Mandatory Trace)

1. First S32 legacy witness rebuild attempt failed:
- used old S31 generic-run root path expecting `telemetry.jsonl` in each run dir.
- failure: `FileNotFoundError` (`.../baseline/telemetry.jsonl`).
2. Reversal/fix:
- created normalized legacy-input root from S31 dt-envelope cell1 hooks (`telemetry/*.jsonl -> telemetry.jsonl`),
- reran legacy witness `r1`/`r2` successfully,
- completed canonical gate-status seal from those normalized legacy artifacts.

### Persistent Artifact Evidence Paths

S32 normalized legacy-input root:
- `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/baseline/telemetry.jsonl`
- `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/base_high/telemetry.jsonl`
- `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/base_low/telemetry.jsonl`
- `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/slope_low/telemetry.jsonl`
- `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/slope_high/telemetry.jsonl`

S32 legacy deprecation reports:
- `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_v1.json`
- `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_v1.md`
- `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r2/reports/v21_section3a_parameter_effect_witness_v1.json`
- `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r2/reports/v21_section3a_parameter_effect_witness_v1.md`

S32 canonical gate-status seals:
- `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1/reports/v21_section3a_gate_status_v1.json`
- `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1/reports/v21_section3a_gate_status_v1.md`
- `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r2/reports/v21_section3a_gate_status_v1.json`
- `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r2/reports/v21_section3a_gate_status_v1.md`

S32 manifest index:
- `outputs/S32/v21-s32-manifest-index-2026-03-09-r1/reports/v21_s32_manifest_index_v1.json`
- `outputs/S32/v21-s32-manifest-index-2026-03-09-r1/reports/v21_s32_manifest_index_v1.md`

S32 root manifest hashes:
- `outputs/S32/v21-section3a-legacy-witness-inputs-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `1f54ad39086b9f1e2cb2f77fdd10c3b14d8483f73c97bb023812a69a62449b75`
- `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `041fac0f071556590fa1e3375f01d634031ab56fc3b577e2f385088692f4efcf`
- `outputs/S32/v21-section3a-legacy-witness-deprecation-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `9a009a84e31fe98f52a5a3e4b86af52eaffd8e5dcb61f66b4ec2495c77c6c43d`
- `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `80aeba39f58090b03047ce3987b20f530022b911a24a13579714da552801c375`
- `outputs/S32/v21-section3a-canonical-gate-status-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `df8ea629116d936f5711e934f4a7f2d1eae8dc524b68fbdcf8d0383438e4464b`
- `outputs/S32/v21-s32-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `358512c84f03266eb395eb62dbe7d3b46c5de7122614afd45c2ddc1096a691dc`

### Section-12 / 13 Watchlist Check (Applied)

1. Promotion remains governance-only for Section-3A gate selection; no simulator semantics/threshold behavior changed.
2. Three-level semantics boundary remains explicit:
- canonical gate is still Level-A witness,
- no Level-B/Level-C promotion implied.
3. Non-goal language remains visible on both legacy and canonical surfaces.
4. Root separation remains strict (`outputs/S32/...`), with deterministic manifests and index.

### Branch State Lock

Workspace lock snapshot at S32 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S32/...`.

### Next Session Entry Point

S33 target:
1. optional closure-softness-targeted slope sensitivity micro-probe (coverage hardening only),
2. keep dt-envelope witness as canonical 3A gate and legacy witness as compatibility-only,
3. avoid reopening Section-3A foundational proof unless downstream sections require stronger slope-specific claims.

## Session S33 - Section-3A Slope/Softness Coverage Hardening Probe (2026-03-09)

### Goal

Run the optional S33 coverage-hardening probe to strengthen slope-specific coverage without reopening 3A foundational proof:
1. execute a small controlled CUDA matrix under the same homeostasis envelope family,
2. target closure-softness tiers to expose `spark_threshold_closure_slope` sensitivity,
3. emit deterministic non-promoting probe report + manifests.

### Changed Files

New S33 probe script:
- `experiments/scripts/v21_section3a_slope_softness_probe.py` (new)
  - schema/policy:
    - `schema_id=v21_section3a_slope_softness_probe_v1`,
    - `policy_id=v21_section3a_slope_softness_probe_policy_v1`,
  - checks:
    - low-softness slope suppression,
    - high-softness slope effect detection,
    - high-vs-low amplification,
    - CUDA + formula-policy consistency,
  - explicit non-promotion framing:
    - coverage hardening only, no new phenomenological promotion claim.

New tests:
- `tests/test_v21_section3a_slope_softness_probe.py` (new)

Checklist update:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - Section-3A optional coverage row added + checked:
    - closure-softness-targeted slope probe,
    - suppression vs observability behavior,
    - non-promoting scope.

Trace update:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Source inspection for softness routing:
- `rg -n "closure_softness|closure-mode|update_identities\(|spark_threshold_closure_slope|closure_softness_local" simulations/active/simulation-v21-cuda.py`
- `sed -n '260,360p' simulations/active/simulation-v21-cuda.py`
- `sed -n '3728,3815p' simulations/active/simulation-v21-cuda.py`

2. S33 CUDA micro-probe packet (sequential, single GPU):
- `set -euo pipefail; ROOT=outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1; ...`
- 4 runs:
  - `lowsoft_slope_low`: `--closure-softness 0.2 --spark-threshold-closure-slope 0.05`
  - `lowsoft_slope_high`: `--closure-softness 0.2 --spark-threshold-closure-slope 0.5`
  - `highsoft_slope_low`: `--closure-softness 1.0 --spark-threshold-closure-slope 0.05`
  - `highsoft_slope_high`: `--closure-softness 1.0 --spark-threshold-closure-slope 0.5`
- shared envelope args (all runs):
  - `--headless --headless-steps 220 --nx 128 --ny 128 --dx 0.1 --seed 1`
  - `--closure-mode soft --nonlocal-mode on`
  - `--domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3`
  - `--homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE`
  - `--homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02`
  - `--homeostat-source-shape mask_high --homeostat-source-balance global`
  - `--identity-cap-fraction 0.25 --identity-birth-gate-fraction 0.9`
  - `--metric-blend 0.05 --detk-min 1e-6 --eig-min 1e-6 --k-iso-eps 0.001`
  - `--init-mode field --init-field outputs/landscapes/cell-4-nx128/init_field.npz --init-field-key C0 --init-flux-hints off`
  - `--spark-threshold-base 0.5`
- env:
  - `CUDA_VISIBLE_DEVICES=0`
  - `RC_READBACK_HOOKS=1`
  - `RC_READBACK_TELEMETRY_BASE_DIR=<run>/telemetry`

3. Build run index + S33 probe reports (`r1`/`r2`):
- `python - <<'PY' ...` write `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/reports/run_index_v1.json`
- `./venv/bin/python experiments/scripts/v21_section3a_slope_softness_probe.py --runs-root outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1 --low-softness-value 0.2 --high-softness-value 1.0 --low-softness-slope-low-label lowsoft_slope_low --low-softness-slope-high-label lowsoft_slope_high --high-softness-slope-low-label highsoft_slope_low --high-softness-slope-high-label highsoft_slope_high --out-dir outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1`
- same command with `--out-dir ...-r2`
- `jq '.summary,.deltas,.hard_checks' outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1/reports/v21_section3a_slope_softness_probe_v1.json`

4. Compile + tests:
- `python -m py_compile experiments/scripts/v21_section3a_slope_softness_probe.py tests/test_v21_section3a_slope_softness_probe.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section3a_slope_softness_probe.py`
- broader Section-3A slice:
  - `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section3a_formula_parameterization.py tests/test_v21_section3a_parameter_effect_witness.py tests/test_v21_section3a_parameter_effect_witness_dt.py tests/test_v21_section3a_gate_status.py tests/test_v21_section3a_slope_softness_probe.py`

5. Determinism disclosure:
- `./venv/bin/python - <<'PY' ...` compare S33 report `r1` vs `r2` dropping `generated_at_utc`
  - result: `{"comparison":"S33_probe_report_r1_vs_r2_drop_generated_at_utc","no_diff":true,"differing_top_level_keys":[]}`

6. Root manifests + S33 manifest index:
- `python - <<'PY' ...` write per-root `file_hashes.sha256` + `v21_root_manifest_v1.json` for:
  - `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1`
  - `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1`
  - `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r2`
  - plus `outputs/S33/v21-s33-manifest-index-2026-03-09-r1`
- `sha256sum outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/v21_root_manifest_v1.json outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1/v21_root_manifest_v1.json outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r2/v21_root_manifest_v1.json outputs/S33/v21-s33-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `find outputs/S33 -maxdepth 3 -type f | sort`

### Key Outcomes

1. S33 coverage probe completed on real CUDA runs under the same homeostasis-envelope family.
2. Probe result matches intended strengthening behavior:
- low-softness tier (`closure_softness=0.2`): slope delta suppressed (all zero on selected surfaces),
- high-softness tier (`closure_softness=1.0`): slope delta observable (e.g., `identity_births_step_total=-2.0`, `spark_proxy_pixels_mean=-10.036...`).
3. S33 hard checks all pass (`all_pass=true`) in `r1` and `r2`:
- suppression check,
- effect detection check,
- amplification check,
- CUDA/policy consistency checks.
4. Deterministic rerun passes (`r1` vs `r2` no diff after timestamp drop).
5. Section-3A status remains unchanged in claim scope:
- this is coverage hardening only,
- no new Level-B/Level-C promotion or phenomenology-equivalence claim.
6. Evidence hierarchy is explicit and preserved:
- S33 strengthens regime-specific slope coverage,
- S33 does not replace or supersede the canonical S31 dt-envelope runtime-effect gate.
7. Regression safety remains green:
- probe test: `2 passed`,
- broader Section-3A slice: `13 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial probe parsing attempt expected `closure_softness` in `run_summary`.
- result: key missing (`KeyError` during ad-hoc extraction).
2. Reversal/fix:
- encoded closure-softness tier in run-label/config index (`run_index_v1.json`),
- used label-bound configuration for tier mapping while still reading authoritative runtime deltas from `run_summary`.

### Persistent Artifact Evidence Paths

S33 pilot packet root:
- `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/reports/run_index_v1.json`
- `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/lowsoft_slope_low/run.log`
- `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/lowsoft_slope_high/run.log`
- `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/highsoft_slope_low/run.log`
- `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/highsoft_slope_high/run.log`

S33 probe reports:
- `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1/reports/v21_section3a_slope_softness_probe_v1.json`
- `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1/reports/v21_section3a_slope_softness_probe_v1.md`
- `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r2/reports/v21_section3a_slope_softness_probe_v1.json`
- `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r2/reports/v21_section3a_slope_softness_probe_v1.md`

S33 manifest index:
- `outputs/S33/v21-s33-manifest-index-2026-03-09-r1/reports/v21_s33_manifest_index_v1.json`
- `outputs/S33/v21-s33-manifest-index-2026-03-09-r1/reports/v21_s33_manifest_index_v1.md`

S33 root manifest hashes:
- `outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `806699e1203a0cc7faa81b1766bcf71739b904bb31eaafcdc669ac31880dbc33`
- `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0dcd3552fb946820f1712c1fa82d150884b69750d5163bb8f8ab716b23ed2943`
- `outputs/S33/v21-section3a-slope-softness-probe-report-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `5dd0652c1fa9354bca6f5d50561b7ba65b61310e7ab03180c1da660c82965c6d`
- `outputs/S33/v21-s33-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `a988ef9051e0bbb8a955ff4b8011e9ded848fbf25900d5dcf75debc84b0d7b47`

### Section-12 / 13 Watchlist Check (Applied)

1. Probe remains explicitly coverage-only and non-promoting.
2. Three-level semantics separation preserved across report text.
3. No simulator threshold/policy behavior changed in S33; only additional evidence surface was added.
4. Output-root separation and deterministic manifest discipline preserved under `outputs/S33/...`.

### Branch State Lock

Workspace lock snapshot at S33 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S33/...`.

### Next Session Entry Point

S34 target:
1. keep Section-3A closed with canonical dt-envelope gate + optional slope-coverage probe archived,
2. proceed only if downstream sections need new evidence families, not by reopening 3A proof,
3. preserve non-promotion language and Section-8/9 boundary seals as active constraints.

## Session S34 - Section-0 Cross-Family Compare Default Block Seal (2026-03-09)

### Goal

Seal the remaining Section-0 checkbox by enforcing fail-closed cross-family compare behavior in the Section-1 compatibility gate:
1. block cross-family compare by default,
2. allow only explicit opt-in with exact policy id,
3. record deterministic artifact evidence (`r1`/`r2`) and manifests under `outputs/S34/...`.

### Changed Files

Code + tests:
- `experiments/scripts/v21_section1_compat_contract.py`
  - added cross-family path-family inference on reference report inputs,
  - added default-block guard with explicit opt-in flags:
    - `--allow-cross-family-compare`
    - `--cross-family-compare-policy-id`
  - pinned required opt-in policy id:
    - `v21_cross_family_compare_opt_in_v1`
  - added contract payload/markdown clause for cross-family compare policy,
  - added gate payload/markdown witness block (`cross_family_compare`) and hard check (`cross_family_compare_policy_hard_check_pass`).
- `tests/test_v21_section1_compat_contract.py`
  - added fail-closed default-block test,
  - added pass test for explicit opt-in with exact policy id,
  - updated run-summary fixture to include current required formula/provenance keys.

Docs/checklist:
- `experiments/papers/21B-v21-ExploreCompatibilityContract.md`
  - documented cross-family default-block policy and exact opt-in flags,
  - updated canonical Section-1 artifact references to `outputs/S34/...`,
  - updated run-gate command to use S31 hook streams with required formula keys.
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-0 row:
    - `Preserve default block on cross-family compare unless policy explicitly opts in.`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`
  - appended S34 trace entry (this section).

### Exact Commands

1. Targeted implementation + discovery:
- `sed -n '1,560p' experiments/scripts/v21_section1_compat_contract.py`
- `sed -n '1,280p' tests/test_v21_section1_compat_contract.py`
- `sed -n '1,220p' experiments/papers/21B-v21-ExploreCompatibilityContract.md`
- `sed -n '100,220p' experiments/papers/21A-Sparks-ImplementationChecklist.md`

2. Targeted tests during implementation:
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section1_compat_contract.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section1_compat_contract.py tests/test_v21_output_hygiene.py tests/test_v21_section7_consumer_compat.py`

3. S34 blocked-run evidence (default behavior):
- initial attempt (legacy hook streams, failed before cross-family guard due missing required formula keys):
  - `mkdir -p outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1 && ./venv/bin/python experiments/scripts/v21_section1_compat_contract.py run-gate --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r1/cell1/telemetry/simulation-v21-cuda-seed-1-1773050249-72926.jsonl --hook-stream outputs/v21-homeostat-on-dt-check-2026-03-09-r2/cell4/telemetry/simulation-v21-cuda-seed-1-1773051407-82838.jsonl --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r2/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r2/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r2/reports/dt_collapse_confidence_layer_v1.json --hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --context-witness-report outputs/v21-gic-dt-collapse-context-2026-03-09-r2/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r0 > outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1/blocked.log 2>&1; code=$?; echo "$code" > outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1/exit_code.txt; echo "exit_code=$code"`
- corrected blocked witness using S31 hook streams (fails with explicit cross-family block code):
  - `mkdir -p outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2 && ./venv/bin/python experiments/scripts/v21_section1_compat_contract.py run-gate --hook-stream outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell1/baseline/telemetry/simulation-v21-cuda-seed-1-1773069922-246701.jsonl --hook-stream outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell4/baseline/telemetry/simulation-v21-cuda-seed-1-1773070142-249408.jsonl --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r2/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r2/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r2/reports/dt_collapse_confidence_layer_v1.json --hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --context-witness-report outputs/v21-gic-dt-collapse-context-2026-03-09-r2/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r0 > outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2/blocked.log 2>&1; code=$?; echo "$code" > outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2/exit_code.txt; echo "exit_code=$code"`

4. Section-1 contract + opt-in gate artifacts (`r1`/`r2`):
- `./venv/bin/python experiments/scripts/v21_section1_compat_contract.py emit-contract --out-dir outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section1_compat_contract.py run-gate --hook-stream outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell1/baseline/telemetry/simulation-v21-cuda-seed-1-1773069922-246701.jsonl --hook-stream outputs/S31/v21-section3a-effect-witness-dt-envelope-runs-2026-03-09-r1/cell4/baseline/telemetry/simulation-v21-cuda-seed-1-1773070142-249408.jsonl --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r2/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r2/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r2/reports/dt_collapse_confidence_layer_v1.json --hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --context-witness-report outputs/v21-gic-dt-collapse-context-2026-03-09-r2/reports/dt_collapse_context_index_witness_v1.json --allow-cross-family-compare --cross-family-compare-policy-id v21_cross_family_compare_opt_in_v1 --out-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r1`
- same run-gate command with `--out-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2`

5. Determinism projection check (`r1` vs `r2`):
- `python - <<'PY' ...` compare `v21_explore_compatibility_gate_v1.json` after dropping `generated_at_utc`
  - result: `semantic_no_timestamp_equal=True`

6. Root manifests and hash surfaces:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1 ... --out outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1 ... --out outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2 ... --out outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r1 ... --out outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2 ... --out outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2/v21_root_manifest_v1.json`
- `python - <<'PY' ...` emit `outputs/S34/v21-s34-manifest-index-2026-03-09-r1/reports/v21_s34_manifest_index_v1.{json,md}`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S34/v21-s34-manifest-index-2026-03-09-r1 --source experiments/scripts/v21_section1_compat_contract.py --source experiments/scripts/v21_output_hygiene.py --source experiments/papers/21A-Sparks-ImplementationChecklist.md --source experiments/papers/21B-v21-ExploreCompatibilityContract.md --artifact outputs/S34/v21-s34-manifest-index-2026-03-09-r1/reports/v21_s34_manifest_index_v1.json --artifact outputs/S34/v21-s34-manifest-index-2026-03-09-r1/reports/v21_s34_manifest_index_v1.md --out outputs/S34/v21-s34-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `for root in outputs/S34/...; do find "$root" -type f ! -name 'file_hashes.sha256' -print0 | sort -z | xargs -0 sha256sum > "$root/file_hashes.sha256"; done`

### Key Outcomes

1. Section-0 cross-family compare guard is now fail-closed in code:
- default blocks cross-family compare,
- explicit opt-in requires exact policy id `v21_cross_family_compare_opt_in_v1`.
2. Guard scope is provenance/path-family explicit and narrow:
- inferred on declared reference report paths,
- no loose wildcard policy acceptance.
3. Section-1 compatibility gate now emits explicit cross-family witness surface:
- `cross_family_compare` block in JSON,
- markdown section includes campaign family, detected status, opt-in status, required policy id.
4. Section-0 checklist row is now checked in `21A`.
5. Test status:
- `tests/test_v21_section1_compat_contract.py`: `4 passed`.
- `tests/test_v21_section1_compat_contract.py tests/test_v21_output_hygiene.py tests/test_v21_section7_consumer_compat.py`: `11 passed`.
6. Runtime evidence status:
- blocked witness (`r2`) exits with code `1` and explicit `failed_cross_family_compare_blocked` message,
- opt-in gate `r1` and `r2` both pass (`hard_checks.all_pass=true`), with:
  - `cross_family_detected=true`,
  - `cross_family_opt_in_effective=true`.
7. Deterministic rerun check:
- S34 gate `r1` vs `r2` is no-diff after removing timestamp field.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial blocked witness attempt (`outputs/S34/...blocked-smoke...-r1`) used early v21 hook streams that predate required formula-key additions.
- observed failure: missing run-summary keys (`spark_threshold_policy_id`, `spark_threshold_policy_hash`, `spark_threshold_formula`, base/slope fields).
2. Reversal/fix:
- switched blocked + opt-in gate runs to S31 hook streams that satisfy current Section-1 key contract,
- reran blocked witness (`r2`) and confirmed explicit cross-family block code,
- reran opt-in gate (`r1`/`r2`) successfully.

### Persistent Artifact Evidence Paths

Contract artifact root:
- `outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1/reports/v21_explore_compatibility_contract_v1.json`
- `outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1/reports/v21_explore_compatibility_contract_v1.md`

Blocked witnesses:
- `outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1/blocked.log`
- `outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1/exit_code.txt`
- `outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2/blocked.log`
- `outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2/exit_code.txt`

Opt-in gate roots:
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r1/reports/v21_explore_compatibility_gate_v1.json`
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r1/reports/v21_explore_compatibility_gate_v1.md`
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2/reports/v21_explore_compatibility_gate_v1.json`
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2/reports/v21_explore_compatibility_gate_v1.md`

S34 manifest index:
- `outputs/S34/v21-s34-manifest-index-2026-03-09-r1/reports/v21_s34_manifest_index_v1.json`
- `outputs/S34/v21-s34-manifest-index-2026-03-09-r1/reports/v21_s34_manifest_index_v1.md`

S34 root manifest hashes:
- `outputs/S34/v21-section1-compat-contract-cross-family-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `f0b912249c4312ff3d7f18063e2b1f3fc0f613356086b648bd472d9f7220dab2`
- `outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `a8f9cc538cf5106879bdcb4f02478dde7f7aedb86becc4dc708c7c36329d919e`
- `outputs/S34/v21-section1-cross-family-blocked-smoke-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `71a0b1bf10ea6b61394d79d3635e6805cf141afeca4371c97897df1a5f0002dc`
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `4c731bd2113ca0ebfd3c1956698645ccb78adc8ff9b7864bbed17e1b44f769b1`
- `outputs/S34/v21-section1-compat-gate-cross-family-optin-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `9ac50fe0f572049d97ea76fc0763385ec0188c418af05f43d54a7327bf9f764f`
- `outputs/S34/v21-s34-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `ba0561b7521484cdf70c2834e398dc1c1830bccd7897f3cd5ed596241eb1d27a`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level spark semantics distinction remains unchanged; S34 modifies only compare-policy gating/reporting.
2. No silent threshold/mechanics recalibration occurred in simulator behavior.
3. Cross-family allowance remains narrow and explicit (exact policy id required), with default fail-closed block retained.
4. Output roots are session-prefixed under `outputs/S34/...` with per-root manifests.

### Branch State Lock

Workspace lock snapshot at S34 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S34/...`.

### Next Session Entry Point

S35 target:
1. keep Section-0/Section-1 guard sealed with explicit cross-family policy lock,
2. proceed to next open checklist section without widening compare policy scope,
3. preserve Section-8/Section-9 boundary constraints as active preconditions.

## Session S35 - Section-11 Consumed-Shape Schema Drift Closure (2026-03-09)

### Goal

Close the remaining Section-11 second-wave hardening row for consumed-shape schema drift checks:
1. enforce fail-closed container/primitive type checks on all key paths consumed by the Section-7 compatibility gate,
2. verify the upgraded gate on real packet/report surfaces,
3. preserve non-promotion and determinism discipline under `outputs/S35/...`.

### Changed Files

Code:
- `experiments/scripts/v21_section7_consumer_compat.py`
  - added explicit consumed-shape contract block:
    - `schema_id=v21_section7_consumed_shape_contract_v1`
    - `policy_id=v21_section7_consumed_shape_contract_v1`
  - added strict type/container checks (no coercion) for consumed paths:
    - Section-1 inventory (`n_run_rows`, `required_key_missing_by_run`),
    - Section-2 runner audit (`hard_checks.required_entrypoints_parametric_hard_check_pass`),
    - Route-B evaluability (`key_findings.cell1/4_routeb_informative`),
    - Route-B window stability (`key_findings.routeb_local_window_stability_pass`),
    - meta synthesis (`section11_checks.cross_branch_transition_hard_check_pass`),
    - confidence layer (`summary.computed_pair_count`),
    - context witness (`summary.status`, `summary.computed_cell_count`).
  - added new top-level hard check:
    - `consumed_shape_contract_hard_check_pass`.
  - wired report logic to typed extracted values instead of permissive `bool(...)`/`int(... or 0)` coercion.
  - added markdown section for consumed-shape hard checks.

Tests:
- `tests/test_v21_section7_consumer_compat.py`
  - updated all-pass assertions for new hard check/surface,
  - added explicit type-drift failure test (`computed_pair_count` string -> fail-closed).

Checklist:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-11 row:
    - `full schema drift checks on consumed shapes.`

Trace:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Implementation/context inspection:
- `sed -n '1,320p' experiments/scripts/v21_section7_consumer_compat.py`
- `sed -n '1,320p' tests/test_v21_section7_consumer_compat.py`
- `sed -n '445,495p' experiments/papers/21A-Sparks-ImplementationChecklist.md`

2. Compile + targeted tests:
- `python -m py_compile experiments/scripts/v21_section7_consumer_compat.py tests/test_v21_section7_consumer_compat.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section7_consumer_compat.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section7_consumer_compat.py tests/test_v21_section1_compat_contract.py tests/test_v21_pre_coding_guardrails_smoke.py`

3. S35 report builds:
- initial run (used non-canonical r2 routeb/meta/confidence/context inputs; produced `all_pass=false`):
  - `./venv/bin/python experiments/scripts/v21_section7_consumer_compat.py build-report --section1-inventory-report outputs/v20-gic-cell4-section1-2026-03-05-r1/reports/telemetry_key_inventory_v1.json --section2-runner-audit-report outputs/S9/v21-section2-runner-audit-2026-03-09-r1/reports/v21_section2_runner_audit_v1.json --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r2/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r2/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r2/reports/dt_collapse_confidence_layer_v1.json --context-report outputs/v21-gic-dt-collapse-context-2026-03-09-r2/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r1`
- corrected canonical run (`all_pass=true`):
  - `./venv/bin/python experiments/scripts/v21_section7_consumer_compat.py build-report --section1-inventory-report outputs/S9/v21-section7-consumer-compat-2026-03-09-r1/reports/v20_section1_inventory_on_v21_packet_v1.json --section2-runner-audit-report outputs/S9/v21-section2-runner-audit-2026-03-09-r1/reports/v21_section2_runner_audit_v1.json --routeb-evaluability-report outputs/v21-gic-dt-collapse-r6-routeb-evaluability-2026-03-09-r2/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v21-gic-dt-collapse-r6-routeb-window-stability-2026-03-09-r3/reports/dt_collapse_routeb_window_stability_v1.json --meta-synthesis-report outputs/v21-gic-dt-collapse-meta-synthesis-2026-03-09-r3/reports/dt_collapse_meta_synthesis_v1.json --confidence-report outputs/v21-gic-dt-collapse-confidence-2026-03-09-r3/reports/dt_collapse_confidence_layer_v1.json --context-report outputs/v21-gic-dt-collapse-context-2026-03-09-r3/reports/dt_collapse_context_index_witness_v1.json --out-dir outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r2`
- deterministic replay of corrected run (`r3`):
  - same command with `--out-dir outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3`

4. Determinism disclosure:
- `python - <<'PY' ...` compare S35 `r2` vs `r3` report JSON after dropping `generated_at_utc`
  - result: `semantic_no_timestamp_equal=True`

5. Root manifests + index:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r1 ... --out outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r2 ... --out outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r2/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3 ... --out outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/v21_root_manifest_v1.json`
- `python - <<'PY' ...` emit:
  - `outputs/S35/v21-s35-manifest-index-2026-03-09-r1/reports/v21_s35_manifest_index_v1.json`
  - `outputs/S35/v21-s35-manifest-index-2026-03-09-r1/reports/v21_s35_manifest_index_v1.md`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S35/v21-s35-manifest-index-2026-03-09-r1 --source experiments/scripts/v21_section7_consumer_compat.py --source experiments/papers/21A-Sparks-ImplementationChecklist.md --artifact outputs/S35/v21-s35-manifest-index-2026-03-09-r1/reports/v21_s35_manifest_index_v1.json --artifact outputs/S35/v21-s35-manifest-index-2026-03-09-r1/reports/v21_s35_manifest_index_v1.md --out outputs/S35/v21-s35-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `for root in outputs/S35/...; do find "$root" -type f ! -name 'file_hashes.sha256' -print0 | sort -z | xargs -0 sha256sum > "$root/file_hashes.sha256"; done`

### Key Outcomes

1. Section-7 consumer compatibility now includes explicit fail-closed consumed-shape/type contract checks.
2. Coercion-compatible drift is no longer accepted on consumed key paths:
- wrong primitive/container shapes mark `consumed_shape_contract_hard_check_pass=false`.
3. New tests confirm both:
- happy path (`all_pass=true`),
- fail-closed type drift path (`computed_pair_count` string).
4. Section-11 checklist row `full schema drift checks on consumed shapes` marked complete in `21A`.
5. S35 report results:
- `r1` (non-canonical input selection): `all_pass=false` while consumed-shape contract still passes,
- `r2` and `r3` (canonical input selection): `all_pass=true` and `consumed_shape_contract_hard_check_pass=true`.
6. Deterministic replay disclosure:
- `r2` vs `r3` no semantic diff after dropping timestamp.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S35 report run (`r1`) used non-canonical r2 routeb/meta/confidence/context surfaces and returned `all_pass=false`.
- failure was not shape-contract failure; it reflected compatibility hard-check findings on those selected inputs.
2. Reversal/fix:
- switched to canonical Section-7 input set already proven in S9 (`routeb-window-stability/meta/confidence/context` at `r3` + Section-1 inventory-on-v21-packet artifact),
- reran as `r2` and deterministic replay `r3`, both `all_pass=true`.

### Persistent Artifact Evidence Paths

S35 reports:
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r1/reports/v21_section7_consumer_compatibility_v1.json`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r1/reports/v21_section7_consumer_compatibility_v1.md`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r2/reports/v21_section7_consumer_compatibility_v1.json`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r2/reports/v21_section7_consumer_compatibility_v1.md`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.md`

S35 manifest index:
- `outputs/S35/v21-s35-manifest-index-2026-03-09-r1/reports/v21_s35_manifest_index_v1.json`
- `outputs/S35/v21-s35-manifest-index-2026-03-09-r1/reports/v21_s35_manifest_index_v1.md`

S35 root manifest hashes:
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `d18d4288dadd188afca850db51a587ceb1d73b5ec622711519462650df872df3`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `089c6203319786977c64833007a0966898cbbc06b635abe8eb7c75c26098eb88`
- `outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/v21_root_manifest_v1.json`
  - sha256: `ba9c57ed841f3dd91563a48c0a7d34632ee7313ee0b633b431413540f907e277`
- `outputs/S35/v21-s35-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `03593b528850e304453e2edfea0ec3a861f6092f183f1392aba89297b2edae12`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level semantics boundary remains unchanged; S35 is compatibility-shape hardening only.
2. No simulator thresholds/policies or spark mechanics were changed.
3. Non-promotion framing remains intact on Section-7 surfaces.
4. Root separation and deterministic manifest discipline preserved under `outputs/S35/...`.

### Branch State Lock

Workspace lock snapshot at S35 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S35/...`.

### Next Session Entry Point

S36 target:
1. close the last open Section-11 nice-to-add row (`performance baseline smoke`),
2. keep Section-0/1/8/9 boundary contracts unchanged,
3. preserve deterministic evidence and session-prefixed output-root discipline.

## Session S36 - Section-11 Performance Baseline Smoke Closure (2026-03-09)

### Goal

Close the final open Section-11 nice-to-add row (`performance baseline smoke`) with benchmark-specific, fail-closed evidence:
1. add a dedicated performance baseline smoke gate with policy-backed benchmark envelopes,
2. enforce dt-drop cadence lock via required command tokens (`--domain-adapt-interval 3`) plus runtime signature checks,
3. run one controlled CUDA benchmark packet and validate regression ratio against pinned tolerance.

### Changed Files

New policy:
- `experiments/policies/v21/performance/v21_performance_baseline_smoke_policy_v1.json`
  - benchmark id: `homeostat_cell4_nx128_steps220_lowsoft_slope_low`,
  - benchmark-specific tolerance: `max_regression_ratio=1.25`,
  - required runtime signature fields (device/steps/init + key knobs),
  - required command tokens include dt-drop cadence lock:
    - `--domain-adapt-interval 3`.

New script:
- `experiments/scripts/v21_section11_performance_baseline_smoke.py`
  - schema: `v21_section11_performance_baseline_smoke_v1`,
  - policy id: `v21_section11_performance_baseline_smoke_v1`,
  - parses run logs (`wall_seconds`, device, steps, init path, knob echo),
  - validates benchmark signature + command-token lock,
  - applies `assert_performance_baseline` for ratio gating,
  - emits JSON/markdown report.

New tests:
- `tests/test_v21_section11_performance_baseline_smoke.py`
  - pass case,
  - regression-over-threshold fail case,
  - dt-interval command-token drift fail case.

Checklist:
- `experiments/papers/21A-Sparks-ImplementationChecklist.md`
  - checked Section-11 row:
    - `performance baseline smoke.`

Trace:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Implement + test new gate:
- `python -m py_compile experiments/scripts/v21_section11_performance_baseline_smoke.py tests/test_v21_section11_performance_baseline_smoke.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section11_performance_baseline_smoke.py`
- `PYTHONPATH=venv/lib/python3.12/site-packages python -m pytest -q tests/test_v21_section11_performance_baseline_smoke.py tests/test_v21_pre_coding_guardrails_smoke.py tests/test_v21_section7_consumer_compat.py tests/test_v21_section1_compat_contract.py`

2. Controlled CUDA benchmark packet (single-device, dt-drop cadence locked):
- `CUDA_VISIBLE_DEVICES=0 RC_READBACK_HOOKS=1 RC_READBACK_TELEMETRY_BASE_DIR=outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/telemetry /usr/bin/time -f 'wall_seconds=%e' ./venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 220 --nx 128 --ny 128 --dx 0.1 --seed 1 --storage-mode memory --snapshot-interval 220 --closure-mode soft --closure-softness 0.2 --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.3 --domain-adapt-interval 3 --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE --homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02 --homeostat-source-shape mask_high --homeostat-source-balance global --identity-cap-fraction 0.25 --identity-birth-gate-fraction 0.9 --metric-blend 0.05 --detk-min 1e-6 --eig-min 1e-6 --k-iso-eps 0.001 --init-mode field --init-field outputs/landscapes/cell-4-nx128/init_field.npz --init-field-key C0 --init-flux-hints off --spark-threshold-base 0.5 --spark-threshold-closure-slope 0.05 --video-out outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/simulation_output.mp4 > outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/run.log 2>&1`

3. Command provenance files for cadence lock checks:
- write:
  - `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/baseline_command.txt`
  - `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured_command.txt`

4. S36 report builds:
- fail-closed proof (missing command evidence):
  - `./venv/bin/python experiments/scripts/v21_section11_performance_baseline_smoke.py --benchmark-id homeostat_cell4_nx128_steps220_lowsoft_slope_low --baseline-run-log outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/lowsoft_slope_low/run.log --measured-run-log outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/run.log --out-dir outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1`
- sealed report (`r1`):
  - `./venv/bin/python experiments/scripts/v21_section11_performance_baseline_smoke.py --benchmark-id homeostat_cell4_nx128_steps220_lowsoft_slope_low --baseline-run-log outputs/S33/v21-section3a-slope-softness-pilot-runs-2026-03-09-r1/lowsoft_slope_low/run.log --measured-run-log outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/run.log --baseline-command outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/baseline_command.txt --measured-command outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured_command.txt --out-dir outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r1`
- deterministic replay (`r2`):
  - same command with `--out-dir outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2`

5. Determinism check:
- `python - <<'PY' ...` compare S36 `r1` vs `r2` JSON after dropping `generated_at_utc`
  - result: `semantic_no_timestamp_equal=True`

6. Root manifests and index:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1 ... --out outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1 ... --out outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r1 ... --out outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2 ... --out outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/v21_root_manifest_v1.json`
- `python - <<'PY' ...` emit:
  - `outputs/S36/v21-s36-manifest-index-2026-03-09-r1/reports/v21_s36_manifest_index_v1.json`
  - `outputs/S36/v21-s36-manifest-index-2026-03-09-r1/reports/v21_s36_manifest_index_v1.md`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S36/v21-s36-manifest-index-2026-03-09-r1 --source experiments/scripts/v21_section11_performance_baseline_smoke.py --source experiments/policies/v21/performance/v21_performance_baseline_smoke_policy_v1.json --source experiments/papers/21A-Sparks-ImplementationChecklist.md --artifact outputs/S36/v21-s36-manifest-index-2026-03-09-r1/reports/v21_s36_manifest_index_v1.json --artifact outputs/S36/v21-s36-manifest-index-2026-03-09-r1/reports/v21_s36_manifest_index_v1.md --out outputs/S36/v21-s36-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `for root in outputs/S36/...; do find "$root" -type f ! -name 'file_hashes.sha256' -print0 | sort -z | xargs -0 sha256sum > "$root/file_hashes.sha256"; done`

### Key Outcomes

1. Section-11 performance smoke is now implemented as a concrete artifact gate (not only unit-level helper checks).
2. Benchmark policy is explicit and benchmark-specific:
- no global fixed slowdown threshold,
- tolerance bound for the pinned benchmark is `max_regression_ratio=1.25`.
3. dt-drop cadence lock is enforced in S36 via required command tokens:
- `--domain-adapt-interval 3` must be present for both baseline and measured command evidence.
4. Controlled CUDA benchmark run completed on device `cuda` with locked cadence and produced measured evidence.
5. S36 sealed report results (`r1`/`r2`):
- `all_pass=true`,
- regression ratio `1.0046854082998662 <= 1.25`,
- command-token cadence checks pass for baseline and measured sides.
6. Deterministic replay passes (`r1` vs `r2` no diff after timestamp drop).
7. `21A` has no remaining unchecked items after S36.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial strict cadence check was attempted via runtime knob echo field `domain_adapt_interval`.
- observed issue: `domain_adapt_interval` is not emitted in current knob-echo payload, causing false fail-closed mismatch for otherwise valid runs.
2. Reversal/fix:
- moved cadence enforcement to required command-token evidence in policy (`--domain-adapt-interval 3`),
- kept runtime signature checks on emitted fields unchanged,
- added explicit fail-closed witness root without command evidence (`all_pass=false`) and sealed roots with command evidence (`all_pass=true`).

### Persistent Artifact Evidence Paths

S36 benchmark run root:
- `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/run.log`
- `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/simulation_output.mp4`
- `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured/telemetry/simulation-v21-cuda-seed-1-1773073733-285788.jsonl`
- `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/baseline_command.txt`
- `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/measured_command.txt`

S36 performance-smoke reports:
- `outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1/reports/v21_section11_performance_baseline_smoke_v1.json`
- `outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1/reports/v21_section11_performance_baseline_smoke_v1.md`
- `outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r1/reports/v21_section11_performance_baseline_smoke_v1.json`
- `outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r1/reports/v21_section11_performance_baseline_smoke_v1.md`
- `outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/reports/v21_section11_performance_baseline_smoke_v1.json`
- `outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/reports/v21_section11_performance_baseline_smoke_v1.md`

S36 manifest index:
- `outputs/S36/v21-s36-manifest-index-2026-03-09-r1/reports/v21_s36_manifest_index_v1.json`
- `outputs/S36/v21-s36-manifest-index-2026-03-09-r1/reports/v21_s36_manifest_index_v1.md`

S36 root manifest hashes:
- `outputs/S36/v21-performance-baseline-smoke-benchmark-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0343c1549dd58861bb8b97386a2d3f0294caeafe37047abe9bf911043af0aa7f`
- `outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `ac6838fe10366315d712aadc1d52f5d61aa85e37eb6fb163a7db7a58d5125e9f`
- `outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `d012da58a6c643686ed3fec9065a5b7d3ef6c44a1cf4ccc1ce752b4285104dc0`
- `outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `4585340bf3703cac8d51f1d7a9515c426a16436f0fd40a820700ba5a5022582d`
- `outputs/S36/v21-s36-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `99ab26d2acb0c3df2507cc6a209293f74925f03cd5bf78dc980e15386801861c`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level spark semantics boundary unchanged; S36 is operational performance gating only.
2. No threshold/policy behavior of simulator mechanics changed; only performance-smoke policy/artifact surfaces were added.
3. dt-drop cadence caution addressed explicitly via required command-token lock (`--domain-adapt-interval 3`).
4. Output-root hygiene preserved under `outputs/S36/...` with per-root manifests.

### Branch State Lock

Workspace lock snapshot at S36 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S36/...`.

### Next Session Entry Point

S37 target:
1. produce a short Section-11 closeout snapshot now that all `21A` rows are checked,
2. keep Section-8/Section-9 non-promotion boundaries as active preconditions,
3. avoid widening claim-lane or Level-C semantics while packaging closure.

## Session S37 - Section-11 Closeout Snapshot Gate (2026-03-09)

### Goal

Seal Section-11 closeout packaging after S36 by adding an explicit snapshot gate that is fail-closed on:
1. Section-11 checklist closure,
2. global checklist closure,
3. active preconditions from Section-8 seal, Section-9 seal, Section-7 consumed-shape compatibility, and Section-11 performance smoke,
4. explicit non-promotion/explore-lane scope continuity.

### Changed Files

New script:
- `experiments/scripts/v21_section11_closeout_snapshot.py`
  - schema: `v21_section11_closeout_snapshot_v1`,
  - policy id: `v21_section11_closeout_snapshot_policy_v1`,
  - validates Section-11 checkbox closure and global no-open-rows state,
  - validates active preconditions from S25/S29/S35/S36,
  - emits JSON/markdown closeout snapshot reports.

New tests:
- `tests/test_v21_section11_closeout_snapshot.py`
  - passing closed-state case,
  - Section-11 unchecked-row fail case,
  - Section-11 performance precondition fail case.

Trace:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. S37 gate runs:
- `./venv/bin/python experiments/scripts/v21_section11_closeout_snapshot.py --checklist experiments/papers/21A-Sparks-ImplementationChecklist.md --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --section9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --section7-consumer-report outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --section11-performance-report outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1/reports/v21_section11_performance_baseline_smoke_v1.json --out-dir outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section11_closeout_snapshot.py --checklist experiments/papers/21A-Sparks-ImplementationChecklist.md --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --section9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --section7-consumer-report outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --section11-performance-report outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/reports/v21_section11_performance_baseline_smoke_v1.json --out-dir outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1`
- same command with `--out-dir outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2`

2. Validation reads:
- `jq '.hard_checks, .summary' outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json`
- `jq '.hard_checks, .summary' outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json`
- `python - <<'PY'` compare `r1` vs `r2` JSON after dropping `generated_at_utc`.

3. Root manifests:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1 --source experiments/scripts/v21_section11_closeout_snapshot.py --source experiments/papers/21A-Sparks-ImplementationChecklist.md --source outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --source outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --source outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --source outputs/S36/v21-section11-performance-baseline-smoke-missing-command-proof-2026-03-09-r1/reports/v21_section11_performance_baseline_smoke_v1.json --artifact outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json --artifact outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.md --out outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1 --source experiments/scripts/v21_section11_closeout_snapshot.py --source experiments/papers/21A-Sparks-ImplementationChecklist.md --source outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --source outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --source outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --source outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/reports/v21_section11_performance_baseline_smoke_v1.json --artifact outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json --artifact outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.md --out outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2 --source experiments/scripts/v21_section11_closeout_snapshot.py --source experiments/papers/21A-Sparks-ImplementationChecklist.md --source outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --source outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --source outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --source outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/reports/v21_section11_performance_baseline_smoke_v1.json --artifact outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/reports/v21_section11_closeout_snapshot_v1.json --artifact outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/reports/v21_section11_closeout_snapshot_v1.md --out outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/v21_root_manifest_v1.json`

4. S37 manifest index generation:
- `python - <<'PY'` emit:
  - `outputs/S37/v21-s37-manifest-index-2026-03-09-r1/reports/v21_s37_manifest_index_v1.json`
  - `outputs/S37/v21-s37-manifest-index-2026-03-09-r1/reports/v21_s37_manifest_index_v1.md`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S37/v21-s37-manifest-index-2026-03-09-r1 --source experiments/scripts/v21_section11_closeout_snapshot.py --source experiments/papers/21A-Sparks-ImplementationChecklist.md --artifact outputs/S37/v21-s37-manifest-index-2026-03-09-r1/reports/v21_s37_manifest_index_v1.json --artifact outputs/S37/v21-s37-manifest-index-2026-03-09-r1/reports/v21_s37_manifest_index_v1.md --out outputs/S37/v21-s37-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `for root in outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1 outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1 outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2 outputs/S37/v21-s37-manifest-index-2026-03-09-r1; do find "$root" -type f ! -name 'file_hashes.sha256' -print0 | sort -z | xargs -0 sha256sum > "$root/file_hashes.sha256"; done`

### Key Outcomes

1. S37 closeout snapshot gate is implemented and exercised on live artifacts.
2. Intentional fail-proof root behaves fail-closed:
- `section11_performance_precondition_hard_check_pass=false`,
- `all_pass=false`.
3. Sealed roots (`r1`, `r2`) pass all hard checks:
- Section-11 header and checklist closure,
- global checklist no-open-rows,
- active S25/S29/S35/S36 preconditions,
- non-promotion scope continuity.
4. Deterministic replay check passes (`r1` vs `r2` no diff after dropping `generated_at_utc`).
5. Section-11 snapshot confirms closure counts:
- `section11_checkbox_count=11`, `section11_unchecked_count=0`,
- `global_checkbox_count=115`, `global_unchecked_count=0`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Intentional fail-closed proof run used S36 missing-command report as precondition input:
- root: `outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1`
- expected outcome: `all_pass=false`.
2. Reversal/fix:
- switched precondition input to sealed S36 report (`outputs/S36/v21-section11-performance-baseline-smoke-2026-03-09-r2/...`),
- reran as S37 `r1` and deterministic `r2`, both `all_pass=true`.

### Persistent Artifact Evidence Paths

S37 closeout snapshot reports:
- `outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json`
- `outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.md`
- `outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json`
- `outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.md`
- `outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/reports/v21_section11_closeout_snapshot_v1.json`
- `outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/reports/v21_section11_closeout_snapshot_v1.md`

S37 manifest index:
- `outputs/S37/v21-s37-manifest-index-2026-03-09-r1/reports/v21_s37_manifest_index_v1.json`
- `outputs/S37/v21-s37-manifest-index-2026-03-09-r1/reports/v21_s37_manifest_index_v1.md`

S37 root manifest hashes:
- `outputs/S37/v21-section11-closeout-snapshot-missing-performance-proof-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `2c9f52565e23721bf6bf136dc6c2e54f824449201599dbe8307f16c05e6f06b6`
- `outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `848f52430fa92f3c8a140a80299d4fd757c2bf0a5d56b0cb13165bafdc547f19`
- `outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `e18c58518b24d932c9f52af109bfa332c34af1c9194483931ea922bc82aa496a`
- `outputs/S37/v21-s37-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `f3ed7cea5e1c47e7b7da02f2b8f8913846131d3ceca45619663b18d0882e7929`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level semantics boundary unchanged; S37 is closeout packaging only.
2. No simulator mechanics, thresholds, cadence, or spark semantics were changed.
3. Non-promotion wording remains explicit in S37 scope guard and upstream S8/S9/S35/S36 preconditions.
4. Output-root separation/hygiene preserved under `outputs/S37/...`.

### Branch State Lock

Workspace lock snapshot at S37 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S37/...`.

### Next Session Entry Point

S38 target:
1. start Section-8 claim-lane-boundary follow-on checks under the existing sealed policy surface,
2. keep Section-8 seal as active precondition while Section-9 bridge-scoping evolves,
3. continue fail-closed deterministic artifact discipline with `outputs/S38/...` roots.

## Session S38 - Section-8 Claim-Lane Boundary Follow-On Revalidation (2026-03-09)

### Goal

Execute Section-8 follow-on boundary checks under the already sealed policy surface so Section-8 remains an active precondition (not a historical relic):
1. re-run claim-lane boundary gate on current `v21` artifact surfaces,
2. preserve fail-closed behavior with explicit reversal path,
3. keep deterministic replay evidence and immutable manifest discipline under `outputs/S38/...`.

### Changed Files

Trace only:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

No code/policy/simulator mechanics changes in S38.

### Exact Commands

1. Section-8 follow-on boundary runs:
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py build-report --out-dir outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py build-report --explore-output-root outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3 --explore-output-root outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1 --out-dir outputs/S38/v21-section8-followon-boundary-2026-03-09-r1`
- same sealed command with `--out-dir outputs/S38/v21-section8-followon-boundary-2026-03-09-r2`

2. Validation reads and deterministic check:
- `jq '.hard_checks,.fail_closed_reasons,.scan_summary,.inputs.explore_output_roots' outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
- `jq '.hard_checks,.fail_closed_reasons,.scan_summary,.inputs.explore_output_roots' outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
- `python - <<'PY'` compare S38 `r1` vs `r2` JSON after dropping `generated_at_utc`

3. Guard tests:
- `./venv/bin/python -m pytest -q tests/test_v21_section8_claim_lane_boundary.py tests/test_v21_section8_seal.py`

4. Root manifests:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1 --source experiments/scripts/v21_section8_claim_lane_boundary.py --source simulations/active/simulation-v21-cuda.py --source experiments/scripts/manifests/p18_policy_ids_v1.json --source experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json --artifact outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --artifact outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.md --out outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S38/v21-section8-followon-boundary-2026-03-09-r1 --source experiments/scripts/v21_section8_claim_lane_boundary.py --source simulations/active/simulation-v21-cuda.py --source experiments/scripts/manifests/p18_policy_ids_v1.json --source experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json --source outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --source outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json --artifact outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --artifact outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.md --out outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/v21_root_manifest_v1.json`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S38/v21-section8-followon-boundary-2026-03-09-r2 --source experiments/scripts/v21_section8_claim_lane_boundary.py --source simulations/active/simulation-v21-cuda.py --source experiments/scripts/manifests/p18_policy_ids_v1.json --source experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json --source outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --source outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json --artifact outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json --artifact outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.md --out outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/v21_root_manifest_v1.json`

5. S38 manifest index:
- `python - <<'PY'` emit:
  - `outputs/S38/v21-s38-manifest-index-2026-03-09-r1/reports/v21_s38_manifest_index_v1.json`
  - `outputs/S38/v21-s38-manifest-index-2026-03-09-r1/reports/v21_s38_manifest_index_v1.md`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/S38/v21-s38-manifest-index-2026-03-09-r1 --source experiments/scripts/v21_section8_claim_lane_boundary.py --artifact outputs/S38/v21-s38-manifest-index-2026-03-09-r1/reports/v21_s38_manifest_index_v1.json --artifact outputs/S38/v21-s38-manifest-index-2026-03-09-r1/reports/v21_s38_manifest_index_v1.md --out outputs/S38/v21-s38-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
- `for root in outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1 outputs/S38/v21-section8-followon-boundary-2026-03-09-r1 outputs/S38/v21-section8-followon-boundary-2026-03-09-r2 outputs/S38/v21-s38-manifest-index-2026-03-09-r1; do find "$root" -type f ! -name 'file_hashes.sha256' -print0 | sort -z | xargs -0 sha256sum > "$root/file_hashes.sha256"; done`

### Key Outcomes

1. Section-8 boundary gate remains active and valid on current S35/S37 explore artifacts.
2. Sealed S38 follow-on reports (`r1`,`r2`) both pass all hard checks:
- claim-surface lock/schema checks,
- lock hash/snapshot match,
- exact `v21` claim-gate policy scope enforcement,
- explore output contamination checks for claim-lane keys and forbidden claim-policy ids.
3. Determinism holds for sealed rerun (`r1` vs `r2` no diff after dropping timestamp).
4. Guard tests remain green:
- `tests/test_v21_section8_claim_lane_boundary.py`
- `tests/test_v21_section8_seal.py`
- combined result: `9 passed`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Intentional fail-closed proof run omitted explore roots:
- root: `outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1`
- expected fail reason: `no explore output roots provided for contamination scan`.
2. Reversal/fix:
- supplied explicit current explore roots (`S35 r3`, `S37 r1`),
- reran as sealed `r1` and deterministic `r2`, both `all_pass=true`.

### Persistent Artifact Evidence Paths

S38 follow-on boundary reports:
- `outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.md`
- `outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.md`
- `outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json`
- `outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.md`

S38 manifest index:
- `outputs/S38/v21-s38-manifest-index-2026-03-09-r1/reports/v21_s38_manifest_index_v1.json`
- `outputs/S38/v21-s38-manifest-index-2026-03-09-r1/reports/v21_s38_manifest_index_v1.md`

S38 root manifest hashes:
- `outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `e85cc6bc04f131a325cf551fe729414f3bd0f7241afd7385606de41bb392efc4`
- `outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `02538e79bafa75d6bf50da1c586bdf60f902d84fec7d047c0e9f0cb5b3deaff2`
- `outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/v21_root_manifest_v1.json`
  - sha256: `b71078d5a8005303be7a2e22fab50aef51f02f0bf310f72aff157a5d7d287078`
- `outputs/S38/v21-s38-manifest-index-2026-03-09-r1/v21_root_manifest_v1.json`
  - sha256: `0d61e9160af7adf8d323902951984d9dcf76e3b2f32aa3d454c57558060db2c0`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-8 follow-on remains boundary-hardening only; no semantics/promotion drift.
2. Source-side and produced-artifact-side checks remain active together (no one-sided gate relaxation).
3. Exact policy-id scope check remains fail-closed (`v21_v_guard_claim_gate_disabled_explore_v1`).
4. Output-root separation and manifest discipline preserved under `outputs/S38/...`.

### Branch State Lock

Workspace lock snapshot at S38 close:
1. Timestamp: `2026-03-09` (session close)
2. Working tree note:
- outside-project drift remains present and intentionally ignored per user direction.
3. Git branch/head SHA capture:
- intentionally omitted per user direction for this local/private working git.
4. Output root convention:
- all new artifacts emitted under `outputs/S38/...`.

### Next Session Entry Point

S39 target:
1. advance Section-9 bridge-scoping follow-on with Section-8 seal + S38 boundary follow-on as active preconditions,
2. keep bridge outputs scoped/non-promoting,
3. preserve deterministic fail-closed artifact discipline under `outputs/S39/...`.

## Session S39 - Section-9 Follow-On Precondition Gate (2026-03-09)

### Goal

Seal a reusable Section-9 follow-on precondition that remains explicitly bridge-scoping (non-claiming) and keeps Section-8 seal + follow-on boundary as active prerequisites.

### Changed Files

Trace only:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Gate runs:
- `./venv/bin/python experiments/scripts/v21_section9_followon_precondition.py --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --section8-followon-report outputs/S38/v21-section8-followon-boundary-no-explore-proof-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --section9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --out-dir outputs/S39/v21-section9-followon-precondition-missing-boundary-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section9_followon_precondition.py --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --section8-followon-report outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --section9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --out-dir outputs/S39/v21-section9-followon-precondition-2026-03-09-r1`
- same sealed command with `--out-dir outputs/S39/v21-section9-followon-precondition-2026-03-09-r2`
2. Determinism check:
- `python - <<'PY'` compare S39 `r1` vs `r2` JSON after dropping `generated_at_utc`.
3. Root manifests and index:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ...` for S39 fail-proof, sealed `r1`, sealed `r2`.
- `python - <<'PY'` emit `outputs/S39/v21-s39-manifest-index-2026-03-09-r1/reports/v21_s39_manifest_index_v1.{json,md}`.
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ... --output-dir outputs/S39/v21-s39-manifest-index-2026-03-09-r1 ...`
- `find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"` (all S39 roots)

### Key Outcomes

1. Fail-proof root is fail-closed (`all_pass=false`) when Section-8 follow-on boundary input is non-passing.
2. Sealed S39 roots `r1`/`r2` both pass (`all_pass=true`).
3. Determinism holds (`r1` vs `r2` no diff after dropping timestamp).
4. Section-9 follow-on scope remains bridge-scoping/non-promoting.

### Failed Attempt / Reversal (Mandatory Trace)

1. Intentional fail-proof:
- root: `outputs/S39/v21-section9-followon-precondition-missing-boundary-proof-2026-03-09-r1`
- outcome: `all_pass=false` (expected).
2. Reversal/fix:
- switched input to sealed Section-8 follow-on report and reran as `r1`/`r2` sealed roots.

### Persistent Artifact Evidence Paths

- `outputs/S39/v21-section9-followon-precondition-missing-boundary-proof-2026-03-09-r1`
- `outputs/S39/v21-section9-followon-precondition-2026-03-09-r1`
- `outputs/S39/v21-section9-followon-precondition-2026-03-09-r2`
- `outputs/S39/v21-s39-manifest-index-2026-03-09-r1`

Root manifest hashes:
- missing-boundary proof: `sha256:5e88f64b641bd67b252d7981ff389f2d2a325a8f214861a9b4bd08734805b40b`
- sealed `r1`: `sha256:44fd6ed847f85ba5e24a83c7f7efbea0663e0dc8f7190818ca02b0b1be5fcb5c`
- sealed `r2`: `sha256:55a71e3dadf64c29b34e2baf72f8f1092af14a6de16aeca0f031e7661d98d655`
- manifest index: `sha256:8b28fab27088c54e6f2ed5bf7a650ed3dbea90b8586272c580c2d3feecf58a3e`

### Section-12 / 13 Watchlist Check (Applied)

1. Section-9 remains bridge-scoping only; no claim-lane widening.
2. Section-8 seal stays active as prerequisite, not archival.
3. Output-root hygiene preserved under `outputs/S39/...`.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

S40 cross-section seal gate over S8/S9/S11/S39 preconditions.

## Session S40 - Cross-Section Seal Gate (2026-03-09)

### Goal

Seal a cross-section precondition gate that requires S8/S9 boundaries, S11 closeout, and S39 follow-on precondition together before final-wave closure.

### Changed Files

Trace only:
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Gate runs:
- `./venv/bin/python experiments/scripts/v21_cross_section_seal_gate.py --checklist experiments/papers/21A-Sparks-ImplementationChecklist.md --section8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --section9-followon-report outputs/S39/v21-section9-followon-precondition-missing-boundary-proof-2026-03-09-r1/reports/v21_section9_followon_precondition_v1.json --section11-closeout-report outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/reports/v21_section11_closeout_snapshot_v1.json --section8-followon-report outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json --out-dir outputs/S40/v21-cross-section-seal-gate-missing-precondition-proof-2026-03-09-r1`
- same command with passing S39 report and `--out-dir outputs/S40/v21-cross-section-seal-gate-2026-03-09-r1`
- same passing command with `--out-dir outputs/S40/v21-cross-section-seal-gate-2026-03-09-r2`
2. Determinism check:
- `python - <<'PY'` compare S40 `r1` vs `r2` JSON dropping timestamp.
3. Manifests/index/hashes:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ...` (three S40 report roots + S40 index root)
- `python - <<'PY'` emit `outputs/S40/v21-s40-manifest-index-2026-03-09-r1/reports/v21_s40_manifest_index_v1.{json,md}`
- `find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"` (all S40 roots)

### Key Outcomes

1. Fail-proof root fails as expected when S39 precondition is failing.
2. Sealed S40 `r1`/`r2` pass all hard checks.
3. Checklist closure remains stable (`checked=115`, `unchecked=0`).
4. Deterministic replay holds (`r1` vs `r2` semantic no-diff excluding timestamp).

### Failed Attempt / Reversal (Mandatory Trace)

1. Intentional fail-proof root:
- `outputs/S40/v21-cross-section-seal-gate-missing-precondition-proof-2026-03-09-r1`
- `all_pass=false` (expected).
2. Reversal/fix:
- switched to passing S39 precondition report and reran sealed `r1`/`r2`.

### Persistent Artifact Evidence Paths

- `outputs/S40/v21-cross-section-seal-gate-missing-precondition-proof-2026-03-09-r1`
- `outputs/S40/v21-cross-section-seal-gate-2026-03-09-r1`
- `outputs/S40/v21-cross-section-seal-gate-2026-03-09-r2`
- `outputs/S40/v21-s40-manifest-index-2026-03-09-r1`

Root manifest hashes:
- missing-precondition proof: `sha256:e73c865effc28e54abc3967f4b616f16042b6b25f112bdc945b7579da19b4b1b`
- sealed `r1`: `sha256:f3019a3401de139f1479d5a56f2a98073afee6d263859d70ba803b9d5ee4d8e1`
- sealed `r2`: `sha256:73a3483a39b21972dfb78b3df43963c40d4ded23c256f78ed5f6e49734d835f6`
- manifest index: `sha256:d328854b87a3c854c5f163399093a7d7c97ee24ddb15986def946a6ad99eddf1`

### Section-12 / 13 Watchlist Check (Applied)

1. Cross-section gate remains explore-only/non-promoting.
2. No policy widening; strict precondition intersection only.
3. Output-root hygiene preserved under `outputs/S40/...`.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

S41 Paper-20 canonical integrity freeze check with explicit lock anchor.

## Session S41 - Paper-20 Canonical Integrity Freeze Check (2026-03-09)

### Goal

Create and enforce a fail-closed lock over canonical Paper-20 roots so Paper-21 work cannot silently mutate baseline evidence.

### Changed Files

- `experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json` (new lock)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Build canonical lock input and fail-proof:
- `python - <<'PY'` create tampered lock payload under `outputs/S41/v21-paper20-integrity-bad-lock-input-2026-03-09-r1/...`.
- `./venv/bin/python experiments/scripts/v21_paper20_integrity_freeze_check.py --lock-file outputs/S41/v21-paper20-integrity-bad-lock-input-2026-03-09-r1/reports/v20_canonical_roots_lock_tampered_v1.json --out-dir outputs/S41/v21-paper20-integrity-freeze-check-bad-lock-proof-2026-03-09-r1`
2. Sealed runs with canonical lock:
- `./venv/bin/python experiments/scripts/v21_paper20_integrity_freeze_check.py --lock-file experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json --out-dir outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r1`
- same command with `--out-dir outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r2`
3. Determinism check:
- `python - <<'PY'` compare S41 sealed `r1`/`r2` JSON after dropping timestamp.
4. Manifests/index/hashes:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ...` (bad-lock-input, fail-proof, sealed `r1`, sealed `r2`, index)
- `python - <<'PY'` emit `outputs/S41/v21-s41-manifest-index-2026-03-09-r1/reports/v21_s41_manifest_index_v1.{json,md}`
- `find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"` (all S41 roots)

### Key Outcomes

1. Lock captures all 8 canonical Paper-20 roots.
2. Tampered-lock fail-proof root fails with explicit drift detection.
3. Sealed `r1`/`r2` pass with no drift and no missing canonical roots.
4. Determinism holds for sealed rerun (`r1` vs `r2`, timestamp dropped).

### Failed Attempt / Reversal (Mandatory Trace)

1. Intentional tampered-lock fail-proof:
- `outputs/S41/v21-paper20-integrity-freeze-check-bad-lock-proof-2026-03-09-r1`
- `all_pass=false` with drifted root detected.
2. Reversal/fix:
- reran against canonical lock at `experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json`, producing sealed `r1`/`r2`.

### Persistent Artifact Evidence Paths

- `experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json`
- `outputs/S41/v21-paper20-integrity-bad-lock-input-2026-03-09-r1`
- `outputs/S41/v21-paper20-integrity-freeze-check-bad-lock-proof-2026-03-09-r1`
- `outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r1`
- `outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r2`
- `outputs/S41/v21-s41-manifest-index-2026-03-09-r1`

Root manifest hashes:
- bad-lock-input: `sha256:a783fe6d38b51be4b1c3e545e7e1977523151a856aab0e5b9f1f457910ee8e2d`
- bad-lock-proof: `sha256:d955568a95bb7482aa6c253062ffc6e95413237057aed5a67d80cb03bb488353`
- sealed `r1`: `sha256:07cf48b9d5daff4653732d6d5792bcbcc6a7548b5cc326d2ed4c06ed22d9515e`
- sealed `r2`: `sha256:34b5bc008b0b2339412ffea7eab4a22fbdd0fa4010555aa3993dd2aa2ecf8d2c`
- manifest index: `sha256:97293d008f8c13febebf851d6af44310b222d1e86f84376827b30a7413b5903b`

### Section-12 / 13 Watchlist Check (Applied)

1. Paper-20 evidence integrity now explicitly frozen by lock hash anchor.
2. Claim-lane and policy boundaries unchanged (explore-only maintenance).
3. Output-root hygiene preserved under `outputs/S41/...`.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

S42 real packet + Section-1/Section-7 end-to-end consumer replay witness.

## Session S42 - Fresh Packet + End-to-End Consumer Replay Witness (2026-03-09)

### Goal

Produce one fresh `v21` packet, validate Section-1 compatibility on that packet, and seal an end-to-end Section-7 consumer replay witness with deterministic rerun.

### Changed Files

- `experiments/scripts/v21_section42_e2e_consumer_replay.py` (patched: scope-guard text check corrected to read values, not mapping keys)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Fresh packet runs:
- first attempt (sandbox, CPU fallback):
  - `/bin/bash -lc './venv/bin/python simulations/active/simulation-v21-cuda.py --headless --headless-steps 120 --nx 128 --ny 128 --seed 7 --storage-mode disk --snapshot-interval 100 --closure-mode soft --domain-mode adaptive --nonlocal-mode on --homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE --homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02 --homeostat-source-balance global --homeostat-source-shape mask_high --domain-adapt-interval 3 --outdir outputs/S42/v21-fresh-packet-2026-03-09-r1 > outputs/S42/v21-fresh-packet-2026-03-09-r1/run.log 2>&1'`
- corrected CUDA rerun (escalated):
  - same command with `--outdir outputs/S42/v21-fresh-packet-2026-03-09-r2`
2. Section-1 gate on fresh hook stream:
- `./venv/bin/python experiments/scripts/v21_section1_compat_contract.py run-gate --hook-stream outputs/S42/v21-fresh-packet-2026-03-09-r2/telemetry/simulation-v21-cuda-seed-7-1773076068-308787.jsonl --report outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/v20_dt_collapse_routeb_evaluability_v1.json --report outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/v20_dt_collapse_routeb_window_stability_v1.json --report outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2/reports/v20_dt_collapse_meta_synthesis_v1.json --report outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2/reports/v20_dt_collapse_confidence_v1.json --policy-id v21_cross_family_compare_optin_v1 --out-dir outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r1`
- same command with `--out-dir outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r2`
3. Section-42 replay witness:
- fail-proof (bad/old hook path):
  - `./venv/bin/python experiments/scripts/v21_section42_e2e_consumer_replay.py --fresh-hook-stream outputs/S42/v21-fresh-packet-2026-03-09-r1/telemetry/simulation-v21-cuda-seed-7-1773076040-306697.jsonl --section1-gate-report outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r1/reports/v21_explore_compatibility_gate_v1.json --section7-report outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --out-dir outputs/S42/v21-section42-e2e-consumer-replay-missing-fresh-hook-proof-2026-03-09-r1`
- patched script reruns:
  - same command with fresh CUDA hook path and `--out-dir outputs/S42/v21-section42-e2e-consumer-replay-2026-03-09-r1`
  - same sealed command with `--out-dir outputs/S42/v21-section42-e2e-consumer-replay-2026-03-09-r2`
4. Validation checks:
- `rg -n 'Using device' outputs/S42/v21-fresh-packet-2026-03-09-r1/run.log outputs/S42/v21-fresh-packet-2026-03-09-r2/run.log`
- `python - <<'PY'` compare Section-1 gate `r1`/`r2` (timestamp dropped)
- `python - <<'PY'` compare Section-42 report `r1`/`r2` (timestamp dropped)
5. Manifests/index/hashes:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ...` for all S42 roots (fresh-packet r1/r2, section1 r1/r2, section42 fail-proof/r1/r2, index)
- `python - <<'PY'` emit `outputs/S42/v21-s42-manifest-index-2026-03-09-r1/reports/v21_s42_manifest_index_v1.{json,md}`
- `find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"` (all S42 roots)

### Key Outcomes

1. CPU first attempt was detected and preserved as reversal evidence (`Using device: cpu`).
2. Sealed packet rerun used CUDA (`Using device: cuda`).
3. Fresh-packet Section-1 gate passed (`r1`,`r2`) with deterministic no-diff (timestamp dropped).
4. Section-42 replay fail-proof root fails as expected; sealed `r1`/`r2` pass with deterministic no-diff.
5. S42 remains compatibility/control-surface evidence, not phenomenological equivalence proof.

### Failed Attempt / Reversal (Mandatory Trace)

1. Runtime device reversal:
- first fresh packet root `outputs/S42/v21-fresh-packet-2026-03-09-r1` used CPU.
- reran as `outputs/S42/v21-fresh-packet-2026-03-09-r2` on CUDA.
2. Script logic reversal:
- initial Section-42 scope-guard check looked at mapping keys, causing false-negative risk.
- patched `v21_section42_e2e_consumer_replay.py` to check guard text values (`scope_guard`/`intent`), then reran sealed roots.
3. Intentional fail-proof root retained:
- `outputs/S42/v21-section42-e2e-consumer-replay-missing-fresh-hook-proof-2026-03-09-r1` (`all_pass=false`).

### Persistent Artifact Evidence Paths

- `outputs/S42/v21-fresh-packet-2026-03-09-r1`
- `outputs/S42/v21-fresh-packet-2026-03-09-r2`
- `outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r1`
- `outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r2`
- `outputs/S42/v21-section42-e2e-consumer-replay-missing-fresh-hook-proof-2026-03-09-r1`
- `outputs/S42/v21-section42-e2e-consumer-replay-2026-03-09-r1`
- `outputs/S42/v21-section42-e2e-consumer-replay-2026-03-09-r2`
- `outputs/S42/v21-s42-manifest-index-2026-03-09-r1`

Root manifest hashes:
- packet `r1` (CPU attempt): `sha256:33c8936f9b1251177a71fa3c84a9816d55c446c216fde3997c74005e246edb0d`
- packet `r2` (CUDA sealed): `sha256:16827a93b8661ab072f1ee8f6614995c44af21f5d16dfa088ec0cd7f4fd83a95`
- Section-1 gate `r1`: `sha256:42ea9e813b3bcda6f473c827d55615d0ef31ee122dfd3b4c8473bb92f09e7376`
- Section-1 gate `r2`: `sha256:18cf504c3c94daf3a2428489465d22a9fe8aabb92ac25fdf93f97fd0caaa42bc`
- Section-42 fail-proof: `sha256:33be8106b5b147b0a343236c0cde782bbeef2dc6ea595eaf169a2479008aa3bb`
- Section-42 sealed `r1`: `sha256:1e9e0357d3a57b09a157be80e421d2d9bc7db959cdd64c9018035302f8a82bab`
- Section-42 sealed `r2`: `sha256:62437779b59bc154467cdc0b6d1516665a502af8bb84c0b72c6cd6356e85f58f`
- manifest index: `sha256:3f91d4e84da7d748cca37776a7fe52b7ba2beabb4cf57444113f26bb5f901027`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level semantics lock preserved; no promotion language introduced.
2. CUDA-only heavy-run rule corrected immediately after CPU detection.
3. Consumer-compatibility evidence remains scoped and non-promoting.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

S43 final determinism audit over representative S31/S37/S38/S40/S41/S42 pairs.

## Session S43 - Final Determinism Audit (2026-03-09)

### Goal

Add a final determinism audit over representative prior section pairs with fail-proof + sealed rerun evidence.

### Changed Files

- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Determinism audit runs:
- fail-proof:
  - `./venv/bin/python experiments/scripts/v21_final_determinism_audit.py --pair bad_pair:outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json:outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json --volatile-key generated_at_utc --out-dir outputs/S43/v21-final-determinism-audit-bad-pair-proof-2026-03-09-r1`
- sealed `r1`:
  - `./venv/bin/python experiments/scripts/v21_final_determinism_audit.py --pair s31:outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r1/reports/v21_section3a_parameter_effect_witness_dt_v1.json:outputs/S31/v21-section3a-effect-witness-dt-envelope-report-2026-03-09-r2/reports/v21_section3a_parameter_effect_witness_dt_v1.json --pair s37:outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r1/reports/v21_section11_closeout_snapshot_v1.json:outputs/S37/v21-section11-closeout-snapshot-2026-03-09-r2/reports/v21_section11_closeout_snapshot_v1.json --pair s38:outputs/S38/v21-section8-followon-boundary-2026-03-09-r1/reports/v21_section8_claim_lane_boundary_v1.json:outputs/S38/v21-section8-followon-boundary-2026-03-09-r2/reports/v21_section8_claim_lane_boundary_v1.json --pair s40:outputs/S40/v21-cross-section-seal-gate-2026-03-09-r1/reports/v21_cross_section_seal_gate_v1.json:outputs/S40/v21-cross-section-seal-gate-2026-03-09-r2/reports/v21_cross_section_seal_gate_v1.json --pair s41:outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r1/reports/v21_paper20_integrity_freeze_check_v1.json:outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r2/reports/v21_paper20_integrity_freeze_check_v1.json --pair s42:outputs/S42/v21-section42-e2e-consumer-replay-2026-03-09-r1/reports/v21_section42_e2e_consumer_replay_v1.json:outputs/S42/v21-section42-e2e-consumer-replay-2026-03-09-r2/reports/v21_section42_e2e_consumer_replay_v1.json --volatile-key generated_at_utc --out-dir outputs/S43/v21-final-determinism-audit-2026-03-09-r1`
- same sealed command with `--out-dir outputs/S43/v21-final-determinism-audit-2026-03-09-r2`
2. Manifests/index/hashes:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ...` for fail-proof, sealed `r1`, sealed `r2`, and S43 index root.
- `python - <<'PY'` emit `outputs/S43/v21-s43-manifest-index-2026-03-09-r1/reports/v21_s43_manifest_index_v1.{json,md}`.
- `find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"` (all S43 roots)

### Key Outcomes

1. Fail-proof bad pair reports `all_pass=false` with failing label `bad_pair`.
2. Sealed `r1`/`r2` pass (`all_pass=true`) with pair_count `6`.
3. Determinism audit confirms semantic no-diff for all selected pairs after dropping `generated_at_utc`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Intentional fail-proof bad pair:
- `outputs/S43/v21-final-determinism-audit-bad-pair-proof-2026-03-09-r1`.
2. Reversal/fix:
- switched to correct same-schema pair set and reran sealed `r1`/`r2`.

### Persistent Artifact Evidence Paths

- `outputs/S43/v21-final-determinism-audit-bad-pair-proof-2026-03-09-r1`
- `outputs/S43/v21-final-determinism-audit-2026-03-09-r1`
- `outputs/S43/v21-final-determinism-audit-2026-03-09-r2`
- `outputs/S43/v21-s43-manifest-index-2026-03-09-r1`

Root manifest hashes:
- fail-proof: `sha256:e56e819ebaaef918ed68db9e83d12f90d25f5846a6f2ed7db04b2b437f52b73f`
- sealed `r1`: `sha256:5296d88332d13a7ebd8637a86b1c5f46699feb0c66f0da09efe36710a3e3c0b7`
- sealed `r2`: `sha256:e5ee34152f7943bd632c6a5d4fced36eac4b2283abfd33a49017bb0effb7f35d`
- manifest index: `sha256:c4559d5a71fc044e8c8fb8863d3337b40688e06a1443f4f5c43a0124614f7c25`

### Section-12 / 13 Watchlist Check (Applied)

1. Determinism audit remains operational (no semantic promotion layer).
2. Pair allowance remains explicit and narrow (no wildcard schema broadening).
3. Output-root hygiene preserved under `outputs/S43/...`.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

S44 Paper-21A final seal gate over S40/S41/S42/S43 plus S8/S9 seals and checklist exit criteria.

## Session S44 - Paper-21A Final Seal Gate (2026-03-09)

### Goal

Run the final Paper-21A seal gate with fail-proof and deterministic sealed rerun while preserving immutable-root discipline.

### Changed Files

- `experiments/scripts/v21_paper21a_final_seal.py` (parser fix: accepts both `Exit Guard` and `Initial Exit Criteria` headings)
- `tests/test_v21_s39_to_s44_gates.py` (regression updated to validate `Initial Exit Criteria` heading)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Initial S44 run set (revealed parser mismatch):
- fail-proof:
  - `./venv/bin/python experiments/scripts/v21_paper21a_final_seal.py --s40-report outputs/S40/v21-cross-section-seal-gate-2026-03-09-r1/reports/v21_cross_section_seal_gate_v1.json --s41-report outputs/S41/v21-paper20-integrity-freeze-check-2026-03-09-r1/reports/v21_paper20_integrity_freeze_check_v1.json --s42-report outputs/S42/v21-section42-e2e-consumer-replay-missing-fresh-hook-proof-2026-03-09-r1/reports/v21_section42_e2e_consumer_replay_v1.json --s43-report outputs/S43/v21-final-determinism-audit-2026-03-09-r1/reports/v21_final_determinism_audit_v1.json --s8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json --s9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r1/reports/v21_section9_seal_v1.json --out-dir outputs/S44/v21-paper21a-final-seal-missing-e2e-proof-2026-03-09-r1`
- sealed attempts:
  - same with passing S42 and `--out-dir outputs/S44/v21-paper21a-final-seal-2026-03-09-r1`
  - same with `r2` inputs and `--out-dir outputs/S44/v21-paper21a-final-seal-2026-03-09-r2`
2. Parser/test fix:
- `python -m py_compile experiments/scripts/v21_paper21a_final_seal.py tests/test_v21_s39_to_s44_gates.py`
- `./venv/bin/python -m pytest -q tests/test_v21_s39_to_s44_gates.py`
3. Corrected S44 rerun set (immutable new roots):
- fail-proof rerun:
  - same fail-proof command with `--out-dir outputs/S44/v21-paper21a-final-seal-missing-e2e-proof-2026-03-09-r2`
- sealed reruns:
  - passing inputs to `--out-dir outputs/S44/v21-paper21a-final-seal-2026-03-09-r3`
  - passing `r2` inputs to `--out-dir outputs/S44/v21-paper21a-final-seal-2026-03-09-r4`
- determinism check:
  - `python - <<'PY'` compare `r3` vs `r4` dropping `generated_at_utc`.
4. Manifests/index/hashes:
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest ...` for corrected fail-proof `r2`, sealed `r3`, sealed `r4`, and corrected index root.
- `python - <<'PY'` emit `outputs/S44/v21-s44-manifest-index-2026-03-09-r2/reports/v21_s44_manifest_index_v1.{json,md}`.
- `find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"` (corrected S44 roots)

### Key Outcomes

1. Initial S44 sealed attempts (`r1`/`r2`) failed because parser only recognized `Exit Guard` heading while checklist uses `Initial Exit Criteria`.
2. Parser was fixed fail-closed to accept both headings; regression tests pass (`6 passed`).
3. Corrected fail-proof root `r2` fails as expected with missing e2e precondition.
4. Corrected sealed roots `r3`/`r4` pass all hard checks:
- `paper21a_initial_wave_sealed=true`,
- `exit_guard_checked_count=8`, `exit_guard_unchecked_count=0`.
5. Determinism holds for corrected sealed rerun (`r3` vs `r4`, timestamp dropped).

### Failed Attempt / Reversal (Mandatory Trace)

1. Non-intentional failure discovered in initial S44 sealed attempts:
- roots: `outputs/S44/v21-paper21a-final-seal-2026-03-09-r1`, `...-r2`
- cause: checklist parser heading mismatch.
2. Reversal/fix:
- patched parser and test, then reran in immutable new roots (`...-r3`, `...-r4`).
3. Intentional fail-proof retained post-fix:
- `outputs/S44/v21-paper21a-final-seal-missing-e2e-proof-2026-03-09-r2` (`all_pass=false`).

### Persistent Artifact Evidence Paths

Corrected S44 roots:
- `outputs/S44/v21-paper21a-final-seal-missing-e2e-proof-2026-03-09-r2`
- `outputs/S44/v21-paper21a-final-seal-2026-03-09-r3`
- `outputs/S44/v21-paper21a-final-seal-2026-03-09-r4`
- `outputs/S44/v21-s44-manifest-index-2026-03-09-r2`

Root manifest hashes:
- fail-proof `r2`: `sha256:6d7440bdbff4c8c38a8a87ee9cc776448767b4cddbe8d9a23690401d0d09ca2d`
- sealed `r3`: `sha256:ea57b7e9571b539410e293f9b94847ecb5a4fd7ddcae0a312cf4f031f30c9c27`
- sealed `r4`: `sha256:9cb577bb4cbd4f1da6315c185b4d0b162511569ecae10e11148fadc4bee1c766`
- manifest index `r2`: `sha256:6be1738c85b1fe554f88ef014743963d6b90c27d587288f841c79d4d34fb1818`

Initial (superseded) S44 roots retained as reversal evidence:
- `outputs/S44/v21-paper21a-final-seal-missing-e2e-proof-2026-03-09-r1`
- `outputs/S44/v21-paper21a-final-seal-2026-03-09-r1`
- `outputs/S44/v21-paper21a-final-seal-2026-03-09-r2`
- `outputs/S44/v21-s44-manifest-index-2026-03-09-r1`

### Section-12 / 13 Watchlist Check (Applied)

1. Final seal remains explore-only and non-promoting; claim-lane deferred.
2. Boundary preconditions remain exact and fail-closed.
3. Summary/report semantics remain operational (`candidate/criteria` style), not ontological.
4. Output-root hygiene preserved under `outputs/S44/...` with immutable rerun roots.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Section-9 follow-up can proceed with S44 corrected seal as active prerequisite, while preserving Section-8 boundary checks and non-promotion scope.

## Session S45 - S40-S44 Hardening Pass from Review Feedback (2026-03-09)

### Goal

Implement requested hardening on S40-S44 gates and produce fresh immutable evidence roots showing:
1. fail-closed schema/scope prerequisites,
2. explicit canonical-vs-noncanonical `v20` freeze scope boundary,
3. Section-42 semantic-provenance + non-promotion summary-surface locks,
4. Section-43 declared determinism projection contract,
5. Section-44 acceptance-mapping/closure-statement seal surface.

### Changed Files

- `experiments/scripts/v21_cross_section_seal_gate.py`
- `experiments/scripts/v21_paper20_integrity_freeze_check.py`
- `experiments/scripts/v21_section42_e2e_consumer_replay.py`
- `experiments/scripts/v21_final_determinism_audit.py`
- `experiments/scripts/v21_paper21a_final_seal.py`
- `tests/test_v21_s39_to_s44_gates.py`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Code/test hardening validation:
- `python -m py_compile experiments/scripts/v21_cross_section_seal_gate.py experiments/scripts/v21_paper20_integrity_freeze_check.py experiments/scripts/v21_section42_e2e_consumer_replay.py experiments/scripts/v21_final_determinism_audit.py experiments/scripts/v21_paper21a_final_seal.py tests/test_v21_s39_to_s44_gates.py`
- `./venv/bin/python -m pytest -q tests/test_v21_s39_to_s44_gates.py`

2. S45 hardened gates (fail-proof + sealed reruns):
- `./venv/bin/python experiments/scripts/v21_cross_section_seal_gate.py ... --out-dir outputs/S45/v21-s40-hardened-gate-bad-scope-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_cross_section_seal_gate.py ... --out-dir outputs/S45/v21-s40-hardened-gate-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_cross_section_seal_gate.py ... --out-dir outputs/S45/v21-s40-hardened-gate-2026-03-09-r2`
- `./venv/bin/python experiments/scripts/v21_paper20_integrity_freeze_check.py --lock outputs/S45/v21-s41-hardened-bad-lock-input-2026-03-09-r1/reports/v20_canonical_roots_lock_noncanonical_v1.json --out-dir outputs/S45/v21-s41-hardened-freeze-check-bad-lock-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_paper20_integrity_freeze_check.py --lock experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json --out-dir outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_paper20_integrity_freeze_check.py --lock experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json --out-dir outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r2`
- `./venv/bin/python experiments/scripts/v21_section42_e2e_consumer_replay.py --fresh-hook-stream outputs/S42/v21-fresh-packet-2026-03-09-r2/telemetry/simulation-v21-cuda-seed-7-1773076068-308787.jsonl --section1-gate-report outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r2/reports/v21_explore_compatibility_gate_v1.json --section7-compat-report outputs/S45/v21-s42-hardened-bad-summary-input-2026-03-09-r1/reports/v21_section7_consumer_compatibility_v1_bad_summary.json --out-dir outputs/S45/v21-s42-hardened-e2e-bad-summary-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_section42_e2e_consumer_replay.py --fresh-hook-stream outputs/S42/v21-fresh-packet-2026-03-09-r2/telemetry/simulation-v21-cuda-seed-7-1773076068-308787.jsonl --section1-gate-report outputs/S42/v21-section1-gate-fresh-packet-2026-03-09-r2/reports/v21_explore_compatibility_gate_v1.json --section7-compat-report outputs/S35/v21-section7-consumer-compat-shape-2026-03-09-r3/reports/v21_section7_consumer_compatibility_v1.json --out-dir outputs/S45/v21-s42-hardened-e2e-2026-03-09-r1`
- same Section-42 sealed command with `--out-dir outputs/S45/v21-s42-hardened-e2e-2026-03-09-r2`
- `./venv/bin/python experiments/scripts/v21_final_determinism_audit.py --projection-id unsupported_projection --pair p:outputs/S40/v21-cross-section-seal-gate-2026-03-09-r1/reports/v21_cross_section_seal_gate_v1.json:outputs/S40/v21-cross-section-seal-gate-2026-03-09-r2/reports/v21_cross_section_seal_gate_v1.json --volatile-key generated_at_utc --out-dir outputs/S45/v21-s43-hardened-determinism-bad-projection-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_final_determinism_audit.py --projection-id v21_determinism_projection_v1 --pair s40:outputs/S45/v21-s40-hardened-gate-2026-03-09-r1/reports/v21_cross_section_seal_gate_v1.json:outputs/S45/v21-s40-hardened-gate-2026-03-09-r2/reports/v21_cross_section_seal_gate_v1.json --pair s41:outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r1/reports/v21_paper20_integrity_freeze_check_v1.json:outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r2/reports/v21_paper20_integrity_freeze_check_v1.json --pair s42:outputs/S45/v21-s42-hardened-e2e-2026-03-09-r1/reports/v21_section42_e2e_consumer_replay_v1.json:outputs/S45/v21-s42-hardened-e2e-2026-03-09-r2/reports/v21_section42_e2e_consumer_replay_v1.json --volatile-key generated_at_utc --out-dir outputs/S45/v21-s43-hardened-determinism-2026-03-09-r1`
- same Section-43 sealed command with `--out-dir outputs/S45/v21-s43-hardened-determinism-2026-03-09-r2`
- `./venv/bin/python experiments/scripts/v21_paper21a_final_seal.py --s40-report outputs/S45/v21-s40-hardened-gate-2026-03-09-r1/reports/v21_cross_section_seal_gate_v1.json --s41-report outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r1/reports/v21_paper20_integrity_freeze_check_v1.json --s42-report outputs/S45/v21-s42-hardened-e2e-bad-summary-proof-2026-03-09-r1/reports/v21_section42_e2e_consumer_replay_v1.json --s43-report outputs/S45/v21-s43-hardened-determinism-2026-03-09-r1/reports/v21_final_determinism_audit_v1.json --s8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --s9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --out-dir outputs/S45/v21-s44-hardened-final-seal-missing-e2e-proof-2026-03-09-r1`
- `./venv/bin/python experiments/scripts/v21_paper21a_final_seal.py --s40-report outputs/S45/v21-s40-hardened-gate-2026-03-09-r1/reports/v21_cross_section_seal_gate_v1.json --s41-report outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r1/reports/v21_paper20_integrity_freeze_check_v1.json --s42-report outputs/S45/v21-s42-hardened-e2e-2026-03-09-r1/reports/v21_section42_e2e_consumer_replay_v1.json --s43-report outputs/S45/v21-s43-hardened-determinism-2026-03-09-r1/reports/v21_final_determinism_audit_v1.json --s8-seal-report outputs/S25/v21-section8-seal-2026-03-09-r2/reports/v21_section8_seal_v1.json --s9-seal-report outputs/S29/v21-levelc-bridge-section9-seal-2026-03-09-r2/reports/v21_section9_seal_v1.json --out-dir outputs/S45/v21-s44-hardened-final-seal-2026-03-09-r1`
- variant sealed run with `r2` evidence paths:
  - `... --out-dir outputs/S45/v21-s44-hardened-final-seal-2026-03-09-r2`
- deterministic anchor rerun with same inputs as `r1`:
  - `... --out-dir outputs/S45/v21-s44-hardened-final-seal-2026-03-09-r3`

3. S45 manifest/index packaging:
- `PYTHONPATH=experiments/scripts ./venv/bin/python - <<'PY'` one-shot manifest writer + `v21_s45_manifest_index_v1.{json,md}` generator over all S45 roots.
- `for root in $(find outputs/S45 -mindepth 1 -maxdepth 1 -type d -name 'v21-*' | sort); do find "$root" -type f | sort | xargs -r sha256sum > "$root/file_hashes.sha256"; done`

### Key Outcomes

1. S40 hardening is now fail-closed on prerequisite scope/schema contract:
- bad-scope proof `all_pass=false`, sealed `r1/r2 all_pass=true`, deterministic (`r1/r2` no timestamp diff).
2. S41 now explicitly separates canonical historical `v20` freeze scope from noncanonical exploratory `v20` roots:
- bad-lock proof `all_pass=false`, sealed `r1/r2 all_pass=true`, deterministic (`r1/r2` no timestamp diff), explicit boundary payload emitted.
3. S42 now checks packet semantic provenance and summary-surface non-promotion discipline:
- bad-summary proof `all_pass=false`, sealed `r1/r2 all_pass=true`, deterministic (`r1/r2` no timestamp diff), forbidden promotion token check enforced.
4. S43 now uses declared projection semantics:
- unsupported projection proof `all_pass=false`, sealed projection `v21_determinism_projection_v1` `r1/r2 all_pass=true`, deterministic (`r1/r2` no timestamp diff).
5. S44 now exposes acceptance mapping + explicit closure statement (`what_is_complete` / `what_remains_intentionally_not_activated`) and aggregation-only seal mode:
- missing-e2e proof `all_pass=false`, sealed `r1 all_pass=true`, closure statement present.

### Failed Attempt / Reversal (Mandatory Trace)

1. S45 intentionally produced fail-proof roots for each hardened gate:
- `outputs/S45/v21-s40-hardened-gate-bad-scope-proof-2026-03-09-r1`
- `outputs/S45/v21-s41-hardened-freeze-check-bad-lock-proof-2026-03-09-r1`
- `outputs/S45/v21-s42-hardened-e2e-bad-summary-proof-2026-03-09-r1`
- `outputs/S45/v21-s43-hardened-determinism-bad-projection-proof-2026-03-09-r1`
- `outputs/S45/v21-s44-hardened-final-seal-missing-e2e-proof-2026-03-09-r1`
2. S44 deterministic pair refinement:
- initial comparison `r1` vs `r2` was not equal due evidence-path mapping variant,
- corrected deterministic anchor pair is `r1` vs `r3` (same inputs, timestamp dropped => no diff).

### Persistent Artifact Evidence Paths

S45 roots (complete set under one session prefix):
- `outputs/S45/v21-s40-hardened-bad-scope-input-2026-03-09-r1`
- `outputs/S45/v21-s40-hardened-gate-bad-scope-proof-2026-03-09-r1`
- `outputs/S45/v21-s40-hardened-gate-2026-03-09-r1`
- `outputs/S45/v21-s40-hardened-gate-2026-03-09-r2`
- `outputs/S45/v21-s41-hardened-bad-lock-input-2026-03-09-r1`
- `outputs/S45/v21-s41-hardened-freeze-check-bad-lock-proof-2026-03-09-r1`
- `outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r1`
- `outputs/S45/v21-s41-hardened-freeze-check-2026-03-09-r2`
- `outputs/S45/v21-s42-hardened-bad-summary-input-2026-03-09-r1`
- `outputs/S45/v21-s42-hardened-e2e-bad-summary-proof-2026-03-09-r1`
- `outputs/S45/v21-s42-hardened-e2e-2026-03-09-r1`
- `outputs/S45/v21-s42-hardened-e2e-2026-03-09-r2`
- `outputs/S45/v21-s43-hardened-determinism-bad-projection-proof-2026-03-09-r1`
- `outputs/S45/v21-s43-hardened-determinism-2026-03-09-r1`
- `outputs/S45/v21-s43-hardened-determinism-2026-03-09-r2`
- `outputs/S45/v21-s44-hardened-final-seal-missing-e2e-proof-2026-03-09-r1`
- `outputs/S45/v21-s44-hardened-final-seal-2026-03-09-r1`
- `outputs/S45/v21-s44-hardened-final-seal-2026-03-09-r2`
- `outputs/S45/v21-s44-hardened-final-seal-2026-03-09-r3`
- `outputs/S45/v21-s45-manifest-index-2026-03-09-r1`

S45 manifest index report:
- `outputs/S45/v21-s45-manifest-index-2026-03-09-r1/reports/v21_s45_manifest_index_v1.json`
- `outputs/S45/v21-s45-manifest-index-2026-03-09-r1/reports/v21_s45_manifest_index_v1.md`

S45 key root manifest hashes:
- S40 bad-scope proof: `sha256:a5ef46d9ee2b6ba3046c99cb93b681b6c93e246672bf63abb5a9ecc14bdacd4b`
- S40 sealed `r1`: `sha256:57e165d4d543d690d357220b295a86e9cd44221ce8db5e4af51ca72ba5dcf23f`
- S41 bad-lock proof: `sha256:ab67dc7a6ab85e2b51a26b5549b06045c497afa77fd85a71c43751e22a18cf85`
- S41 sealed `r1`: `sha256:2dde2163f064c1a9c1e9a9cc949e8a447a902b8f18e8c927491ea8093f829dde`
- S42 bad-summary proof: `sha256:9b32a2460e1ed7b9da78f1f893493727e64a32c0a4b1796e2d8c9c566980e7a3`
- S42 sealed `r1`: `sha256:3bb6960db93b1abce002e200f4ef92eee0b05a9cf028cbfffca7a7f27f9aba7f`
- S43 bad-projection proof: `sha256:1ad928c483e1ef4174c36f87b4bddc0b9fcd0ea49ab584873d4290d6e7835c86`
- S43 sealed `r1`: `sha256:350e1eb20f193c2fa34658ec685f6316a3dd2121d3eb155f7151b0a9dcda1ec8`
- S44 bad-e2e proof: `sha256:bcf7abd300931ed1fef15376391a62e5f59c7c4517db69eec68911b8bd24be2a`
- S44 sealed `r1`: `sha256:1c61f3e0c4f9a438786ab316342298583a9f88989399aa26c7dd01ddf3a86ec6`
- S45 manifest index root: `sha256:ee801ce90f236618cf1a62459bb128ca4cdffd585016d0f784cae064ea4b59cc`

### Section-12 / 13 Watchlist Check (Applied)

1. Three-level spark semantics boundary preserved; no Level-C promotion introduced.
2. Scope checks tightened, not widened.
3. Final seal surface remains acceptance/closure aggregation, not a new analysis lane.
4. Output-root hygiene preserved with per-root manifests under `outputs/S45/...`.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

S46 can now proceed on Section-9 follow-on science-side scope with S45 hardened S40-S44 gates as active closure preconditions.

## Session S45A - Experiments README Registration for Paper-21 (2026-03-09)

### Goal

Register Paper-21/Paper-21A in `experiments/README.md` so repository-level navigation reflects completed `v21` explore-lane work and closeout evidence surfaces.

### Changed Files

- `experiments/README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discovery/read context:
- `ls -la experiments | sed -n '1,200p'`
- `rg --files experiments | rg -i 'readme\.md$|readme$'`
- `sed -n '1,260p' experiments/README.md`
- `rg -n "Paper 20|Paper X|Paper-20 companion docs|Clarification:" experiments/README.md | sed -n '1,120p'`
- `sed -n '24,90p' experiments/README.md`
- `sed -n '610,690p' experiments/README.md`
2. Edit:
- `apply_patch` to update `experiments/README.md` with Paper-21 index/clarification/companions/section content.

### Key Outcomes

1. Added Paper-21 to top paper index list.
2. Added Paper-21 clarification bullet in program-scope summary.
3. Added Paper-21 companion docs block (`21`, `21A`, `21B`, `21C`, `21D`).
4. Added dedicated Paper-21 section (summary, closure framing, core scripts, canonical closure roots).

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this doc-only registration session.

### Persistent Artifact Evidence Paths

- `experiments/README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Wording preserves three-level semantics discipline and non-promotion scope.
2. Claim-lane remains explicitly deferred in README summary surface.
3. Canonical closure roots are referenced as evidence surfaces, not as claim-lane promotion artifacts.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Paper-21/Paper-21A documentation closeout is complete unless further editorial changes are requested.

## Session S45B - Root README Registration for Paper-20/Paper-21 (2026-03-09)

### Goal

Update repository root `README.md` so project-level arc text explicitly includes Paper 20 and Paper 21 (not only through Paper 19).

### Changed Files

- `README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discovery/read:
- `ls -la | sed -n '1,120p'`
- `rg --files | rg 'README\.md$'`
- `sed -n '1,260p' README.md`
2. Edit:
- `apply_patch` on `README.md` to add Paper 20/21 mentions in:
  - project-arc overview paragraph,
  - recommended simulator lane list,
  - analysis bullet list,
  - scope/caveats synthesis paragraph.

### Key Outcomes

1. Main README now explicitly references Paper 20 and Paper 21 in the top-level narrative.
2. Entry-point lane range now includes `simulation-v21-cuda.py`.
3. Analysis/scope bullets now cover Papers 20* and 21*.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this doc-only update.

### Persistent Artifact Evidence Paths

- `README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Wording remains explore-only/non-promotion for Paper 21.
2. No policy/threshold/runtime behavior was changed in this documentation session.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Documentation closeout complete unless further wording adjustments are requested.

## Session S45C - Root README v21 Envelope/Knob Addendum (2026-03-09)

### Goal

Extend root `README.md` so it explicitly documents:
1. `simulation-v21-cuda.py` as an active lane,
2. the locked v21 homeostasis envelope command used in Paper-21 carryover replay,
3. the three additional spark knobs (`direct_force_scale`, `threshold_base`, `threshold_closure_slope`).

### Changed Files

- `README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discovery/read:
- `rg -n "argparse|add_argument\(|spark_|homeostat|domain-adapt-interval|simulation-v21" simulations/active/simulation-v21-cuda.py`
- `sed -n '300,380p' simulations/active/simulation-v21-cuda.py`
- `rg -n "spark-proxy-direct-force-scale|SPARK_PROXY_DIRECT_FORCE_SCALE|proxy_direct_force" simulations/active/simulation-v21-cuda.py`
- `sed -n '1,260p' README.md`
2. Edit:
- `apply_patch` on `README.md`:
  - `v1...v21` wording update,
  - active lane range update to `v21`,
  - new v21 homeostasis-envelope command,
  - explicit three additional spark knobs list with defaults.

### Key Outcomes

1. Root README now includes a concrete v21 homeostasis envelope command with locked cadence (`--domain-adapt-interval 3`) and full homeostat settings.
2. Root README now names the three additional spark knobs explicitly:
- `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`
- `--spark-threshold-base`
- `--spark-threshold-closure-slope`
3. Active simulator lane references now consistently include `simulation-v21-cuda.py`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this doc-only addendum session.

### Persistent Artifact Evidence Paths

- `README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Semantic wording remains explore-only/non-promotion.
2. Added knobs are documented as control surfaces; no claim-lane semantics implied.
3. No runtime/policy mutation was performed in this session.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

README registration for Paper-21 runtime envelope/knobs is complete unless further wording adjustments are requested.

## Session S45D - Root README v21 End-Section Addendum (2026-03-09)

### Goal

Add a dedicated `v21` simulator section in root `README.md` directly after the existing `v19` simulator section, including:
1. v21 lane identity/scope framing,
2. locked homeostasis envelope details,
3. the three additional spark knobs.

### Changed Files

- `README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate insertion point:
- `rg -n "v19|v12–v19|Paper 19|Scope and caveats" README.md`
- `sed -n '470,620p' README.md`
2. Edit:
- `apply_patch` adding `## Simulation v21 CUDA (...)` section after the `v19` companion block and before `## Observations`.

### Key Outcomes

1. Root README now contains a dedicated end-section entry for `simulation-v21-cuda.py` after the `v19` section.
2. The section explicitly lists the locked homeostasis envelope settings and cadence lock (`--domain-adapt-interval 3`).
3. The section explicitly lists the three additional spark knobs:
- `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE`
- `--spark-threshold-base`
- `--spark-threshold-closure-slope`

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this doc-only update.

### Persistent Artifact Evidence Paths

- `README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Wording preserves explore-only / non-promotion boundaries.
2. v21 knob documentation remains operational and does not imply claim-lane activation.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

README v21 end-section registration is complete unless additional editorial changes are requested.

## Session S45E - Scripts README Registration for v20/v21 Families (2026-03-09)

### Goal

Add explicit Paper-20 (`v20_*`) and Paper-21 (`v21_*`) script-family entries to `experiments/scripts/README.md`.

### Changed Files

- `experiments/scripts/README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read current scripts README:
- `sed -n '1,320p' experiments/scripts/README.md`
- `sed -n '320,520p' experiments/scripts/README.md`
2. Discover available v20/v21 scripts:
- `rg --files experiments/scripts | rg '/v20_|/v21_|run_v21_|run_v20_'`
3. Verify representative CLI surfaces:
- `./venv/bin/python experiments/scripts/v20_section1_contracts.py --help`
- `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py --help`
- `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py --help`
- `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py --help`
- `./venv/bin/python experiments/scripts/v20_section10b_final_closeout.py --help`
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py --help`
- `./venv/bin/python experiments/scripts/v21_section1_compat_contract.py --help`
- `./venv/bin/python experiments/scripts/v21_section6_levelb_split_report.py --help`
- `./venv/bin/python experiments/scripts/v21_section8_claim_lane_boundary.py --help`
- `./venv/bin/python experiments/scripts/v21_cross_section_seal_gate.py --help`
- `./venv/bin/python experiments/scripts/v21_paper20_integrity_freeze_check.py --help`
- `./venv/bin/python experiments/scripts/v21_section42_e2e_consumer_replay.py --help`
- `./venv/bin/python experiments/scripts/v21_final_determinism_audit.py --help`
- `./venv/bin/python experiments/scripts/v21_paper21a_final_seal.py --help`
- `./venv/bin/python experiments/scripts/v21_output_hygiene.py --help`
- `./venv/bin/python experiments/scripts/run_v21_readback_persistence_controls.py --help`
4. Edit:
- `apply_patch` to add two new blocks in `experiments/scripts/README.md`:
  - `Paper-20 (v20_*) key scripts`
  - `Paper-21 (v21_*) key scripts`

### Key Outcomes

1. Scripts README now explicitly documents key v20 script entrypoints and usage surfaces.
2. Scripts README now explicitly documents key v21 script entrypoints (Sections 1/6/8/40/41/42/43/44 + hygiene + wrapper).
3. Documentation now reflects current Paper-20/Paper-21 operational script inventory.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this doc-only update.

### Persistent Artifact Evidence Paths

- `experiments/scripts/README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Documentation remains non-promoting and operational.
2. No runtime/policy/threshold changes were introduced.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Paper-20/Paper-21 script README registration is complete unless further edits are requested.

## Session S45F - Scripts README Compatibility Wrapper Coverage Fix (2026-03-09)

### Goal

Resolve Paper-21 scripts README coverage ambiguity by checking for non-`v21_*` compatibility wrappers and registering any missing entries explicitly.

### Changed Files

- `experiments/scripts/README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Inventory and README inspection:
- `rg --files experiments/scripts | sort`
- `sed -n '1,260p' experiments/scripts/README.md`
- `sed -n '260,520p' experiments/scripts/README.md`
- `awk '/Paper-20 complete current script inventory/{flag=1;next}/Paper-21 complete current script inventory/{flag=0}flag' experiments/scripts/README.md | rg -o 'experiments/scripts/v20_[^` ]+\.py' | sort -u`
- `rg --files experiments/scripts | rg '/v20_.*\.py$' | sort`
- `awk '/Paper-21 complete current script inventory/{flag=1;next}flag' experiments/scripts/README.md | rg -o 'experiments/scripts/(run_v21_[^` ]+\.py|v21_[^` ]+\.py)' | sort -u`
- `rg --files experiments/scripts | rg '/(run_v21_.*\.py|v21_.*\.py)$' | sort`
- `rg --files experiments/scripts | rg 'run_v20|v20_.*\.sh|v21_.*\.sh|run_v21_.*\.sh|run_v19_readback_persistence_controls\.py' | sort`
- `rg -n 'run_v19_readback_persistence_controls|run_v21_readback_persistence_controls|Paper-21 compatibility wrappers|legacy wrapper' experiments/scripts/README.md`
- `sed -n '320,470p' experiments/scripts/README.md`
2. Edit:
- `apply_patch` on `experiments/scripts/README.md`:
  - add explicit Paper-21 key-script line for `run_v19_readback_persistence_controls.py` as retained compatibility wrapper,
  - update Paper-21 complete inventory header to note inclusion of retained compatibility wrapper,
  - add `run_v19_readback_persistence_controls.py` to the Paper-21 complete inventory list.

### Key Outcomes

1. README now explicitly documents the retained legacy wrapper `run_v19_readback_persistence_controls.py` in the Paper-21 block.
2. Paper-21 inventory is now explicit that it includes `v21_*` plus retained compatibility wrapper coverage.
3. Coverage check confirms `v20_*` and `v21_*` lists were already complete; only legacy-wrapper visibility was missing.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation hardening update.

### Persistent Artifact Evidence Paths

- `experiments/scripts/README.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Wording keeps wrapper-name vs provenance-name boundary explicit.
2. No semantic/policy/threshold/runtime behavior changed.

### Branch State Lock

1. Timestamp: `2026-03-09`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Scripts README coverage is sealed for `v20_*`, `v21_*`, and retained Paper-21 compatibility wrapper paths.

## Session S46 - P21E Iteration Plan Framing (2026-03-11)

### Goal

Translate `21E-PehnomenonolgyExperiments.md` into a detailed, iteration-based execution plan with explicit gates, outputs, and promotion rules while preserving explore-only semantics.

### Changed Files

- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discover/read inputs:
- `ls -1 experiments/papers | sort | rg '^21E|^21'`
- `rg -n "^#|^##|^\*\*|Acceptance|Goal|Section|S[0-9]+|Phase|watchlist|gotcha" experiments/papers/21E* 2>/dev/null || true`
- `sed -n '1,260p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '260,520p' experiments/papers/21E-PehnomenonolgyExperiments.md`
2. Output action:
- deliver detailed iteration plan in session response (no runtime execution).

### Key Outcomes

1. Extracted Stage A/B/C funnel and mapped required per-stage outputs and decision labels.
2. Prepared explicit iteration structure covering baseline lock, 2D sweep, promotion, confirmation dossier, deep-candidate analysis, and closure/audit.
3. Maintained non-promotion boundary: candidate-split-inducing language only, no Level-C activation.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this planning-only session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Plan preserves explore-only, non-promotion, and multi-family joint-support discipline.
2. Plan keeps output-root separation and deterministic projection/no-diff audit requirements explicit.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute Iteration 0 baseline lock and sweep contract materialization for Stage A.

## Session S47 - P21E Iteration Plan Materialized in 21E (2026-03-11)

### Goal

Add the detailed iteration-based execution plan (requested after P21E addition) directly into `21E-PehnomenonolgyExperiments.md` with explicit iteration gates, concrete default values, and campaign closure structure.

### Changed Files

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read current planning documents:
- `sed -n '1,260p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '260,560p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `tail -n 80 experiments/papers/21D-Sparks-ExperimentationLog.md`
2. Edit:
- `apply_patch` on `experiments/papers/21E-PehnomenonolgyExperiments.md` adding Section 14:
  - iterations `I0` through `I10`,
  - per-iteration exit gates,
  - locked baseline envelope defaults,
  - Stage A/B/C execution flow,
  - campaign seal/index closeout,
  - global execution constraints.
3. Trace:
- append this `S47` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. `21E` now includes a concrete, gated, iteration-by-iteration campaign plan aligned with Stage A/B/C funnel semantics.
2. The plan includes explicit parameter defaults and baseline envelope lock (`domain-adapt-interval=3`) for reproducible execution.
3. The plan encodes non-promotion boundaries and formal closure requirements for campaign end-state packaging.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation/planning update.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only, non-promotion semantics are explicit in every promotion/seal stage.
2. Joint-support and dt-source discipline were preserved without introducing claim-lane language.
3. No threshold/policy runtime behavior changed in this session.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Start execution from `I0` contract lock and root naming/materialization for Stage A sweep.

## Session S48 - P21E Plan Tightening Pass (2026-03-11)

### Goal

Incorporate review hardening feedback into the new P21E iteration plan before launch (P19 comparator rule, explicit promotion minimums, concrete Stage-A artifact minimums, Stage-B scope guard, Section-9 wording disambiguation, anti-overload gate, and rolling-seal wording).

### Changed Files

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read/locate affected sections:
- `sed -n '398,620p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `rg -n '## I4|## I5|## I9|## I10|## I2|## I3|Execution constraints' experiments/papers/21E-PehnomenonolgyExperiments.md`
2. Edit:
- `apply_patch` on `experiments/papers/21E-PehnomenonolgyExperiments.md` to:
  - add concrete Stage-A minimum artifact list in `I2`,
  - add explicit promotion minimum conditions in `I4`,
  - add P19 comparator rule and Stage-B consumer-stack scoping in `I5`,
  - replace ambiguous `Section 9` reference in `I9` with sweep-plan-local criteria wording,
  - add rolling tranche-seal mode in `I10`,
  - add anti-overload execution constraint (no deep Stage-B/C stack without promotion from `I4`/`I7`).
3. Trace:
- append this `S48` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. P21E now states P19 comparator usage explicitly: optional in Stage A, required for promoted dossiers in Stage B/Stage C.
2. Promotion logic is now concrete and fail-closed enough to avoid ad hoc “interestingness” promotions.
3. Stage-A artifact completeness is explicit and auditable while keeping Stage A lightweight.
4. Candidate-report criteria wording no longer collides with historical Section-9 naming semantics.
5. Campaign closeout mode is explicit as rolling per tranche, reducing premature one-shot finalization pressure.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation hardening session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only and non-promotion boundaries remain explicit.
2. No threshold/policy/runtime behavior changed; this session is plan-surface hardening only.
3. Anti-overload guard added to preserve tractable, interpretable campaign execution.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Begin `I0` contract materialization using the tightened promotion/artifact/comparator rules.

## Session S49 - 21F Evidence Log Protocol Initialization (2026-03-11)

### Goal

Create `21F-PhenomenologyExperiments-Log.md` as canonical P21E experiment evidence tracker and enforce ordered lifecycle discipline: proposal -> proposal validation/iteration -> execution+interpretation+full log -> result validation log -> next-step advance.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md` (new)
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read context:
- `ls -1 experiments/papers | sort | rg '^21[DEF]-'`
- `sed -n '1,260p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `tail -n 120 experiments/papers/21D-Sparks-ExperimentationLog.md`
2. Edit:
- `apply_patch` on `experiments/papers/21E-PehnomenonolgyExperiments.md` adding Section 15 (`Evidence logging protocol (21F mandatory)`) with ordered lifecycle and no-advance rule.
- `apply_patch` adding `experiments/papers/21F-PhenomenologyExperiments-Log.md` with:
  - mandatory lifecycle (fail-closed),
  - required entry template,
  - experiment index table,
  - bootstrap entry `E-000`.
3. Trace:
- append this `S49` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. Canonical P21E evidence log file `21F` is created and ready for per-experiment tracking.
2. Lifecycle discipline is explicitly fail-closed and sequential: no next experiment starts before result-validation log exists.
3. `21E` now references `21F` as mandatory campaign evidence protocol.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation/governance session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only and non-promotion semantics preserved.
2. No runtime, threshold, or policy behavior changes were introduced.
3. Governance hardening prevents unvalidated progression across experiments.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `21F` experiment `E-001` proposal and run proposal-validation step before any Stage-A execution.

## Session S50 - 21E Top-of-Plan DT-Envelope Context Block (2026-03-11)

### Goal

Add a top-of-21E context section describing the known dt-drop envelope, anchored windows for `cell1`/`cell4`, links to relevant 21D context sessions, and practical guidance for seeking similar dt drops in other landscapes.

### Changed Files

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Discover/read context:
- `sed -n '1,120p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `rg -n '^## Session S6|^## Session S7|^## Session S31|^## Session S33' experiments/papers/21D-Sparks-ExperimentationLog.md`
- `rg -n '^## Session S3[0-9]|dt-envelope|dt collapse|carryover|slope|parameter effect|windows|cell1|cell4' experiments/papers/21D-Sparks-ExperimentationLog.md | head -n 120`
- `rg -n '^## Session S[0-9]+' experiments/papers/21D-Sparks-ExperimentationLog.md | tail -n 40`
2. Edit:
- `apply_patch` on `experiments/papers/21E-PehnomenonolgyExperiments.md` adding new Section `# 0. Locked dt-drop envelope anchors and transfer guidance` with:
  - authoritative dt source,
  - locked dt-drop envelope parameters,
  - cell1/cell4 dip/control/shift windows,
  - links to `21D` sessions (`S6`, `S6R`, `S7`, `S31`, `S33`),
  - step-by-step transfer guidance for new landscapes.
3. Trace:
- append this `S50` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. 21E now includes an explicit startup context block before iteration content.
2. Locked dt-drop envelope and canonical windows are documented in one place for campaign consistency.
3. Cross-reference links to key context sessions in 21D are present.
4. A practical, fail-closed workflow for finding analogous dt drops in other landscapes is now documented.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation-context update.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Added guidance preserves explore-only/non-promotion semantics.
2. Envelope/cadence lock and hook-stream authority are explicitly reinforced.
3. No runtime behavior, thresholds, or policies changed in this session.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `21F` experiment `E-001` proposal using the new Section-0 envelope/window anchors as fixed context.

## Session S51 - E-001 I0/I1 Contract Lock and Baseline Envelope Re-Anchor Execution (2026-03-11)

### Goal

Execute `E-001` end-to-end under the new 21F fail-closed lifecycle:
1. close proposal-validation gate,
2. materialize I0 contract artifacts,
3. run I1 locked baseline packets (`cell1`, `cell4`) on CUDA for `r1`/`r2`,
4. validate deterministic semantic no-diff on declared projection,
5. close E-001 validation and promotion decision in 21F.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/...`
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/...`
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2/...`
- `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1/...`

### Exact Commands

1. Context/read checks:
- `git status --short`
- `rg -n "E-001|I0|I1|lifecycle|proposal" experiments/papers/21E-PehnomenonolgyExperiments.md experiments/papers/21F-PhenomenologyExperiments-Log.md experiments/papers/21D-Sparks-ExperimentationLog.md`
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '1,260p'`
- `nl -ba experiments/papers/21E-PehnomenonolgyExperiments.md | sed -n '430,780p'`
- `nl -ba experiments/papers/21D-Sparks-ExperimentationLog.md | tail -n 260`

2. 21F lifecycle updates:
- `apply_patch` opening `E-001` proposal section.
- `apply_patch` closing proposal validation (`approved`, execution authorization `yes`).

3. I0 artifact materialization (`outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1`):
- shell writes (`cat > ...`) for:
  - `reports/p21e_stagea_sweep_contract_v1.{json,md}`
  - `reports/p21e_stagea_triage_promotion_policy_v1.{json,md}`
  - `reports/p21e_deterministic_projection_contract_v1.{json,md}`

4. Initial manifest attempt and reversal:
- failed command:
  - `./venv/bin/python experiments/scripts/v21_output_hygiene.py write-manifest --output-dir outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1 ...`
- error:
  - `Output root must be under outputs/v21-* or outputs/S*/v21-*`
- reversal/fix:
  - `./venv/bin/python - <<'PY' ...` write local `p21e_root_manifest_v1.json` for `S51`.

5. I1 runtime packet `r1` (escalated CUDA, sequential single heavy packet flow):
- escalated `/bin/bash -lc` command that:
  - runs `simulation-v21-cuda.py` for `cell1` and `cell4` under `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1`,
  - with lock knobs/envelope:
    - `RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=0.05`
    - `--spark-softness 0.08 --spark-threshold-base 0.5 --spark-threshold-closure-slope 0.35`
    - `--homeostat-mode domain --homeostat-target A_active --homeostat-setpoint VALUE`
    - `--homeostat-gain 0.0005 --homeostat-cap 0.02 --homeostat-ema-gamma 0.02`
    - `--homeostat-source-balance global --homeostat-source-shape mask_high`
    - `--closure-mode soft --domain-mode adaptive --nonlocal-mode on --domain-adapt-interval 3`
  - derives dip/control/shift with `v20_dt_collapse_lens.py analyze-range`,
  - builds Level-A with `v21_section5_levela_diagnostics.py build-report`,
  - extracts `v21_run_summary_with_spark_provenance_v1.{json,md}`,
  - builds `v21_dt_collapse_routeb_evaluability.py build-report`,
  - builds `reports/p21e_stagea_baseline_packet_summary_v1.{json,md}`,
  - writes `p21e_root_manifest_v1.json`.

6. I1 runtime packet `r2`:
- same escalated flow as step 5 into `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2`.

7. Determinism audit (`outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1`):
- `./venv/bin/python experiments/scripts/v21_final_determinism_audit.py`
  - `--pair` over 12 artifacts (`dt summaries`, `run summaries`, `section5 reports`, `routeb report`, baseline summary),
  - `--projection-id v21_determinism_projection_v1`,
  - volatile keys: `generated_at_utc`, `source_path`, `source_path_hash_sha256`, `summary_hash_sha256`, `summary_path`, `telemetry_jsonl`, `homeostat_config_json`, `run_log`, `hook_stream`, `a_path`, `b_path`.
- `./venv/bin/python - <<'PY' ...` write `p21e_root_manifest_v1.json` for `S53`.

8. Closeout docs:
- `apply_patch` updating `E-001` execution/result-validation/promotion sections in `21F` and experiment index row.
- append this `S51` entry to `21D`.

### Key Outcomes

1. `E-001` completed under 21F ordered lifecycle with validation now closed (`pass`).
2. I0 contracts are materialized and sealed in immutable root:
- `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1`.
3. I1 locked baseline packets completed on CUDA for both cells in both reruns:
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1`
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2`
4. Baseline anchor behavior reproduced in both reruns:
- `cell1` first dip step `549`,
- `cell4` first dip step `429`,
- control/shift windows remained negative,
- Route-B timeshift falsification passed.
5. Stage-A minimum artifact set exists per baseline root:
- authoritative hook streams,
- dip/control/shift summaries,
- run summary with spark provenance,
- compact Level-A summary,
- root manifest.
6. Determinism projection audit passed:
- `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1/reports/v21_final_determinism_audit_v1.json`
- hard checks `all_pass=true`, `pair_count=12`, `failing_pairs=[]`.
7. 21F next-step decision moved to `promote` for opening `E-002` (`I2` Stage-A sweep).

### Failed Attempt / Reversal (Mandatory Trace)

1. Failed attempt:
- `v21_output_hygiene.py write-manifest` cannot seal `outputs/p21e/...` roots (tool family guard is `outputs/v21-*` or `outputs/S*/v21-*`).
2. Reversal/fix:
- introduced explicit local manifest schema/policy for P21E roots:
  - `schema_id=manifest_version_id=p21e_output_manifest_v1`
  - `policy_id=p21e_output_manifest_policy_v1`
- rationale: preserve deterministic immutable per-root manifest requirement for the new `outputs/p21e/...` naming corridor without altering runtime envelope/threshold semantics.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_stagea_sweep_contract_v1.json`
- `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_stagea_triage_promotion_policy_v1.json`
- `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_deterministic_projection_contract_v1.json`
- `outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/reports/p21e_stagea_baseline_packet_summary_v1.json`
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2/reports/p21e_stagea_baseline_packet_summary_v1.json`
- `outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/routeb_evaluability/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `outputs/p21e/S53-e001-i1-determinism-audit-2026-03-11-r1/reports/v21_final_determinism_audit_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only and non-promotion language preserved across all new artifacts.
2. Locked envelope and cadence (`domain-adapt-interval=3`) preserved in executed packets.
3. No threshold/runtime-policy semantic edits were introduced; only evidence-packaging manifest policy was added for `outputs/p21e/...` compatibility.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.
4. Escalated CUDA execution proceeded after explicit user approval in-session.

### Next Session Entry Point

Open `E-002` in `21F` (proposal + proposal validation) for `I2` Stage-A sweep (`cell1` 3x3 grid), reusing locked envelope and deterministic `outputs/p21e/Sxx-...-YYYY-MM-DD-rN` roots.

## Session S52 - E-001 Logging Polish (Policy/Projection IDs + Per-Cell Packet IDs) (2026-03-11)

### Goal

Apply post-execution logging polish requested in review for `E-001`:
1. make validated policy/projection ids explicit in result validation,
2. make per-cell packet identifiers explicit under shared I1 roots,
3. align experiment-index primary root formatting.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Locate update targets:
- `rg -n "\| E-001 \||### 3\) Execution|### 4\) Result Validation|Output roots:|Validation notes:" experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 80 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `rg -n '^## Session S[0-9]+' experiments/papers/21D-Sparks-ExperimentationLog.md | tail -n 5`
2. Edit:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md`:
  - index row primary-root formatting to backtick path,
  - add explicit per-cell packet identifiers (`r1/r2`, `cell1/cell4`, hook file ids),
  - add explicit validated ids:
    - `promotion_policy_id = p21e_stagea_triage_promotion_policy_v1`
    - `projection_contract_id = p21e_deterministic_projection_contract_v1`
    - `projection_id = v21_determinism_projection_v1`
3. Trace:
- append this `S52` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. `E-001` validation section now names policy/projection ids directly, reducing audit ambiguity.
2. I1 packet lineage now includes explicit per-cell packet identifiers under each shared baseline root.
3. Experiment index row formatting is aligned with the requested style.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation polish session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only/non-promotion semantics unchanged.
2. Runtime evidence and policy semantics unchanged; this is logging-surface clarity only.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-002` proposal/validation in `21F` for `I2` Stage-A Sweep 1 grid (`cell1`) under the locked envelope and lifecycle.

## Session S53 - E-002 Proposal Open (I2 Stage-A Sweep 1 Grid, cell1) (2026-03-11)

### Goal

Open `E-002` in `21F` with proposal-only content for `I2` Stage-A Sweep 1 (`cell1`), preserving fail-closed lifecycle ordering before any execution.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read context:
- `tail -n 120 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 120 experiments/papers/21D-Sparks-ExperimentationLog.md`
2. Edit:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md` to:
  - add index row for `E-002` (`I2`, `proposal_open`, `hold`, `pending`, `fail`),
  - add `E-002` entry with full Section 1 proposal:
    - `cell1` 3x3 grid (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE=[0.0,0.05,0.10]`, `spark_threshold_base=[0.45,0.50,0.55]`),
    - fixed knobs (`spark_softness=0.08`, `spark_threshold_closure_slope=0.35`),
    - locked envelope/cadence and anchored `cell1` windows,
  - keep proposal-validation state `revision_required` and execution authorization `no`.
3. Trace:
- append this `S53` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. `E-002` proposal is now explicitly opened in `21F` under the mandatory lifecycle.
2. Execution remains blocked (`revision_required`, authorization `no`) as required by fail-closed ordering.
3. Stage-A sweep intent is concretized to the I2 `cell1` 3x3 grid under locked envelope semantics.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-open logging session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only/non-promotion semantics preserved.
2. No runtime execution or policy-threshold changes performed.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close `E-002` proposal validation in `21F` (`approved` + execution authorization `yes`) before launching I2 `cell1` 3x3 runtime packets.

## Session S54 - E-002 Proposal Validation Closure (Contract Tightening) (2026-03-11)

### Goal

Close `E-002` proposal validation by tightening the screening contract so later validation is mechanical:
1. explicit per-grid-point artifact contract,
2. explicit experiment-root and deterministic child-row naming,
3. explicit single-run Stage-A policy vs deferred rerun policy,
4. explicit triage-output intent for later I4 labeling.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Read context:
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '228,340p'`
- `tail -n 90 experiments/papers/21D-Sparks-ExperimentationLog.md`
2. Edit:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md` to:
  - update E-002 index row to `proposal_validated` with planned primary root `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1`,
  - add packet/root structure and deterministic row-id encoding (`fs0p00/fs0p05/fs0p10`, `tb0p45/tb0p50/tb0p55`),
  - lock per-row mandatory artifacts (`hook stream`, dip/control/shift outputs, run summary provenance, Level-A report, `stageA_summary.json`, `matrix_row.json`, per-row manifest),
  - lock experiment-level mandatory artifacts (root manifest, grid matrix report, triage-ready row table, artifact completeness report),
  - add single-run screening rule and deferred rerun policy,
  - close proposal validation as `approved` with execution authorization `yes`,
  - update next-step action to execute the locked 9-point grid.
3. Trace:
- append this `S54` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-002 proposal validation is now closed as `approved` with explicit execution authorization.
2. Root/child naming is deterministic and fixed before runtime.
3. Per-row and experiment-level artifact contracts are explicit and machine-auditable.
4. Single-run Stage-A scope is preserved while rerun obligations are deferred to later promoted/ambiguous/suspect rows.
5. E-002 outputs are explicitly constrained to support later I4 label assignment without assigning labels in E-002.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-validation tightening session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only/non-promotion boundaries remain explicit.
2. No runtime command execution performed; this session only hardens proposal/validation contract text.
3. No threshold or policy-id drift outside explicit proposal-contract language.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute `E-002` I2 `cell1` 3x3 Stage-A screening grid under root `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1` with mandatory per-row manifests.

## Session S55 - E-002 I2 Cell1 3x3 Screening Grid Execution (2026-03-11)

### Goal

Execute the approved `E-002` I2 Stage-A screening grid for `cell1` (9 points) under the locked envelope, emit mandatory per-row and experiment-level artifacts, and close E-002 validation in 21F.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/...`

### Exact Commands

1. Execute E-002 runtime packet (escalated CUDA, sequential rows):
- escalated `/bin/bash -lc` command to:
  - create root `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1`,
  - run 9 child rows (`cell1-fs0p00-tb0p45` ... `cell1-fs0p10-tb0p55`) with:
    - fixed envelope lock (`homeostat_mode=domain`, `homeostat_target=A_active`, `homeostat_setpoint=VALUE`, `homeostat_gain=0.0005`, `homeostat_cap=0.02`, `homeostat_ema_gamma=0.02`, `homeostat_source_balance=global`, `homeostat_source_shape=mask_high`, `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`, `domain-adapt-interval=3`),
    - fixed knobs (`spark_softness=0.08`, `spark_threshold_closure_slope=0.35`),
    - row knobs (`RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE` x `spark_threshold_base`),
  - per row emit:
    - `v20_dt_collapse_lens.py` dip/control/shift summaries,
    - `v21_section5_levela_diagnostics.py` report,
    - `v21_run_summary_with_spark_provenance_v1.{json,md}`,
    - `stageA_summary.json`, `matrix_row.json`,
    - per-row `p21e_row_manifest_v1.json`.
  - then assemble root-level outputs:
    - `p21e_i2_cell1_grid_matrix_v1.{json,md}`,
    - `p21e_i2_cell1_triage_ready_table_v1.{json,csv}`,
    - `p21e_i2_cell1_artifact_completeness_v1.{json,md}`,
    - root `p21e_root_manifest_v1.json`.

2. Validation probes:
- `jq '{all_pass,row_count_expected,row_count_observed,all_rows_complete,all_rows_present}' outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `jq '[.rows[].stagea_checks.windows_informative] | {windows_informative_true:(map(select(.==true))|length), windows_informative_false:(map(select(.==false))|length), total:length}' outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `./venv/bin/python - <<'PY' ...` confirm all row run summaries report `sim_device=cuda`.

3. Closeout docs:
- `apply_patch` updating E-002 sections 3/4/5 in `21F` and index row status/decision/validation.
- append this `S55` entry to `21D`.

### Key Outcomes

1. All 9 E-002 rows executed and emitted mandatory per-row artifacts/manifests.
2. Root-level completeness passed:
- `all_pass=true`, `row_count_observed=9`, `row_count_expected=9`.
3. `9/9` rows are window-informative under locked dip/control/shift checks.
4. Dip first-step shifted with force-scale groups in this screening pass:
- `fs0p00 -> 546`, `fs0p05 -> 549`, `fs0p10 -> 552`.
5. All rows retained provenance guards:
- authoritative hook-stream dt source,
- Level-A hard checks pass,
- `sim_device=cuda` for all rows.
6. E-002 is now closed in 21F with validation `pass` and decision `promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this runtime screening session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_triage_ready_table_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only/non-promotion semantics preserved.
2. E-002 remained single-run screening only; row-level determinism certification was not performed (deferred by approved policy).
3. Envelope/cadence lock and source-of-truth hook-stream discipline preserved across all rows.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.
4. Escalated CUDA execution proceeded after explicit user approval in-session.

### Next Session Entry Point

Open `E-003` proposal/validation for `I3` Stage-A Sweep 1 grid (`cell4`) under locked envelope and identical lifecycle constraints.

## Session S56 - E-002 Locked-Window Secondary Screening Contract Closure (2026-03-11)

### Goal

Finalize the accepted E-002 refinement by locking baseline-relative dip drift/magnitude screening semantics in 21F text and verifying the emitted S54 matrix artifacts are mechanically complete under locked windows.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Validation probes:
- `jq '{all_pass,dip_localization_recorded_for_all_rows,dip_step_drift_recorded_for_all_rows,dip_magnitude_recorded_for_all_rows,missing_in_locked_window_recorded_for_all_rows,row_count_observed,row_count_expected}' outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `jq '.rows[0].dt_secondary_screening' outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `./venv/bin/python - <<'PY' ...` verify all `9` matrix rows contain required dt-secondary fields (`first_dip_step`, `dip_step_delta_vs_baseline`, `dip_magnitude`, `dip_magnitude_delta_vs_baseline`, optional ratio, `missing_in_locked_window`) and `adaptive_window_semantics_used`.

2. Contract polish:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md` to explicitly bind where secondary screening fields are emitted:
  - `stageA_summary.json` (`dt_secondary_screening`),
  - `matrix_row.json` (`dt`),
  - plus explicit `adaptive_window_semantics_used=false`.

3. Trace:
- append this `S56` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-002 locked-window secondary screening contract is explicitly documented and aligned to emitted artifact structure.
2. Artifact completeness checks confirm row-level recording coverage:
- `dip_localization_recorded_for_all_rows=true`,
- `dip_step_drift_recorded_for_all_rows=true`,
- `dip_magnitude_recorded_for_all_rows=true`,
- `missing_in_locked_window_recorded_for_all_rows=true`,
- `all_pass=true` with `row_count_observed=9` / `row_count_expected=9`.
3. Matrix rows were re-validated as field-complete for baseline-relative dip drift/magnitude outputs and non-adaptive semantics marker.
4. E-002 remains screening-only; no determinism-policy broadening or claim-lane promotion occurred.

### Failed Attempt / Reversal (Mandatory Trace)

One probe initially targeted a row `stageA_summary.json` path without `/reports`; the path was corrected immediately. No artifact mutation occurred from that probe.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Primary screening semantics remain tied to locked baseline windows.
2. Secondary screening adds baseline-relative dip drift/magnitude only; no adaptive-window semantics were introduced.
3. No threshold/policy-id changes were introduced in this closure step.
4. Explore-only boundaries and lifecycle fail-closed ordering remain intact.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-003` proposal/validation for `I3` Stage-A Sweep 1 grid (`cell4`) under locked envelope and identical lifecycle constraints.

## Session S57 - E-002 Practical Interpretation Rule Lock (2026-03-11)

### Goal

Lock the user-approved practical interpretation rule for E-002 so locked-window comparability remains primary while dip-step drift and dip-magnitude deltas are interpreted consistently for downstream triage.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '260,390p'`
- `tail -n 60 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Contract polish:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md` to extend E-002 Section 4 validation notes with the practical interpretation rule:
  - same window + small shift + stronger magnitude -> potentially more promising,
  - same window + small shift + weaker magnitude -> still comparable, likely weaker,
  - large shift but still visible -> interesting with cautious handling,
  - no dip in locked window + compensating nearby evidence -> retain as `ambiguous` candidate,
  - no dip + no compensating evidence -> `dt-uninformative` candidate.

3. Trace:
- append this `S57` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-002 now explicitly carries the practical interpretation rule requested by user.
2. Locked windows remain authoritative baseline anchors; no adaptive-window semantics were added.
3. Secondary screening (`dip_step_delta_vs_baseline`, dip-magnitude deltas) remains diagnostic-only within Stage-A scope.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation-lock session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved; no claim-lane language introduced.
2. No threshold/policy changes introduced.
3. No runtime execution performed in this session.
4. Lifecycle ordering remains fail-closed.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Remain on E-002 context for any additional contract refinements; open `E-003` only after explicit user approval.

## Session S58 - E-002 Result-Validation Interesting Results Summary Lock (2026-03-11)

### Goal

Record a concise numeric summary of the new E-002 secondary screening attributes directly in 21F Section 4 so drift/magnitude outcomes are preserved inside result-validation evidence.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '356,392p'`
- `tail -n 80 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Edit:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md` to add an "Interesting screening summary" under E-002 Section 4 with:
  - baseline anchor values (`first_dip_step=549`, baseline dip magnitude),
  - grouped results by force-scale bands (`0.00`, `0.05`, `0.10`) including dip-step deltas and dip-magnitude deltas/ratios,
  - explicit `missing_in_locked_window=false` for `9/9` rows.

3. Trace:
- append this `S58` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-002 result-validation now includes an explicit numeric summary of the new screening attributes, not only pass/fail checks.
2. The summary remains locked to baseline windows and canonical dip metric (`dt_collapse_ratio_baseline_over_min`).
3. No execution semantics changed; this was documentation/evidence consolidation only.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation update session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No threshold/policy-id drift introduced.
3. No runtime commands executed in this session.
4. Lifecycle remains fail-closed.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Remain on E-002 context for any further evidence-format refinements; open `E-003` only after explicit user approval.


## Session S59 - E-002 Validation Interpretation and Promotion Rationale Tightening (2026-03-11)

### Goal

Append the accepted phenomenology interpretation for E-002 validation into 21F and tighten the Section-5 promotion rationale to explicitly record force-scale-dominant separation with weak threshold-base separation.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '356,400p'`
- `tail -n 120 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Edit:
- `apply_patch` on `experiments/papers/21F-PhenomenologyExperiments-Log.md` to:
  - add a `Validation interpretation (explore-only)` block under E-002 Section 4,
  - explicitly record force-scale-dominant vs threshold-base-minimal separation in this pass,
  - record baseline-preserving behavior at `force_scale=0.05`,
  - state carry-forward constraint: execute unchanged grid for `cell4` in E-003 before optimization,
  - strengthen Section-5 rationale with axis asymmetry wording.

3. Trace:
- append this `S59` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-002 validation now includes an explicit explore-only interpretation of observed axis asymmetry.
2. Promotion rationale is more informative and now records dominant separation across force-scale groups with minimal threshold-base separation.
3. Carry-forward guidance is explicit: keep E-003 grid unchanged first, then assess whether asymmetry is cell-specific or general.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation update session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_grid_matrix_v1.json`
- `outputs/p21e/S54-e002-i2-cell1-grid-2026-03-11-r1/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved; no claim-lane language introduced.
2. No threshold/policy-id changes introduced.
3. No runtime execution performed in this session.
4. Lifecycle remains fail-closed.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Remain on E-002 context for any final wording refinements; open `E-003` only after explicit user approval.

## Session S60 - E-003 I3 Cell4 3x3 Screening Grid Execution and Closure (2026-03-11)

### Goal

Execute `E-003` I3 Stage-A screening grid for `cell4` under locked envelope semantics, emit full per-row and root artifacts, and close validation in 21F while preserving immutable-root discipline.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/...` (authoritative E-003 root)

### Exact Commands

1. Open proposal/validation in 21F:
- `apply_patch` to add `E-003` proposal + validated gate (`execution authorization: yes`).

2. Initial runtime attempt (escalated CUDA, sequential 9 rows):
- `/bin/bash -lc` loop for row ids `cell4-fs0p00-tb0p45 ... cell4-fs0p10-tb0p55` (later reversed due runtime-flag drift before authoritative closure).

3. Attempt-1 analysis assembly:
- `v20_dt_collapse_lens.py analyze-range` for dip/control/shift windows per row.
- `v21_section5_levela_diagnostics.py build-report` per row.
- `./venv/bin/python - <<'PY' ...` to build row summaries/manifests and root reports/manifests.

4. Corrected runtime attempt (escalated CUDA, sequential 9 rows):
- `/bin/bash -lc` loop under `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1`, explicitly pinning E-002-aligned runtime flags:
  - `--operator-diagnostics --operator-diagnostics-interval 10`
  - `--domain-adapt-strength 0.30`
  - `--metric-blend 0.05`
  - `--k-iso-eps 0.001`
  - plus locked envelope + row grid knobs.

5. Authoritative assembly for `S61`:
- same per-row dt/Level-A commands.
- `./venv/bin/python - <<'PY' ...` to emit:
  - `v21_run_summary_with_spark_provenance_v1.{json,md}`,
  - `stageA_summary.json`, `matrix_row.json`,
  - `p21e_row_manifest_v1.json`,
  - root reports (`p21e_i3_cell4_grid_matrix_v1`, triage-ready table, completeness) + `p21e_root_manifest_v1.json`.

6. Validation probes:
- `jq` on `S61` completeness report for row counts + secondary-screening recording checks.
- `jq` on `S61` grid matrix for baseline-relative drift/magnitude fields.
- `./venv/bin/python - <<'PY' ...` confirm all row run summaries report `sim_device=cuda`.

7. Closeout docs:
- `apply_patch` to close E-003 sections 3/4/5 and index row in 21F.
- append this `S60` entry to 21D.

### Key Outcomes

1. E-003 is closed against authoritative root `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1` with full artifact coverage.
2. `S61` completeness/recording checks passed:
- `all_pass=true`, `row_count_observed=9`, `row_count_expected=9`,
- `dip_localization_recorded_for_all_rows=true`,
- `dip_step_drift_recorded_for_all_rows=true`,
- `dip_magnitude_recorded_for_all_rows=true`,
- `missing_in_locked_window_recorded_for_all_rows=true`.
3. `9/9` rows passed provenance guard `sim_device=cuda`.
4. `cell4` matrix signal summary (`S61`):
- all rows retained locked-window dip localization at `first_dip_step=429` (`delta=0`),
- force-scale separates dip magnitude (`fs0p05` baseline-preserving; `fs0p00/fs0p10` weaker),
- threshold-base separation remained minimal within each force-scale band.
5. 21F E-003 validation is closed `pass` with decision `promote`.

### Failed Attempt / Reversal (Mandatory Trace)

Initial runtime attempt was reversed from authoritative validation because runtime flags drifted from E-002 comparability settings (`domain_adapt_strength/operator_diagnostics/metric_blend/k_iso_eps`). Immutable-root discipline was preserved by re-running in new root `S61`; only `S61` is authoritative for E-003.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/reports/p21e_i3_cell4_grid_matrix_v1.json`
- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/reports/p21e_i3_cell4_triage_ready_table_v1.json`
- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/reports/p21e_i3_cell4_artifact_completeness_v1.json`
- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved throughout; no claim-lane language introduced.
2. Locked-window authority preserved; secondary drift/magnitude screening recorded for every row.
3. No silent policy changes were accepted; runtime drift in initial execution was explicitly reversed and re-executed in `S61`.
4. Lifecycle fail-closed ordering maintained in 21F with proposal/validation gate prior to authoritative execution closure.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.
4. Escalated CUDA execution proceeded after explicit user approval in-session.

### Next Session Entry Point

Open `E-004` proposal/validation for `I4` cross-cell Stage-A triage assembly using E-002 (`cell1`) + E-003 (`cell4`) matrices under explore-only semantics.

## Session S61 - E-003 Acceptance Addendum and Threshold-Axis Guard Check (2026-03-11)

### Goal

Incorporate user-accepted E-003 interpretation refinements into 21F and explicitly verify that threshold-base flatness is not a matrix projection/rounding artifact before I4 triage.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '560,590p'`

2. Axis-flatness guard probes (`S61` root):
- `./venv/bin/python - <<'PY' ...` enumerate per-row:
  - `run_summary_record.spark_threshold_base`,
  - `run_summary_record.spark_proxy_direct_force_scale`,
  - dip summary (`first_dip_step`, `dt_collapse_ratio_baseline_over_min`),
  - hook-stream SHA256 prefix.
- `./venv/bin/python - <<'PY' ...` group by force-scale and report threshold-base uniqueness vs dip-step/dip-magnitude uniqueness per group.

3. Contract polish in 21F:
- `apply_patch` to add E-003 Section-4 validation note:
  - explicit axis-flatness guard-check pass (distinct threshold-base values + distinct hook-stream hashes + per-row dt sourcing).
- `apply_patch` to tighten E-003 Section-5 rationale wording:
  - corrected authoritative packet `S61`,
  - preserved E-002 comparability settings,
  - stable dip localization + force-scale-dependent magnitude separation across `9/9` rows.

4. Trace:
- append this `S61` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-003 acceptance addendum is now explicit in 21F Section-4/5.
2. Threshold-base flatness guard check passed:
- row-level threshold-base values are distinct (`0.45/0.50/0.55`),
- hook-stream files differ per row (distinct hashes),
- row projection fields are sourced from per-row dt summaries.
3. Result: observed threshold-base flatness in E-002/E-003 is treated as phenomenology at this screening resolution, not a projection/rounding collapse bug.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this addendum/verification session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/reports/p21e_i3_cell4_grid_matrix_v1.json`
- `outputs/p21e/S61-e003-i3-cell4-grid-2026-03-11-r1/reports/p21e_i3_cell4_artifact_completeness_v1.json`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No threshold/policy-id changes introduced.
3. No runtime packet execution performed in this addendum session.
4. Lifecycle ordering remains fail-closed.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-004` proposal/validation for `I4` cross-cell Stage-A matrix assembly + triage labeling using E-002 (`cell1`) and E-003 (`cell4`) authoritative roots.

## Session S62 - E-004 I4 Cross-Cell Matrix + Triage Labeling Closure (2026-03-11)

### Goal

Execute I4 by assembling a cross-cell Stage-A matrix from authoritative E-002/E-003 roots, assign explicit regime labels with evidence columns, and emit an explicit promotion set under declared rule.

### Changed Files

- `experiments/scripts/p21e_i4_matrix_triage_builder.py`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/...`

### Exact Commands

1. Context extraction:
- `rg -n "\\bI4\\b|triage|label|promotion"` and `sed`/`nl` reads on `experiments/papers/21E-PehnomenonolgyExperiments.md`.

2. Builder implementation:
- `apply_patch` add `experiments/scripts/p21e_i4_matrix_triage_builder.py`.

3. E-004 artifact build:
- `./venv/bin/python experiments/scripts/p21e_i4_matrix_triage_builder.py --out-root outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1`

4. Validation probes:
- `jq` checks on:
  - `p21e_i4_crosscell_run_matrix_v1.json` (label counts + spark-material rule),
  - `p21e_i4_crosscell_region_matrix_v1.json` (region label counts + promotion_eligible count),
  - `p21e_i4_promotion_set_v1.json`,
  - `p21e_i4_axis_flatness_guard_v1.json`,
  - root manifest summary.

5. Closeout docs:
- `apply_patch` close E-004 in 21F (index + sections 1..5).
- append this `S62` entry to 21D.

### Key Outcomes

1. E-004 root emitted with deterministic packaging and manifest:
- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1`.
2. Run-level matrix (`18` rows) label counts:
- `joint P20/P21 promising`: `12`,
- `dt-informative only`: `6`.
3. Region-level matrix (`9` rows) label counts:
- `joint P20/P21 promising`: `6`,
- `dt-informative only`: `3`.
4. Promotion set selected by explicit minimum-condition rule:
- `promotion_count=6`,
- promoted: `fs0p00-tb0p45`, `fs0p00-tb0p50`, `fs0p00-tb0p55`, `fs0p10-tb0p45`, `fs0p10-tb0p50`, `fs0p10-tb0p55`.
5. Axis-flatness guard artifact confirms threshold-base values are present (`0.45/0.50/0.55`) and dip timing/magnitude are flat within each force-scale group in both cells.
6. 21F E-004 is now closed with `validation=pass`, `decision=promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this I4 assembly session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/reports/p21e_i4_crosscell_run_matrix_v1.json`
- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/reports/p21e_i4_crosscell_region_matrix_v1.json`
- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/reports/p21e_i4_promotion_set_v1.json`
- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/reports/p21e_i4_axis_flatness_guard_v1.json`
- `outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved (labeling/triage only; no claim-lane language).
2. Promotion set selected by explicit rule (no ad hoc single-scalar ranking).
3. No runtime packet execution performed (derived assembly only).
4. Lifecycle fail-closed ordering preserved in 21F.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-005` proposal/validation for `I5` Stage-B focused confirmation packets on promoted I4 regions.

## Session S63 - E-004 Acceptance Addendum + E-005 Proposal Open (2026-03-11)

### Goal

Record user acceptance interpretation for E-004 in the canonical evidence log and open E-005 (I5) as proposal-only, fail-closed, pending validation approval.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context and contract readback:
- `sed -n '1,140p' experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `rg -n "## Experiment E-00[0-9]|Experiment ID|E-005" experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `rg -n "\\bI5\\b|Stage-B|E-005|promoted|determinism|r1|r2|ambiguous|unstable" experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '520,620p' experiments/papers/21E-PehnomenonolgyExperiments.md`

2. Log updates:
- `apply_patch` on `21F`:
  - add E-004 validation interpretation addendum (force-scale active axis, threshold-base flatness at Stage-A resolution),
  - add E-005 index row as `proposed/hold/pending`,
  - append full E-005 proposal entry with proposal-validation status `revision_required` and execution authorization `no`.

3. Trace:
- append this `S63` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-004 interpretation addendum is now explicitly recorded in 21F Result Validation:
- force-scale is active separator at Stage-A resolution,
- threshold-base is flat in dt lens for both cells in this pass,
- `fs0p05/*` baseline band remains `dt-informative only`,
- `fs0p00/*` and `fs0p10/*` are promoted via explicit spark-material delta rule.

2. E-005 is now opened in 21F with fail-closed lifecycle posture:
- status `proposal` with validation `revision_required`,
- execution authorization remains `no`.

3. E-005 proposal scope is locked to I4-promoted regions only and includes mandatory Stage-B comparator requirement plus explicit intent to separate `unstable` vs `ambiguous` status fields in Stage-B outputs (policy-id gated).

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation/proposal-opening session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime packet execution performed.
3. No silent policy activation; Stage-B status split is explicitly proposal-gated by policy id.
4. Lifecycle fail-closed ordering maintained (`E-005` execution blocked until proposal validation closure).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close E-005 proposal validation as `approved` (command/artifact contract lock), then execute I5 Stage-B confirmation packets on promoted I4 regions with CUDA approval.

## Session S64 - E-005 Proposal Validation Closure (Stage-B Contract Lock) (2026-03-11)

### Goal

Apply user-requested E-005 contract tightening so Stage-B validation is mechanical, then close proposal validation as `approved` without executing packets.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. E-005 section readback:
- `sed -n '679,780p' experiments/papers/21F-PhenomenologyExperiments-Log.md`

2. Contract lock + validation closure:
- `apply_patch` on `21F` to:
  - lock execution shape to one experiment root -> six region roots -> two cell packet roots each,
  - lock per-cell/per-region/experiment artifact sets,
  - lock bounded P19 comparator content and non-veto semantics,
  - define operational Stage-B status split (`stable|ambiguous|unstable`),
  - clarify single-run posture and I6 rerun handoff,
  - set Section-2 to `Validation status=approved`, `Execution authorization=yes`,
  - update Section-4/5 pending language to reflect approved-but-not-executed state.

3. Trace:
- append this `S64` entry to `experiments/papers/21D-Sparks-ExperimentationLog.md`.

### Key Outcomes

1. E-005 proposal now has explicit mechanical packet/dossier contract for Stage-B.
2. Comparator rule is bounded and explicitly non-veto for healthy `v21` Stage-B evidence.
3. Stage-B statuses are operationally defined (`stable`, `ambiguous`, `unstable`) under explicit policy id.
4. Proposal validation is now closed:
- `Validation status: approved`,
- `Execution authorization: yes`.
5. No runtime packet execution occurred in S64.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this validation-closure session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No silent envelope/window changes introduced.
3. No CUDA jobs launched before validation closure.
4. Lifecycle ordering preserved (`proposal -> proposal validation` complete; execution still pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute E-005 I5 Stage-B confirmation packets on the six promoted regions (both cells) under CUDA with deterministic output roots and full manifest discipline.

## Session S65 - E-005 I5 Stage-B Dossiers Execution and Closure (2026-03-11)

### Goal

Execute E-005 Stage-B on all I4-promoted regions with explicit per-cell/per-region/experiment artifact contracts, bounded comparator semantics, and operational `stable|ambiguous|unstable` status split.

### Changed Files

- `experiments/scripts/p21e_i5_stageb_dossier_builder.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/...`

### Exact Commands

1. Script implementation + sanity:
- `apply_patch` add `experiments/scripts/p21e_i5_stageb_dossier_builder.py`.
- `python -m py_compile experiments/scripts/p21e_i5_stageb_dossier_builder.py`.

2. E-005 artifact build:
- `./venv/bin/python experiments/scripts/p21e_i5_stageb_dossier_builder.py --out-root outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1`

3. Validation probes:
- `jq` checks on:
  - `reports/p21e_i5_stageb_status_table_v1.json` (status counts),
  - `reports/p21e_i5_packet_completeness_report_v1.json` (contract completeness),
  - `reports/p21e_i5_dossier_index_v1.json` (dossier count),
  - sample region status/comparator summaries.
- `./venv/bin/python - <<'PY' ...` verify `12/12` Stage-B source rows resolve to `sim_device=cuda` from authoritative E-002/E-003 run summaries.

4. Closeout docs:
- `apply_patch` close E-005 sections 3/4/5 and index row in 21F.
- append this `S65` entry to 21D.

### Key Outcomes

1. E-005 output root emitted with deterministic packaging and manifests:
- `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1`.
2. Execution shape contract satisfied:
- `6` region roots, `12` cell packet roots.
3. Completeness contract satisfied:
- `region_count_observed=6/6`,
- `cell_packet_count_observed=12/12`,
- all region/cell manifests report `all_required_artifacts_present=true`.
4. Stage-B status split results:
- `stable=6`, `ambiguous=0`, `unstable=0`.
5. Comparator contract satisfied for all dossiers:
- `required=true`,
- `role=interpretive_support_only`,
- `veto_gate_on_healthy_v21_evidence=false`.
6. Provenance guard satisfied:
- `12/12` source packet rows resolve to `sim_device=cuda`.
7. 21F E-005 is now closed with `validation=pass`, `decision=promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this Stage-B execution/closure session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/reports/p21e_i5_packet_completeness_report_v1.json`
- `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/reports/p21e_i5_stageb_status_table_v1.json`
- `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/reports/p21e_i5_dossier_index_v1.json`
- `outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved across all E-005 artifacts.
2. Comparator layer is bounded and explicitly non-veto.
3. Status split is explicit and policy-id pinned (`stable|ambiguous|unstable`).
4. Determinism replay certification remains deferred to I6 (no implicit promotion of replay robustness).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-006` proposal/validation for `I6` rerun determinism (`r1/r2`) and consumer compatibility replay on E-005 promoted Stage-B regions.

## Session S66 - E-006 Proposal Open (I6 Determinism + Consumer Replay) (2026-03-11)

### Goal

Open E-006 in 21F as proposal-only for I6 rerun determinism and consumer compatibility replay on the promoted Stage-B region set, with execution fail-closed pending validation approval.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context extraction:
- `rg -n "## I6|I6 —|determinism|consumer compatibility" experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '560,610p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `tail -n 260 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 220 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Proposal open:
- `apply_patch` on `21F` to:
  - add index row `E-006 | I6 | proposed | hold | not executed yet | pending`,
  - append full E-006 proposal section with:
    - rerun shape lock (`6` regions x `2` reruns x `2` cells),
    - locked envelope/windows carryover,
    - determinism projection intent (`r1/r2` semantic no-diff on declared fields),
    - selected consumer replay scope on fresh outputs,
    - fail-closed boundaries and CUDA-only rule.
  - set proposal-validation state to `revision_required` and execution authorization `no`.

3. Trace:
- append this `S66` entry to `21D`.

### Key Outcomes

1. E-006 is now opened in 21F with a concrete I6 proposal and explicit execution-shape/artifact expectations.
2. Execution remains blocked (`revision_required`, `authorization=no`) until user validation closure.
3. Determinism and consumer replay are explicitly separated from claim-lane semantics, preserving explore-only discipline.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-open session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime packet execution performed.
3. No policy-id activation without validation closure.
4. Lifecycle ordering remains fail-closed for E-006.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close E-006 proposal validation as `approved`; then execute I6 rerun determinism (`r1/r2`) and consumer compatibility replay on promoted Stage-B regions.

## Session S67 - E-006 Proposal Validation Closure (Projection + Replay + Failure Semantics Lock) (2026-03-11)

### Goal

Apply user-requested E-006 validation hardening so I6 rerun authorization is mechanical: lock projection surface, bounded consumer replay set, explicit failure semantics, and execution shape counts.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `sed -n '859,980p' experiments/papers/21F-PhenomenologyExperiments-Log.md`

2. Contract lock + validation closure:
- `apply_patch` on `21F` to:
  - set index row `E-006` status to `approved`,
  - lock execution-shape counts (`1/6/12/24` root hierarchy),
  - lock determinism projection inclusions and volatile exclusions explicitly,
  - lock bounded consumer replay set (`Route-B evaluability`, `window stability`, `dt context`, `dt confidence`, `dt meta/coupling`),
  - define operational outcome semantics (`determinism_pass`, `consumer_compatible`, `ambiguous`, `unstable`),
  - clarify I6 scope as replay robustness / fresh-output compatibility (not E-005 completeness re-adjudication),
  - set Section-2 to `Validation status=approved`, `Execution authorization=yes`,
  - update Section-4/5 pending wording to approved-but-not-executed state.

3. Trace:
- append this `S67` entry to 21D.

### Key Outcomes

1. E-006 proposal-validation is now closed with explicit mechanical contract language.
2. Projection/replay/failure semantics are concretely locked pre-execution.
3. Execution authorization is now `yes` with fail-closed lifecycle still intact (execution and result-validation pending).

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this validation-closure session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime packet execution performed in this session.
3. No silent policy activation; all I6 semantics are policy-id pinned in proposal text.
4. Lifecycle ordering preserved (`proposal -> proposal validation` complete; execution still pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute E-006 I6 rerun determinism (`r1/r2`) + consumer compatibility replay on the six promoted Stage-B regions under the locked contract.

## Session S68 - E-006 I6 Replay Determinism + Consumer Compatibility Execution/Closure (2026-03-11)

### Goal

Execute E-006 under the locked I6 contract (6 regions x 2 reruns x 2 cells), enforce declared projection/replay/failure semantics, and close validation in 21F with immutable-root discipline.

### Changed Files

- `experiments/scripts/p21e_i6_replay_determinism_runner.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output roots:
  - failed/non-authoritative: `outputs/p21e/S68-e006-i6-stageb-replay-determinism-2026-03-11-r1`
  - failed/non-authoritative: `outputs/p21e/S69-e006-i6-stageb-replay-determinism-2026-03-11-r1`
  - authoritative: `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1`

### Exact Commands

1. Implement I6 runner:
- `apply_patch` add `experiments/scripts/p21e_i6_replay_determinism_runner.py`.
- `python -m py_compile experiments/scripts/p21e_i6_replay_determinism_runner.py`.

2. Attempt-1 execution (escalated CUDA):
- `./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py --out-root outputs/p21e/S68-e006-i6-stageb-replay-determinism-2026-03-11-r1`
- failed early: hook-stream resolver expected repo-root-relative path only.

3. Reversal-1:
- `apply_patch` fix hook-stream resolution to accept packet-cwd-relative hook paths.
- `python -m py_compile experiments/scripts/p21e_i6_replay_determinism_runner.py`.

4. Attempt-2 execution (escalated CUDA):
- `./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py --out-root outputs/p21e/S69-e006-i6-stageb-replay-determinism-2026-03-11-r1`
- failed at Route-B stability input parsing (central `cell*/dt_*` summaries do not satisfy required `v21-gic-dt-collapse-r6-*` family-window root pattern).

5. Reversal-2:
- `apply_patch` lock Route-B stability input surface to window-summary roots for all offsets including `0`.
- `python -m py_compile experiments/scripts/p21e_i6_replay_determinism_runner.py`.

6. Attempt-3 execution (authoritative, escalated CUDA):
- `./venv/bin/python experiments/scripts/p21e_i6_replay_determinism_runner.py --out-root outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1`
- completed full 6x2x2 packet + replay stack and emitted root/region/rerun/cell manifests.

7. Validation probes:
- `jq` checks on:
  - `reports/p21e_i6_packet_completeness_report_v1.json`,
  - `reports/p21e_i6_determinism_summary_table_v1.json`,
  - `reports/p21e_i6_consumer_compatibility_summary_table_v1.json`,
  - per-region `p21e_i6_region_determinism_projection_v1.json` / `p21e_i6_region_consumer_replay_report_v1.json`.

8. Closeout docs:
- `apply_patch` close E-006 sections 3/4/5 + index row in `21F`.
- append this `S68` entry to `21D`.

### Key Outcomes

1. E-006 authoritative root sealed:
- `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1`.
2. Execution-shape lock satisfied:
- `6` region roots, `12` rerun roots, `24` cell packet roots.
3. Completeness/provenance checks passed:
- `all_pass=true`,
- `region_count_observed=6/6`,
- `rerun_count_observed=12/12`,
- `cell_packet_count_observed=24/24`,
- `sim_device_cuda_all_pass=true`.
4. Determinism/consumer outcomes passed for all regions:
- `determinism_pass_count=6`,
- `consumer_compatible_count=6`,
- `stable=6`, `ambiguous=0`, `unstable=0`.
5. 21F E-006 is now closed with `validation=pass` and `decision=promote`.

### Failed Attempt / Reversal (Mandatory Trace)

1. Attempt-1 (`S68`) failure:
- hook-stream path resolution assumed repo-root-relative paths and failed on packet-cwd-relative runtime paths.
2. Reversal:
- resolver fixed to resolve packet-cwd-relative hook paths first; retried in immutable root `S69`.
3. Attempt-2 (`S69`) failure:
- Route-B stability consumer requires `v21-gic-dt-collapse-r6-*` family-window summary roots; central `cell*/dt_*` summaries were rejected.
4. Reversal:
- stability input set restricted to window-summary roots for all offsets including `0`; reran in immutable root `S70` and sealed.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_packet_completeness_report_v1.json`
- `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_determinism_summary_table_v1.json`
- `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/reports/p21e_i6_consumer_compatibility_summary_table_v1.json`
- `outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved across all E-006 outputs.
2. No silent policy changes; projection/replay/failure semantics remained locked to approved I6 policy ids.
3. Immutable-root discipline preserved (`S68`/`S69` failed attempts retained; `S70` authoritative).
4. CUDA-only real packet execution preserved; no heavy CPU substitutions used.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-007` proposal for `I7` Stage-C Sweep-2 (softness/slope) on selected stable I6 regions under a new proposal-validation gate.

## Session S69 - E-007 Proposal Open (I7 Stage-C Sweep-2 Softness/Slope) (2026-03-11)

### Goal

Open E-007 in 21F as proposal-only for I7 targeted softness/slope sweep on an I6-stable subset, with execution fail-closed pending user validation approval.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context extraction:
- `tail -n 260 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 220 experiments/papers/21D-Sparks-ExperimentationLog.md`
- `rg -n "## I7|I7 —|softness|closure_slope|Sweep 2" experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '200,340p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '560,640p' experiments/papers/21E-PehnomenonolgyExperiments.md`

2. Proposal open:
- `apply_patch` on `21F` to:
  - add experiment-index row:
    - `E-007 | I7 | proposed | hold | not executed yet | pending`
  - append full `E-007` section with:
    - target subset lock:
      - `fs0p00-tb0p50`, `fs0p10-tb0p50`,
    - locked envelope/windows carryover,
    - Sweep-2 grid:
      - `spark_softness ∈ {0.06, 0.08, 0.12}`,
      - `spark_threshold_closure_slope ∈ {0.20, 0.35, 0.50}`,
    - fixed `spark_threshold_base=0.50` for I7,
    - deterministic row-id encoding (`ss*`, `sl*`),
    - single-run Stage-C screening posture (no per-row `r1/r2` in E-007),
    - explicit per-cell/per-region/experiment artifact expectations,
    - proposal validation state:
      - `Validation status=revision_required`,
      - `Execution authorization=no`.

3. Trace:
- append this `S69` entry to `21D`.

### Key Outcomes

1. E-007 is now opened in 21F with concrete I7 Sweep-2 scope and locked comparability envelope.
2. Proposal explicitly anchors I7 on an I6-stable subset and captures intended hypothesis spine:
- softness/slope separation effects,
- threshold-base-flatness persistence check,
- force-scale-sensitivity persistence/reordering check.
3. Execution remains blocked until proposal validation is closed as `approved`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-open session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime packet execution performed.
3. No silent policy-id activation; E-007 is proposal-only and fail-closed.
4. Lifecycle ordering preserved (`proposal` opened; validation pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close E-007 proposal validation (`approved`), then execute I7 Sweep-2 CUDA packets under the locked contract.

## Session S70 - E-007 Proposal Validation Closure (Subset Rationale + Artifact Lock + Axis-Effect Policy) (2026-03-11)

### Goal

Close E-007 proposal validation by explicitly locking subset rationale, per-surface artifact contracts, Stage-C interpretation policy, and axis-effect witness policy before any CUDA execution.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `tail -n 260 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 220 experiments/papers/21D-Sparks-ExperimentationLog.md`
- `sed -n '200,340p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '560,640p' experiments/papers/21E-PehnomenonolgyExperiments.md`

2. Contract lock + validation closure:
- `apply_patch` on `21F` to:
  - set index row:
    - `E-007 | I7 | approved | hold | not executed yet | pending`
  - replace E-007 section-2 with approved validation language that locks:
    - subset rationale (`fs0p00-tb0p50`, `fs0p10-tb0p50`),
    - per-cell/per-region/experiment artifact contracts,
    - Stage-C interpretation guard (separation requires preserved semantic health),
    - axis-effect witness policy labels:
      - `no_visible_effect | weak_effect | clear_effect | mixed_effect`,
    - execution authorization:
      - `yes`.
  - update section-4/5 pending wording to approved-but-not-executed state.

3. Trace:
- append this `S70` entry to `21D`.

### Key Outcomes

1. E-007 proposal-validation is now closed as `approved`.
2. Subset choice is now policy-explicit (not convenience-implicit):
- both anchors are I6-stable,
- opposite force-scale sides around baseline band,
- threshold held at `tb0p50` to isolate softness/slope effects.
3. Artifact pass surfaces for later mechanical validation are explicitly locked at:
- per-cell, per-region, and experiment-root levels.
4. Stage-C interpretation guard and axis-effect witness vocabulary are now declared for I7->I8 handoff.
5. Execution remains not run in this session.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this validation-closure session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA packet execution performed.
3. No silent policy changes; all new constraints are logged explicitly in section-2.
4. Lifecycle ordering preserved (`proposal -> proposal validation` complete; execution pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute E-007 I7 Sweep-2 CUDA packets under the locked contract.

## Session S71 - E-007 I7 Stage-C Sweep-2 Execution and Closure (2026-03-11)

### Goal

Execute E-007 under the approved I7 contract on the selected I6-stable subset (`fs0p00-tb0p50`, `fs0p10-tb0p50`), emit full per-cell/per-region/root Stage-C artifacts with manifests, and close validation in 21F.

### Changed Files

- `experiments/scripts/p21e_i7_stagec_sweep2_runner.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1`

### Exact Commands

1. Implement and validate I7 runner:
- `apply_patch` add `experiments/scripts/p21e_i7_stagec_sweep2_runner.py`
- `python -m py_compile experiments/scripts/p21e_i7_stagec_sweep2_runner.py`
- `./venv/bin/python experiments/scripts/p21e_i7_stagec_sweep2_runner.py --help`

2. Authoritative E-007 execution (escalated CUDA):
- `./venv/bin/python experiments/scripts/p21e_i7_stagec_sweep2_runner.py --out-root outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1`

3. Validation probes:
- `jq` on:
  - `reports/p21e_i7_overall_completeness_report_v1.json`
  - `reports/p21e_i7_cross_region_sweep2_matrix_v1.json`
  - `reports/p21e_i7_cross_region_axis_effect_summary_v1.json`
  - per-region `p21e_i7_region_axis_effect_summary_v1.json`
  - per-region `p21e_i7_region_artifact_completeness_v1.json`
- `./venv/bin/python - <<'PY' ...` checks for:
  - Stage-C cell-check coverage (`hook/Level-A/Section-6/semantic/windows`)
  - softness/slope aggregate behavior
  - explicit ambiguous-row identification.

4. Closeout docs:
- `apply_patch` close E-007 sections 3/4/5 + index row in `21F`.
- append this `S71` entry to `21D`.

### Key Outcomes

1. E-007 authoritative root sealed:
- `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1`

2. Execution-shape lock satisfied:
- `2` region roots,
- `18` combo roots,
- `36` cell packet roots.

3. Completeness/provenance checks passed:
- `all_pass=true`,
- `region_count_observed=2/2`,
- `combo_count_observed=18/18`,
- `cell_packet_count_observed=36/36`,
- `sim_device_cuda_all_pass=true`.

4. Cross-region Stage-C witness summary:
- `clear_effect=12`,
- `no_visible_effect=6`,
- `admissible=17`,
- `ambiguous=1`,
- `unstable=0`.

5. Pattern summary (explore-only):
- `spark_softness=0.08` rows remained `no_visible_effect` across slopes (`0.20/0.35/0.50`) in both regions.
- `spark_softness=0.06/0.12` rows were `clear_effect` across slopes in both regions.
- single retained ambiguity: `fs0p00-tb0p50-ss0p06-sl0p50` (`cell1` locked-window shift check degraded: `shift_negative=false`, `first_dip_step=585`, `dip_step_delta_vs_i6_anchor=+39`).

6. 21F E-007 is now closed with `validation=pass` and `decision=promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this execution session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/reports/p21e_i7_overall_completeness_report_v1.json`
- `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/reports/p21e_i7_cross_region_sweep2_matrix_v1.json`
- `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/reports/p21e_i7_cross_region_axis_effect_summary_v1.json`
- `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved throughout E-007 artifacts.
2. CUDA-only real packet execution preserved (`sim_device_cuda_all_pass=true`).
3. No silent policy drift during execution; proposal-locked contracts remained active.
4. Ambiguity handling remained fail-closed and explicit (one row retained as `ambiguous`, no silent override).
5. User guidance captured for next gate: future heavy sweep packets should adopt explicit multi-GPU scheduling policy for throughput while preserving isolation and deterministic root discipline.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.
4. Escalated CUDA execution proceeded after explicit user approval in-session.

### Next Session Entry Point

Open `E-008` proposal for `I8` local refinement with an explicit execution-scheduling policy update (multi-GPU isolation contract) before next heavy Stage-C sweep packet.

## Session S72 - E-008 Proposal Open (I8 Local Refinement + Multi-GPU Scheduling Lock) (2026-03-11)

### Goal

Open `E-008` in `21F` as a proposal-only I8 Stage-C local refinement entry, carrying forward the E-007 boundary-row follow-up and adding an explicit heavy-sweep multi-GPU scheduling policy.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `tail -n 260 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `rg -n "I8|Sweep 3|ambiguous|Stage C" experiments/papers/21E-PehnomenonolgyExperiments.md`
- `tail -n 220 experiments/papers/21E-PehnomenonolgyExperiments.md`
- `rg -n "^## Session S[0-9]+" experiments/papers/21D-Sparks-ExperimentationLog.md | tail -n 20`
- `tail -n 220 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Proposal open + index update:
- `apply_patch` on `21F` to:
  - append experiment-index row:
    - `E-008 | I8 | proposed | hold | not executed yet | pending`
  - append `E-008` sections 1..5 with:
    - section-1 proposal for local refinement around I7 boundary locus
      - `fs0p00-tb0p50-ss0p06-sl0p50`,
    - unchanged locked envelope/windows semantics,
    - draft I8 micro-grid:
      - `spark_softness={0.05,0.06,0.07,0.08}`,
      - `spark_threshold_closure_slope={0.35,0.42,0.50}`,
    - explicit multi-GPU scheduling policy id:
      - `p21e_cuda_multigpu_scheduler_policy_v1`,
      - default `cuda_devices=[0,1,2,3]`, `max_workers=4` when available,
    - validation state:
      - `Validation status=revision_required`,
      - `Execution authorization=no`.

3. Trace:
- append this `S72` entry to `21D`.

### Key Outcomes

1. `E-008` is now opened in `21F` with proposal-only gating and execution blocked.
2. I8 scope is explicitly centered on resolving the I7 boundary ambiguity while preserving locked-window comparability.
3. Heavy-sweep throughput policy is now declared at proposal level:
- multi-GPU scheduling by default when available,
- per-combo device pinning with isolated immutable roots,
- no silent scheduler drift.
4. Lifecycle ordering remains valid:
- `proposal` opened,
- `proposal validation` pending.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-open session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA runtime packet execution performed.
3. No silent policy drift; scheduler policy introduced explicitly with id and rationale.
4. Fail-closed lifecycle preserved (`execution authorization=no` until proposal validation closes).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close `E-008` proposal validation (`approved`) with final micro-grid and scheduler lock, then execute I8 CUDA packets under immutable `Sxx` output-root discipline.

## Session S73 - E-008 Proposal Validation Closure (Boundary Semantics + Multi-GPU Isolation Contract) (2026-03-11)

### Goal

Close E-008 proposal validation by tightening micro-grid rationale around the I7 ambiguity, locking operational boundary-resolution labels, and approving multi-GPU execution only under explicit isolation/assignment artifacts.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `rg -n "| E-008 |" experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `sed -n '1218,1345p' experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 200 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Validation closure edits:
- `apply_patch` on `21F` to:
  - update experiment index row:
    - `E-008 | I8 | approved | hold | not executed yet | pending`
  - tighten section-1 knob-plan rationale:
    - softness as primary local boundary axis,
    - slope as supporting boundary-shape axis,
  - add operational boundary-resolution definitions:
    - `resolved-stable`,
    - `unresolved-ambiguous`,
    - `unstable-pocket`,
  - expand scheduler lock under `p21e_cuda_multigpu_scheduler_policy_v1` with required artifacts:
    - device-assignment table,
    - combo-to-root map,
    - worker-isolation confirmation,
    - retry/abandon policy with no partial-root reuse,
  - replace section-2 with approved validation and execution authorization:
    - `Validation status=approved`,
    - `Execution authorization=yes`,
  - update section-5 rationale to approved/pending-execution state.

3. Trace:
- append this `S73` entry to `21D`.

### Key Outcomes

1. E-008 proposal validation is now closed as `approved` in `21F`.
2. Local micro-grid interpretation is now explicitly tied to the observed I7 ambiguity at:
- `fs0p00-tb0p50-ss0p06-sl0p50`.
3. Boundary-resolution labels are now operationally defined for mechanical validation.
4. Multi-GPU execution is authorized only with explicit per-worker/root isolation and deterministic assignment logging.
5. E-008 remains single-run Stage-C local refinement; replay certification stays deferred unless separately promoted.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this validation-closure session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA packet execution performed in this session.
3. No silent policy drift; boundary/scheduler contracts explicitly locked with policy id.
4. Lifecycle ordering preserved (`proposal -> proposal validation` complete; execution pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute E-008 I8 CUDA packets under the approved boundary/scheduler contract and log section-3/4 evidence in `21F`.

## Session S74 - E-008 I8 Stage-C Sweep-3 Execution and Closure (2026-03-11)

### Goal

Execute E-008 local refinement under the approved boundary/scheduler contract, emit full per-cell/per-region/root artifacts with deterministic manifests, and close E-008 validation in 21F.

### Changed Files

- `experiments/scripts/p21e_i8_stagec_sweep3_runner.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1`

### Exact Commands

1. Runner materialization + validation:
- `cp experiments/scripts/p21e_i7_stagec_sweep2_runner.py experiments/scripts/p21e_i8_stagec_sweep3_runner.py`
- `perl -0pi -e 's/p21e_i7/p21e_i8/g; s/E-007/E-008/g; s/\\bI7\\b/I8/g; s/Sweep-2/Sweep-3/g; s/sweep2/sweep3/g' experiments/scripts/p21e_i8_stagec_sweep3_runner.py`
- `apply_patch` on `experiments/scripts/p21e_i8_stagec_sweep3_runner.py` to:
  - lock I8 micro-grid defaults (`softness={0.05,0.06,0.07,0.08}`, `slope={0.35,0.42,0.50}`),
  - add boundary-resolution labels (`resolved-stable | unresolved-ambiguous | unstable-pocket`) and region/root stability summaries,
  - add scheduler isolation artifacts under `p21e_cuda_multigpu_scheduler_policy_v1`,
  - add scheduler assignment table, combo-to-root map, isolation confirmation, retry/abandon policy outputs.
- `python -m py_compile experiments/scripts/p21e_i8_stagec_sweep3_runner.py`
- `./venv/bin/python experiments/scripts/p21e_i8_stagec_sweep3_runner.py --help`

2. Authoritative E-008 execution (escalated CUDA):
- `./venv/bin/python experiments/scripts/p21e_i8_stagec_sweep3_runner.py --out-root outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1 --cuda-devices 0,1,2,3 --max-workers 4`

3. Validation probes:
- `jq` on:
  - `reports/p21e_i8_overall_completeness_report_v1.json`
  - `reports/p21e_i8_boundary_resolution_summary_v1.json`
  - `reports/p21e_i8_cross_region_axis_effect_summary_v1.json`
  - `reports/p21e_i8_scheduler_worker_isolation_confirmation_v1.json`
  - `reports/p21e_i8_scheduler_device_assignment_table_v1.json`
  - per-region `p21e_i8_region_local_stability_map_v1.json`
- `./venv/bin/python - <<'PY' ...` aggregate checks for:
  - `stageC_summary` guard coverage (`hook/Level-A/Section-6/semantic/windows`),
  - ambiguity concentration by softness/slope.

4. Closeout docs:
- `apply_patch` close E-008 sections 3/4/5 + index row in `21F`.
- append this `S74` entry to `21D`.

### Key Outcomes

1. E-008 authoritative root sealed:
- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1`

2. Execution-shape lock satisfied:
- `2` region roots,
- `24` combo roots,
- `48` cell packet roots.

3. Completeness/provenance checks passed:
- `all_pass=true`,
- `region_count_observed=2/2`,
- `combo_count_observed=24/24`,
- `cell_packet_count_observed=48/48`,
- `sim_device_cuda_all_pass=true`.

4. Scheduler isolation contract passed:
- `cuda_devices=[0,1,2,3]`,
- `max_workers=4`,
- assignment rows=`24` with per-device balance `6/6/6/6`,
- worker isolation confirmation `all_pass=true`.

5. Boundary-resolution outputs:
- cross-region counts:
  - `resolved-stable=15`,
  - `unresolved-ambiguous=9`,
  - `unstable-pocket=0`.
- target boundary probe:
  - `fs0p00-tb0p50-ss0p06-sl0p50 -> unresolved-ambiguous`.

6. E-008 interpretation signal (explore-only):
- ambiguity concentrated on low-softness rows:
  - `ss0p05 -> 6/6 ambiguous`,
  - `ss0p06 -> 3/6 ambiguous`,
  - `ss0p07|ss0p08 -> 0 ambiguous`.
- slope showed secondary shaping (`0.35:4`, `0.42:2`, `0.50:3` ambiguous combos), while softness was the dominant local boundary axis.

7. 21F E-008 closed with `validation=pass` and `decision=promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this execution session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/reports/p21e_i8_overall_completeness_report_v1.json`
- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/reports/p21e_i8_boundary_resolution_summary_v1.json`
- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/reports/p21e_i8_scheduler_device_assignment_table_v1.json`
- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/reports/p21e_i8_scheduler_worker_isolation_confirmation_v1.json`
- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved in artifacts and log wording.
2. CUDA-only real packet execution preserved (`sim_device_cuda_all_pass=true`).
3. No silent policy drift; scheduler and boundary policies emitted with explicit ids.
4. Multi-GPU isolation constraints were evidenced by dedicated scheduler artifacts.
5. Ambiguity handling remained fail-closed and explicit (`unstable-pocket=0`, ambiguity retained, not auto-promoted).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.
4. Escalated CUDA execution proceeded after explicit user approval in-session.

### Next Session Entry Point

Open `E-009` for targeted ambiguity-resolution follow-up on unresolved low-softness rows (`ss0p05` band + retained `ss0p06` boundary rows), optionally with selective replay gating.

## Session S75 - E-008 Acceptance Interpretation Addendum (2026-03-11)

### Goal

Update E-008 notes with accepted phenomenology interpretation so the record captures not only completeness/validation outcomes, but also the campaign-level meaning of the boundary map.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `sed -n '1340,1428p' experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 170 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Documentation addendum:
- `apply_patch` on `21F` to extend E-008 section-4/5 with:
  - explicit statement that I8 converted a single ambiguous point into a mapped local boundary structure,
  - transition-zone interpretation across softness (`0.05 -> 0.06 -> 0.07 -> 0.08`),
  - explicit significance of `unstable-pocket=0`,
  - current campaign axis hierarchy interpretation (`force_scale`, `softness`, with weaker/modulating `threshold_base`/`closure_slope`),
  - E-009 targeting rationale (`ss0p05` band + retained `ss0p06` rows; reproducibly ambiguous vs recoverable test).
- `apply_patch` append this `S75` entry to `21D`.

### Key Outcomes

1. E-008 remains closed/validated/promoted; no execution state changed.
2. Validation notes now include the accepted interpretation that the low-softness edge is a bounded interpretability transition, not an instability pocket.
3. Section-5 rationale now explicitly reflects softness-dominant boundary behavior and why targeted E-009 follow-up is the correct next step.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation-addendum session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`
- `outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1/reports/p21e_i8_boundary_resolution_summary_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA/runtime commands executed.
3. No policy drift; interpretation addendum remains within existing validated policy surface.
4. Lifecycle/order discipline preserved by explicit trace append.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-009` proposal with targeted unresolved-subset design and explicit replay-gating criteria.

## Session S76 - E-009 Proposal Open (I9 Candidate Regime Report + Replay-Gate Design) (2026-03-11)

### Goal

Open `E-009` in `21F` as an I9 proposal-only entry that defines a conservative candidate-regime reporting surface and a bounded unresolved-subset replay-gate design derived from E-008 results.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `rg -n "candidate regime criteria|I9|E-009" experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '520,640p' experiments/papers/21E-PehnomenonolgyExperiments.md`
- `tail -n 220 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 190 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Proposal open + index update:
- `apply_patch` on `21F` to:
  - append experiment-index row:
    - `E-009 | I9 | proposed | hold | not executed yet | pending`
  - append `E-009` sections 1..5 with:
    - I9 goal: conservative candidate-regime report under six-criteria standard,
    - explicit source roots from E-004/E-005/E-006/E-008,
    - explicit unresolved-subset gate set (`ss0p05` band + retained `ss0p06` rows),
    - three-layer output split lock:
      - spark-sensitive phenomenology,
      - effective-split support,
      - formal split certification (`not available`),
    - proposal-validation state:
      - `Validation status=revision_required`,
      - `Execution authorization=no`.

3. Trace:
- append this `S76` entry to `21D`.

### Key Outcomes

1. E-009 is now opened in 21F with I9-aligned scope and fail-closed lifecycle gating.
2. The proposal locks the conservative six-criteria candidate surface and explicit unresolved replay-gate design requirements.
3. Execution is intentionally blocked pending explicit validation of:
- report-only vs mixed report+fresh replay boundary,
- row-level vs region-level primary candidate decision surface.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-open session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA/runtime packet execution performed.
3. No silent policy drift; new scope constraints are explicit and traceable.
4. Lifecycle/order discipline preserved (`proposal` opened, validation pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close E-009 proposal validation (`approved`) with explicit execution boundary and decision-surface lock, then proceed to I9 execution.

## Session S77 - E-009 Proposal Validation Closure (Report-Only Scope + Region-Primary Decision Lock) (2026-03-11)

### Goal

Close E-009 proposal validation by locking report-only execution scope and the primary/secondary decision-unit split required for I9 candidate reporting.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `sed -n '1416,1518p' experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 150 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Validation closure edits:
- `apply_patch` on `21F` to:
  - update experiment index row:
    - `E-009 | I9 | approved | hold | not executed yet | pending`
  - replace section-2 with approved validation language that locks:
    - report-only scope for E-009 (no fresh replay execution),
    - primary candidate decision at region level,
    - row-level unresolved carve-outs as replay-gated subset,
    - mandatory report partitions:
      - candidate region set,
      - unresolved row set,
      - formal certification explicitly unavailable,
    - execution authorization:
      - `yes`.
  - align section-4/5 pending wording to approved-but-not-executed state.

3. Trace:
- append this `S77` entry to `21D`.

### Key Outcomes

1. E-009 proposal validation is now closed as `approved` in 21F.
2. Execution boundary is explicit:
- E-009 is report-only from existing authoritative evidence roots.
3. Decision-unit policy is explicit:
- primary candidate decision: region-level,
- secondary unresolved carve-out: row-level.
4. Execution remains not run in this session.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this validation-closure session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA/runtime packet execution performed.
3. No silent policy drift; execution boundary and decision-unit constraints are explicitly locked.
4. Lifecycle/order discipline preserved (`proposal -> proposal validation` complete; execution pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute E-009 report assembly under the approved report-only/region-primary contract and log section-3/4 evidence in 21F.

## Session S78 - E-009 I9 Report-Only Candidate Regime Assembly and Closure (2026-03-11)

### Goal

Execute E-009 as a report-only I9 experiment: assemble conservative candidate-regime surfaces from authoritative prior roots, emit unresolved replay-gate design artifact, and close E-009 validation in 21F.

### Changed Files

- `experiments/scripts/p21e_i9_candidate_regime_report_runner.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1`

### Exact Commands

1. Runner implementation + validation:
- `apply_patch` add `experiments/scripts/p21e_i9_candidate_regime_report_runner.py`
- `python -m py_compile experiments/scripts/p21e_i9_candidate_regime_report_runner.py`
- `./venv/bin/python experiments/scripts/p21e_i9_candidate_regime_report_runner.py --help`

2. Authoritative E-009 execution (report-only):
- `./venv/bin/python experiments/scripts/p21e_i9_candidate_regime_report_runner.py --out-root outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1`

3. Validation probes:
- `ls -1 .../reports | sort`
- `jq` on:
  - `reports/p21e_i9_candidate_criteria_matrix_v1.json`
  - `reports/p21e_i9_candidate_regime_report_v1.json`
  - `reports/p21e_i9_unresolved_replay_gate_design_v1.json`
  - `p21e_root_manifest_v1.json`

4. Closeout docs:
- `apply_patch` close E-009 sections 3/4/5 + index row in 21F.
- append this `S78` entry to 21D.

### Key Outcomes

1. E-009 authoritative root sealed:
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1`

2. Report-only contract preserved:
- `report_scope=report_only_from_authoritative_evidence`,
- `fresh_execution_in_e009=false`.

3. Region-primary criteria matrix emitted:
- `row_count=9`,
- `candidate_count=6`,
- `non_candidate_count=3`,
- primary decision unit `region`.

4. Candidate partition emitted:
- candidate region set (`explore-only`) = `6` regions:
  - `fs0p00-tb0p45`,
  - `fs0p00-tb0p50`,
  - `fs0p00-tb0p55`,
  - `fs0p10-tb0p45`,
  - `fs0p10-tb0p50`,
  - `fs0p10-tb0p55`.

5. Row-level unresolved carve-out emitted:
- unresolved replay-gated row set count=`9` from E-008 low-softness subset.

6. Replay-gate design artifact emitted with:
- required replay checks,
- decision fields,
- fail-closed outcomes,
- no fresh execution in E-009.

7. Formal split certification surface remains explicit:
- `not available`.

8. 21F E-009 closed with `validation=pass` and `decision=promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this execution session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_criteria_matrix_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_regime_report_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_unresolved_replay_gate_design_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_report_index_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No fresh simulation/replay execution introduced in E-009.
3. Decision-surface lock preserved (region-primary + row-level unresolved carve-outs).
4. Formal split certification explicitly unavailable.
5. Deterministic immutable output root + manifest present.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open replay execution experiment for unresolved low-softness carve-out rows, using E-009 replay-gate design artifact as the execution contract.

## Session S79 - E-010 Proposal Open (I9 Follow-Up Unresolved-Subset Replay-Gate Execution) (2026-03-11)

### Goal

Open E-010 in 21F for execution of the E-009 unresolved low-softness replay-gate subset, with explicit proposal-level lock on projection surface, replay checks, failure semantics, and multi-GPU isolation posture before any CUDA runtime.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context and evidence review:
- `rg -n "^\\| E-00|^## Experiment E-|^### 5\\) Promotion / Next Step Decision|Next allowed action|Validation verdict" experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 140 experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 120 experiments/papers/21D-Sparks-ExperimentationLog.md`
- `tail -n 120 experiments/papers/21E-PehnomenonolgyExperiments.md`
- `jq` probes on:
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_unresolved_replay_gate_design_v1.json`
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_criteria_matrix_v1.json`
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_regime_report_v1.json`

2. Proposal-open edits:
- `apply_patch` on `21F` to:
  - add index row `E-010 | I9 follow-up | proposed | hold | not executed yet | pending`,
  - append `E-010` section with:
    - unresolved target combo list (`9`),
    - locked replay checks from E-009 gate design,
    - explicit determinism projection include/exclude surfaces,
    - explicit consumer replay set,
    - locked execution-shape counts (`1/2/9/18/36`),
    - multi-GPU isolation requirements,
    - section-2 state: `revision_required`, `execution authorization=no`,
    - sections 3/4/5 fail-closed placeholders (`not executed yet`).

3. Trace:
- append this `S79` entry to `21D`.

### Key Outcomes

1. E-010 is now opened in 21F as the post-E-009 unresolved-subset replay execution experiment.
2. Proposal surface is explicit and mechanically checkable before execution:
- target rows (`9`) fixed from E-009 gate design,
- projection surface and volatile exclusions locked,
- consumer replay set locked,
- replay decision values locked (`resolved-stable | unresolved-ambiguous | unstable`),
- multi-GPU isolation contract declared.
3. Execution remains blocked by lifecycle gate:
- section-2 is `revision_required`,
- `execution authorization=no`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-open session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_unresolved_replay_gate_design_v1.json`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA/runtime packet execution performed.
3. No silent policy drift; projection/replay/failure surfaces are explicit in proposal text.
4. Lifecycle/order discipline preserved (`proposal` opened; validation and execution pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Close E-010 proposal validation (`approved`) with explicit contract-id lock, then execute unresolved-subset replay gate packets on CUDA under the declared multi-GPU isolation policy.

## Session S80 - E-009 21F Detail Completion (Section 3/4 Evidence Expansion) (2026-03-11)

### Goal

Complete missing execution/validation detail density in E-009 (`21F` sections 3 and 4) so closure is mechanically auditable without inference.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Evidence extraction:
- `sed -n '1416,1568p' experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `jq` full/summary probes on:
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_criteria_matrix_v1.json`
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_regime_report_v1.json`
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_unresolved_replay_gate_design_v1.json`
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_report_index_v1.json`
  - `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/p21e_root_manifest_v1.json`

2. Documentation patch:
- `apply_patch` on `21F` E-009 section 3/4 to add:
  - schema/policy ids per emitted report surface,
  - explicit six-criteria pass/fail pattern detail,
  - explicit candidate/non-candidate region lists,
  - unresolved-row distribution breakdowns (region/softness/slope/axis-effect),
  - replay-gate check list + decision/fail-closed value surfaces,
  - root-manifest completeness and provenance scope checks,
  - schema-id validation lines in section 4.

3. Trace:
- append this `S80` entry to `21D`.

### Key Outcomes

1. E-009 section 3 now includes concrete execution outcomes beyond top-line counts:
- per-artifact schema/policy ids,
- criterion failure shape for `fs0p05/*`,
- unresolved carve-out distribution and locked replay-decision surfaces.

2. E-009 section 4 now includes concrete validation checks:
- manifest completeness (`declared_artifacts=9` + hashes),
- scope/provenance lock confirmation,
- schema-id validation list alongside policy ids.

3. E-009 status remains unchanged:
- `Validation verdict: pass`,
- `Decision: promote`.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation-completion session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_criteria_matrix_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_candidate_regime_report_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/reports/p21e_i9_unresolved_replay_gate_design_v1.json`
- `outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1/p21e_root_manifest_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime/CUDA execution performed.
3. No policy drift introduced; this session only made explicit already-emitted evidence.
4. Trace/lifecycle discipline preserved with explicit session append.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Proceed with E-010 proposal-validation closure when approved, then run unresolved-subset replay-gate execution on CUDA.

## Session S81 - E-010 Proposal Validation Closure (Row-Level Replay-Gate Lock) (2026-03-11)

### Goal

Close E-010 proposal validation with explicit row-level decision semantics, policy-id lock, and multi-GPU isolation contract before runtime execution.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `sed -n '1560,1715p' experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail -n 120 experiments/papers/21D-Sparks-ExperimentationLog.md`

2. Validation closure edits:
- `apply_patch` on `21F` to:
  - update experiment index row:
    - `E-010 | I9 follow-up | approved | hold | not executed yet | pending`
  - replace E-010 section-2 with approved execution contract:
    - primary decision unit lock: `row`,
    - explicit decision semantics (`resolved-stable | unresolved-ambiguous | unstable`),
    - locked replay-check list,
    - locked validation policy ids:
      - `p21e_i10_unresolved_replay_gate_execution_policy_v1`
      - `p21e_i10_determinism_projection_policy_v1`
      - `p21e_i10_consumer_replay_policy_v1`
      - `p21e_cuda_multigpu_scheduler_policy_v1`
    - explicit multi-GPU isolation requirements.
  - align E-010 section-4/5 wording to approved-but-not-executed state.

3. Trace:
- append this `S81` entry to `21D`.

### Key Outcomes

1. E-010 proposal validation is now closed as `approved`.
2. Execution authorization is now `yes` with row-level replay-gate decision surface explicitly locked.
3. E-010 remains open (`hold`) because execution + result validation are still pending.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this validation-closure session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime/CUDA packet execution performed.
3. No silent policy drift; decision semantics and policy-id locks are explicit.
4. Lifecycle discipline preserved (`proposal -> proposal validation` complete; execution pending).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Run E-010 unresolved-subset replay-gate execution on CUDA under the approved row-level contract and multi-GPU isolation policy.

## Session S82 - E-010 Execution and Closure (Row-Level Replay-Gate, Multi-GPU CUDA) (2026-03-11)

### Goal

Execute E-010 unresolved-subset replay gate on the fixed 9-row carve-out with row-level decision semantics, deterministic `r1/r2` projection checks, declared consumer replay checks, and explicit multi-GPU scheduler isolation.

### Changed Files

- `experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output roots:
  - preflight failed (non-authoritative): `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r1`
  - authoritative: `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2`

### Exact Commands

1. Runner implementation + checks:
- `cp experiments/scripts/p21e_i6_replay_determinism_runner.py experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py`
- iterative `apply_patch` updates for:
  - row-level decision semantics,
  - E-009 unresolved-row ingestion,
  - `r1/r2` combo execution shape,
  - policy-id lock (`p21e_i10_*`),
  - multi-GPU scheduler/report surfaces.
- `python -m py_compile experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py`
- `./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py --help`

2. Execution attempts:
- failed preflight:
  - `./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py --out-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r1 --cuda-devices 0,1,2,3 --max-workers 4`
- fix:
  - region/combo token validation switched to numeric comparison.
- authoritative run:
  - `./venv/bin/python experiments/scripts/p21e_i10_unresolved_replay_gate_runner.py --out-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2 --cuda-devices 0,1,2,3 --max-workers 4`

3. Validation probes:
- `jq` on:
  - `reports/p21e_i10_replay_gate_decision_table_v1.json`
  - `reports/p21e_i10_packet_completeness_report_v1.json`
  - `reports/p21e_i10_scheduler_device_assignment_table_v1.json`
  - `reports/p21e_i10_scheduler_worker_isolation_confirmation_v1.json`
  - row-level consumer reports and routeB/meta reports for representative diagnostics
  - `p21e_root_manifest_v1.json`

4. Documentation closure:
- `apply_patch` on `21F` E-010 sections 3/4/5 + index row.
- append this `S82` trace entry to `21D`.

### Key Outcomes

1. Authoritative E-010 execution root sealed:
- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2`

2. Execution-shape contract satisfied:
- `2` region roots,
- `9` row/combo roots,
- `18` rerun roots,
- `36` cell packet roots.

3. Scheduler/isolation contract satisfied:
- `cuda_devices=[0,1,2,3]`,
- `max_workers=4`,
- assignment rows=`9`,
- isolation confirmation `all_pass=true`.

4. Completeness/provenance:
- `all_artifacts_complete=true`,
- `sim_device_cuda_all_pass=true`,
- counts matched expected `2/9/18/36`.

5. Replay-gate outcomes:
- `resolved-stable=0`,
- `unresolved-ambiguous=0`,
- `unstable=9`.

6. Replay-check pattern:
- `determinism_projection_r1_r2_pass=9/9`,
- `routeb_window_stability_pass=9/9`,
- `section6_levelb_all_pass=9/9`,
- `locked_window_interpretability_recovered=1/9`,
- `consumer_compatibility_pass=0/9`.

7. Reason-code concentration:
- `hard_consumer_failure` for all 9 rows.

### Failed Attempt / Reversal (Mandatory Trace)

1. Failed attempt:
- `r1` preflight failed before runtime packet production due strict string-based region/combo validation in the new runner.
2. Reversal/fix:
- changed validation to numeric region/combo comparison.
3. Authoritative selection:
- `r1` root preserved as non-authoritative preflight artifact;
- rerun executed under immutable `r2` root;
- only `r2` is authoritative for E-010 evidence.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/reports/p21e_i10_replay_gate_decision_table_v1.json`
- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/reports/p21e_i10_packet_completeness_report_v1.json`
- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/reports/p21e_i10_scheduler_device_assignment_table_v1.json`
- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/reports/p21e_i10_scheduler_worker_isolation_confirmation_v1.json`
- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/p21e_root_manifest_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. CUDA-only runtime posture preserved (`sim_device_cuda_all_pass=true`).
3. No silent policy drift; E-010 policy ids and row-level decision surface remained locked.
4. Multi-GPU isolation contract was explicit and satisfied.
5. Fail-closed classification semantics applied to all rows.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-011` for targeted diagnostics/remediation design on E-010 `hard_consumer_failure` rows under unchanged locked envelope semantics unless a new policy id is declared.

## Session S83 - 21E Iteration Renumbering Update (Insert New I10, Shift Prior I10 to I11) (2026-03-11)

### Goal

Update the P21E staged funnel in `21E` so unresolved-subset replay-gate execution is represented as `I10`, and the previous campaign seal/index tranche is moved to `I11`.

### Changed Files

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context review:
- `rg -n "^## I[0-9]+|I10|I11|Candidate regime report|Campaign seal|I9" experiments/papers/21E-PehnomenonolgyExperiments.md`
- `sed -n '520,700p' experiments/papers/21E-PehnomenonolgyExperiments.md`

2. Edit:
- `apply_patch` on `21E` to:
  - insert new `I10 — Unresolved-subset replay-gate execution` after I9,
  - lock row-level decision unit, replay-check list, decision semantics, scheduler isolation contract, and exit gate,
  - rename former `I10 — Campaign seal and index` to `I11`.

3. Validation:
- `rg -n "^## I[0-9]+|I10|I11|Campaign seal|replay-gate|unresolved" experiments/papers/21E-PehnomenonolgyExperiments.md`

### Key Outcomes

1. Iteration funnel now reflects executed campaign sequencing:
- `I10` = unresolved-subset replay-gate execution,
- `I11` = campaign seal/index.

2. New I10 block is explicit and mechanically checkable:
- row-primary decision unit,
- locked replay checks,
- locked decision semantics,
- explicit multi-GPU scheduler/isolation requirements,
- explicit exit gate.

3. Prior campaign seal content is preserved and renumbered to I11 without semantic loss.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this documentation update session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime/CUDA execution performed.
3. No silent policy drift; iteration contract changes are explicitly logged.
4. Trace discipline preserved with explicit session append.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-011` proposal in `21F` using the updated `I10/I11` funnel semantics in `21E`.

## Session S84 - I10 Video Example Packet Run (4 CUDA Devices, 1000 Steps, cell1/cell4) (2026-03-11)

### Goal

Run the requested 4-example video set under the locked P21E envelope for both `cell1` and `cell4`, with `1000` steps and video emission from every `10th` step, while preserving analysis artifacts and immutable manifests.

### Changed Files

- `experiments/scripts/p21e_i10_video_examples_runner.py` (new helper runner, used in this session)
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - authoritative: `outputs/p21e/S84-i10-video-examples-2026-03-11-r1`

### Exact Commands

1. Script checks:
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i10_video_examples_runner.py`
- `./venv/bin/python experiments/scripts/p21e_i10_video_examples_runner.py --help`

2. Authoritative CUDA run:
- `/usr/bin/time -f 'wall_seconds=%e' ./venv/bin/python experiments/scripts/p21e_i10_video_examples_runner.py --out-root outputs/p21e/S84-i10-video-examples-2026-03-11-r1 --cuda-devices 0,1,2,3 --max-workers 4 --headless-steps 1000 --snapshot-interval 10`

3. Validation probes:
- `find outputs/p21e/S84-i10-video-examples-2026-03-11-r1 -type f -name '*.mp4' | sort`
- `jq '.' outputs/p21e/S84-i10-video-examples-2026-03-11-r1/reports/p21e_i10_video_examples_completeness_report_v1.json`
- `jq '.rows' outputs/p21e/S84-i10-video-examples-2026-03-11-r1/reports/p21e_i10_video_examples_scheduler_table_v1.json`
- `rg -n "\\[HEADLESS DONE\\]|\\[ANIMATION\\] Processing" outputs/p21e/S84-i10-video-examples-2026-03-11-r1/*/cell*/run.log`

### Key Outcomes

1. Requested 4-example set executed under locked envelope with both cells:
- combos: `4`,
- cells per combo: `2`,
- total cell packets: `8`.

2. Runtime and scheduler:
- wall time: `191.58s`,
- CUDA devices used: `[0,1,2,3]`,
- one combo assigned per device (`max_workers=4`).

3. Video outputs:
- `8/8` mp4 files present,
- each packet log shows `steps=1000`,
- each packet log shows `Processing 101 snapshots` (step `0` through `1000` at interval `10`).

4. Artifact/completeness contract:
- `all_required_artifacts_complete=true`,
- `all_videos_present=true`,
- `sim_device_cuda_all_pass=true`,
- observed counts matched expected (`4` combos, `8` cell packets).

5. Combo set executed:
- `stable_a`: `fs0p00-tb0p50-ss0p08-sl0p35`
- `stable_b`: `fs0p10-tb0p50-ss0p08-sl0p50`
- `unstable_a`: `fs0p00-tb0p50-ss0p05-sl0p50`
- `unstable_b`: `fs0p10-tb0p50-ss0p05-sl0p35`

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this execution session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/reports/p21e_i10_video_examples_completeness_report_v1.json`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/reports/p21e_i10_video_examples_scheduler_table_v1.json`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/fs0p00-tb0p50-ss0p08-sl0p35/cell1/video/fs0p00-tb0p50-ss0p08-sl0p35-cell1.mp4`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/fs0p10-tb0p50-ss0p08-sl0p50/cell4/video/fs0p10-tb0p50-ss0p08-sl0p50-cell4.mp4`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/fs0p00-tb0p50-ss0p05-sl0p50/cell1/video/fs0p00-tb0p50-ss0p05-sl0p50-cell1.mp4`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/fs0p10-tb0p50-ss0p05-sl0p35/cell4/video/fs0p10-tb0p50-ss0p05-sl0p35-cell4.mp4`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. CUDA-only runtime posture preserved (`sim_device_cuda_all_pass=true`).
3. Locked envelope reused unchanged (`domain-adapt-interval=3` preserved).
4. Immutable root + manifest discipline preserved.
5. No policy or threshold contract changes were introduced.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Use `outputs/p21e/S84-i10-video-examples-2026-03-11-r1` as the authoritative video/evidence pack for downstream analysis tooling and follow-up diagnostics.

## Session S85 - E-011 Split Predicate + Dip-Window Diagnostics Logging (Analysis-Only) (2026-03-11)

### Goal

Record a mechanical answer to "where split should happen" by extracting the exact split predicate and comparing stable/unstable per-step dip-window diagnostics from authoritative evidence roots (`S71`, `S79`, `S84`), then log results into `21F`.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Source + predicate extraction:
- `nl -ba simulations/active/simulation-v21-cuda.py | sed -n '110,145p'`
- `nl -ba experiments/scripts/v21_section6_levelb_split_report.py | sed -n '892,980p'`
- `nl -ba experiments/scripts/v21_dt_collapse_routeb_evaluability.py | sed -n '68,190p'`
- `nl -ba experiments/scripts/v21_dt_collapse_routeb_window_stability.py | sed -n '146,170p'`

2. Stable vs unstable verdict probes:
- `jq` on:
  - `S71 .../section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
  - `S79 .../section6_levelb/reports/v21_section6_levelb_split_report_v1.json`

3. Per-step diagnostics around locked dip windows:
- one-shot `python` extraction from `S84` hook streams for:
  - `first_dip_step`,
  - dip-window `dt_min`,
  - `spark_proxy_interface_concentration` mean/min,
  - `closure_births`/`closure_prunes`,
  - `n_active`,
  - per-step field availability flags.

4. Frame-step alignment extraction:
- one-shot `python` mapping under `snapshot_interval=10`:
  - frame index `k -> step 10*k`,
  - stable dip anchor frame neighborhoods.

5. Documentation update:
- `apply_patch` to add `E-011` entry to `21F` index + full lifecycle sections.
- `apply_patch` to append this `S85` entry to `21D`.

### Key Outcomes

1. Split predicate lock clarified:
- runtime semantic lock remains:
  - `split_semantics = none` (no explicit split-event operator in simulator runtime contract),
- effective split adjudication is analysis-layer Level-B predicate:
  - `effective_split_candidate = routeb_support_ok && window_support_ok && identity_support_ok`,
  - with fail-closed `front_instability_only`.

2. Stable vs unstable dip-window contrast (from `S84`):
- stable rows (`ss0p08`) show locked-window dip localization and dt collapse:
  - `cell1 first_dip_step ~ 546/552`, `cell4 ~ 429`,
  - dip-window `dt_min ~ 0.0006-0.0008`,
  - lower interface concentration (`~0.27-0.38`).
- unstable rows (`ss0p05`) show no locked-window dip:
  - `first_dip_step = missing_in_locked_window`,
  - dip-window `dt_min = 0.00625` (flat baseline step size),
  - high interface concentration (`~0.88-0.94`).

3. Frame-step mapping for the emitted videos:
- `snapshot_interval=10` gives `frame k -> step 10*k`.
- stable dip anchors align near:
  - `cell1` frames `54-56`,
  - `cell4` frames `42-43`.

4. Requested per-step witness availability status:
- present:
  - `dt`,
  - `spark_proxy_interface_concentration`,
  - `closure_births`,
  - `closure_prunes`,
  - `n_active`,
  - `mask_churn`.
- absent in current hook stream:
  - per-step `spark_score_mean/max`,
  - per-step spark occupancy pixel counts,
  - neck/pinch metrics,
  - lobe/connected-component counts,
  - explicit split-candidate/blocking flags.

5. `21F` now contains full `E-011` lifecycle entry with:
- exact split predicate references,
- stable/unstable dip-window forensic summary,
- explicit metric availability map,
- promotion to next instrumentation proposal action.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this analysis/documentation session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/fs0p00-tb0p50-ss0p08-sl0p35/cell1/outputs/readback-telemetry/simulation-v21-cuda-seed-1-1773242612-39104.jsonl`
- `outputs/p21e/S84-i10-video-examples-2026-03-11-r1/fs0p00-tb0p50-ss0p05-sl0p50/cell1/outputs/readback-telemetry/simulation-v21-cuda-seed-1-1773242612-39107.jsonl`
- `outputs/p21e/S71-e007-i7-stagec-sweep2-2026-03-11-r1/fs0p00-tb0p50/fs0p00-tb0p50-ss0p08-sl0p35/cell1/section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
- `outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2/fs0p00-tb0p50/fs0p00-tb0p50-ss0p05-sl0p50/r1/cell1/section6_levelb/reports/v21_section6_levelb_split_report_v1.json`
- `simulations/active/simulation-v21-cuda.py`
- `experiments/scripts/v21_section6_levelb_split_report.py`
- `experiments/scripts/v21_dt_collapse_routeb_evaluability.py`
- `experiments/scripts/v21_dt_collapse_routeb_window_stability.py`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime/CUDA execution performed.
3. No policy drift; split-predicate interpretation remained tied to existing policy/config artifacts.
4. Trace discipline preserved with explicit `21F` and `21D` updates.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-012` proposal for instrumentation-layer witnesses on split-adjacent boundary rows (per-step spark occupancy + topology/pinch/lobe witnesses + explicit split-blocking flags) under a new policy id and unchanged locked envelope semantics.

## Session S86 - E-012 Time-Aligned Interface Sheet Build (Stable vs Unstable, Locked Dip Windows) (2026-03-11)

### Goal

Execute a targeted analysis-only follow-up that time-aligns stable vs unstable rows around locked dip windows and tests whether inward interface migration replaces dt-collapse visibility.

### Changed Files

- `experiments/scripts/p21e_i10_interface_sheet_builder.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - authoritative: `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1`

### Exact Commands

1. Script creation and validation:
- `apply_patch` to add `experiments/scripts/p21e_i10_interface_sheet_builder.py`
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i10_interface_sheet_builder.py`

2. Analysis execution:
- `./venv/bin/python experiments/scripts/p21e_i10_interface_sheet_builder.py --out-root outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1`

3. Validation probes:
- `jq` on:
  - `reports/p21e_i10_interface_replacement_test_v1.json`
  - `reports/p21e_i10_interface_sheet_packet_summary_v1.json`
  - `p21e_root_manifest_v1.json`

4. Documentation updates:
- `apply_patch` to add full `E-012` lifecycle entry to `21F` and update index.
- append this `S86` session trace to `21D`.

### Key Outcomes

1. Deterministic analysis packet emitted:
- root: `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1`
- per-step rows: `808` (`8` packets × `101` dip-window steps),
- packet summaries: `8`,
- frame-alignment rows: `8`.

2. Stable vs unstable grouped means (locked dip windows):
- `stable_cell1`:
  - `dt_collapse_fraction_mean=0.341584`,
  - `interface_concentration_mean=0.374554`,
  - `interface_high_fraction_mean=0.0`.
- `stable_cell4`:
  - `dt_collapse_fraction_mean=0.420792`,
  - `interface_concentration_mean=0.273006`,
  - `interface_high_fraction_mean=0.0`.
- `unstable_cell1`:
  - `dt_collapse_fraction_mean=0.0`,
  - `interface_concentration_mean=0.879617`,
  - `interface_high_fraction_mean=1.0`.
- `unstable_cell4`:
  - `dt_collapse_fraction_mean=0.0`,
  - `interface_concentration_mean=0.930487`,
  - `interface_high_fraction_mean=1.0`.

3. Hypothesis test outcome:
- question:
  - "does inward migration coincide with replacement of dt-collapse by persistent high interface concentration?"
- verdict:
  - `yes` (detected for both `cell1` and `cell4`).

4. Scope/discipline:
- analysis-only (no CUDA/runtime execution),
- locked envelope semantics unchanged,
- immutable output root with manifest/hash coverage.

5. Campaign interpretation captured (explore-only):
- `stable candidate regime`: locked-window dt-collapse remains legible with low/moderate interface concentration and no sustained high-interface occupancy (aligned with replay-stable/consumer-compatible chain).
- `interior-boundary failure regime`: low-softness boundary rows show replay-stable but dt-collapse-absent behavior with persistently high interface occupancy/concentration; this remains consumer-inadmissible under current Route-B/local-stability predicates.
- formal split remains unavailable.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this analysis session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_sheet_rows_v1.json`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_sheet_rows_v1.csv`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_sheet_packet_summary_v1.json`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_frame_alignment_table_v1.json`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_replacement_test_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No runtime/CUDA execution performed.
3. No policy drift; all outputs derived from authoritative `S84` evidence only.
4. Trace + evidence discipline preserved with immutable root + manifest.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-013` instrumentation proposal for per-step split-adjacent witnesses (spark occupancy counts, neck/pinch metrics, connected-component/lobe counts, explicit split-blocking flags) under a new policy id and unchanged locked envelope semantics.

## Session S87 - E-013 Report Addendum Build (Route-B-Legible vs Interface-Replacement Regime Distinction) (2026-03-11)

### Goal

Materialize the requested short diagnostic addendum that formalizes `Route-B-legible split support` vs `interface-replacement boundary regime` using authoritative E-012 summary statistics and S84 video-alignment context, with no runtime/policy changes.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - authoritative: `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1`

### Exact Commands

1. Addendum artifact build (analysis-only):
- `./venv/bin/python - <<'PY' ... writes p21e_i10_routeb_vs_interface_regime_addendum_v1.{json,md} + p21e_root_manifest_v1.json under S87 ... PY`

2. Validation probes:
- `ls -R outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1`
- `jq` on:
  - `reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.json`
  - `p21e_root_manifest_v1.json`

3. Documentation updates:
- `apply_patch` to add `E-013` index row + full lifecycle entry to `21F`.
- append this `S87` trace to `21D`.

### Key Outcomes

1. Deterministic addendum packet emitted:
- root: `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1`
- artifacts:
  - `reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.json`
  - `reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.md`
  - `p21e_root_manifest_v1.json`

2. Regime distinction formalized with locked-window evidence:
- stable regime (Route-B-legible):
  - `cell1 dt_collapse_fraction_mean=0.341584`, `interface_concentration_mean=0.374554`, `interface_high_fraction_mean=0.0`
  - `cell4 dt_collapse_fraction_mean=0.420792`, `interface_concentration_mean=0.273006`, `interface_high_fraction_mean=0.0`
- unstable regime (interface-replacement boundary):
  - `cell1 dt_collapse_fraction_mean=0.0`, `interface_concentration_mean=0.879617`, `interface_high_fraction_mean=1.0`
  - `cell4 dt_collapse_fraction_mean=0.0`, `interface_concentration_mean=0.930487`, `interface_high_fraction_mean=1.0`

3. Replacement test + video alignment carried forward:
- replacement verdict: `yes` (both cells detected).
- stable nearest dip-anchor frames: `cell1=[55]`, `cell4=[43]`.
- unstable missing-in-locked-window rows: `4/4`.

4. Semantics guard:
- no runtime execution,
- no threshold/policy mutation,
- split semantics lock remains `none`,
- formal split certification remains unavailable.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this report-only session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1/reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.json`
- `outputs/p21e/S87-e013-i10-routeb-interface-addendum-2026-03-11-r1/reports/p21e_i10_routeb_vs_interface_regime_addendum_v1.md`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_interface_replacement_test_v1.json`
- `outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1/reports/p21e_i10_frame_alignment_table_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. Analysis-only from immutable authoritative roots (`S86`, `S84`).
3. Deterministic output root + manifest + hashes emitted.
4. No policy drift and no claim-lane promotion.

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-014` instrumentation proposal for per-step split-adjacent topology witnesses (spark occupancy, neck/pinch, connected components/lobes, explicit split-blocking flags) under a new policy id and unchanged locked envelope semantics.

## Session S88 - E-014 Proposal Opened (I11 Instrumentation Extension, Validation-Gated) (2026-03-11)

### Goal

Open E-014 as a strict proposal-only step to define split-adjacent topology witnesses and block execution until section-2 validation is approved.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Documentation update:
- `apply_patch` to append `E-014` lifecycle entry to `21F` and add index row.
- append this `S88` trace to `21D`.

### Key Outcomes

1. E-014 opened under fail-closed lifecycle:
- section 1 proposal logged,
- section 2 set to `revision_required`,
- execution authorization locked to `no`.

2. Proposed instrumentation scope logged:
- per-step spark occupancy witnesses,
- topology witnesses (components/lobes/neck/pinch),
- explicit split-block reason-code flags,
- unchanged locked envelope + locked windows.

3. Execution-blocking validation gaps explicitly recorded:
- connected-components convention lock (`4-neighbor` vs `8-neighbor`),
- lobe/neck/pinch method definitions,
- reason-code taxonomy/precedence,
- per-step schema lock,
- execution shape + multi-GPU isolation contract.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this proposal-only session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA/runtime execution performed.
3. No policy drift introduced; E-014 remains proposal-gated.
4. Trace discipline preserved (S88 appended in order).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

E-014 section-2 revision pass: lock topology definitions, split-block taxonomy, schema/exclusion contract, and execution-shape/multi-GPU isolation policy; then request approval before running any instrumented CUDA packets.

## Session S89 - E-014 Validation Revision Applied (Measurement Semantics + Phase Gating Lock) (2026-03-11)

### Goal

Apply the user-requested E-014 tightening before any implementation or CUDA execution: freeze topology measurement semantics, split raw witnesses from derived flags, and lock Phase A/Phase B authorization boundaries.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Documentation revision:
- `apply_patch` to revise E-014 sections 1/2/4/5 in `21F` with explicit measurement semantics and phase gating.
- append this `S89` session trace to `21D`.

### Key Outcomes

1. E-014 proposal semantics are now mechanically locked:
- connected components fixed to `8-neighbor` on declared interface mask,
- binarization and border-touch behavior fixed,
- lobe-count method fixed,
- neck width and pinch score definitions/units fixed.

2. Witness layering is now explicit:
- raw per-step witness fields are separate from derived split-block flags,
- derived flag precedence is declared (`routeb_missing`/`window_stability_missing` before `front_instability_only`).

3. Phase authorization is now fail-closed and explicit:
- `Validation status: approved` for proposal lock,
- `Execution authorization: yes for Phase A only`,
- `Phase B` (CUDA anchor packets) remains blocked until Phase A validation is logged.

4. Execution surface is concretely locked:
- Phase B packet count fixed to `4` anchors,
- per-packet and experiment-level minimum artifact sets fixed,
- multi-GPU policy reuse fixed to `p21e_cuda_multigpu_scheduler_policy_v1` with deterministic assignment and worker isolation logs.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this revision session.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No CUDA/runtime execution performed.
3. No adjudication-policy mutation introduced.
4. Trace discipline preserved (S89 appended in order).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Execute E-014 Phase A only: implement instrumentation schema/policy surfaces and emit non-CUDA definition/completeness artifacts for validation; do not run Phase B CUDA packets until explicit approval.

## Session S90 - E-014 Phase A Executed (Schema/Policy Lock + Source Field Audit, Non-CUDA) (2026-03-11)

### Goal

Execute E-014 Phase A only: emit deterministic measurement-semantics artifacts (schema/policy/taxonomy/projection) and run a source-field audit over anchor packets, without CUDA execution.

### Changed Files

- `experiments/scripts/p21e_i11_phasea_definition_builder.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output root:
  - authoritative: `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1`

### Exact Commands

1. Phase-A builder implementation + compile check:
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i11_phasea_definition_builder.py`

2. Phase-A artifact execution:
- `./venv/bin/python experiments/scripts/p21e_i11_phasea_definition_builder.py --out-root outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1`

3. Validation probes:
- `jq` on:
  - `p21e_root_manifest_v1.json`
  - `reports/p21e_i11_split_topology_phasea_status_v1.json`
  - `reports/p21e_i11_split_topology_source_field_audit_v1.json`
- `cat` on:
  - `reports/p21e_i11_split_topology_phasea_summary_v1.md`

4. Documentation updates:
- `apply_patch` to update E-014 section 3/4/5 + index status in `21F`.
- append this `S90` trace to `21D`.

### Key Outcomes

1. Deterministic Phase-A root emitted:
- root: `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1`
- artifacts:
  - schema definition,
  - split-block reason taxonomy,
  - rerun projection contract,
  - source field audit (`json/csv`),
  - phasea gate status,
  - markdown summary,
  - root manifest with hashes.

2. Phase gate status:
- `phase_a_pass=true`
- `phase_b_ready=false`

3. Source-field audit across `8` anchor packets (`4` combos × `2` cells):
- observed: `8/8` packets,
- missing union fields in legacy source root align with the new instrumentation witness set,
- blockers recorded explicitly in phasea status payload.

4. Contract discipline:
- no CUDA/runtime packet execution,
- semantics/policy locks captured under E-014 ids,
- Phase B remains blocked pending explicit approval.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this Phase-A session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/reports/p21e_i11_split_topology_schema_definition_v1.json`
- `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/reports/p21e_i11_split_block_reason_taxonomy_v1.json`
- `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/reports/p21e_i11_split_topology_rerun_projection_contract_v1.json`
- `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/reports/p21e_i11_split_topology_source_field_audit_v1.json`
- `outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1/reports/p21e_i11_split_topology_phasea_status_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. Phase A executed as non-CUDA only.
3. No adjudication-policy drift; only explicit new policy/schema ids were introduced.
4. Trace discipline preserved (S90 appended in-order).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Request explicit user approval for E-014 Phase B CUDA execution (4 anchor packets) under the locked scheduler-isolation contract; then execute and log Phase B section 3/4 outcomes.

## Session S91 - E-014 Phase B Executed (Instrumented CUDA Anchor Packets, 4-GPU Isolated Scheduler) (2026-03-11)

### Goal

Execute E-014 Phase B on the locked 4-anchor set using CUDA-only packets with deterministic one-combo-per-device scheduling, and emit the full per-packet and root-level instrumentation artifact contract.

### Changed Files

- `simulations/active/simulation-v21-cuda.py`
- `experiments/scripts/p21e_i11_phaseb_anchor_runner.py` (new)
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)
- output roots:
  - Phase B authoritative: `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1`

### Exact Commands

1. Runtime/runner implementation + compile checks:
- `apply_patch` updates in `simulation-v21-cuda.py` to expose spark mask occupancy fields and interface mask field at `post_core_pre_closure`.
- `apply_patch` add `experiments/scripts/p21e_i11_phaseb_anchor_runner.py`.
- `./venv/bin/python -m py_compile simulations/active/simulation-v21-cuda.py`
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i11_phaseb_anchor_runner.py`

2. Phase B CUDA execution (escalated):
- `/usr/bin/time -f 'wall_seconds=%e' ./venv/bin/python experiments/scripts/p21e_i11_phaseb_anchor_runner.py --out-root outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1 --headless-steps 1000 --snapshot-interval 10 --field-downsample 4 --field-interval 1 --cuda-devices 0,1,2,3 --max-workers 4`

3. Validation probes:
- `jq` on:
  - `S91/p21e_root_manifest_v1.json`
  - `S91/reports/p21e_i11_phaseb_witness_completeness_report_v1.json`
  - `S91/reports/p21e_i11_phaseb_stable_vs_unstable_comparison_v1.json`
  - `S91/reports/p21e_i11_phaseb_scheduler_table_v1.json`
- packet-level CUDA provenance probe over all `v21_run_summary_with_spark_provenance_v1.json` files.

4. Documentation updates:
- `apply_patch` to update E-014 index/status and section 3/4/5 in `21F` to full closeout.
- append this `S91` trace to `21D`.

### Key Outcomes

1. Phase-B execution completed successfully:
- status payload: `{"status":"ok", ...}`
- wall time: `338.77s`
- packet count: `8` (`4 combos × 2 cells`)
- per-step witness rows: `8000` total (`1000` per packet)

2. Scheduler/isolation contract satisfied:
- scheduler table shows deterministic assignments:
  - combo-to-device mapping over `0,1,2,3`
  - `max_workers=4`
  - `worker_isolation_confirmed=true`

3. Artifact completeness passed:
- root manifest checks:
  - `all_required_artifacts_complete=true`
  - `combo_count_observed=4`
  - `cell_packet_count_observed=8`
  - `phase_b_anchor_count=4`

4. CUDA provenance passed:
- `8/8` packet summaries report `sim_device=cuda`.

5. Instrumentation surfaces emitted per contract:
- per-packet:
  - instrumented telemetry JSONL,
  - per-step witness sheet JSON/CSV,
  - packet summary JSON/MD,
  - packet manifest.
- root-level:
  - scheduler table,
  - stable-vs-unstable comparison table,
  - witness completeness report,
  - Phase-A schema/policy binding artifact,
  - root manifest.

6. Interpretation update captured (explore-only):
- stable anchors:
  - `routeb_window_dip_present_fraction=1.0` in both cells,
  - `split_block_routeb_missing_fraction=0.0`,
  - `split_block_window_stability_missing_fraction=0.0`,
  - wider-neck / lower-pinch tendency.
- unstable anchors:
  - `routeb_window_dip_present_fraction=0.0` in both cells,
  - `split_block_routeb_missing_fraction=1.0`,
  - `split_block_window_stability_missing_fraction=1.0`,
  - narrower-neck / higher-pinch tendency with stronger fragmentation signal on `cell4` (`spark_component_count_mean` separation).
- interpretation consequence:
  - topology witnesses add mechanistic context rather than merely duplicating prior labels, helping explain split-adjacent but fail-closed unstable behavior under current policies.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this Phase-B session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_scheduler_table_v1.json`
- `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_schema_policy_binding_v1.json`
- `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_stable_vs_unstable_comparison_v1.json`
- `outputs/p21e/S91-e014-i11-phaseb-anchor-packets-2026-03-11-r1/reports/p21e_i11_phaseb_witness_completeness_report_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. Phase-B real packets executed on CUDA only.
3. Scheduler isolation and deterministic assignment were explicitly logged.
4. Trace discipline preserved (S91 appended in-order).

### Branch State Lock

1. Timestamp: `2026-03-11`.
2. Outside-project drift intentionally ignored per user direction.
3. Git branch/head SHA capture intentionally omitted per user direction.

### Next Session Entry Point

Open `E-015` for interpretation-focused analysis on the E-014 topology witness surface (stable vs unstable separation and split-block reason-code behavior) without policy-semantics changes.

## Session S100 - Reconstruction Validation Run (E-001 -> E-003 via New Wrapper, CUDA) (2026-03-13)

### Goal

Validate that newly implemented P21E reconstruction scripts can regenerate the bootstrap evidence path without relying on historical roots:
- `e001-contract`
- `e001-baseline`
- `e001-determinism`
- `e002` (`cell1` Stage-A grid)
- `e003` (`cell4` Stage-A grid)

### Changed Files

- `experiments/scripts/p21e_i0_contract_lock_builder.py` (new)
- `experiments/scripts/p21e_i1_baseline_envelope_runner.py` (new)
- `experiments/scripts/p21e_i1_determinism_audit_runner.py` (new)
- `experiments/scripts/p21e_stagea_grid_runner.py` (new)
- `experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py` (new)
- `experiments/scripts/_reconstruction_common.sh` (new)
- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh` (new)
- `results/ReconstructionGap-ImplementationChecklist.md`
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Script compile/help validation:
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i0_contract_lock_builder.py experiments/scripts/p21e_i1_baseline_envelope_runner.py experiments/scripts/p21e_i1_determinism_audit_runner.py experiments/scripts/p21e_stagea_grid_runner.py experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py`
- `./venv/bin/python <script> --help` for all new scripts.

2. Report-only functional smokes:
- `./venv/bin/python experiments/scripts/p21e_i0_contract_lock_builder.py --out-root outputs/p21e/S99-smoke-i0-contract-2026-03-13-r1`
- `./venv/bin/python experiments/scripts/p21e_i1_determinism_audit_runner.py --out-root outputs/p21e/S99-smoke-i1-determinism-2026-03-13-r1`
- `./venv/bin/python experiments/scripts/p21e_i10_routeb_interface_addendum_builder.py --out-root outputs/p21e/S99-smoke-i10-addendum-2026-03-13-r1`

3. Wrapper shell checks:
- `bash -n experiments/scripts/_reconstruction_common.sh`
- `bash -n experiments/scripts/run_p21e_reconstruction_from_scratch.sh`

4. Wrapper CUDA validation run (escalated):
- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh --cuda-devices 0,1,2,3 --from-stage e001-contract --to-stage e003 --out-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1`

### Key Outcomes

1. Bootstrap scripts now exist and execute:
- `i0`, `i1 baseline`, `i1 determinism`, `stagea grid`, and `i10 addendum` scripts are implemented with immutable-root + manifest discipline.

2. Wrapper stage-state logging works:
- `reconstruction_state.jsonl` recorded start/completed events for all requested stages.
- `reconstruction_summary.json` recorded `5/5` completed stages with `status=completed`.

3. CUDA reconstruction validation passed for `E-001 -> E-003`:
- `e001-baseline` completed with fresh `r1/r2` roots.
- `e001-determinism` passed (`pair_count=12`, `all_pass=true`, `projection_id=v21_determinism_projection_v1`).
- `e002` passed (`row_count_expected=9`, `row_count_observed=9`, `all_pass=true`).
- `e003` passed (`row_count_expected=9`, `row_count_observed=9`, `all_pass=true`).

4. Documentation sync:
- `21E` implementation-map statuses updated for newly implemented bootstrap scripts.
- reconstruction checklist updated with implementation + CUDA validation evidence roots.

### Failed Attempt / Reversal (Mandatory Trace)

No failed attempt in this reconstruction validation session.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_state.jsonl`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_summary.json`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-contract/p21e_root_manifest_v1.json`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-baseline-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-baseline-r2/p21e_root_manifest_v1.json`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e001-determinism/reports/v21_final_determinism_audit_v1.json`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e002-cell1-grid/reports/p21e_i2_cell1_artifact_completeness_v1.json`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e003-cell4-grid/reports/p21e_i3_cell4_artifact_completeness_v1.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No hidden source-root defaults used in validated bootstrap path.
3. Immutable-root policy enforced in wrappers and stage scripts.
4. CUDA-only execution respected for real simulation packets.

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Reconstruction validation executed under fresh immutable output roots.
3. No destructive VCS operations performed.

### Next Session Entry Point

Run full wrapper reconstruction from `e004` through `e015` on fresh roots to close the remaining full-chain runtime validation gap.

## Session S101 - Iteration Ledger Sync (21E I13-I16 Backfill + E-016 Open) (2026-03-13)

### Goal

Correct iteration planning drift by adding missing `I13/I14/I15` sections to `21E`, then open `E-016` in `21F` under the agreed interpretation-only scope and question set.

### Changed Files

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context audit:
- `rg -n "I13|I14|I15|I16|E-016" experiments/papers/21E-PehnomenonolgyExperiments.md experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail`/`nl` reads on `21E`, `21F`, `21D`.

2. Documentation updates:
- `apply_patch` on `21E`:
  - added `I13`, `I14`, `I15`, `I16` sections,
  - retitled script map header to `I0-I15 script implementation map`.
- `apply_patch` on `21F`:
  - added experiment-index row for `E-016`,
  - added full `E-016` entry with proposal + approved validation, execution pending.
- `apply_patch` on `21D`:
  - appended this `S101` session trace.

### Key Outcomes

1. Iteration ledger now includes missing planning strata:
- `21E` now explicitly defines `I13` (bootstrap implementation hardening), `I14` (bootstrap runtime validation), `I15` (full-chain + scheduler parity), and `I16` (reason-code/topology directional audit).

2. `E-016` is opened and gated in `21F`:
- index row added (`proposed`, `hold`, `pending`),
- proposal and proposal-validation sections logged with execution authorization `yes`,
- execution/result-validation sections remain explicitly not executed.

3. Scope integrity preserved:
- no runtime/CUDA execution performed in this session,
- no threshold/policy mutations introduced.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. Lifecycle discipline preserved (`E-016` opened with fail-closed pending execution).
3. No silent policy or threshold drift.
4. Trace sequence preserved (`S101` appended after `S100`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Documentation-only session; no runtime artifacts emitted.
3. No destructive VCS operations performed.

### Next Session Entry Point

Execute `E-016` report-only analysis over authoritative `S91/S92` sources and log section 3/4 validation evidence in `21F`.

## Session S102 - E-016 Directionality Audit Execution (S100 Parity-Gated) (2026-03-13)

### Goal

Execute `E-016` as a report-only interpretation audit, using reconstruction `S100` roots only after semantic parity checks against canonical `S91/S92` evidence surfaces.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Root/context checks:
- `git status --short`
- `find`/`ls`/`rg` probes over `S91`, `S92-r2`, `S100` E014/E015 roots.

2. Semantic parity gate (`S91/S92` vs `S100`):
- `./venv/bin/python - <<'PY' ... scrubbed JSON equivalence checks on E014/E015 report sets ... PY`
- `diff -u` on scheduler table JSONs to validate remaining drift is limited to timestamp/path strings.

3. E-016 report build:
- `./venv/bin/python experiments/scripts/p21e_i16_reasoncode_directionality_builder.py --e014-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e014-phaseb-anchor-packets --e015-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit --out-root outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1`

4. Artifact validation:
- `find outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1 -maxdepth 2 -type f | sort`
- `cat`/Python-key probes on all emitted JSON reports + root manifest.

### Key Outcomes

1. Parity gate passed:
- `E015` JSON report surfaces are semantically equivalent between `S92-r2` and `S100/e015` after volatile field exclusions.
- `E014` core report surfaces are semantically equivalent; scheduler-table drift is only generated timestamp and combo-root path strings.

2. E-016 report build succeeded:
- output root: `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1`
- builder status: `ok`
- row count: `8`
- verdict: `directional_consistency_supported`.

3. Reason-code transition behavior is consistent:
- stable first-step presence fractions:
  - `routeb_window_dip_present=1.0`
  - `routeb_missing=0.0`
  - `window_stability_missing=0.0`
- unstable first-step presence fractions:
  - `routeb_window_dip_present=0.0`
  - `routeb_missing=1.0`
  - `window_stability_missing=1.0`
- aggregate reason counts:
  - stable: `front_instability_only=2904`
  - unstable: `routeb_missing=4000`, `window_stability_missing=4000`.

4. Directional consistency matrix supports cross-cell sign consistency:
- `spark_component_count_mean`: unstable lower (both cells).
- `spark_neck_width_px_mean`: unstable higher (both cells).
- `spark_pinch_score_mean`: unstable lower (both cells).
- `spark_largest_component_fraction_mean`: unstable lower (both cells).

5. Minimal explanatory bundle emitted:
- primary bundle:
  - `spark_neck_width_px_mean`
  - `spark_component_count_mean`
  - `spark_pinch_score_mean`
- control feature:
  - `spark_largest_component_fraction_mean`.

6. 21F lifecycle closure updated:
- `E-016` section 3/4/5 filled with execution and validation evidence.
- experiment index row updated to complete/promote/pass with `S102` root.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_reasoncode_transition_behavior_v1.json`
- `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_directional_consistency_matrix_v1.json`
- `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_minimal_explanatory_bundle_v1.json`
- `outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports/p21e_i16_directionality_interpretation_report_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. Report-only execution preserved (no fresh simulation packets).
3. Source provenance lock preserved via parity-gated S100 usage.
4. Trace discipline preserved (`S102` appended after `S101`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Report-build session; no CUDA execution required.
3. No destructive VCS operations performed.

### Next Session Entry Point

Open `E-017` to evaluate how well the E-016 minimal bundle generalizes across wider unresolved/stable subsets under unchanged split semantics.

## Session S103 - E-016 Interpretation Closure Wording Tightening in 21F (2026-03-13)

### Goal

Tighten `E-016` result-validation wording in `21F` so the closure statement explicitly records the full interpretation outcome: reason-code transition consistency, cross-cell directional consistency, and the minimal explanatory bundle beyond legacy gate saturation.

### Changed Files

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context read:
- `nl -ba experiments/papers/21F-PhenomenologyExperiments-Log.md | sed -n '2590,2685p'`

2. Documentation patch:
- `apply_patch` on `21F` E-016 section:
  - added explicit interpretation-closure bullets under section 4 validation notes,
  - strengthened section 5 rationale to include "compact bundle richer than saturated binary legacy gate" language.

3. Trace append:
- appended this `S103` entry to `21D`.

### Key Outcomes

1. `21F` now explicitly records that E-016 established:
- full reason-code transition consistency over all `8` anchor packets,
- cross-cell directional sign consistency for topology features,
- locked minimal explanatory bundle:
  - `spark_neck_width_px_mean`
  - `spark_component_count_mean`
  - `spark_pinch_score_mean`
  with `spark_largest_component_fraction_mean` retained as control.

2. `E-016` promotion rationale now explicitly states that the new bundle is richer than the saturated binary legacy gate while preserving current split-policy semantics.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No policy/threshold changes.
3. Lifecycle trace discipline preserved (`S103` appended in-order).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Documentation-only session.
3. No destructive VCS operations performed.

### Next Session Entry Point

Proceed to `E-017` proposal using the E-016 minimal explanatory bundle as the fixed interpretation surface.

## Session S104 - I17/I18 Planning Lock + E-017 Open (Report-only) (2026-03-13)

### Goal

Apply the approved next-sequence planning update by:
- adding `I17` and `I18` into `21E`,
- opening `E-017` in `21F` as a report-only shadow semantic partition experiment,
- preserving fail-closed lifecycle gating before any `E-018` start.

### Changed Files

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context reads:
- `rg -n "## I16|I17|I18|script implementation map|E-017|E-018" experiments/papers/21E-PehnomenonolgyExperiments.md experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `tail`/`nl` reads on `21E` and `21F` sections.

2. Documentation updates:
- `apply_patch` on `21E`:
  - added `I17` (shadow semantic proposal, report-only),
  - added `I18` (shadow adjudication test, report-only on authoritative packets),
  - expanded script map header to `I0-I18`,
  - added script-map entries for:
    - `p21e_i16_reasoncode_directionality_builder.py` (`implemented`),
    - `p21e_i17_shadow_semantic_partition_builder.py` (`missing/planned`),
    - `p21e_i18_shadow_adjudication_test_builder.py` (`missing/planned`),
  - updated wrapper usage line to `i4-i18`.
- `apply_patch` on `21F`:
  - added experiment index row for `E-017` (`proposed/hold/pending`),
  - updated `E-016` next-action wording to explicit `E-017 -> E-018` sequence,
  - added full `E-017` section with proposal + approved proposal-validation and execution pending.

3. Trace append:
- appended this `S104` session trace.

### Key Outcomes

1. Planning continuity is now explicit:
- `21E` contains `I17` and `I18` with report-only/fail-closed boundaries and clear exit gates.

2. Lifecycle discipline preserved in `21F`:
- `E-017` is opened and validated at proposal stage only,
- execution and result-validation remain pending,
- `E-018` is not opened yet and remains gated behind `E-017` result validation.

3. Semantic scope remains unchanged:
- no simulator changes,
- no policy mutation of operational split adjudication,
- shadow semantics explicitly marked as exploratory/non-gating.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No policy/threshold drift.
3. Mandatory lifecycle gate preserved (`E-018` blocked until `E-017` validation closes).
4. Trace ordering preserved (`S104` appended after `S103`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Documentation-only session.
3. No destructive VCS operations performed.

### Next Session Entry Point

Execute `E-017` report-only shadow semantic partition build, then log section 3/4 validation evidence in `21F`.

## Session S105 - E-017 Shadow Semantic Partition Execution (Report-only) (2026-03-13)

### Goal

Execute `E-017` as a report-only shadow semantic partition experiment using authoritative legacy-gate surfaces plus the `E-016` minimal explanatory bundle, with explicit fail-closed non-gating semantics.

### Changed Files

- `experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py` (new)
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Script implementation and smoke checks:
- created `experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
- `chmod +x experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
- `./venv/bin/python experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py --help`

2. Initial execution (`r1`):
- `./venv/bin/python experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py --e015-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit --e016-root outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1 --out-root outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r1`

3. Policy refinement + authoritative rerun (`r2`):
- `apply_patch` on builder: switch strict bundle alignment anchors from cross-cell aggregate stable means to per-cell stable means.
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py`
- `./venv/bin/python experiments/scripts/p21e_i17_shadow_semantic_partition_builder.py --e015-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e015-interpretation-audit --e016-root outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1 --out-root outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2`

4. Artifact validation probes:
- `find outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2 -maxdepth 2 -type f | sort`
- `cat` on:
  - `reports/p21e_i17_shadow_semantic_partition_policy_v1.json`
  - `reports/p21e_i17_shadow_label_table_v1.{json,csv}`
  - `reports/p21e_i17_shadow_partition_summary_v1.json`
  - `p21e_root_manifest_v1.json`

### Key Outcomes

1. E-017 policy surface emitted:
- policy id: `p21e_i17_shadow_semantic_partition_policy_v1`
- shadow labels locked:
  - `routeb_legible_split_support`
  - `interface_replacement_split_adjacent`
  - `blocked_split_adjacent`
- fail-closed non-gating guard emitted (`shadow_non_gating=true`; no operational adjudication mutation).

2. Authoritative label-table results (`r2`, `8` rows):
- `routeb_legible_split_support=4`
- `interface_replacement_split_adjacent=3`
- `blocked_split_adjacent=1`
- regime split:
  - stable: `4/4` routeb-legible,
  - unstable: `3/4` interface-replacement + `1/4` blocked.

3. Validation checks (`r2` manifest + summary):
- `packet_rows_expected=8`, `packet_rows_observed=8`
- `stable_candidate_regime_preserved=true`
- `unstable_regime_isolated_from_routeb_legible=true`
- `boundary_blur_detected=false`
- `shadow_non_gating_confirmed=true`
- verdict: `shadow_partition_defined`.

4. 21F lifecycle closure updated:
- `E-017` index row updated to `complete | promote | pass` with authoritative root `S105...r2`.
- `E-017` sections 3/4/5 populated with execution + validation evidence.

5. 21E script-map status updated:
- `p21e_i17_shadow_semantic_partition_builder.py` moved from `missing (planned)` to `implemented (2026-03-13, validated in 21F S105)`.

### Failed Attempt / Reversal (Mandatory Trace)

- `S105...r1` used cross-cell aggregate stable means for strict bundle alignment, which could blur cell-specific thresholding semantics.
- Reversed by patching to per-cell stable anchors and re-emitting authoritative `S105...r2`.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/p21e_root_manifest_v1.json`
- `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_semantic_partition_policy_v1.json`
- `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_label_table_v1.json`
- `outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports/p21e_i17_shadow_partition_summary_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. Report-only execution preserved (no runtime/CUDA packets).
3. Shadow labels explicitly marked non-gating and fail-closed.
4. Trace ordering preserved (`S105` appended after `S104`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Report-build + documentation update session.
3. No destructive VCS operations performed.

### Next Session Entry Point

Open and execute `E-018` report-only shadow adjudication test over authoritative packet sets using the locked `E-017` shadow policy root.

## Session S106 - E-018 Shadow Adjudication Replay on Broader Authoritative Set (Report-only) (2026-03-13)

### Goal

Execute `E-018` report-only shadow adjudication replay to test whether `E-017` semantics remain clean on a broader mixed-evidence authoritative set (anchors + unresolved low-softness rows), without simulator changes.

### Changed Files

- `experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py` (new)
- `experiments/papers/21E-PehnomenonolgyExperiments.md`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Script implementation and smoke checks:
- created `experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py`
- `chmod +x experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py`
- `./venv/bin/python -m py_compile experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py`
- `./venv/bin/python experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py --help`

2. Authoritative execution:
- `./venv/bin/python experiments/scripts/p21e_i18_shadow_adjudication_test_builder.py --e017-root outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2 --e010-root outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2 --out-root outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1`

3. Artifact validation probes:
- `find outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1 -maxdepth 2 -type f | sort`
- `cat` on adjudication summary/table + root manifest.

### Key Outcomes

1. Broader adjudication surface emitted:
- total rows: `17`
  - `8` full-surface anchor rows from `E-017`
  - `9` broader partial-evidence rows from `E-010`.

2. Label distribution:
- `routeb_legible_split_support=4`
- `interface_replacement_split_adjacent=3`
- `blocked_split_adjacent=10`
- source split:
  - `e017_anchor_full`: `4/3/1`
  - `e010_unresolved_partial`: `0/0/9` (fail-closed blocked due missing topology-bundle fields).

3. Core E-018 checks passed:
- `stable_anchor_preserved=true`
- `broader_routeb_leakage_detected=false`
- `fs0p05_band_non_routeb=true`
- `boundary_rows_observed=3`
- verdict: `shadow_adjudication_clean_on_broader_set`.

4. 21F lifecycle closure completed:
- `E-018` index row added and set to `complete | promote | pass`.
- full `E-018` sections 1-5 recorded with report-only provenance, limitations, and validation checks.

5. 21E script-map status updated:
- `p21e_i18_shadow_adjudication_test_builder.py` moved from planned to implemented (`validated in 21F S106`).

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/p21e_root_manifest_v1.json`
- `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports/p21e_i18_shadow_adjudication_table_v1.json`
- `outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports/p21e_i18_shadow_adjudication_summary_v1.json`
- `experiments/papers/21F-PhenomenologyExperiments-Log.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No simulator execution and no split-policy mutation.
3. Partial-evidence rows handled fail-closed (non-gating blocked assignment).
4. Trace ordering preserved (`S106` appended after `S105`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Report-build + documentation update session.
3. No destructive VCS operations performed.

### Next Session Entry Point

Open `E-019` for v22 design-pass scoping under explicit explore-only safeguards and policy-versioned hypothesis surfaces.

## Session S107 - Reconstruction Wrapper Extension to I16-I18 (2026-03-13)

### Goal

Extend `run_p21e_reconstruction_from_scratch.sh` to include `I16/I17/I18` stage wiring (`e016/e017/e018`) and validate wrapper execution path for the newly added report-only stages.

### Changed Files

- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh`
- `results/ReconstructionGap-ImplementationChecklist.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Wrapper and context inspection:
- `sed`/`rg` reads over:
  - `experiments/scripts/run_p21e_reconstruction_from_scratch.sh`
  - `experiments/scripts/_reconstruction_common.sh`
  - `results/ReconstructionGap-ImplementationChecklist.md`

2. Wrapper patch:
- `apply_patch` on `run_p21e_reconstruction_from_scratch.sh`:
  - default `--to-stage` changed to `e018`,
  - stage order help text extended to `e016,e017,e018`,
  - stage list extended with `e016,e017,e018`,
  - new stage roots:
    - `e016-reasoncode-directionality`
    - `e017-shadow-semantic-partition`
    - `e018-shadow-adjudication`
  - new stage commands:
    - `p21e_i16_reasoncode_directionality_builder.py`
    - `p21e_i17_shadow_semantic_partition_builder.py`
    - `p21e_i18_shadow_adjudication_test_builder.py`

3. Wrapper syntax/help validation:
- `bash -n experiments/scripts/run_p21e_reconstruction_from_scratch.sh`
- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh --help`

4. Wrapper execution smoke for new stages:
- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh --from-stage e016 --to-stage e018 --out-root outputs/p21e/S100-recon-e001-e003-2026-03-13-r1`

5. Checklist alignment patch:
- `apply_patch` on `results/ReconstructionGap-ImplementationChecklist.md`:
  - marked `e016/e017/e018` implemented in wrapper checklist,
  - updated validation notes to `E-001..E-018` stage wiring,
  - added explicit `e016->e018` wrapper smoke evidence command.

### Key Outcomes

1. Wrapper stage coverage extended through `e018`:
- `--to-stage` default now `e018`.
- stage order and dispatch now include `e016/e017/e018`.

2. New stage wrapper execution validated:
- `e016` completed (`verdict=directional_consistency_supported`).
- `e017` completed (`verdict=shadow_partition_defined`).
- `e018` completed (`verdict=shadow_adjudication_clean_on_broader_set`).
- state and summary files updated under:
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_state.jsonl`
  - `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_summary.json`

3. Reconstruction checklist updated for wrapper parity:
- wrapper checklist now explicitly includes `e016/e017/e018` as implemented.
- validation notes now include the targeted wrapper smoke command for the new stages.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/scripts/run_p21e_reconstruction_from_scratch.sh`
- `results/ReconstructionGap-ImplementationChecklist.md`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_state.jsonl`
- `outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/reconstruction_summary.json`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved for `e016/e017/e018` (report-only builders).
2. No silent policy mutation introduced by wrapper changes.
3. Immutable-root checks remain enforced per stage root.
4. Trace ordering preserved (`S107` appended after `S106`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Wrapper + documentation update session.
3. No destructive VCS operations performed.

### Next Session Entry Point

Run authoritative reconstruction continuation from the first unresolved CUDA stage break (`e007`) through `e018` under the updated wrapper once runtime resources/policy allow.

## Session S108 - Paper-22 / 22A Carry-Forward Staging Update (2026-03-13)

### Goal

Update Paper 22 (`22`) and Paper 22A (`22A`) so `v22` planning starts from validated Paper-21E late-phase baseline (`I14-I18`) instead of presenting normal-form witness work as first-surface instrumentation.

### Changed Files

- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Context inspection:
- `rg` / `nl` / `sed` reads on:
  - `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
  - `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`

2. Document patch wave:
- `apply_patch` updates on `22`:
  - added front bridge section `1A` for `I14-I18` carry-forward baseline,
  - added `3.5` (`v21` split semantics unchanged + late Paper-21 additions),
  - strengthened Section 5 with `5.1A` (existing topology/shadow baseline),
  - added carried-forward regime distinction section (`5A`),
  - added Section `6.7` linking Appendix C checks to I16 compact bundle,
  - added `7.1` diagnostic-only `v22` Phase-1 surfaces,
  - revised Section 8 wording to keep runtime split operator out of scope,
  - rewrote Section 9 staged plan to `Phase -1..4`,
  - updated status/purpose framing for post-`I14-I18` baseline start.
- `apply_patch` updates on `22A`:
  - added `21E-I14-I18 carry-forward baseline` section,
  - added parity smokes for shadow partition, topology bundle, and split-block taxonomy,
  - expanded lineage semantic provenance fields,
  - resequenced implementation phases (`A` carry-forward branch, `B` witness observability, `C` bridge validation, `D` optional closure),
  - added section `5A` (interface-replacement comparison tranche),
  - added section `8` (shadow/topology carry-forward validation),
  - shifted governance section to `9`,
  - updated migration order and completion standard for carry-forward parity + mixed-tranche validation.

3. Diff verification:
- `git diff -- experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`

### Key Outcomes

1. Paper 22 entry posture changed from "first witness machinery after v21 proxy spark" to:
- Appendix-C witness integration on top of validated Paper-21E late-phase baseline (`I14-I18`), diagnostic-only first.

2. Paper 22 staged plan now explicitly includes:
- carry-forward lock (`Phase -1`),
- synthetic sanity (`Phase 0`),
- diagnostic-only `v22` parity branch (`Phase 1`),
- bridge validation across stable/interface-replacement/blocked/control tranches (`Phase 2`),
- optional closure integration (`Phase 3`),
- runtime split operator still out of scope (`Phase 4`).

3. Paper 22A checklist now enforces:
- carry-forward parity gates for shadow semantics, topology bundle, and split-block taxonomy,
- explicit validation against interface-replacement and blocked partial-evidence regimes,
- completion criteria aligned with Paper-21E late-phase semantic baseline preservation.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved; no claim-lane or Level-C widening introduced.
2. Split runtime semantics remain explicitly out of scope (`v21` unchanged; `v22` diagnostic-first).
3. Policy/version framing made explicit for carried-forward and additive witness surfaces.
4. Trace ordering preserved (`S108` appended after `S107`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Documentation/staging update session (`22` + `22A`).
3. No destructive VCS operations performed.

### Next Session Entry Point

Open `E-019` / v22 diagnostic branch kickoff using the newly locked carry-forward parity gates and phased implementation sequence.

## Session S109 - P22/P22A Mathematical-Honesty Tightening (2026-03-13)

### Goal

Incorporate explicit mathematical-boundary caveats and implementation constraints so Appendix C is framed as a local effective-surface witness model (not a literal theorem about full PDE state), with concrete surface-faithfulness validation gates.

### Changed Files

- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Patch `22`:
- added `4.7 Effective-surface reduction boundary (explicit caveat)`,
- added Phase-1 goal line requiring fitting-surface faithfulness checks vs dt/Route-B + topology bundle + shadow outcomes,
- added `8.2 Non-generic and multi-parameter failure modes must remain admissible`.

2. Patch `22A`:
- added pre-coding guardrail:
  - `v22_effective_surface_faithfulness_smoke`,
- updated pre-coding acceptance to require faithfulness checks on stable/interface anchors.

3. Verification:
- `rg`/`git diff` pass over modified sections to confirm insertion points and wording.

### Key Outcomes

1. Paper 22 now explicitly states Appendix C usage is witness-level, local/coarse-grained, and surface-declared.
2. Paper 22 now explicitly permits non-generic/multi-parameter/transport-dominated packets as admissible witness-failure explanations.
3. Paper 22A now requires a concrete faithfulness gate to ensure fitted-surface semantics remain aligned with existing Paper-21 evidence surfaces before proceeding.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only semantics preserved.
2. No split-runtime or claim-lane widening introduced.
3. New constraints are additive clarity/validation gates; no silent policy mutation.
4. Trace ordering preserved (`S109` appended after `S108`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Documentation hardening session (`P22`/`P22A`).
3. No destructive VCS operations performed.

### Next Session Entry Point

Open E-019 proposal with these caveats and faithfulness gate pre-locked in section-2 validation language.

## Session S110 - P22/P22A Anti-Drift Constraint Tightening (2026-03-13)

### Goal

Apply additional anti-drift constraints to `P22/P22A`: authoritative fitting-surface exclusivity, shadow-label non-override rule, witness-failure taxonomy, daughter-target lock, reason-code behavior parity, lobe-count status clarity, and witness-inflation guard sentence.

### Changed Files

- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`
- `experiments/papers/21D-Sparks-ExperimentationLog.md` (this entry)

### Exact Commands

1. Patch `22A`:
- pre-coding additions:
  - `v22_authoritative_fitting_surface_lock`
  - `v22_reasoncode_behavior_parity_smoke`
- Section 3 additions:
  - authoritative fitting-surface semantics (one authoritative + comparison-only alternates + disagreement requirement),
  - witness-failure taxonomy:
    - `fit_unstable`
    - `surface_mismatch`
    - `scale_sensitive`
    - `nonpersistent_candidate`
    - `no_critical_point`
    - `topology_mismatch`
  - first-wave lobe-count status:
    - `spark_lobe_count` optional/non-gating unless explicitly versioned.
- Section 5 additions:
  - daughter-prediction success lock:
    - primary target = daughter-support centroids,
    - secondary target = local extrema.
- Section 8 addition:
  - additive-only rule:
    - Appendix-C witness may refine/explain shadow outcomes but may not override carried-forward shadow labels on parity surfaces without new policy version.

2. Patch `22`:
- Section 6.4:
  - operational authoritative-surface lock + comparison/disagreement requirement.
- Section 9 Phase 1 goals:
  - additive-only non-override rule for carried-forward shadow labels.
- Section 9 Phase 2 metrics:
  - precision metric locked to primary centroid target with extrema as secondary supplemental check.
- Section 10 conclusion:
  - added anti-witness-inflation rule:
    - positive normal-form witness does not automatically upgrade blocked/interface-replacement packets to routeb-legible support without explicit policy version.

3. Verification:
- `rg` / `git diff` checks over updated keys/sections.

### Key Outcomes

1. Fitting-surface semantics are now fail-closed against mixed-surface summary drift.
2. Shadow semantic carry-forward now has explicit non-override protection on parity surfaces.
3. Witness failure logging is operationalized with a required taxonomy.
4. Daughter-success metric now has a fixed primary spatial target.
5. Reason-code parity now covers behavior, not only taxonomy presence.
6. Lobe-count ambiguity for first wave removed (optional/non-gating unless versioned).
7. Anti-witness-inflation rule explicitly added to Paper-22 conclusion language.

### Failed Attempt / Reversal (Mandatory Trace)

None.

### Persistent Artifact Evidence Paths

- `experiments/papers/22-NormalFormSparkWitness-GapAndPlan.md`
- `experiments/papers/22A-NormalFormSparkWitness-ImplementationChecklist.md`

### Section-12 / 13 Watchlist Check (Applied)

1. Explore-only posture preserved.
2. No runtime split semantics widened.
3. Changes are contract tightening only; no hidden promotion semantics.
4. Trace ordering preserved (`S110` appended after `S109`).

### Branch State Lock

1. Timestamp: `2026-03-13`.
2. Documentation anti-drift hardening session.
3. No destructive VCS operations performed.

### Next Session Entry Point

Open E-019 proposal using authoritative fitting-surface lock + non-override + failure taxonomy as required section-2 validation terms.

# Paper-21E Closing Summary

## Scope and objective

Paper-21E was the explore-only parameter-search and sweep campaign for `v21`, designed to identify parameter regions with:

* informative **dt-collapse phenomenology**,
* meaningful **spark-sensitive response**,
* stronger **Level-A observability**,
* stronger **Level-B effective-split support**,

while remaining strictly outside claim-lane semantics and formal split certification.

The campaign did **not** attempt to prove split occurrence. Its purpose was to map, validate, and interpret promising and boundary regimes under a locked `v21` explore-only surface.

## Locked campaign posture

Throughout 21E, the following were kept fixed:

* simulator family: `v21`
* authoritative dt source: `post_core_pre_closure.dt`
* locked homeostat envelope and cadence
* fixed baseline windows for `cell1` and `cell4`
* explore-only semantics
* no Level-C certification
* no claim-lane activation
* no silent widening of split semantics

This made the campaign a controlled phenomenology-and-adjudication study, not an implementation of split.

---

## Main execution arc

### 1. Baseline re-anchor and contract lock

The campaign began by sealing the execution contract and re-anchoring deterministic baseline packets for `cell1` and `cell4`.

This established that:

* locked dt-drop behavior was reproducible,
* Route-B evaluability and local-window stability were available on real `v21` packets,
* Stage-A minimum artifacts and deterministic projections were valid.

This was the operational foundation for all later sweeps.

### 2. Stage-A coarse sweep

The initial 3x3 sweeps over:

* `spark_proxy_direct_force_scale`
* `spark_threshold_base`

showed a clear result:

* **force-scale was the active separator**
* **threshold-base was mostly flat** at the sweep resolution used

Across both `cell1` and `cell4`, the main separation did not come from threshold-base. The effect appeared primarily along the force-scale axis.

Cross-cell nuance mattered:

* `cell1` showed force-scale effects in both **dip timing and dip magnitude**
* `cell4` showed force-scale effects mainly in **dip magnitude**, with stable dip timing

This was the first strong sign that the interesting regime structure existed, but did not align equally across all knobs.

### 3. Stage-B confirmation and replay

The promoted Stage-A regions were then subjected to:

* full Stage-B dossier construction,
* bounded P19 comparator support,
* replay determinism,
* consumer compatibility replay.

The result was strong:

* the promoted region family remained **Stage-B coherent**
* it remained **replay-stable**
* it remained **consumer-compatible**
* the main promoted regions survived increasingly strict filters without collapsing

This established a credible **stable candidate regime family** under explore-only semantics.

### 4. Stage-C softness / slope refinement

The next refinement layer held threshold-base fixed and explored:

* `spark_softness`
* `spark_threshold_closure_slope`

This revealed the next major structural result:

* **softness became the key local boundary axis**
* **closure_slope modulated but did not dominate**
* the original anchor softness band (`0.08`) behaved near-baseline
* lower and higher softness values produced clearer deviations

This produced a local boundary map rather than just a stronger optimum.

### 5. Local boundary refinement

A finer local refinement around the softness boundary showed:

* ambiguity concentrated strongly at **low softness**
* `ss0p05` was fully ambiguous across the local map
* `ss0p06` was partially ambiguous
* `ss0p07` and `ss0p08` were stable
* no true unstable pocket was found at that stage

At that point the picture was:

* there was a stable promising regime,
* there was a low-softness interpretability boundary,
* and the boundary was localized and structured.

### 6. Candidate-regime reporting and replay-gate follow-up

The campaign then assembled a conservative candidate report.

This separated:

* **candidate region set** (explore-only),
* **non-candidate region set**,
* **unresolved low-softness replay-gated rows**.

A dedicated replay-gate follow-up then showed that the unresolved low-softness subset:

* was **replay-deterministic**
* but **consumer-incompatible**
* and therefore resolved not into stable/ambiguous support, but into **unstable** under the locked replay-gate semantics

This was a major clarification:

the low-softness boundary was not just uncertain; under replay-gate evaluation it became a **fail-closed excluded subset**.

---

## Major scientific/phenomenological findings

## 1. Two different regime types were found

The campaign ultimately identified two distinct observational regimes.

### A. Route-B-legible split-support regime

This regime is characterized by:

* visible dt-collapse in locked windows,
* clean Route-B support,
* local-window stability,
* Stage-B coherence,
* replay robustness,
* consumer compatibility.

This is the regime captured by the main promoted/candidate family.

### B. Interface-replacement boundary regime

The low-softness unstable subset did **not** look like random failure.

Instead, it showed a systematic replacement pattern:

* dt-collapse visibility disappeared in the locked window,
* interface concentration remained persistently high,
* high interface occupancy saturated,
* the regime remained structured and replay-stable,
* but failed current Route-B / local-window / consumer admissibility.

This led to a sharper interpretation:

the unstable low-softness subset is best understood as an **interface-replacement boundary regime** — plausibly split-adjacent in a phenomenological sense, but excluded by the current adjudication logic.

This distinction became one of the most important outcomes of the campaign.

## 2. Current split support in `v21` is report-layer only

A crucial clarification emerged:

* `v21` contains **no runtime split event operator**
* `split_semantics` is locked to `"none"`
* split-like adjudication occurs only in the Level-B reporting layer

The current effective-split candidate logic requires:

* Route-B support,
* window support,
* identity support,

and fail-closes to front-instability-only style outcomes when those conditions are missing.

This means that the current code is explicitly tuned to accept only **Route-B-legible effective split support**, not all split-adjacent boundary phenomena.

## 3. The unstable regime is probably not noise

The videos and later quantitative comparison supported the user’s earlier intuition:

* in unstable low-softness rows, the spark/interface boundary visibly migrates inward,
* the boundary is no longer confined to the outer shell,
* the system appears to enter an interiorized, split-adjacent surface,
* but that surface is not legible to the current Route-B/local-window adjudication rules.

So the campaign did **not** prove split, but it did identify a plausible **interior-boundary transition regime** that the current policy intentionally excludes.

---

## Instrumentation and semantic hardening outcomes

The later post-sweep work added critical infrastructure.

### 1. New topology witness surface

A two-phase instrumentation extension introduced per-step topology witnesses such as:

* interface fraction / occupancy
* component count
* largest component fraction
* neck width
* pinch score
* split-block flags and reason-code taxonomy

This was done without mutating adjudication policy.

### 2. Topology adds mechanistic context

Analysis of the new witness surface showed:

* legacy gates are binary and saturated,
* topology witnesses provide continuous descriptors,
* topology does not replace the old gate,
* but it explains the difference between regimes more mechanistically.

### 3. Directional consistency was confirmed

A later report-only interpretation pass showed that the topology features move in a directionally consistent way across both cells.

A compact explanatory bundle was identified:

* `spark_neck_width_px_mean`
* `spark_component_count_mean`
* `spark_pinch_score_mean`

with:

* `spark_largest_component_fraction_mean`

as a useful control.

This was the first moment where the new witness surface became compact enough to support a future semantic design step.

### 4. Shadow semantic partition was defined and validated

A non-gating shadow semantic layer was then introduced and tested.

It defined three explore-only labels:

* `routeb_legible_split_support`
* `interface_replacement_split_adjacent`
* `blocked_split_adjacent`

This shadow partition:

* preserved the stable candidate regime,
* isolated the interface-replacement regime,
* did not blur boundaries,
* remained fail-closed on partial evidence,
* and survived a broader mixed-evidence validation pass.

This is the strongest result that justifies future `v22` work.

---

## Final P21E conclusions

Paper-21E successfully completed its explore-only mission.

It established that:

1. `v21` contains a replay-stable, consumer-compatible **Route-B-legible candidate regime family**.
2. The dominant coarse active axis is **force-scale**.
3. The dominant local boundary axis is **softness**.
4. `threshold_base` is mostly flat in the explored regime.
5. `closure_slope` modulates but does not dominate the local boundary.
6. A low-softness **interface-replacement boundary regime** exists and is structured, replay-stable, but fail-closed under current adjudication semantics.
7. New topology witnesses provide mechanistic context beyond the saturated binary legacy gates.
8. A compact and directionally consistent witness bundle now exists for future semantic design.
9. A shadow semantic partition can cleanly distinguish:

   * Route-B-legible support,
   * interface-replacement split-adjacent behavior,
   * blocked split-adjacent cases.
10. Formal split certification remains **not available**.

The campaign therefore closes with a stronger understanding of both:

* the best-supported stable split-proxy regime under current rules,
* and the excluded split-adjacent boundary regime that may motivate future semantic extensions.

---

# Paper-21 General Closing Summary

Paper 21, taken broadly, now supports the following picture.

## 1. `v21` is a disciplined explore-only bridge

Paper 21 did not turn split into a runtime mechanic.
Instead, it built a disciplined, guarded environment for exploring split-adjacent phenomenology.

Its major contribution is not “split achieved,” but:

* the construction of a trustworthy explore lane,
* the separation of claim-lane and explore-lane semantics,
* the creation of increasingly rich observability and adjudication surfaces.

## 2. Split-support in `v21` is proxy/report-based, not runtime-executed

The current family supports:

* spark-sensitive diagnostics,
* Level-A observability,
* Level-B effective-split support,
* replay and consumer validation,
* fail-closed exclusion of inadmissible regimes.

That means Paper 21 built the **measurement and adjudication scaffolding** around split-adjacent behavior, rather than implementing split itself.

## 3. Two phenomenologies now coexist

Paper 21 now distinguishes:

### Route-B-legible effective split support

The clean, stable, admissible regime.

### Interface-replacement split-adjacent regime

The inward-boundary, high-interface regime that appears meaningful but is excluded by the present adjudication rules.

This is likely the most important conceptual outcome of the full Paper-21 arc.

## 4. The next step is not immediate split code, but semantic extension

The work completed so far is enough to justify a future **diagnostic-only `v22` branch**, provided it remains:

* explore-only,
* non-gating,
* non-state-mutating at first.

What is now justified is a semantic/report-layer extension, not yet a runtime split operator.

---

# Short final statement

Paper-21E closes with a stable Route-B-legible candidate regime, a clearly mapped low-softness interface-replacement boundary regime, a new topology witness surface, and a validated shadow semantic partition that cleanly separates these behaviors without changing claim-lane or split-runtime semantics. Paper 21 as a whole therefore succeeds as an explore-only framework for identifying, validating, and interpreting split-adjacent phenomenology, while also clarifying the exact limits of what `v21` can and cannot currently call “split.”
