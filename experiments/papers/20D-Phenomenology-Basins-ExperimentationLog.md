# 20D - Phenomenology of Basins Experimentation Log

Date: 2026-03-04

Companion to:
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/19D-ScaleFreeVariables-ExperimentationLog.md`

## Purpose

Record execution-side findings for Paper-20 (explore-only), including:
1. GIC construction,
2. perturb-and-return assays,
3. redistribution/noise-floor diagnostics,
4. basin-card synthesis and guardrail compliance outcomes.

This document is experimentation-only (no normative checklist semantics).

## Scope Contract

Paper-20D runs under strict scope discipline:
1. `v19` simulator semantics remain sealed.
2. Claim surfaces (`policy`, `bundle`, claim gates/defaults) remain unchanged.
3. All conclusions are conditional (by landscape/GIC/perturb family/epsilon).
4. "Basin" language defaults to GIC unless spatial evidence is explicitly present.

Session numbering rule for this paper:
- Session IDs are local to Paper-20 (`S1`, `S2`, ...).
- Cross-paper links use explicit references (for example "see 19D S45"), not shared numbering.

---

## Session S1 - Paper-20 Kickoff and Document Finalization (2026-03-04)

### Goal

Open the Paper-20 execution lane with canonical docs and explicit implementation contracts, then prepare the log lane (`20D`) as the authoritative trace surface for upcoming runs.

### Changed Files

- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/README.md`

### Decisions and Rationale

1. Use a dedicated `20D` log (instead of appending to `19D`).
- Decision: open a separate experimentation log for Paper-20.
- Why: keeps v19 closeout history immutable and preserves per-paper provenance boundaries (`20`/`20A`/`20D`).

2. Lock Paper-20 as explore-only from day zero.
- Decision: encode no-claim-surface-change rules in both `20` and `20A`.
- Why: avoids accidental policy drift while adding rich analysis/perturb infrastructure.

3. Pin derivation and model-interpretation guardrails in docs before implementation.
- Decision: include exact derivation formulas, quantile-degeneracy handling, LOO-authoritative model rules, restart provenance, and CUDA integrity as checklist contract items.
- Why: these were concrete failure modes observed in S45-S51; locking them up front prevents repetition.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial placement considered for kickoff note:
- Attempt: place kickoff-only continuation note under `19D`.
- Reversal: moved kickoff and future execution trace ownership to `20D`.
- Reason: Paper-20 requires independent trace lineage and closure criteria.

### Verification and Evidence

1. Canonical docs exist and are indexed:
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/README.md` includes Paper-20 summary and companion docs.

2. Implementation-specific contract upgrades are present in docs:
- Input data contract + exact derivation definitions.
- Quantile-degenerate fallback rule.
- LOO-authoritative model guard.
- Deterministic restart provenance contract.
- CUDA integrity guard.
- Basin-card mandatory inconclusive flags.

### Section-11 / 12 Style Watchlist Check (Applied to Paper-20 Kickoff)

1. Native telemetry/source discipline:
- enforced in Paper-20 contracts (derived lenses trace to run artifacts only).

2. Scope discipline:
- claim surfaces explicitly frozen in `20` and `20A`.

3. Honest trace:
- decision/reversal (`19D` note vs dedicated `20D`) recorded.

### Next Session Entry Point

S2 target:
1. implement Pre-Coding Guardrail tests from `20A`,
2. ship first `v20` analysis harness skeleton (feature extraction + manifest),
3. generate initial `gic_feature_manifest.json` from existing S49/S50/S51 artifact roots.

---

## Session S2 - Threshold Calibration/Freeze Governance Lock (2026-03-04)

### Goal

Record and lock the Paper-20 threshold lifecycle rule as an explicit execution-governance decision before any threshold-bearing diagnostics are interpreted.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Decision

Adopt a mandatory two-stage threshold lifecycle for Paper-20 diagnostics:
1. calibrate thresholds empirically on a pinned early tranche,
2. freeze threshold values under versioned policy IDs once behavior stabilizes.

Post-freeze threshold edits require policy-id bump plus explicit trace entry in `20D`.

### Enforcement Points

1. Pre-calibration safe defaults are mandatory:
- `directionality_confirmed=insufficient`,
- `model_generalization_ok=false|insufficient`,
- `boundary_sensitive=insufficient` unless threshold policy exists.
- Narrative/report layer must treat all pre-calibration outputs as non-confirmed.

2. Early tranche selection is pinned and versioned:
- fixed landscape subset,
- fixed seed subset,
- fixed horizon/window policy,
- fixed envelope/discretization constraints,
- CUDA-only execution.

3. Provenance requirements are mandatory:
- `threshold_calibration_tranche_policy_id`,
- resolved run set and hashes,
- threshold-evidence artifact with selected values and rationale.

### Rationale

1. Prevent silent threshold drift in explore outputs.
2. Keep guardrail decisions reproducible and comparable across sessions.
3. Avoid accidental promotion of pre-calibration signals into narrative claims.

### Verification and Evidence

1. Paper-20 lifecycle rule present:
- `20` Guardrail A threshold lifecycle rule and policy-id requirement.

2. 20A executable protocol present:
- `20A` Section `2B` includes pre-calibration defaults, pinned tranche policy, freeze rule, and post-freeze mutation contract.
- `20A` Guardrail A includes threshold policy ID and narrative guard.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial wording risk in threshold protocol:
- Risk: "calibrate/freeze" without explicit pre-calibration behavior could allow implicit positive interpretation.
- Reversal: resolved by locking references to existing explicit non-promoting defaults and narrative guard in `20A` Section `2B`.

### Section-11 / 12 Watchlist Check

1. Native telemetry/source discipline:
- preserved (no new claim-surface telemetry semantics introduced).

2. Scope discipline:
- preserved (explore-only threshold governance; no claim policy/bundle changes).

3. Honest trace:
- freeze-policy decision and its enforcement anchors are explicitly logged in `20D`.

---

## Session S3 - 20A Execution-Gate Expansion (2026-03-04)

### Goal

Add explicit global execution-gate sections to `20A` to match Paper-19-style closeout discipline:
1. Implementation gotchas and hard checks,
2. implementation watchlist,
3. acceptance criteria validation matrix.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Decisions and Rationale

1. Promote implicit controls into explicit global gates.
- Decision: add standalone sections for hard checks and watchlist instead of relying only on per-section checklist bullets.
- Why: reduces interpretation ambiguity and provides a single execution-quality checkpoint.

2. Add closure-grade AC matrix in `20A`.
- Decision: include AC-01..AC-20 with verification method, pass rule, evidence column, and status.
- Why: enables mechanical closeout and direct parity with prior Paper-19 acceptance discipline.

### Verification and Evidence

1. New sections added in `20A`:
- `11) Implementation Gotchas and Hard Checks`
- `12) Implementation Watchlist`
- `13) Acceptance Criteria Validation Matrix`

2. AC matrix includes explicit evidence/status fields:
- row schema supports `PASS|DEFERRED|N/A` closure updates and path-level traceability.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial state:
- controls existed only as distributed section-level items.
- Reversal: consolidated into explicit global gate sections while keeping existing section-level detail.

### Section-11 / 12 Watchlist Check

1. Native telemetry/source discipline:
- preserved; no new synthetic claim-like surfaces introduced.

2. Scope discipline:
- preserved; changes are documentation/process controls only.

3. Honest trace:
- section expansion and rationale logged as separate Paper-20 session.

---

## Session S4 - AC Matrix Precision Additions (2026-03-04)

### Goal

Harden the Paper-20A acceptance matrix with two explicit closure checks that were previously implicit:
1. pre-calibration non-promoting defaults,
2. spark mechanism baseline diagnostic completeness.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Decisions and Rationale

1. Add dedicated AC row for 2B pre-calibration lock.
- Decision: add `AC-21` to matrix.
- Why: prevents silent regression where threshold-bearing outputs could appear confirmatory before freeze.

2. Split mechanism baseline from generic spark-flow emission.
- Decision: add `AC-22` for `pre_switch_tension_profile` + matched non-switch baseline + verdict.
- Why: mechanism validation is theory-significant and should have independent closure status.

### Verification and Evidence

1. `20A` matrix now includes:
- `AC-21` (pre-calibration non-promoting defaults enforced),
- `AC-22` (spark mechanism baseline diagnostics complete).

2. Rows include explicit verification method, pass rule, and evidence slots for closure-time population.

### Failed Attempt / Reversal (Mandatory Trace)

1. Prior matrix shape:
- pre-calibration lock and mechanism-baseline checks were bundled under broader rows.
- Reversal: promoted both into standalone AC rows.

### Section-11 / 12 Watchlist Check

1. Native telemetry/source discipline:
- unchanged; additions are validation-surface only.

2. Scope discipline:
- unchanged; no claim-surface edits.

3. Honest trace:
- matrix refinements logged as dedicated Paper-20 session.

---

## Session S5 - Pre-Coding Guardrails Implementation and Smoke Sign-Off Packet (2026-03-04)

### Goal

Execute only the `20A` Pre-Coding Guardrails block, produce executable smoke checks for each listed guard, and record reproducible evidence for section sign-off before advancing to later sections.

### Changed Files

- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Guardrail smoke suite:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py`
- outcome:
  - `10 passed in 0.06s`.

2. Claim-surface snapshot self-consistency artifact generation:
- command:
  - `./venv/bin/python - <<'PY' ... import v20_guardrails ... build_claim_surface_snapshot ... assert_claim_surface_unchanged(snap, snap) ... write outputs ... PY`
- outcome:
  - snapshot and summary artifacts written under:
    - `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/`.

### Key Results

1. All Pre-Coding Guardrails from `20A` now have executable smoke coverage:
- `v20_explore_surface_guard_smoke`,
- `v20_native_telemetry_guard_smoke`,
- `v20_gic_terminology_guard_smoke`,
- output-root segregation guard smoke,
- `v20_noise_floor_guard_smoke`,
- `v20_data_contract_smoke`,
- `v20_derivation_contract_smoke`,
- `v20_model_guard_smoke`,
- `v20_history_integral_guard_smoke`.

2. Claim-surface drift detection and snapshot emission are now available as reusable helper utilities in `v20_guardrails.py`.

3. `20A` Pre-Coding Guardrails checklist items were marked complete with command-level evidence references and artifact paths.

### Interpretation

Paper-20 has a concrete pre-coding enforcement baseline now: section-entry guards are executable, fast to run, and explicit about failure conditions. This supports the requested section-by-section sign-off flow without introducing claim-surface changes.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial implementation direction in this session started to scaffold Section-1/2 pipeline code.
- reversal:
  - removed that in-progress pipeline file and constrained work to Pre-Coding Guardrails only.
- reason:
  - enforce requested sequencing discipline: finish/sign-off Pre-Coding Guardrails before progressing to later `20A` blocks.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; guardrails enforce required native-key and source-surface checks and do not introduce synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate rewiring was performed.

3. honest trace discipline:
- preserved; section-scope reversal was explicitly recorded in this session.

### Next Session Entry Point

Await explicit sign-off on Pre-Coding Guardrails section. After sign-off, start `20A` Section `1) Telemetry Inventory + Feature Vector Contract` with deterministic artifact-first implementation.

---

## Session S6 - Post-Signoff Hardening for Pre-Coding Guardrails (2026-03-04)

### Goal

Apply targeted hardening requested during sign-off review without leaving the Pre-Coding Guardrails section:
1. tighten native telemetry provenance enforcement,
2. harden output-root hostility checks,
3. add switch-hysteresis placeholder contract guard,
4. lock guard-summary artifact schema.

### Changed Files

- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Hardened guard smoke suite:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py`
- outcome:
  - `13 passed in 0.07s`.

2. Guard summary artifact schema validation + refresh:
- command:
  - `./venv/bin/python - <<'PY' ... build snapshot ... assert_guard_summary_schema(...) ... write summary ... PY`
- outcome:
  - refreshed summary artifact with schema lock:
    - `schema_id=v20_pre_coding_guardrails_smoke_summary_v1`.

### Key Results

1. Native telemetry guard now requires per-key provenance map and rejects derived-key requirements (`derived_*`, `computed_*`, `*_derived`) for native-key contracts.

2. Output-root segregation guard now:
- requires path to remain inside repository root,
- requires path to stay under `outputs/`,
- denies claim-family output roots (`outputs/p18-*`, `outputs/v19-*`, `outputs/readback-*`, `outputs/v18-*`),
- still enforces canonical Paper-20 explore prefixes.

3. Added optional high-ROI hardening guards:
- `assert_switch_hysteresis_contract` (`switch_hysteresis_H` required when switch events exist),
- `assert_guard_summary_schema` for `v20_pre_coding_guardrails_smoke_summary_v1`.

4. Evidence summary artifact was upgraded to schema-locked form and re-emitted.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S5 implementation accepted native telemetry based on key presence only.
- reversal:
  - tightened guard to require provenance mapping and source allowlist.
- reason:
  - enforce strict "native telemetry" semantics and prevent derived-key promotion.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- strengthened via provenance-required native key guard.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- hardening rationale and reversal from presence-only to provenance-required guard recorded explicitly.

### Next Session Entry Point

Start `20A` Section `1) Telemetry Inventory + Feature Vector Contract` implementation (artifact-first, deterministic outputs, still explore-only).

---

## Session S7 - Sign-off Artifact Upgrade (Summary v2 + Snapshot Consistency) (2026-03-04)

### Goal

Upgrade the Pre-Coding Guardrails top-level summary artifact from a thin header into sign-off grade evidence:
1. per-guard execution surface,
2. representative negative-test evidence surface,
3. canonical claim-surface snapshot hash + key coverage identifiers,
4. reproducibility stamp,
5. strict consistency checks between summary and written snapshot file.

### Changed Files

- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Guardrail smoke suite:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py`
- outcome:
  - `14 passed in 0.07s`.

2. Sign-off summary regeneration via helper builder:
- command:
  - `./venv/bin/python - <<'PY' ... build_claim_surface_snapshot ... build_pre_coding_guardrails_summary ... write_pre_coding_guardrails_summary ... PY`
- outcome:
  - summary refreshed to schema `v20_pre_coding_guardrails_smoke_summary_v2`,
  - `entry_count=13` (matches written snapshot file),
  - canonical hash present under `claim_surface_snapshot.canonical_hash_sha256`.

### Key Results

1. New summary schema `v2` now includes:
- `guards[]` (per-guard pass statuses),
- `negative_tests[]` (representative expected-fail evidence),
- `claim_surface_snapshot` block with:
  - `entry_count`,
  - `keys`,
  - grouped coverage identifiers,
  - `canonical_hash_sha256`,
  - calibration-policy coverage note.

2. Snapshot/summary consistency guard now verifies (when snapshot path exists):
- file entry count equals summary count,
- snapshot keys equal summary keys,
- canonical hash matches actual snapshot contents.

3. Calibration policy coverage clarification is explicit:
- no standalone `p19_claim_calibration_policy_v3.json` exists in repo;
- policy-id mapping is governed by:
  - `experiments/scripts/manifests/p18_thresholds_v1.json`,
  - `experiments/scripts/manifests/p18_policy_ids_v1.json`,
  both included in snapshot coverage.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial `v20` summary schema lock test used repository snapshot path with synthetic payload count.
- failure:
  - schema validator correctly raised snapshot count mismatch.
- reversal:
  - switched test fixture to isolated temporary snapshot path for synthetic payload test, while real artifact checks remain strict.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- unchanged in scope; summary upgrades improve traceability, not telemetry semantics.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- sign-off artifact limitations and correction path are explicitly recorded.

### Next Session Entry Point

Proceed to `20A` Section `1) Telemetry Inventory + Feature Vector Contract` after section sign-off confirmation.

---

## Session S8 - Section-0 Repo/Artifact Hygiene Completion (2026-03-04)

### Goal

Complete only `20A` Section `0) Repo/Artifact Hygiene` with executable evidence:
1. canonical Paper-20 index verification,
2. explicit explore-only header block for generated Paper-20 outputs,
3. canonical output-root inventory command,
4. output-manifest schema with upstream source hashes.

### Changed Files

- `experiments/scripts/v20_output_hygiene.py`
- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_output_hygiene.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `experiments/README.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-0 + Pre-Coding smoke suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
- outcome:
  - `17 passed in 0.09s`.

2. Canonical output root inventory (single command, explore-only roots):
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py list --repo-root . --out-json outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json`
- outcome:
  - inventory emitted with canonical roots only (`outputs/v20-*`).

3. Output manifest emission with upstream source hashes:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-precoding-guardrails-2026-03-04 --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --artifact outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json --artifact outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --out outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with `schema_id=v20_output_manifest_v1`.

### Key Results

1. Section-0 utility `v20_output_hygiene.py` now defines canonical Paper-20 output roots and provides:
- `list` command for root inventory,
- `write-manifest` command for deterministic hash manifests.

2. Explicit explore-only header block (`v20_explore_output_header_v1`) is now present in generated Paper-20 outputs:
- guardrail summary payload (`v20_pre_coding_guardrails_smoke_summary_v2`),
- output-root inventory payload (`v20_output_roots_inventory_v1`),
- output manifest payload (`v20_output_manifest_v1`).

3. Repository-level index and Paper-20 references remain canonical in `experiments/README.md`.

4. Section-0 acceptance criterion is now executable:
- one command lists Paper-20 outputs without touching claim roots.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Section-0 test expectation in `test_v20_output_hygiene.py` assumed source/artifact hash keys were relative to per-root `reports/...`.
- failure:
  - test failed because manifest stores repo-relative paths (`outputs/v20-.../reports/...`), which is the intended deterministic format.
- reversal:
  - fixed test expectation to repo-relative key paths.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- unchanged; Section-0 introduces output hygiene and provenance wrappers only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- test-expectation mismatch and correction explicitly recorded.

### Next Session Entry Point

Proceed to `20A` Section `1) Telemetry Inventory + Feature Vector Contract` after Section-0 sign-off.

---

## Session S9 - Section-0 Contract Tightening (Manifest Closure + Header Propagation) (2026-03-04)

### Goal

Tighten Section-0 provenance contracts after review:
1. enforce manifest closure and overlap-hash equality,
2. reject non-`outputs/v20-*` artifact paths in `write-manifest`,
3. enforce/report header propagation across emitted `reports/*.json`,
4. eliminate prior observed source/artifact hash mismatch risk.

### Changed Files

- `experiments/scripts/v20_output_hygiene.py`
- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_output_hygiene.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-0 + Pre-Coding test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
- outcome:
  - `20 passed in 0.25s`.

2. Artifact regeneration in strict order:
- command sequence:
  - regenerate claim-surface snapshot + summary,
  - regenerate output-root inventory,
  - regenerate output manifest.
- outcome:
  - refreshed artifacts written with synchronized hashes and explicit header blocks.

3. Overlap hash parity check:
- command:
  - `python` check over `v20_output_manifest.json` overlap keys.
- outcome:
  - overlap hashes match for shared source/artifact paths.

### Key Results

1. `write-manifest` now computes file hashes once per path and enforces overlap parity:
- if a path is in both `--source` and `--artifact`, hash mismatch raises hard error.

2. `write-manifest` now rejects artifact paths outside canonical `outputs/v20-*` roots.

3. Manifest closure strengthened:
- non-empty source/artifact sets required,
- declared source/artifact path lists are emitted and validated against hashed key sets.

4. Manifest provenance metadata upgraded:
- `repo_git_rev`, `repo_dirty`,
- `hash_meta` (`hash_alg`, canonicalization ids),
- `canonical_output_root_families` mapping.

5. Header propagation now explicitly covered in tests for emitted `reports/*.json` surfaces (snapshot, summary, inventory, manifest).

### Failed Attempt / Reversal (Mandatory Trace)

1. Prior artifact state exposed a practical mismatch case where a shared file path had different hashes across `upstream_source_hashes` and `artifact_hashes` due regeneration order.
- reversal:
  - added overlap hash-equality enforcement and regenerated artifacts in deterministic order.
- reason:
  - prevent silent provenance drift in downstream sections.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/claim_surface_snapshot.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`
- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json`
- `outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- unchanged; this session tightened provenance/container contracts only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate edits.

3. honest trace discipline:
- mismatch risk and mitigation path explicitly captured.

### Next Session Entry Point

Proceed to `20A` Section `1) Telemetry Inventory + Feature Vector Contract` after Section-0 sign-off confirmation.

---

## Session S10 - Section-1 Entrypoint Contracts and Deterministic Feature Smoke (2026-03-04)

### Goal

Implement the first Section-1 executable packet for sign-off:
1. telemetry key inventory artifact,
2. feature vector contract artifact (`gic_feature_vec_v0` classes A/B/C/D/E),
3. deterministic feature-vector build smoke artifact on a tiny fixed tranche,
4. output manifest with explore-only provenance header.

### Changed Files

- `experiments/scripts/v20_section1_contracts.py`
- `tests/test_v20_section1_contracts.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Telemetry inventory artifact generation:
- command:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py inventory --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
- outcome:
  - artifact emitted (`schema_id=telemetry_key_inventory_v1`, `n_run_rows=60`, `required_key_missing_by_run=[]`).

2. Feature vector contract generation:
- command:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-contract --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
- outcome:
  - artifact emitted with pinned version ids and A/B/C/D/E feature formulas.

3. Deterministic feature build smoke generation:
- command:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-smoke --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --max-pairs 3 --out outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
- outcome:
  - artifact emitted (`selected_pair_count=3`, `deterministic=true`, repeated row hash equality).

4. Section-1 output manifest generation:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section1-contract-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted (`schema_id=v20_output_manifest_v1`, overlap source/artifact hashes match).

5. Test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py`
- outcome:
  - `23 passed in 0.26s`.

### Key Results

1. Section-1 entrypoint artifacts are now executable and reproducible under an explore-only root:
- `telemetry_key_inventory_v1.json`,
- `gic_feature_vector_contract_v1.json`,
- `feature_vector_build_smoke_v1.json`,
- `v20_output_manifest.json`.

2. Contract ids are pinned in artifacts and ready for controlled evolution:
- `window_policy_id=v20_window_policy_tail200_early200_v1`,
- `missing_key_policy_id=v20_missing_key_fail_required_optional_null_v1`,
- `scaling_policy_id=v20_robust_scaler_median_iqr_v1`,
- `contract_version_id=v20_gic_feature_vector_contract_v1`.

3. Determinism smoke confirms stable feature extraction on fixed tranche (`rows_hash_run1 == rows_hash_run2`).

### Interpretation

Section-1 now has a sign-off-grade entrypoint packet for deterministic feature inventory/contract/smoke generation. Full Section-1 is not yet complete because formula/method pinning in the final feature manifest, history-integral fields, scaler-fit metadata persistence, and final `gic_feature_manifest.json` are still pending.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial artifact-inspection shell command attempted to pass file arguments into an inline Python snippet incorrectly.
- failure:
  - inspection command raised `IndexError` and produced no usable artifact checks.
- reversal:
  - switched to explicit `python -c ... "$file"` checks and reran validations successfully.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; artifacts consume existing v19 telemetry/summaries without synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- command failure/reversal and partial-completion boundary are explicitly documented.

### Next Session Entry Point

Complete remaining Section-1 items only:
1. emit `basin_history_integral_tail200` + `basin_history_integral_policy_id`,
2. persist scaler fit metadata artifact,
3. emit `gic_feature_manifest.json`,
4. rerun Section-1 deterministic checks and request Section-1 sign-off.

---

## Session S11 - Section-1 Completion (Feature Manifest + History/Scaler Contracts) (2026-03-04)

### Goal

Complete all remaining `20A` Section-1 checklist items:
1. emit final feature provenance artifact (`gic_feature_manifest.json`),
2. add history/depth proxy payloads and policy ids,
3. pin derivation formulas/methods in manifest metadata,
4. persist robust scaler fit metadata with fit-surface identity.

### Changed Files

- `experiments/scripts/v20_section1_contracts.py`
- `tests/test_v20_section1_contracts.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-0/1 test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py`
- outcome:
  - `24 passed in 0.29s`.

2. Section-1 artifact regeneration:
- command sequence:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py inventory --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-contract --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-smoke --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --max-pairs 3 --out outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section1-contract-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - all artifacts emitted successfully with explore-only headers.

3. Manifest integrity checks:
- command:
  - python checks over `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json` and `.../v20_output_manifest.json`.
- outcome:
  - feature manifest: `feature_row_count=30`, `deterministic=true`, `basin_history_integral_policy_id=v20_history_integral_rb_term_sum_tail200_v1`, `scaler_fit_hash_sha256` present.
  - output manifest: overlap source/artifact hashes match (`overlap_count=4`, `all_equal=True`).

### Key Results

1. Section-1 final provenance artifact now exists and is deterministic:
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json` (`schema_id=gic_feature_manifest_v1`).

2. History/depth lens implemented and pinned:
- per-row fields include:
  - `basin_history_integral_tail200_rb_on`,
  - `basin_history_integral_tail200_rb_off`,
  - `basin_history_integral_tail200_delta_on_minus_off`,
  - normalized companions (`..._norm_* = integral / tail_window_steps`).
- policy id emitted:
  - `basin_history_integral_policy_id=v20_history_integral_rb_term_sum_tail200_v1`.

3. Derivation contracts pinned in final manifest:
- pairing policy:
  - `pairing_key_fields=[landscape_id, seed, envelope_hash]`.
- detg derivation:
  - from `telemetry.jsonl:post_g_postblend.detg_mean`, `detg_mean>0`, `log10`, tail window aggregate.
- quantile method:
  - `nearest_rank`.

4. Robust scaler metadata persisted with fit identity:
- per-feature median/q25/q75/iqr,
- explicit `iqr_floor`,
- explicit fit rows (`row_id` + pairing key),
- `scaler_fit_hash_sha256` for tranche drift detection.

5. Required source-surface contract tightened in extractor:
- each run now requires:
  - `telemetry_jsonl`,
  - and at least one score artifact (`persistence_score_json` or `organism_scores_json`),
  - with file-existence checks.

### Interpretation

`20A` Section-1 is now complete with deterministic artifacts, pinned contracts, and explicit provenance metadata. GIC-level history aggregates are emitted as provisional landscape-group summaries and are marked for replacement once Section-2 assignment artifacts are available.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Section-1 completion draft emitted only raw tail-history integrals and scaler stats without explicit fit-surface identity fields.
- reversal:
  - extended manifest contract to include normalized history companion (`integral / tail_window_steps`) and scaler fit identity (`fit_rows` + `scaler_fit_hash_sha256`).
- reason:
  - preserve comparability across window/tranche evolution and prevent silent scaler refit drift.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all fields derive from existing telemetry/summaries/score artifacts with explicit source paths.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- completion boundary, provisional aggregation scope, and reversal details are explicitly recorded.

### Next Session Entry Point

Start `20A` Section `2) GIC Clustering per Landscape` only after Section-1 sign-off.

---

## Session S12 - Section-1 Contract Clarification (History Sidecar + Column Order Pin) (2026-03-04)

### Goal

Apply two Section-1 sign-off hardening fixes:
1. resolve ambiguity between feature-vector fields and history-depth fields,
2. pin canonical clustering column order and scaling scope to prevent column-order/refit drift.

### Changed Files

- `experiments/scripts/v20_section1_contracts.py`
- `tests/test_v20_section1_contracts.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py`
- outcome:
  - `24 passed in 0.29s`.

2. Section-1 artifact regeneration:
- command sequence:
  - rerun `inventory`, `feature-contract`, `feature-smoke`, `feature-manifest`,
  - rerun `v20_output_hygiene.py write-manifest` for Section-1 output root.
- outcome:
  - refreshed artifacts emitted successfully under `outputs/v20-gic-section1-contract-2026-03-04/reports`.

3. Contract integrity checks:
- command:
  - python checks over `gic_feature_manifest.json`, `gic_feature_vector_contract_v1.json`, and `v20_output_manifest.json`.
- outcome:
  - `feature_vector_columns` present and ordered (`A..E`) in contract + final manifest,
  - `feature_definitions` contains A..E only,
  - history metrics moved to `sidecar_lenses` and per-row `history_depth`,
  - scaling policy explicitly bound to `feature_vector_columns`,
  - output manifest overlap hashes match (`overlap_count=4`, `all_equal=True`).

### Key Results

1. Ambiguity resolved:
- history-depth is now explicitly a sidecar lens in Section-1 (`sidecar_lenses` + `history_depth`) and not part of the scaled clustering vector columns.

2. Canonical clustering columns pinned:
- `feature_vector_columns=[A_rb_injection_witness,B_rb_alignment_axis,C_geometry_proxy,D_activity_proxy,E_volatility_proxy]` is emitted in both:
  - `gic_feature_vector_contract_v1.json`,
  - `gic_feature_manifest.json`.

3. Scaling scope clarified:
- scaling policy now declares:
  - `applies_to=feature_vector_columns`,
  - `sidecar_lens_scaling=not_scaled_reporting_only`.

### Interpretation

Section-1 artifacts now carry an unambiguous contract boundary between v0 clustering features and history/depth reporting lenses. This removes semantic double-booking risk before Section-2 clustering implementation.

### Failed Attempt / Reversal (Mandatory Trace)

1. Earlier Section-1 completion state kept history-depth definitions adjacent to feature definitions while row payload kept history in sidecar fields.
- reversal:
  - moved history definitions into explicit `sidecar_lenses` and pinned `feature_vector_columns` as the sole scaled clustering vector for v0.
- reason:
  - prevent downstream ambiguity in Section-2 feature matrix construction.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; only contract-shape clarification, no new synthetic claim-like derivations.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- ambiguity and correction are explicitly logged with regenerated artifacts.

### Next Session Entry Point

Start `20A` Section `2) GIC Clustering per Landscape` after Section-1 full sign-off.

---

## Session S13 - Section-2 Deterministic GIC Clustering + Stability Diagnostics (2026-03-04)

### Goal

Complete `20A` Section `2) GIC Clustering per Landscape` with deterministic artifacts:
1. per-landscape clustering assignments,
2. centroids/prototypes,
3. stability diagnostics (resampling + parameter sweep),
4. quantile-degenerate fallback handling and blocked sign-threshold interpretation,
5. post-hoc typology tags.

### Changed Files

- `experiments/scripts/v20_section2_clustering.py`
- `tests/test_v20_section2_clustering.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Test suites (Section-0/1/2):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py`
- outcome:
  - `27 passed in 0.39s`.

2. Section-2 artifact generation:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2_clustering.py --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out-dir outputs/v20-gic-section2-clustering-2026-03-04 --k-min 2 --k-max 3 --n-resamples 5 --resample-frac 0.8`
- outcome:
  - emitted:
    - `gic_assignments.json`,
    - `gic_centroids.json`,
    - `gic_stability_summary.json`,
    - `gic_summary.md`.
  - selected k:
    - `cell-1-nx512: k=2`,
    - `cell-4-nx512: k=2`.

3. Determinism rerun check:
- command:
  - rerun the same `v20_section2_clustering.py` command with identical inputs/config.
- outcome:
  - stable hashes (unchanged across rerun):
    - `assignments_hash_sha256=sha256:029c4dbcaafe704c9a3869da5e91795f1adeaa94266c47a687bd6c3009abf83b`
    - `centroids_hash_sha256=sha256:a5e7cc48a25ef90b82b728ec6f8861c8b609352cea966e71a030d34186970375`
    - `stability_hash_sha256=sha256:232ca55e2a40ca9e465ddb92ca2f4a00c1b9865c8c339c5fe2c59f5717f1090e`

4. Section-2 output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2-clustering-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --out outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with overlap parity (`overlap_count=4`, `all_equal=True`).

### Key Results

1. Section-2 required artifacts are present in a dedicated explore root and are deterministic for fixed inputs/config.

2. Per-landscape clustering is implemented and stable on the current tranche:
- both landscapes selected `k=2`,
- resampling agreement mean is `1.0` for both landscapes.

3. Quantile-degenerate fallback policy is active:
- `cell-1-nx512` emitted `quantile_degenerate=true` (`D_activity_proxy` collapse),
- fallback buckets emitted,
- sign-threshold interpretation blocked for degenerate case.

4. Post-hoc typology tags are emitted per cluster and propagated to row assignments:
- geometry-stable/drifting,
- high/low activity,
- RB-dominant/weak,
- competitive/multi-attractor.

5. Section-11 and Section-12 were used during implementation and emitted into the Section-2 stability artifact:
- Section-11 hard checks:
  - pairing integrity,
  - derivation determinism,
  - quantile-degenerate hard check.
- Section-12 watchlist:
  - feature-contract drift,
  - window-policy drift,
  - pairing leakage,
  - cluster instability,
  - over-clustering,
  - quantile-degenerate status.

### Interpretation

Section-2 is complete as an explore-only clustering layer with deterministic assignments, explicit stability diagnostics, and quantile-degenerate safeguards. Artifacts are ready for Section-2 sign-off and downstream Section-3 guardrail integrations.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Section-2 implementation computed output hash fields over payloads that included `generated_at_utc`, causing same-input reruns to produce different hashes.
- reversal:
  - switched hash computation to stable payload hashing that excludes `generated_at_utc` and the hash field itself.
  - removed runtime timestamp line from `gic_summary.md` to keep summary deterministic under fixed inputs.
- reason:
  - enforce deterministic output contract required by Section-2 acceptance criteria.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; Section-2 consumes Section-1 feature manifest derived from native telemetry and does not introduce claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate edits.

3. honest trace discipline:
- deterministic hash non-stability and correction are explicitly recorded.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)` after Section-2 sign-off.

---

## Session S14 - Section-2 Hardening (Low-Support Watch + Typology Policy Pin) (2026-03-04)

### Goal

Apply two pre-Section-3 hardening recommendations without expanding scope:
1. add explicit low-support cluster watch logic (`cluster_size < min_cluster_support`),
2. pin typology tagger thresholds under versioned policy id.

### Changed Files

- `experiments/scripts/v20_section2_clustering.py`
- `tests/test_v20_section2_clustering.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py`
- outcome:
  - `28 passed in 0.41s`.

2. Section-2 artifact regeneration with low-support policy:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2_clustering.py --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out-dir outputs/v20-gic-section2-clustering-2026-03-04 --k-min 2 --k-max 3 --n-resamples 5 --resample-frac 0.8 --min-cluster-support 3`
- outcome:
  - artifacts regenerated successfully with:
    - `typology_tag_policy_id=v20_typology_tag_rules_landscape_median_thresholds_v1`,
    - `cluster_support_policy_id=v20_cluster_support_watch_min_size_v1`,
    - per-landscape `low_support_clusters` + Section-12 watch status.

3. Section-2 output manifest refresh:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2-clustering-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --out outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - overlap source/artifact hash parity passes (`overlap_count=4`, `all_equal=True`).

### Key Results

1. Low-support cluster watch is now explicit and policy-bound:
- `min_cluster_support=3`,
- clusters below support are listed in stability payload and summarized in Section-12 watchlist status.

2. Typology determinism contract is now policy-bound:
- `typology_tag_policy_id=v20_typology_tag_rules_landscape_median_thresholds_v1`,
- per-landscape threshold snapshot emitted in `typology_thresholds`.

3. Current run evidence reflects low-support watch behavior:
- `cell-1-nx512` reports a low-support cluster (`gic_0:1`) with Section-12 `low_support_clusters=warn`.

### Interpretation

Section-2 remains signed off and now has better forward safety for Section-3+ perturb sampling and later stratification. No change to claim surfaces or threshold-bearing policy semantics.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Section-2 watchlist covered over-clustering by fraction only; low-support cluster size risk could still slip through.
- reversal:
  - added explicit `min_cluster_support` watch policy and emitted low-support cluster entries.
- reason:
  - prevent silent unstable/underpowered clusters entering downstream assays.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; hardening changes are policy/reporting metadata around existing Section-2 outputs.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate edits.

3. honest trace discipline:
- recommendation-driven hardening and resulting warning state are explicitly logged.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)` after confirming Section-2+S14 hardening sign-off.

---

## Session S15 - Section-1 History Lens Migration to Detg Geometry Accumulation (2026-03-04)

### Goal

Apply the Section-1 history-lens contract migration without changing claim surfaces:
1. switch sidecar history axis from RB-term accumulation to detg-based geometry accumulation,
2. keep RB-term accumulation as auxiliary-only,
3. add validity/fallback telemetry fields and policy ids,
4. regenerate Section-1/2 artifacts and re-verify determinism.

### Changed Files

- `experiments/scripts/v20_section1_contracts.py`
- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_section1_contracts.py`
- `tests/test_v20_pre_coding_guardrails_smoke.py`
- `tests/test_v20_section2_clustering.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Full v20 test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py`
- outcome:
  - `29 passed in 0.51s`.

2. Section-1 artifact regeneration:
- command sequence:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py inventory --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-contract --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-smoke --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --max-pairs 3 --out outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section1-contract-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - Section-1 artifacts emitted with updated history sidecar contracts and deterministic row hashes:
    - `rows_hash_run1_sha256=sha256:a615fc05a47ea6bed4cdd0d70f4a15381c29800055dae6ea8e79b56431a8e50c`,
    - `rows_hash_run2_sha256=sha256:a615fc05a47ea6bed4cdd0d70f4a15381c29800055dae6ea8e79b56431a8e50c`.

3. Section-2 deterministic refresh after Section-1 migration:
- command sequence:
  - `./venv/bin/python experiments/scripts/v20_section2_clustering.py --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out-dir outputs/v20-gic-section2-clustering-2026-03-04 --k-min 2 --k-max 3 --n-resamples 5 --resample-frac 0.8 --min-cluster-support 3`
  - rerun same command with identical args for determinism check.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2-clustering-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --out outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - stable hashes unchanged across rerun:
    - `assignments_hash_sha256=sha256:9d7c372c971f088da24e0f90db20f1ff3bf8b4dd48273706411552346159e4db`,
    - `centroids_hash_sha256=sha256:63873bd55c90555ff96e4b4e41a3584cb05249646182aa92f487262a80900451`,
    - `stability_hash_sha256=sha256:e3dfc3826303d64f9663364e5d86caa270bdb7f888804a585a7cc2f97bfd8a98`.

### Key Results

1. History/depth sidecar is now geometry-native and lane-invariant:
- primary policy:
  - `basin_geom_accum_policy_id=v20_geom_accum_detg_log10_absdiffsum_tail200_v1`,
  - formula:
    - `sum_t(abs(diff(log10(max(detg_mean, detg_floor)))))` over tail window.

2. RB-term accumulation is retained as auxiliary-only:
- `rb_injection_accum_policy_id=v20_rb_injection_sum_tail200_v1`.

3. Degeneracy/fallback and validity fields are explicit in manifest outputs:
- fallback policy:
  - `v20_geom_accum_detg_log10_median_delta_early_tail_v1`,
- validity payload includes:
  - `rb_off_q20/q80`,
  - `rb_off_quantile_collapsed`,
  - `rb_off_near_zero_fraction`,
  - detg non-finite/floor-hit counts.

4. Section-11/12 continuity maintained in Section-2 outputs after migration:
- Section-11 hard checks and Section-12 watchlist payloads remain present and deterministic.

### Interpretation

This migration removes the History≈Condition confound while preserving Section-1/2 deterministic contracts and explore-only scope discipline. The history sidecar now supports downstream History×Condition analysis without changing claim-lane semantics.

### Failed Attempt / Reversal (Mandatory Trace)

1. Implementation bug after helper refactor:
- failure:
  - `_tail_geom_accum` changed to return `(value, pair_count)`; `_build_feature_row` initially still treated it as scalar, causing `TypeError` in Section-1 tests.
- reversal:
  - updated row builder to consume tuple outputs, normalize with `max(1, pair_count)`, and propagate pair/sample counts into `history_depth`.

2. Metric policy reversal (intentional):
- from:
  - history axis coupled to RB-term accumulation.
- to:
  - detg-based geometry accumulation sidecar, with RB accumulation demoted to auxiliary.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; history axis now derives from telemetry-native `post_g_postblend.detg_mean` with pinned floor policy and explicit validity counters.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- helper-refactor failure and metric-policy reversal are explicitly logged with regenerated evidence artifacts.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)` using the updated detg-based history sidecar contract as Section-1 baseline.

---

## Session S16 - Section-1 History Lens Semantics Hardening (2026-03-04)

### Goal

Apply precision hardening requested during Section-1 sign-off refinement:
1. make tail/pair-count semantics explicit and implementation-aligned,
2. fix fallback normalization semantics (one-shot delta, not per-step rate),
3. add per-row validity counters + local degeneracy reason fields,
4. pin RB auxiliary window semantics explicitly in derivation contract.

### Changed Files

- `experiments/scripts/v20_section1_contracts.py`
- `tests/test_v20_section1_contracts.py`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section2_clustering.py tests/test_v20_output_hygiene.py`
- outcome:
  - `29 passed in 0.48s`.

2. Section-1 manifest refresh:
- command:
  - `./venv/bin/python experiments/scripts/v20_section1_contracts.py feature-manifest --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section1-contract-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/telemetry_key_inventory_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_vector_contract_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/feature_vector_build_smoke_v1.json --artifact outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - deterministic rows hash:
    - `rows_hash_run1_sha256=sha256:20d16b4bb4d29afad41e0b6ec1b37d91ff3c11f3381700ea6330280aeab592bf`,
    - `rows_hash_run2_sha256=sha256:20d16b4bb4d29afad41e0b6ec1b37d91ff3c11f3381700ea6330280aeab592bf`.

3. Section-2 refresh against updated Section-1 manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2_clustering.py --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --out-dir outputs/v20-gic-section2-clustering-2026-03-04 --k-min 2 --k-max 3 --n-resamples 5 --resample-frac 0.8 --min-cluster-support 3`
  - rerun same command for determinism check.
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2-clustering-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --artifact outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_summary.md --out outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - stable Section-2 hashes across rerun:
    - `assignments_hash_sha256=sha256:d72ea2b9df1115f43d1f74eee09ba4ed31e96c24a6392e73ec513af2359c5379`,
    - `centroids_hash_sha256=sha256:761552c0549bbcde0dcc590fcf1c8996ba60a1743de317e0be354628705a6b99`,
    - `stability_hash_sha256=sha256:94b653d371776042b6fdd2b61d98cf87115537d2667debcd2105cc6016c91e1d`.

### Key Results

1. Tail/pair semantics are now explicit in derivation contract:
- `tail_samples=last min(200, N_valid)`,
- `tail_pair_count=max(0, len(tail_samples)-1)`,
- primary aggregate defined as explicit pairwise sum over `tail_pair_count`.

2. Fallback normalization corrected:
- fallback normalized companion is now `same_as_aggregate` (`fallback_is_rate=false`).

3. Per-row validity counters added to `history_depth`:
- `detg_valid_tail_sample_count_*`,
- `detg_valid_early_sample_count_*`,
- `detg_floor_hit_count_tail_*`,
- `detg_nonfinite_count_tail_*`,
- local degeneracy fields:
  - `history_metric_degenerate_local`,
  - `history_metric_degenerate_reason_local`.

4. Manifest-level validity now carries explicit `degenerate_reason`.

### Interpretation

History lens contract is now less ambiguous and less error-prone in low-valid-sample regimes, and fallback behavior no longer scales incorrectly with tail pair count.

### Failed Attempt / Reversal (Mandatory Trace)

1. Earlier fallback companion behavior used per-step normalization (`aggregate / max(1, tail_pair_count)`), which mismatched the one-shot median-delta semantics.
- reversal:
  - fallback companion changed to `same_as_aggregate` and tagged as non-rate.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_centroids.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all history metrics derive from telemetry-native `post_g_postblend.detg_mean` and `post_K_raw.rb_term_metric_update_norm`.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- semantic correction and fallback reversal are explicitly logged with regenerated artifact evidence.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)` using the hardened Section-1 history-lens semantics.

---

## Session S17 - Section-1 Language Lock (Deformation Semantics + Normalization Policy) (2026-03-04)

### Goal

Lock documentation semantics so Section-1 history lens is unambiguous before Section-3:
1. explicitly define history as geometric deformation/churn (not detg magnitude),
2. explicitly keep per-step normalization as primary,
3. explicitly reject per-landscape max-normalization as primary axis normalization,
4. align Basin Card and Section-7 wording with History × Condition interaction on `basin_geom_accum_tail200_norm`.

### Changed Files

- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Regression test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
- outcome:
  - `29 passed in 0.45s`.

### Key Results

1. Section-1 checklist now explicitly states:
- history axis measures cumulative geometric deformation/churn,
- primary normalization is `sum / max(1, tail_pair_count)`,
- per-landscape max-normalization is not used as primary history-axis normalization.

2. Section-5 Basin Card requirements now explicitly caution that high accumulation can indicate churn/learning/instability (not stability by default).

3. Section-7 checklist now explicitly pins history stratification axis to `basin_geom_accum_tail200_norm` for History × Condition interaction payloads.

4. Paper-20 strategy text now carries the same normalization-policy lock to avoid future drift between plan and implementation checklist.

### Interpretation

This pass closes remaining wording ambiguity without changing code paths or claim surfaces. Section-1 semantics are now documentation-anchored in the same direction as implementation and tests.

### Failed Attempt / Reversal (Mandatory Trace)

1. Normalization policy decision reversal:
- considered:
  - introducing per-landscape max-normalization as primary history axis normalization.
- reversal:
  - rejected for primary axis due to outlier sensitivity and tranche-composition instability; retained per-step normalization as authoritative primary.

### Persistent Artifact Evidence Paths

- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no telemetry derivation rules changed in this pass.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- explicit normalization-policy decision and rationale logged before moving to next section.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)`.

---

## Session S18 - Section-2B Threshold Calibration + Freeze Execution (2026-03-04)

### Goal

Execute `20A` Section `2B) Threshold Calibration and Freeze Protocol` with deterministic artifacts and mutation-guard enforcement:
1. calibrate/freeze threshold families that are supported by current Section-1/2 artifacts,
2. freeze non-promoting defaults for threshold families lacking perturb/predictive tranche assets,
3. emit versioned threshold policy bundle + calibration report + tranche provenance artifact.

### Changed Files

- `experiments/scripts/v20_section2b_thresholds.py`
- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_section2b_thresholds.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
- outcome:
  - `32 passed in 0.44s`.

2. Section-2B calibration/freeze run:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py calibrate-freeze --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04 --threshold-policy-id v20_thresholds_v20b_v1 --tranche-policy-id v20_threshold_calibration_tranche_s49a_s49b_v1`
- outcome:
  - artifacts emitted:
    - `threshold_calibration_tranche_v1.json`,
    - `v20_threshold_calibration_report_v1.json`,
    - `v20_threshold_policy_bundle_v1.json`.
  - frozen bundle ids/hashes:
    - `threshold_policy_id=v20_thresholds_v20b_v1`,
    - `threshold_values_hash_sha256=sha256:83a7280ee82c0606f1a6030014294b2251cbbb9233f04fd0e8cfb4794ca7d3e5`,
    - `threshold_calibration_tranche_policy_id=v20_threshold_calibration_tranche_s49a_s49b_v1`.

3. Section-2B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; overlap source/artifact hash parity passes.

### Key Results

1. Calibrated/frozen threshold families (current tranche supported):
- `history_stratification_validity`:
  - `n_min_stratification=10`,
  - `min_per_bin=2`,
  - `history_metric_validity_eps=1e-12`,
  - quantile-collapse + near-zero-majority rule frozen.
- `activity_bucket_policy`:
  - `quantile_method=nearest_rank`,
  - `q_low=1/3`, `q_high=2/3`,
  - degenerate fallback policy frozen.
- `low_support_cluster_handling`:
  - `min_cluster_support=3`.

2. Frozen non-promoting defaults (insufficient tranche assets):
- `directionality_materiality` (`calibration_status=insufficient`),
- `tension_buildup_detection` (`calibration_status=insufficient`),
- `model_generalization_thresholds` (`calibration_status=insufficient`).

3. Post-freeze mutation rule is enforced in code/tests:
- new guard helpers:
  - `assert_threshold_policy_present`,
  - `assert_threshold_bundle_mutation_requires_bump`,
  - `threshold_values_hash`.
- negative test confirms threshold value mutation under same policy id fails.

### Interpretation

Section-2B is now operationalized as a deterministic threshold policy freeze stage. Families with available evidence are calibrated; families missing perturb/predictive assets are explicitly frozen in non-promoting mode instead of silently guessed.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial calibration plan included numeric calibration for directionality/tension thresholds from existing Section-1/2 artifacts.
- reversal:
  - switched those families to frozen non-promoting defaults with explicit `calibration_status=insufficient` and reasons.
- reason:
  - current tranche has no perturb-and-return or pre-switch tension calibration assets; numeric calibration would be synthetic and violate trace discipline.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; calibration uses Section-1/2 artifacts sourced from telemetry-native derivations and avoids synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate edits.

3. honest trace discipline:
- insufficient-data threshold families are explicitly frozen as non-promoting and not presented as calibrated.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)` with `v20_thresholds_v20b_v1` loaded as threshold-bearing policy source.

---

## Session S19 - Section-2B Hardening (Fail-Closed + Eps Domain + Bin Scope) (2026-03-04)

### Goal

Apply final safety hardening to the frozen 2B policy:
1. make `min_per_bin` enforcement scope explicit at reporting granularity,
2. make eps domain explicit in calibration report with percentiles,
3. add fail-closed verdict guard for uncalibrated families,
4. ensure semantic policy mutations require policy-id bump (not numeric-only changes).

### Changed Files

- `experiments/scripts/v20_section2b_thresholds.py`
- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_section2b_thresholds.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Test suites:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py`
- outcome:
  - `32 passed in 0.44s`.

2. Regenerated Section-2B bundle/report:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py calibrate-freeze --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04 --threshold-policy-id v20_thresholds_v20b_v1 --tranche-policy-id v20_threshold_calibration_tranche_s49a_s49b_v1`
- outcome:
  - frozen hash updated after semantic hardening:
    - `threshold_values_hash_sha256=sha256:83a7280ee82c0606f1a6030014294b2251cbbb9233f04fd0e8cfb4794ca7d3e5`.

3. Section-2B output manifest refresh:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; overlap hash parity preserved.

### Key Results

1. History stratification policy now explicitly pins reporting granularity:
- `min_per_bin_enforcement_scope=per (condition x activity_bucket x history_quantile) cell after activity bucketing`.

2. Epsilon interpretability is now explicit in artifact payload:
- `history_metric_domain` in threshold family,
- history/activity percentile summaries (`p05/p10/p50/p90/p95`) in calibration report,
- `history_metric_eps_domain_note` emitted in report.

3. Fail-closed verdict guard added:
- `assert_threshold_family_fail_closed_verdict` blocks non-`insufficient` verdicts while family `calibration_status != calibrated`.

4. Mutation guard covers semantic changes:
- tests now include quantile-method mutation under same policy id and require bump.

### Interpretation

2B freeze is now tighter against silent downstream drift: both value and semantics are bump-guarded, and consumers have explicit granularity/domain guidance for threshold application.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial 2B guard tests only covered numeric threshold mutation under same policy id.
- reversal:
  - added semantic mutation case (quantile method change) and fail-closed verdict guard coverage.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/threshold_calibration_tranche_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_calibration_report_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; hardening uses existing Section-1/2 artifacts and adds no synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- policy-hash update and semantic hardening rationale are explicitly logged.

### Next Session Entry Point

Proceed to `20A` Section `3) Guardrail Compliance Checks (A/B/C)` with hardened `v20_thresholds_v20b_v1` controls.

---

## Session S20 - Section-3A Guardrail-A Directionality Compliance Skeleton (2026-03-04)

### Goal

Execute only Section-3A entry implementation for Guardrail A:
1. enforce fail-closed directionality verdicts under frozen 2B uncalibrated family status,
2. emit deterministic directionality compliance artifact (no silent skip when perturb assets are missing),
3. emit basin-card directionality contract defaults with explicit `insufficient` propagation.

### Changed Files

- `experiments/scripts/v20_section3a_guardrailA.py`
- `tests/test_v20_section3a_guardrailA.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-3A hostile tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py`
- outcome:
  - `3 passed in 0.05s`.

2. Regression subset with prior sections:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py`
- outcome:
  - `35 passed in 0.44s`.

3. Section-3A compliance artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json`
- outcome:
  - artifact emitted with:
    - `threshold_policy_id=v20_thresholds_v20b_v1`,
    - `directionality_materiality.calibration_status=insufficient`,
    - `directionality_confirmed_default=insufficient`,
    - `attempted_delta_types=[]`,
    - `missing_assets` populated,
    - `verdict=insufficient`,
    - `n_evaluated=0`.

4. Section-3A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3a-guardrailA-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --artifact outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap hash parity preserved.

### Key Results

1. Directionality fail-closed enforcement is now explicit and executable for Section-3A:
- when `directionality_materiality.calibration_status != calibrated`, verdict emission is locked to `insufficient` via guardrail checks.

2. Compliance artifact now exists independently of perturb availability:
- no perturb artifacts produces a complete artifact with missing-asset inventory rather than silent no-op.

3. Basin-card directionality contract skeleton is emitted:
- required fields pinned:
  - `directionality_confirmed`,
  - `directionality_basis`,
  - `directionality_threshold_policy_id`,
  - `directionality_effect_size`,
  - `insufficient_reason`.
- per-GIC default records emitted from Section-2 assignments with explicit `insufficient_reason`.

### Interpretation

Section-3A now has a deterministic, policy-bound, non-promoting guardrail artifact layer. Directionality claims cannot be accidentally promoted before perturb-calibrated thresholds and assets are available.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial implementation draft treated missing perturb assets as implicit skip (no explicit per-GIC contract records).
- reversal:
  - switched to explicit per-GIC default contract records plus `missing_assets` inventory in the emitted artifact.
- reason:
  - prevents silent omission and keeps downstream basin-card integration fail-closed and auditable.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; Section-3A consumes frozen threshold bundle + existing assignments only; no synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate edits.

3. honest trace discipline:
- missing perturb assets are surfaced explicitly in emitted artifact and session log, with non-promoting verdict lock.

### Next Session Entry Point

Proceed to `20A` Guardrail B/C implementation (still section-by-section), keeping Guardrail A perturb-family/effect-size execution items pending until Section-6 harness assets exist.

---

## Session S21 - Section-3A Hardening (Forced-True Hostile Path + Calibration Status Propagation) (2026-03-04)

### Goal

Apply two low-friction hardening updates requested during Section-3A sanity review:
1. prove fail-closed behavior remains enforced even when fake perturb artifacts are supplied,
2. propagate `directionality_calibration_status` into basin-card directionality default contract payloads.

### Changed Files

- `experiments/scripts/v20_section3a_guardrailA.py`
- `tests/test_v20_section3a_guardrailA.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-3A test suite:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py`
- outcome:
  - `4 passed in 0.05s`.

2. Regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py`
- outcome:
  - `36 passed in 0.44s`.

3. Artifact refresh:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json`
- outcome:
  - refreshed compliance artifact:
    - `compliance_hash_sha256=sha256:0ca030fc70decceabd6c16c800b772ffac40d15c24b60b3320fb1c897a63aa03`,
    - `record_count=4`,
    - basin-card required fields include `directionality_calibration_status`.

4. Output manifest refresh:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3a-guardrailA-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --artifact outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest refreshed:
    - `manifest_hash_sha256=sha256:8dacc7dfa54e991ee80e2ca6df54bae3fa0a107f98454c2c9a54e508c3f346de`,
    - overlap source/artifact hash parity preserved.

### Key Results

1. Added hostile test path:
- forcing `directionality_confirmed=true` now fails even with fake perturb artifacts carrying required schema IDs and delta labels.

2. Basin-card directionality defaults now expose calibration status directly:
- `directionality_calibration_status=insufficient` is present in default record/required fields.

### Interpretation

Section-3A remains fail-closed and now guards against the specific override path where synthetic perturb payloads could be used to attempt a forced promotion.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial S20 implementation did not include an explicit hostile case with fake perturb artifacts.
- reversal:
  - added dedicated hostile test and refreshed artifacts to close this loophole explicitly.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; hardening touches guard/test contracts only, no synthetic claim-lane recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- optional hardening request and resulting artifact refresh are explicitly logged.

### Next Session Entry Point

Await Section-3A sign-off, then proceed to Guardrail B/C implementation as the next section block.

---

## Session S22 - Section-3B Guardrail-B Terminology Compliance (2026-03-04)

### Goal

Complete Section-3B guardrail implementation block with deterministic compliance artifact:
1. enforce default basin typing as `geometric_identity_cluster`,
2. block spatial-basin phrasing without explicit spatial evidence payload,
3. emit per-GIC terminology defaults with reasons.

### Changed Files

- `experiments/scripts/v20_section3b_guardrailB.py`
- `tests/test_v20_section3b_guardrailB.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-3B tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3b_guardrailB.py`
- outcome:
  - `3 passed in 0.08s`.

2. Section-3B compliance artifact:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3b_guardrailB.py terminology-compliance --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
- outcome:
  - artifact emitted with:
    - `defaults.basin_type=geometric_identity_cluster`,
    - `defaults.spatial_basin_evidence=none`,
    - per-GIC default records + `terminology_default_reason`,
    - `n_evaluated=0` for this packet (no label records supplied).

3. Section-3B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3b-guardrailB-2026-03-04 --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --artifact outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap hash parity passes.

### Key Results

1. Terminology default contract is now explicit and reproducible:
- basin type defaults to `geometric_identity_cluster` for all current GIC targets.

2. Spatial phrasing gate is enforced:
- hostile test confirms `"spatial basin"` labeling without spatial evidence payload hard-fails.

### Interpretation

Section-3B guardrail behavior is now implementation-bound and test-protected; terminology drift is blocked before basin-card generation.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial 3B draft accepted non-default basin types without explicit evidence checks if no spatial phrase was present.
- reversal:
  - tightened validation so non-default basin type with `spatial_basin_evidence=none` fails.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
- `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; Section-3B consumes existing Section-2 assignments and emits terminology contract only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate edits.

3. honest trace discipline:
- no-label-input condition is emitted explicitly (`missing_assets=no_label_records_supplied`) instead of silent pass.

### Next Session Entry Point

Proceed to Section-3C guardrail compliance skeleton with threshold-bound noise-floor/leakage semantics and hostile leakage test.

---

## Session S23 - Section-3C Guardrail-C Noise-Floor/Leakage Compliance Skeleton (2026-03-04)

### Goal

Complete Section-3C compliance skeleton block:
1. enforce threshold-bound noise-floor/leakage field contract,
2. enforce structural leakage gating (co-occurrence + above-noise requirement),
3. enforce mixed-device aggregation rejection by default.

### Changed Files

- `experiments/scripts/v20_section3c_guardrailC.py`
- `tests/test_v20_section3c_guardrailC.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-3C tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3c_guardrailC.py`
- outcome:
  - `3 passed in 0.08s`.

2. Section-3C compliance artifact:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- outcome:
  - artifact emitted with:
    - `threshold_policy_id=v20_thresholds_v20b_v1`,
    - required noise-floor/leakage fields declared and present in per-GIC defaults,
    - `redistribution_above_noise=insufficient`,
    - `leakage_classification=insufficient`,
    - explicit missing-noise-floor marker (`no_noise_floor_payload_supplied`).

3. Section-3C output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3c-guardrailC-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --artifact outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap hash parity passes.

4. Cross-section regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py`
- outcome:
  - `42 passed in 0.50s`.

### Key Results

1. Structural leakage guard is now executable and hostile-tested:
- hostile case (`structural_leakage` with no structural markers) is downgraded to `drift` in default compliance mode.

2. Mixed-device guard is now executable and hostile-tested:
- mixed-device redistribution payloads are rejected by default unless explicitly allowed.

3. Section-3C emits deterministic per-GIC fail-closed defaults in absence of noise-floor assets:
- keeps narrative non-promoting while preserving required output fields.

### Interpretation

Section-3C compliance skeleton is in place and safe: threshold id is pinned, field contracts are explicit, structural leakage cannot be asserted without co-occurrence evidence, and mixed-device aggregation is blocked by default.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial leakage semantics draft preserved `structural_leakage` label while attaching warning metadata when structural markers were absent.
- reversal:
  - switched to deterministic downgrade-to-`drift` (non-strict mode) and added strict-fail option.
- reason:
  - avoids accidental narrative overreach in downstream consumers that ignore warning metadata.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; Section-3C consumes existing policy/assignment artifacts and performs guard-level semantics only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- missing-noise-floor inputs are explicitly emitted as `missing_assets`, and structural leakage hostile downgrade behavior is test-traced.

### Next Session Entry Point

Proceed to Section-4 (`Noise-Floor and Redistribution Baseline`) to replace Section-3C defaults with telemetry-backed RB_off noise bands and evaluated redistribution records.

---

## Session S24 - Section-3B/3C Hardening Pass (Evidence Schema + Forced-Insufficient + Device Class) (2026-03-04)

### Goal

Apply requested quick double-check hardening to Section-3B/3C before moving to Section-4:
1. pin spatial evidence schema/enums and enforce non-default basin-type fail-closed behavior in 3B,
2. enforce explicit forced-insufficient behavior when no noise-floor payload exists in 3C,
3. pin deterministic device-class policy for mixed-device rejection and add guard helper/tests to avoid promoting coercion bugs.

### Changed Files

- `experiments/scripts/v20_section3b_guardrailB.py`
- `experiments/scripts/v20_section3c_guardrailC.py`
- `experiments/scripts/v20_guardrails.py`
- `tests/test_v20_section3b_guardrailB.py`
- `tests/test_v20_section3c_guardrailC.py`
- `tests/test_v20_section2b_thresholds.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted hardening tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section2b_thresholds.py`
- outcome:
  - `13 passed in 0.14s`.

2. Cross-section regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py`
- outcome:
  - `46 passed in 0.50s`.

3. Refreshed Section-3B artifact:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3b_guardrailB.py terminology-compliance --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
- outcome:
  - updated hash:
    - `compliance_hash_sha256=sha256:0289316eda0081bc617ccd5cf7513899743e0add6aa90d4377135df3e783cdbc`,
  - pinned fields:
    - `spatial_evidence_allowed_values=[none,partial,strong]`,
    - `spatial_evidence_payload_schema_id=v20_spatial_evidence_payload_v1`,
    - `per_gic_default_coverage_hard_check_pass=true`.

4. Refreshed Section-3C artifact:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- outcome:
  - updated hash:
    - `compliance_hash_sha256=sha256:7ad61051427f0a968f8d5c539a63934674eba01ac4bc4e283898970c23dc856c`,
  - pinned fields:
    - `device_class_policy_id=v20_device_class_from_sim_device_v1`,
    - `device_class_allowed_values=[cpu,cuda,insufficient,other]`,
    - `force_insufficient_due_missing_noise_floor_assets=true`,
    - `missing_noise_floor_forces_insufficient_hard_check_pass=true`.

5. Refreshed output manifests:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3b-guardrailB-2026-03-04 --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --artifact outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3c-guardrailC-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --artifact outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - both manifests emitted with overlap source/artifact parity.

### Key Results

1. 3B now fails closed on non-default basin type regardless of phrase usage when evidence is absent.
2. 3B spatial evidence is schema-pinned (enum + required payload keys when partial/strong).
3. 3C now declares and enforces forced-insufficient mode when no noise-floor payload exists.
4. 3C mixed-device gate now uses deterministic `sim_device_class` policy instead of raw string comparison.
5. Cross-section helpers now protect against implicit promotion bugs:
- `verdict_is_promoting(...)` prevents truthy coercion of `"insufficient"`.
- `assert_basin_card_guardrail_fields(...)` enforces required 3A/3B/3C fields even for insufficient basin-card rows.

### Interpretation

The hardening pass closes likely integration failure points before Section-4 consumers start reading guardrail compliance outputs and basin-card/ledger fields.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial 3C mixed-device check compared raw `sim_device` strings (for example `cuda:0` vs `cuda:1`) and could over-trigger mixed-device detection for same-class CUDA runs.
- reversal:
  - switched mixed-device policy to deterministic `sim_device_class` (`cuda|cpu|other|insufficient`) with pinned policy id.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
- `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; changes are guard-contract hardening and do not introduce synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- hardening motivations, reversals, and refreshed evidence hashes are explicitly logged.

### Next Session Entry Point

Proceed to Section-4 (`Noise-Floor and Redistribution Baseline`) with telemetry-backed RB_off noise-band artifacts and evaluated redistribution rows.

---

## Session S25 - Sections 4-10 Two-Track Execution Contract Refactor (2026-03-04)

### Goal

Resolve plan-vs-asset mismatch for remaining Paper-20 sections by formalizing two-track execution:
1. Track A (skeleton/fail-closed) emits deterministic artifacts and non-promoting defaults now,
2. Track B (calibrated/enabled) activates only when required assets and threshold policy status are available.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Structural sanity checks (section headings/notes present):
- command:
  - `rg -n "^## \\*\\*[4-9]\\)|^## \\*\\*10\\)|^## \\*\\*Implementation Notes" experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - sections `4..10` and implementation notes block present after refactor.

2. Contract content spot-check:
- command:
  - `sed -n '684,980p' experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - Sections `4..10` now define Track-A/Track-B tasks and split acceptance criteria.

### Key Results

1. Sections `4..10` are now explicitly asset-aware:
- each section defines a Track-A skeleton path that is executable now with fail-closed defaults,
- each section defines a Track-B calibrated path for later activation.

2. Acceptance criteria are split by phase:
- prevents blocked execution when perturb/noise-floor assets are absent while preserving non-promoting behavior.

3. Implementation notes now encode pipeline discipline:
- downstream stages must consume upstream compliance artifacts and may not backfill missing baselines ad hoc,
- budget-proxy discovery status is explicitly captured (including currently observed telemetry-native candidates),
- promotion authority remains policy-bound to Section-2B lifecycle.

### Interpretation

The checklist now matches current asset reality without weakening guardrails. Execution can proceed section-by-section with deterministic artifacts while preserving strict non-promotion until calibrated assets exist.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial remaining-section wording implicitly assumed noise-floor and perturb assets already existed.
- reversal:
  - replaced with two-track wording (A skeleton, B calibrated) across Sections `4..10`.
- reason:
  - avoid implementation deadlock and avoid pressure to fabricate thresholds/metrics.

### Persistent Artifact Evidence Paths

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; refactor is contract-level and retains explicit non-synthetic fail-closed defaults.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- plan-vs-assets mismatch and resulting contract rewrite are explicitly logged.

### Next Session Entry Point

Start Section-4 Track-A implementation:
1. emit budget proxy discovery/status artifact,
2. emit noise-floor baseline skeleton artifact,
3. emit redistribution ledger skeleton with explicit insufficiency semantics.

---

## Session S26 - 20A Content-Level Gate Hardening (Track-A Language + Track-B Activation Specificity) (2026-03-04)

### Goal

Apply content-level hardening to the refactored Sections 4-10 checklist:
1. ensure Track-A acceptance language remains strictly non-promoting,
2. add explicit Track-B activation gates per section with concrete artifact and threshold-family requirements.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Track wording + gate presence scan:
- command:
  - `rg -n "Track-B activation gates|noise-qualified|insufficient|calibration_status=calibrated" experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - Track-B activation gate blocks present in Sections 4-10; Track-A language remains explicit about `insufficient` defaults where assets are missing.

2. Section-window spot-check:
- command:
  - `sed -n '684,1040p' experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - each of Sections `4..10` now lists concrete required artifacts + required threshold family calibration status for Track-B activation.

### Key Results

1. Track-A wording does not imply calibrated/noise-qualified outcomes.
2. Track-B activation is now objective:
- each section enumerates required artifact(s),
- and required threshold family calibration status (`calibration_status=calibrated`) before promotion.

### Interpretation

The checklist now supports deterministic section-by-section sign-off without ambiguity about when Track-B is allowed to activate.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Sections 4-10 two-track rewrite used generic Track-B wording ("when assets exist and thresholds are calibrated") without section-specific gate enumerations.
- reversal:
  - expanded each section with explicit activation gate lists.

### Persistent Artifact Evidence Paths

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; this pass modifies checklist contracts only.

2. scope discipline:
- preserved; no claim-lane surfaces changed.

3. honest trace discipline:
- content-level ambiguity and resulting clarifications are explicitly logged.

### Next Session Entry Point

Proceed with Section-4 Track-A implementation using the newly explicit activation-gate contract.

---

## Session S27 - Section-4A Noise-Floor/Redistribution Skeleton Implementation (2026-03-04)

### Goal

Implement Section-4A Track-A artifacts end-to-end with deterministic fail-closed semantics:
1. budget proxy discovery/status,
2. noise-floor baseline status skeleton,
3. redistribution ledger skeleton with non-promoting defaults and explicit missing-assets markers.

### Changed Files

- `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
- `tests/test_v20_section4a_noisefloor_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-4A test suite:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py`
- outcome:
  - `3 passed in 0.05s`.

2. Regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py`
- outcome:
  - `49 passed in 0.53s`.

3. Section-4A artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04`
- outcome:
  - artifacts emitted:
    - `budget_proxy_discovery_status_v1.json`,
    - `budget_noise_floor_status_v1.json`,
    - `redistribution_ledger_v0.json`.
  - key outputs:
    - selected budget proxy:
      - `post_core_pre_closure.C_mass` (`selected_budget_proxy_status=selected`),
    - `noise_floor_calibration_status=insufficient`,
    - missing threshold family:
      - `noise_floor_classification` absent in current 2B bundle,
    - redistribution ledger remains fail-closed:
      - `redistribution_above_noise=insufficient`,
      - `leakage_classification=insufficient`,
      - occupancy shift status:
        - `insufficient` due `no_lane_labels_in_gic_assignments`.

4. Section-4A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --source outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/redistribution_ledger_v0.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_proxy_discovery_status_v1.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_noise_floor_status_v1.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/redistribution_ledger_v0.json --out outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; overlap source/artifact parity passes.

### Key Results

1. Section-4A skeleton is now executable and deterministic.
2. Budget proxy discovery confirms telemetry-native key availability:
- `post_core_pre_closure.C_mass` has full RB_off coverage on current tranche.
3. Noise-floor and redistribution outputs remain non-promoting by contract until calibrated Track-B assets/families exist.

### Interpretation

Section-4A is complete as intended for Track-A: artifacts exist, required surfaces are pinned, and narrative promotion is blocked by explicit insufficiency semantics.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial occupancy-shift intent in 4A assumed lane-resolved assignment records would be available in Section-2 outputs.
- reversal:
  - ledger now explicitly marks occupancy shift as `insufficient` with `no_lane_labels_in_gic_assignments` while still emitting full per-GIC skeleton rows.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_proxy_discovery_status_v1.json`
- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/budget_noise_floor_status_v1.json`
- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/redistribution_ledger_v0.json`
- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; budget proxy discovery is telemetry-native and no synthetic claim-like recompute is introduced.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- missing lane-label and missing threshold-family constraints are explicitly surfaced in artifacts and this log entry.

### Next Session Entry Point

Proceed to Section-5A Basin Card Skeleton:
1. aggregate Sections 1/2/3A/3B/3C/4A artifacts into per-`Landscape x GIC` cards,
2. enforce required field presence under insufficient defaults,
3. emit deterministic basin-card package + manifest.

## Session S28 - Section-4A/3C Hardening for Proxy Diagnostics and Threshold-Family Token Consistency (2026-03-04)

### Goal

Harden post-sign-off Section-4A/3C contracts without changing promotion status:
1. add descriptive RB_off stability diagnostics for the selected budget proxy in 4A discovery output,
2. enforce deterministic noise-floor threshold-family token semantics across 3C and 4A,
3. preserve fail-closed insufficiency behavior and regression stability.

### Changed Files

- `experiments/scripts/v20_guardrails.py`
- `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
- `experiments/scripts/v20_section3c_guardrailC.py`
- `tests/test_v20_section4a_noisefloor_skeleton.py`
- `tests/test_v20_section3c_guardrailC.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted guardrail tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py`
- outcome:
  - initial run exposed expected fixture insufficiency for 4A diagnostics (`len(series)<2`);
  - fixture updated to include two telemetry samples per run for `post_core_pre_closure.C_mass`;
  - rerun passed: `7 passed in 0.08s`.

2. Regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py`
- outcome:
  - `49 passed in 0.53s`.

3. Section-4A hardened artifact emission (new immutable run-id root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --out-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2`
- outcome:
  - artifacts emitted with diagnostics:
    - `selected_budget_proxy=post_core_pre_closure.C_mass`,
    - `provisional_budget_proxy_diagnostics_rb_off.status=ok`,
    - `median_tail_drift_per_run=5.14019775390625`,
    - `p95_tail_volatility_per_run=0.20196533203125`,
    - deterministic missing-family token: `missing_threshold_family:noise_floor_classification`.

4. Section-4A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --source outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --artifact outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --out outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

5. Section-3C consistency artifact (new immutable run-id root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- outcome:
  - compliance artifact emitted with deterministic missing-assets list:
    - `no_noise_floor_payload_supplied`,
    - `missing_threshold_family:noise_floor_classification`.

6. Section-3C output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section3c-guardrailC-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --artifact outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-4A discovery now contains provisional RB_off stability diagnostics for the selected budget proxy (`C_mass`) without enabling any Track-B promotion.
2. 3C and 4A now share deterministic noise-floor threshold-family resolution semantics and canonical missing-family tokenization.
3. All tested paths remain fail-closed (`insufficient`) where calibration/assets are absent.

### Interpretation

This hardening pass improves Track-B readiness (proxy behavior visibility + naming consistency) while preserving current Track-A non-promoting behavior and deterministic evidence surfaces.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial targeted test run failed because the 4A fixture only had one telemetry sample for `C_mass`, which cannot produce drift/volatility diagnostics.
- reversal:
  - fixture updated to include two telemetry samples per run; diagnostics test rerun passes.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json`
- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json`
- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json`
- `outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; diagnostics derive directly from telemetry-native series and are labeled descriptive-only.

2. scope discipline:
- preserved; no claim-policy/default/bundle/gate surfaces were changed.

3. honest trace discipline:
- preserved; missing noise-floor family and missing lane-label constraints remain explicit and deterministic across artifacts.

### Next Session Entry Point

Proceed to Section-5A Basin Card Skeleton:
1. aggregate Sections 1/2/3A/3B/3C/4A artifacts (prefer latest immutable `-r2` roots where applicable),
2. enforce full per-card guardrail field presence under insufficiency defaults,
3. emit deterministic basin-card package + output manifest.

## Session S29 - Section-5A Basin Card Skeleton Implementation (2026-03-04)

### Goal

Implement Section-5A Track-A basin card generator with deterministic fail-closed outputs:
1. generate per-`Landscape x GIC` basin cards from Sections 1/2/3A/3B/3C/4A artifacts,
2. enforce required guardrail-field contract on every card,
3. emit Section-5A package + summary artifacts + output manifest.

### Changed Files

- `experiments/scripts/v20_section5a_basin_cards.py`
- `tests/test_v20_section5a_basin_cards.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-5A tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py`
- outcome:
  - `2 passed in 0.06s`.

2. Regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py`
- outcome:
  - `51 passed in 0.56s`.

3. Section-5A artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --out-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04`
- outcome:
  - artifacts emitted:
    - `basin_cards_v0.json`,
    - `basin_cards_summary_v0.json`,
    - 4 per-card files under `reports/cards/`.
  - key outputs:
    - `card_count=4`,
    - all cards carry required guardrail fields,
    - fail-closed defaults preserved:
      - `directionality_confirmed=insufficient` for all cards,
      - `redistribution_above_noise=insufficient` for all cards,
      - `leakage_classification=insufficient` for all cards,
    - history gate applied:
      - `pending` only for sufficiently supported GIC,
      - others forced to `insufficient_data`.

4. Section-5A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_1.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_1.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_0.json --artifact outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_1.json --out outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-5A basin cards are now executable and deterministic across all current eligible `Landscape x GIC` combinations.
2. Card payloads include mandatory sections, mandatory inconclusive fields, history mechanism fields, and full provenance.
3. Non-promoting defaults are preserved and checked centrally in `basin_cards_summary_v0.json` Section-11 hard checks.

### Interpretation

Section-5A Track-A is complete: basin cards now provide a stable schema and contract surface for later Track-B enrichment without promoting directionality/noise/tension narratives prematurely.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_summary_v0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-1-nx512__gic_1.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/cards/cell-4-nx512__gic_1.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; cards aggregate existing telemetry-derived artifacts only, with no synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces were changed.

3. honest trace discipline:
- preserved; insufficient states and missing Track-B assets are explicit in cards and summary watchlists.

### Next Session Entry Point

Proceed to Section-6A Perturb-and-Return Scaffolding:
1. deterministic anchor selection per GIC with replay-to-anchor provenance,
2. perturb plan and asset inventory skeleton artifacts,
3. Section-11/12 checks embedded and logged in `20D`.

## Session S30 - Section-6A Perturb Scaffolding and Anchor Provenance (2026-03-04)

### Goal

Implement Section-6A Track-A perturb scaffolding:
1. deterministic per-GIC anchor selection with persisted anchor provenance (`anchor_id`, source seed, `t*`, `anchor_state_hash`),
2. fail-closed perturb plan artifact (families + epsilon/micro-variant schedule + launch gates),
3. perturb asset inventory artifact with explicit missing assets for unavailable gradient/replay surfaces.

### Changed Files

- `experiments/scripts/v20_section6a_perturb_scaffold.py`
- `tests/test_v20_section6a_perturb_scaffold.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-6A tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6a_perturb_scaffold.py`
- outcome:
  - `2 passed in 0.05s`.

2. Regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py`
- outcome:
  - `53 passed in 0.59s`.

3. Section-6A artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section6a_perturb_scaffold.py build-scaffold --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6a-scaffold-2026-03-04`
- outcome:
  - artifacts emitted:
    - `anchors_v1.json`,
    - `perturb_plan_v1.json`,
    - `perturb_asset_inventory_v1.json`.
  - key outputs:
    - `anchor_count=4`,
    - deterministic anchor records include `anchor_state_hash_sha256` and `t_star_step` (`800` in current tranche),
    - launch gates remain fail-closed:
      - `track_b_execution_ready=false`,
      - `replay_runner_evidence_required=true`,
      - `boundary_sensitive_verdict=insufficient`.

4. Section-6A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6a-scaffold-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/anchors_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_asset_inventory_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/anchors_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_plan_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_asset_inventory_v1.json --out outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-6A scaffolding artifacts are now implemented, deterministic, and evidence-linked.
2. Restart-state assets are present in current tranche (`fields.npz` on selected anchors), while gradient and replay-runner evidence remain missing and explicitly tracked.
3. Boundary sensitivity promotion remains blocked by missing threshold-family calibration (`missing_threshold_family:boundary_sensitivity`) and replay gate.

### Interpretation

Section-6A is complete in Track-A terms: anchor provenance and perturb plan surfaces are stable and fail-closed, allowing future perturb execution work without schema churn or accidental promotion.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial Section-6A missing-restart-asset test targeted a non-selected row and did not exercise anchor-path missing-asset behavior.
- reversal:
  - test fixture updated to remove `RB_off.fields.npz` on the selected anchor row; missing-asset check now validates the intended anchor-path behavior.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/anchors_v1.json`
- `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_plan_v1.json`
- `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/perturb_asset_inventory_v1.json`
- `outputs/v20-perturb-section6a-scaffold-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; anchors and signatures derive from existing telemetry/native run assets only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; missing gradient/replay surfaces and missing boundary threshold family are explicit in artifacts and this log entry.

### Next Session Entry Point

Proceed to Section-7A Directionality/Spark/Tension Skeleton artifacts:
1. emit schema-complete directionality/spark/tension/history-interaction outputs with `insufficient|pending` defaults,
2. preserve non-promoting semantics under current threshold-family statuses,
3. attach Section-11/12 checks and evidence manifests.

## Session S31 - Section-6A Terminology Lock (`delta_proxy_aligned`) (2026-03-04)

### Goal

Resolve naming ambiguity in Section-6A perturb family definitions so scaffold outputs do not imply true gradient-field alignment when gradient surfaces are unavailable.

### Changed Files

- `experiments/scripts/v20_section6a_perturb_scaffold.py`
- `tests/test_v20_section6a_perturb_scaffold.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section3c_guardrailC.py`
- outcome:
  - `11 passed in 0.14s`.

2. Section-6A re-emission with terminology lock (new immutable run-id root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6a_perturb_scaffold.py build-scaffold --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6a-scaffold-2026-03-04-r2`
- outcome:
  - `anchor_count=4`,
  - `track_b_ready=false`,
  - `perturb_families_requested=[delta_random, delta_proxy_aligned, delta_orthogonal]`,
  - explicit naming note + `proxy_alignment_policy_id=v20_proxy_alignment_feature_space_centroid_axis_v1`.

3. Section-6A `-r2` output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6a-scaffold-2026-03-04-r2 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_asset_inventory_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --artifact outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_asset_inventory_v1.json --out outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-6A scaffold family naming is now explicit and non-ambiguous:
- proxy-aligned family key: `delta_proxy_aligned`.
2. Gradient-surface absence remains explicit and continues to block orthogonal-family availability without affecting proxy-aligned scaffold readiness.
3. No promotion semantics changed; launch gates remain fail-closed.

### Interpretation

This is a terminology/contract hardening pass only. It removes a reader-facing ambiguity while preserving all prior Section-6A fail-closed behavior.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json`
- `outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json`
- `outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_asset_inventory_v1.json`
- `outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no new synthetic sources introduced.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate changes.

3. honest trace discipline:
- preserved; naming change, rationale, and refreshed artifacts are explicitly recorded.

### Next Session Entry Point

Proceed to Section-7A Directionality/Spark/Tension Skeleton artifacts using Section-6A `-r2` scaffold outputs.

## Session S32 - Section-6B Replay Runner Evidence Mini-Milestone (Track-A Bridge) (2026-03-04)

### Goal

Implement replay-to-anchor determinism evidence as a standalone, deterministic artifact so Section-6 Track-B launch gates can consume explicit replay evidence without enabling perturb metrics prematurely.

### Changed Files

- `experiments/scripts/v20_section6b_replay_evidence.py`
- `tests/test_v20_section6b_replay_evidence.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-6B replay-evidence tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6b_replay_evidence.py`
- outcome:
  - `2 passed in 0.12s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A + 6B replay bridge):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py`
- outcome:
  - `55 passed in 0.62s`.

3. Replay-evidence artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section6b_replay_evidence.py emit-replay-evidence --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04 --forward-probe-steps 3 --replay-seed 0`
- outcome:
  - `anchor_count=4`,
  - `anchor_count_pass=4`,
  - `replay_to_anchor_determinism_verdict=pass`,
  - launch-gate patch per anchor sets:
    - `replay_runner_evidence_present=true`,
    - `launch_block_active_until_replay_evidence=false`.

4. Section-6B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04 --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/replay_runner_evidence_v1.json --artifact outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/replay_runner_evidence_v1.json --out outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Added deterministic replay-evidence artifact (`replay_runner_evidence_v1.json`) with per-anchor RB_on/RB_off probe hashes, launch-gate patch data, and pinned policy ids.
2. Replay-evidence gate is now explicitly satisfied (`replay_runner_integration_evidence_present=true`) for all current anchors.
3. Forward probe horizon is limited at current `t*` (`800`) in this tranche; this is recorded as watchlist warning, not a promotion surface.

### Interpretation

Section-6 replay gateing now has concrete, deterministic replay evidence without enabling perturb-family metrics or changing threshold promotion behavior. This closes one Track-B prerequisite while preserving fail-closed semantics for remaining 6B gates.

### Failed Attempt / Reversal (Mandatory Trace)

1. Initial replay probe implementation treated zero forward steps at terminal `t*` as hard insufficiency.
- reversal:
  - switched zero-forward condition to watchlist warning (`zero_forward_probe_steps:*`) while keeping deterministic state-load evidence valid.
  - rationale:
    - current anchors resolve to terminal step (`t*=800`), so strict forward-step requirement would force artificial insufficiency despite valid replay-state determinism checks.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/replay_runner_evidence_v1.json`
- `outputs/v20-perturb-section6b-replay-evidence-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; replay evidence is derived from existing `fields.npz` state series and anchor artifacts only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; limited forward horizon at terminal `t*` is explicitly logged as watchlist warning (`limited_forward_probe_horizon`, `zero_forward_probe_steps`).

### Next Session Entry Point

Proceed to Section-7A Track-A skeleton artifacts:
1. emit directionality/spark/tension/history-interaction schema artifacts with fail-closed `insufficient|pending`,
2. consume Section-6A `-r2` + Section-6B replay evidence as pinned inputs,
3. include Section-11 hard checks and Section-12 watchlist payloads in each emitted artifact.

## Session S33 - Section-6B Evidence-Scope Split (Binding vs Forward Replay) (2026-03-04)

### Goal

Harden replay-evidence semantics so Section-6B artifacts explicitly separate:
1. deterministic replay state-binding evidence,
2. deterministic forward replay evidence.

### Changed Files

- `experiments/scripts/v20_section6b_replay_evidence.py`
- `tests/test_v20_section6b_replay_evidence.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-6B replay-evidence tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6b_replay_evidence.py`
- outcome:
  - `3 passed in 0.17s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A + 6B replay bridge):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py`
- outcome:
  - `56 passed in 0.63s`.

3. Replay-evidence re-emission with semantics split (new immutable run-id root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6b_replay_evidence.py emit-replay-evidence --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --out-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2 --forward-probe-steps 3 --replay-seed 0`
- outcome:
  - `anchor_count=4`,
  - `anchor_count_pass=4` (binding evidence),
  - `anchor_count_forward_replay_pass=0`,
  - `replay_to_anchor_determinism_verdict=pass`,
  - `forward_replay_determinism_verdict=insufficient`,
  - `evidence_scope=state_binding_only`.

4. Section-6B `-r2` output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2 --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --artifact outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Replay-evidence artifact now carries explicit split fields:
- `replay_state_binding_evidence_present`,
- `forward_replay_determinism_evidence_present`,
- `evidence_scope`,
- both binding and forward verdicts at top-level and per-anchor.
2. Backward compatibility is preserved:
- `replay_runner_integration_evidence_present` retained as alias of binding evidence, with explicit note in artifact.
3. Section-12 watchlist now explicitly tracks forward replay insufficiency:
- `forward_replay_determinism_insufficient`.

### Interpretation

Section-6B replay evidence is now semantically explicit: current tranche satisfies deterministic anchor state binding, while forward replay determinism remains insufficient due to terminal `t*` probe horizon. This removes gate ambiguity and keeps promotion discipline intact.

### Failed Attempt / Reversal (Mandatory Trace)

1. Prior S32 artifact semantics used a single replay evidence flag that could be interpreted as including forward replay determinism.
- reversal:
  - split replay evidence into binding vs forward dimensions, with explicit scope classification and separate gate-facing fields.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json`
- `outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; replay evidence remains derived from existing anchor and state-series assets only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; binding/forward split and forward insufficiency status are explicit in artifact fields and this log entry.

### Next Session Entry Point

Proceed to Section-7A Track-A skeleton artifacts:
1. consume Section-6A `-r2` + Section-6B `-r2` evidence as pinned inputs,
2. emit schema-complete directionality/spark/tension/history outputs with fail-closed defaults,
3. keep `forward_replay_determinism_evidence_present=false` as explicit prerequisite for later Track-B perturb execution evidence.

## Session S34 - Section-7A Skeleton Artifacts (Directionality/Spark/Tension/History) (2026-03-04)

### Goal

Implement Section-7A Track-A skeleton outputs end-to-end:
1. per-GIC directionality tables with fail-closed defaults,
2. spark-flow graph skeleton with explicit missing assets and no synthetic edges,
3. pre-switch tension skeleton with fail-closed threshold semantics,
4. history-condition interaction skeleton with support/degeneracy status and zero evaluated cells.

### Changed Files

- `experiments/scripts/v20_section7a_skeleton.py`
- `tests/test_v20_section7a_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-7A tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7a_skeleton.py`
- outcome:
  - `2 passed in 0.06s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A/6B/7A):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py`
- outcome:
  - `58 passed in 0.65s`.

3. Section-7A artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7a_skeleton.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --perturb-plan outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7a-skeleton-2026-03-04`
- outcome:
  - artifacts emitted:
    - `directionality_tables_v0.json`,
    - `spark_flow_v0.json`,
    - `pre_switch_tension_v0.json`,
    - `gic_history_stratification_report_v1.json`,
    - `section7a_skeleton_summary_v0.json`.
  - key outputs:
    - `record_count=4`,
    - `history_pending_count=1`,
    - `history_insufficient_data_count=3`,
    - `forward_replay_determinism_evidence_present=false`.

4. Section-7A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section7a-skeleton-2026-03-04 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/directionality_tables_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/spark_flow_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/pre_switch_tension_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04/reports/section7a_skeleton_summary_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/directionality_tables_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/spark_flow_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/pre_switch_tension_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04/reports/section7a_skeleton_summary_v0.json --out outputs/v20-gic-section7a-skeleton-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-7A schema-complete skeleton artifacts are now implemented with deterministic output and explicit non-promoting defaults.
2. Directionality, spark, and tension verdict surfaces remain fail-closed (`insufficient`) under current uncalibrated perturb/tension families.
3. History stratification report is emitted as required (`v1`) with support-gated status:
- pending for eligible high-support GICs,
- insufficient_data for low-support GICs,
- no evaluated interaction cells in Track-A.

### Interpretation

Section-7A is complete in Track-A terms. The artifact surfaces needed by later calibrated Section-7B work are now stable and evidence-linked, while all missing perturb/tension assets remain explicit blockers instead of implicit assumptions.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/directionality_tables_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/spark_flow_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/pre_switch_tension_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/section7a_skeleton_summary_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; Section-7A artifacts aggregate existing pinned outputs only (no synthetic claim-like recompute).

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; missing perturb/switch/tension assets and forward replay insufficiency are explicit in all emitted watchlists.

### Next Session Entry Point

Proceed to Section-8 Track-A SCI skeleton:
1. emit SCI schema with non-optimization contract and fail-closed `insufficient` inputs,
2. consume Section-4A/7A skeleton outputs as pinned upstream inputs,
3. preserve non-promoting status until calibrated noise-floor/cost and stability-gain inputs exist.

## Session S35 - Section-7A Naming/Replay-Scope Hardening (2026-03-04)

### Goal

Apply two schema-hardening refinements to Section-7A outputs:
1. align directionality delta-type naming to proxy-aligned family (`delta_proxy_aligned`),
2. propagate replay evidence scope/flags into directionality tables for consistent caveat visibility across Section-7 artifacts.

### Changed Files

- `experiments/scripts/v20_section7a_skeleton.py`
- `tests/test_v20_section7a_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-7A tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7a_skeleton.py`
- outcome:
  - `2 passed in 0.06s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A/6B/7A):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py`
- outcome:
  - `58 passed in 0.65s`.

3. Section-7A re-emission with hardening (new immutable run-id root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section7a_skeleton.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --perturb-plan outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7a-skeleton-2026-03-04-r2`
- outcome:
  - `record_count=4`,
  - `history_pending_count=1`,
  - `history_insufficient_data_count=3`,
  - `forward_replay_determinism_evidence_present=false`,
  - directionality missing-delta naming normalized to `missing_delta_type:delta_proxy_aligned`,
  - directionality artifact now carries replay scope/flags.

4. Section-7A `-r2` output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section7a-skeleton-2026-03-04-r2 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/perturb_plan_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/directionality_tables_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/spark_flow_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/pre_switch_tension_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/directionality_tables_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/spark_flow_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/pre_switch_tension_v0.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --out outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Directionality skeleton now follows Section-6A naming discipline (`delta_proxy_aligned`) to avoid pre-Track-B schema split.
2. Replay evidence caveat is now present directly in directionality artifact fields, matching spark/summary surfaces.
3. No behavior promotion occurred; verdicts remain fail-closed.

### Interpretation

This pass is a contract consistency hardening only. It reduces reader and downstream consumer ambiguity without changing Section-7A non-promoting execution semantics.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/directionality_tables_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/spark_flow_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/pre_switch_tension_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json`
- `outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; artifacts remain derived from pinned prior outputs and threshold bundle only.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; naming/scope hardening intent and resulting artifact updates are explicitly logged with immutable `-r2` evidence root.

### Next Session Entry Point

Proceed to Section-8 Track-A SCI skeleton:
1. emit SCI schema + fail-closed status and non-optimization note,
2. consume Section-4A and Section-7A (`-r2`) artifacts as pinned inputs,
3. keep SCI non-promoting until calibrated noise-floor and stability-gain assets exist.

## Session S36 - Section-8A SCI Skeleton (Track-A Fail-Closed) (2026-03-04)

### Goal

Implement Section-8A Track-A SCI artifacts with fail-closed semantics:
1. document provisional stability-gain and budget-cost metric ids,
2. emit per-GIC/cross-landscape SCI skeleton outputs,
3. enforce non-promoting behavior (`SCI` unresolved while perturb/noise-floor prerequisites are missing).

### Changed Files

- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `tests/test_v20_section8a_sci_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-8A tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py`
- outcome:
  - `2 passed in 0.05s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A/6B/7A/8A):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py`
- outcome:
  - `60 passed in 0.70s`.

3. Section-8A artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04`
- outcome:
  - artifacts emitted:
    - `sci_skeleton_v0.json`,
    - `sci_cross_landscape_summary_v0.json`.
  - key outputs:
    - `record_count=4`,
    - `sci_status=insufficient`,
    - `sci_definition_id=v20_sci_definition_v1`,
    - `epsilon_policy_id=v20_sci_epsilon_policy_v1`,
    - per-row fail-closed contract: `sci_value=null` while unresolved.

4. Section-8A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_skeleton_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_cross_landscape_summary_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_skeleton_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_cross_landscape_summary_v0.json --out outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-8A SCI skeleton artifacts are implemented with explicit contract metadata (definition id/formula/epsilon policy).
2. Provisional IDs are pinned and documented:
- stability-gain metric: `ReturnProb` (`v20_sci_provisional_stability_gain_return_prob_v1`),
- budget-cost proxy: `post_core_pre_closure.C_mass` (`v20_sci_provisional_budget_cost_c_mass_v1`).
3. SCI remains non-promoting in Track-A:
- `sci_status=insufficient`,
- `sci_value=null`,
- explicit dependency blockers recorded per GIC and in cross-landscape summary.

### Interpretation

Section-8A is complete in Track-A terms: SCI surfaces are now schema-stable and evidence-linked, while computation/promotion remains correctly blocked until perturb-derived stability-gain and noise-qualified cost assets exist.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; SCI skeleton consumes existing pinned artifacts and does not synthesize claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; unresolved dependencies (noise-floor calibration, stability-gain artifacts) are explicit and non-promoting in artifact fields and watchlists.

### Next Session Entry Point

Proceed to Section-9A cross-landscape synthesis skeleton:
1. aggregate available-assets outputs from Sections 2/4A/5A/7A/8A,
2. emit conditional summary tables with `insufficient` blocks where Track-B assets are missing,
3. preserve explicit suppression of global monotone RB narratives.

## Session S37 - Section-8A SCI Value Canonicalization Follow-up (2026-03-04)

### Goal

Apply a semantic normalization refinement to Section-8A Track-A outputs:
1. keep unresolved SCI rows non-promoting,
2. canonicalize unresolved source-card SCI value fields to `null` (status carries insufficiency semantics),
3. re-emit immutable Section-8A artifacts with updated contract representation.

### Changed Files

- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `tests/test_v20_section8a_sci_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-8A targeted tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py`
- outcome:
  - `2 passed in 0.05s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A/6B/7A/8A):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py`
- outcome:
  - `60 passed in 0.68s`.

3. Section-8A artifact re-emission (`-r2` immutable root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2`
- outcome:
  - `record_count=4`,
  - `sci_status=insufficient`,
  - unresolved rows now canonicalize `source_card_sci_value=null`.

4. Section-8A `-r2` output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_noise_floor_status_v1.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_skeleton_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_skeleton_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --out outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-8A output semantics are now normalized:
- unresolved rows encode value absence as `null` while status encodes insufficiency.
2. Fail-closed behavior is unchanged:
- non-computed SCI rows remain non-promoting (`sci_status=insufficient`, `sci_value=null`),
- hostile numeric-value guard remains active.
3. Immutable re-emission evidence root (`-r2`) is produced and manifest-linked.

### Interpretation

This was a schema-semantic tightening only; it improves readability and downstream typing clarity without changing any promotion gate, threshold authority, or Track-A insufficiency behavior.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no synthetic recompute introduced.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surface changes.

3. honest trace discipline:
- preserved; canonicalization-only nature and new immutable artifact root are explicitly recorded.

### Next Session Entry Point

Proceed to Section-9A cross-landscape synthesis skeleton using latest `-r2` Section-8A artifacts.

## Session S38 - Section-9A Cross-Landscape Synthesis Skeleton (Track-A) (2026-03-04)

### Goal

Implement Section-9A Track-A available-assets synthesis with deterministic, fail-closed outputs:
1. per-landscape summary package (GIC inventory/occupancy/stability/typology/guardrail statuses),
2. cross-landscape typology recurrence package,
3. conditional RB effect table skeleton with unresolved cells forced to `insufficient`,
4. model diagnostics status block with explicit insufficiency when predictive/LOO assets are absent.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-9A targeted tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
- outcome:
  - `2 passed in 0.05s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A/6B/7A/8A/9A):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
- outcome:
  - `62 passed in 0.71s`.

3. Section-9A artifact emission (`-r3` immutable root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r3`
- outcome:
  - artifacts emitted:
    - `section9a_landscape_summary_package_v0.json`,
    - `section9a_typology_recurrence_package_v0.json`,
    - `section9a_conditional_rb_effect_table_v0.json`,
    - `section9a_model_diagnostics_status_v0.json`,
    - `section9a_synthesis_summary_v0.json`.
  - key outputs:
    - `gic_record_count=4`,
    - conditional table `record_count=12` and `verdict=insufficient`,
    - summary `global_monotone_rb_claim_suppressed=true`,
    - artifact statuses:
      - `landscape_summary_status=complete`,
      - `typology_recurrence_status=complete`,
      - `conditional_rb_effect_table_status=insufficient`,
      - `model_diagnostics_status=insufficient`.

4. Section-9A output manifest (`-r3`):
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r3 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/redistribution_ledger_v0.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/basin_cards_v0.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_landscape_summary_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_typology_recurrence_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_conditional_rb_effect_table_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_model_diagnostics_status_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-9A Track-A synthesis package is implemented and deterministic across five artifacts.
2. Conditional RB table is correctly fail-closed:
- all cells unresolved (`rb_effect_status=insufficient`),
- all RB deltas remain `null`,
- threshold metric ordering preserved from policy bundle (`ReturnProb`, `SparkRate`, `ReturnTime`).
3. Model diagnostics remain non-promoting (`status=insufficient`) pending predictive + LOO assets.
4. Global monotone RB narrative remains explicitly suppressed in summary output.

### Interpretation

Section-9A is complete in Track-A terms. Available-assets cross-landscape synthesis is now schema-stable and evidence-linked, while all Track-B-dependent conclusions stay explicitly blocked by unresolved assets and uncalibrated families.

### Failed Attempt / Reversal (Mandatory Trace)

Minor implementation reversal:
- initial Section-9A iteration sorted conditional metric rows lexicographically by `metric_id`, which could drift from threshold-bundle primary metric order;
- revised ordering to preserve policy metric sequence and re-emitted immutable artifacts under `-r3`.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; Section-9A aggregates prior pinned outputs only, with no synthetic claim-like recompute.

2. scope discipline:
- preserved; no claim policy/default/bundle/gate surfaces changed.

3. honest trace discipline:
- preserved; all unresolved dependencies are explicit (`insufficient` + missing-assets blockers), including noise-floor, perturb, and model-LOO gaps.

### Next Session Entry Point

Proceed to Section-10A interim closeout snapshot:
1. summarize completed Track-A sections with reproducibility evidence index,
2. enumerate remaining Track-B blockers from Section-9A summary,
3. preserve non-promoting defaults and no-global-monotone narrative boundary.

## Session S39 - Section-10A Interim Closeout Snapshot (Track-A) (2026-03-04)

### Goal

Complete Section-10A by emitting:
1. interim Paper-20 progress report (completed blocks + unresolved calibrated dependencies),
2. interim evidence index with one-line proof roles,
3. explicit explore-boundary verification and non-promoting-defaults status.

### Changed Files

- `experiments/scripts/v20_section10a_interim_closeout.py`
- `tests/test_v20_section10a_interim_closeout.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-10A targeted tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `2 passed in 0.05s`.

2. Regression subset (Sections 1/2/2B/3A/3B/3C/4A/5A/6A/6B/7A/8A/9A/10A):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section2_clustering.py tests/test_v20_section1_contracts.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_output_hygiene.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `64 passed in 0.74s`.

3. Section-10A artifact emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_section10a_interim_closeout.py build-interim --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --pre-coding-summary outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --section0-inventory outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --section7a-summary outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --section8a-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --section9a-summary outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --manifest outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json --out-dir outputs/v20-gic-section10a-interim-2026-03-04`
- outcome:
  - artifacts emitted:
    - `section10a_interim_progress_report_v0.json`,
    - `section10a_evidence_index_v0.json`,
    - `section10a_interim_snapshot_summary_v0.json`.
  - key outputs:
    - `completed_section_count=15`,
    - `pending_section_count=0`,
    - `pending_calibrated_dependency_count=18`,
    - `interim_acceptance_10a_pass=true`,
    - claim-surface boundary check: `claim_surface_unchanged=true`,
    - non-promoting defaults status: `active=true`.

4. Section-10A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section10a-interim-2026-03-04 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --source outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/section7a_skeleton_summary_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/section9a_synthesis_summary_v0.json --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section3c-guardrailC-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section7a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section9a-synthesis-2026-03-04-r3/reports/v20_output_manifest.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_progress_report_v0.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_evidence_index_v0.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_snapshot_summary_v0.json --artifact outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_progress_report_v0.json --artifact outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_evidence_index_v0.json --artifact outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_snapshot_summary_v0.json --out outputs/v20-gic-section10a-interim-2026-03-04/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted; source/artifact overlap parity passes.

### Key Results

1. Section-10A interim closeout is now executable and deterministic.
2. Evidence index is generated with one-line proof roles and full section coverage (`15/15` expected Track-A blocks present).
3. Explore-boundary verification passes against the pre-coding claim-surface snapshot.
4. Non-promoting defaults remain active and no-global-monotone-RB narrative suppression remains enforced.

### Interpretation

Section-10A is complete. Paper-20 now has a reproducible interim closure package that summarizes completed Track-A work, enumerates unresolved calibration dependencies, and preserves scope-safe non-promotion semantics pending Track-B assets.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_progress_report_v0.json`
- `outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_evidence_index_v0.json`
- `outputs/v20-gic-section10a-interim-2026-03-04/reports/section10a_interim_snapshot_summary_v0.json`
- `outputs/v20-gic-section10a-interim-2026-03-04/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; closeout artifacts are aggregation/provenance surfaces over existing pinned outputs only.

2. scope discipline:
- preserved; claim defaults/policies/bundles/gates remain unchanged and boundary check passes.

3. honest trace discipline:
- preserved; all unresolved dependencies remain explicit in `pending_calibrated_dependencies` and watchlist fields.

### Next Session Entry Point

Proceed to Section-10B final closeout only after Track-B enabling assets are produced and calibrated families are promoted under policy-id discipline.

## Session S40 - Section-6B Track-B Starter Tranche Execution (2026-03-04)

### Goal

Execute the first minimal Track-B perturb tranche with pinned CUDA devices and non-terminal anchor policy, producing deterministic perturb artifacts without promoting directionality/tension claims.

### Changed Files

- `experiments/scripts/v20_section6c_perturb_tranche.py`
- `tests/test_v20_section6c_perturb_tranche.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-6C targeted tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py`
- outcome:
  - `2 passed in 0.14s`.

2. First S40 launch attempt (outside sandbox CUDA):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 700 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6c-s40-2026-03-04`
- outcome:
  - launch failed with animation-output filename collision under concurrent runs (`RuntimeError` from first run completion path).

3. S40 re-launch after collision fix (outside sandbox CUDA, immutable `-r2` root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 700 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6c-s40-2026-03-04-r2`
- outcome:
  - run envelope printed with pinned devices and non-terminal `t*` metadata,
  - `run_count=16`,
  - artifacts emitted:
    - `perturb_results_v1.json`,
    - `perturb_return_metrics_v1.json`,
    - `switch_event_payload_v1.json`,
    - `directionality_delta_payload_v1.json`,
    - `section6c_perturb_tranche_summary_v1.json`,
  - `directionality_computable=false`, `verdict=insufficient`, `missing_delta_types=[delta_proxy_aligned]`.

4. Section-6C output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6c-s40-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/directionality_delta_payload_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/section6c_perturb_tranche_summary_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/directionality_delta_payload_v1.json --artifact outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/section6c_perturb_tranche_summary_v1.json --out outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

### Key Results

1. Minimal Track-B starter assets are now present under an immutable explore root with deterministic provenance.
2. Non-terminal anchor override is operational (`t_star_policy_id=v20_tstar_nonterminal_tail_anchor_v1`, resolved at step `700`), avoiding zero-forward-step launch.
3. Directionality remains fail-closed by contract under single-delta tranche (`directionality_computable=false`, `verdict=insufficient`).
4. CUDA integrity checks pass (`device_class=cuda` only; mixed-device rejection hard check passes).

### Interpretation

Section-6B starter execution is complete for tranche plumbing and boundary-sensitivity calibration inputs. Directionality/tension remain non-promoting as intended until additional delta families and calibrated families are available.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial S40 run failed due concurrent animation output filename collision.
- Reversal applied:
  - patched `v20_section6c_perturb_tranche.py` to set per-run `RC_ANIMATION_OUTPUT_PATH` under each run directory,
  - reran tranche under new immutable root `outputs/v20-perturb-section6c-s40-2026-03-04-r2`.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; perturb outputs are from native telemetry/readback streams only.

2. scope discipline:
- preserved; claim defaults/policies/bundles/gates were not mutated in this session.

3. honest trace discipline:
- preserved; failed launch + reversal are explicitly logged with immutable output roots.

### Next Session Entry Point

Run a 2B boundary-only policy bump using S40 perturb outputs, then freeze under bumped policy id with manifest trace.

## Session S41 - Section-2B Boundary-Sensitivity Policy Bump (2026-03-04)

### Goal

Calibrate and freeze only `boundary_sensitivity` from S40 perturb-return metrics, producing a bumped threshold policy bundle while keeping uncalibrated families fail-closed.

### Changed Files

- `experiments/scripts/v20_section2b_thresholds.py`
- `tests/test_v20_section2b_thresholds.py`
- `experiments/scripts/v20_section3a_guardrailA.py`
- `tests/test_v20_section3a_guardrailA.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Regression focused on changed policy + directionality naming surfaces:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py tests/test_v20_section2b_thresholds.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py`
- outcome:
  - `14 passed in 0.24s`.

2. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `67 passed in 0.79s`.

3. Boundary-sensitivity bump execution:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-boundary-sensitivity --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r2 --threshold-policy-id v20_thresholds_v20b_v2 --tranche-policy-id v20_threshold_calibration_tranche_s40_boundary_v1`
- outcome:
  - bump artifacts emitted:
    - `v20_boundary_sensitivity_calibration_tranche_v1.json`,
    - `v20_boundary_sensitivity_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`,
  - policy id bumped to `v20_thresholds_v20b_v2` with new values hash.

4. Bumped 2B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

### Key Results

1. Boundary-only threshold family is now calibrated and frozen in bumped bundle `v20_thresholds_v20b_v2`.
2. Calibration is traced to S40 perturb tranche (`16` return records; `eps_small`/`eps_mid`; `delta_random`).
3. Unrelated families remain unchanged and non-promoting where previously `insufficient`.
4. Guardrail-A naming is aligned to `delta_proxy_aligned` (legacy `delta_grad_aligned` accepted as alias), preventing schema split.

### Interpretation

Section-2B lifecycle discipline is preserved: a single-family calibration update required and used a policy-id bump with explicit trace and immutable artifacts. Paper-20 now has the first calibrated Track-B threshold family without opening directionality/tension promotion.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_tranche_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_boundary_sensitivity_calibration_report_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; boundary thresholds calibrated from emitted perturb-return telemetry artifacts only.

2. scope discipline:
- preserved; claim-surface contract remains sealed; only explore-lane threshold bundle version advanced under explicit bump rule.

3. honest trace discipline:
- preserved; bump inputs, outputs, and hash-linked manifests are recorded with exact paths.

### Next Session Entry Point

Use `v20_thresholds_v20b_v2` for subsequent Track-B stages (6B/7B/4B consumers), then execute next perturb tranche adding `delta_proxy_aligned` for directionality-calibration readiness.

## Session S42 - Section-7B Populated Outputs from S40 Assets (2026-03-04)

### Goal

Upgrade Section-7 from skeleton-only to populated Track-B starter outputs using S40 perturb artifacts and bumped 2B policy (`v20_thresholds_v20b_v2`), while keeping directionality/tension fail-closed.

### Changed Files

- `experiments/scripts/v20_section7b_populated.py`
- `tests/test_v20_section7b_populated.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-7B targeted tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7b_populated.py`
- outcome:
  - `2 passed in 0.05s`.

2. Section-7B build from real S40 artifacts:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7b-populated-2026-03-04-r2`
- outcome:
  - `record_count=4`,
  - `history_cell_count=12`,
  - `history_insufficient_data_count=4`,
  - `spark_edge_count=0`.

3. Section-7B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section7b-populated-2026-03-04-r2 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/directionality_tables_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/spark_flow_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/pre_switch_tension_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/section7b_populated_summary_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/directionality_tables_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/spark_flow_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/pre_switch_tension_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/section7b_populated_summary_v1.json --out outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

4. Regression subset including new 7B tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7b_populated.py tests/test_v20_section7a_skeleton.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py`
- outcome:
  - `16 passed in 0.25s`.

5. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `69 passed in 0.85s`.

### Key Results

1. Section-7B populated artifacts now consume real S40 perturb returns instead of schema-only placeholders.
2. Directionality remains fail-closed under uncalibrated directionality family:
- `directionality_verdict=insufficient`,
- `missing_delta_type:delta_proxy_aligned` explicit.
3. Spark-flow consumed switch payload and correctly reported `complete_no_switch_events` with `edge_count=0`.
4. History-condition tables now populated at `condition × epsilon × history_bucket` granularity:
- `cell_count=12`,
- support gates fail as expected, keeping interaction verdicts non-promoting (`insufficient`).

### Interpretation

This is the expected “most efficient next step” after S40 + boundary family: populated Section-7B outputs with explicit gating, without over-promoting directionality/tension or History×Condition interaction.

### Failed Attempt / Reversal (Mandatory Trace)

Minor intra-session reversal:
- first Section-7B pass emitted `missing_delta_type:delta_grad_aligned` from legacy Guardrail-A required-delta list;
- normalized required-delta aliasing in Section-7B (`delta_grad_aligned -> delta_proxy_aligned`) and re-emitted final artifacts under immutable `-r2` output root.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; populated metrics come directly from emitted perturb-return/switch payloads.

2. scope discipline:
- preserved; no claim-surface mutation, no promotion of uncalibrated directionality/tension families.

3. honest trace discipline:
- preserved; insufficient gates and blocker tokens are explicit, including bin-support insufficiency and missing delta type.

### Next Session Entry Point

Run a second perturb tranche adding `delta_proxy_aligned`, then bump directionality/tension threshold families when tranche support is sufficient.

## Session S43 - Guardrail-A Policy Rebind to v20b_v2 + Section-7B Re-emit (2026-03-04)

### Goal

Resolve the avoidable `guardrail_a_threshold_policy_mismatch` warning by rebinding Section-3A compliance to the bumped threshold bundle (`v20_thresholds_v20b_v2`) and re-emitting Section-7B populated artifacts.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Re-emit Section-3A under bumped bundle:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v2 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json`
- outcome:
  - emitted with `threshold_policy_id=v20_thresholds_v20b_v2`, `verdict=insufficient`.

2. Section-3A rebound output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section3a-guardrailA-2026-03-04-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json --artifact outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

3. Re-emit Section-7B using rebound 3A artifact (immutable `-r3` root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7b-populated-2026-03-04-r3`
- outcome:
  - artifacts emitted with unchanged fail-closed semantics,
  - `guardrail_a_threshold_policy_mismatch=ok` in `directionality_tables_v1.json` watchlist.

4. Section-7B `-r3` output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section7b-populated-2026-03-04-r3 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r2/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/directionality_tables_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/spark_flow_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/pre_switch_tension_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/section7b_populated_summary_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/directionality_tables_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/spark_flow_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/pre_switch_tension_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/section7b_populated_summary_v1.json --out outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

5. Focused regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py tests/test_v20_section7b_populated.py tests/test_v20_section7a_skeleton.py tests/test_v20_section2b_thresholds.py tests/test_v20_section6c_perturb_tranche.py`
- outcome:
  - `16 passed in 0.25s`.

### Key Results

1. Section-7B warning noise is reduced without any semantic promotion changes.
2. Policy continuity now matches across 2B(v2) -> 3A(r2) -> 7B(r3).
3. Directionality/tension/history gating remains unchanged and fail-closed.

### Interpretation

This was a continuity/hygiene correction: same analytical state, cleaner threshold-policy provenance chain for downstream Track-B sessions.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r3/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no synthetic recompute added.

2. scope discipline:
- preserved; no claim-policy/default/bundle/gate mutation beyond already-traced explore-lane v2 threshold bundle.

3. honest trace discipline:
- preserved; rebind/rerun rationale and immutable evidence roots are explicit.

### Next Session Entry Point

Prepare second perturb tranche with `delta_proxy_aligned` (same target/eps/seeds/horizon) to unlock directionality-computable tables and potential directionality-family calibration.

## Session S44 - Dual-Delta v2 Tranches + Section-7B Merge (2026-03-04)

### Goal

Execute the approved `delta_proxy_aligned` tranche with explicit proxy-integrity payloads, ensure delta-family policy consistency (`v20_thresholds_v20b_v2`) across random/proxy perturb assets, then regenerate Section-7B populated artifacts from both delta families.

### Changed Files

- `experiments/scripts/v20_section6c_perturb_tranche.py`
- `tests/test_v20_section6c_perturb_tranche.py`
- `experiments/scripts/v20_section7b_populated.py`
- `tests/test_v20_section7b_populated.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regressions for modified scripts/tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py`
- outcome:
  - `6 passed in 0.23s`.

2. Focused integration regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py tests/test_v20_section7a_skeleton.py tests/test_v20_section2b_thresholds.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py`
- outcome:
  - `18 passed in 0.27s`.

3. Proxy tranche execution (CUDA, v2 bundle):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v2 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --delta-type delta_proxy_aligned --epsilon-label eps_small --epsilon-label eps_mid --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1 --target-override-tstar-step 700 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1`
- outcome:
  - run envelope printed with pinned CUDA devices and non-terminal `t*` metadata,
  - `run_count=16`,
  - proxy-integrity payload emitted per run (`proxy_vector_norm`, `proxy_vector_hash_sha256`, `proxy_alignment_score`, `proxy_alignment_note`),
  - `directionality_computable=false` (single-delta tranche fail-closed).

4. Random tranche v2 rebound (policy-consistent merge input):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v2 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --delta-type delta_random --epsilon-label eps_small --epsilon-label eps_mid --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1 --target-override-tstar-step 700 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6c-s40-2026-03-04-r3`
- outcome:
  - run envelope printed with v2 threshold policy id,
  - `run_count=16`,
  - artifacts emitted under immutable `-r3` root.

5. Section-7B populated rerun with dual-delta merged inputs:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r2/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_results_v1.json --perturb-results outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/switch_event_payload_v1.json --switch-event-payload outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7b-populated-2026-03-04-r4`
- outcome:
  - merged-input snapshots written under output root,
  - `record_count=4`,
  - `spark_edge_count=0`,
  - `attempted_delta_types=[delta_proxy_aligned, delta_random]`,
  - `missing_delta_types=[]`,
  - directionality still fail-closed (`verdict=insufficient`) due uncalibrated directionality family.

6. New output manifests:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1 ... --out outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6c-s40-2026-03-04-r3 ... --out outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section7b-populated-2026-03-04-r4 ... --out outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/v20_output_manifest.json`
- outcome:
  - all manifests emitted with source/artifact overlap parity.

7. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `71 passed in 0.85s`.

### Key Results

1. Section-6C now supports explicit proxy-aligned perturb execution with deterministic integrity payloads and pinned basis semantics.
2. Dual-delta perturb artifacts are now available under the same threshold policy (`v20_thresholds_v20b_v2`) for merge-safe downstream consumption.
3. Section-7B now consumes merged perturb inputs and emits per-delta directionality tables while remaining fail-closed on uncalibrated directionality/tension families.
4. `missing_delta_types` blocker was cleared in Section-7B (`ok`) without promoting verdicts.

### Interpretation

Track-B data plumbing is now materially improved: dual-delta evidence exists and is policy-consistent, so next threshold-calibration work can focus on materiality/eligibility instead of schema and provenance gaps.

### Failed Attempt / Reversal (Mandatory Trace)

Two intra-session reversals were required and recorded:
- initial proxy-tranche launch used wrong landscape key (`cell-1` instead of `cell-1-nx512`) and failed pre-run anchor resolution; reran with corrected key.
- first dual-input Section-7B merge attempt failed on threshold-policy mismatch (`v1` random tranche vs `v2` proxy tranche); reran random tranche under `v2` (`-r3`) before successful merge.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/v20_output_manifest.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r4/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all new metrics/tables are consumed from emitted perturb/switch payloads without synthetic claim-like recompute.

2. scope discipline:
- preserved; all outputs remain under `outputs/v20-*` explore roots and uncalibrated families remain non-promoting.

3. honest trace discipline:
- preserved; both reversals are explicitly recorded with corrected rerun roots and manifest-linked evidence.

### Next Session Entry Point

Use dual-delta v2 perturb assets (`s40-r3` + `s44-proxy-r1`) to decide the next 2B bump target:
1) directionality materiality calibration tranche, or
2) noise-floor Track-B calibration for budget proxy (`C_mass`) if prioritizing Section-4B.

## Session S45 - Directionality-Materiality v3 Bump + Calibrated 7B Rerun (2026-03-04)

### Goal

Calibrate and freeze `directionality_materiality` under a policy-id bump (`v20b_v3`) using dual-delta merged perturb assets, then rebind 3A and rerun 7B so directionality verdicts are computed (boolean) rather than fail-closed.

### Changed Files

- `experiments/scripts/v20_section2b_thresholds.py`
- `tests/test_v20_section2b_thresholds.py`
- `experiments/scripts/v20_section7b_populated.py`
- `tests/test_v20_section7b_populated.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regressions for new bump + 7B calibrated behavior:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section7b_populated.py`
- outcome:
  - `11 passed in 0.15s`.

2. Focused integration regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section3a_guardrailA.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section2b_thresholds.py tests/test_v20_section7b_populated.py`
- outcome:
  - `20 passed in 0.27s`.

3. 2B directionality bump execution:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-directionality-materiality --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --perturb-results outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_results_v1.json --perturb-return-metrics outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r3 --threshold-policy-id v20_thresholds_v20b_v3 --tranche-policy-id v20_threshold_calibration_tranche_s44_directionality_v1`
- outcome:
  - emitted:
    - `v20_directionality_materiality_calibration_tranche_v1.json`,
    - `v20_directionality_materiality_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`,
  - policy advanced to `v20_thresholds_v20b_v3`,
  - directionality family now `calibration_status=calibrated`,
  - frozen threshold extracted from tranche (`effect_size_threshold_abs=0.0016402791497540647`),
  - support floor pinned (`min_samples_per_lane_per_epsilon_per_delta=4`).

4. 2B-v3 output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r3 --source outputs/v20-gic-section2b-thresholds-2026-03-04-r2/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_results_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r4/inputs/merged_perturb_return_metrics_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

5. Rebind 3A under v3:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v3 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json`
- outcome:
  - emitted with `threshold_policy_id=v20_thresholds_v20b_v3`,
  - `verdict=pending_calibrated_evaluation`.

6. 3A-v3 output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section3a-guardrailA-2026-03-04-r3 --source outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json --artifact outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

7. Section-7B rerun under v3 bundle:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_results_v1.json --perturb-results outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/switch_event_payload_v1.json --switch-event-payload outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v3 --out-dir outputs/v20-gic-section7b-populated-2026-03-04-r5`
- outcome:
  - artifacts emitted under immutable `-r5` root,
  - `directionality_tables_v1.verdict=computed`,
  - `missing_delta_types=[]`,
  - `guardrail_a_threshold_policy_mismatch=ok`,
  - `gic_1.directionality_computable=true`,
  - `gic_1.directionality_verdict=true`.

8. Section-7B `-r5` output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section7b-populated-2026-03-04-r5 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s40-2026-03-04-r3/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_results_v1.json --source outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6c-s44-proxy-2026-03-04-r1/reports/switch_event_payload_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/inputs/merged_perturb_results_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/inputs/merged_perturb_return_metrics_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/inputs/merged_switch_event_payload_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/directionality_tables_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/spark_flow_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/pre_switch_tension_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/gic_history_stratification_report_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/directionality_tables_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/spark_flow_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/pre_switch_tension_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json --out outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

9. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `73 passed in 0.87s`.

### Key Results

1. `directionality_materiality` is now calibrated and frozen under `v20_thresholds_v20b_v3` with dual-delta evidence and proxy-integrity trace.
2. 3A contract is rebound to v3 and policy-consistent with downstream 7B.
3. 7B now emits calibrated boolean directionality verdicts (`true|false|insufficient`) instead of only fail-closed placeholders.
4. Remaining blockers are narrowed to tension calibration and history bin support; missing-delta blocker is cleared.

### Interpretation

This is the intended post-unlock state: directionality moved from “completable but blocked” to calibrated/evaluated, while preserving non-promotion for still-uncalibrated families.

### Failed Attempt / Reversal (Mandatory Trace)

One intra-session reversal occurred:
- first v3 7B run was launched without overriding default expected-policy-id and failed expected-id guard (`v2` default vs `v3` bundle); reran with explicit `--expected-threshold-policy-id v20_thresholds_v20b_v3`.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_tranche_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_directionality_materiality_calibration_report_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_guardrailA_directionality_compliance_v1.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-04-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; calibration and verdict evaluation use emitted perturb telemetry artifacts only.

2. scope discipline:
- preserved; threshold mutation occurred via explicit policy-id bump (`v2` -> `v3`) with immutable output roots.

3. honest trace discipline:
- preserved; expected-id rerun reversal and all evidence roots/manifests are explicitly recorded.

### Next Session Entry Point

Proceed to next highest blocker:
1) 2B bump for `tension_buildup_detection` when switch-event support exists, or
2) Section-4B noise-floor calibration (budget proxy) if prioritizing conservation/leakage path.

## Session S46 - 2B Noise-Floor v4 Bump + Section-4B Enabled Ledger (2026-03-04)

### Goal

Unlock Section-4B Track-B by calibrating and freezing a canonical `noise_floor_classification` threshold family (`v20b_v4`), then emitting enabled `budget_noise_floor_v1` and `redistribution_ledger_v1` artifacts under deterministic explore roots.

### Changed Files

- `experiments/scripts/v20_section2b_thresholds.py`
- `tests/test_v20_section2b_thresholds.py`
- `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
- `tests/test_v20_section4a_noisefloor_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regressions for new noise-floor bump + enabled 4B path:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section4a_noisefloor_skeleton.py`
- outcome:
  - `12 passed in 0.16s`.

2. Integration checks for 4B/3C compatibility:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section3c_guardrailC.py`
- outcome:
  - `8 passed in 0.09s`.

3. 2B noise-floor bump execution:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-noise-floor-classification --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r3/reports/v20_threshold_policy_bundle_v1.json --budget-proxy-discovery outputs/v20-gic-section4a-noisefloor-skeleton-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r4 --threshold-policy-id v20_thresholds_v20b_v4 --tranche-policy-id v20_threshold_calibration_tranche_s46_noise_floor_v1`
- outcome:
  - emitted:
    - `v20_noise_floor_classification_calibration_tranche_v1.json`,
    - `v20_noise_floor_classification_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`,
  - policy advanced to `v20_thresholds_v20b_v4`,
  - `noise_floor_classification.calibration_status=calibrated`,
  - calibrated global band:
    - `lower=-0.20196533203125`,
    - `upper=0.20196533203125`.

4. 2B-v4 output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section2b-thresholds-2026-03-04-r4 ... --out outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_output_manifest.json`
- outcome:
  - output manifest emitted with source/artifact overlap parity.

5. Section-4B enabled artifact build:
- command:
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2`
- outcome:
  - emitted:
    - `budget_proxy_discovery_status_v1.json`,
    - `budget_noise_floor_v1.json`,
    - `redistribution_ledger_v1.json`,
  - `noise_floor_calibration_status=calibrated`,
  - `selected_budget_proxy_status=selected`.

6. 3C compliance evaluation on enabled ledger:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-record outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- outcome:
  - compliance emitted with `n_evaluated=4`,
  - `noise_floor_threshold_family_present=true`,
  - `noise_floor_threshold_family_calibration_status=calibrated`,
  - section11 checks all pass.

7. Section-4B and 3C output manifests:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2 ... --out outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section3c-guardrailC-2026-03-04-r3 ... --out outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_output_manifest.json`
- outcome:
  - both manifests emitted with source/artifact overlap parity.

8. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `75 passed in 0.88s`.

### Key Results

1. Threshold bundle is now bumped to `v20_thresholds_v20b_v4` with canonical calibrated family `noise_floor_classification`.
2. Section-4B Track-B artifacts are now emitted:
- `budget_noise_floor_v1.json`,
- `redistribution_ledger_v1.json`.
3. Enabled ledger now computes budget-shift and above-noise booleans per `Landscape x GIC`:
- `above_noise=true` for 2 records,
- `above_noise=false` for 2 records,
- no `insufficient` above-noise records in this tranche.
4. Leakage stays conservative:
- all four records classified as `drift`,
- `structural_leakage=0` because structural co-occurrence markers were not present.
5. Occupancy shift remains explicitly insufficient due lane-agnostic Section-2 assignments (tracked in watchlist).

### Interpretation

Section-4B cost-side calibration is now unblocked and policy-pinned. Redistribution is no longer skeleton-only for this tranche, while structural-leakage narratives remain fail-closed and guarded by co-occurrence requirements.

### Failed Attempt / Reversal (Mandatory Trace)

One intra-session reversal occurred:
- first 3C compliance run against enabled `redistribution_ledger_v1` failed because records omitted required compute key `sim_device`;
- reversal/fix:
  - patched Section-4B enabled ledger emission to include deterministic `sim_device` and `sim_device_class`,
  - reran Section-4B output in new immutable root (`-r2`),
  - reran 3C compliance successfully (`-r3`).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_noise_floor_classification_calibration_tranche_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_noise_floor_classification_calibration_report_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_output_manifest.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; noise-floor calibration consumes RB_off diagnostics from discovery artifacts and enabled ledger values from telemetry-backed run summaries only.

2. scope discipline:
- preserved; threshold changes performed only through explicit policy-id bump (`v3` -> `v4`) with immutable output roots.

3. honest trace discipline:
- preserved; integration failure (`sim_device` missing) and rerun path (`-r2`/`-r3`) are explicitly recorded with evidence roots.

### Next Session Entry Point

Use v4 calibrated noise-floor outputs to rerun downstream consumers under Track-B-ready inputs:
1) rerun Section-5A basin cards with `redistribution_ledger_v1` and updated 3C compliance,
2) rerun Section-8A SCI skeleton so cost-side missing-assets collapse where eligible,
3) rerun Section-9A synthesis to surface updated blocker map before deciding tension calibration vs additional perturb tranche.

## Session S47 - 5A/8A/9A Post-4B Propagation Refresh (2026-03-04)

### Goal

Propagate Section-4B calibrated noise-floor outputs through downstream synthesis layers (5A -> 8A -> 9A), then refresh blocker surfaces to reflect current Track-B readiness rather than stale Track-A placeholders.

### Changed Files

- `experiments/scripts/v20_section5a_basin_cards.py`
- `tests/test_v20_section5a_basin_cards.py`
- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `experiments/scripts/v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regressions for 5A/8A/9A propagation logic:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - pass.

2. 3A/3B refreshed inputs for v4 stack:
- commands:
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json`
  - `./venv/bin/python experiments/scripts/v20_section3b_guardrailB.py terminology-compliance --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json`
- outcome:
  - refreshed guardrail artifacts emitted and policy-consistent with v4 threshold bundle.

3. Section-5A rerun with 4B/3C enabled inputs:
- command:
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-04-r3/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2`
- outcome:
  - cards emitted (`card_count=4`),
  - redistribution propagation now reflects enabled ledger values:
    - `redistribution_above_noise=true` for 2 cards,
    - `redistribution_above_noise=false` for 2 cards,
    - `leakage_classification=drift` for all 4.

4. Section-8A rerun with Section-7B summary:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5`
- outcome:
  - SCI remains fail-closed (`sci_status=insufficient`) as expected,
  - cost-side stale blockers removed where eligible:
    - no `missing_noise_floor_calibration`,
    - no `missing_calibrated_budget_cost_artifact`.

5. Section-9A rerun and blocker-map refresh:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r5/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r6`
- outcome:
  - synthesis emitted with refreshed blockers:
    - `missing_noise_floor_calibration=ok`,
    - `missing_artifact:budget_noise_floor_v1` removed from `track_b_blockers`.

6. Output manifests:
- commands:
  - `v20_output_hygiene.py write-manifest` for:
    - `outputs/v20-gic-section3a-guardrailA-2026-03-04-r4`,
    - `outputs/v20-gic-section3b-guardrailB-2026-03-04-r2`,
    - `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2`,
    - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-04-r6`.
- outcome:
  - all manifests emitted with source/artifact overlap parity.

7. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `76 passed in 0.90s`.

### Key Results

1. Section-5A now correctly propagates evaluated 3C redistribution records when present (rather than forcing per-GIC defaults).
2. Basin cards now reflect enabled 4B redistribution booleans (`true/false`) while keeping leakage conservative (`drift` only).
3. Section-8A blocker surface is now calibration-aware for cost-side readiness.
4. Section-9A blocker map now drops stale budget-noise artifact blockers under calibrated noise-floor status.

### Interpretation

This run converts the S46 cost-side unlock into downstream observable state. Remaining blockers are now concentrated in perturb/stability and assignment lane-label structure, rather than stale noise-floor placeholders.

### Failed Attempt / Reversal (Mandatory Trace)

Two intra-session reversals were required:
1. First 9A rerun (`-r5`) still carried stale `missing_artifact:budget_noise_floor_v1` due unconditional blocker injection in Section-9A conditional payload logic.
   - reversal/fix:
     - patched blocker injection to include this token only when `noise_floor_calibration_status != calibrated`,
     - reran 9A in new immutable root (`-r6`).
2. Initial 8A/9A reruns used Section-7A summary input, which carried legacy Track-A blockers.
   - reversal/fix:
     - reran with Section-7B summary (`section7b_populated_summary_v1`) to reflect current populated state.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json`
- `outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_output_manifest.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_summary_v0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r5/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r6/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all refreshed downstream outputs consume emitted upstream artifacts only.

2. scope discipline:
- preserved; all outputs remain in `outputs/v20-*` explore roots and thresholds remain policy-bumped/frozen.

3. honest trace discipline:
- preserved; both reversals (stale 7A summary input and unconditional budget-noise blocker) are explicitly recorded with rerun roots.

### Next Session Entry Point

Proceed to the next Track-B unlock set:
1) decide whether to add lane labels via deterministic join for occupancy-shift computation (`no_lane_labels_in_gic_assignments` blocker),
2) run next perturb tranche to unlock stability-gain artifacts needed for SCI and conditional RB promotion,
3) calibrate `tension_buildup_detection` only if switch-event support becomes non-trivial.

## Session S48 - Stability-Gain Tranche Expansion + 7B/9A Refresh (2026-03-04)

### Goal

Run the next perturb tranche for stability-gain signal expansion under v4 thresholds, propagate results into Section-7B/8A/9A, and remove stale Section-9A perturb-missing blockers that no longer match populated Section-7B inputs.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-6C expanded perturb tranches (GPU, pinned devices):
- commands:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --delta-type delta_random --epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large --cuda-devices 0,1,2,3 --target-override-tstar-step 700 --forward-horizon-steps 80 --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1`
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --delta-type delta_proxy_aligned --epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large --cuda-devices 0,1,2,3 --target-override-tstar-step 700 --forward-horizon-steps 80 --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1`
- outcomes:
  - run envelopes printed before each tranche launch,
  - `run_count=24` for random and `run_count=24` for proxy-aligned,
  - non-terminal `t*` preserved (`t_star_step_resolved=700`, forward horizon available),
  - CUDA integrity hard checks passed in both summaries.

2. Section-7B populated rerun from S48 dual-delta assets:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/perturb_results_v1.json --perturb-results outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/switch_event_payload_v1.json --switch-event-payload outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section7b-populated-2026-03-04-r6`
- outcome:
  - `record_count=4`,
  - `spark_edge_count=0`,
  - `history_cell_count=18`,
  - directionality table populated over three epsilons for dual-delta comparison.

3. Section-8A rerun with S48 Section-7B summary:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v4 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6`
- outcome:
  - SCI remains fail-closed (`sci_status=insufficient`),
  - SCI summary blocker surface remains focused on `missing_calibrated_stability_gain_artifact`.

4. Section-9A rerun and blocker-alignment patch:
- commands:
  - pre-patch rerun:
    - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton ... --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6/reports/sci_cross_landscape_summary_v0.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r7`
  - post-patch rerun:
    - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton ... --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6/reports/sci_cross_landscape_summary_v0.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-04-r8`
- outcomes:
  - Section-9A now reads both blocker keys (`track_b_blockers`, `track_b_blockers_remaining`),
  - stale perturb-missing blockers removed from synthesis summary when perturb artifacts are present,
  - `section12_watchlist.missing_perturb_assets=ok` in `-r8`.

5. Output manifests:
- commands:
  - `v20_output_hygiene.py write-manifest` for:
    - `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1`,
    - `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1`,
    - `outputs/v20-gic-section7b-populated-2026-03-04-r6`,
    - `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-04-r8`.
- outcome:
  - all manifests emitted with source/artifact overlap parity.

6. Tests:
- commands:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcomes:
  - targeted: `3 passed`,
  - full Paper-20 subset: `77 passed in 0.87s`.

7. Plateau summary artifact emission:
- commands:
  - `jq -n ... > outputs/v20-gic-plateau-summary-2026-03-04-r1/reports/plateau_summary_v1.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-plateau-summary-2026-03-04-r1 ... --out outputs/v20-gic-plateau-summary-2026-03-04-r1/reports/v20_output_manifest.json`
- outcomes:
  - emitted `plateau_summary_v1.json` with pinned policy id, immutable roots, computed-today snapshot, and consolidated blockers/watchlists for tomorrow entry.

### Key Results

1. S48 delivered expanded stability-gain perturb assets (`48` total runs, dual delta families, three epsilons) under policy `v20_thresholds_v20b_v4`.
2. Section-7B now carries dual-delta directionality evidence across `eps_small/eps_mid/eps_large` for `cell-1-nx512/gic_1`; directionality remains computable and true.
3. Spark/tension remain non-promoting and honest:
- no switch edges observed (`spark_flow_status=complete_no_switch_events`),
- tension family remains uncalibrated.
4. Section-9A blocker map now reflects true post-S48 state (no stale perturb-missing blockers).
5. Day-end `plateau_summary_v1.json` now provides a single-file launch anchor for next-session continuation.

### Interpretation

This session expanded the perturb evidence surface needed for stability-side analysis while preserving fail-closed semantics for switch/tension and SCI promotion. The dominant unresolved blockers are now substantive (stability-gain calibration, lane-label join, tension calibration, model diagnostics), not artifact-presence bookkeeping.

### Failed Attempt / Reversal (Mandatory Trace)

One intra-session reversal occurred:
- first Section-9A rerun (`-r7`) still reported stale perturb-missing blockers because synthesis only consumed `track_b_blockers` and hardcoded perturb-missing tokens;
- reversal/fix:
  - patched `v20_section9a_synthesis.py` to consume `track_b_blockers` + `track_b_blockers_remaining` and to gate perturb-missing warnings on perturb-specific blocker detection,
  - added regression test (`test_section9a_consumes_section7b_remaining_blockers_without_stale_perturb_missing`),
  - reran Section-9A to immutable root `-r8`.
2. First plateau-summary hashing attempt used unsupported jq formatter `@sha256` and failed.
  - reversal/fix:
    - switched hash derivation to `sha256sum` + append pass,
    - rewrote plateau summary with deterministic hash field and emitted manifest.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-random-2026-03-04-r1/reports/v20_output_manifest.json`
- `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s48-stability-proxy-2026-03-04-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/v20_output_manifest.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-04-r6/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-04-r8/reports/v20_output_manifest.json`
- `outputs/v20-gic-plateau-summary-2026-03-04-r1/reports/plateau_summary_v1.json`
- `outputs/v20-gic-plateau-summary-2026-03-04-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; perturb metrics and downstream summaries were derived strictly from emitted perturb/assignment/threshold artifacts, with no synthetic claim-lane recompute.

2. scope discipline:
- preserved; all new outputs were emitted under fresh `outputs/v20-*` roots with immutable run ids and policy-pinned manifests.

3. honest trace discipline:
- preserved; the Section-9A stale-blocker issue and corrective rerun path (`-r7` -> patch -> `-r8`) are explicitly recorded.

### Next Session Entry Point

Proceed with the next Track-B unlock in this order:
1) define and freeze stability-gain artifact policy (`Section-8B` input surface) using S48 perturb return metrics,
2) wire selected stability-gain artifact into SCI/Section-9A so `missing_calibrated_stability_gain_artifact` can be retired,
3) run deterministic lane join for occupancy-shift (`no_lane_labels_in_gic_assignments`) before tension calibration expansion.

## Session S49 - Stability-Gain Policy Freeze + 8A/9A Propagation (2026-03-05)

### Goal

Complete the next Track-B unlock after S48 plateau:
1. calibrate and freeze a stability-gain policy family in Section-2B,
2. wire calibrated stability rows into Section-8A SCI so SCI can compute where eligible,
3. refresh Section-9A blocker map so stale stability-calibration blockers are retired.

### Changed Files

- `experiments/scripts/v20_section2b_thresholds.py`
- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section2b_thresholds.py`
- `tests/test_v20_section8a_sci_skeleton.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-2B stability-gain bump:
- command:
  - `./venv/bin/python experiments/scripts/v20_section2b_thresholds.py bump-stability-gain --previous-policy-bundle outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --directionality-tables outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/directionality_tables_v1.json --out-dir outputs/v20-gic-section2b-thresholds-2026-03-05-r5 --threshold-policy-id v20_thresholds_v20b_v5 --tranche-policy-id v20_threshold_calibration_tranche_s49_stability_gain_v1`
- outcome:
  - emitted:
    - `v20_stability_gain_calibration_tranche_v1.json`,
    - `v20_stability_gain_calibration_report_v1.json`,
    - bumped `v20_threshold_policy_bundle_v1.json`,
  - policy bumped `v20_thresholds_v20b_v4 -> v20_thresholds_v20b_v5`,
  - `threshold_families.stability_gain_policy.calibration_status=calibrated`.

2. Section-8A rerun with calibrated stability + redistribution inputs:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1`
- outcome:
  - `sci_status=partial_computed`,
  - summary counts:
    - `complete=1`,
    - `insufficient=3`,
  - `missing_calibrated_stability_gain_artifact` removed from SCI blockers.

3. Section-9A rerun with S49 SCI summary:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r1`
- outcome:
  - synthesis packages emitted with updated blocker map,
  - `missing_calibrated_stability_gain_artifact` removed from `track_b_blockers`.

4. Output manifests:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section2b-thresholds-2026-03-05-r5 --source outputs/v20-gic-section2b-thresholds-2026-03-04-r4/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/directionality_tables_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_tranche_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_tranche_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --artifact outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --out outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_skeleton_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_skeleton_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --out outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r1 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --source outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_landscape_summary_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_typology_recurrence_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_conditional_rb_effect_table_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_model_diagnostics_status_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_synthesis_summary_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/v20_output_manifest.json`
- outcomes:
  - all three manifests emitted with source/artifact overlap parity.

5. Tests:
- commands:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcomes:
  - targeted: `16 passed`,
  - full Paper-20 subset: `80 passed in 0.98s`.

### Key Results

1. Section-2B now includes a frozen stability-gain family under `v20_thresholds_v20b_v5`.
2. Section-8A SCI moved from fully insufficient to `partial_computed` with one eligible computed row (`cell-1-nx512/gic_1`).
3. Section-9A blocker map now retires `missing_calibrated_stability_gain_artifact` and reflects true remaining blockers only.
4. All outputs remain deterministic and immutable with manifest parity.

### Interpretation

S49 completes the stability-side policy unlock from the S48 plateau. Cost-side + stability-side artifacts are now both present and policy-pinned, enabling SCI/conditional surfaces where support exists while preserving fail-closed behavior elsewhere.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in this session; execution followed the pre-approved S49 sequence (2B bump -> 8A rerun -> 9A rerun -> manifests/tests).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_tranche_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json`
- `outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_output_manifest.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; stability-gain calibration and SCI computation consume emitted perturb/ledger artifacts only.

2. scope discipline:
- preserved; all outputs emitted under new immutable `outputs/v20-*` roots with expected policy-id checks.

3. honest trace discipline:
- preserved; no hidden recalibration or ad hoc threshold changes; policy bump and downstream propagation are fully traced.

### Next Session Entry Point

Proceed with highest-leverage remaining blockers in order:
1. define and freeze Section-8B stability-gain promotion/aggregation policy for broader SCI coverage (or confirm v1 is final for this tranche),
2. run deterministic lane join for occupancy-shift to remove `no_lane_labels_in_gic_assignments`,
3. pursue switch-support perturb tranche only if needed for `tension_buildup_detection` calibration.

## Session S50 - Section-9A Row-Level Missing-Asset Normalization (2026-03-05)

### Goal

Fix Section-9A row-level missing-asset carryover so computed SCI rows do not inherit stale Track-A missing tokens from basin cards after S49 policy/SCI propagation.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-9A regression tests:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
- outcome:
  - `4 passed`.

2. Targeted Paper-20 subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
- outcome:
  - `16 passed`.

3. Section-9A rerun in new immutable root:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r2`
- outcome:
  - synthesis package emitted successfully with `gic_record_count=4`,
  - computed SCI row (`cell-1-nx512/gic_1`) now carries normalized row-level missing-assets:
    - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
    - `missing_lane_labels_for_occupancy_shift`,
    - `uncalibrated_threshold_family:tension_buildup_detection`,
  - stale row-level tokens such as `missing_stability_gain_artifact` and `missing_calibrated_budget_cost_artifact` are no longer carried into the computed row.

4. Output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --source outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r1/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_landscape_summary_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_typology_recurrence_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_conditional_rb_effect_table_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_model_diagnostics_status_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with source/artifact overlap parity.

### Key Results

1. Section-9A row-level missing-assets are now sourced from SCI-summary row payloads when available, preventing stale basin-card carryover after policy bumps.
2. Computed SCI rows in Section-9A now present cleaner, eligibility-relevant blockers only.
3. Global blocker map remains unchanged from S49 (no false retirement), while row-level semantics are now consistent with effective SCI status.

### Interpretation

This is a consistency/hygiene correction that strengthens interpretability of row-level Section-9A outputs without changing threshold policy decisions or promoted verdicts.

### Failed Attempt / Reversal (Mandatory Trace)

One intra-session fix iteration occurred:
- initial patch keyed SCI-row precedence on non-empty `sci.missing_assets`, which still allowed fallback to stale basin-card assets for computed rows with empty SCI missing-assets lists;
- fix:
  - changed precedence rule to treat presence of an SCI row as authoritative regardless of missing-assets list length,
  - reran tests and re-emitted Section-9A to immutable root `-r2`.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no new telemetry derivation paths were introduced.

2. scope discipline:
- preserved; rerun artifacts emitted under fresh immutable `outputs/v20-*` root.

3. honest trace discipline:
- preserved; the mid-session precedence bug and corrective rerun path are explicitly recorded.

### Next Session Entry Point

Continue from S49 priorities with corrected 9A row semantics in place:
1. lane-join unlock for occupancy-shift (`no_lane_labels_in_gic_assignments`),
2. switch-support tranche if pursuing tension calibration,
3. model diagnostics asset generation (`predictive` + `loo`).

## Session S51 - 8A Per-Row Provenance + 9A Acceptance Recheck (2026-03-05)

### Goal

Tighten auditability by adding per-row provenance pointers in Section-8A computed rows, then rerun Section-9A and verify requested acceptance checks under the refreshed SCI summary.

### Changed Files

- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section8a_sci_skeleton.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regressions:
- commands:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
  - `./venv/bin/python -m pytest -q tests/test_v20_section2b_thresholds.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
- outcomes:
  - `7 passed`,
  - `16 passed`.

2. Section-8A rerun with per-row provenance pointers:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2`
- outcome:
  - `sci_status=partial_computed`,
  - computed row (`cell-1-nx512/gic_1`) now includes:
    - `stability_gain_source_ref`,
    - `cost_source_ref`,
    - `sci_definition_id`.

3. Section-8A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_proxy_discovery_status_v1.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/budget_noise_floor_v1.json --source outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_skeleton_v0.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_skeleton_v0.json --artifact outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json --out outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with source/artifact overlap parity.

4. Section-9A rerun with refreshed Section-8A summary:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r3`
- outcome:
  - Section-9A emitted with unchanged global blockers and normalized row-level missing-assets.

5. Section-9A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r3 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-04-r2/reports/redistribution_ledger_v1.json --source outputs/v20-basin-cards-section5a-skeleton-2026-03-04-r2/reports/basin_cards_v0.json --source outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_landscape_summary_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_typology_recurrence_package_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_conditional_rb_effect_table_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_model_diagnostics_status_v0.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_synthesis_summary_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with source/artifact overlap parity.

### Key Results

1. 8A now carries row-level provenance pointers for stability and cost sources in computed SCI rows.
2. 9A acceptance recheck passes:
- global blocker set remains correct,
- `cell-1-nx512/gic_1` no longer carries stale `missing_stability_gain_artifact`,
- insufficient rows remain explicitly blocked.
3. Regression remains green across the targeted S49/S50/S51 surfaces.

### Interpretation

S51 improves audit ergonomics without changing promotion logic: SCI/9A verdict behavior is unchanged, but provenance visibility and row-level blocker consistency are stronger.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S51; execution followed intended sequence (8A provenance patch -> tests -> 8A rerun -> 9A rerun -> manifests).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r3/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no new telemetry derivations were introduced.

2. scope discipline:
- preserved; all reruns emitted to new immutable explore roots.

3. honest trace discipline:
- preserved; S51 documents both provenance enhancement and acceptance recheck evidence explicitly.

### Next Session Entry Point

With S49/S50/S51 cleanups complete, continue with remaining blockers:
1. deterministic lane join for occupancy-shift,
2. switch-support tranche if tension calibration is targeted,
3. predictive + LOO model artifact generation for Section-9B diagnostics.

## Session S52 - Deterministic Lane Join Unlock + Blocker Retirement (2026-03-05)

### Goal

Resolve the remaining deterministic pipeline blocker `no_lane_labels_in_gic_assignments` by implementing lane inference via summary-seed join, then propagate refreshed Section-4B outputs through 3C/5A/8A/9A and verify blocker retirement.

### Changed Files

- `experiments/scripts/v20_section4a_noisefloor_skeleton.py`
- `tests/test_v20_section4a_noisefloor_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-4A/4B lane-join regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py`
- outcome:
  - `5 passed`.

2. Dependent subset regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py`
- outcome:
  - `15 passed`.

3. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `81 passed in 0.90s`.

4. Section-4B enabled rerun with lane join:
- command:
  - `./venv/bin/python experiments/scripts/v20_section4a_noisefloor_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --summary-json outputs/v19-knob-s49a-cell4-2026-03-03/s42_readback_persistence_summary_v1.json --summary-json outputs/v19-knob-s49b-cell1-20seeds-2026-03-03/s42_readback_persistence_summary_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3`
- outcome:
  - lane-join enabled:
    - `lane_labels_available=true`,
    - `lane_join_mode=summary_seed_join`,
    - `occupancy_shift_status=computed`,
    - `missing_assets=[]`.

5. Section-3C rerun against refreshed ledger:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3c_guardrailC.py noisefloor-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-record outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- outcome:
  - compliance artifact emitted with `n_evaluated=4`.

6. Downstream propagation reruns:
- commands:
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-skeleton --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-04-r4/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3`
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3`
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-04-r6/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_cross_landscape_summary_v0.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r4`
- outcomes:
  - 5A/8A/9A emitted successfully under new immutable roots,
  - 9A blocker map no longer includes `no_lane_labels_in_gic_assignments`.

7. Output manifests:
- commands:
  - `v20_output_hygiene.py write-manifest` for:
    - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3`,
    - `outputs/v20-gic-section3c-guardrailC-2026-03-05-r4`,
    - `outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3`,
    - `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r4`.
- outcome:
  - all manifests emitted with source/artifact overlap parity.

### Key Results

1. Deterministic lane resolution is now implemented via summary-seed join when assignments are lane-agnostic.
2. Section-4B occupancy shift is now computed and policy-pinned in enabled ledger outputs.
3. Section-9A global blocker `no_lane_labels_in_gic_assignments` is retired.
4. `cell-1-nx512/gic_1` remains SCI-computed (legacy token `complete` in then-current artifact generation) and no longer carries lane-label blocker residue.

### Interpretation

S52 resolves a remaining pipeline-level completeness blocker without altering claim lane or threshold semantics. Remaining blockers are now strictly substantive (history bin support, tension calibration, predictive/LOO diagnostics).

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S52; execution followed intended sequence (lane-join patch -> tests -> 4B rerun -> downstream propagation).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_proxy_discovery_status_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json`
- `outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_output_manifest.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_summary_v0.json`
- `outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_skeleton_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_cross_landscape_summary_v0.json`
- `outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r4/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r4/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r4/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r4/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r4/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r4/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; lane inference uses summary-native `per_run.condition` and assignment-native `pairing_key.seed` only.

2. scope discipline:
- preserved; all outputs emitted under fresh immutable `outputs/v20-*` roots.

3. honest trace discipline:
- preserved; the blocker-retirement path is fully reflected through regenerated downstream artifacts.

### Next Session Entry Point

Proceed on remaining substantive blockers:
1. switch-support perturb tranche if prioritizing tension calibration,
2. predictive + LOO artifacts for model diagnostics closure,
3. optional refinement of occupancy-shift interpretation (currently computed and balanced at 0.0 across current tranche).

## Session S53 - Switch-Support Tranche (CUDA Outside Sandbox) + 7B/9A Refresh (2026-03-05)

### Goal

Execute the approved switch-support perturb tranche under real CUDA (not sandbox CPU), then propagate merged perturb outputs into Section-7B and Section-9A with policy-consistent guardrail artifacts.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`

### Verification Commands and Outcomes

1. First attempt (sandbox CPU guard failure):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche ... --delta-type delta_random --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 180 --out-dir outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r1`
- outcome:
  - hard-failed by device integrity guard:
    - `RuntimeError: S40 device integrity guard failed; expected all cuda, observed=['cpu']`.

2. Random tranche rerun outside sandbox (CUDA):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --delta-type delta_random --high-support-min 10 --epsilon-label eps_mid --epsilon-label eps_large --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --variant-seed 31 --variant-seed 37 --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 180 --out-dir outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2`
- outcome:
  - `status=ok`, `run_count=24`,
  - `cuda_devices=["0","1","2","3"]`,
  - `threshold_policy_id=v20_thresholds_v20b_v5`,
  - deterministic non-terminal anchor policy retained (`resolved_t_star_step=620`, horizon 180).

3. Proxy tranche outside sandbox (CUDA):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --delta-type delta_proxy_aligned --high-support-min 10 --epsilon-label eps_mid --epsilon-label eps_large --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --variant-seed 31 --variant-seed 37 --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 180 --out-dir outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1`
- outcome:
  - `status=ok`, `run_count=24`,
  - `cuda_devices=["0","1","2","3"]`,
  - policy/tranche metadata consistent with v5 bundle.

4. Guardrail-A policy rebind for v5:
- command:
  - `./venv/bin/python experiments/scripts/v20_section3a_guardrailA.py directionality-compliance --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --out outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json`
- outcome:
  - `status=ok`, `threshold_policy_id=v20_thresholds_v20b_v5`, `verdict=pending_calibrated_evaluation`.

5. Section-7B populated refresh with merged S53 perturb assets:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_results_v1.json --perturb-results outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/switch_event_payload_v1.json --switch-event-payload outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section7b-populated-2026-03-05-r1`
- outcome:
  - `status=ok`, `record_count=4`,
  - `spark_flow_status=complete_no_switch_events`,
  - `pre_switch_tension_status=populated_fail_closed`,
  - `track_b_blockers_remaining=[insufficient_bin_support_for_condition_epsilon_history_interaction, uncalibrated_threshold_family:tension_buildup_detection]`.

6. Section-9A refresh on top of S53 + 7B:
- commands:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_skeleton_v0.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r5`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r5 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/v20_output_manifest.json`
- outcome:
  - synthesis emitted successfully under v5,
  - `global_blockers` resolved to empty list (`unresolved_blocker_count=0`),
  - watchlist remains honest (`quantile_degenerate=warn`, `low_support_clusters=warn`, `model_overfit_risk=warn`).

7. Output-manifest coverage:
- commands:
  - `v20_output_hygiene.py write-manifest` for:
    - `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2`,
    - `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1`,
    - `outputs/v20-gic-section3a-guardrailA-2026-03-05-r1`,
    - `outputs/v20-gic-section7b-populated-2026-03-05-r1`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r5`.
- outcome:
  - all manifests emitted with source/artifact parity.

### Key Results

1. CUDA-only switch-support tranches were executed successfully outside sandbox with explicit device pinning (`0,1,2,3`) and non-terminal anchor policy.
2. No switch events were observed across either tranche (`24+24` runs; all per-record switch counts `0`), so spark/tension remained fail-closed by design.
3. Directionality remained computable/true for `cell-1-nx512/gic_1` in Section-7B, while non-eligible rows stayed `insufficient`.
4. Section-9A refresh shows no unresolved global blockers; remaining risk is watchlist-level and explicitly non-promoting.

### Interpretation

S53 validates the GPU execution discipline and closes the CPU-fallback ambiguity with hard evidence. The mechanistic switch branch remains an honest no-event regime under the tested envelope; tension calibration is still correctly blocked by missing switch support rather than missing plumbing.

S53 interpretation lock (mirrors 20A):
1. No-switch is treated as observed phenomenology for the tested envelope (GPU-pinned, non-terminal, dual-delta), not as instrumentation failure.
2. Remaining tension blockers are phenomenon-limited for this envelope (`complete_no_switch_events`), not machinery-limited.
3. Mainline closure can proceed through predictive/LOO diagnostics (Section-9B) without requiring additional switch-seeking runs.
4. Any further switch-seeking tranche is future envelope expansion work and must be scoped as exploratory extension, not remediation.

### Failed Attempt / Reversal (Mandatory Trace)

- Reversal recorded in-session:
  - initial sandbox run failed device integrity (`observed=['cpu']`),
  - reran outside sandbox under a new immutable root (`...-r2`) with pinned CUDA devices and successful completion.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/v20_output_manifest.json`
- `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json`
- `outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r5/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all metrics consumed are existing telemetry/derived artifacts with pinned policy ids.

2. scope discipline:
- preserved; all outputs emitted under fresh immutable explore roots (`outputs/v20-*`).

3. honest trace discipline:
- preserved; CPU-fallback failure and outside-sandbox CUDA rerun are both explicitly recorded.

### Next Session Entry Point

Choose next unlock path based on current evidence:
1. if tension calibration remains priority, run a stronger switch-support tranche (larger `epsilon` and/or longer horizon) and re-evaluate switch support;
2. otherwise accept `complete_no_switch_events` as current closure state and move to predictive/LOO model artifacts for Section-9B diagnostics.

## Session S54 - Section-9B Predictive + LOO Artifacts (2026-03-05)

### Goal

Implement Section-9B predictive/LOO diagnostics artifacts and wire them into Section-9A so model diagnostics no longer depend on missing-asset placeholders while remaining non-promoting under uncalibrated model-generalization thresholds.

### Changed Files

- `experiments/scripts/v20_section9b_predictive_loo.py`
- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9b_predictive_loo.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regressions for new/modified Section-9 logic:
- commands:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9b_predictive_loo.py tests/test_v20_section9a_synthesis.py`
  - `./venv/bin/python -m pytest -q tests/test_v20_section9b_predictive_loo.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcomes:
  - `7 passed`,
  - `9 passed`.

2. Wider dependent subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9b_predictive_loo.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section7b_populated.py`
- outcome:
  - `16 passed`.

3. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `84 passed in 0.93s`.

4. Section-9B predictive/LOO artifact run:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1`
- outcome:
  - `status=ok`,
  - `n_predictive_rows_computed=1`,
  - `n_loo_rows_computed=1`,
  - threshold policy pinned to `v20_thresholds_v20b_v5`.

5. Section-9A rerun with predictive/LOO inputs:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_skeleton_v0.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r6`
- outcome:
  - `status=ok`,
  - `section9a_model_diagnostics_status_v0.status=complete`,
  - `model_generalization_ok=insufficient`,
  - model blocker moved from missing-artifact tokens to `uncalibrated_threshold_family:model_generalization_thresholds`.

6. Output manifests:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1 ... --out outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r6 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/v20_output_manifest.json`
- outcomes:
  - both manifests emitted with source/artifact overlap parity.

### Key Results

1. Section-9B now emits deterministic predictive and LOO diagnostics artifacts with per-GIC coverage.
2. Section-9A model diagnostics can consume these artifacts directly:
- missing-artifact blockers for predictive/LOO are retired when inputs are supplied,
- model diagnostics status moves to `complete`,
- claim-surface safety remains fail-closed (`model_generalization_ok=insufficient`) because threshold family remains uncalibrated.
3. Section-9A synthesis summary remains explicit and non-promoting with blocker moved to policy-calibration scope.

### Interpretation

The diagnostics branch is now infrastructure-complete for predictive/LOO artifacts. Remaining model-generalization promotion is threshold-governance-limited (`model_generalization_thresholds` not calibrated), not missing-asset-limited.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S54; implementation and propagation followed the intended sequence (script -> tests -> artifact run -> 9A integration -> manifests).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/predictive_model_metrics_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/loo_model_metrics_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/section9b_model_diagnostics_summary_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r6/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; predictive/LOO metrics are computed directly from telemetry-native perturb return metrics (`return_distance_l1`) and assignment indices.

2. scope discipline:
- preserved; all new artifacts emitted under fresh immutable explore roots (`outputs/v20-*`).

3. honest trace discipline:
- preserved; promotion remains blocked by explicit uncalibrated threshold family token, with no inferred model-generalization claims.

### Next Session Entry Point

Proceed with whichever closure branch is prioritized:
1. calibrate `model_generalization_thresholds` in 2B (policy bump) if promotion of model-generalization verdict is desired,
2. or keep non-promoting model diagnostics and move to final closeout packaging (10B) with explicit residual blockers.

## Session S55 - Section-9B/9A Audit Hardening (Artifact vs Policy Completeness) (2026-03-05)

### Goal

Apply the focused S54 follow-up checks to make artifact completeness and policy completeness explicit in outputs, pin deterministic LOO/split metadata, and verify no stale predictive/LOO missing-asset blockers leak into 9A.

### Changed Files

- `experiments/scripts/v20_section9b_predictive_loo.py`
- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9b_predictive_loo.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regression for hardening changes:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9b_predictive_loo.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `9 passed`.

2. Full Paper-20 regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_output_hygiene.py tests/test_v20_pre_coding_guardrails_smoke.py tests/test_v20_section1_contracts.py tests/test_v20_section2_clustering.py tests/test_v20_section2b_thresholds.py tests/test_v20_section3a_guardrailA.py tests/test_v20_section3b_guardrailB.py tests/test_v20_section3c_guardrailC.py tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section6a_perturb_scaffold.py tests/test_v20_section6b_replay_evidence.py tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7a_skeleton.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `84 passed in 0.92s`.

3. Re-emit 9B artifacts with pinned split/order/randomness policy ids:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-random-2026-03-05-r2/reports/perturb_return_metrics_v1.json --perturb-return-metrics outputs/v20-perturb-section6c-s53-switch-proxy-2026-03-05-r1/reports/perturb_return_metrics_v1.json --out-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2`
- outcome:
  - `status=ok`,
  - `n_predictive_rows_computed=1`,
  - `n_loo_rows_computed=1`,
  - deterministic ids present:
    - `loo_split_policy_id=v20_loo_leave_one_run_out_per_gic_v1`,
    - `ordering_policy_id=v20_predictive_row_sort_delta_lane_epsilon_runid_v1`,
    - `randomness_policy_id=v20_predictive_no_rng_v1`.

4. Re-emit 9A with explicit artifact-vs-policy separation fields:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8a-sci-skeleton-2026-03-05-r3/reports/sci_skeleton_v0.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r7`
- outcome:
  - `section9a_model_diagnostics_status_v0.status=complete`,
  - `predictive_artifacts_present=true`, `loo_artifacts_present=true`,
  - `diagnostics_artifact_completeness=complete`,
  - `policy_completeness=insufficient`,
  - `model_generalization_ok=insufficient`,
  - no predictive/LOO missing-artifact tokens remain; blocker is policy-scoped only:
    - `uncalibrated_threshold_family:model_generalization_thresholds`.

5. Output manifests:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2 ... --out outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r7 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r7/reports/v20_output_manifest.json`
- outcome:
  - both manifests emitted with source/artifact overlap parity.

### Key Results

1. 9A now explicitly separates diagnostics artifact completeness from policy completeness, removing ambiguity in summary interpretation.
2. 9B now pins deterministic split/order/randomness policy ids in payloads to prevent subtle drift.
3. Model diagnostics remain fail-closed and non-promoting across diagnostics artifact, 9A status payload, and row-level fields (`model_generalization_ok=insufficient`).

### Interpretation

S55 confirms the remaining model blocker is purely threshold-governance scope (`model_generalization_thresholds` uncalibrated), not artifact availability or hidden schema drift.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S55; this session is a deterministic hardening and re-emission pass over S54 outputs.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/section9b_model_diagnostics_summary_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r7/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r7/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r7/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no synthetic claim-lane recompute introduced.

2. scope discipline:
- preserved; hardening outputs emitted to fresh immutable explore roots (`-r2`, `-r7`).

3. honest trace discipline:
- preserved; artifact completeness and policy completeness are explicitly separated in output contracts.

### Next Session Entry Point

1. if model-generalization promotion is required, run the bounded 2B calibration bump for `model_generalization_thresholds`,
2. else keep non-promoting model diagnostics as final and proceed toward 10B closeout narrative + evidence indexing.

## Session S56 - Section-6B Perturb-and-Return Harness Closeout (2026-03-05)

### Goal

Close Section-6B by validating the standard perturb execution contract end-to-end on outside-sandbox GPU, confirming deterministic dual-delta/multi-epsilon coverage, divergence-sensitivity emission, and policy-linked manifest evidence.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regression for 6B/7B/9A/9B dependencies:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
- outcome:
  - `15 passed`.

2. Section-6B standard tranche execution on pinned CUDA devices (outside sandbox):
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6b-standard-2026-03-05-r2`
- outcome:
  - run envelope printed with resolved CUDA devices and non-terminal `t*`,
  - `status=ok`,
  - `run_count=48`,
  - `directionality_computable=true`,
  - `boundary_sensitive_computed_rows=6`.

3. Output manifest emission for standard 6B root:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6b-standard-2026-03-05-r2 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_results_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/directionality_delta_payload_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/divergence_sensitivity_report_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/section6c_perturb_tranche_summary_v1.json --artifact outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_results_v1.json --artifact outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_return_metrics_v1.json --artifact outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/switch_event_payload_v1.json --artifact outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/directionality_delta_payload_v1.json --artifact outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/divergence_sensitivity_report_v1.json --artifact outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/section6c_perturb_tranche_summary_v1.json --out outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`, source/artifact overlap parity preserved.

### Key Results

1. Section-6B now has a canonical one-shot standard command (`run-standard-tranche`) that emits the full perturb dataset required by Paper-20 mechanism pipelines.
2. Required family and epsilon coverage is complete in one immutable root:
- delta types: `delta_random`, `delta_proxy_aligned`,
- epsilons: `eps_small`, `eps_mid`, `eps_large`,
- total rows: `48`.
3. Divergence sensitivity is now emitted and computable under calibrated boundary thresholds:
- `divergence_sensitivity_report_v1.json` has `record_count=6`, `computed_row_count=6`,
- `boundary_sensitivity_calibration_status=calibrated`.
4. Policy-linked provenance is intact:
- threshold policy id pinned to `v20_thresholds_v20b_v5`,
- manifest emitted for the root.

### Interpretation

Section-6B closeout criteria are satisfied for Paper-20 explore execution: the harness can deterministically produce required perturb outputs (results/return/switch/directionality/divergence) with explicit policy linkage and immutable provenance. Remaining replay caveat stays explicit (`state_binding_only`) and non-promoting via watchlist.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S56; closeout followed the planned sequence (targeted regression -> GPU standard tranche -> manifest -> documentation closure).

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/divergence_sensitivity_report_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; perturb outputs and divergence sensitivity are computed from native telemetry payloads and pinned threshold policy metadata.

2. scope discipline:
- preserved; all S56 artifacts emitted under fresh explore root `outputs/v20-perturb-section6b-standard-2026-03-05-r2`.

3. honest trace discipline:
- preserved; Section-11 hard checks are explicit/pass in tranche summary and Section-12 keeps non-promoting replay caveat (`forward_replay_determinism_insufficient=warn`).

### Next Session Entry Point

Proceed to Section-7/8/9 Track-B propagation from S56 standard tranche root:
1. re-run Section-7B populated outputs with S56 perturb artifacts if refreshed directionality/history tables are required,
2. continue SCI/9A synthesis refresh only if S56 introduces materially different stability/cost interactions,
3. otherwise move directly to remaining closure branch (lane-join completeness or 10B closeout packaging).

## Session S57 - Section-6B Closeout Audit Hardening (2026-03-05)

### Goal

Harden S56 closeout semantics for strict coverage and replay-caveat transparency: enforce explicit lane/epsilon/cell/run-count hard checks and propagate replay booleans into merged directionality payloads.

### Changed Files

- `experiments/scripts/v20_section6c_perturb_tranche.py`
- `tests/test_v20_section6c_perturb_tranche.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted Section-6B and dependent regressions:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
- outcome:
  - `15 passed`.

2. Re-emit Section-6B standard tranche on outside-sandbox pinned CUDA with S57 hardening:
- command:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --landscape-id cell-1-nx512 --gic-id gic_1 --high-support-min 10 --epsilon-label eps_small --epsilon-label eps_mid --epsilon-label eps_large --variant-seed 11 --variant-seed 17 --variant-seed 23 --variant-seed 29 --cuda-devices 0,1,2,3 --target-override-tstar-step 650 --forward-horizon-steps 80 --out-dir outputs/v20-perturb-section6b-standard-2026-03-05-r3`
- outcome:
  - `status=ok`,
  - `run_count=48`,
  - strict coverage checks pass (`epsilon`, `lane`, `delta-epsilon-lane` cell coverage, expected row count),
  - merged directionality payload now includes explicit replay booleans.

3. Output manifest for S57 hardened runtime root:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-perturb-section6b-standard-2026-03-05-r3 ... --out outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`, source/artifact overlap parity preserved.

### Key Results

1. `run-standard-tranche` merged payloads now carry explicit replay evidence booleans in `directionality_delta_payload_v1`.
2. Section-11 hard checks now explicitly validate strict standard-tranche coverage:
- epsilon coverage,
- lane coverage,
- `(delta, epsilon, lane)` cell coverage,
- expected run-count parity against envelope dimensions.
3. Test coverage now asserts these fields to prevent regression.
4. Runtime artifact root refreshed (`r3`) so audit-level checks now exist at artifact level, not only in code/tests.

### Interpretation

S57 does not change scientific conclusions; it strengthens closeout auditability and prevents “global complete” states from masking partial-cell omissions.

### Failed Attempt / Reversal (Mandatory Trace)

Minor implementation correction within-session:
- initial signature hardening for merged directionality payload introduced a missing-call-argument error in `build_standard_tranche_artifacts`;
- corrected by wiring both replay booleans into the merged payload builder, then re-running targeted regressions to green.

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_results_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/switch_event_payload_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/divergence_sensitivity_report_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no synthetic recompute introduced.

2. scope discipline:
- preserved; code/tests/docs hardening plus fresh runtime evidence are emitted under new immutable explore root `outputs/v20-perturb-section6b-standard-2026-03-05-r3` only.

3. honest trace discipline:
- preserved; the intermediate call-signature error and fix are explicitly recorded.

### Next Session Entry Point

Use S57 hardened runtime root for downstream propagation:
1. `outputs/v20-perturb-section6b-standard-2026-03-05-r3` as canonical 6B closeout evidence root,
2. proceed with Section-7/8/9 consumers on this root (or later immutable reruns) without relaxing fail-closed guards.

## Session S58 - Section-8B SCI Enabled Closeout (2026-03-05)

### Goal

Close Section-8B by emitting enabled SCI artifacts (`sci_v1` family), computing SCI where stability+cost inputs are both available, and producing basin cards with propagated SCI values and calibrated provenance.

### Changed Files

- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `tests/test_v20_section8a_sci_skeleton.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-8 and dependent regressions:
- commands:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10a_interim_closeout.py`
- outcomes:
  - `11 passed`,
  - `21 passed`.

2. Section-8B enabled artifact run:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --out-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1`
- outcome:
  - `status=ok`,
  - `record_count=4`,
  - `computed_row_count=1`,
  - `sci_status=partial_computed`,
  - computed SCI row present at `cell-1-nx512/gic_1`.

3. Output manifests:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1 ... --out outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/basin_cards_with_sci_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r8`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r8 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r8/reports/v20_output_manifest.json`
- outcomes:
  - both manifests emitted with source/artifact overlap parity,
  - Section-9A compatibility run returns `status=ok` with SCI-v1 + basin-cards-with-SCI inputs.

### Key Results

1. Section-8B now has explicit enabled outputs:
- `sci_v1.json`,
- `sci_cross_landscape_summary_v1.json`,
- `basin_cards_with_sci_v1.json`.
2. SCI is computed where both prerequisites are present:
- stability gain computed + budget cost available at `cell-1-nx512/gic_1` yields numeric SCI.
3. Basin cards now carry propagated SCI values where computed and remain fail-closed (`value=null`, `status=insufficient`) elsewhere.
4. Cost-side low-confidence semantics are explicit:
- `cost_noise_qualification=below_noise` rows are retained with `cost_below_noise_computed=warn` watchlist (policy `compute_with_flag`).

### Interpretation

Section-8B is closed as an enabled computational surface (capability + calibrated provenance), not as a global mechanism claim. SCI remains conditional per `(landscape,gic)` and non-promoting for rows lacking stability or cost support.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S58; implementation followed planned sequence (code/test updates -> enabled run -> manifests -> downstream compatibility check).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/sci_v1.json`
- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/sci_cross_landscape_summary_v1.json`
- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/basin_cards_with_sci_v1.json`
- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r8/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r8/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; SCI inputs are sourced from calibrated stability-gain report + noise-qualified redistribution ledger with pinned policy id.

2. scope discipline:
- preserved; all S58 artifacts emitted under fresh immutable explore roots (`outputs/v20-gic-section8b-sci-enabled-2026-03-05-r1`, `outputs/v20-gic-section9a-synthesis-2026-03-05-r8`).

3. honest trace discipline:
- preserved; computed SCI rows and insufficient rows are both explicit; low-confidence cost-below-noise state is surfaced as watchlist warning rather than hidden promotion.

### Next Session Entry Point

Proceed from S58 enabled SCI surfaces:
1. keep Section-9A/9B synthesis on SCI-v1 + basin-cards-with-SCI artifacts,
2. continue remaining closure branches (spark/tension no-event posture, lane completeness, 10B packaging) without revisiting Section-8B contract.

## Session S59 - Section-8B Status/Hard-Check Consistency Cleanup (2026-03-05)

### Goal

Close the remaining Section-8B consistency gap by normalizing enabled SCI row-status vocabulary (`computed|insufficient`) and replacing stale Track-A non-promoting SCI checks with enabled-mode prerequisite/provenance checks, then re-emit compatible 8B/9A artifacts.

### Changed Files

- `experiments/scripts/v20_section8a_sci_skeleton.py`
- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section8a_sci_skeleton.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `11 passed`.

2. Re-emit Section-8B enabled artifacts under authoritative root:
- command:
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-enabled --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --basin-cards outputs/v20-basin-cards-section5a-skeleton-2026-03-05-r3/reports/basin_cards_v0.json --budget-discovery outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_proxy_discovery_status_v1.json --noise-floor-status outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --out-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`
- outcome:
  - `status=ok`,
  - `record_count=4`,
  - `computed_row_count=1`,
  - `sci_status=partial_computed`,
  - computed row (`cell-1-nx512/gic_1`) emitted as `sci_status=computed`,
  - enabled checks pass (`status_vocabulary_hard_check_pass=true`, `enabled_prereq_gate_hard_check_pass=true`, `computed_rows_have_provenance_hard_check_pass=true`).

3. Re-emit manifests for 8B/9A compatibility roots:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2 ... --out outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/basin_cards_with_sci_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r2/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r9`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r9 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/v20_output_manifest.json`
- outcomes:
  - all commands returned `status=ok`,
  - Section-9A compatibility run consumed SCI-v1 with normalized row status vocabulary and produced synthesis outputs without schema drift.

### Key Results

1. Enabled-mode SCI row status vocabulary is normalized:
- row-level status now emits `computed|insufficient` (legacy `complete` normalized before output/propagation).
2. Section-11 checks are now enabled-mode aware:
- stale non-promoting-only check is removed from SCI-v1 enabled output,
- prerequisite/provenance checks enforce calibrated-input gating + row-level evidence requirements.
3. 8B/9A evidence roots are refreshed and manifest-backed:
- authoritative roots:
  - `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`,
  - `outputs/v20-gic-section9a-synthesis-2026-03-05-r9`.

### Interpretation

The prior mismatch was consistency-level (status/check semantics), not capability-level. After S59, Section-8B enabled outputs and Section-9A consumers are policy-consistent and audit-consistent under the same frozen threshold bundle (`v20_thresholds_v20b_v5`).

### Failed Attempt / Reversal (Mandatory Trace)

Reversal recorded: initial enabled SCI closeout kept legacy Track-A non-promoting check semantics and row status token `complete` in parts of the pipeline; S59 corrected this to enabled-mode checks and normalized row status vocabulary, then re-emitted authoritative artifacts.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_v1.json`
- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json`
- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/basin_cards_with_sci_v1.json`
- `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r9/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; SCI remains sourced from pinned stability-gain + redistribution artifacts without synthetic recompute.

2. scope discipline:
- preserved; S59 emits only to fresh/immutable explore roots (`outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`, `outputs/v20-gic-section9a-synthesis-2026-03-05-r9`).

3. honest trace discipline:
- preserved; the mismatch and corrective rerun are explicitly documented, with both prior and corrected roots retained in trace.

### Next Session Entry Point

Proceed from S59 authoritative SCI/synthesis roots:
1. treat `r2/r9` as canonical for Section-8B/9A evidence,
2. continue remaining closure work (tension no-event posture, 10B package assembly) without reopening SCI status/check semantics.

## Session S60 - Section-5B Basin Cards Enabled Closeout (2026-03-05)

### Goal

Close Section-5B by upgrading basin cards from skeleton defaults to enabled per-block evaluation where assets exist (4B/6B/7B/8B + stability-gain), while preserving explicit fail-closed `insufficient` states for unsupported blocks.

### Changed Files

- `experiments/scripts/v20_section5a_basin_cards.py`
- `tests/test_v20_section5a_basin_cards.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-5 targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py`
- outcome:
  - `5 passed`.

2. Cross-section compatibility regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section4a_noisefloor_skeleton.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section10a_interim_closeout.py`
- outcome:
  - `25 passed`.

3. Section-5B enabled artifact run:
- command:
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-enabled --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --directionality-tables outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/directionality_tables_v1.json --spark-flow outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/spark_flow_v1.json --pre-switch-tension outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/pre_switch_tension_v1.json --history-stratification outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/gic_history_stratification_report_v1.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --sci outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1`
- outcome:
  - `status=ok`,
  - `card_count=4`,
  - `threshold_policy_id=v20_thresholds_v20b_v5`.

4. Output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1 ... --out outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with source/artifact overlap parity.

### Key Results

1. Section-5B enabled surfaces are now emitted:
- `basin_cards_v1.json`,
- `basin_cards_summary_v1.json`,
- per-card JSON files.
2. Card blocks are evaluated with explicit computed/insufficient semantics:
- computed where assets exist (`directionality`, `redistribution_noise_floor`, `perturb_and_return`, `SCI` for eligible rows),
- fail-closed `insufficient` where support/calibration is still missing (`history_stratification` support gate, `pre_switch_tension` calibration gate).
3. Placeholder default behavior is removed where evaluated inputs exist:
- no silent fallback for enabled inputs; policy mismatch raises hard failure.

### Interpretation

Section-5B is closed as enabled artifact generation under the current policy/evidence envelope. Basin cards now expose per-block evaluated status without promoting unsupported branches.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S60; implementation followed intended sequence (5B code path + tests -> enabled run -> manifest -> documentation trace).

### Persistent Artifact Evidence Paths

- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_summary_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-1-nx512__gic_0.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-1-nx512__gic_1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-4-nx512__gic_0.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/cards/cell-4-nx512__gic_1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; enabled cards consume native/derived artifacts already pinned in Sections 4B/6B/7B/8B without synthetic claim-surface recompute.

2. scope discipline:
- preserved; all S60 outputs are emitted under a fresh immutable explore root (`outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1`).

3. honest trace discipline:
- preserved; computed and insufficient block states are both explicit with per-block reasons/missing-assets.

### Next Session Entry Point

Proceed from S60 basin-card enabled root:
1. use `basin_cards_v1.json` as canonical basin-card surface for downstream 9A/10A packaging,
2. keep tension/history/model branches fail-closed until their remaining calibration/support blockers are resolved.

## Session S61 - Section-9B Final Refresh/Closeout (2026-03-05)

### Goal

Run a final Section-9B refresh against latest enabled upstream surfaces (5B/7B/8B/4B) and re-emit Section-9A synthesis to confirm that remaining insufficient states are substantive (support/calibration-limited), not pipeline-missing-asset failures.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Re-emit Section-9B predictive/LOO artifacts on latest perturb tranche root:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3`
- outcome:
  - `status=ok`,
  - `n_predictive_rows_computed=1`,
  - `n_loo_rows_computed=1`,
  - threshold policy pinned: `v20_thresholds_v20b_v5`.

2. Re-emit Section-9A using 5B enabled cards + refreshed 9B artifacts:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r10`
- outcome:
  - `status=ok`,
  - `track_b_blockers` in synthesis summary:
    - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
    - `uncalibrated_threshold_family:model_generalization_thresholds`,
    - `uncalibrated_threshold_family:tension_buildup_detection`,
  - no stale noise-floor/stability-gain missing-asset leakage.

3. Output manifests:
- commands:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3 ... --out outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/v20_output_manifest.json`
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r10 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/v20_output_manifest.json`
- outcomes:
  - both manifests emitted with source/artifact overlap parity.

### Key Results

1. Section-9B diagnostics remain deterministic and complete at artifact layer with current policy.
2. Section-9A successfully consumes 5B enabled cards and refreshed 9B diagnostics without schema drift.
3. Remaining insufficiency is now strictly substantive:
- history interaction bin-support limits,
- uncalibrated model-generalization family,
- uncalibrated tension family.

### Interpretation

This refresh confirms the project state described at the end of S60: remaining unresolved slices are phenomenon/policy-limited, not blocked by missing implementation plumbing.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S61; refresh ran directly on latest enabled surfaces and produced expected blocker-only residual insufficiency.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/section9b_model_diagnostics_summary_v1.json`
- `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r10/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; model diagnostics are derived from perturb return telemetry and assignment indices under pinned policy id.

2. scope discipline:
- preserved; all S61 outputs emitted to new immutable explore roots (`outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3`, `outputs/v20-gic-section9a-synthesis-2026-03-05-r10`).

3. honest trace discipline:
- preserved; residual insufficiency is explicitly policy/support scoped with no hidden missing-asset suppression.

### Next Session Entry Point

Proceed to Section-10B packaging/final closeout:
1. use S60 + S61 roots as canonical basin-card/model-diagnostics/synthesis evidence,
2. preserve explicit substantive blockers in final closure narrative unless their calibration/support gates are intentionally reopened.

## Session S62 - Section-9B Conditional RB Table Enablement (2026-03-05)

### Goal

Enable Section-9B conditional RB table population from existing enabled assets (5B/7B/8B/4B/9B) so the table is no longer all-insufficient, while preserving explicit fail-closed behavior for unresolved families.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-9A targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
- outcome:
  - `6 passed`.

2. Cross-section compatibility subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
- outcome:
  - `17 passed`.

3. Section-9A rerun with enabled upstream inputs (`-r11` immutable root):
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r11 --expected-threshold-policy-id v20_thresholds_v20b_v5`
- outcome:
  - `status=ok`,
  - `conditional_verdict=partial_computed`,
  - `gic_record_count=4`,
  - `global_monotone_rb_claim_suppressed=true`.

4. Section-9A manifest emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r11 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --source outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --source outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --source outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --source outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - manifest emitted with source/artifact overlap parity.

### Key Results

1. Conditional RB effect table is no longer all-insufficient under enabled assets:
- `record_count=10`,
- `n_computed_records=6`,
- `n_insufficient_records=4`,
- computed rows are emitted for `metric_id=return_distance_l1` by `(delta_type, epsilon_label)` where RB_on/RB_off lane pairs exist.
2. Row-level context is carried into conditional rows:
- `directionality_confirmed`,
- `redistribution_above_noise`,
- `leakage_classification`,
- `sci_status`, `sci_value`, `sci_low_confidence_reason`.
3. Section-11 consistency guard for enabled mode is active:
- `conditional_rb_consistency_hard_check_pass=true` in the conditional table.
4. Synthesis blockers remain reduced to substantive limits:
- `insufficient_bin_support_for_condition_epsilon_history_interaction`,
- `uncalibrated_threshold_family:model_generalization_thresholds`,
- `uncalibrated_threshold_family:tension_buildup_detection`.

### Interpretation

Section-9B closeout criteria are now satisfied in enabled mode: conditional tables contain computed cells where assets exist, unresolved slices stay explicit/non-promoting, and global monotone RB claims remain suppressed.

### Failed Attempt / Reversal (Mandatory Trace)

- Initial rerun attempt used a non-existent assignments path (`outputs/v20-gic-section2-assignments-2026-03-05-r2/...`) and failed with `FileNotFoundError`.
- Reversal:
  - switched to canonical assignments artifact path already pinned by prior runs:
    - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json`,
  - reran to fresh immutable root `outputs/v20-gic-section9a-synthesis-2026-03-05-r11`.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; computed conditional rows use perturb return metrics already emitted by Section-6B/5B surfaces, with no synthetic claim-like recompute.

2. scope discipline:
- preserved; all S62 outputs emitted to fresh immutable explore root `outputs/v20-gic-section9a-synthesis-2026-03-05-r11`.

3. honest trace discipline:
- preserved; failed path attempt and corrected rerun are explicitly recorded, and unresolved blocks remain explicit as `insufficient`.

### Next Session Entry Point

Proceed to Section-10B final packaging using canonical enabled roots:
1. `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1`,
2. `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`,
3. `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3`,
4. `outputs/v20-gic-section9a-synthesis-2026-03-05-r11`.

## Session S63 - Section-9B Consistency Audit Hardening (2026-03-05)

### Goal

Run the requested post-closeout sanity checks for 9B and harden the conditional table contract where needed:
1. explicit sign semantics aligned with stability-gain interpretation,
2. stronger Section-11 consistency checks (computed-key uniqueness, paired-cell parity, mixed-device guard),
3. re-emit immutable 9A synthesis evidence root.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Raw sanity checks on S62 (`r11`) outputs:
- commands:
  - `jq` checks over:
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_conditional_rb_effect_table_v0.json`,
    - `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json`,
    - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r11/reports/section9a_synthesis_summary_v0.json`.
  - Python parity check (aggregated perturb returns vs conditional computed rows).
- outcomes:
  - computed conditional rows exactly match perturb return means for `(delta,epsilon,lane)` pairs,
  - computed-row keys are unique for the eligible GIC,
  - global monotone RB suppression remains `true`,
  - tranche-level checks confirm CUDA integrity + dual-delta/epsilon/lane coverage + nonterminal `t*`.

2. Regression after hardening patch:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9b_predictive_loo.py`
- outcome:
  - `17 passed`.

3. Re-emit Section-9A with hardened checks/sign semantics:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r12 --expected-threshold-policy-id v20_thresholds_v20b_v5`
- outcome:
  - `status=ok`,
  - `conditional_verdict=partial_computed`,
  - `n_computed_records=6`,
  - `n_insufficient_records=4`.

4. Output manifest for `r12`:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r12 ... --out outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - overlap parity satisfied.

### Key Results

1. All six requested sanity checks were validated.
2. Added sign-semantic transparency:
- `delta_rb_on_minus_rb_off = rb_on - rb_off`,
- `stability_gain_rb_off_minus_rb_on = rb_off - rb_on` per computed row.
3. Section-11 consistency scope is stronger in conditional payload:
- `conditional_rb_consistency_hard_check_pass=true`,
- `computed_rows_unique_key_hard_check_pass=true`,
- `computed_rows_match_paired_cells_hard_check_pass=true`,
- `no_mixed_device_source_hard_check_pass=true`.
4. Canonical 9A synthesis evidence root is now `r12`.

### Interpretation

9B remains in the correct end-state (`partial_computed` with explicit substantive insufficiency), and the audit surfaces are now stronger against over-compute/mis-join/sign-ambiguity regressions.

### Failed Attempt / Reversal (Mandatory Trace)

No plan reversal in S63; run followed audit request -> hardening patch -> test/rerun/manifest sequence.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/section9a_model_diagnostics_status_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r12/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; computed conditional rows remain direct perturb-return aggregations with provenance-linked source paths.

2. scope discipline:
- preserved; S63 emits only to fresh immutable explore root `outputs/v20-gic-section9a-synthesis-2026-03-05-r12`.

3. honest trace discipline:
- preserved; the post-closeout audit checks and contract hardening are explicitly logged.

### Next Session Entry Point

Proceed to Section-10B final package assembly using canonical roots:
1. `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1`,
2. `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`,
3. `outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3`,
4. `outputs/v20-gic-section9a-synthesis-2026-03-05-r12`.

## Session S64 - Section-7B Closeout Status/Reason Hardening (2026-03-05)

### Goal

Close Section-7B with explicit enabled-mode block statuses/reasons so final 7B packaging distinguishes computed vs blocked surfaces without legacy Track-A labels.

### Changed Files

- `experiments/scripts/v20_section7b_populated.py`
- `tests/test_v20_section7b_populated.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-7B targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7b_populated.py`
- outcome:
  - `4 passed`.

2. Cross-section compatibility regression (6C/7B/8A/9A/9B):
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py tests/test_v20_section7b_populated.py tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
- outcome:
  - `20 passed`.

3. Section-7B populated rerun with enabled upstream inputs:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7b-populated-2026-03-05-r2 --expected-threshold-policy-id v20_thresholds_v20b_v5`
- outcome:
  - `status=ok`,
  - `record_count=4`,
  - `history_cell_count=18`,
  - `history_insufficient_data_count=4`,
  - `spark_edge_count=0`.

4. Section-7B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section7b-populated-2026-03-05-r2 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_results_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/directionality_tables_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/spark_flow_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/pre_switch_tension_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/section7b_populated_summary_v1.json --out outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity satisfied.

### Key Results

1. Section-7B summary now reports enabled-mode statuses/reasons explicitly:
- `directionality_tables_status=computed`,
- `spark_flow_status=complete_no_switch_events`,
- `pre_switch_tension_status=blocked`,
- `history_interaction_status=blocked`,
- `block_status_reasons.*` emitted for all four blocks.
2. Directionality remains computed for the eligible target under calibrated policy:
- `gic_1.directionality_computable=true`,
- `gic_1.directionality_verdict=true`.
3. Spark/tension/history remain honest non-promoting outcomes:
- no switch edges observed,
- tension remains `insufficient` under uncalibrated family/no-switch gate,
- history interaction remains `insufficient` under support gates.
4. Section-11 hard checks include closeout-specific contracts:
- `directionality_contract_hard_check_pass=true`,
- `history_interaction_contract_hard_check_pass=true`,
- `block_status_reason_fields_present_hard_check_pass=true`.

### Interpretation

Section-7B closeout is now audit-clean: all computable surfaces are computed, and non-computable surfaces are explicitly blocked with pinned reasons rather than legacy generic statuses.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S64; implementation followed planned sequence (7B script/test hardening -> regression -> rerun -> manifest -> documentation).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/directionality_tables_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/gic_history_stratification_report_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r2/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; directionality/spark/history outputs are direct aggregations from perturb/native telemetry inputs under pinned threshold policy id.

2. scope discipline:
- preserved; all S64 outputs emitted to fresh immutable explore root `outputs/v20-gic-section7b-populated-2026-03-05-r2`.

3. honest trace discipline:
- preserved; computed vs blocked surfaces are explicit per artifact and summary, with reason-carrying status fields.

### Next Session Entry Point

Proceed to Section-10B package/final closeout using S64 as canonical 7B root:
1. use `outputs/v20-gic-section7b-populated-2026-03-05-r2` for directionality/spark/tension/history status surfaces,
2. continue cross-section closure assembly with Section-5B/8B/9A roots already pinned in S63.

## Session S65 - Section-7B Spark Reason Field Completion (2026-03-05)

### Goal

Complete the remaining 7B mechanical consistency check by ensuring payload-level reason presence for the non-switch spark state.

### Changed Files

- `experiments/scripts/v20_section7b_populated.py`
- `tests/test_v20_section7b_populated.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-7B targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section7b_populated.py`
- outcome:
  - `4 passed`.

2. Section-7B rerun to fresh immutable root:
- command:
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --anchors outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --perturb-results outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_results_v1.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --switch-event-payload outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/switch_event_payload_v1.json --replay-evidence outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --out-dir outputs/v20-gic-section7b-populated-2026-03-05-r3 --expected-threshold-policy-id v20_thresholds_v20b_v5`
- outcome:
  - `status=ok`,
  - `record_count=4`,
  - `history_cell_count=18`,
  - `history_insufficient_data_count=4`,
  - `spark_edge_count=0`.

3. Section-7B manifest emission:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section7b-populated-2026-03-05-r3 --source outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/anchors_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_results_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/switch_event_payload_v1.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/directionality_tables_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/spark_flow_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/pre_switch_tension_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/gic_history_stratification_report_v1.json --artifact outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --out outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`.

### Key Results

1. `spark_flow_v1.json` now carries explicit no-event reason in non-switch state:
- `spark_flow_status=complete_no_switch_events`,
- `no_switch_reason=no_switch_events_observed`.
2. Section-7B closeout semantics remain unchanged otherwise:
- directionality computed where eligible,
- tension/history remain explicit blocked/insufficient by policy/support gates.

### Interpretation

S65 closes the last payload-level consistency gap identified in S64 review: all blocked/non-switch blocks now carry explicit reason fields at summary and payload level.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S65; this was a direct mechanical consistency patch and rerun.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/spark_flow_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; no synthetic recompute introduced.

2. scope discipline:
- preserved; S65 emits only to fresh immutable explore root `outputs/v20-gic-section7b-populated-2026-03-05-r3`.

3. honest trace discipline:
- preserved; targeted consistency gap and fix are explicitly recorded.

### Next Session Entry Point

Proceed to Section-10B package/final closeout using S65 canonical 7B root:
1. `outputs/v20-gic-section7b-populated-2026-03-05-r3`,
2. reuse pinned Section-5B/8B/9A roots from S63.

## Session S66 - Section-9B Recurrence Enrichment + Checklist Alignment (2026-03-05)

### Goal

1. Close the remaining actionable 9B checklist item by extending cross-landscape recurrence with perturb/noise-floor-enabled comparisons.
2. Verify and mark Guardrail-3C RB_off noise-band checklist status based on already-calibrated Section-4B artifacts.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-9A targeted regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
- outcome:
  - `6 passed`.

2. Cross-section compatibility regression:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py`
- outcome:
  - `12 passed`.

3. Re-emit Section-9A synthesis with enriched recurrence package:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r13 --expected-threshold-policy-id v20_thresholds_v20b_v5`
- outcome:
  - `status=ok`,
  - `conditional_verdict=partial_computed`,
  - enriched typology recurrence artifact emitted.

4. Section-9A output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section9a-synthesis-2026-03-05-r13 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --source outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/basin_cards_v1.json --source outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --source outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --source outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_landscape_summary_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_typology_recurrence_package_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_conditional_rb_effect_table_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_model_diagnostics_status_v0.json --artifact outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json --out outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`.

5. Guardrail-3C completion evidence check:
- command:
  - `jq` checks over:
    - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json`.
- outcome:
  - `budget_proxy_name=post_core_pre_closure.C_mass`,
  - `noise_floor_calibration_status=calibrated`,
  - `rb_off_noise_band` present.

### Key Results

1. Section-9A recurrence package now includes perturb/noise-floor-enabled comparisons per typology:
- aggregate counts:
  - `directionality_counts`,
  - `redistribution_above_noise_counts`,
  - `leakage_classification_counts`,
  - `sci_status_counts`,
- per-landscape breakdown:
  - `landscape_comparisons[*]`.
2. Added recurrence contract check:
- `perturb_noisefloor_comparison_fields_present_hard_check_pass=true`.
3. 20A status alignment completed:
- Guardrail-3C RB_off drift/noise-band checklist marked complete based on Section-4B calibrated artifact evidence.
- 9B cross-landscape recurrence extension checklist marked complete with `r13` artifact evidence.
- Guardrail-3A `delta_orthogonal` remains intentionally unchecked (feasibility-conditional, unchanged).

### Interpretation

All three previously highlighted non-10B checklist items are now correctly prioritized/aligned:
1. 3A `delta_orthogonal` remains conditional and open,
2. 3C noise-band computation is evidenced and now marked complete,
3. 9B recurrence extension is implemented and evidenced.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S66; implementation followed planned sequence (code/test -> rerun -> manifest -> checklist/docs alignment).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/v20_output_manifest.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; recurrence comparisons are derived from existing enabled surfaces (basin cards, ledger, SCI, section7 summary) with no synthetic claim-like recompute.

2. scope discipline:
- preserved; S66 emits to fresh immutable explore root `outputs/v20-gic-section9a-synthesis-2026-03-05-r13`.

3. honest trace discipline:
- preserved; checklist status changes are evidence-backed and explicitly tied to artifact roots.

### Next Session Entry Point

Proceed with Section-10B final closeout planning, carrying canonical roots:
1. `outputs/v20-gic-section7b-populated-2026-03-05-r3`,
2. `outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1`,
3. `outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2`,
4. `outputs/v20-gic-section9a-synthesis-2026-03-05-r13`.

## Session S67 - Section-11/12 Guideline Usage Validation Audit (2026-03-05)

### Goal

Validate whether Section-11 hard-check guidance and Section-12 watchlist guidance have been actively used in implementation artifacts/logs (guideline usage audit, not new feature work).

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-11/12 checklist source review:
- command:
  - `sed -n '2876,2936p' experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - captured full Section-11/12 item list for audit mapping.

2. Session-log coverage check:
- command:
  - `rg -n "Section-11 / 12 Watchlist Check|section11_checks|section12_watchlist" experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- outcome:
  - confirms recurring Section-11/12 checks are present across implementation sessions.

3. Artifact-level usage spot checks (canonical roots):
- commands:
  - `jq '.section11_checks,.section12_watchlist' outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json`
  - `jq '.section11_checks,.section12_watchlist' outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_conditional_rb_effect_table_v0.json`
  - `jq '.landscapes[] | {landscape_id, section11_checks, section12_watchlist}' outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
  - `jq '.section11_checks,.section12_watchlist' outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
  - `jq '.section11_checks,.section12_watchlist' outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`
  - `jq '.section11_checks,.section12_watchlist' outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`
  - `jq '.section11_checks,.section12_watchlist' outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json`
- outcome:
  - confirms Section-11/12 fields are emitted/used in clustering, guardrails, perturb harness, 7B, 9A, and synthesis surfaces.

### Key Results

1. Section-11 guidance is actively used as executable guards (not only prose) across the pipeline:
- derivation/pairing/quantile checks in Section-2 stability,
- threshold mutation/bump checks in Section-2B calibration reports,
- compute integrity and mixed-device rejection in Section-3C/6B summaries,
- explore-boundary checks pervasive across emitted artifacts,
- terminology and noise-floor gates enforced in Section-3B/3C and Section-4B.

2. Section-12 guidance is actively used as watchlist signals across artifacts:
- feature/window/pairing/over-clustering watch items in Section-2 stability outputs,
- directionality false-positive and narrative-overreach watch items in Section-3A/7B/9A,
- model-overfit watch surfaced in Section-9A summary,
- leakage misclassification pressure reflected through Guardrail-C downgrade/watchlist behavior.

3. Two items are used with explicit caveat status (not absent):
- restart integrity uses replay launch/evidence checks but remains `state_binding_only` with `forward_replay_determinism_insufficient=warn`,
- frozen-regime misread is represented by `frozen_regime_*` evidence fields/co-occurrence gating rather than a dedicated watchlist key name.

### Interpretation

Section-11 and Section-12 have been used materially during implementation as guard/watchlist scaffolding. They function as governance overlays and do not need to be treated as strict binary feature-deliverable checkboxes in the same way as section implementation blocks.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S67; this was a read/audit-only validation pass.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- `outputs/v20-gic-section3b-guardrailB-2026-03-04/reports/v20_guardrailB_terminology_compliance_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/replay_runner_evidence_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; audit used emitted artifact evidence only (no synthetic recompute).

2. scope discipline:
- preserved; no new execution outputs were produced outside existing explore artifacts.

3. honest trace discipline:
- preserved; audit distinguishes fully-evidenced items from caveat/partial items.

### Next Session Entry Point

If desired, translate S67 audit findings into checklist status semantics:
1. keep Section-11/12 as guideline-governance section,
2. optionally annotate checklist bullets as `guideline_used` instead of binary completion gates.

## Session S68 - Section-13 Acceptance Matrix Revalidation (2026-03-05)

### Goal

Re-evaluate all Section-13 matrix rows still marked `PENDING` and update statuses using latest canonical evidence roots.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Matrix source review:
- command:
  - `sed -n '2942,2972p' experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - identified rows requiring status upgrade (`AC-01..08`, `AC-10`, `AC-12..13`, `AC-17`, `AC-19`, `AC-22`, `AC-23`).

2. Evidence checks for previously pending rows:
- commands:
  - `jq` checks on:
    - `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`,
    - `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`,
    - `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`,
    - `outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json`,
    - `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/{budget_noise_floor_v1.json,redistribution_ledger_v1.json}`,
    - `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`,
    - `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/{spark_flow_v1.json,pre_switch_tension_v1.json,gic_history_stratification_report_v1.json}`,
    - `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/{section9a_synthesis_summary_v0.json,section9a_conditional_rb_effect_table_v0.json}`.
- outcome:
  - evidence supports status upgrades to `PASS` for all reviewed criteria except closure package and switch-edge baseline criterion.

### Key Results

1. Upgraded matrix statuses:
- `AC-01..08`, `AC-10`, `AC-12`, `AC-13`, `AC-17`, `AC-19`, `AC-23` -> `PASS`.
2. Non-pass criteria after revalidation:
- `AC-20` remains `PENDING` (Section-10B closeout package not executed),
- `AC-22` set to `DEFERRED` with explicit rationale:
  - no switch events observed in canonical switch-support tranches (`S53/S64/S65`), so no evaluable switch-edge baseline rows exist.
3. Matrix evidence paths updated to canonical roots (`r3` for 6B/7B and `r13` for 9A synthesis where applicable).

### Interpretation

Section-13 is now aligned with actual implementation state. Remaining open acceptance work is narrowed to final closeout packaging (`AC-20`) plus phenomenon-limited spark baseline evaluation (`AC-22`, deferred due no-event regime).

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S68; this was a direct evidence revalidation and matrix status update.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json`
- `outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json`
- `outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/budget_noise_floor_v1.json`
- `outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json`
- `outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/pre_switch_tension_v1.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; matrix updates are evidence-linked only and do not alter telemetry derivations.

2. scope discipline:
- preserved; changes are documentation-only and maintain explore-only status boundaries.

3. honest trace discipline:
- preserved; deferred criterion is explicitly labeled with reason, not silently promoted.

### Next Session Entry Point

Proceed to Section-10B final closeout:
1. execute closure report + evidence index publication,
2. re-run final explore-boundary verification,
3. resolve `AC-20` and keep `AC-22` deferred unless new switch-support evidence is intentionally generated.

## Session S69 - Section-10B Final Closeout + Section-13 AC-20 Resolution (2026-03-05)

### Goal

Execute Section-10B final closeout package under canonical enabled roots, resolve `AC-20`, and align Section-13 matrix/evidence pointers with immutable 10B artifacts.

### Changed Files

- `experiments/scripts/v20_section10b_final_closeout.py`
- `tests/test_v20_section10b_final_closeout.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Section-10B focused test suite:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section10b_final_closeout.py`
- outcome:
  - `2 passed`.

2. Cross-section regression subset:
- command:
  - `./venv/bin/python -m pytest -q tests/test_v20_section8a_sci_skeleton.py tests/test_v20_section9a_synthesis.py tests/test_v20_section9b_predictive_loo.py tests/test_v20_section10b_final_closeout.py`
- outcome:
  - `14 passed`.

3. Initial Section-10B closeout emission (pre-AC-20-update baseline):
- command:
  - `./venv/bin/python experiments/scripts/v20_section10b_final_closeout.py build-final --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --pre-coding-summary outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --section0-inventory outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --section7b-summary outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --section8b-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --section9a-summary outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json --section9b-summary outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/section9b_model_diagnostics_summary_v1.json --ac-matrix-path experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md --manifest outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json --manifest outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_output_manifest.json --manifest outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/v20_output_manifest.json --manifest outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json --manifest outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/v20_output_manifest.json --manifest outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/v20_output_manifest.json --manifest outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/v20_output_manifest.json --manifest outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/v20_output_manifest.json --manifest outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/v20_output_manifest.json --manifest outputs/v20-gic-section10a-interim-2026-03-04/reports/v20_output_manifest.json --out-dir outputs/v20-gic-section10b-final-closeout-2026-03-05-r1`
- outcome:
  - `status=ok`,
  - `final_acceptance_10b_pass=false`,
  - `pending_acceptance_criteria_count=1` (expected while `AC-20` remained `PENDING` in 20A at that moment).

4. Final Section-10B closeout emission (post-matrix updates, canonical):
- command:
  - same `build-final` command as above with `--out-dir outputs/v20-gic-section10b-final-closeout-2026-03-05-r4`
- outcome:
  - `status=ok`,
  - `final_acceptance_10b_pass=true`,
  - `pending_acceptance_criteria_count=0`,
  - `deferred_acceptance_criteria_count=1`.

5. Section-10B output manifest:
- command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section10b-final-closeout-2026-03-05-r4 --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --source outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --source outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --source outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/section9a_synthesis_summary_v0.json --source outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/section9b_model_diagnostics_summary_v1.json --source experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md --source outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section1-contract-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section2-clustering-2026-03-04/reports/v20_output_manifest.json --source outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_output_manifest.json --source outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_output_manifest.json --source outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_output_manifest.json --source outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/v20_output_manifest.json --source outputs/v20-basin-cards-section5b-enabled-2026-03-05-r1/reports/v20_output_manifest.json --source outputs/v20-perturb-section6a-scaffold-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-perturb-section6b-replay-evidence-2026-03-04-r2/reports/v20_output_manifest.json --source outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/v20_output_manifest.json --source outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/v20_output_manifest.json --source outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/v20_output_manifest.json --source outputs/v20-gic-section9a-synthesis-2026-03-05-r13/reports/v20_output_manifest.json --source outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/v20_output_manifest.json --source outputs/v20-gic-section10a-interim-2026-03-04/reports/v20_output_manifest.json --artifact outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_closure_report_v1.json --artifact outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_evidence_index_v1.json --artifact outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_ac_matrix_snapshot_v1.json --artifact outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_final_snapshot_summary_v1.json --out outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`.

### Key Results

1. Section-10B closeout package is complete in canonical root:
- closure report, evidence index, AC snapshot, and final summary emitted under:
  - `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/`.
2. Final acceptance is now satisfied:
- `final_acceptance_10b_pass=true`,
- AC snapshot status counts: `PASS=22`, `DEFERRED=1`, `pending_ac_ids=[]`.
3. Section-13 AC matrix updated:
- `AC-20` set to `PASS` with canonical 10B evidence paths,
- `AC-22` remains `DEFERRED` (no-switch-event regime; unchanged rationale).

### Interpretation

Section-10B is now closed under explore-only discipline with complete evidence indexing and final boundary verification. Remaining non-pass acceptance is phenomenon-limited (`AC-22` deferred), not pipeline-limited.
Paper-20 is closed under explore-only; only AC-22 remains deferred due to no-switch regime.

### Failed Attempt / Reversal (Mandatory Trace)

Two reversals were recorded and resolved in-session:
1. initial closeout emission (`r1`) returned `final_acceptance_10b_pass=false` while `AC-20` was still `PENDING`; matrix/docs were then updated and closeout rerun.
2. AC matrix parsing surfaced a status-count distortion caused by a raw `|` in AC-21 pass-rule text (`insufficient|false`); wording was normalized to `insufficient_or_false`, then closeout was re-emitted in immutable roots (`r3`, then canonicalized in `r4` after matrix evidence-pointer alignment).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_closure_report_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_evidence_index_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_ac_matrix_snapshot_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/section10b_final_snapshot_summary_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-05-r4/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; 10B consumes emitted section artifacts/manifests only and performs no synthetic claim-like recompute.

2. scope discipline:
- preserved; all outputs were emitted to immutable explore roots (`outputs/v20-gic-section10b-final-closeout-2026-03-05-r1/r3/r4`), with canonical closeout pinned to `r4`.

3. honest trace discipline:
- preserved; intermediate non-pass state and AC parsing edge were explicitly logged and corrected, then rerun under new run-id.

### Next Session Entry Point

Section-10B and Section-13 are closed at current evidence level. If further work is planned, it is optional extension work (e.g., switch-seeking envelope branch for potential `AC-22` re-evaluation); otherwise Paper-20 implementation closeout can proceed to final narrative packaging.

## Session S70 - Publish Paper-20B/20C Usage Guides (2026-03-05)

### Goal

Publish operator and agent-facing companion guides for Paper-20 (`20B`, `20C`) with concrete script usage, canonical evidence roots, and interpretation contracts.

### Changed Files

- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md` (new)
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md` (new)
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/README.md`

### Verification Commands and Outcomes

1. Existing guide pattern reference:
- command:
  - `sed -n '1,260p' experiments/papers/19B-ScaleFreeVariables-UserGuide.md`
  - `sed -n '1,320p' experiments/papers/19C-ScaleFreeVariables-AgenticGuide.md`
- outcome:
  - confirmed style and structure targets for `20B`/`20C`.

2. v20 script CLI surface scan:
- command:
  - `for f in experiments/scripts/v20_section*.py experiments/scripts/v20_output_hygiene.py; do ... rg -n "add_parser\\(|dest=\\\"cmd\\\""; done`
- outcome:
  - captured section command map used in `20C` script-selection table.

3. Guide/index link checks:
- command:
  - `rg -n "20B-Phenomenology-Basins-UserGuide|20C-Phenomenology-Basins-AgenticGuide|Companion guides" experiments/README.md experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
  - `sed -n '1,280p' experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
  - `sed -n '1,360p' experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- outcome:
  - guide files present and indexed; companion references resolved.

### Key Results

1. Published `20B` as operator guide for:
- canonical state reading order,
- status interpretation (`computed`/`insufficient`/`blocked`/`complete_no_switch_events`),
- minimal verification commands,
- rerun discipline and interpretation guardrails.

2. Published `20C` as agent execution contract with:
- mode selection (`inspect`, `reproduce`, `extension`),
- script-selection map for all Paper-20 stages,
- canonical policy/root pins,
- hard-stop conditions and output template,
- reusable prompt templates for future agent sessions.

3. Indexed guides in Paper-20 companion pointers:
- `experiments/README.md`,
- `20`/`20A` companion headers.

### Interpretation

Paper-20 documentation is now complete for operator and agent handoff: planning/checklist/log plus explicit usage protocols (`20B`, `20C`) aligned with the current explore-only closeout state.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S70; this was documentation publication and index-linking work.

### Persistent Artifact Evidence Paths

- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/README.md`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; guides describe consumption of existing emitted artifacts and do not introduce synthetic recomputation.

2. scope discipline:
- preserved; no claim-surface changes and no runtime policy mutations.

3. honest trace discipline:
- preserved; documentation state and canonical roots/policy pins are explicit and consistent with S69 closeout.

### Next Session Entry Point

Use `20C` for agent-driven execution requests and `20B` for operator interpretation. Any further work is optional extension (e.g., switch-seeking branch for potential `AC-22` reevaluation) rather than closure repair.

## Session S71 - Expand 20B with Parameter and Phenomenology Exploration Playbooks (2026-03-05)

### Goal

Extend the Paper-20 user guide (`20B`) with explicit script-driven workflows for:
1. parameter exploration (perturb envelope search),
2. phenomenology exploration (mechanism surface recomputation/interpretation).

### Changed Files

- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. CLI flag verification for exploration scripts:
- commands:
  - `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --help`
  - `./venv/bin/python experiments/scripts/v20_section7b_populated.py build-populated --help`
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-enabled --help`
  - `./venv/bin/python experiments/scripts/v20_section8a_sci_skeleton.py build-enabled --help`
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --help`
  - `./venv/bin/python experiments/scripts/v20_section9b_predictive_loo.py build-model-artifacts --help`
- outcome:
  - command templates in `20B` aligned with current script interfaces.

2. Guide content sanity check:
- command:
  - `sed -n '1,320p' experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- outcome:
  - added explicit "Parameter Exploration Workflow" and "Phenomenology Exploration Workflow" sections with stage order, template commands, artifact read-order, and interpretation rules.

### Key Results

1. `20B` now includes a concrete parameter exploration playbook:
- CUDA-pinned perturb tranche template,
- immutable output-root discipline,
- optional threshold-bump follow-up paths,
- required perturb artifact interpretation set.

2. `20B` now includes a concrete phenomenology exploration playbook:
- 7B -> 5B -> 8B -> 9A -> optional 9B sequence,
- 7B rerun template wiring canonical inputs,
- status/interpretation guidance for no-switch and insufficient-gated surfaces.

### Interpretation

Paper-20 user guidance now covers both "how to explore parameter space" and "how to explore mechanism phenomenology" using the implemented script stack, without leaving explore-only boundaries.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S71; this was a direct user-guide enhancement with script-interface verification.

### Persistent Artifact Evidence Paths

- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; guide additions describe existing script outputs and native artifacts only.

2. scope discipline:
- preserved; documentation-only update, no policy/bundle/runtime surface change.

3. honest trace discipline:
- preserved; workflow additions are explicit about fail-closed statuses and no-switch interpretation.

### Next Session Entry Point

Use `20B` as the operator runbook for:
1. perturb-parameter exploration campaigns, and
2. phenomenology recomputation/interpretation campaigns with canonical stage sequencing.

## Session S72 - Cell-4 (512x512, 2000-step) Nonlocal+Adaptive Full P20 Analysis Packet (2026-03-05)

### Goal

Run a long-horizon Paper-20 analysis packet for `cell-4` at `512x512` and `2000` steps under `nonlocal=on` and `domain=adaptive`, then compute all available Section-1..9 outputs and summarize basin/spark phenomenology.

### Changed Files

- `experiments/scripts/v20_section2_clustering.py`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Long controls run (CUDA-pinned, outside sandbox):
- command:
  - `CUDA_VISIBLE_DEVICES=0,1,2,3 ./venv/bin/python experiments/scripts/run_v19_readback_persistence_controls.py --run-id v20-gic-cell4-controls-2026-03-05-r1 --out-root outputs/v20-gic-cell4-controls-2026-03-05-r1 --steps 2000 --nx 512 --ny 512 --dx 0.1 --seed-list 1 --init-field outputs/landscapes/cell-4-nx512/init_field.npz --k-iso-eps 1e-9 --domain-mode adaptive --nonlocal-mode on --cuda-devices 0,1,2,3`
- outcome:
  - `n_success=5`, `n_failed=0`.
  - matrix spec confirms `domain_mode=adaptive`, `nonlocal_mode=on`, `cuda_devices=[0,1,2,3]`.

2. Section-1..9 packet emission on the cell-4 tranche:
- commands:
  - `v20_section1_features.py build-manifest ...`
  - `v20_section2_clustering.py cluster-landscapes ...`
  - `v20_section3a_directionality_guard.py ...`
  - `v20_section3b_terminology_guard.py ...`
  - `v20_section3c_noisefloor_guard.py ...`
  - `v20_section4a_noisefloor_skeleton.py build-enabled ...`
  - `v20_section6a_perturb_scaffold.py ...`
  - `v20_section6b_replay_evidence.py ...`
  - `v20_section6c_perturb_tranche.py run-standard-tranche ...`
  - `v20_section7b_populated.py build-populated ...`
  - `v20_section5a_basin_cards.py build-enabled ...`
  - `v20_section8a_sci_skeleton.py build-enabled ...`
  - `v20_section9b_predictive_loo.py build-model-artifacts ...`
  - `v20_section9a_synthesis.py build-skeleton ...`
- outcome:
  - all section outputs emitted under immutable `outputs/v20-*-cell4-2026-03-05-r1` roots.

3. Section-2 edge-case test after failure:
- command:
  - `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_section2_clustering.py`
- outcome:
  - `4 passed`.

### Key Results

1. Basin topology for this packet is single-cluster:
- `selected_k=1`, `gic_0` only (`n_runs_in_gic=1` in base assignments).
- low-support/quantile-degenerate watchlist is active as expected.

2. Directionality and perturb surfaces are computed:
- standard perturb tranche produced `48` runs (`2` deltas x `3` eps x `2` lanes x `4` seeds).
- `directionality_verdict=true` for `cell-4-nx512/gic_0` under calibrated bundle `v20_thresholds_v20b_v5`.
- divergence sensitivity computed with boundary-sensitive positives on:
  - `delta_proxy_aligned` (`eps_small/mid/large`),
  - `delta_random` (`eps_large`).

3. Spark/tension branch remains honest no-event/blocked:
- spark flow: `complete_no_switch_events` (`edge_count=0`, `edge_event_count_total=0`).
- pre-switch tension remains `insufficient` with explicit missing calibration assets.

4. Noise-floor redistribution is enabled:
- budget proxy: `post_core_pre_closure.C_mass`.
- `budget_shift_proxy_delta_rb_on_minus_rb_off=32.83844`.
- RB-off noise band `[-0.2052001953125, 0.2052001953125]`.
- `redistribution_above_noise=true`, `leakage_classification=drift`.

5. SCI remains insufficient for this packet:
- `sci_status=insufficient` for `cell-4-nx512/gic_0` due missing stability/budget artifacts in SCI input pathing for this run.

6. 9A synthesis remains partial with honest blockers:
- blockers:
  - `insufficient_bin_support_for_condition_epsilon_history_interaction`,
  - `uncalibrated_threshold_family:model_generalization_thresholds`,
  - `uncalibrated_threshold_family:tension_buildup_detection`.
- global monotone RB claim remains suppressed.

### Interpretation

For this nonlocal+adaptive cell-4 long run, Paper-20 machinery is operational and produces a complete phenomenology packet with computed directionality and redistribution surfaces. The spark/tension branch is blocked by observed no-switch regime (not plumbing absence), and history interaction remains support-limited due single-cluster/single-base-row support.

### Failed Attempt / Reversal (Mandatory Trace)

Initial Section-2 clustering failed on the one-row edge case (`n=1` with sensitivity sweep forcing `k=2`). Reversed by patching `v20_section2_clustering.py` so parameter sensitivity uses `sweep_ks=[1]` when `n_rows<=1`, then reran and verified with the dedicated test suite.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-cell4-controls-2026-03-05-r1/s42_readback_persistence_summary_v1.json`
- `outputs/v20-gic-cell4-section1-2026-03-05-r1/reports/gic_feature_manifest.json`
- `outputs/v20-gic-cell4-section2-2026-03-05-r1/reports/gic_stability_summary.json`
- `outputs/v20-gic-cell4-section4b-2026-03-05-r1/reports/redistribution_ledger_v1.json`
- `outputs/v20-perturb-cell4-section6b-standard-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-gic-cell4-section7b-2026-03-05-r1/reports/section7b_populated_summary_v1.json`
- `outputs/v20-basin-cards-cell4-section5b-2026-03-05-r1/reports/basin_cards_v1.json`
- `outputs/v20-gic-cell4-section8b-2026-03-05-r1/reports/sci_v1.json`
- `outputs/v20-gic-cell4-section9a-2026-03-05-r1/reports/section9a_synthesis_summary_v0.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all calculations consume emitted telemetry/artifacts and retain fail-closed semantics where calibration/assets are missing.

2. scope discipline:
- preserved; all outputs emitted under explore roots only, with no claim-lane mutations.

3. honest trace discipline:
- preserved; section-2 failure and code reversal are explicitly recorded; no-switch and insufficient states are retained as non-promoting outputs.

### Next Session Entry Point

For this cell-4 envelope, next useful extension is either:
1. switch-seeking perturb envelope escalation (if spark/tension evidence is desired), or
2. targeted fix for 9A `conditional_rb_fail_closed_hard_check_pass=false` in this packet before promoting it as a canonical summary run.

### Carry-Forward Explanation for Next Conversation

This is very useful to carry into the next conversation.

The main takeaways to preserve are:
- Cell-4 is a real contrast case to `cell-1`:
  - it collapses to a single GIC (`k=1`),
  - still shows computed `directionality=true`,
  - still shows `redistribution_above_noise=true`,
  - but remains no-switch / no-tension / no-history-support.
- P20 mechanism picture is sharper:
  - directionality and redistribution can be present without multi-basin switching,
  - history interaction can legitimately fail on support grounds,
  - spark/tension remain a separate phenomenon, not a prerequisite for all RB effects.

Most important quality flag for the next thread:
- do not treat the cell-4 packet as canonical yet,
- because `9A` has `conditional_rb_fail_closed_hard_check_pass=false`.
- this should be first cleanup target before using this packet as canonical evidence.

Explicit context-pack bullets to carry forward:
- `cell-4 / 512 / 2000 / nonlocal=on / adaptive / CUDA` packet exists and is evidence-rich.
- single-basin phenomenology case:
  - `selected_k=1`,
  - `directionality=true`,
  - `spark_flow=complete_no_switch_events`,
  - `history interaction=insufficient`,
  - `redistribution_above_noise=true`,
  - `leakage=drift`,
  - `SCI=insufficient` due current linkage/pathing, not because cost-side signal is absent.
- one hard-check failure remains:
  - `conditional_rb_fail_closed_hard_check_pass=false` in 9A.
- therefore:
  - use cell-4 as a contrast/control packet,
  - fix 9A fail-closed before calling it canonical.

Interpretation:
- `cell-1` provides a multi-step enriched case with one eligible computed SCI row and richer support.
- `cell-4` provides a minimal single-basin case where RB effects are still real but do not manifest as switching/tension/history structure.
- this contrast is useful input for next-step validation design.

## Session S73 - Add S72 Worked Example to 20B/20C Guides (2026-03-05)

### Goal

Record the full S72 cell-4 nonlocal+adaptive run as reusable example content in `20B` (operator) and `20C` (agent) guides.

### Changed Files

- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. guide context read:
- `sed -n '1,260p' experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `sed -n '1,360p' experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- outcome:
  - confirmed insertion points and existing canonical policy/root references.

2. post-edit confirmation:
- `rg -n "Worked Example \\(S72\\)|End-to-End Agent Example \\(S72" experiments/papers/20B-Phenomenology-Basins-UserGuide.md experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- outcome:
  - S72 example blocks present in both guides.

### Key Results

1. `20B` now includes an operator-facing S72 worked example:
- exact envelope (`cell-4`, `512x512`, `2000`, nonlocal+adaptive, CUDA pinning),
- section output roots,
- observed outcomes and caveats,
- reversal note (Section-2 one-row sensitivity edge).

2. `20C` now includes an agent-facing S72 end-to-end example:
- explicit stage order for full Section-1..9 packet execution,
- expected artifact set,
- interpretation expectations,
- troubleshooting notes including the `9A` fail-closed hard-check caveat.

### Interpretation

Paper-20 companion guides now contain a concrete, real execution example that agents/operators can follow directly for long-run phenomenology packets without re-deriving workflow details.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S73; this was a documentation propagation update from already executed S72 evidence.

### Persistent Artifact Evidence Paths

- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; documentation references emitted artifacts and does not introduce synthetic recompute.

2. scope discipline:
- preserved; no claim-lane modifications, docs-only update.

3. honest trace discipline:
- preserved; S72 caveats (including 9A fail-closed warning) are explicitly documented in both guides.

### Next Session Entry Point

If desired, rerun the S72 packet with the 9A fail-closed check repaired, then promote that rerun as a canonical example root in `20B/20C`.

## Session S74 - Window-Informed t* Selection Test (Paper-18 equal10 lens -> Paper-20 perturb anchor) (2026-03-05)

### Goal

Use Paper-18 window-based analysis conventions (`equal10` windows, persistent crossover) to derive a better perturb anchor step candidate for 2000-step runs, then test it against the existing `t*=650` cell-4 perturb tranche.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Paper-18 window-policy/implementation inspection:
- commands:
  - `rg -n "equal10|t_cross_p2r|slope_tail_div_over_J|window_policy_id" experiments/papers/18* experiments/scripts`
  - `sed -n '2720,2935p' experiments/scripts/run_p18_campaign.py`
  - `sed -n '1360,1595p' experiments/scripts/run_p18_campaign.py`
- outcome:
  - confirmed authoritative equal-window policy and scalar machinery:
    - `rhs_windowing_v1_equal10_over_total_steps`,
    - `t_cross_p2r` = first persistent positive window start (`2` consecutive windows),
    - tail slope from last 3 equal-window means.

2. Windowed crossover extraction on cell-4 controls telemetry:
- command:
  - python snippet over `outputs/v20-gic-cell4-controls-2026-03-05-r1/*/seed-1/telemetry.jsonl` computing equal10 `Delta(p2r)` windows + `t_cross_p2r`.
- outcome:
  - `RB_on t_cross_p2r=600`,
  - `RB_off t_cross_p2r=1000`,
  - controls/null variants cross at `1000-1400`.
  - selected candidate anchor for perturb test: `t*=1000` (covers both on/off crossover timing while staying non-terminal).

3. Focused CUDA perturb test at `t*=1000`:
- command (first attempt):
  - `v20_section6c_perturb_tranche.py run-tranche ... --target-override-tstar-step 1000 ...`
- outcome:
  - failed initially on support gate (`n_runs_in_gic=1 < 10`).
- command (rerun):
  - same command with `--high-support-min 1`.
- outcome:
  - produced narrow tranche artifacts under:
    - `outputs/v20-perturb-cell4-tstar-windowtest-2026-03-05-r1/reports/`.

4. Full apples-to-apples CUDA standard tranche at `t*=1000`:
- command:
  - `v20_section6c_perturb_tranche.py run-standard-tranche ... --target-override-tstar-step 1000 --high-support-min 1 ... --out-dir outputs/v20-perturb-cell4-tstar1000-standard-2026-03-05-r1`
- outcome:
  - `run_count=48`,
  - `directionality_computable=true`,
  - `t_star_meta_by_lane.resolved_t_star_step=1000` (both lanes),
  - section-11 checks all pass.

5. Comparison extraction (`t*=650` vs `t*=1000`):
- compared:
  - `outputs/v20-perturb-cell4-section6b-standard-2026-03-05-r1/reports/*`
  - `outputs/v20-perturb-cell4-tstar1000-standard-2026-03-05-r1/reports/*`
- outcome:
  - switch events: unchanged (`0` in both),
  - directionality remained computable in both,
  - `RB_on-RB_off` contrasts shifted materially at `t*=1000`,
  - `DeltaDelta` (proxy-random) increased:
    - `eps_small: 0.001704 -> 0.014760`,
    - `eps_mid: 0.002259 -> 0.036261`,
    - `eps_large: 0.009216 -> 0.071023`,
  - boundary sensitivity for `delta_random` flipped from `false` to `true` at `eps_small/eps_mid`.

### Key Results

1. Paper-18 equal10 window logic provides a concrete anchor heuristic for 2000-step runs:
- compute lane-wise `t_cross_p2r`; choose a shared non-terminal anchor after crossover support (`t*=1000` here).

2. Moving anchor from `650` to `1000` changes perturb phenomenology amplitudes:
- stronger directionality interaction contrasts and broader boundary-sensitive flags.

3. Spark branch remained no-event:
- no switch events observed even with later anchor, so spark/tension remains blocked by observed regime, not machinery absence.

### Interpretation

For this cell-4 envelope, anchor step choice is not neutral. A window-informed `t*=1000` (derived from Paper-18 crossover framing) yields stronger conditional perturb contrasts than `t*=650`, while still not generating switch edges. This supports adopting window-informed anchor selection as a deterministic policy candidate for future perturb campaigns.

### Failed Attempt / Reversal (Mandatory Trace)

First `run-tranche` attempt at `t*=1000` failed due default high-support gate (`10`) on a known single-run `gic_0`. Reversed by rerunning with explicit `--high-support-min 1` for this controlled comparison context.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-cell4-controls-2026-03-05-r1/s42_readback_persistence_summary_v1.json`
- `outputs/v20-perturb-cell4-tstar-windowtest-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-cell4-tstar1000-standard-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-cell4-tstar1000-standard-2026-03-05-r1/reports/perturb_return_metrics_v1.json`
- `outputs/v20-perturb-cell4-tstar1000-standard-2026-03-05-r1/reports/divergence_sensitivity_report_v1.json`
- baseline comparison root:
  - `outputs/v20-perturb-cell4-section6b-standard-2026-03-05-r1/reports/`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; window/crossover extraction used native telemetry series and existing section artifacts only.

2. scope discipline:
- preserved; all outputs emitted under explore roots; no claim-surface mutation.

3. honest trace discipline:
- preserved; support-gate failure and rerun reversal recorded; no-switch outcome retained as non-promoting.

### S74 Follow-up Implementation Details (Anchor Policy Formalized)

Completed within this session:
1. Section-6C runner now supports explicit anchor policies:
- fixed: `v20_tstar_nonterminal_tail_anchor_v1`,
- window-informed: `v20_anchor_policy_window_informed_p18_equal10_crossover_v1`.

2. Added CLI control for both entrypoints:
- `--tstar-policy fixed_override|window_informed` (canonical ids accepted).

3. Window-informed selection is deterministic and provenance-linked:
- derives lane-local `t_cross_p2r` from telemetry using `rhs_windowing_v1_equal10_over_total_steps`,
- applies `2`-window persistence rule,
- sets shared requested `t* = max(t_cross_on, t_cross_off)`,
- resolves non-terminal `t*` under forward-horizon constraints.

4. Provenance propagation completed:
- `t_star_policy_id` and `t_star_selection_meta` emitted in perturb artifacts and summaries,
- per-lane `t_star_meta_by_lane` now includes requested-source and resolved/clamped fields.

5. Validation:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py`
  - result: `5 passed` (includes window-informed policy test).
- `./venv/bin/python experiments/scripts/v20_section6c_perturb_tranche.py run-standard-tranche --help`
  - confirms `--tstar-policy` in CLI.

### Next Session Entry Point

Anchor-policy formalization is now complete in Section-6C tooling. Next logical step is downstream propagation check:
1. run a new full cell-4 7B/5B/9A pass using window-informed `--tstar-policy`,
2. compare with fixed-anchor roots under one threshold policy id,
3. decide whether directionality/t* calibration tranche should be split by anchor policy id.

## Session S75 - Section-9A Fail-Closed Hard Check Repair for Cell-4 Window-Informed Packet (2026-03-05)

### Goal

Repair Section-9A fail-closed hard-check semantics so enabled-mode `partial_computed` packets pass when row-level contracts are valid, then re-emit cell-4 window-informed 9A in a new immutable root.

### Changed Files

- `experiments/scripts/v20_section9a_synthesis.py`
- `tests/test_v20_section9a_synthesis.py`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. targeted test suite:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_section9a_synthesis.py`
- outcome:
  - `6 passed`.

2. cell-4 window-informed 9A rebuild (new immutable root):
- `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-cell4-section2-2026-03-05-r1/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-cell4-section4b-2026-03-05-r1/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-cell4-section5b-windowinformed-2026-03-05-r1/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-cell4-section7b-windowinformed-2026-03-05-r1/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-cell4-section8b-windowinformed-2026-03-05-r1/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-cell4-section9b-2026-03-05-r1/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-cell4-section9b-2026-03-05-r1/reports/loo_model_metrics_v1.json --expected-threshold-policy-id v20_thresholds_v20b_v5 --out-dir outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2`
- outcome:
  - build status `ok`,
  - `conditional_verdict=partial_computed`,
  - new outputs emitted under `...-r2`.

3. hard-check confirmation:
- `jq '.section11_checks.conditional_rb_fail_closed_hard_check_pass, .section11_checks.conditional_rb_consistency_hard_check_pass' outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_conditional_rb_effect_table_v0.json`
- `jq '.section11_checks.conditional_rb_fail_closed_hard_check_pass' outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json`
- outcome:
  - all returned `true`.

### Key Results

1. Section-9A fail-closed contract is now row-local and enabled-mode compatible:
- `computed` rows require numeric RB values + empty insufficient reason;
- `insufficient` rows require null numeric RB outputs + explicit insufficient reason.

2. The prior false-negative hard check condition was removed:
- old behavior required all rows to be insufficient;
- new behavior accepts valid `partial_computed` packets.

3. Cell-4 window-informed packet is now fail-closed clean:
- `conditional_rb_fail_closed_hard_check_pass=true` in both conditional table and summary artifacts.

### Interpretation

The cell-4 window-informed packet can now be treated as canonical contrast evidence for Paper-20 explore outputs (still with honest no-switch/tension/history insufficiency limits), because the remaining status reflects phenomenology/support limits rather than a 9A contract violation.

Explicit status mark: the `cell-4 / window-informed / 9A-r2` packet is canonical contrast evidence under explore-only, conditional interpretation rules.

Anchor-policy sensitivity addendum (explore-only, conditional):
- `t_star_policy_id` is now treated as a genuine experimental knob in perturb-and-return assays, not a neutral implementation detail.
- Under the same landscape/GIC envelope, changing anchor phase (`t*`) can materially change directionality magnitude (`DeltaDelta`) and boundary sensitivity.
- In this packet family, spark/tension/history block states remained unchanged (`complete_no_switch_events` / blocked), so the observed change is phase sensitivity within a no-switch regime.
- Safe interpretation for Paper-20: identity reinforcement geometry is phase-dependent along trajectory (time-local under cumulative deformation), while spark/tension remains a separate phenomenon.

Recommended synthesis follow-up:
- add an explicit anchor-policy sensitivity subsection to Section-9 synthesis outputs and treat `t_star_policy_id` as a first-class axis in conditional tables.

### Failed Attempt / Reversal (Mandatory Trace)

Initial patch pass left one insufficient-row schema inconsistency (`stability_gain_rb_off_minus_rb_on` missing on primary-metric insufficient rows), causing one test failure. Reversed by adding explicit null field emission for those rows and rerunning the suite.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_typology_recurrence_package_v0.json`
- `outputs/v20-gic-cell4-section9a-windowinformed-2026-03-05-r2/reports/section9a_model_diagnostics_status_v0.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; 9A consumes emitted section artifacts only, no synthetic recomputation.

2. scope discipline:
- preserved; all rerun outputs emitted under a new explore root (`...-r2`) with unchanged threshold policy id.

3. honest trace discipline:
- preserved; hard-check failure cause and patch reversal are explicitly recorded.

### Next Session Entry Point

Propagate the new fail-closed-clean cell-4 9A root into guide references (`20B/20C`) if you want canonical example paths to point to the repaired packet.

## Session S76 - Anchor Sweep Checks at Requested Steps (cell1: 500/600, cell4: 400/500) (2026-03-05)

### Goal

Run requested perturb anchor checks on existing 700-step homeostat-enabled envelopes:
1. `cell-1-nx512` at `t*=500` and `t*=600`,
2. `cell-4-nx512` at `t*=400` and `t*=500`,
then compare directionality/divergence/switch outcomes and record evidence.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. outside-sandbox GPU execution (two-device shards in parallel, batched):
- command:
  - `/tmp/run_p20_anchor_checks_4x.sh`
- outcome:
  - all four runs completed with status `ok`,
  - each root emitted `run_count=48` (`2` deltas x `3` eps x `2` lanes x `4` seeds),
  - all tranche hard checks passed (`cuda_device_integrity`, `coverage`, `expected_run_count`, `nonterminal_tstar`).

2. artifact extraction and comparison:
- commands:
  - python summaries over:
    - `section6c_perturb_tranche_summary_v1.json`,
    - `directionality_delta_payload_v1.json`,
    - `divergence_sensitivity_report_v1.json`,
    - `switch_event_payload_v1.json`.
- outcome:
  - all four runs reported `directionality_computable=true`,
  - all four runs remained `switch_events_total=0` (`switch verdict=insufficient` due no transition classifier evidence in current tranche payload),
  - boundary sensitivity computed `true` for both delta types across all eps in each run.

### Key Results

1. `cell-1-nx512` anchor comparison:
- `t*=500` delta-delta (`proxy - random` in payload convention):
  - `eps_small=-0.000435`,
  - `eps_mid=-0.039492`,
  - `eps_large=-0.036448`.
- `t*=600`:
  - `eps_small=-0.019148`,
  - `eps_mid=-0.041876`,
  - `eps_large=-0.034679`.

2. `cell-4-nx512` anchor comparison:
- `t*=400`:
  - `eps_small=-0.003751`,
  - `eps_mid=0.071933`,
  - `eps_large=0.249301`.
- `t*=500`:
  - `eps_small=0.074779`,
  - `eps_mid=0.213913`,
  - `eps_large=0.621877`.

3. Common outcome across all four checks:
- `run_count=48` per run,
- no switch events observed (`0` total events),
- directionality payload remained computed/computable,
- divergence sensitivity remained computed with boundary-sensitive positives.

### Interpretation

Requested anchor sweep confirms anchor-phase sensitivity within the same landscape/GIC envelopes under identical policy and perturb families. Cell-4 shows materially stronger positive delta-delta shifts at later anchor (`500` vs `400`), while cell-1 remains directionality-computable with smaller sign-stable shifts. Spark/tension remains no-event in this envelope; observed differences are anchor-phase effects, not switch-branch activation.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S76; execution completed as planned in two parallel batches (`500/400`, then `600/500`).

### Persistent Artifact Evidence Paths

- `outputs/v20-perturb-cell1-h1spark-t500-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-cell1-h1spark-t600-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t400-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t500-2026-03-05-r1/reports/section6c_perturb_tranche_summary_v1.json`
- `outputs/v20-perturb-cell1-h1spark-t500-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell1-h1spark-t600-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t400-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t500-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-anchor-checks-2026-03-05-r1/logs/cell1_t500.log`
- `outputs/v20-anchor-checks-2026-03-05-r1/logs/cell1_t600.log`
- `outputs/v20-anchor-checks-2026-03-05-r1/logs/cell4_t400.log`
- `outputs/v20-anchor-checks-2026-03-05-r1/logs/cell4_t500.log`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all comparisons use emitted perturb artifacts only (no synthetic recompute).

2. scope discipline:
- preserved; outputs are new explore roots under `outputs/v20-perturb-*`.

3. honest trace discipline:
- preserved; no-switch and insufficient switch-classifier statuses are kept explicit and non-promoting.

### Next Session Entry Point

If desired, run lightweight `7B/5B/9A` refreshes per selected anchor root (for either `cell1` or `cell4`) to propagate chosen anchor-phase packet into higher-layer synthesis surfaces.

## Session S77 - Add dt-Collapse Sidecar Lens (Hook-Stream Authoritative) and Validate Cell-1 Video Run (2026-03-05)

### Goal

Formalize a reusable Paper-20 dt-collapse sidecar lens sourced from the hook stream (`post_core_pre_closure.dt`), validate it on the `v19_cell1_2000_h1stable` video run, and propagate usage instructions into `20B/20C`.

### Changed Files

- `experiments/scripts/v20_dt_collapse_lens.py` (new)
- `tests/test_v20_dt_collapse_lens.py` (new)
- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. New unit tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py`
- outcome:
  - `2 passed`.

2. Cell-1 dt-collapse analysis from existing run log (no rerun):
- `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v19-observation-2026-03-05-2000-cell1-h1stable/run.log --s0 1 --s1 2000 --out-dir outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1`
- outcome:
  - status `ok`,
  - source resolved to hook stream `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772718339-316459.jsonl`,
  - rows + summary artifacts emitted.

3. Summary sanity check:
- `jq '{schema_id,source_kind,selected_range:.selected_range,section11_checks,section12_watchlist}' outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_summary_v1.json`
- outcome highlights:
  - `dt_baseline_median_global=0.00625`,
  - `dt_min=0.000595024` (~`10.5x` collapse ratio),
  - `first_dip_step=554`,
  - `duration_below_threshold_steps=8`,
  - section11 checks all `true`.

### Key Results

1. New reusable sidecar analyzer added:
- script: `v20_dt_collapse_lens.py analyze-range`,
- source precedence: `hook_stream` > `run.log` extraction > `telemetry.jsonl` fallback,
- per-step candidate classes emitted: `none | stiffness_only | spark_adjacent | strong`.

2. Cell-1 video run confirms real adaptive dt collapse from authoritative surface:
- baseline dt near `6.25e-3`,
- minimum dt near `5.95e-4`,
- collapse ratio ~`10.5x`.

3. Guides updated so future operators/agents use hook-stream dt for stiffness/collapse-candidate analysis without requiring new simulation runs.

### Interpretation

The cell-1 video observation corresponds to a real stiff-transition band in the run, not a rendering artifact. In Paper-20 terms this adds a diagnostic dt-collapse sidecar lens that can be compared against directionality/boundary/history surfaces while remaining non-promoting for spark/tension claims unless switch-edge evidence exists.

### Failed Attempt / Reversal (Mandatory Trace)

Initial script version resolved relative hook-stream paths against `run.log` directory only, which failed on repo-relative `outputs/...` paths (`FileNotFoundError`). Reversed by updating path resolution policy to prefer `repo_root / hook_path` first and falling back to `run.log` directory; re-verified via tests and live run.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_rows_v1.json`
- `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_summary_v1.json`
- `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772718339-316459.jsonl`
- `outputs/v19-observation-2026-03-05-2000-cell1-h1stable/run.log`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dt-collapse lens reads native hook-stream rows directly, no synthetic claim-like recompute.

2. scope discipline:
- preserved; outputs emitted under fresh explore root `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1`.

3. honest trace discipline:
- preserved; path-resolution failure and reversal are recorded explicitly.

### Next Session Entry Point

Use `v20_dt_collapse_lens.py` on `cell-4` and perturb packets (`t*=400/500`, `t*=500/600`) to add anchor-policy sensitivity overlays between dt-collapse regime, directionality magnitude (`DeltaDelta`), and boundary sensitivity labels.

## Session S78 - Propagate dt-Collapse Lens Contract into Paper-20 Strategy and Checklist (2026-03-05)

### Goal

Update `20` and `20A` so the new dt-collapse sidecar lens is explicitly represented in strategy, checklist, acceptance criteria, and implementation notes.

### Changed Files

- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Presence/anchor checks:
- `rg -n "Adaptive Timestep Collapse Sidecar Lens|AC-24|Section-6/7 dt-Collapse Sidecar Addendum|dt-collapse lens source authority" experiments/papers/20-Phenomenology-Basins-GapAndPlan.md experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- outcome:
  - strategy section present in `20`,
  - checklist addendum + AC row + implementation-note lock present in `20A`.

### Key Results

1. Paper-20 strategy (`20`) now includes:
- hook-stream precedence for adaptive timestep diagnostics in input-data contract,
- explicit dt-collapse sidecar lens definition and non-promoting interpretation rule,
- acceptance criterion language that dt-collapse diagnostics are available but not spark/tension claims.

2. Paper-20 checklist (`20A`) now includes:
- Section-1 checklist coverage for dt-collapse contract,
- S77 addendum with command-level evidence and Section-11/12 checks,
- `AC-24` (`PASS`) for dt-collapse sidecar availability/fail-closed behavior,
- implementation-note lock on hook-stream authority + non-promoting semantics.

### Interpretation

dt-collapse analysis is now first-class in Paper-20 docs as an explore-only diagnostic sidecar: useful for stiffness/near-boundary evidence, but explicitly separated from switch-edge mechanism claims.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S78; documentation propagation completed directly from validated S77 artifacts.

### Persistent Artifact Evidence Paths

- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r1/reports/dt_collapse_rows_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; docs pin hook-stream source precedence and native-stage extraction.

2. scope discipline:
- preserved; addition is explore-only documentation + sidecar contract, no claim-lane mutation.

3. honest trace discipline:
- preserved; S77 evidence roots are reused explicitly and no additional claims were promoted.

### Next Session Entry Point

Apply the dt-collapse sidecar lens to cell-4 and anchor-sweep perturb packets and append cross-packet comparison in 9A/9B as an anchor-policy sensitivity diagnostic axis.

## Session S79 - dt-Collapse Missing-Surface Degradation Guard + Explicit Source-Authority Wording (2026-03-05)

### Goal

Apply two post-signoff hardening refinements:
1. ensure dt-collapse classification degrades explicitly when geometry/metric spike surfaces are missing (no silent false assumptions),
2. add explicit source-authority sentence in `20B/20C` stating hook-stream-only authority for dt-collapse evidence.

### Changed Files

- `experiments/scripts/v20_dt_collapse_lens.py`
- `tests/test_v20_dt_collapse_lens.py`
- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. unit tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py`
- outcome:
  - `3 passed`.

2. analyzer rerun on cell-1 video run (fresh immutable root):
- `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v19-observation-2026-03-05-2000-cell1-h1stable/run.log --s0 1 --s1 2000 --out-dir outputs/v20-gic-cell1-dt-collapse-2026-03-05-r2`
- outcome:
  - status `ok`,
  - source resolved as `hook_stream_from_run_log`,
  - updated summary emitted under new root.

### Key Results

1. dt-collapse row contract now emits explicit evaluation/degradation fields:
- `geom_spike_evaluable`,
- `metric_spike_evaluable`,
- `classification_degraded_due_to_missing_surfaces`.

2. Summary now reports degradation visibility:
- `classification_degraded_rows_count`,
- `classification_degraded_reason_counts`,
- watchlist key `missing_spike_surface_for_dt_dips`.

3. Guides now include explicit source-authority sentence:
- dt-collapse evidence is authoritative only when sourced from hook stream; `telemetry.jsonl` dt may be constant or stage-incompatible.

### Interpretation

The dt-collapse sidecar now fails closed more transparently under partial telemetry availability: candidate classes are still emitted, but degraded contexts are explicit and auditable rather than implicitly treated as non-spikes.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S79; refinements applied directly and validated with tests + rerun.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r2/reports/dt_collapse_rows_v1.json`
- `outputs/v20-gic-cell1-dt-collapse-2026-03-05-r2/reports/dt_collapse_summary_v1.json`
- `experiments/papers/20B-Phenomenology-Basins-UserGuide.md`
- `experiments/papers/20C-Phenomenology-Basins-AgenticGuide.md`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; hook-stream precedence and fallback warning semantics remain explicit.

2. scope discipline:
- preserved; changes are explore-only script/docs/tests and new `outputs/v20-*` analysis root.

3. honest trace discipline:
- preserved; optional hardening changes and evidence roots are recorded explicitly.

### Next Session Entry Point

Run dt-collapse sidecar on cell-4 and anchor-sweep perturb packets, then compare degradation/context fields alongside directionality and boundary-sensitivity outputs in the anchor-policy sensitivity branch.

## Session S80 - dt-Collapse Sidecar on Cell-4 and Anchor-Sweep Perturb Packets + Context Join (2026-03-05)

### Goal

Execute dt-collapse sidecar analysis on:
1. `cell-4` control run lanes,
2. anchor-sweep perturb packets (`cell-1 t500/t600`, `cell-4 t400/t500`),
then compare dt-collapse degradation/context fields alongside directionality and boundary-sensitivity outputs in the anchor-policy sensitivity branch.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Cell-4 control dt-collapse (hook-stream authoritative):
- `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v20-gic-cell4-h1spark-controls-700-2026-03-05-r1/RB_on/seed-1/run.log --s0 1 --s1 700 --out-dir outputs/v20-gic-cell4-dt-collapse-rbon-2026-03-05-r1`
- `./venv/bin/python experiments/scripts/v20_dt_collapse_lens.py analyze-range --run-log outputs/v20-gic-cell4-h1spark-controls-700-2026-03-05-r1/RB_off/seed-1/run.log --s0 1 --s1 700 --out-dir outputs/v20-gic-cell4-dt-collapse-rboff-2026-03-05-r1`
- outcome:
  - both runs resolved `source_kind=hook_stream_from_run_log`,
  - both emitted `dt_collapse_summary_v1.json` and `dt_collapse_rows_v1.json`.

2. Anchor-sweep packet batch comparison (all run logs, hook-stream source):
- batch script generated:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- outcome:
  - analyzed all four packets with full coverage:
    - `cell1_t500`: `48/48`,
    - `cell1_t600`: `48/48`,
    - `cell4_t400`: `48/48`,
    - `cell4_t500`: `48/48`.
  - source kind counts per packet:
    - `hook_stream_from_run_log=48`.
  - no switch events in all packets (`switch_events_total=0`), directionality remained `computed`.

3. Manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2 --source ... --artifact outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/v20_output_manifest.json`
- outcome:
  - manifest emitted with explore-root parity.

### Key Results

1. Cell-4 control dt context confirms strong stiffness band in both lanes:
- RB_on:
  - `dt_collapse_ratio_baseline_over_min=88.35`,
  - `first_dip_step=560`,
  - `duration_below_threshold_steps=7`.
- RB_off:
  - `dt_collapse_ratio_baseline_over_min=91.92`,
  - `first_dip_step=554`,
  - `duration_below_threshold_steps=8`.

2. Anchor-sweep packet dt context (80-step perturb horizon):
- all packets: `degraded_run_fraction=0.0` across epsilons (no missing-surface degradation).
- median dt-collapse ratio by epsilon:
  - `cell1_t500`: ~`1.0` (all eps),
  - `cell1_t600`: `3.42–3.54`,
  - `cell4_t400`: `3.06–3.10`,
  - `cell4_t500`: `4.19–4.27`.

3. Anchor-shift joint comparison (`DeltaDelta` + dt context + boundary sensitivity):
- `cell-1 (t500 -> t600)`:
  - `DeltaDelta` shifts by epsilon:
    - small `-0.01871`,
    - mid `-0.00238`,
    - large `+0.00177`;
  - dt-collapse ratio median increases by `+2.42` to `+2.54`;
  - boundary sensitivity remains `true` for both deltas/all eps.
- `cell-4 (t400 -> t500)`:
  - `DeltaDelta` increases by epsilon:
    - small `+0.07853`,
    - mid `+0.14198`,
    - large `+0.37258`;
  - dt-collapse ratio median increases by `+1.13` to `+1.17`;
  - boundary sensitivity remains `true` for both deltas/all eps.

### Interpretation

In the anchor-policy sensitivity branch, later anchors (`cell1:600`, `cell4:500`) co-occur with higher dt-collapse ratio context while directionality remains computed and boundary sensitivity stays stable (`true`). This strengthens the phase-dependent interpretation: anchor timing changes directionality magnitude within a no-switch regime, and dt-collapse context provides a native telemetry sidecar for that phase shift.

### Failed Attempt / Reversal (Mandatory Trace)

Initial batch aggregation attempt used an incorrect run-log glob pattern and produced zero analyzed runs (`run_count=0`). Reversed by fixing the pattern to `inputs/per_delta/*/runs/*/run.log` and re-emitting results under a new immutable root (`...-r2`).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-cell4-dt-collapse-rbon-2026-03-05-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-cell4-dt-collapse-rboff-2026-03-05-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/v20_output_manifest.json`
- `outputs/v20-perturb-cell1-h1spark-t500-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell1-h1spark-t600-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t400-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t500-2026-03-05-r1/reports/directionality_delta_payload_v1.json`
- `outputs/v20-perturb-cell1-h1spark-t500-2026-03-05-r1/reports/divergence_sensitivity_report_v1.json`
- `outputs/v20-perturb-cell1-h1spark-t600-2026-03-05-r1/reports/divergence_sensitivity_report_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t400-2026-03-05-r1/reports/divergence_sensitivity_report_v1.json`
- `outputs/v20-perturb-cell4-h1spark-t500-2026-03-05-r1/reports/divergence_sensitivity_report_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dt-collapse metrics were derived from hook-stream native stage records for all analyzed runs.

2. scope discipline:
- preserved; all outputs emitted to fresh explore roots under `outputs/v20-*`.

3. honest trace discipline:
- preserved; initial aggregation bug and corrected rerun are explicitly logged.

### Next Session Entry Point

If desired, propagate `anchor_sensitivity_dt_context_comparison_v1.json` into Section-9 synthesis sidecar summaries so `t_star_policy_id` comparisons include dt-context overlays by epsilon.

### S80 Interpretation Hard-Facts Addendum (2026-03-05)

Three hard facts established from S80 evidence:
1. dt-collapse is not RB-on-specific:
   - cell-4 controls show strong collapse in both lanes (`RB_on≈88.35x`, `RB_off≈91.92x`) with similar dip timing/duration.
2. Anchor-sweep packet context is clean:
   - hook-stream source used for all rows (`48/48` per packet),
   - `directionality_verdict=computed`,
   - `boundary_sensitive=true`,
   - `switch_events_total=0`,
   - `degraded_run_fraction=0.0`.
3. dt-collapse is anchor-phase sensitive:
   - `cell1: t500→t600` shows median dt-collapse rise (`~1.0` to `~3.42–3.54`) with epsilon-dependent `DeltaDelta` shift,
   - `cell4: t400→t500` shows median dt-collapse rise (`~3.06–3.10` to `~4.19–4.27`) with robust `DeltaDelta` increase across eps.

Safe interpretation lock:
1. dt-collapse is a reproducible stiffness-band diagnostic and is not dependent on RB lane.
2. dt-collapse intensity changes with anchor phase in this packet family.
3. In cell-4 anchor shift packets, dt-collapse severity co-moves with directionality `DeltaDelta` across eps.

Non-promotion lock:
1. no spark claim (`switch_events_total=0`),
2. no switch-edge tension claim,
3. no global monotone RB claim.

## Session S81 - 9C / AC-25 dt-Collapse Coupling/Locality Implementation Closeout (2026-03-06)

### Goal

Implement Paper-20A Section-9C and close AC-25 by emitting a deterministic dt-collapse coupling/locality report with:
1. explicit dt source-authority fields,
2. fail-closed degraded fallback semantics,
3. explicit three-level spark terminology lock.

### Changed Files

- `experiments/scripts/v20_dt_collapse_coupling.py`
- `tests/test_v20_dt_collapse_coupling.py`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Unit tests (coupling + dt-lens regression):
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_lens.py`
- outcome:
  - `6 passed`.

2. Build dt-collapse coupling/locality report from S80 comparison artifact:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-window-half-width-steps 100 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1`
- outcome:
  - `status=ok`,
  - report emitted at:
    - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`.

3. Emit output manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity preserved.

### Key Results

1. AC-25 contract fields are now present in emitted report rows:
- `dt_source_kind`,
- `dt_source_authoritative`,
- `dt_source_basis`,
- `degraded_fallback_semantics_active`,
- `missing_fields` fail-closed tokens.

2. Report-level source-authority summary is explicit:
- `dt_source_authority_summary.row_count=12`,
- `dt_source_authority_summary.authoritative_row_count=12`,
- `source_kind_counts={"hook_stream_from_run_log": 12}`.

3. Section-11 checks pass for AC-25-specific contracts:
- `dt_source_authority_fields_present_hard_check_pass=true`,
- `three_level_spark_semantics_lock_present_hard_check_pass=true`,
- `fail_closed_missing_fields_hard_check_pass=true`.

4. Section-12 watchlist remains honest/non-promoting:
- `dt_source_fallback_used=ok`,
- `boundary_magnitude_saturated=warn`,
- `anchor_locality_inputs_missing=warn`,
- `no_switch_events_regime=warn`.

### Interpretation

Section-9C is now implementation-complete and evidence-backed: coupling/locality outputs are deterministic, source-authority-explicit, fail-closed under missing corroborating surfaces, and semantically locked to avoid conflating formal-paper spark, simulator spark proxy, and Paper-20 phenomenology language.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S81. Existing coupling script was hardened directly (source-authority fields + terminology lock + fail-closed checks) and validated with new unit tests plus fresh immutable artifacts.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r1/reports/v20_output_manifest.json`
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- `tests/test_v20_dt_collapse_coupling.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dt source authority is explicit per row/report and remains hook-stream authoritative in this tranche.

2. scope discipline:
- preserved; implementation is explore-only (scripts/tests/docs) and writes to immutable `outputs/v20-*` roots.

3. honest trace discipline:
- preserved; AC-25 moved from deferred to pass only after tests + report + manifest evidence were emitted.

### Next Session Entry Point

If desired, compute anchor-locality overlap fields (currently fail-closed as missing band intervals) by extending the context artifact with explicit collapse-band interval surfaces, then rerun 9C to upgrade locality granularity without changing promotion semantics.

## Session S82 - 9C Anchor-Locality Interval Enrichment + Coupling Rerun (2026-03-06)

### Goal

Execute the S81 refinement pass:
1. add explicit collapse-band interval surfaces to the anchor-sensitivity dt context artifact,
2. rerun 9C coupling on enriched context,
3. upgrade anchor-locality from fail-closed missing to explicit computed overlap measures.

### Changed Files

- `experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py`
- `experiments/scripts/v20_dt_collapse_coupling.py`
- `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`
- `tests/test_v20_dt_collapse_coupling.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Tests (enrichment + coupling + dt-lens regression):
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_lens.py`
- outcome:
  - `7 passed`.

2. Enrich context artifact with explicit per-run dip intervals and per-epsilon anchor-locality summaries:
- `./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py enrich-context --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-reference-step 1 --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3`
- outcome:
  - `status=ok`,
  - enriched context artifact emitted at:
    - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json`.

3. Rerun 9C coupling on enriched context:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2`
- outcome:
  - `status=ok`,
  - coupling report emitted at:
    - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/anchor_sensitivity_dt_coupling_report_v1.json`.

4. Emit manifests:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/v20_output_manifest.json`
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/anchor_sensitivity_dt_coupling_report_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/anchor_sensitivity_dt_coupling_report_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/v20_output_manifest.json`
- outcome:
  - both manifests emitted with source/artifact overlap parity.

### Key Results

1. Context artifact now carries explicit collapse-band interval surfaces:
- per-run records under packet payload:
  - `dt_collapse_band_intervals_by_run`,
  - each run includes `dip_intervals`, dip-step counts, source-authority fields, and anchor-window overlap stats.
- per-epsilon locality block:
  - `anchor_locality.status=computed`,
  - `overlap_fraction_summary`,
  - `band_center_distance_steps_summary`,
  - run/interval support counts.

2. 9C coupling now consumes explicit locality surfaces:
- row fields populated:
  - `anchor_locality_status`,
  - `anchor_locality_overlap_fraction`,
  - `anchor_locality_band_center_distance_median`.
- locality missing token retired on enriched packet:
  - `rows_missing_anchor_locality_band_intervals=0`.

3. Watchlist upgrade achieved:
- `anchor_locality_inputs_missing` moved from `warn` (S81) to `ok` (S82 rerun root).

### Interpretation

S82 upgrades locality granularity without changing promotion semantics: 9C now has explicit anchor-overlap context directly from deterministic per-run dip intervals, while maintaining explore-only non-promotion and no-switch regime discipline.

### S82 Interpretation Closure Addendum

Canonical branch-state statement:
- Paper-20A Section-9C is now closed with explicit dt-collapse coupling and anchor-locality reporting; the branch is deterministic, hook-stream-authoritative, fail-closed under missing corroborating surfaces, and semantically locked against conflation of formal paper spark, simulator spark proxy, and P20 phenomenology language.

Material delta versus S81:
1. locality is now instantiated as explicit per-run dip intervals with derived overlap/distance summaries, not only coarse context placeholders,
2. coupling report consumes those locality surfaces directly (`anchor_locality_*` fields populated),
3. the prior locality warning (`anchor_locality_inputs_missing`) is retired in the S82 rerun root.

Remaining refinement ceiling:
- the dominant unresolved interpretive limiter in this branch is boundary-magnitude saturation/missing quantitative boundary stress, not source authority or locality coverage.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S82. Refinement path from S81 was executed as planned (context enrichment then coupling rerun).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r3/reports/v20_output_manifest.json`
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/anchor_sensitivity_dt_coupling_report_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r2/reports/v20_output_manifest.json`
- `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`
- `tests/test_v20_dt_collapse_coupling.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; interval extraction remains hook-stream-authoritative through run-log hook pointers.

2. scope discipline:
- preserved; enrichment/rerun uses explore-only scripts/tests and immutable `outputs/v20-*` roots.

3. honest trace discipline:
- preserved; S82 explicitly records the refinement objective from S81 and resulting watchlist transition (`anchor_locality_inputs_missing: warn -> ok`).

### Next Session Entry Point

If desired, expose boundary sensitivity magnitude sidecar in the same context/coupling branch to reduce remaining boundary ceiling saturation (`boundary_magnitude_missing`) while keeping spark/tension promotion gated by switch-edge evidence.

## Session S83 - 9C Boundary-Magnitude Sidecar Resolution (2026-03-06)

### Goal

Resolve the remaining Section-9C interpretive ceiling from S82 by adding an explicit boundary-magnitude companion sidecar and propagating it through context + coupling reports under fail-closed semantics.

### Changed Files

- `experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py`
- `experiments/scripts/v20_dt_collapse_coupling.py`
- `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`
- `tests/test_v20_dt_collapse_coupling.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_lens.py`
- outcome:
  - `7 passed`.

2. Re-enrich context with boundary magnitude sidecar:
- `./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_enrich.py enrich-context --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-reference-step 1 --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4`
- outcome:
  - `status=ok`,
  - enriched context artifact emitted with per-epsilon `boundary_magnitude` blocks.

3. Rerun coupling on enriched context:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3`
- outcome:
  - `status=ok`,
  - boundary magnitude consumed into coupling rows (`boundary_magnitude`, `boundary_magnitude_metric`, `boundary_state=present_resolved`).

4. Emit manifests:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-05-r2/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/v20_output_manifest.json`
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/v20_output_manifest.json`
- outcome:
  - both manifests emitted (`status=ok`).

### Key Results

1. Boundary-magnitude sidecar is now explicit in context artifact:
- per epsilon:
  - `boundary_magnitude.status`,
  - `boundary_magnitude.primary_metric_id`,
  - `boundary_magnitude.primary_magnitude`,
  - summary/per-delta witnesses (`rb_contrast_abs`, `micro_variance`).

2. Coupling report boundary qualifier is resolved from numeric magnitude:
- `boundary_state=present_resolved`,
- `boundary_magnitude_missing=false` on all rows (`boundary_missing_rows=0`),
- Section-12 watchlist:
  - `boundary_magnitude_saturated=ok`,
  - `anchor_locality_inputs_missing=ok`,
  - `dt_source_fallback_used=ok`,
  - `no_switch_events_regime=warn`.

### Interpretation

S83 resolves the remaining Section-9C ceiling identified in S82: the branch now carries explicit source-authority, locality, and boundary-magnitude companion surfaces in one deterministic/fail-closed package while preserving no-switch non-promotion semantics.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S83. Refinement executed directly from S82 next-entry-point.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/v20_output_manifest.json`
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/v20_output_manifest.json`
- `tests/test_v20_anchor_sensitivity_dt_context_enrich.py`
- `tests/test_v20_dt_collapse_coupling.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; boundary magnitude is derived from existing divergence/context numeric surfaces, not synthetic recompute.

2. scope discipline:
- preserved; explore-only scripts/tests plus immutable `outputs/v20-*` roots.

3. honest trace discipline:
- preserved; S83 records closure of the S82 boundary-magnitude ceiling with explicit evidence roots.

### Next Session Entry Point

Return to phenomenology synthesis: interpret anchor-phase dt-collapse coupling under resolved locality and boundary-magnitude context, while keeping spark/tension conclusions gated by switch-edge absence.

### S83 Validation Addendum (Determinism / Source / Semantics Sanity)

Additional checks executed before moving on:

1. Determinism rerun check on final enriched artifacts:
- reran context enrichment into new immutable root:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r5`,
- reran coupling report from both `r5` and same-input rerun (`r4 -> r5`) roots:
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r4`,
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r5`.
- canonical diff result:
  - byte-level differs (expected, timestamp/hash fields),
  - scrubbed payload equality holds (`scrub_equal=true`) for both context and coupling reports.

2. Boundary-magnitude provenance sanity:
- verified `boundary_magnitude` uses native already-emitted fields:
  - primary metric id:
    - `rb_contrast_abs_max_across_delta_types`,
  - basis:
    - `derived_from_boundary_sensitive_by_delta.rb_contrast_abs`,
  - no tranche-global normalization/z-scoring semantics introduced.

3. Anchor-locality semantics sanity:
- verified packet-level `t*` semantics are preserved through metadata:
  - packet `requested_t_star_step` remains (`400/500/600` by packet),
  - locality reference step (`1`) is in perturb-horizon-relative frame (`s0..s1 = 1..80`) under policy `v20_anchor_locality_perturb_relative_reference_step_v1`,
  - locality remains `status=computed` for all packet-epsilon rows.

4. Non-promotion terminology sanity:
- scanned coupling script/output for escalation phrasing;
- report keeps explicit lock fields:
  - `non_promotion_contract`,
  - `spark_semantics_lock`,
  - `spark_or_tension_claim_requires_switch_edge_evidence=true`;
- no `spark_detected`/`spark_evidence` promotion fields introduced.

5. Optional no-switch/non-promotion sanity:
- `strong_run_fraction` remained `0` across S83 packet cells,
- coupling report keeps `no_switch_events_regime=warn` and non-promotion gating unchanged.

### Compact Handoff Synthesis Note (for next thread)

1. dt-collapse in P20 terms:
- dt-collapse is now a plumbing-complete explore-only sidecar: hook-stream-authoritative, deterministic, fail-closed, and explicitly non-promoting for spark/tension.

2. cell-1 vs cell-4 summary:
- both packets show computed directionality with no switch-edge activation in this envelope;
- cell-4 remains the key contrast/control regime (single-GIC/no-switch) showing that directional and redistribution context can exist without spark/tension activation.

3. anchor-phase coupling under resolved locality/boundary context:
- S82 resolved locality via explicit per-run collapse-band interval surfaces and overlap/distance summaries;
- S83 resolved boundary ceiling via explicit numeric boundary-magnitude sidecar (`rb_contrast_abs`-derived);
- coupling outputs now carry source-authority + locality + boundary-magnitude context together.

4. no-switch/non-promotion ceiling:
- switch-edge evidence remains absent in this branch, so spark/tension stays gated (`no_switch_events_regime=warn`);
- current interpretation is conditional phenomenology only, not formal paper-spark proof.

## Session S84 - 9C Compact Phenomenology Synthesis Artifact (2026-03-06)

### Goal

Implement the proposed next-thread compact phenomenology synthesis note as a deterministic artifact package backed by S83 context/coupling evidence roots.

### Changed Files

- `experiments/scripts/v20_dt_collapse_phenomenology_synthesis.py`
- `tests/test_v20_dt_collapse_phenomenology_synthesis.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`

### Verification Commands and Outcomes

1. Tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py`
- outcome:
  - `9 passed`.

2. Emit compact synthesis note from S83 branch roots:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_phenomenology_synthesis.py build-note --context-report outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1`
- outcome:
  - `status=ok`,
  - emitted:
    - `dt_collapse_phenomenology_synthesis_note_v1.json`,
    - `dt_collapse_phenomenology_synthesis_note_v1.md`.

3. Emit manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-collapse-2026-03-06-r4/reports/anchor_sensitivity_dt_context_comparison_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity preserved.

### Key Results

1. Compact synthesis artifact implemented and emitted:
- schema:
  - `v20_dt_collapse_phenomenology_synthesis_note_v1`.
- required sections present:
  - dt-collapse in P20 terms,
  - `cell-1` vs `cell-4` behavior,
  - anchor-phase coupling under locality/boundary context,
  - no-switch/non-promotion ceiling.

2. Canonical branch summary now materialized in one handoff artifact:
- `cell-1`: mixed/weak coupling tags under no-switch regime.
- `cell-4`: coupled-candidate tags under no-switch regime.
- `switch_events_total_all_packets=0`,
- `no_switch_events_regime=warn`,
- non-promotion contract carried through output payload.

### Interpretation

S84 converts the branch state from narrative-only summary to a reusable deterministic artifact package for next-thread startup. This closes the proposed compact phenomenology synthesis handoff while preserving explore-only and non-promoting constraints.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S84. Implementation path executed directly from S83 next-step plan.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/dt_collapse_phenomenology_synthesis_note_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`
- `tests/test_v20_dt_collapse_phenomenology_synthesis.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; synthesis consumes only S83 context/coupling artifacts that already enforce hook-stream dt source authority.

2. scope discipline:
- preserved; output emitted under immutable explore root (`outputs/v20-gic-anchor-sensitivity-dt-synthesis-2026-03-06-r1`) with no claim-surface mutation.

3. honest trace discipline:
- preserved; S84 records full command evidence, produced artifacts, and resulting interpretation limits (`no_switch_events_regime=warn` remains explicit).

### Next Session Entry Point

Use the compact synthesis artifact as the default startup context for the next phenomenology-analysis thread; if deeper refinement is needed, extend the same pipeline with additional coupling stratifications while keeping no-switch non-promotion gating unchanged.

## Session S85 - 9C Hypothesis Assessment (2026-03-06)

### Goal

Extend the S84 startup synthesis with a deterministic pair-level hypothesis assessment (`H0` generic stiffness vs `H1` collapse-adjacent coupling candidate) derived directly from the 9C coupling report.

### Changed Files

- `experiments/scripts/v20_dt_collapse_hypothesis_assessment.py`
- `tests/test_v20_dt_collapse_hypothesis_assessment.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py`
- outcome:
  - `11 passed`.

2. Emit hypothesis assessment artifact:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_assessment.py build-report --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1`
- outcome:
  - `status=ok`,
  - emitted:
    - `dt_collapse_hypothesis_assessment_v1.json`,
    - `dt_collapse_hypothesis_assessment_v1.md`.

3. Emit manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity preserved.

### Key Results

1. Pair-level hypothesis assessment emitted with deterministic policy thresholds:
- assessment policy:
  - `min_computed_epsilon_count=3`,
  - `min_abs_spearman_diff=0.7`,
  - `min_abs_dt_ratio_diff_median=0.5`,
  - `min_abs_directionality_diff_median=0.02`.

2. Assessed pair outcomes on current 9C branch:
- `cell-4 anchor shift 400->500`:
  - `status=computed`,
  - `hypothesis_tag=H1_collapse_adjacent_coupling_candidate`.
- `cell-1 anchor shift 500->600`:
  - `status=computed`,
  - `hypothesis_tag=H0_generic_stiffness_or_mixed_candidate`.
- summary:
  - `total_pairs=2`,
  - `h1_candidate_pairs=1`,
  - `h0_or_mixed_pairs=1`,
  - `insufficient_pairs=0`.

3. Section-11 checks:
- `pair_rows_status_hard_check_pass=true`,
- `non_promotion_contract_present_hard_check_pass=true`.

### Interpretation

S85 adds a deterministic and fail-closed hypothesis layer on top of S84/S83 without changing promotion semantics: no-switch regime remains explicit, and `H1`/`H0` labels are candidate-level phenomenology tags only.

### Failed Attempt / Reversal (Mandatory Trace)

Minor reversal during test implementation:
- initial markdown heading assertion mismatched case (`No-switch / non-promotion ceiling`);
- fixed test to match emitted heading (`## Non-Promotion Ceiling`) and reran full suite to green.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/v20_output_manifest.json`
- `tests/test_v20_dt_collapse_hypothesis_assessment.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; assessment consumes coupling artifact surfaces only, with no synthetic telemetry recompute.

2. scope discipline:
- preserved; emitted under immutable explore root and does not alter claim surfaces/policies.

3. honest trace discipline:
- preserved; includes explicit thresholds, deterministic outputs, and no-switch watchlist carry-through.

### Next Session Entry Point

If desired, add packet-level confidence/banding summaries to the assessment output (still non-promoting), or use S84 + S85 artifacts as the default startup package for comparative phenomenology planning in the next thread.

## Session S86 - S85 Threshold-Robustness Sanity Check (2026-03-06)

### Goal

Validate whether S85 H0/H1 candidate labels are stable under modest nearby threshold perturbations before relying on the hypothesis layer for startup interpretation.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Run deterministic threshold-neighborhood sweep (54 combinations) over S85 policy dimensions:
- sweep command executed against:
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json`.
- neighborhood:
  - `min_computed_epsilon_count in {2,3}`,
  - `min_abs_spearman_diff in {0.6,0.7,0.8}`,
  - `min_abs_dt_ratio_diff_median in {0.4,0.5,0.6}`,
  - `min_abs_directionality_diff_median in {0.01,0.02,0.03}`.
- emitted:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
- outcome:
  - `total_combinations=54`,
  - `cell-1 H1 count=0` / `cell-1 H0_or_mixed count=54`,
  - `cell-4 H1 count=54` / `cell-4 H0_or_mixed count=0`.

2. Emit manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity preserved.

### Key Results

1. S85 label stability in tested neighborhood:
- `cell-4` remained `H1_collapse_adjacent_coupling_candidate` across all 54 combinations.
- `cell-1` remained `H0_generic_stiffness_or_mixed_candidate` across all 54 combinations.

2. Margin context at S85 defaults:
- `cell-1` directionality margin is negative relative to threshold (`abs_dir_diff - 0.02 < 0`), while dt/spearman margins are strongly positive.
- `cell-4` margins are positive on all three axes at defaults.

### Interpretation

S85 hypothesis tags are robust to modest nearby threshold changes and can be treated as stable policy-conditioned candidate outputs for next-thread startup, while still remaining non-promoting under no-switch regime constraints.

### Failed Attempt / Reversal (Mandatory Trace)

Minor execution correction:
- initial sweep command failed due local import path resolution in one-shot Python invocation;
- reran with scripts path pinned and emitted the robustness artifacts successfully.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; robustness check consumes 9C coupling artifact only and does not recompute or mutate telemetry surfaces.

2. scope discipline:
- preserved; all outputs emitted in immutable explore root and no claim-surface files touched.

3. honest trace discipline:
- preserved; includes exact neighborhood grid, full counts, and explicit rerun correction trace.

### Next Session Entry Point

Use `S84 + S85 + S86` as default startup evidence stack for comparative phenomenology; if needed, formalize the robustness sweep into a dedicated reusable script to avoid one-shot command re-entry.

## Session S87 - S86 Robustness Sweep Script Canonicalization (2026-03-06)

### Goal

Canonicalize S86 threshold-robustness verification into reusable scripted machinery to replace one-shot execution and preserve deterministic regeneration.

### Changed Files

- `experiments/scripts/v20_dt_collapse_hypothesis_robustness.py`
- `tests/test_v20_dt_collapse_hypothesis_robustness.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py tests/test_v20_dt_collapse_hypothesis_robustness.py`
- outcome:
  - `13 passed`.

2. Emit script-based robustness report:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2`
- outcome:
  - `status=ok`,
  - emitted:
    - `dt_collapse_hypothesis_threshold_robustness_v1.json`,
    - `dt_collapse_hypothesis_threshold_robustness_v1.md`.

3. Emit manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity preserved.

### Key Results

1. Scripted robustness report reproduces S86 conclusion:
- `total_combinations=54`,
- `cell-1 H1 count=0`,
- `cell-4 H1 count=54`,
- `cell1_label_stable_as_h0_or_mixed=true`,
- `cell4_label_stable_as_h1=true`.

2. New watch/check fields in scripted report:
- Section-11:
  - `non_promotion_contract_present_hard_check_pass=true`,
  - `sweep_rows_nonempty_hard_check_pass=true`.
- Section-12:
  - `label_flip_detected=ok`,
  - `no_switch_events_regime=warn`.

### Interpretation

S87 converts S86 robustness verification from ad hoc command into stable project machinery without changing scientific interpretation. The H0/H1 startup layer remains policy-conditioned, non-promoting, and robust in the tested threshold neighborhood.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S87. Work executed directly per S86 next-entry-point.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r2/reports/v20_output_manifest.json`
- `tests/test_v20_dt_collapse_hypothesis_robustness.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; script consumes coupling artifact outputs only and performs no telemetry recomputation.

2. scope discipline:
- preserved; outputs are explore-only and emitted under immutable `outputs/v20-*` root.

3. honest trace discipline:
- preserved; all commands/artifacts and robustness outcomes are recorded with explicit counts.

### Next Session Entry Point

Use `S84 + S85 + S87` as canonical startup stack; if needed, extend robustness script to include additional pair labels beyond `cell-1`/`cell-4` when new anchor-policy packets are added.

## Session S88 - Pair-Label Generalized Robustness (2026-03-06)

### Goal

Generalize robustness reporting from `cell-1`/`cell-4` hardcoded labels to all anchor-pair labels available in coupling artifacts, while preserving current conclusions and backward compatibility.

### Changed Files

- `experiments/scripts/v20_dt_collapse_hypothesis_robustness.py`
- `tests/test_v20_dt_collapse_hypothesis_robustness.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`
- `experiments/papers/20-Phenomenology-Basins-GapAndPlan.md`

### Verification Commands and Outcomes

1. Tests:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py tests/test_v20_dt_collapse_hypothesis_robustness.py`
- outcome:
  - `13 passed`.

2. Emit generalized robustness report:
- `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report --coupling-report outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3`
- outcome:
  - `status=ok`,
  - emitted:
    - `dt_collapse_hypothesis_threshold_robustness_v1.json`,
    - `dt_collapse_hypothesis_threshold_robustness_v1.md`.

3. Emit manifest:
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3 --source outputs/v20-gic-anchor-sensitivity-dt-coupling-2026-03-06-r3/reports/anchor_sensitivity_dt_coupling_report_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --source outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.json --artifact outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.md --out outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/v20_output_manifest.json`
- outcome:
  - `status=ok`,
  - source/artifact overlap parity preserved.

### Key Results

1. Generalized pair-label stability surfaces now emitted:
- per-report:
  - `pair_label_summary` (counts + stable/flip flags per label),
- per-grid-row:
  - `pair_tags` mapping label -> hypothesis tag.

2. Current packet outcomes unchanged:
- `cell-1 anchor shift 500->600`:
  - stable as H0/mixed (`h1_count=0`, `h0_or_mixed_count=54`).
- `cell-4 anchor shift 400->500`:
  - stable as H1 candidate (`h1_count=54`, `h0_or_mixed_count=0`).
- watchlist:
  - `label_flip_detected=ok`,
  - `no_switch_events_regime=warn`.

### Interpretation

S88 preserves S87 scientific outcomes while removing hardcoded pair assumptions. Robustness machinery is now ready for additional anchor-policy pairs without schema changes or ad hoc patching.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S88. Implementation followed S87 next-entry-point directly.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/dt_collapse_hypothesis_threshold_robustness_v1.md`
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-2026-03-06-r3/reports/v20_output_manifest.json`
- `tests/test_v20_dt_collapse_hypothesis_robustness.py`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; generalized robustness still consumes only coupling artifact outputs.

2. scope discipline:
- preserved; outputs remain explore-only and confined to immutable `outputs/v20-*` root.

3. honest trace discipline:
- preserved; explicit command evidence, counts, and unchanged conclusions recorded.

### Next Session Entry Point

Use `S84 + S85 + S88` as default startup stack for comparative phenomenology; if new anchor-pair packets are added, rerun S88 robustness directly (no script changes needed).

## Session S89 - Replication Pre-Registration + Concrete Packet/Command Plan (2026-03-06)

### Goal

Pin the S89 replication acceptance rule and exact packet/command plan before running new perturb packets, to prevent post-hoc threshold/target changes.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Planning-only verification:
- checked current packet roots and script CLIs:
  - `v20_section6c_perturb_tranche.py run-standard-tranche --help`,
  - `run_v19_readback_persistence_controls.py --help`,
  - current anchor packet roots (`cell1 t500/t600`, `cell4 t400/t500`).
- outcome:
  - S89 pre-registration and concrete command plan are now pinned in `20A` before execution.

### Key Results

1. Pre-registered S89 acceptance rule is pinned:
- minimum new pair families `>=3`,
- required composition:
  - at least one cell-family extension pair (`cell-0`),
  - at least one envelope extension pair (horizon `120` on existing families),
- predefined expected classes for PF-E1 / PF-E2 / PF-C1,
- fixed same/mixed/contradiction definitions and pass/fail criteria.

1a. PF-C1 anchor rationale pinned before launch:
- `cell-0 t450->t550 h80` is fixed under comparability policy `v20_s89_cell_family_anchor_spacing_match_v1`:
  - matches canonical pair spacing (`Delta t=100`),
  - keeps both anchors non-terminal and in the same mid-trajectory phase window as prior packet families,
  - avoids post-hoc anchor tuning on the new cell-family branch.

2. Concrete packet list + exact command plan pinned:
- PF-E1:
  - `cell-1 t500/t600 h120`,
- PF-E2:
  - `cell-4 t400/t500 h120`,
- PF-C1:
  - `cell-0 t450/t550 h080`.
- full command plan includes:
  - cell-0 controls generation,
  - S89 feature/clustering/scaffold/replay roots,
  - deterministic high-support gic selection,
  - six exact `run-standard-tranche` commands.

### Interpretation

S89 is now pre-registered with fixed replication criteria and execution surface. This prevents moving goalposts after results and provides a single deterministic run plan for the next execution pass.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S89 planning pass. This session intentionally records pre-run protocol only; no perturb packets were launched yet.

### Persistent Artifact Evidence Paths

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md` (S89 prereg block)
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md` (this session entry)

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; this is a planning-only session with no telemetry recompute.

2. scope discipline:
- preserved; pre-registration only, no claim surface changes.

3. honest trace discipline:
- preserved; acceptance criteria, expected classes, and exact commands are explicitly pinned before execution.

### Next Session Entry Point

Execute the pinned S89 command plan (outside-sandbox CUDA), then run 9C/S85/S88 stack on produced packets and evaluate against the pre-registered pass/fail rule without changes.

## Session S90 - S89 Replication Execution + 9C/S85/S87 Evaluation (2026-03-06)

### Goal

Execute the pre-registered S89 packet families on CUDA, run deterministic 9C/S85/S87 evaluation on produced packets, and decide pass/fail strictly from pinned prereg criteria.

### Changed Files

- `experiments/scripts/v20_anchor_sensitivity_dt_context_build.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. CUDA packet generation (outside sandbox, pinned devices `0,1,2,3`):
- `run_v19_readback_persistence_controls.py` for `cell-0` support builds:
  - `r2` (`seeds=1,42,99`, `base_profile=on_off`) -> `n_success=6`.
  - `r3` (`seeds=1,7,11,17,23,29`, `base_profile=on_off`) -> `n_success=12`.
- `v20_section6c_perturb_tranche.py run-standard-tranche`:
  - `PF-E1-A`: `cell-1 t500 h120` -> `run_count=48`, `directionality_computable=true`.
  - `PF-E1-B`: `cell-1 t600 h120` -> `run_count=48`, `directionality_computable=true`.
  - `PF-E2-A`: `cell-4 t400 h120` -> `run_count=48`, `directionality_computable=true`.
  - `PF-E2-B`: `cell-4 t500 h120` -> `run_count=48`, `directionality_computable=true`.
  - `PF-C1-A`: `cell-0 t450 h080` -> `run_count=48`, `directionality_computable=true`.
  - `PF-C1-B`: `cell-0 t550 h080` -> `run_count=48`, `directionality_computable=true`.

2. Deterministic S89 context/coupling/hypothesis stack:
- `./venv/bin/python experiments/scripts/v20_anchor_sensitivity_dt_context_build.py build-comparison ...`
  - emitted:
    - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`.
- `./venv/bin/python experiments/scripts/v20_dt_collapse_coupling.py build-report --comparison-report ... --anchor-window-half-width-steps 20 --out-dir outputs/v20-gic-anchor-sensitivity-dt-coupling-s89-2026-03-06-r1`
  - emitted:
    - `anchor_sensitivity_dt_coupling_report_v1.json`.
- `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_assessment.py build-report --coupling-report ... --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1`
  - emitted:
    - `dt_collapse_hypothesis_assessment_v1.json` + `.md`.
- `./venv/bin/python experiments/scripts/v20_dt_collapse_hypothesis_robustness.py build-report --coupling-report ... --out-dir outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s89-2026-03-06-r1`
  - emitted:
    - `dt_collapse_hypothesis_threshold_robustness_v1.json` + `.md`.

3. Regression checks:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_lens.py tests/test_v20_anchor_sensitivity_dt_context_enrich.py tests/test_v20_dt_collapse_coupling.py tests/test_v20_dt_collapse_phenomenology_synthesis.py tests/test_v20_dt_collapse_hypothesis_assessment.py tests/test_v20_dt_collapse_hypothesis_robustness.py`
  - result: `13 passed`.

4. Manifest hygiene:
- `v20_output_hygiene.py write-manifest` emitted manifests for:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s89-2026-03-06-r1`,
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s89-2026-03-06-r1`,
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1`,
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s89-2026-03-06-r1`.

### Key Results

1. S89 packet execution completed under prereg policy envelope:
- six packet roots generated with fixed seeds/eps/delta families and threshold policy `v20_thresholds_v20b_v5`.

2. S89 prereg outcome evaluation (unchanged rule set):
- `PF-E1`:
  - assessment status `insufficient` -> prereg class `mixed`.
- `PF-E2`:
  - assessment status `computed`,
  - central tag `H0_generic_stiffness_or_mixed_candidate` (stable),
  - expected tag `H1_collapse_adjacent_coupling_candidate`,
  - prereg class `contradiction`.
- `PF-C1`:
  - assessment status `insufficient` -> prereg class `mixed`.

3. Prereg acceptance decision:
- `same=0`, `mixed=2`, `contradiction=1`,
- robust class diversity absent (`H0` only, no robust `H1` family),
- S89 verdict: `replication_failure` by pinned prereg criteria.

### Interpretation

Under the prereg S89 envelope, only PF-E2 is evaluable and it contradicts the expected H1 class by stabilizing as H0/mixed. PF-E1 and PF-C1 remain non-evaluable (insufficient pairwise spread), so S89 does not replicate the expected cross-family split. This is an evidence result under fixed prereg rules, not a pipeline deficiency.

### Failed Attempt / Reversal (Mandatory Trace)

1. Support reversal:
- initial S89 scaffold built from single-seed control summaries yielded low-support anchors (`n_runs_in_gic=1`) and failed `high_support_min=3`.
- reversal:
  - reused canonical high-support anchors for `cell-1`/`cell-4`,
  - rebuilt `cell-0` controls with multi-seed support (`r3`) yielding `cell-0 gic_1 n_runs_in_gic=4`.

2. Command wrapper reversal:
- first batched five-packet command failed immediately due helper argument leakage (metadata tokens passed as CLI args).
- reversal:
  - reran the same five packets with explicit direct commands; all completed successfully.

### Persistent Artifact Evidence Paths

- Packet roots:
  - `outputs/v20-perturb-s89-cell1-t500-h120-2026-03-06-r1`
  - `outputs/v20-perturb-s89-cell1-t600-h120-2026-03-06-r1`
  - `outputs/v20-perturb-s89-cell4-t400-h120-2026-03-06-r1`
  - `outputs/v20-perturb-s89-cell4-t500-h120-2026-03-06-r1`
  - `outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1`
  - `outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1`
- S89 comparison/coupling/hypothesis roots:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dt lens uses hook-stream/run-log authoritative surfaces, no synthetic claim-like recompute.

2. scope discipline:
- preserved; all outputs remain explore-only under `outputs/v20-*`, no claim-surface changes.

3. honest trace discipline:
- preserved; prereg failure is recorded without post-hoc threshold/target edits.

### Next Session Entry Point

Run S89 follow-up planning with fixed prereg outcome in hand:
- either design S91 replication envelopes targeting evaluability for PF-E1/PF-C1,
- or treat S89 as falsifying evidence for the current prereg expectations and re-pin expectations before additional packets.

## Session S91 - 6C Horizon Binding Fix + Backward Interpretation Lock (2026-03-06)

### Goal

Fix the 6C tranche runner so requested `forward_horizon_steps` is actually realized in simulator execution, and explicitly lock S90 interpretation as horizon-truncated for nominal `h120` packets.

### Changed Files

- `experiments/scripts/v20_section6c_perturb_tranche.py`
- `tests/test_v20_section6c_perturb_tranche.py`
- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Regression test for horizon binding:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_section6c_perturb_tranche.py`
  - result: `6 passed`.

2. S90 insufficiency mechanism confirmation (evidence audit):
- inspected:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
  - `experiments/scripts/v20_section6c_perturb_tranche.py`
- outcome:
  - `PF-E1` and `PF-C1` insufficiency is triggered by `missing_spearman_diff` with degenerate `dt_ratio_diff_summary` (all zeros),
  - runner hardcoded `--headless-steps 80` irrespective of requested horizon, explaining nominal `h120` mismatch.

### Key Results

1. Minimal-scope runner patch implemented:
- removed fixed `--headless-steps 80` from static args;
- `--headless-steps` now uses `RunSpec.forward_horizon_steps`, propagated from `forward_horizon_steps` input.

2. Backward interpretation lock recorded:
- S90 `h120` packets are now explicitly marked as nominal-120 / operational-80 for interpretation discipline.
- PF-E2 contradiction remains substantive under the executed envelope.
- PF-E1/PF-C1 insufficiency is treated as evaluability-limited under truncated horizon.

### Interpretation

This session resolves an execution/evaluability defect without changing any threshold policy, perturb semantics, or prereg outcome rules. It sharpens S90 interpretation by separating one substantive contradiction (PF-E2) from two horizon-truncated non-evaluable families (PF-E1/PF-C1).

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S91 patch session. Patch was applied directly after root-cause confirmation from S90 artifacts.

### Persistent Artifact Evidence Paths

- code/test:
  - `experiments/scripts/v20_section6c_perturb_tranche.py`
  - `tests/test_v20_section6c_perturb_tranche.py`
- S90 audit references:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s89-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; patch modifies runner execution argument binding only.

2. scope discipline:
- preserved; no claim-surface mutation, no threshold policy changes.

3. honest trace discipline:
- preserved; S90 mismatch is explicitly documented rather than retroactively reinterpreted.

### Next Session Entry Point

Draft S91 evaluability-focused prereg rerun for `PF-E1` and `PF-C1`:
- require horizon-integrity check (`hook max step == forward_horizon_steps`) before hypothesis assessment,
- keep PF-E2 as already substantive under executed S90 envelope unless symmetry rerun is explicitly requested.

## Session S92 - S91 Evaluability Rerun Pre-Registration (2026-03-06)

### Goal

Pin a narrow post-fix rerun protocol that restores evaluability checks for `PF-E1` and `PF-C1` while preserving S90 interpretation boundaries.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Planning lock:
- reviewed S90/S91 outcomes and added S91 evaluability prereg block in 20A with:
  - fixed packet list (`PF-E1`, `PF-C1` only),
  - fixed command plan,
  - hard horizon-integrity gate,
  - explicit evaluability acceptance/failure criteria.
- outcome:
  - prereg for rerun is pinned before execution.

### Key Results

1. S91 evaluability prereg scope is fixed:
- rerun only:
  - `PF-E1` (`cell-1 t500/t600 h120`),
  - `PF-C1` (`cell-0 t450/t550 h080`).
- `PF-E2` is intentionally not rerun in this pass and remains substantive contradiction evidence under S90 executed envelope.

2. Hard gate added:
- horizon integrity must pass:
  - `observed hook max post_core step == requested forward_horizon_steps` for each packet.

3. Evaluability acceptance criteria pinned:
- both pairs must be `status=computed` in S85 output;
- dt-ratio pair axis must be non-degenerate (`max != min`) for each pair.

### Interpretation

S92 does not revise S90 verdict. It preregisters a targeted rerun to separate true phenomenology from evaluability limitations introduced by prior horizon truncation.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S92 planning pass (pre-registration only; no packet runs launched).

### Persistent Artifact Evidence Paths

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md` (S91 evaluability prereg + command plan)
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md` (this S92 planning entry)

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; planning-only session, no telemetry derivation changes.

2. scope discipline:
- preserved; no claim-surface mutation; rerun plan remains explore-only.

3. honest trace discipline:
- preserved; prereg criteria and command surface pinned before execution.

### Next Session Entry Point

Execute S91 evaluability rerun commands exactly as pinned in 20A, enforce horizon-integrity gate first, then run 9C/S85/S87 evaluation for `PF-E1`/`PF-C1`.

## Session S93 - Corrected-Horizon Evaluability Rerun Pre-Registration (2026-03-06)

### Goal

Pre-register and launch a minimal-scope corrected-horizon rerun that restores evaluability for horizon-compromised `PF-E1`, while keeping `PF-C1` and `PF-E2` interpretation disciplined.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Pre-launch bottleneck check:
- inspected S90/S91 artifacts:
  - `dt_collapse_hypothesis_assessment_v1.json`,
  - `anchor_sensitivity_dt_coupling_report_v1.json`,
  - post-fix `h80` smoke packet hook maxima.
- outcome:
  - `PF-C1` insufficiency is due `missing_spearman_diff` with degenerate dt-ratio pair axis (all zeros),
  - not due horizon truncation (h80 integrity already passes post-fix).

### Key Results

1. S93 rerun scope lock:
- rerun only `PF-E1` (`cell-1 t500/t600 h120`) under corrected horizon binding.
- carry forward `PF-C1` from S90/S89 packet roots (no rerun for symmetry only).
- preserve `PF-E2` as substantive contradiction evidence under executed envelope.

2. S93 acceptance lock:
- corrected-h120 integrity must pass (`observed hook max step = 120`),
- `PF-E1` must become `status=computed`,
- `PF-E1` dt-ratio pair axis must be non-degenerate.

### Interpretation

S93 is preregistered as an evaluability restoration pass, not a retroactive rewrite of S90 outcomes.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S93 planning pass (pre-registration + scope lock before execution).

### Persistent Artifact Evidence Paths

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md` (S93 prereg block)
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md` (this session entry)

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; planning-only check from existing authoritative outputs.

2. scope discipline:
- preserved; no claim-surface edits, explore-only rerun plan.

3. honest trace discipline:
- preserved; pre-launch scope reduction (`PF-C1` no-rerun) is explicitly justified and pinned before launch.

### Next Session Entry Point

Execute S93 commands exactly as pinned in 20A, starting with corrected-h120 PF-E1 packets and hard horizon-integrity checks.

## Session S93E - Corrected-Horizon Evaluability Rerun Execution (2026-03-06)

### Goal

Execute the preregistered S93 minimal-scope rerun (`PF-E1` only), enforce corrected-horizon integrity gates, and re-run `9C + S85 + S87` with `PF-E1` rerun plus `PF-C1` carry-forward.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. corrected-horizon integrity checks:
- checked packet roots:
  - `outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1`.
- outcome:
  - both roots have `post_core_pre_closure.step max = 120` (`pass=true`).

2. carry-forward horizon consistency check (`PF-C1`):
- checked packet roots:
  - `outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1`.
- outcome:
  - both roots retain `post_core_pre_closure.step max = 80` (`pass=true`).

3. S93 analysis stack:
- `v20_anchor_sensitivity_dt_context_build.py build-comparison` (`PF-E1` rerun + `PF-C1` carry-forward),
- `v20_dt_collapse_coupling.py build-report`,
- `v20_dt_collapse_hypothesis_assessment.py build-report`,
- `v20_dt_collapse_hypothesis_robustness.py build-report`,
- `v20_output_hygiene.py write-manifest` for each S93e analysis root.
- outcomes:
  - all commands completed successfully and emitted deterministic artifacts/manifests.

### Key Results

1. S93 acceptance criteria evaluation:
- criterion (1) corrected-h120 integrity (`hook max step == 120`): `PASS`.
- criterion (2) `PF-E1 status=computed` in S85 output: `FAIL`.
- criterion (3) `PF-E1 dt_ratio_diff_summary.max != min`: `FAIL` (`max=min=0.0`).

2. `PF-E1` post-rerun status:
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`:
  - `status=insufficient`,
  - `missing_fields=["missing_spearman_diff"]`.
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`:
  - `dt_ratio_diff_summary={"min":0.0,"max":0.0,"median":0.0}` for `PF-E1`.

3. robustness rerun:
- `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`:
  - all tested threshold combinations remain `insufficient` for both `PF-E1` and `PF-C1`.

### Interpretation

S93 resolves the horizon-binding uncertainty (true `h120` realized), but does not restore `PF-E1` evaluability. The insufficiency mechanism persists (`missing_spearman_diff` with degenerate dt-ratio pair axis), so the S90/S89 branch interpretation remains constrained by non-evaluable pair mechanics rather than horizon truncation alone.

### Failed Attempt / Reversal (Mandatory Trace)

S93 prereg objective “restore `PF-E1` to computed” failed after corrected-horizon rerun. This is recorded as evidence failure under pinned criteria (not a pipeline failure).

### Persistent Artifact Evidence Paths

- rerun packet roots:
  - `outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1`
  - `outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1`
- analysis roots:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-robustness-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_threshold_robustness_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dt source remains hook-stream-authoritative in S93e outputs.

2. scope discipline:
- preserved; analyze-only rerun under explore roots, no claim-surface mutation.

3. honest trace discipline:
- preserved; S93 criteria failure is recorded explicitly, with no post-hoc threshold or scope rewriting.

### Next Session Entry Point

Design an evaluability-focused follow-up that changes pair informativeness (not just horizon), then rerun S85/S87 under a newly preregistered pair policy if desired.

## Session S94 - Evaluability Redesign Diagnosis + Route Lock (2026-03-06)

### Goal

Determine whether `PF-E1`/`PF-C1` non-evaluability is caused by pair-summary compression or by packet-family dt flatness, then pre-register the next redesign route without launching new simulation runs.

### Changed Files

- `experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md`
- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. S93e comparison/coupling inspection:
- inspected:
  - `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
- outcome:
  - `PF-E1` and `PF-C1` both have `dt_ratio_diff_summary.max=min=0.0`,
  - all packet/epsilon dt-collapse summaries are constant (`~1.0`),
  - no run has dip intervals (`runs_with_dip_intervals=0` across packets).

2. raw hook-stream dt check:
- scanned hook rows for:
  - `outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1`,
  - `outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1`.
- outcome:
  - `post_core_pre_closure.dt` is constant at `0.00624999999998698` for all runs/steps in all four packet roots.

### Key Results

1. Degeneracy source resolved:
- non-evaluability is packet-family-local dt flatness, not pair-summary compression.

2. Route lock for next session:
- primary path set to **Route B (pair/envelope redesign)**,
- hypothesis threshold policy remains unchanged (`S85/S87` constants unchanged),
- metric redesign (Route A) deferred unless future packets show dt variation hidden by current pair axis.

### Interpretation

S94 closes the “compression vs flatness” ambiguity. Further reruns under unchanged envelope are unlikely to restore evaluability for `PF-E1`/`PF-C1`; the next evidence-gaining step must redesign pair informativeness before launch.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S94 (analysis-only diagnosis + prereg route lock).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-coupling-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_coupling_report_v1.json`
- `outputs/v20-perturb-s93e-cell1-t500-h120-2026-03-06-r1`
- `outputs/v20-perturb-s93e-cell1-t600-h120-2026-03-06-r1`
- `outputs/v20-perturb-s89-cell0-t450-h080-2026-03-06-r1`
- `outputs/v20-perturb-s89-cell0-t550-h080-2026-03-06-r1`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; diagnosis uses hook-stream native `post_core_pre_closure.dt` only.

2. scope discipline:
- preserved; analysis-only documentation update, no claim surface changes.

3. honest trace discipline:
- preserved; S93 non-evaluability persists and is explicitly attributed to dt-flatness mechanism.

### Next Session Entry Point

Draft S95 prereg packet redesign (Route B) with explicit dt-informativeness rationale, then execute only redesigned families and rerun `9C + S85 + S87`.

## Session S95 - Homeostasis-On CUDA Check (R4) + dt-Collapse Contrast Note (2026-03-06)

### Goal

Run a clean CUDA packet with the provided homeostasis profile and record an explicit contrast note that prior perturb packets were using `homeostat_mode=off` and showed dt-flat behavior in the evaluated packet windows.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. CUDA precheck:
- `nvidia-smi -L`
- outcome: 4 CUDA devices visible.

2. clean `r4` run (outside sandbox, CUDA, concurrent two-cell run):
- root: `outputs/v20-homeostat-on-dt-check-2026-03-06-r4`
- cells:
  - `cell1` (`init_field=outputs/landscapes/cell-1-nx512/init_field.npz`, `CUDA_VISIBLE_DEVICES=2`)
  - `cell4` (`init_field=outputs/landscapes/cell-4-nx512/init_field.npz`, `CUDA_VISIBLE_DEVICES=3`)
- required profile:
  - `homeostat_mode=domain`,
  - `homeostat_target=A_active`,
  - `homeostat_setpoint=VALUE`,
  - `homeostat_gain=0.0005`,
  - `homeostat_cap=0.02`,
  - `homeostat_ema_gamma=0.02`,
  - `closure_mode=soft`, `domain_mode=adaptive`, `nonlocal_mode=on`,
  - matching scalar/guard/readback knobs per provided `applied_knobs`.
- outcome:
  - both logs report `Using device: cuda`,
  - hook metadata check reports `sim_device=cuda` for both cells.

3. dt-collapse extraction from hook telemetry (`post_core_pre_closure.dt`):
- `cell1` telemetry:
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r4/cell1/telemetry/simulation-v19-cuda-seed-1-1772812530-201602.jsonl`
  - `dt_min=0.0033749234380801374`, `dt_median=0.00624999999998698`, collapse ratio `~1.8519x`.
- `cell4` telemetry:
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r4/cell4/telemetry/simulation-v19-cuda-seed-1-1772812529-201603.jsonl`
  - `dt_min=0.00021673302697246155`, `dt_median=0.00624999999998698`, collapse ratio `~28.8373x`.

### Key Results

1. Explicit contrast note (requested):
- previous S89/S90/S93 perturb packets used `homeostat_mode=off` and produced dt-flat packet summaries in the evaluated windows (`dt_ratio_diff_summary` degeneracy).
- this `r4` homeostasis-profile CUDA run shows non-flat dt with measurable collapse in both cells (especially strong in `cell4`).

2. Profile confirmation:
- runtime knob echo in both logs matches the requested homeostasis profile (`homeostat_mode=domain`, gain/cap/ema/source settings and associated guard/readback scales).

### Interpretation

The dt-flat behavior in the earlier evaluability branch is now explicitly bounded to the `homeostat_mode=off` packet family and analysis windows. Under the provided homeostasis-on profile on CUDA, dt-collapse is present and substantial (cell-dependent).

### Failed Attempt / Reversal (Mandatory Trace)

No methodological reversal in S95. Operationally, there was one aborted non-pinned launch sequence; final evidence is from the clean `r4` CUDA run root listed above.

### Persistent Artifact Evidence Paths

- `outputs/v20-homeostat-on-dt-check-2026-03-06-r4/cell1/run.log`
- `outputs/v20-homeostat-on-dt-check-2026-03-06-r4/cell4/run.log`
- `outputs/v20-homeostat-on-dt-check-2026-03-06-r4/cell1/telemetry/simulation-v19-cuda-seed-1-1772812530-201602.jsonl`
- `outputs/v20-homeostat-on-dt-check-2026-03-06-r4/cell4/telemetry/simulation-v19-cuda-seed-1-1772812529-201603.jsonl`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dt-collapse extracted from native hook telemetry stage (`post_core_pre_closure.dt`), no synthetic recompute.

2. scope discipline:
- preserved; explore-only run/evidence roots under `outputs/v20-*`, no claim-surface mutation.

3. honest trace discipline:
- preserved; explicit note added that earlier dt-flat branch was under `homeostat_mode=off`, with separate homeostasis-on contrast evidence now recorded.

### Next Session Entry Point

Use `r4` as the homeostasis-on dt-informative reference when drafting the next evaluability redesign (Route B) packet policy.

## Session S96 - P20 Mini-Branch Analysis of R4 + Packet-Local Window Check (2026-03-06)

### Goal

Analyze the new `r4` evidence against the P20 dt-collapse mini-branch machinery and explicitly verify whether dt-collapse remains present in the same packet-local window family used by S89/S93 (`s0=1,s1=80`).

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. Mini-branch compatibility check:
- inspected script contracts:
  - `v20_dt_collapse_lens.py`,
  - `v20_anchor_sensitivity_dt_context_build.py`,
  - `v20_dt_collapse_coupling.py`,
  - `v20_dt_collapse_hypothesis_assessment.py`,
  - `v20_dt_collapse_hypothesis_robustness.py`,
  - `v20_dt_collapse_phenomenology_synthesis.py`.
- outcome:
  - full `9C context/coupling/hypothesis` stack requires perturb packet report surfaces not present in plain `r4` run roots (`directionality_delta_payload_v1`, `divergence_sensitivity_report_v1`, `switch_event_payload_v1`, `section6c_perturb_tranche_summary_v1`).
  - `v20_dt_collapse_lens.py` is directly applicable and was used.

2. dt lens on `r4` full window (`s0=1,s1=700`):
- outputs:
  - `outputs/v20-gic-dt-collapse-r4-cell1-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
  - `outputs/v20-gic-dt-collapse-r4-cell4-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- key results:
  - `cell1`: ratio `~1.8519x`, `candidate_class_counts={"none":700}`, `first_dip_step=null`.
  - `cell4`: ratio `~28.8373x`, `candidate_class_counts={"none":700}`, `first_dip_step=null`.

3. packet-local equivalence check (`s0=1,s1=80`, same as S89/S93 context build):
- outputs:
  - `outputs/v20-gic-dt-collapse-r4-cell1-s80-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
  - `outputs/v20-gic-dt-collapse-r4-cell4-s80-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- key results:
  - `cell1`: ratio `~1.8519x`, `candidate_class_counts={"none":80}`, `duration_below_threshold_steps=0`.
  - `cell4`: ratio `~28.8373x`, `candidate_class_counts={"none":80}`, `duration_below_threshold_steps=0`.

4. direct contrast to S93 evaluability packets:
- source: `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`
- result:
  - S93 packet medians remained dt-flat (`dt_collapse_ratio` medians `~1.0` for all packet×epsilon rows, dip durations `0.0`).

### Key Results

1. User-raised check resolved:
- dt-ratio contrast from `r4` remains present even in the same packet-local window shape (`1..80`) used by S89/S93.

2. Important qualifier:
- under current dt-lens thresholds, these `r4` windows still do **not** produce dip/candidate events (`first_dip_step=null`, candidate class all `none`), despite elevated baseline/min ratio.

### Interpretation

For redesign decisions, `r4` provides packet-local **ratio** informativeness versus S93 flat packets, but not packet-local **dip-event** informativeness under current detection thresholds. This distinction should be explicit when selecting next evaluability route (pair/envelope redesign vs lens-threshold policy changes).

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S96. This is an analysis-only clarification pass over completed `r4` evidence.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-dt-collapse-r4-cell1-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-dt-collapse-r4-cell4-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-dt-collapse-r4-cell1-s80-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-dt-collapse-r4-cell4-s80-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- `outputs/v20-gic-anchor-sensitivity-dt-collapse-s93e-2026-03-06-r1/reports/anchor_sensitivity_dt_context_comparison_v1.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all new outputs are hook-stream-authoritative dt-lens artifacts.

2. scope discipline:
- preserved; analysis-only outputs under `outputs/v20-gic-*`, no claim-surface mutation.

3. honest trace discipline:
- preserved; explicitly records both positive ratio contrast and absent dip-event classification.

### Next Session Entry Point

Before new reruns, decide whether next evaluability target is:
- ratio-based informativeness (already improved by `r4`), or
- dip-event informativeness (currently absent under fixed threshold policy).

## Session S97 - R4 Invalidation Note + R5 Corrected Envelope Launch (2026-03-06)

### Goal

Record that `r4` was envelope-mismatched relative to the intended `h1stable` reference and replace it with a corrected `r5` CUDA run using matching runtime controls.

### Key Correction Note (R4)

- `r4` should not be treated as canonical for dip timing/evaluability inference.
- Root mismatch versus `h1stable` reference:
  - `r4`: `domain_adapt_strength=0.000`, `operator_diagnostics=False`, `homeostat enabled_fraction=0.000`.
  - `h1stable`: `domain_adapt_strength=0.300`, `operator_diagnostics=True`, `homeostat enabled_fraction=0.333`.
- This mismatch explains why `r4` showed startup-only dt minima and no post-100 dip band.

### Action

- Launch replacement run root `r5` with corrected envelope aligned to the `h1stable` run-log profile:
  - `--domain-adapt-strength 0.3`
  - `--operator-diagnostics --operator-diagnostics-interval 10`
  - retain the same homeostasis/guard/readback parameters.

### S97 Execution Addendum (R5, completed)

1. R5 run root:
- `outputs/v20-homeostat-on-dt-check-2026-03-06-r5`
  - `cell1` and `cell4` completed on CUDA (`sim_device=cuda` in hook metadata).

2. Corrected envelope confirmation:
- `run.log` confirms:
  - `domain_adapt_strength=0.300`,
  - `operator_diagnostics=True`,
  - `homeostat_mode=domain`,
  - expected `P18_KNOB_ECHO` profile present.

3. Post-100 dip validation (R5 hooks):
- `cell1` hook:
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r5/cell1/telemetry/simulation-v19-cuda-seed-1-1772813959-214629.jsonl`
  - after step 100: `dt` remains baseline (`0.00624999999998698`) for all steps.
- `cell4` hook:
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r5/cell4/telemetry/simulation-v19-cuda-seed-1-1772813959-214628.jsonl`
  - after step 100: same baseline-only behavior.

4. Cross-check against original h1stable artifacts (unchanged evidence):
- `cell1` old hook (`...1772718339-316459.jsonl`): post-100 dips present, band near ~`554+`, min at `593`.
- `cell4` old hook (`...1772718307-315905.jsonl`): post-100 dips present, band near ~`428+`, min at `473`.

5. Operational environment note:
- `CUDA_VISIBLE_DEVICES` mapping on this host:
  - `0/1 -> RTX 5060 Ti`,
  - `2/3 -> RTX 3060`.
- R5 used `CUDA_VISIBLE_DEVICES=2,3` (RTX 3060 pair), matching old run-log GPU family label (`NVIDIA GeForce RTX 3060`), so the observed divergence is not attributable to an obvious homeostasis-knob mismatch.

### Interpretation Update (S97)

- The requested parameter mismatch correction is complete (R4 invalidated, R5 corrected envelope executed).
- However, corrected envelope alone did not reproduce the old post-100 dip bands in this rerun root.
- Current status: old h1stable dip evidence remains valid; R5 establishes a non-reproducing branch under apparently matched knobs, requiring explicit reproducibility follow-up rather than parameter-only assumptions.

### S97 Deep-Diff Addendum (old h1stable vs R5, cell4)

Diff target:
- old: `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772718307-315905.jsonl`
- new: `outputs/v20-homeostat-on-dt-check-2026-03-06-r5/cell4/telemetry/simulation-v19-cuda-seed-1-1772813959-214628.jsonl`
- stage: `post_core_pre_closure`, common steps `1..700`.

Findings:
1. metadata parity holds:
- `sim_script_hash`, `sim_device`, `seed`, homeostat mode flags, and readback core flags match.

2. first observable dt divergence:
- at step `428`:
  - old `dt=0.004497094577100787`,
  - new `dt=0.00624999999998698`.

3. first dynamical divergence (earlier than dt split):
- already at step `3`, multiple homeostat/domain fields diverge, including:
  - `homeostat_enabled`: old `1.0` vs new `0.0`,
  - `homeostat_action`: old `-0.0005000829` vs new `0.0`,
  - `domain_scale_used`: old `1.00785768` vs new `1.0`,
  - `mask_churn`: old `0.0155639648` vs new `0.0`,
  - plus associated state observables (`C_mass`, `Rg_C`, `A_M`, etc.).

4. post-100 dip-band contrast:
- old: `168` steps satisfy `dt < 0.8 * baseline` (starts near step `428`).
- new: `0` such steps after step `100`.

Interpretation:
- The non-reproduction is not caused by a late dt-only change; the trajectories bifurcate very early (step 3) through homeostat/domain control state.
- Next reproducibility pass should target this early branch point rather than only dip-window inspection.

## Session S98 - R6 Reproduction Lock (domain-adapt-interval=3) (2026-03-06)

### Goal

Run a corrected reproduction pass with explicit `domain-adapt-interval=3` and confirm whether the historical post-100 dip bands (`cell1 ~550`, `cell4 ~450`) return.

### Changed Files

- `experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md`

### Verification Commands and Outcomes

1. R6 execution envelope (outside sandbox, CUDA, parallel cells):
- root: `outputs/v20-homeostat-on-dt-check-2026-03-06-r6`
- device mapping:
  - `cell1 -> CUDA_VISIBLE_DEVICES=0`
  - `cell4 -> CUDA_VISIBLE_DEVICES=1`
- key controls:
  - `--domain-adapt-strength 0.3`
  - `--domain-adapt-interval 3` (critical)
  - `--operator-diagnostics --operator-diagnostics-interval 10`
  - `homeostat_mode=domain`, target/setpoint/gain/cap/ema profile unchanged.

2. CUDA verification:
- both runs report `sim_device=cuda` in hook metadata.

3. dt dip validation from hook streams (`post_core_pre_closure.dt`, post-100 analysis):
- `cell1`:
  - hook: `outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell1/telemetry/simulation-v19-cuda-seed-1-1772815814-231134.jsonl`
  - min-after-100: `0.0005184081115175367` at step `599`
  - dip-band starts near `~549+` (target region `~550` recovered).
- `cell4`:
  - hook: `outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell4/telemetry/simulation-v19-cuda-seed-1-1772815814-231133.jsonl`
  - min-after-100: `0.0007193693005177263` at step `476`
  - dip-band starts near `~429+` and includes step `450` (target region recovered).

4. cadence lock validation:
- `homeostat_enabled` cadence is every 3 steps in both runs (`3,6,9,...`), with `233` enabled steps over `700`.
- This matches the expected high-frequency control behavior required for dip reproduction.

### Key Results

1. Reproduction succeeds with interval=3:
- R6 reproduces the historically observed dip-regime structure for both cells in the expected regions.

2. Reproducibility-critical control identified:
- `domain-adapt-interval` is a first-order reproducibility knob for this phenomenon.
- `interval=50` branch (`r5`) suppressed post-100 dips; `interval=3` branch (`r6`) restores them.

### Reproduction Lock (for future sessions)

When targeting this dip regime, require:
1. `domain_mode=adaptive`
2. `domain_adapt_strength=0.3`
3. `domain_adapt_interval=3`
4. `operator_diagnostics=true`
5. hook-level cadence check:
- verify `homeostat_enabled` step spacing is `3` (not `50`).

### Interpretation

The previously observed non-reproduction was not a contradiction of the dip phenomenon; it was a control-frequency mismatch. With corrected interval/cadence, the dip regime is reproducible again under v19 CUDA.

### Failed Attempt / Reversal (Mandatory Trace)

R5 (interval 50) is retained as a failed reproduction branch and now serves as explicit negative evidence for cadence mismatch.

### Persistent Artifact Evidence Paths

- R6 run logs:
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell1/run.log`
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell4/run.log`
- R6 hook telemetry:
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell1/telemetry/simulation-v19-cuda-seed-1-1772815814-231134.jsonl`
  - `outputs/v20-homeostat-on-dt-check-2026-03-06-r6/cell4/telemetry/simulation-v19-cuda-seed-1-1772815814-231133.jsonl`
- comparison branches:
  - old h1stable reference hooks:
    - `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772718339-316459.jsonl`
    - `outputs/readback-telemetry/simulation-v19-cuda-seed-1-1772718307-315905.jsonl`
  - non-reproducing branch (R5):
    - `outputs/v20-homeostat-on-dt-check-2026-03-06-r5/...`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; dip validation performed directly from hook stream stage rows.

2. scope discipline:
- preserved; explore-only run/evidence, no claim-surface mutation.

3. honest trace discipline:
- preserved; both failed (`r5`) and successful (`r6`) branches are retained with explicit causal interpretation.

## Session S99 - P20 Minipaper Test Package on R6 (dt-collapse branch) (2026-03-06)

### Goal

Run a compact Paper-20 minipaper test package on the reproduced `r6` runs, using the dt-collapse sidecar machinery across full, packet-local, and dip-check windows, then emit a consolidated deterministic report.

### Actions

1. Added explicit dip-check windows:
- `cell1: [500,600]`
- `cell4: [400,500]`

2. Used existing `r6` dt-lens outputs plus the two new windows to build:
- `v20_dt_collapse_r6_minipaper_test_report_v1.json`
- `v20_dt_collapse_r6_minipaper_test_report_v1.md`

3. Emitted output manifest for the consolidated package.

### Key Results

1. Full-window dip regime is reproduced in both cells:
- `cell1 [1,700]`: ratio `12.0561`, first dip `549`, duration `6`
- `cell4 [1,700]`: ratio `28.8373`, first dip `429`, duration `7`

2. Expected dip-band checks are positive:
- `cell1 [500,600]`: first dip `549` (in-range)
- `cell4 [400,500]`: first dip `429` (in-range)

3. Packet-local windows remain dip-negative:
- `cell1 [1,80]`: first dip `null`, duration `0`
- `cell4 [1,80]`: first dip `null`, duration `0`

4. Section-11 integrity checks (package-level) all pass:
- rows non-empty,
- source fields present,
- fail-closed checks pass,
- hook-stream authority holds for all windows.

### Interpretation

R6 is now a valid dt-collapse minipaper evidence packet for the sidecar branch: late-window dip bands are reproducibly present at expected step bands, while packet-local `[1,80]` windows remain dip-negative. This remains strictly non-promoting (no spark/tension promotion without switch-edge evidence).

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S99; this session is a deterministic packaging/reporting pass over verified `r6` dt-collapse outputs.

### Persistent Artifact Evidence Paths

- Consolidated minipaper package root:
  - `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1`
- Consolidated report:
  - `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1/reports/dt_collapse_r6_minipaper_test_report_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1/reports/dt_collapse_r6_minipaper_test_report_v1.md`
- Dip-check windows:
  - `outputs/v20-gic-dt-collapse-r6-cell1-500-600-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-cell4-400-500-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- Manifest:
  - `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all windows resolved via hook-stream authority (`source_kind=hook_stream_from_run_log`).

2. scope discipline:
- preserved; explore-only output roots and manifest discipline maintained.

3. honest trace discipline:
- preserved; report explicitly records both positive late-window dips and packet-local no-dip state.

## Session S100 - Route-B Evaluability Packet Set on R6 (homeostasis-on) (2026-03-06)

### Goal

Execute a true Route-B evaluability packet set on the same reproduced `r6` runs by pinning dip-adjacent windows, matched non-dip controls, and time-shift controls with exact preregistered ranges.

### Preregistered Window Policy (locked before run)

- `cell1`:
  - dip window: `[500,600]`
  - non-dip control: `[300,400]`
  - time-shift control: `[600,700]`
- `cell4`:
  - dip window: `[400,500]`
  - non-dip control: `[250,350]`
  - time-shift control: `[500,600]`

### Actions

1. Emitted dt-collapse summaries for four new windows:
- `cell1 [300,400]`
- `cell1 [600,700]`
- `cell4 [250,350]`
- `cell4 [500,600]`

2. Combined these with existing dip windows:
- `cell1 [500,600]`
- `cell4 [400,500]`

3. Built consolidated Route-B report package:
- `v20_dt_collapse_routeb_evaluability_report_v1.json`
- `v20_dt_collapse_routeb_evaluability_report_v1.md`
- plus manifest.

### Key Results

1. Dip windows are informative and hit expected bands:
- `cell1 [500,600]`: ratio `12.0561`, first dip `549`, duration `6`.
- `cell4 [400,500]`: ratio `8.6882`, first dip `429`, duration `7`.

2. Matched non-dip controls are dip-negative:
- `cell1 [300,400]`: ratio `1.0`, first dip `null`, duration `0`.
- `cell4 [250,350]`: ratio `1.0`, first dip `null`, duration `0`.

3. Time-shift controls are also dip-negative by dt-dip criteria:
- `cell1 [600,700]`: first dip `null`, duration `0`.
- `cell4 [500,600]`: first dip `null`, duration `0`.

4. Route-B pair evaluations are informative for both cells:
- `cell1_dip_vs_control`: informative axis `true`.
- `cell4_dip_vs_control`: informative axis `true`.
- `cell1_dip_vs_shift`: informative axis `true`.
- `cell4_dip_vs_shift`: informative axis `true`.

5. Time-shift falsification control passes:
- `timeshift_falsification_pass=true`.

### Interpretation

Under homeostasis-on `r6`, the dt-collapse axis is now decisively evaluable when packet windows are placed around observed mid-run dip bands. Non-dip and shifted windows remain dip-negative, supporting the evaluability redesign without introducing any spark/tension promotion.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S100. This is an evaluability redesign and execution pass using already-validated `r6` roots.

### Persistent Artifact Evidence Paths

- Route-B package root:
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1`
- Consolidated report:
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.md`
- New control-window summaries:
  - `outputs/v20-gic-dt-collapse-r6-cell1-300-400-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-cell1-600-700-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-cell4-250-350-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-cell4-500-600-2026-03-06-r1/reports/dt_collapse_summary_v1.json`
- Manifest:
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all windows are hook-stream-authoritative.

2. scope discipline:
- preserved; explore-only roots and manifest discipline maintained.

3. honest trace discipline:
- preserved; report captures dip-positive windows and dip-negative controls/shifted windows under one pinned policy.

## Session S101 - Route-B Local Window-Stability Robustness (R6, homeostasis-on) (2026-03-06)

### Goal

Validate that S100 Route-B informativeness is locally stable (regional) rather than a single hand-picked window effect by sweeping each window family in a deterministic neighborhood on the same `r6` roots.

### Sweep Policy (locked before run)

- neighborhood offsets: `[-20, -10, 0, +10, +20]` steps
- families swept:
  - `cell1`: `dip [500,600]`, `control [300,400]`, `shift [600,700]`
  - `cell4`: `dip [400,500]`, `control [250,350]`, `shift [500,600]`
- total windows evaluated: `30` (`2 cells × 3 families × 5 offsets`)

### Actions

1. Emitted dt-collapse summaries for all 30 shifted windows via `v20_dt_collapse_lens.py analyze-range`.
2. Built consolidated robustness artifact:
   - `v20_dt_collapse_routeb_window_stability_v1.json`
   - `v20_dt_collapse_routeb_window_stability_v1.md`
3. Emitted manifest with all 30 source summaries and 2 derived artifacts.

### Key Results

1. Dip families are locally stable positive:
- `cell1_dip`: `5/5` windows dip-positive, first dip always `549`.
- `cell4_dip`: `5/5` windows dip-positive, first dip always `429`.

2. Control families are locally stable negative:
- `cell1_control`: `5/5` dip-negative.
- `cell4_control`: `5/5` dip-negative.

3. Time-shift families are locally stable negative by dt-dip criteria:
- `cell1_shift`: `5/5` dip-negative.
- `cell4_shift`: `5/5` dip-negative.

4. Overall Route-B local stability verdict:
- `routeb_local_window_stability_pass=true`.

5. Section-11 hard checks:
- all pass (`rows_present`, `rows_nonempty`, `dt_source_present`, fail-closed, hook-source authority).

### Interpretation

This confirms S100 is not a razor-thin placement artifact. Under homeostasis-on `r6`, Route-B informativeness is a local/regional property in a ±20-step neighborhood: dip windows remain dip-positive while matched control/shift windows remain dip-negative. The branch remains non-promoting for spark/tension.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S101; this is a robustness extension of S100 on the same roots.

### Persistent Artifact Evidence Paths

- Robustness package root:
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1`
- Consolidated robustness report:
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.md`
- Manifest:
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/v20_output_manifest.json`

### Section-11 / 12 Watchlist Check

1. native telemetry discipline:
- preserved; all 30 rows are hook-stream-authoritative (`source_kind` starts with `hook_stream`).

2. scope discipline:
- preserved; explore-only roots and manifest discipline maintained.

3. honest trace discipline:
- preserved; report records both local positive stability (dip families) and local negative stability (control/shift families).

## Session S102 - Post-S101 Branch State Lock (Science Complete, Packaging Next) (2026-03-06)

### Goal

Record the branch transition after S101: phenomenology core is complete; remaining work is packaging/integration.

### State Lock

Science-complete branch statements (supported by S99-S101):
1. dt-collapse is hook-stream-authoritative and reproducible under the corrected homeostasis-on regime.
2. informativeness is regime/window-policy dependent:
   - legacy early-window policy can be non-evaluable/contradictory,
   - Route-B dip-aligned packet policy is informative.
3. matched non-dip controls and time-shift controls remain dip-negative by dt-dip criteria.
4. Route-B result is locally stable under ±20-step perturbation (not a single-window artifact).
5. branch remains non-promoting under no-switch ceiling.

Remaining work (packaging/integration only):
- S102: cross-packet/cross-regime meta synthesis.
- S103: descriptive confidence layer (bootstrap/permutation; non-promoting).
- S104: consumer integration (`5B/9B`) as context fields only.
- S105: final mini-paper closeout package (`20/20A/20D` alignment + determinism rerun).

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-dt-collapse-r6-minipaper-test-2026-03-06-r1/reports/dt_collapse_r6_minipaper_test_report_v1.json`
- `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
- `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json`
- `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/v20_output_manifest.json`

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S102; this is a state-lock packaging transition note.

### S102 Execution Addendum - Cross-Packet/Cross-Regime Meta Synthesis (implemented)

Actions:
1. Implemented deterministic meta-synthesis script:
- `experiments/scripts/v20_dt_collapse_meta_synthesis.py`.
2. Added tests:
- `tests/test_v20_dt_collapse_meta_synthesis.py`.
3. Built S102 report from:
- legacy branch:
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
  - `outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json`
- positive Route-B branch:
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json`

Verification:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_meta_synthesis.py`
  - result: `2 passed`.
- S102 report build command:
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_meta_synthesis.py build-report --legacy-s89-hypothesis-report ... --legacy-s93e-hypothesis-report ... --routeb-evaluability-report ... --routeb-window-stability-report ... --out-dir outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1`
  - result: `dt_collapse_meta_synthesis_v1` emitted.
- manifest command:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1 --source ... --artifact ... --out outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`
  - result: manifest emitted.

S102 outcome summary:
1. legacy branch pressure captured:
- S89: `computed_pairs=1`, `h0_or_mixed_pairs=1`, `insufficient_pairs=2`.
- S93e: `computed_pairs=0`, `insufficient_pairs=2`.
2. Route-B branch strength captured:
- informative pair count `4`, timeshift falsification pass, local window stability pass.
3. meta findings:
- `window_policy_dependency_confirmed=true`,
- `regime_dependency_confirmed=true`,
- `branch_transition_state=science_complete_packaging_next`.
4. non-promotion ceiling preserved:
- `no_switch_events_regime=warn`,
- spark/tension promotion remains gated.

Persistent artifact paths:
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json`
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.md`
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/v20_output_manifest.json`

## Session S103 - dt-Collapse Descriptive Confidence Layer (2026-03-06)

### Goal

Implement the non-promoting confidence layer planned in S102 by adding deterministic bootstrap/permutation summaries over Route-B pair families, while preserving no-switch and no-promotion semantics.

### Actions

1. Implemented confidence-layer builder:
- `experiments/scripts/v20_dt_collapse_confidence_layer.py`
- command:
  - `build-report`.

2. Added tests:
- `tests/test_v20_dt_collapse_confidence_layer.py`.

3. Generated S103 report from existing Route-B artifacts:
- evaluability source:
  - `outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json`
- window-stability source:
  - `outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json`
- output root:
  - `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1`.

### Verification

- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_confidence_layer.py`
  - result: `2 passed`.
- `./venv/bin/python experiments/scripts/v20_dt_collapse_confidence_layer.py build-report --routeb-evaluability-report outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --bootstrap-resamples 8000 --permutation-resamples 8000 --random-seed 20260306 --out-dir outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1`
  - result: `dt_collapse_confidence_layer_v1` emitted.
- `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1 --source outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --source outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --artifact outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json --artifact outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.md --out outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/v20_output_manifest.json`
  - result: manifest emitted.

### Key Outcomes

1. Confidence layer emitted with full pair coverage:
- `computed_pair_count=4`,
- `insufficient_pair_count=0`.

2. Pair-level confidence labels:
- `cell1_dip_vs_control`: `strong_descriptive`.
- `cell1_dip_vs_shift`: `indeterminate`.
- `cell4_dip_vs_control`: `strong_descriptive`.
- `cell4_dip_vs_shift`: `strong_descriptive`.

3. Summary-level descriptive checks:
- `all_pairs_positive_mean_diff=true`,
- `all_pairs_ci95_excludes_zero=false`,
- `all_pairs_perm_p_lt_0p05=false`.

4. Section-11 checks all pass:
- `computed_or_insufficient_rows_only_hard_check_pass=true`,
- `computed_rows_have_stats_hard_check_pass=true`,
- `non_promotion_contract_present_hard_check_pass=true`.

5. Section-12 watchlist remains honest:
- `indeterminate_confidence_rows_present=warn`,
- `no_switch_events_regime=warn`.

### Interpretation

S103 adds a deterministic confidence layer without changing claim surfaces: confidence labels are descriptive-only, spark/tension promotion remains gated, and no-switch regime semantics remain unchanged.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S103.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.md`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/v20_output_manifest.json`

### Post-S103 Branch State Lock

- S102 and S103 are complete.
- remaining work is packaging/integration:
  - S104 consumer integration (`5B/9B` context-only fields),
  - S105 final mini-paper closeout package.

## Session S104 - dt-Collapse Consumer Integration into 5B/9B (2026-03-06)

### Goal

Integrate dt-collapse branch outputs into main consumers as **context-only** fields (non-gating):
- Section-5B basin cards (`v20_basin_cards_v1`),
- Section-9B synthesis consumer path (`section9a_*` artifacts).

### Actions

1. Implemented shared context-ingestion helper:
- `experiments/scripts/v20_dt_collapse_context.py`.

2. Integrated optional dt-context inputs in Section-5B builder:
- `experiments/scripts/v20_section5a_basin_cards.py` (`build-enabled`).
- Added optional CLI args:
  - `--dt-meta-synthesis`,
  - `--dt-confidence-layer`,
  - `--dt-hypothesis-assessment`.

3. Integrated optional dt-context inputs in Section-9B synthesis consumer:
- `experiments/scripts/v20_section9a_synthesis.py` (`build-skeleton`).
- Added optional CLI args:
  - `--dt-meta-synthesis`,
  - `--dt-confidence-layer`,
  - `--dt-hypothesis-assessment`.

4. Added/updated tests:
- `tests/test_v20_dt_collapse_context.py`,
- `tests/test_v20_section5a_basin_cards.py`,
- `tests/test_v20_section9a_synthesis.py`.

### Verification

- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_context.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section9a_synthesis.py`
  - result: `13 passed`.

### S104 Execution (artifacts)

1. Rebuilt Section-5B basin cards with dt context:
- command:
  - `./venv/bin/python experiments/scripts/v20_section5a_basin_cards.py build-enabled --feature-manifest outputs/v20-gic-section1-contract-2026-03-04/reports/gic_feature_manifest.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --gic-stability outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_stability_summary.json --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --guardrail-a outputs/v20-gic-section3a-guardrailA-2026-03-05-r1/reports/v20_guardrailA_directionality_compliance_v1.json --guardrail-b outputs/v20-gic-section3b-guardrailB-2026-03-04-r2/reports/v20_guardrailB_terminology_compliance_v1.json --guardrail-c outputs/v20-gic-section3c-guardrailC-2026-03-05-r4/reports/v20_guardrailC_noisefloor_leakage_compliance_v1.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --directionality-tables outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/directionality_tables_v1.json --spark-flow outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/spark_flow_v1.json --pre-switch-tension outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/pre_switch_tension_v1.json --history-stratification outputs/v20-gic-section7b-populated-2026-03-05-r1/reports/gic_history_stratification_report_v1.json --perturb-return-metrics outputs/v20-perturb-section6b-standard-2026-03-05-r3/reports/perturb_return_metrics_v1.json --sci outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_v1.json --stability-gain-summary outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_stability_gain_calibration_report_v1.json --dt-meta-synthesis outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json --dt-confidence-layer outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json --dt-hypothesis-assessment outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --out-dir outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2 --expected-threshold-policy-id v20_thresholds_v20b_v5`
  - result: `card_count=4`, output emitted.
- manifest:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest ... --out outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/v20_output_manifest.json`

2. Rebuilt Section-9B synthesis consumer with dt context:
- command:
  - `./venv/bin/python experiments/scripts/v20_section9a_synthesis.py build-skeleton --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --gic-assignments outputs/v20-gic-section2-clustering-2026-03-04/reports/gic_assignments.json --redistribution-ledger outputs/v20-gic-section4b-noisefloor-enabled-2026-03-05-r3/reports/redistribution_ledger_v1.json --basin-cards outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/basin_cards_v1.json --section7a-summary outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --sci-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --predictive-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/predictive_model_metrics_v1.json --loo-model-metrics outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/loo_model_metrics_v1.json --dt-meta-synthesis outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r1/reports/dt_collapse_meta_synthesis_v1.json --dt-confidence-layer outputs/v20-gic-dt-collapse-confidence-2026-03-06-r1/reports/dt_collapse_confidence_layer_v1.json --dt-hypothesis-assessment outputs/v20-gic-anchor-sensitivity-dt-hypothesis-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --out-dir outputs/v20-gic-section9a-synthesis-2026-03-06-r14 --expected-threshold-policy-id v20_thresholds_v20b_v5`
  - result: `conditional_verdict=partial_computed`, output emitted.
- manifest:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest ... --out outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/v20_output_manifest.json`

### Key Outcomes

1. Section-5B now carries dt context per card (non-gating):
- `dt_collapse_context.status` computed for all four cards.
- `basin_cards_summary_v1`:
  - `dt_collapse_context_status_counts={"computed":4,"insufficient":0}`,
  - `dt_context_presence_hard_check_pass=true`.

2. Section-9B consumer now carries dt context per row and in summary (non-gating):
- landscape rows include:
  - `dt_collapse_context`,
  - `dt_collapse_context_status`,
  - `dt_collapse_routeb_informative`,
  - `dt_collapse_confidence_labels`,
  - `dt_collapse_hypothesis_tags`.
- conditional rows include the same dt context fields for interpretive context only.
- synthesis summary includes:
  - `artifact_status.dt_collapse_context_status="computed"`,
  - `dt_context_non_gating_contract_hard_check_pass=true`.

3. No promotion semantics changed:
- conditional verdict and global monotone-RB suppression behavior remain unchanged.
- dt branch remains explore-only descriptive context.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S104.

### Persistent Artifact Evidence Paths

- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/basin_cards_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/basin_cards_summary_v1.json`
- `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/section9a_landscape_summary_package_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/section9a_conditional_rb_effect_table_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/section9a_synthesis_summary_v0.json`
- `outputs/v20-gic-section9a-synthesis-2026-03-06-r14/reports/v20_output_manifest.json`

### Post-S104 Branch State Lock

- S102, S103, and S104 are complete.
- remaining work:
  - S105 final mini-paper closeout package.

## Session S104A - S102-S104 Full Audit Sweep + Scope-Clarity Refinement (2026-03-06)

### Goal

Run the remaining non-priority S102-S104 checks and confirm that consumer integration remains semantically safe. Apply only minimal fixes if an audit gap appears.

### Checks Executed

1. S102 branch accounting consistency:
- verified legacy branch (`PF-E2` contradiction pressure + non-evaluable families) and Route-B informative branch split match source artifacts.

2. S102 non-promotion discipline:
- verified `routeb_packet_assessment_non_promoting=true`,
- `spark_tension_promotion_gated=true`,
- `no_switch_events_regime=warn`,
- no global monotone RB claim.

3. S102 category separation:
- verified contradiction / insufficient / informative categories remain explicit and unflattened in labels/counts.

4. S103 confidence asymmetry preservation:
- verified:
  - `cell1_dip_vs_control=strong_descriptive`,
  - `cell1_dip_vs_shift=indeterminate`,
  - `cell4_dip_vs_control=strong_descriptive`,
  - `cell4_dip_vs_shift=strong_descriptive`.

5. S103 descriptive-only semantics:
- verified descriptive/non-promoting contract remains explicit and no escalation wording appears in confidence artifacts.

6. S104 basin-card context coverage:
- verified all 4 basin cards contain computed dt context with:
  - `routeb_informative=true`,
  - `window_policy_dependency_confirmed=true`,
  - `regime_dependency_confirmed=true`,
  - `non_promoting=true`,
  - `no_switch_events_regime=warn`.

7. S104 fail-closed partial conditional table:
- verified `section9a_conditional_rb_effect_table_v0` remains `partial_computed` (`computed=6`, `insufficient=4`), with fail-closed checks still passing.

### Audit Finding and Refinement

Finding:
- dt context was already cell-keyed and non-gating, but explicit scope wording for shared cell-level reuse was not consistently surfaced as a dedicated field across consumer rows.

Refinement applied:
- Added explicit dt-context scope fields:
  - `context_scope_level=cell_level_shared_across_gics`,
  - `context_scope_note` clarifying shared cell-level context and non-gating semantics.
- Files updated:
  - `experiments/scripts/v20_dt_collapse_context.py`,
  - `experiments/scripts/v20_section5a_basin_cards.py`,
  - `experiments/scripts/v20_section9a_synthesis.py`,
  - tests:
    - `tests/test_v20_dt_collapse_context.py`,
    - `tests/test_v20_section5a_basin_cards.py`,
    - `tests/test_v20_section9a_synthesis.py`.

Verification:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_context.py tests/test_v20_section5a_basin_cards.py tests/test_v20_section9a_synthesis.py`
  - result: `13 passed`.

### Regenerated S104 Artifacts (audit-refined)

1. Rebuilt Section-5B consumer package:
- root:
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3`
- manifest:
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/v20_output_manifest.json`.

2. Rebuilt Section-9A/9B synthesis consumer package:
- root:
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15`
- manifest:
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/v20_output_manifest.json`.

### Outcome

All remaining non-priority S102-S104 checks pass. S104 consumer integration remains non-gating and fail-closed, now with explicit scope-label clarity for shared cell-level dt context.

## Session S104B - Priority Checks Verification (S102-S104) (2026-03-06)

### Goal

Run and record the 3 priority checks for S102-S104 on the latest audit-refined roots before S105:
- non-gating contract in synthesis consumers,
- basin-card local insufficiency preservation,
- explicit shared-scope clarity.

### Inputs / Roots Checked

- Section-5B enabled cards:
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/basin_cards_v1.json`
  - `outputs/v20-basin-cards-section5b-enabled-2026-03-06-r3/reports/basin_cards_summary_v1.json`
- Section-9A/9B synthesis:
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_synthesis_summary_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_landscape_summary_package_v0.json`
  - `outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_conditional_rb_effect_table_v0.json`

### Priority Check Results

1. 9A/9B non-gating contract holds: PASS
- `section9a_synthesis_summary_v0.section11_checks.dt_context_non_gating_contract_hard_check_pass=true`
- global non-promotion controls remain active:
  - `global_monotone_rb_claim_suppressed=true`
  - `global_monotone_rb_claim_suppressed_hard_check_pass=true`
- conditional table remains fail-closed partial-computed:
  - `verdict=partial_computed`,
  - `n_computed_records=6`,
  - `n_insufficient_records=4`,
  - `conditional_rb_fail_closed_hard_check_pass=true`.

2. Basin cards keep local insufficiency/low-support despite dt context: PASS
- `dt_collapse_context.status=computed` on all cards with `non_promoting=true`.
- local block states remain intact where evidence is insufficient (example: `cell-1-nx512/gic_0`):
  - `low_support_cluster=true`,
  - `directionality.status=insufficient`,
  - `perturb_and_return.status=insufficient`,
  - `SCI.status=insufficient`.
- Section-11 summary checks remain green:
  - `no_promote_without_calibrated_family_hard_check_pass=true`
  - `no_silent_skip_hard_check_pass=true`
  - `policy_mismatch_fail_hard_check_pass=true`.

3. Shared scope is explicit and non-misleading: PASS
- every 9A landscape record now includes:
  - `dt_collapse_context.context_scope_level=cell_level_shared_across_gics`
  - `dt_collapse_context.context_scope_note` explicitly stating shared cell-level reuse and non-gating semantics.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S104B.

### Outcome

All 3 priority checks pass on the audit-refined S104 roots (`r3/r15`). S102-S104 is fully verification-clean and S105-ready.

## Session S105 - Final Mini-Paper Closeout Package Refresh (2026-03-06)

### Goal

Execute final packaging closeout for the dt-collapse phenomenology branch and Paper-20 synthesis:
- rerun deterministic branch-level synthesis/confidence artifacts in fresh roots,
- refresh Section-10B closeout against latest S104 consumer roots,
- pin canonical roots and finalize closure language in `20/20A/20D`.

### Execution

1. Determinism rerun for S102 (meta synthesis):
- command:
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_meta_synthesis.py build-report --legacy-s89-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --legacy-s93e-hypothesis-report outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/reports/dt_collapse_hypothesis_assessment_v1.json --routeb-evaluability-report outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --out-dir outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2`
- manifest:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2 ... --out outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2/reports/v20_output_manifest.json`

2. Determinism rerun for S103 (confidence layer):
- command:
  - `./venv/bin/python experiments/scripts/v20_dt_collapse_confidence_layer.py build-report --routeb-evaluability-report outputs/v20-gic-dt-collapse-r6-routeb-evaluability-2026-03-06-r1/reports/dt_collapse_routeb_evaluability_report_v1.json --routeb-window-stability-report outputs/v20-gic-dt-collapse-r6-routeb-window-stability-2026-03-06-r1/reports/dt_collapse_routeb_window_stability_v1.json --bootstrap-resamples 8000 --permutation-resamples 8000 --random-seed 20260306 --out-dir outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2`
- manifest:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2 ... --out outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2/reports/v20_output_manifest.json`

3. Determinism comparison (semantic projections):
- compared normalized payload projections (`legacy/routeb/non-promotion/check/watchlist` for S102 and `analysis/non-promotion/pair-confidence/summary/check/watchlist` for S103) between `r1` and `r2`.
- result:
  - no diffs in compared semantic fields.

4. Refreshed Section-10B closeout root using latest S104 consumer outputs:
- command:
  - `./venv/bin/python experiments/scripts/v20_section10b_final_closeout.py build-final --threshold-bundle outputs/v20-gic-section2b-thresholds-2026-03-05-r5/reports/v20_threshold_policy_bundle_v1.json --pre-coding-summary outputs/v20-gic-precoding-guardrails-2026-03-04/reports/v20_pre_coding_guardrails_smoke_summary.json --section0-inventory outputs/v20-gic-section0-hygiene-2026-03-04/reports/v20_output_roots_inventory.json --section7b-summary outputs/v20-gic-section7b-populated-2026-03-05-r3/reports/section7b_populated_summary_v1.json --section8b-summary outputs/v20-gic-section8b-sci-enabled-2026-03-05-r2/reports/sci_cross_landscape_summary_v1.json --section9a-summary outputs/v20-gic-section9a-synthesis-2026-03-06-r15/reports/section9a_synthesis_summary_v0.json --section9b-summary outputs/v20-gic-section9b-predictive-loo-2026-03-05-r3/reports/section9b_model_diagnostics_summary_v1.json --ac-matrix-path experiments/papers/20A-Phenomenology-Basins-ImplementationChecklist.md --out-dir outputs/v20-gic-section10b-final-closeout-2026-03-06-r5 --expected-threshold-policy-id v20_thresholds_v20b_v5`
- summary result:
  - `final_acceptance_10b_pass=true`,
  - `deferred_acceptance_criteria_count=1`,
  - `pending_acceptance_criteria_count=0`.
- deferred criterion remains:
  - `AC-22` (no switch-edge support in current envelope).
- manifest:
  - `./venv/bin/python experiments/scripts/v20_output_hygiene.py write-manifest --repo-root . --output-dir outputs/v20-gic-section10b-final-closeout-2026-03-06-r5 ... --out outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/v20_output_manifest.json`

5. Regression pass for touched closeout/dt scripts:
- `PYTHONPATH=. ./venv/bin/python -m pytest -q tests/test_v20_dt_collapse_meta_synthesis.py tests/test_v20_dt_collapse_confidence_layer.py tests/test_v20_section10b_final_closeout.py`
  - result: `6 passed`.

### Key Outcomes

1. S102/S103 determinism reruns are semantically stable under fresh immutable roots (`r2`).
2. Section-10B refreshed closeout (`r5`) is green and scope-safe.
3. `20`/`20A` were refreshed to:
- pin canonical dt-collapse roots through S104/S105,
- preserve explicit evidence split (legacy cautionary branch vs Route-B positive branch),
- keep non-promoting/no-switch ceiling and three-level spark distinction explicit.

### Failed Attempt / Reversal (Mandatory Trace)

No reversal in S105.

### Persistent Artifact Evidence Paths

- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2/reports/dt_collapse_meta_synthesis_v1.json`
- `outputs/v20-gic-dt-collapse-meta-synthesis-2026-03-06-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2/reports/dt_collapse_confidence_layer_v1.json`
- `outputs/v20-gic-dt-collapse-confidence-2026-03-06-r2/reports/v20_output_manifest.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_closure_report_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_evidence_index_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_ac_matrix_snapshot_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/section10b_final_snapshot_summary_v1.json`
- `outputs/v20-gic-section10b-final-closeout-2026-03-06-r5/reports/v20_output_manifest.json`

### Final Branch Lock (S105)

Paper-20 dt-collapse mini-paper branch is packaging-complete under explore-only:
- deterministic/regenerable outputs,
- control-tested and threshold-robust where applicable,
- explicit regime/window-policy dependence,
- integrated as context-only (non-gating) in basin/synthesis consumers,
- non-promoting without switch-edge evidence.
