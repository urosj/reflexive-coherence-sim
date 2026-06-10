#!/usr/bin/env bash
set -euo pipefail

OUT_ROOT="outputs/p24/S010-p24-stage-cd-failclosed-checks-2026-03-31-r1"
FIX_DIR="${OUT_ROOT}/fixtures"
mkdir -p "${FIX_DIR}"

# Build ambiguity fixture for C-insufficient path.
python - <<'PY'
import json
from pathlib import Path

def load_jsonl(path: Path):
    return [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]

def write_jsonl(path: Path, rows):
    with path.open('w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + '\n')

tax_src = Path('outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl')
prim_src = Path('outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl')
out = Path('outputs/p24/S010-p24-stage-cd-failclosed-checks-2026-03-31-r1/fixtures')
out.mkdir(parents=True, exist_ok=True)

tax = [dict(r) for r in load_jsonl(tax_src) if r.get('row_id') == 's202_cell1_prepare']
prim = [dict(r) for r in load_jsonl(prim_src) if r.get('row_id') == 's202_cell1_prepare']
for r in tax:
    if int(r.get('step', -1)) == 139:
        r['taxonomy_shape_class'] = 'unknown'

write_jsonl(out / 'tax_c_insufficient_fixture.jsonl', tax)
write_jsonl(out / 'prim_c_insufficient_fixture.jsonl', prim)
PY

# Case 1: C pass + D blocked (forced no-rule-match)
python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py \
  --campaign-id p24_stage_cd_failclosed_case1_cpass_dblocked \
  --out-root "${OUT_ROOT}/case1_cpass_dblocked" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --activation-evidence-rows-path outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_execute_r1 \
  --test-force-d-no-match \
  --allow-overwrite

# Case 2: C insufficient + D blocked (dependency block)
python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py \
  --campaign-id p24_stage_cd_failclosed_case2_cinsufficient_dblocked \
  --out-root "${OUT_ROOT}/case2_cinsufficient_dblocked" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --taxonomy-rows-path "${FIX_DIR}/tax_c_insufficient_fixture.jsonl" \
  --primitive-rows-path "${FIX_DIR}/prim_c_insufficient_fixture.jsonl" \
  --activation-evidence-rows-path outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_prepare \
  --allow-overwrite

# Case 3: Preflight startup mismatch (activation schema-id mismatch)
python3 experiments/scripts/p24_stage_cd_differentiation_bifurcation_runner.py \
  --campaign-id p24_stage_cd_failclosed_case3_preflight_mismatch \
  --out-root "${OUT_ROOT}/case3_preflight_mismatch" \
  --startup-packet-path experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json \
  --taxonomy-rows-path outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl \
  --primitive-rows-path outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl \
  --activation-evidence-rows-path outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json \
  --activation-evidence-schema-id p22_j7_conservation_observer_closure_rows_v9_wrong \
  --reinforcement-regime-summary-path outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json \
  --row-id s202_cell1_prepare \
  --allow-overwrite

python - <<'PY'
import json
from pathlib import Path

root = Path('outputs/p24/S010-p24-stage-cd-failclosed-checks-2026-03-31-r1')

def stages(path: Path):
    rows = [json.loads(l) for l in (path / 'p24_stage_rows_v1.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    return {r['stage_id']: r for r in rows}

# Case 1 assertions
s1 = stages(root / 'case1_cpass_dblocked')
assert s1['C_differentiation']['stage_status'] == 'pass', s1
assert s1['D_bifurcation_activation']['stage_status'] == 'blocked', s1
assert 'NO_STAGE_RULE_MATCH' in s1['D_bifurcation_activation']['triggered_reason_codes'], s1

# Case 2 assertions
s2 = stages(root / 'case2_cinsufficient_dblocked')
assert s2['C_differentiation']['stage_status'] == 'insufficient_evidence', s2
assert 'C_TOPOLOGY_AMBIGUOUS' in s2['C_differentiation']['triggered_reason_codes'], s2
assert s2['D_bifurcation_activation']['stage_status'] == 'blocked', s2
assert 'BLOCKED_BY_C_DIFFERENTIATION_INSUFFICIENT_EVIDENCE' in s2['D_bifurcation_activation']['triggered_reason_codes'], s2

# Case 3 assertions
s3 = stages(root / 'case3_preflight_mismatch')
assert s3['C_differentiation']['stage_status'] == 'blocked', s3
assert s3['D_bifurcation_activation']['stage_status'] == 'blocked', s3
assert 'ACTIVATION_EVIDENCE_SCHEMA_ID_MISMATCH' in s3['C_differentiation']['triggered_reason_codes'], s3

report = {
    'schema_id': 'p24_stage_cd_fail_closed_checks_v1',
    'root': str(root),
    'cases': {
        'case1_cpass_dblocked': {'pass': True},
        'case2_cinsufficient_dblocked': {'pass': True},
        'case3_preflight_mismatch': {'pass': True},
    },
    'all_pass': True,
}
(root / 'reports').mkdir(parents=True, exist_ok=True)
(root / 'reports' / 'p24_stage_cd_fail_closed_checks_v1.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(root / 'reports' / 'p24_stage_cd_fail_closed_checks_v1.json')
PY

echo "Fail-closed checks completed: ${OUT_ROOT}"
