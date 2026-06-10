# Paper 14-1 — FRG Suite Split (A/B), Gate Semantics, and Reporting Contract

Date: 2026-02-17

Companion to:
- `experiments/papers/14-ExperienceReadback-GapAndPlan.md`
- `experiments/papers/14A-ExperienceReadback-ImplementationChecklist.md`
- `experiments/papers/14B-ExperienceReadback-UsersGuide.md`

---

## Summary

This addendum separates two different uses of FRG that were previously conflated:

- **Suite A (Off / On / Amplified)** for global effect, amplification, and dominance.
- **Suite B (Gain-Stability around operating point)** for local controllability/saturation.

The split is semantic and UX-level first. It does not change equations. It changes:
- how runs are configured,
- which gates are applied,
- and how outputs are interpreted.

---

## 1) Suite A — Off / On / Amplified (Global Effect + Dominance)

### Purpose

Measure whether read-back exists, affects dynamics when enabled, and remains nontrivial when amplified.

### Branches / Betas

- `baseline/` (**off branch**): `beta_rb = 0.0`
- `rb/`: `beta_rb = 1.0`
- `rb2/`: `beta_rb = 2.0`

### Questions Answered

- **Efficacy (off->on):** does enabling read-back change transport/future state?
- **Amplification (on->amplified):** does stronger read-back keep moving transport?
- **Dominance:** does read-back contribute materially in active-|J| regions?

### Recommended Outputs

- `FRG1_A` (`rb` vs `baseline`)
- `FRG2_A` (`rb2` vs `baseline`)
- `FRG_ratio_A = FRG2_A / FRG1_A`
- `OCR_active_A`, `OCR_global_A`
- `decision_loose_A`, `decision_strict_A`

### Interpretation Note

Suite A crosses the turn-on boundary at `beta=0`.  
`FRG_ratio_A` is therefore a **global concavity** indicator across `0->1->2`, not a local operating-point stability test.
If used in strict gating, it should be interpreted as "brittleness from off," not as local saturation at operating point.

Recommended additional Suite A diagnostic:
- `FRG_inc_1to2 = RMS(J(beta2)-J(beta1)) / ((beta2-beta1)*(RMS(J(beta1))+eps))`

This separates turn-on (`0->1`) from in-regime amplification (`1->2`) without adding new branches.

---

## 2) Suite B — Gain-Stability Around Operating Point (Local Saturation / Controllability)

### Purpose

Test whether beta behaves like a stable local gain knob in the operating regime.

### Branches / Betas (Operating-Point Default)

Choose:
- `beta*` (default `1.0`)
- `delta` (default `0.1`)

Then run:
- `baseline/` (**reference branch**): `beta_rb = beta*`
- `rb/`: `beta_rb = beta* + delta`
- `rb2/`: `beta_rb = beta* + 2*delta`

Default example:
- `1.0`, `1.1`, `1.2`

Optional near-turn-on diagnostic variant:
- `beta*=0.0`, `delta=0.1` -> `0.0`, `0.1`, `0.2`

This optional variant must be labeled separately from operating-point B interpretation.

### Questions Answered

- Is local response smooth and approximately proportional?
- Are we near clamp/regularizer kinks where gain becomes brittle?

### Recommended Outputs

- `FRG1_B`
- `FRG2_B`
- `FRG_ratio_B = FRG2_B / FRG1_B`
- `gain_stability_pass_B` (boolean)
- `regime_B` in `{linear-ish, mild-saturation, saturated/kink}` (optional)

### FRG Definition and Expected Ratio

Current FRG implementation is gain per unit beta:

`FRG = RMS(J_beta1 - J_beta0) / (|delta_beta| * (RMS(J_beta0) + eps))`

Under local linear response:
- `FRG_ratio_B ~= 1.0` (not `2.0`)

Interpretation:
- `FRG_ratio_B << 1`: concavity / saturation / clamp-limited regime
- `FRG_ratio_B >> 1`: superlinear jump / thresholding / likely kink

Suggested pass band (tunable):
- `FRG_ratio_B_min = 0.8`
- optional `FRG_ratio_B_max = 1.25`

---

## 3) Gate Application Rules

### Suite A (Allowed strict gates)

- `OCR_active` / `OCR_global`
- FRG and lagged effect gates (as currently configured)
- strict Paper-15 decisions can remain anchored here
- report wording should say "off/reference branch (`baseline/`)" to avoid ambiguity when baseline beta is parameterized.

### Suite B (Default gate policy)

- Primary gate: `FRG_ratio_B` band
- `OCR_*` should be informational by default (not strict), since small-delta runs can trivially reduce rb energy
- `LCE`/`DeltaRLI` can be computed but interpreted as local sensitivity diagnostics
- recommended informational margin in TierC outputs: `informational_margin_OCR = OCR_active_B - OCR_active_min`
- OCR_B provenance contract:
  - active-mask source for Suite B OCR is the **reference branch** (`beta=beta*`)
  - record `ocr_mask_q` and `ocr_mask_source="reference"` in packet metadata/report.

---

## 4) Reporting Contract

`report.md` (or split reports) should contain explicit suite separation:

- **Suite A section**
  - `decision_loose_A`, `decision_strict_A`
  - `OCR_active_A`, `FRG1_A`, `FRG2_A`, `FRG_ratio_A`, `LCE_A`, `|DeltaRLI|_A`

- **Suite B section**
  - `FRG1_B`, `FRG2_B`, `FRG_ratio_B`
  - `gain_stability_pass_B`, optional `regime_B`
  - optional clamp/degeneracy context

If a single audit packet stores both suites, each metric must be suffixed/labeled by suite.

Suite label must be first-class everywhere:
- `scores.json`: required `frg_suite`
- `report.md` header: required suite declaration
- aggregate TSV/JSON rows: required suite column/field

Aggregators should refuse cross-suite ratio comparisons unless explicitly requested.

Audit verifier contract (required):
- `verify_readback_audit_packet.py` must hard-fail when:
  - `frg_suite` missing or not in `{A,B}`
  - Suite B packet missing `beta_star`, `beta_delta`, or `beta_triplet`.

---

## 5) Defaults

### Suite A defaults

- `beta_rb_baseline = 0.0`
- `beta_rb = 1.0`
- `frg_beta2 = 2.0`

### Suite B defaults

- `beta* = 1.0`
- `delta = 0.1`
- `beta_rb_baseline = beta*`
- `beta_rb = beta* + delta`
- `frg_beta2 = beta* + 2*delta`

---

## 6) Implementation Direction (Design Lock)

### TierB remains Suite A engine

- Add parameterized baseline beta:
  - `--beta-rb-baseline` (default `0.0`)
- Keep folder names (`baseline/`, `rb/`, `rb2/`) for compatibility.
- Always write explicit beta metadata:
  - `beta_rb_baseline`, `beta_rb_test`, `beta_rb_frg2`
- Add:
  - `delta_beta1`, `delta_beta2`
  - `frg_suite = "A"`
- Preserve old metric keys and add A-suffixed aliases:
  - old keys remain canonical compatibility aliases of A keys (same values, no separate recomputation)
  - examples: `FRG1_median == FRG1_A`, `FRG2_median == FRG2_A`, `FRG_saturation_ratio == FRG_ratio_A`

Guard rails:
- all three branch betas must be distinct
- reject zero-delta FRG comparisons
- TierB CLI fail-fast policy:
  - if `--beta-rb-baseline` is nonzero and no suite is declared, force `frg_suite="A"` (or error by strict mode)
  - if TierB receives TierC-only operating-point controls (for example `beta_star`/`beta_delta`), fail with guidance to use TierC.

### TierC added as Suite B orchestrator

- Orchestrates operating-point triplets (`beta*`, `delta`)
- Reuses TierB scoring outputs (no duplicated FRG math)
- Applies Suite B interpretation/gates
- Emits:
  - `decision_gain_stability`
  - `gain_stability_pass_B`
  - `regime_B`
  - `beta_star`, `beta_delta`, `beta_triplet`
  - `frg_suite = "B"`
  - optional incremental local metric:
    - `FRG_inc_delta_to_2delta = RMS(J(beta*+2delta)-J(beta*+delta)) / (delta*(RMS(J(beta*+delta))+eps))`
  - `report_B.md` (or equivalent sectioned output)

---

## 7) Immediate Documentation Correction

Any statement that says:
- "`FRG2/FRG1 ~= 2` if linear"

must be replaced with:
- "With delta-beta-normalized FRG, linear response implies `FRG2/FRG1 ~= 1`."

The `~=2` expectation applies only to unnormalized response magnitude.

---

## 8) Non-Goals of This Addendum

- No equation-level simulator change.
- No threshold retuning mandated here.
- No reinterpretation of old artifacts without suite labels.

This document defines semantics and implementation direction only.
