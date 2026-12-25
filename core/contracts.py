"""Public contract fixture builder (schema reproduction, not decision semantics).

This module rebuilds the 37 contracts used by the archived L1-L3 suite from the
bundled fixtures. It reproduces the documented contract schema only: no decision
logic lives here (that is core/decision.py). Bundling it makes the tool usable
offline, without the research archive.
"""
from __future__ import annotations
from pathlib import Path
import copy, hashlib, json

FIX = Path(__file__).resolve().parent.parent / 'fixtures'


def load_fixtures():
    cases = json.loads((FIX / 'cp102_groups.json').read_text(encoding='utf-8'))
    example = json.loads((FIX / 'example_contract.json').read_text(encoding='utf-8'))
    return cases, example


def objective(kind, controlled=False):
    if kind == 'gap':
        return {'numer': ['0', '-1', '1'], 'denom': ['1', '0', '0'],
                'abs': True, 'floor_zero': False, 'calibration_controlled': controlled}
    return {'numer': ['0', '-1', '1'], 'denom': ['1', '0', '-1'],
            'abs': False, 'floor_zero': True, 'calibration_controlled': controlled}


def make_contract(g, kind='gap', task_id='abs_prespecified_share_gap'):
    obs = {k: {'value': g[k], 'precision': '0.005' if k in ('p', 'd') else '0.0005'}
           for k in ('p', 'd', 'a', 'b')}
    chain = {
        'p': {'source': 'PES Table 6', 'mechanism': 'post-enumeration survey', 'used_in_fit': False},
        'd': {'source': 'modified DA Table 6', 'mechanism': 'administrative demographic estimate', 'used_in_fit': True},
        'a': {'source': 'PES Table 7 male factor', 'mechanism': 'published calibration factor', 'used_in_fit': True},
        'b': {'source': 'PES Table 7 female factor', 'mechanism': 'published calibration factor', 'used_in_fit': True},
    }
    return {
        'case_id': f"cp102_{g['age']}_{g['race']}_{kind}",
        'profile_version': '0.1',
        'task': {'id': task_id, 'declared_target': task_id, 'direction': 'absolute_bound',
                 'tol': '0.01', 'unit': 'share' if kind == 'gap' else 'relative_total_change',
                 'threshold_inclusive': True, 'research_only': True},
        'target_frame': {'scope': '2020 PES adult age x race group',
                         'population_domain': 'PES household population, adult group',
                         'units': 'share', 'as_of': '2020-04-01', 'vintage': '2022-09',
                         'rounding_convention': 'assumed_nearest', 'weights_known': True},
        'observations': obs,
        'constraints': {'ratio_rectangle': True, 'factor_halfplanes': True,
                        'total_preserving_two_group': True, 'declared': []},
        'evidence_chain': chain,
        'assumptions': [],
        'requested_level': 'CERTIFIED_INTERNAL',
        'cost_ledger': {'level': 'COUNT_PROXY', 'claims_economic_saving': False,
                        'preparation': 'not measured', 'per_query': 'not measured',
                        'interpretation': 'not measured', 'elapsed': 'not measured',
                        'person_hours': 'not measured'},
        'inputs_digest': hashlib.sha256(json.dumps(g, sort_keys=True).encode()).hexdigest()[:16],
        'objective': objective(kind),
    }


def build_contract_set():
    """All decide() calls exercised by the archived L1-L3 suite, plus the example."""
    cases, example = load_fixtures()
    items = []
    for g in cases['groups']:
        for kind in ('gap', 'old'):
            items.append((f"L2 {g['age']} {g['race']} {kind}", make_contract(g, kind)))
    base = make_contract(cases['groups'][0], 'gap')
    faults = [
        ('target mismatch', lambda c: c['task'].update(declared_target='other_target')),
        ('scope mismatch', lambda c: c['target_frame'].update(weights_known=False)),
        ('incomplete frame', lambda c: c['target_frame'].update(vintage='')),
        ('incomplete contract', lambda c: c.pop('cost_ledger')),
        ('orphan evidence', lambda c: c['evidence_chain'].update(
            z={'source': 'x', 'mechanism': 'y', 'used_in_fit': False})),
        ('count proxy with saving claim', lambda c: c['cost_ledger'].update(claims_economic_saving=True)),
        ('model conflict', lambda c: c['constraints']['declared'].append(['1', '1', '0.1'])),
        ('missing evidence', lambda c: c['observations'].pop('b')),
        ('missing transport assumption', lambda c: c.update(requested_level='CERTIFIED_TARGET')),
        ('missing alpha control', lambda c: (c.update(requested_level='CERTIFIED_STATISTICAL'),
                                             c['assumptions'].append('transport_conditional_stability'))),
    ]
    for name, mutate in faults:
        c = copy.deepcopy(base)
        mutate(c)
        items.append((f'L1 fault {name}', c))
    c = copy.deepcopy(base)
    c['objective']['calibration_controlled'] = True
    items.append(('L1 calibration-controlled', c))
    c = copy.deepcopy(base)
    c['requested_level'] = 'CERTIFIED_INTERNAL'
    items.append(('L3 internal certificate', c))
    c = copy.deepcopy(base)
    c['requested_level'] = 'CERTIFIED_TARGET'
    c['assumptions'] = ['transport_conditional_stability', 'support_upper_verified']
    items.append(('L3 target certificate', c))
    c = copy.deepcopy(base)
    c['requested_level'] = 'CERTIFIED_STATISTICAL'
    c['assumptions'] = ['transport_conditional_stability', 'independent_iid_calibration',
                        'prespecified_candidate_menu', 'alpha_control']
    items.append(('L3 statistical certificate', c))
    c = copy.deepcopy(base)
    c['task']['research_only'] = True
    items.append(('L3 research-only label', c))
    c = copy.deepcopy(base)
    c['constraints']['declared'].append(['1', '1', '0.1'])
    items.append(('L3 refusal invalidates output', c))
    items.append(('CLI example contract', copy.deepcopy(example)))
    return items
