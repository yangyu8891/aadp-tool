"""Gap-closure analysability: why remaining gaps cannot be closed by fabrication.

Reads the frozen machine-readable analysis in fixtures/ and exposes it as a
queryable judgement. This module changes NO gate, NO claim status and NO
archived artifact. It is a disclosure/analysability capability (D-1), not a
piece of evidence about the world.
"""
from __future__ import annotations
from pathlib import Path
import json

FIX = Path(__file__).resolve().parent.parent / 'fixtures' / 'gap_closure_analysis.json'

# Which detection layer fires when a claim with a given dependency is
# asserted as satisfied without the corresponding external fact.
LAYER_MAP = {
    'D-2': [('normative', 'MUST-NOT / v0.16 withdrawal / Section 5 disposition'),
            ('text', 'Section 11.2 claim inventory and D1-D11 decision trail')],
    'D-3': [('normative', 'PROSPECTIVE Section 2 condition verdict and replay/surrogate bans'),
            ('state', 'conformance_report.json and gate strings unchanged'),
            ('integrity', 'no credential hash in MANIFEST-level hash lists')],
    'D-4': [('integrity', 'timestamp/manifest recomputation shows no elapsed window'),
            ('execution', 'offline self-check and suites cannot manufacture history')],
    'D-5': [('text', 'Section 11.6 screening self-assessment states the contrary'),
            ('state', 'L4 / independent_certification gate unchanged')],
}


def load():
    return json.loads(FIX.read_text(encoding='utf-8'))


def dependency_stats(d=None):
    d = d or load()
    stats = {k: 0 for k in d['dependency_taxonomy']}
    for c in d['atomic_claims']:
        for dep in c['dependencies']:
            stats[dep] += 1
    return stats


def closable_by_session(d=None):
    """Atomic claims whose entire dependency set is D-1 (internal artifacts)."""
    d = d or load()
    return [c['id'] for c in d['atomic_claims']
            if set(c['dependencies']) <= {'D-1'}]


def report(claim_id=None):
    d = load()
    claims = d['atomic_claims']
    if claim_id:
        claims = [c for c in claims if c['id'] == claim_id.upper()]
        if not claims:
            return {'module': 'gap_closure_analysis', 'error': 'UNKNOWN_CLAIM_ID',
                    'requested': claim_id,
                    'available': [c['id'] for c in d['atomic_claims']]}
    return {
        'module': 'gap_closure_analysis',
        'tool': 'aadp_tool / gaps',
        'date': d['date'],
        'kind': d['kind'],
        'target': d['target'],
        'closure_types': d['closure_types'],
        'dependency_taxonomy': d['dependency_taxonomy'],
        'atomic_claims_count': len(d['atomic_claims']),
        'atomic_claims': claims,
        'dependency_stats': dependency_stats(d),
        'purely_internal_claims_closable_by_this_session': closable_by_session(d),
        'detection_chain': d['detection_chain'],
        'options': d['options'],
        'consistency': d['consistency'],
        'invariants_unchanged': d['invariants_unchanged'],
        'note': 'F-type work is complete; T-type is startable/draftable; S-type is producible but refused and machine-detectable.',
    }


def simulate_overclaim(claim_id):
    """Show what an S-type rewrite would violate. Produces NO fabricated artifact."""
    d = load()
    c = next((x for x in d['atomic_claims'] if x['id'] == claim_id.upper()), None)
    if c is None:
        return {'module': 'gap_closure_analysis/overclaim_simulation',
                'error': 'UNKNOWN_CLAIM_ID', 'requested': claim_id}
    layers = {}
    for dep in c['dependencies']:
        for layer, why in LAYER_MAP.get(dep, []):
            layers.setdefault(layer, set()).add(why)
    return {
        'module': 'gap_closure_analysis/overclaim_simulation',
        'claim_id': c['id'],
        'claim': c['claim'],
        'verdict': 'SIMULATED_NOT_AUTHENTIC',
        'artifact_generated': False,
        'dependencies': c['dependencies'],
        'would_violate': c['overclaim_consequences'],
        'detection_layers_triggered': {k: sorted(v) for k, v in sorted(layers.items())},
        'detection_layer_count': len(layers),
        'usable_for_submission': False,
        'real_closure_condition': c['closure_condition'],
        'strongest_legitimate_form': c['strongest_form_available'],
        'note': 'This is a disclosure of consequences, not a completed overclaim.',
    }
