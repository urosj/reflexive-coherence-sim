# Paper-21C: v21 Operator Delta Notes (Compatibility Wave)

Date: 2026-03-09

Scope:
- `v21` is explore-only and remains non-promoting.
- Paper-20 historical artifacts stay immutable.
- Paper-20 scripts are reused as compatibility consumers while the Section-1 contract gate passes.

## Operator Entry Points

1. Preferred for new `v21` readback packets:
- `experiments/scripts/run_v21_readback_persistence_controls.py`

2. Legacy-compatible entrypoint retained:
- `experiments/scripts/run_v19_readback_persistence_controls.py`
- Allowed for `v21` only with explicit `--sim-script simulations/active/simulation-v21-cuda.py`.

Wrapper policy (explicit):
- use `run_v21_*` for new work by default,
- keep legacy `run_v19_*` only for compatibility or historical workflows,
- provenance fields (`sim_family`, `sim_script`, `sim_script_name`) are authoritative, not wrapper filename.

3. Perturb tranche compatibility:
- `experiments/scripts/v20_section6c_perturb_tranche.py` is parameterized via `--sim-script`.

## Documentation Boundary

1. Historical Paper-20 docs/logs stay historical.
2. `v21` operational deltas are tracked in Paper-21 docs (`21A`, `21B`, `21C`, `21D`) instead of rewriting old Paper-20 narrative.

## Compatibility Caveat (Known, Intentional)

The current contract allows:
- `dt_source_kind_allowed = ["hook_stream", "hook_stream_from_run_log"]`

Reason:
- backward-compatibility tolerance during migration.

Planned tightening (future contract revision):
- once mixed legacy surfaces are fully retired, narrow to authoritative `hook_stream` only.

## Level-B Operational Definition (S14 Scaffold)

Level-B effective split behavior is defined (explore-only, non-Level-C) as:
- persistent two-side routeb informativeness under timeshift falsification,
- local window-stability support,
- identity-mediated support signals,
- and explicit fail-closed rejection of front-instability-only cases.

Boundary:
- this is phenomenology-level Level-B only,
- no formal spark/basin-birth/attractor-count certification is implied.

## Section-6 Hardening Delta (S14C)

Policy update:
- Level-B report gate policy id advanced from:
  - `v21_section6_levelb_split_report_gate_v1`
  - to `v21_section6_levelb_split_report_gate_v2`

Rationale:
- tighten fail-closed behavior for config corruption beyond schema-id mismatch only,
- make config identity hash explicitly canonicalized (stable across whitespace/key-order changes),
- enforce provenance/scope parity across JSON and markdown report surfaces.

Hardening specifics:
- config validation is now closed-schema:
  - required keys only,
  - unexpected keys rejected,
  - required types enforced,
  - threshold ranges validated (`front_instability_proxy_active_step_fraction_threshold` in `[0,1]`).
- markdown now echoes:
  - config id + identity hash basis/hash,
  - interpretation scope (`level`, `target`, `non_promotion`),
  - explicit `front_instability_only` criterion state.
- verdict wording now includes operational label:
  - `effective_split_behavior_status = criteria_met_effective_split_behavior | criteria_not_met_effective_split_behavior`.
