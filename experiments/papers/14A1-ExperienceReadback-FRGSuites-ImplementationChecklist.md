# **RC Read-Back FRG Suite Split Checklist (14A1)**

Companion to:
- `experiments/papers/14-1-ExperienceReadback-FRGSuites.md`
- `experiments/papers/14-ExperienceReadback-GapAndPlan.md`
- `experiments/papers/14A-ExperienceReadback-ImplementationChecklist.md`

Path policy:
- Use canonical paths only (`simulations/active/...`, `experiments/scripts/...`).
- Preserve TierB artifact compatibility while extending metadata/contracts.

---

## **0) Baseline Lock and Migration Safety**

- [x] Freeze current TierB behavior as **Suite A default** (`0,1,2`) before refactor.
- [x] Snapshot a before/after comparison pack for one version (`v16`) and one full matrix (`v12..v16`).
- [x] Add migration note describing old-field compatibility (no deletion of existing keys in first pass).
- [x] Add explicit suite marker in outputs: `frg_suite` (scores, reports, aggregate rows).
- [x] Add wording guidance: treat `baseline/` as **off branch** in Suite A and **reference branch** in Suite B text.
- [x] Upgrade packet verifier contract:
  - `experiments/scripts/verify_readback_audit_packet.py` hard-fails when `frg_suite` missing/invalid,
  - hard-fails on missing `beta_star/beta_delta/beta_triplet` for Suite B packets.

**Done when:** old TierB workflows still run unchanged and emit compatible packets.

---

## **1) TierB: Parameterize Baseline Beta (Suite A Engine)**

- [x] Add CLI argument `--beta-rb-baseline` with default `0.0`.
- [x] Keep existing CLI behavior:
  - `--beta-rb` default `1.0`
  - `--frg-beta2` default existing behavior
- [x] Route branch betas as:
  - baseline branch -> `beta_rb_baseline`
  - rb branch -> `beta_rb`
  - rb2 branch -> `frg_beta2`
- [x] Keep branch directory names `baseline/`, `rb/`, `rb2/`.
- [x] Write metadata fields in `scores.json`:
  - `beta_rb_baseline`, `beta_rb_test`, `beta_rb_frg2`
  - `delta_beta1`, `delta_beta2`
  - `frg_suite = "A"`
- [x] Add Suite-A aliases while preserving legacy keys:
  - `FRG1_A`, `FRG2_A`, `FRG_ratio_A`
  - `OCR_active_A`, `OCR_global_A`
  - `decision_loose_A`, `decision_strict_A`
  - legacy keys remain compatibility aliases, not separate computations.

**Acceptance**
- TierB default run reproduces Suite A triplet `0,1,2`.
- Non-default baseline (`--beta-rb-baseline`) is reflected in metadata and reports.

---

## **2) TierB Guard Rails and Validation**

- [x] Validate all branch betas are distinct.
- [x] Validate `delta_beta1 != 0` and `delta_beta2 != 0`.
- [x] Fail fast with explicit CLI error for invalid beta triplets.
- [x] Record effective deltas in run report.
- [x] TierB fail-fast suite UX:
  - nonzero `--beta-rb-baseline` with no suite declaration should error (or explicitly force `frg_suite=A` and warn),
  - TierB should reject TierC-only operating-point controls and point users to TierC.

**Acceptance**
- Invalid triplets are rejected with deterministic messages.
- FRG never computed on accidental zero-delta branches.

---

## **3) TierB Reporting and Naming Clarity**

- [x] Keep existing FRG fields for compatibility (`FRG1_median`, `FRG2_median`, `FRG_saturation_ratio`) as aliases of A keys.
- [x] Add report note:
  - Suite A ratio interpretation is global concavity across turn-on boundary.
- [x] Add report wording convention:
  - `baseline/` rendered as "off/reference branch (`baseline/`)" based on suite context.

**Acceptance**
- Existing downstream parsers remain functional.
- New report text makes A semantics explicit.

---

## **4) TierC Wrapper: Suite B Orchestrator**

- [x] Add new script: `experiments/scripts/run_readback_tierC.py`.
- [x] TierC inputs:
  - `--beta-star` (default `1.0`)
  - `--beta-delta` (default `0.1`)
  - optional variant mode for turn-on local diagnostics (`beta*=0`)
- [x] TierC computes triplet:
  - baseline=`beta*`, rb=`beta*+delta`, rb2=`beta*+2*delta`
- [x] TierC delegates execution/scoring to TierB engine (no duplicated FRG implementation).
- [x] TierC emits suite marker and outputs:
  - `frg_suite = "B"`
  - `FRG1_B`, `FRG2_B`, `FRG_ratio_B`
  - `gain_stability_pass_B`
  - optional `regime_B`
- [x] TierC writes explicit operating-point metadata:
  - `beta_star`, `beta_delta`, `beta_triplet=[beta*, beta*+delta, beta*+2*delta]`
  - either in `tierC.json` and/or injected into `scores.json`.
- [x] TierC OCR informational contract:
  - compute OCR_B against active mask built from the **reference branch** (`beta=beta*`),
  - record `ocr_mask_q` and `ocr_mask_source=\"reference\"`.

**Acceptance**
- TierC runs end-to-end using TierB internals.
- TierC packet is produced without changing simulator equations.

---

## **5) Suite B Gate Policy**

- [x] Add configurable TierC thresholds:
  - `FRG_ratio_B_min` (default `0.8`)
  - optional `FRG_ratio_B_max` (default `1.25`)
- [x] Do not apply OCR strict gate by default in TierC decision.
- [x] If OCR is included in TierC output, mark as informational.
- [x] Compute informational OCR margins even when not gated:
  - `informational_margin_OCR = OCR_active_B - OCR_active_min`.
- [x] Add explicit TierC decision field:
  - `decision_gain_stability`
- [x] Keep explicit expected-ratio note in report:
  - normalized FRG in Suite B targets `FRG_ratio_B ~= 1` under linear-ish local gain.

**Acceptance**
- TierC decision only reflects gain-stability semantics unless user opts in otherwise.

---

## **6) Shared Report Contract (A/B in One Audit Packet)**

- [x] Ensure reports display separated sections:
  - Suite A (dominance/efficacy)
  - Suite B (gain stability)
- [x] Add explicit beta triplet and delta table in each suite section.
- [x] Include interpretation key:
  - normalized FRG -> linear ratio expectation near `1`.
- [x] Keep deterministic filenames and stable packet structure.
- [x] Enforce suite-safe aggregation schema:
  - include `frg_suite` column in all summary TSVs,
  - prefer suite-scoped output roots or suite field in folder manifests.

**Acceptance**
- Readers cannot confuse Suite A vs Suite B metrics.

---

## **7) Optional TierB Improvement (A-Specific Incremental Amplification)**

- [x] Add metric:
  - `FRG_inc_1to2 = RMS(J(beta2)-J(beta1)) / ((beta2-beta1)*(RMS(J(beta1))+eps))`
- [x] Add report line explaining this is incremental amplification inside "on" regime.
- [x] Optional TierC analog:
  - `FRG_inc_delta_to_2delta = RMS(J(beta*+2delta)-J(beta*+delta)) / (delta*(RMS(J(beta*+delta))+eps))`.

**Acceptance**
- Suite A can separately report turn-on effect and post-turn-on amplification.

---

## **8) Test Matrix**

- [x] Unit tests for beta-triplet validation logic.
- [x] Regression test: TierB defaults still produce `beta_rb_baseline=0`, `beta_rb_test=1`, `beta_rb_frg2=2`.
- [x] Regression test: TierB custom baseline populates metadata and deltas correctly.
- [x] TierC smoke test: `beta*=1.0`, `delta=0.1` produces betas `1.0`, `1.1`, `1.2`.
- [x] TierC interpretation test: FRG ratio band pass/fail behavior.
- [x] Aggregator test: mixed-suite rows are not silently compared for FRG ratios.
- [x] Cross-version smoke run (v12..v16) with Suite A and Suite B defaults.

**Acceptance**
- CI/pytest coverage exists for both contract and interpretation logic.

---

## **Suggested Delivery Order**

1. TierB baseline parameter + guard rails
2. TierB report/metadata clarity (`frg_suite="A"`, deltas)
3. TierC wrapper skeleton (delegating to TierB)
4. TierC gates and interpretation output
5. Report split A/B and optional incremental metric
6. Full test matrix and docs sync

---

## **Implementation Iterations (14A1)**

### **Iteration 1 — TierB Parameterization**

- [x] Add `--beta-rb-baseline` to TierB.
- [x] Implement triplet validation and delta fields.
- [x] Preserve backward-compatible defaults and output paths.

**Exit criteria**
- TierB acts as Suite A engine with baseline configurable but default unchanged.

### **Iteration 2 — TierC MVP**

- [x] Add TierC script and operating-point beta controls.
- [x] Reuse TierB execution and scoring.
- [x] Emit TierC metrics and pass/fail decision.

**Exit criteria**
- Suite B runs end-to-end with explicit output contract.

### **Iteration 3 — Reporting + Tests**

- [x] Finalize A/B-separated report structure.
- [x] Add automated tests and migration checks.
- [x] Update user/programmer/agent guides for suite usage.

**Exit criteria**
- A/B semantics are enforced in tooling and documented consistently.

---

## **Validation Snapshot (2026-02-17)**

Legend:
- `Complete`: implemented and validated in scripts/smokes.
- `Partial`: implemented in core path, but at least one checklist nuance remains.
- `Open`: not implemented yet.

Section status:

- `0) Baseline Lock and Migration Safety`: **Complete**
  - Suite-A default preserved (`0,1,2`), suite marker enforced, verifier contract upgraded, migration checker implemented.
  - Snapshot artifacts captured:
    - `outputs/readback-baseline/frg-suite-migration/v16-migration-check.md`
    - `outputs/readback-baseline/frg-suite-migration/matrix-migration-check.md`
- `1) TierB: Parameterize Baseline Beta`: **Complete**
- `2) TierB Guard Rails and Validation`: **Complete**
- `3) TierB Reporting and Naming Clarity`: **Complete**
- `4) TierC Wrapper: Suite B Orchestrator`: **Complete**
- `5) Suite B Gate Policy`: **Complete**
- `6) Shared Report Contract (A/B in One Audit Packet)`: **Complete**
- `7) Optional TierB Improvement (A-Specific Incremental Amplification)`: **Complete**
- `8) Test Matrix`: **Complete**

---

## **Implementation Iterations (14A1) — Itemized Details**

### **Iteration 1 — TierB Parameterization**

- `Add --beta-rb-baseline to TierB`: **Complete**
  - Implemented in `experiments/scripts/run_readback_tierB.py` (CLI arg and default baseline `0.0`).
- `Implement triplet validation and delta fields`: **Complete**
  - Distinctness checks and explicit fail-fast errors for invalid triplets.
  - Delta fields (`delta_beta1`, `delta_beta2`) computed and stored.
  - FRG deltas now computed relative to baseline delta, not absolute beta.
- `Preserve backward-compatible defaults and output paths`: **Complete**
  - Branch dirs remain `baseline/`, `rb/`, `rb2/`.
  - Default Suite-A triplet remains `(0.0, 1.0, 2.0)`.
  - Legacy keys preserved: `FRG1_median`, `FRG2_median`, `FRG_saturation_ratio`, `decision`.
  - Legacy keys are aliases of A keys (same values, no alternate recomputation).

**Iteration 1 exit criteria validation**
- TierB behaves as Suite-A engine with configurable baseline and unchanged default envelope.

### **Iteration 2 — TierC MVP**

- `Add TierC script and operating-point beta controls`: **Complete**
  - New script `experiments/scripts/run_readback_tierC.py` with `--beta-star`, `--beta-delta`.
- `Reuse TierB execution and scoring`: **Complete**
  - TierC delegates run/scoring to TierB subprocess using mapped baseline/rb/rb2 triplet.
  - FRG logic is not reimplemented in TierC; TierC maps TierB outputs to B-named fields.
- `Emit TierC metrics and pass/fail decision`: **Complete**
  - Outputs include:
    - `frg_suite="B"`
    - `beta_star`, `beta_delta`, `beta_triplet`
    - `FRG1_B`, `FRG2_B`, `FRG_ratio_B`
    - `FRG_inc_delta_to_2delta`
    - `gain_stability_pass_B`, `decision_gain_stability_B`, `regime_B`
    - `ocr_mask_q`, `ocr_mask_source="reference"`, `informational_margin_OCR`
  - Outputs written to `tierC_scores.json` and `scores_B.json`, plus `report_B.md`.

**Iteration 2 exit criteria validation**
- Suite-B runs end-to-end with explicit metadata/contract and no simulator equation changes.

### **Iteration 3 — Reporting + Tests**

- `Finalize A/B-separated report structure`: **Complete**
  - TierC now writes `report_B.md` and appends a Suite-B section into TierB `report.md` for one-packet A/B readability.
- `Add automated tests and migration checks`: **Complete**
  - Added pytest contract coverage (`tests/test_readback_frg_suites_contract.py`) for:
    - beta-triplet validation/default/custom deltas
    - TierC ratio-band classification
    - mixed-suite summarizer guard behavior
  - Added migration checker: `experiments/scripts/check_readback_frg_suite_migration.py`.
  - Added cross-version A/B smoke: `experiments/scripts/run_readback_frg_suites_matrix_smoke.sh`.
- `Update user/programmer/agent guides for suite usage`: **Complete**
  - Added script-level docs in `experiments/scripts/README.md` and updated runbook/flow references in `experiments/papers/14B-ExperienceReadback-UsersGuide.md`.

**Iteration 3 exit criteria validation**
- Tooling now enforces A/B semantics and suite-safe aggregation contracts in the core path.
- Remaining work is primarily documentation harmonization and formal test expansion.
