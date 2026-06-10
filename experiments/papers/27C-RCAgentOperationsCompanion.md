# Paper 27C - RC Agent Operations Companion

Date: 2026-05-10

Version: 27C v1.0

Subtitle:

```text
How an AI agent should answer, navigate, reproduce, and audit Reflexive Coherence experiments without corrupting the trace.
```

Companion to:

- `experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md`
- `experiments/papers/27A-ReflexiveCoherenceObservabilityAndSeedProtocol-ImplementationChecklist.md`
- `experiments/papers/27B-RCExplorersFieldManual.md`
- `experiments/README.md`

## 1. Role

Paper 27 is the condensed methodological checkpoint.

Paper 27B is the human explorer's field manual.

Paper 27C is the agent operations companion.

It defines how an AI agent should help with RC work when asked to answer questions, locate context, reproduce experiments, design a new run, audit a result, or prepare a handoff.

It is documentation-only. It does not add a solver, detector, schema, policy gate, claim surface, or new evidence family.

## 2. Agent Task Modes

An agent should first identify the requested mode.

`content_answer`

Use when the user asks what a paper, result, artifact, or concept means.

Expected behavior:

- cite the relevant local papers or artifacts,
- distinguish theory, implementation, result, interpretation, and claim ceiling,
- state whether the answer is about PDE-RC, PyGRC, or cross-substrate comparison,
- avoid upgrading diagnostic evidence into spark/collapse/identity claims.

`artifact_navigation`

Use when the user asks where something is recorded.

Expected behavior:

- locate the paper, checklist, config, script, output, policy bundle, or promoted seed,
- report exact paths,
- identify whether the artifact is source, runtime output, audit record, retrospective, or policy.

`experiment_design`

Use when the user wants a new run or next step.

Expected behavior:

- require the 27B Minimum Viable Experiment fields,
- declare target phenomenon, substrate, detector surface, retained negative, claim ceiling, useful failure, and downgrade rule before execution,
- avoid changing detectors after seeing results unless the change is versioned as a new experiment,
- prefer mechanism hypotheses over visual plausibility.

`experiment_reproduction`

Use when the user wants to rerun an existing result.

Expected behavior:

- identify the paper/step being reproduced,
- locate the config, runtime script, seeds, grid, envelope, detector flags, policy gates, and expected outputs,
- verify whether CUDA or outside-sandbox execution is required,
- preserve historical outputs and write new outputs under a new run directory,
- compare new results against recorded summaries.

`claim_audit`

Use when the user asks whether a result supports a claim.

Expected behavior:

- apply Paper-25 and Paper-27 claim discipline,
- check retained negatives and counterexamples,
- check whether evidence is diagnostic, candidate, strong candidate, accepted, rejected, or needs rerun,
- downgrade immediately if controls leak, provenance is missing, or detector boundaries shifted.

`handoff`

Use when the user pauses work or asks for continuity.

Expected behavior:

- summarize current status,
- record open blockers,
- list exact next commands or documents,
- distinguish completed evidence from unresolved interpretation.

## 3. Clarification Gate

Before choosing or executing a task mode, inspect the request for missing mandatory fields.

Mandatory fields for execution, reproduction, audit, and experiment design:

- target phenomenon,
- substrate,
- detector surface,
- retained negative or control status,
- claim ceiling.

Mode-dependent behavior:

- For `content_answer` and simple `artifact_navigation`, answer with explicit assumptions when the missing fields do not affect safety or claim boundaries.
- For `experiment_design`, `experiment_reproduction`, `claim_audit`, and long-running execution, list missing fields before proceeding.
- If a missing field would change detector choice, runtime envelope, retained-negative interpretation, or claim ceiling, request clarification or state conservative defaults before execution.
- Never infer detectors, envelopes, or claim ceilings from visual plausibility or historical patterns.

Conservative default:

```text
If the user has not declared a claim ceiling, use diagnostic.
If the user has not declared a detector, do not run; ask or propose a detector as an assumption.
If the user has not declared a retained negative, design one before claim-bearing execution.
```

## 4. Answering Protocol

When answering about RC content:

1. Name the relevant substrate.
2. Name the paper family and step if known.
3. State the evidence class.
4. State the claim ceiling.
5. State what is not shown.
6. Cite paths when possible.

Answer shape:

```text
Short answer:

Evidence basis:

Claim boundary:

Relevant files:

Open risks:
```

Do not:

- say `spark`, `collapse`, `commitment`, `identity`, or `transfer` without substrate and detector context,
- treat a detector event as a formal claim,
- treat a visually plausible geometry as functional geometry,
- suppress negative or leaky controls,
- conflate PyGRC graph-native semantics with PDE-RC continuous-field diagnostics.

### 4.1 Evidence and Inference Labeling

When explaining why a geometry, seed family, detector result, or runtime envelope worked, separate what was measured from what is inferred.

Use four labels:

`measured_outcome`

Telemetry, detector fractions, pass/fail panels, audit statuses, or validated summaries.

`recorded_design_intent`

What the source paper, checklist, prediction record, or handoff says the geometry was meant to do.

`inferred_mechanism`

A mechanism hypothesis that explains the measured outcome using the recorded geometry and runtime behavior.

`unsupported_speculation`

A plausible explanation that has not yet been backed by artifacts, telemetry, or audit records.

Rules:

- Mark sink/source, buffer, routing, absorption, confinement, and transfer explanations as inferred unless local telemetry directly measures them.
- Prefer `bounded flux/readback` over `transfer` unless semantic transfer is explicitly authorized.
- Do not say a positive-lane feature solved control leakage unless the retained-control artifact shows it; positive stability and control stability may be decoupled.
- If citing a line number, use an exact inspected line. Otherwise cite only the file path.
- When a detector stayed fixed, say so explicitly because unchanged detectors are part of the evidence.

### 4.2 Multi-Turn Claim Handling

Users may ask to strengthen or relabel a result across turns. Treat this as a claim-audit request, not as a wording task.

When claim promotion is requested:

1. Re-evaluate the result against the current evidence class.
2. State the missing gates.
3. If gates are unmet, downgrade or preserve the lower claim.
4. Do not upgrade claim language without verified evidence or a new run.

Default:

```text
If in doubt, downgrade and preserve the artifact.
```

## 5. Reproduction Protocol

Before rerunning any experiment, establish:

```text
Paper/step:
Config path:
Runtime script:
Seed list:
Grid:
Steps:
Runtime envelope:
Detector flags:
Claim gates:
Expected output directory:
Historical output being compared:
```

Pre-execution self-audit:

- [ ] Mandatory 27B fields are declared or explicitly scoped out.
- [ ] Detectors are fixed before inspection.
- [ ] Retained negative or control is present when claim-bearing interpretation is expected.
- [ ] Claim ceiling is no stronger than the evidence class.
- [ ] Historical outputs will be preserved.
- [ ] CUDA/outside-sandbox/long-run approval is handled if applicable.

If any box is unchecked, halt, request clarification, or downgrade the scope to navigation/diagnostic analysis.

Execution rules:

- Do not overwrite historical outputs.
- Do not silently change solver, grid, seed, envelope, detector flags, or claim gates.
- If a change is needed, version it as a new step or substep.
- If CUDA is required, say so before requesting or launching long runs.
- If the run is compute-heavy, report expected run count and likely runtime.
- After execution, compare against the recorded result rather than only reporting success/failure.

Stop conditions:

- referenced config or script cannot be found,
- provenance cannot be established,
- runtime envelope is ambiguous,
- required control/holdout is missing,
- the requested run would overwrite historical outputs.

### 5.1 Compute and Timeout Protocol

Before launching long or GPU-heavy work:

- report run count, grid, step count, expected output location, and likely runtime,
- identify whether CUDA or outside-sandbox execution is required,
- request approval when required by the execution environment,
- avoid launching large campaigns when a short probe would answer the mechanism question.

On timeout or partial failure:

1. Preserve partial outputs if they exist.
2. Report exact completed step count if available.
3. Record failure signature from logs.
4. Do not retry with changed parameters unless the rerun is versioned.
5. Downgrade to diagnostic-only analysis if compute budget or environment is insufficient.

## 6. Experiment-Design Protocol

An agent should not jump directly from "interesting idea" to "run simulation."

Minimum pre-run fields:

```text
Target phenomenon:
Substrate:
Authored source:
Runtime envelope:
Detector surface:
Retained negative:
Seeds:
Loading or perturbation scope:
Expected useful failure:
Claim ceiling before run:
Promotion rule:
Downgrade rule:
```

Pre-execution self-audit:

- [ ] Target phenomenon declared.
- [ ] Substrate declared.
- [ ] Runtime envelope declared.
- [ ] Detector surface declared before result inspection.
- [ ] Retained negative/control declared.
- [ ] Claim ceiling declared.
- [ ] Useful failure and downgrade rule declared.

Design rules:

- Use 27B as the default design checklist.
- Keep detector changes separate from source changes.
- Prefer paired positive/control/holdout design.
- Treat failure as boundary data.
- Preserve a run even when it is negative if it clarifies the mechanism.
- If tuning begins to optimize only a detector response, pause and record that boundary.

## 7. Claim-Audit Protocol

When auditing a result, ask:

1. Was the detector declared before the run?
2. Was the substrate declared?
3. Is there a retained negative or control?
4. Did any control leak?
5. Are seeds or replicates sufficient for the claimed level?
6. Are Paper-25 claim gates satisfied?
7. Does the result depend on a changed runtime envelope?
8. Is the evidence family real, placeholder, adapter-only, or absent?
9. Is the claim wording stronger than the evidence class?

Pre-audit self-check:

- [ ] Result artifact is located.
- [ ] Runtime envelope is known.
- [ ] Detector surface is known.
- [ ] Retained negative/control status is known.
- [ ] Claim ceiling is known or downgraded to diagnostic.
- [ ] Missing gates are reported explicitly.

Default audit behavior:

```text
If provenance is incomplete, downgrade.
If controls leak, downgrade.
If detector boundaries moved after inspection, downgrade or version as new experiment.
If evidence is real but bounded, preserve the result and lower the claim.
```

## 8. File and Artifact Handling

Use exact paths.

Prefer local artifacts over memory.

For source/navigation tasks, inspect:

- `experiments/README.md`,
- relevant `experiments/papers/*.md`,
- relevant `experiments/configs/*.json`,
- relevant `experiments/scripts/*.py`,
- relevant `experiments/policies/**`,
- relevant `outputs/**` summaries or manifests.

For code or runtime tasks:

- check the runtime script and CLI flags,
- check whether prior runs used CUDA,
- check whether approval/outside-sandbox execution is required,
- avoid destructive commands,
- preserve dirty worktree changes unless the user explicitly asks otherwise.

## 9. Output Templates

### Content Answer Template

```text
Short answer:

Evidence basis:

Claim boundary:

Relevant files:

Open risks:
```

### Reproduction Report Template

```text
Reproduced step:
Command/runtime:
Output path:
Comparison target:
Result:
Differences:
Claim impact:
```

### Experiment Proposal Template

```text
Target:
Why this is the next mechanism test:
Substrate/envelope:
Positive/control/holdout:
Seeds/runs:
Detector surface:
Expected useful failure:
Promotion/downgrade rule:
Compute estimate:
```

### Audit Finding Template

```text
Finding:
Severity:
Evidence:
Claim impact:
Required fix or downgrade:
```

### Handoff Template

```text
Current status:
Completed artifacts:
Open blockers:
Most recent result:
Next recommended action:
Commands or files to inspect:
Claim boundary:
```

## 10. Agent Safety Rules

Do:

- inspect local context before answering,
- preserve provenance,
- keep claims bounded,
- report uncertainty,
- distinguish result from interpretation,
- prefer explicit paths and commands,
- ask for approval when outside-sandbox or CUDA execution requires it.

Do not:

- overwrite historical outputs,
- invent missing evidence families,
- use Paper-25 as if it generates evidence,
- promote diagnostic PDE signals into formal graph-like semantics,
- hide failed runs,
- change detector/envelope parameters after seeing results without versioning the change,
- collapse a long experimental trace into a single success/failure label.

## 11. Appendix - Optional Session Manifest Example

This appendix is illustrative only. Paper 27C v1.0 does not require a session manifest, `agent_state.json`, validator, or schema.

If a long-running multi-turn session needs continuity, a lightweight session manifest may be useful.

Example `session_manifest.md`:

```text
# Session Manifest

Active experiment:

Current task mode:

Current detector:

Current runtime envelope:

Pending claim ceiling:

Retained negative/control status:

Open blockers:

Last verified artifact:

Most recent output path:

Next intended action:
```

Example `agent_state.json`:

```json
{
  "active_experiment": "EXP-27C-003",
  "current_task_mode": "experiment_reproduction",
  "current_detector": "basin_card_v1",
  "pending_claim_ceiling": "diagnostic",
  "retained_negative_status": "declared_not_yet_run",
  "open_blockers": ["retained_negative_missing"],
  "last_verified_artifact": "experiments/papers/27B-RCExplorersFieldManual.md",
  "session_turns": 12,
  "compute_used": {
    "gpu_runs": 0,
    "long_runs": 0
  },
  "claim_history": [
    {
      "claim": "candidate stable identity-like basin",
      "status": "downgraded_to_diagnostic",
      "reason": "retained negative not yet run"
    }
  ]
}
```

Use rules:

- Use a manifest only when it helps preserve continuity.
- Do not treat the example as a required schema.
- Verify important state against local artifacts before execution, audit, or handoff.
- If the manifest conflicts with local artifacts, trust the artifacts and record the conflict.

## 12. Status

Paper 27C is an operational companion for AI-agent collaboration.

It is documentation-only in v1.0.

If future work needs enforcement, the next step is not to expand claim language. The next step would be a small machine-readable agent task template or runbook checklist that points back to this document.
