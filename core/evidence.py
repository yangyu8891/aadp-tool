"""Evidence-search register: condition taxonomy, reachability and strict verdict.

IMPORTANT (claim discipline): the T-A / T-B taxonomy is an ANALYTICAL VIEW only.
It never counts as an admission decision. The strict verdict always uses the
five prespecified conditions of PROSPECTIVE §2: any one unmet -> do not start.
"""
from __future__ import annotations
from pathlib import Path
import json

from . import admission

FIX = Path(__file__).resolve().parent.parent / 'fixtures'
REGISTER = FIX / 'candidate_register.json'


def load_register():
    return json.loads(REGISTER.read_text(encoding='utf-8'))


def taxonomy(reg):
    return reg.get('condition_taxonomy', {})


def strict_verdict(reg):
    """Strict §2 verdict: a condition is satisfied only if SOME candidate is
    marked exactly SATISFIED. PARTIAL_AT_PROTOCOL_LEVEL does not count."""
    ids = [cid for cid, _ in admission.CONDITIONS]
    per_condition = {}
    for cid in ids:
        states = [c['conditions'][cid]['verdict'] for c in reg['candidates']
                  if cid in c.get('conditions', {})]
        satisfied = [s for s in states if s == 'SATISFIED']
        partial = [s for s in states if s not in ('SATISFIED', 'NOT_SATISFIED')]
        per_condition[cid] = {
            'verdict': 'SATISFIED' if satisfied else 'NOT_SATISFIED',
            'satisfied_count': len(satisfied),
            'non_strict_states_seen': sorted(set(partial)),
            'candidates_evaluated': len(states),
        }
    n = sum(1 for v in per_condition.values() if v['verdict'] == 'SATISFIED')
    return {
        'rule': admission.RULE,
        'per_condition': per_condition,
        'satisfied': n, 'not_satisfied': len(ids) - n, 'total': len(ids),
        'overall': 'STAGE3_ELIGIBLE_FOR_REVIEW' if n == len(ids) else 'STAGE3_NOT_STARTED',
        'disposition': ['实验可进入 §5 设计审查'] if n == len(ids) else admission.DISPOSITION,
        'note': 'PARTIAL_AT_PROTOCOL_LEVEL 不计入满足；分层仅为分析视图',
    }


def reachability(reg):
    t = taxonomy(reg)
    out = {}
    for key, body in t.items():
        if key == 'note':
            continue
        out[key] = {
            'conditions': body.get('conditions', []),
            'meaning': body.get('meaning', ''),
            'public_systems_solvable': body.get('public_systems_solvable'),
            'reason': body.get('reason', ''),
        }
    return out


def candidate_summary(reg, cid=None):
    rows = []
    for c in reg['candidates']:
        if cid and c['id'] != cid:
            continue
        rows.append({
            'id': c['id'], 'name': c['name'], 'layer': c['layer'], 'type': c['type'],
            'source': c['source'], 'overall': c['overall'],
            'conditions': {k: v['verdict'] for k, v in c['conditions'].items()},
            'decisive_gap': c['decisive_gap'],
        })
    return rows


def report(cid=None):
    reg = load_register()
    return {
        'module': 'evidence_search_register',
        'protocol': reg['protocol'],
        'date': reg['date'],
        'scope': reg['scope'],
        'candidates_registered': len(reg['candidates']),
        'archived_candidates_previously_reviewed':
            reg['summary']['archived_candidates_previously_reviewed'],
        'condition_taxonomy_reachability': reachability(reg),
        'strict_verdict': strict_verdict(reg),
        'new_finding': reg['summary']['new_finding'],
        'boundary': reg['summary']['boundary'],
        'candidates': candidate_summary(reg, cid),
        'prohibitions_observed': reg['prohibitions_observed'],
        'governance': '本命令不改写 uncovered_clauses，不翻转 L4，不启动阶段 3',
    }
