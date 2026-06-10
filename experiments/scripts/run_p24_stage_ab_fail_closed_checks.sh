#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="${1:-outputs/p24/S019-p24-stage-ab-failclosed-checks-2026-03-31-r1}"
FIXTURE_ROOT="${OUT_ROOT}/fixtures"
REPORTS_DIR="${OUT_ROOT}/reports"
mkdir -p "${FIXTURE_ROOT}" "${REPORTS_DIR}"

OUT_ROOT="${OUT_ROOT}" python3 - <<'PY'
import json
import os
from pathlib import Path

out = Path(os.environ["OUT_ROOT"])
fix = out / 'fixtures'
fix.mkdir(parents=True, exist_ok=True)

def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))

def load_jsonl(path: Path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]

def write_json(path: Path, payload):
    path.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')

def write_jsonl(path: Path, rows):
    with path.open('w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + '\n')

startup_src = Path('experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json')
reinforcement_src = Path('outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl')

startup_bad = load_json(startup_src)
startup_bad['policy_bundle_hash'] = '0000000000000000000000000000000000000000000000000000000000000000'
write_json(fix / 'startup_bad_hash.json', startup_bad)

startup_missing_expansion = load_json(startup_src)
startup_missing_expansion.pop('expansion_context', None)
write_json(fix / 'startup_missing_expansion_context.json', startup_missing_expansion)
PY

jq -c 'select(.row_id=="s202_cell1_prepare" and .reinforcement_object_kind=="basin_region" and .step==0)' \
  outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl \
  > "${FIXTURE_ROOT}/reinforcement_missing_fields_fixture.jsonl"
if [[ ! -s "${FIXTURE_ROOT}/reinforcement_missing_fields_fixture.jsonl" ]]; then
  echo "Failed to materialize reinforcement_missing_fields_fixture.jsonl" >&2
  exit 1
fi

# Case 1: A pass + B blocked/insufficient from natural row.
python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py \
  --campaign-id p24_stage_ab_failclosed_case1_apass_bnonpass \
  --out-root "${OUT_ROOT}/case1_apass_bnonpass" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_execute_r1 \
  --allow-overwrite

# Case 2: Preflight failure via startup policy-bundle hash mismatch.
python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py \
  --campaign-id p24_stage_ab_failclosed_case2_preflight_mismatch \
  --out-root "${OUT_ROOT}/case2_preflight_mismatch" \
  --startup-packet-path "${FIXTURE_ROOT}/startup_bad_hash.json" \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_prepare \
  --allow-overwrite

# Case 3: Missing upstream fields path from short reinforcement fixture.
python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py \
  --campaign-id p24_stage_ab_failclosed_case3_missing_upstream_fields \
  --out-root "${OUT_ROOT}/case3_missing_upstream_fields" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path "${FIXTURE_ROOT}/reinforcement_missing_fields_fixture.jsonl" \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_prepare \
  --allow-overwrite

# Case 4: Missing expansion context in startup packet.
python3 experiments/scripts/p24_stage_ab_growth_maturation_runner.py \
  --campaign-id p24_stage_ab_failclosed_case4_missing_expansion_context \
  --out-root "${OUT_ROOT}/case4_missing_expansion_context" \
  --startup-packet-path "${FIXTURE_ROOT}/startup_missing_expansion_context.json" \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --reinforcement-rows-path outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_prepare \
  --allow-overwrite

OUT_ROOT="${OUT_ROOT}" python3 - <<'PY'
import json
import os
from pathlib import Path

root = Path(os.environ['OUT_ROOT'])

def stage_map(case_dir: str):
    rows = [json.loads(x) for x in (root / case_dir / 'p24_stage_rows_v1.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    return {str(r.get('stage_id') or ''): r for r in rows}

checks = []
all_pass = True

c1 = stage_map('case1_apass_bnonpass')
c1_ok = (
    c1['A_growth']['stage_status'] == 'pass'
    and c1['B_maturation']['stage_status'] in {'blocked', 'insufficient_evidence'}
)
checks.append({
    'case_id': 'case1_apass_bnonpass',
    'expected': 'A pass + B blocked/insufficient',
    'observed_A': c1['A_growth']['stage_status'],
    'observed_B': c1['B_maturation']['stage_status'],
    'observed_B_reasons': c1['B_maturation'].get('triggered_reason_codes') or [],
    'pass': c1_ok,
})
all_pass = all_pass and c1_ok

c2 = stage_map('case2_preflight_mismatch')
c2_reasons = set(c2['A_growth'].get('triggered_reason_codes') or [])
c2_ok = (
    c2['A_growth']['stage_status'] == 'blocked'
    and c2['B_maturation']['stage_status'] == 'blocked'
    and 'POLICY_BUNDLE_HASH_MISMATCH' in c2_reasons
)
checks.append({
    'case_id': 'case2_preflight_mismatch',
    'expected': 'preflight mismatch blocks both stages',
    'observed_A': c2['A_growth']['stage_status'],
    'observed_B': c2['B_maturation']['stage_status'],
    'observed_A_reasons': c2['A_growth'].get('triggered_reason_codes') or [],
    'pass': c2_ok,
})
all_pass = all_pass and c2_ok

c3 = stage_map('case3_missing_upstream_fields')
c3_reasons = set(c3['A_growth'].get('triggered_reason_codes') or [])
c3_ok = (
    c3['A_growth']['stage_status'] == 'blocked'
    and 'MISSING_REQUIRED_UPSTREAM_FIELDS' in c3_reasons
)
checks.append({
    'case_id': 'case3_missing_upstream_fields',
    'expected': 'A blocked on missing required upstream fields',
    'observed_A': c3['A_growth']['stage_status'],
    'observed_A_reasons': c3['A_growth'].get('triggered_reason_codes') or [],
    'observed_B': c3['B_maturation']['stage_status'],
    'pass': c3_ok,
})
all_pass = all_pass and c3_ok

c4 = stage_map('case4_missing_expansion_context')
c4_reasons = set(c4['A_growth'].get('triggered_reason_codes') or [])
c4_ok = (
    c4['A_growth']['stage_status'] == 'blocked'
    and c4['B_maturation']['stage_status'] == 'blocked'
    and 'STARTUP_EXPANSION_CONTEXT_MISSING' in c4_reasons
)
checks.append({
    'case_id': 'case4_missing_expansion_context',
    'expected': 'startup expansion context missing blocks stages',
    'observed_A': c4['A_growth']['stage_status'],
    'observed_B': c4['B_maturation']['stage_status'],
    'observed_A_reasons': c4['A_growth'].get('triggered_reason_codes') or [],
    'pass': c4_ok,
})
all_pass = all_pass and c4_ok

report = {
    'schema_id': 'p24_stage_ab_fail_closed_checks_v1',
    'campaign_id': 'p24_stage_ab_fail_closed_checks',
    'all_pass': all_pass,
    'rows': checks,
}
report_path = root / 'reports' / 'p24_stage_ab_fail_closed_checks_v1.json'
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
if not all_pass:
    raise SystemExit('Stage-A/B fail-closed checks failed')
print(report_path)
PY

echo "Stage-A/B fail-closed checks completed: ${OUT_ROOT}"
