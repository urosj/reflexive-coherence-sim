# Contributing

This repository is a research workspace for Reflexive Coherence simulation,
evidence, and methodology. Contributions are welcome when they preserve enough
context for later readers to understand what changed, what was validated, and
what remains bounded or unresolved.

## Short Version

Small typo fixes, broken links, formatting cleanup, and metadata fixes can go
directly to the affected file.

Use an explicit experiment or evidence record when a contribution:

- changes simulator behavior, runtime defaults, or detector semantics;
- changes claim language or interpretation rules;
- adds a new experiment runner, policy, schema, or evidence artifact;
- reinterprets older results through a newer paper family;
- promotes an exploratory result into a reusable class or public guide;
- changes how retained negatives, controls, or archive evidence should be read.

## Contribution Flow

For substantive work, preserve this movement:

```text
question -> implementation or run -> validation -> interpretation -> bounded claim
```

- `question` states what is being tested or clarified.
- `implementation or run` makes the change concrete.
- `validation` records the command, test, comparator, or audit used.
- `interpretation` separates measured outcome, recorded design intent,
  inferred mechanism, and unsupported speculation.
- `bounded claim` states what the result does and does not license.

## Where Contributions Belong

- `simulations/active/`: maintained simulator lanes.
- `simulations/legacy/`: historical simulator lanes kept for provenance.
- `simulations/helpers/`: shared runtime support.
- `experiments/papers/`: paper, checklist, guide, handoff, and run-log docs.
- `experiments/scripts/`: experiment runners, analyzers, and audit tooling.
- `experiments/configs/`: retained config and summary artifacts.
- `experiments/results/`: retained evidence/archive artifacts.
- `papers/`: contextual theory-paper copies; important theory updates should be made first in `urosj/geometric-reflexive-coherence`.
- `rc/` and `run_simulation.py`: earlier V1 package and utilities.

## Claim Discipline

Keep claim strength explicit. In particular:

- local concentration is not identity by itself;
- stable PDE geometry is not PyGRC-equivalent semantic transfer;
- flux-curvature alignment is not subjective experience;
- geometric aftereffect is not cognitive or semantic learning;
- v23 scalar-pair feedback does not rewrite frozen v22 evidence;
- adaptive voxel success does not prove broad fixed-dx failure or final-runtime status.

When using stronger terms such as `identity`, `spark`, `collapse`, `learning`,
`agency`, `reproduction`, or `experience`, cite the relevant gate or state why
the term is only historical, diagnostic, or explicitly non-promoting.

## Validation Expectations

For documentation-only changes, check local links and scan for accidental
absolute user paths.

For Python/runtime changes, run focused tests for the affected layer. Examples:

```sh
python -m pytest -q tests/test_imports.py tests/test_events.py tests/test_field.py tests/test_pde.py
python -m pytest -q tests/test_simulation_voxel_v8.py
```

For experiment-runner or policy changes, run the smallest contract tests that
cover the changed runner, schema, or policy. If a full CUDA or historical run is
not practical, say exactly what remains unverified.

## Pull Requests

A substantive pull request should include:

- the stable file edits;
- the experiment/config/result artifacts needed to audit the change;
- validation notes, including commands run;
- explicit claim limits;
- unresolved blockers or follow-up work.

Direct pull requests to stable files are fine for small, obvious corrections.
