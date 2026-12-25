"""Second implementation candidate for AADP v0.1 decision semantics (L4 evidence).

Independence boundary (explicit, for review):
  - Does NOT import aadp, test_conformance, fractions, decimal or any third party.
  - Rational arithmetic is a self-written integer-pair class Q (gcd-normalised),
    not fractions.Fraction.
  - 2x2 line intersections are solved by Gaussian elimination on an augmented
    matrix, NOT by the Cramer/determinant formula used by the reference.
  - Feasibility is checked in a different, sorted constraint order; vertices are
    collected through a different code path.
  - Objective evaluation is organised as a coefficient/variable pairing loop.

NOT independent (by contract, required for mutual recognition):
  - Decision record field names, refusal state names and detail strings,
    certificate levels, gate order semantics, contract_digest algorithm,
    and the half-plane / objective semantics of SPEC v0.1. These are the
    conformance contract itself; changing them would not be "an implementation
    of AADP v0.1", it would be a different specification.

Status: CANDIDATE. L4.claimed must not be flipped by this file alone; that is
an adoption decision under MUST-31/MUST-32 (see ../推进报告_v0.3.md).
"""
from __future__ import annotations
from math import gcd
from itertools import combinations
from pathlib import Path
import argparse, hashlib, json, sys

VERSION = '0.1'


class Refusal(Exception):
    def __init__(self, state, detail=''):
        self.state, self.detail = state, detail
        super().__init__(state + (': ' + detail if detail else ''))


class Q:
    """Exact rational as a normalised (numerator, denominator) integer pair."""
    __slots__ = ('n', 'd')

    def __init__(self, n, d=1):
        if d == 0:
            raise ZeroDivisionError('denominator 0')
        if d < 0:
            n, d = -n, -d
        g = gcd(abs(n), d) or 1
        self.n, self.d = n // g, d // g

    def __add__(self, o):
        o = asq(o)
        return Q(self.n * o.d + o.n * self.d, self.d * o.d)

    __radd__ = __add__

    def __neg__(self):
        return Q(-self.n, self.d)

    def __sub__(self, o):
        return self + (-asq(o))

    def __rsub__(self, o):
        return asq(o) + (-self)

    def __mul__(self, o):
        o = asq(o)
        return Q(self.n * o.n, self.d * o.d)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = asq(o)
        return Q(self.n * o.d, self.d * o.n)

    def __abs__(self):
        return Q(abs(self.n), self.d)

    def __eq__(self, o):
        o = asq(o)
        return self.n == o.n and self.d == o.d

    def __ne__(self, o):
        return not self.__eq__(o)

    def __lt__(self, o):
        o = asq(o)
        return self.n * o.d < o.n * self.d

    def __le__(self, o):
        o = asq(o)
        return self.n * o.d <= o.n * self.d

    def __gt__(self, o):
        return not self.__le__(o)

    def __ge__(self, o):
        return not self.__lt__(o)

    def __hash__(self):
        return hash((self.n, self.d))

    def __str__(self):
        return str(self.n) if self.d == 1 else f'{self.n}/{self.d}'

    __repr__ = __str__


ZERO, ONE = Q(0), Q(1)


def asq(x):
    if isinstance(x, Q):
        return x
    s = str(x).strip()
    sign = 1
    if s.startswith('-'):
        sign, s = -1, s[1:]
    elif s.startswith('+'):
        s = s[1:]
    if '.' in s:
        whole, frac = s.split('.', 1)
        n, d = int((whole or '0') + frac), 10 ** len(frac)
    else:
        n, d = int(s or '0'), 1
    return Q(sign * n, d)


def ratio_over_one(r):
    return r / (ONE + r)


def closed_interval(value, half):
    v, h = asq(value), asq(half)
    if h <= ZERO:
        raise Refusal('REFUSED_INCOMPLETE', 'nonpositive precision')
    return v - h, v + h


# ---- half-plane assembly -------------------------------------------------
def build_halfplanes(c):
    obs, con = c['observations'], c['constraints']
    H = []
    if con.get('ratio_rectangle'):
        for key, axis in (('p', 's'), ('d', 't')):
            entry = obs.get(key)
            if not entry or 'value' not in entry or 'precision' not in entry:
                raise Refusal('MISSING_EVIDENCE', 'ratio field ' + key)
            lo, hi = closed_interval(entry['value'], entry['precision'])
            if lo <= ZERO:
                raise Refusal('REFUSED_INCOMPLETE', 'nonpositive ratio')
            a, b = ratio_over_one(lo), ratio_over_one(hi)
            if axis == 's':
                H += [(ONE, ZERO, b), (-ONE, ZERO, -a)]
            else:
                H += [(ZERO, ONE, b), (ZERO, -ONE, -a)]
    if con.get('factor_halfplanes'):
        A, B = obs.get('a'), obs.get('b')
        if not A or not B:
            raise Refusal('MISSING_EVIDENCE', 'factor field')
        al, au = closed_interval(A['value'], A['precision'])
        bl, bu = closed_interval(B['value'], B['precision'])
        if al <= ZERO or bl <= ZERO:
            raise Refusal('REFUSED_INCOMPLETE', 'nonpositive factor')
        H += [(al, -ONE, ZERO), (-au, ONE, ZERO),
              (-bl, ONE, ONE - bl), (bu, -ONE, bu - ONE)]
    for row in con.get('declared', []):
        H.append(tuple(asq(x) for x in row))
    if not H:
        raise Refusal('REFUSED_INCOMPLETE', 'no constraints declared')
    return H


def intersect_by_elimination(l1, l2):
    """Solve a*s+b*t=c and d*s+e*t=f by 2x2 Gaussian elimination.

    Returns (s, t) or None for degenerate/parallel pairs. Deliberately a
    different algorithm from the reference's determinant formula.
    """
    a, b, cc = l1
    d, e, ff = l2
    if a == ZERO:
        if b == ZERO or d == ZERO:
            return None
        t = cc / b
        s = (ff - e * t) / d
        return s, t
    factor = d / a
    e2 = e - factor * b
    if e2 == ZERO:
        return None
    f2 = ff - factor * cc
    t = f2 / e2
    s = (cc - b * t) / a
    return s, t


def feasible_vertices(H):
    ordered = sorted(H, key=lambda h: (str(h[0]), str(h[1]), str(h[2])))
    found = set()
    for l1, l2 in combinations(H, 2):
        pt = intersect_by_elimination(l1, l2)
        if pt is None:
            continue
        s, t = pt
        if all(A * s + B * t <= C for A, B, C in ordered):
            found.add((s, t))
    return sorted(found)


def evaluate_objective(obj, s, t):
    num_c = [asq(x) for x in obj['numer']]
    den_c = [asq(x) for x in obj.get('denom', ['1', '0', '0'])]
    num, den = Q(0), Q(0)
    for coef, var in zip(num_c, (ONE, s, t)):
        num = num + coef * var
    for coef, var in zip(den_c, (ONE, s, t)):
        den = den + coef * var
    if den <= ZERO:
        raise Refusal('MODEL_CONFLICT', 'nonpositive fractional denominator')
    v = num / den
    if obj.get('floor_zero') and v < ZERO:
        v = ZERO
    if obj.get('abs'):
        v = abs(v)
    return v


# ---- gates ---------------------------------------------------------------
def check_contract_shape(c):
    for k in ('profile_version', 'task', 'target_frame', 'observations',
              'constraints', 'evidence_chain', 'assumptions', 'cost_ledger',
              'inputs_digest'):
        if k not in c:
            raise Refusal('REFUSED_INCOMPLETE', 'missing ' + k)
    if str(c['profile_version']) != VERSION:
        raise Refusal('REFUSED_INCOMPLETE', 'profile version mismatch')
    for k in ('id', 'direction', 'tol', 'unit', 'declared_target'):
        if k not in c['task']:
            raise Refusal('REFUSED_INCOMPLETE', 'task.' + k)
    if 'objective' not in c:
        raise Refusal('REFUSED_INCOMPLETE', 'objective')
    cl = c['cost_ledger']
    if 'level' not in cl or cl['level'] not in ('MEASURED', 'COUNT_PROXY'):
        raise Refusal('REFUSED_INCOMPLETE', 'cost_ledger.level')
    if cl['level'] == 'COUNT_PROXY' and cl.get('claims_economic_saving'):
        raise Refusal('REFUSED_INCOMPLETE', 'COUNT_PROXY cannot claim economic saving')


def check_gates(c):
    t, tf, ec = c['task'], c['target_frame'], c.get('evidence_chain', {})
    if t.get('declared_target') != t.get('id'):
        raise Refusal('REFUSED_TARGET_MISMATCH', 'declared target != task id')
    if not all(tf.get(k) for k in ('scope', 'population_domain', 'units',
                                   'as_of', 'vintage', 'rounding_convention')):
        raise Refusal('REFUSED_SCOPE_MISMATCH', 'incomplete target frame')
    if not tf.get('weights_known'):
        raise Refusal('REFUSED_SCOPE_MISMATCH', 'target weights not declared known')
    need = {
        'CERTIFIED_TARGET': ['transport_conditional_stability'],
        'CERTIFIED_STATISTICAL': ['transport_conditional_stability',
                                  'independent_iid_calibration',
                                  'prespecified_candidate_menu'],
    }
    level = c.get('requested_level', 'CERTIFIED_INTERNAL')
    for a in need.get(level, []):
        if a not in c.get('assumptions', []):
            raise Refusal('REFUSED_MISSING_ASSUMPTION', a)
    obs, con = c.get('observations', {}), c.get('constraints', {})
    required = set()
    if con.get('ratio_rectangle'):
        required |= {'p', 'd'}
    if con.get('factor_halfplanes'):
        required |= {'a', 'b'}
    for key, meta in ec.items():
        if key not in required and key not in obs:
            raise Refusal('REFUSED_INCOMPLETE', 'orphan evidence entry ' + key)
        if not all(k in meta for k in ('source', 'mechanism', 'used_in_fit')):
            raise Refusal('REFUSED_INCOMPLETE', 'incomplete chain ' + key)
    for key in sorted(required):
        if key not in obs:
            raise Refusal('MISSING_EVIDENCE', 'declared required field ' + key)


def attach_manifest(rec, c):
    state = str(rec['state'])
    default_valid = (state not in ('MODEL_CONFLICT', 'MISSING_EVIDENCE')
                     and not state.startswith('REFUSED'))
    rec['run_manifest'] = {
        'status': 'COMPLETE', 'profile_version': VERSION,
        'cost_level': c.get('cost_ledger', {}).get('level'),
        'economic_saving_claimed': c.get('cost_ledger', {}).get('claims_economic_saving', False),
        'output_valid': rec.get('output_valid', default_valid),
    }
    return rec


def decide(c):
    raw = json.dumps(c, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    digest = hashlib.sha256(raw.encode('utf-8')).hexdigest()
    rec = {'profile_version': VERSION, 'case_id': c.get('case_id'),
           'inputs_digest': c.get('inputs_digest'), 'contract_digest': digest}
    try:
        check_contract_shape(c)
        check_gates(c)
        obj = c['objective']
        if obj.get('calibration_controlled'):
            rec.update(state='IMPLEMENTATION_CHECK',
                       independent_certification='NOT_EVALUATED',
                       reason='quantity determined by an imposed calibration constraint',
                       certificate_level=None)
            return attach_manifest(rec, c)
        H = build_halfplanes(c)
        V = feasible_vertices(H)
        if not V:
            raise Refusal('MODEL_CONFLICT', 'empty feasible set')
        vals = [evaluate_objective(obj, s, t) for s, t in V]
        lo, hi = min(vals), max(vals)
        tol = asq(c['task']['tol'])
        state = 'CERTIFIED' if hi <= tol else 'REJECTED' if lo > tol else 'UNRESOLVED'
        level = None
        if state == 'CERTIFIED':
            requested = c.get('requested_level', 'CERTIFIED_INTERNAL')
            if requested == 'CERTIFIED_INTERNAL':
                level = 'CERTIFIED_INTERNAL'
            elif requested == 'CERTIFIED_TARGET':
                level = ('CERTIFIED_TARGET'
                         if 'support_upper_verified' in c.get('assumptions', []) else None)
                if level is None:
                    raise Refusal('REFUSED_MISSING_ASSUMPTION', 'support_upper_verified')
            elif requested == 'CERTIFIED_STATISTICAL':
                if 'alpha_control' not in c.get('assumptions', []):
                    raise Refusal('REFUSED_MISSING_ASSUMPTION', 'alpha_control')
                level = 'CERTIFIED_STATISTICAL'
        rec.update(
            state=state, certificate_level=level,
            sharp_bounds={'lo': str(lo), 'hi': str(hi)},
            vertices=len(V), tolerance=str(tol),
            minimal_sufficient_bound='sharp upper over declared feasible set',
            assumptions_declared=list(c.get('assumptions', [])),
            failure_modes=['assumption change', 'vintage/benchmark change',
                           'target weight change'],
            research_only=bool(c['task'].get('research_only')),
            independent_certification='NOT_EVALUATED',
        )
        if level is None and state == 'CERTIFIED':
            rec['note'] = 'certificate withheld: level unattained'
        return attach_manifest(rec, c)
    except Refusal as e:
        rec.update(state=e.state, detail=e.detail, certificate_level=None,
                   output_valid=False)
        return attach_manifest(rec, c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('contract')
    ap.add_argument('-o', '--out')
    args = ap.parse_args()
    c = json.loads(Path(args.contract).read_text(encoding='utf-8'))
    r = decide(c)
    text = json.dumps(r, indent=2, sort_keys=True, ensure_ascii=False) + '\n'
    if args.out:
        Path(args.out).write_text(text, encoding='utf-8')
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main()
