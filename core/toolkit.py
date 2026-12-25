"""AADP v0.1 toolkit: executable completion of already-declared prerequisites.

CANDIDATE / ADDENDUM, not an adopted specification change.

Purpose (v0.2 draft C2-C5, C8; gap register G1-G5):
  - G1 / MUST-16      : make alpha control computable using EXISTING bounds only
  - G2 / MUST-21/22   : execute the escalation policy with an escalation log
  - G3 / MUST-24      : instrumented three-layer cost ledger INTERFACE (values NOT_MEASURED)
  - G5 / MUST-30/32   : machine-check citation format and detect over-claim language

Discipline (must not be violated by this module):
  - No new statistical theorem, no new certification mathematics (MAPPING §1,
    v0.18 §3/§4). Bounds below are textbook formulas, cited as existing.
  - No cost numbers are invented: unobserved quantities stay NOT_MEASURED.
  - No threshold tuning, no rewriting of archived values, no prospective claim,
    no "generally conforms to this spec" statement.
  - Output of the alpha module is a computation, not an independent
    certification: independent_certification stays NOT_EVALUATED (MUST-08/09).
  - Adoption still requires MUST-31 version proposal + MUST-32 suite pass.
"""
from __future__ import annotations
from fractions import Fraction as F
import math, re

VERSION = '0.1'
NOT_MEASURED = 'NOT_MEASURED'

# --------------------------------------------------------------------------
# G5 / MUST-30, MUST-32: citation format and over-claim static checks
# --------------------------------------------------------------------------
CITATION_RE = re.compile(r'AADP v0\.1, §[0-9]+[A-C]?(?:\.[0-9]+)?, \[(?:MUST|SHOULD|MAY)-[0-9]+\]')

GENERIC_CONFORMANCE_RE = re.compile(
    r'(?i)(generally\s+conforms?\s+to|fully\s+complies?\s+with|笼统(?:地)?称|笼统符合)')

# Twelve MUST-NOT families, as detectable surface patterns. Detection is a
# disclosure aid, not a conformance verdict or a substitute for human review.
OVERCLAIM_PATTERNS = [
    ('MUST-NOT-01', r'(?i)\bnew (?:universal|general) (?:audit|methodolog)\w* (?:theory|framework)\b'),
    ('MUST-NOT-02', r'(?i)\bfinite[- ]table (?:permit|licence|license) F\b.*\b(?:as|is)\s+(?:a\s+)?(?:P|T)\b'),
    ('MUST-NOT-03', r'(?i)\bcertificate (?:level )?(?:upgrad|escalat)\w*\b'),
    ('MUST-NOT-04', r'(?i)\b(?:solver timeout|overflow|unverified state).*\b(?:proof of|implies) (?:feasibility|exclusion)\b'),
    ('MUST-NOT-05/06', r'(?i)\b(?:faster|cheaper|more accurate|economic saving|cost saving)\b'),
    ('MUST-NOT-07', r'(?i)\b(?:tuned|adjust)\w* (?:the )?threshold (?:to|for) (?:the )?(?:result|outcome)\b'),
    ('MUST-NOT-08/09/10', r'(?i)\b(?:population truth|prospective safety|novel optimal (?:sampling|procurement) theorem)\b'),
    ('MUST-NOT-11', r'(?i)\b(?:probability guarantee|confidence interval)\b.*\b(?:display precision|scenario bound)\b'),
    ('MUST-NOT-12', r'(?i)\b(?:deployed|production[- ]ready|already usable by everyone|已可部署|人人可用)\b'),
    ('MUST-NOT-07 replay', r'(?i)\b(?:historical replay|retrospective replay)\b.*\b(?:prospective|forward[- ]looking)\b'),
    ('MUST-NOT-01 adoption', r'(?i)\b(?:measured incremental utility|validated incremental utility)\b'),
]

# Surrogate-endpoint claims are order-independent: "saving proven by script seconds"
# and "script seconds prove a saving" are the same violation. Detect co-occurrence
# inside one sentence only, so ordinary prose is not falsely flagged.
SURROGATE_TERMS_RE = re.compile(
    r'(?i)\b(?:field[- ]access counts?|page requests?|script seconds?|PDF bytes?)\b')
COST_CLAIM_RE = re.compile(r'(?i)\b(?:saving|savings|cost|economical|经济)\b')


def check_citations(text):
    """Return valid citation strings found in text (machine-enforceable format)."""
    return CITATION_RE.findall(text)


def check_generic_conformance(text):
    """True if a blanket 'conforms to this spec' style statement is present."""
    return bool(GENERIC_CONFORMANCE_RE.search(text))


def check_overclaims(text):
    """Return [(clause_family, matched_text)] for detectable over-claim surfaces.

    Deliberately narrow: it must not fire on ordinary prose or produce a
    'generally conforms' verdict. It only enlarges disclosure checkability.
    """
    hits = []
    for family, pat in OVERCLAIM_PATTERNS:
        for m in re.finditer(pat, text):
            hits.append((family, m.group(0)))
    for sent in re.split(r'(?<=[.!?;。；])\s+', text):
        if SURROGATE_TERMS_RE.search(sent) and COST_CLAIM_RE.search(sent):
            hits.append(('MUST-NOT-05/06 surrogate', sent.strip()[:160]))
    return hits


# --------------------------------------------------------------------------
# G1 / MUST-16: computable alpha control (EXISTING bounds only)
# --------------------------------------------------------------------------
def hoeffding_radius(n, alpha, width=1.0):
    """Existing Hoeffding radius for bounded [0,width] variables: sqrt(log(1/a)/(2n))."""
    if n <= 0 or not (0 < alpha < 1):
        raise ValueError('invalid n or alpha')
    return width * math.sqrt(math.log(1.0 / alpha) / (2.0 * n))


def empirical_bernstein_radius(values, alpha, width=1.0):
    """Existing empirical-Bernstein style radius with empirical variance.

    radius = sqrt(2 v log(2/a)/n) + 3 width log(2/a)/n, with v the empirical
    variance (n/(n-1) corrected). Textbook form, not a new bound.
    """
    n = len(values)
    if n < 2 or not (0 < alpha < 1):
        raise ValueError('need n>=2 and 0<alpha<1')
    mean = sum(values) / n
    var = sum((x - mean) ** 2 for x in values) / (n - 1)
    L = math.log(2.0 / alpha)
    return math.sqrt(2.0 * var * L / n) + 3.0 * width * L / n


def betting_evalue(values, null_mean=0.5, width=1.0, grid=None):
    """Existing simple betting e-value (mixture over a fixed grid of bets).

    S_t = prod_i (1 + lambda (x_i - null_mean)) with x in [0,width];
    e-value is the grid average of S_t. No new martingale construction.
    """
    n = len(values)
    if n == 0 or width <= 0:
        raise ValueError('empty values or nonpositive width')
    lam_grid = grid or [0.0, 0.25, 0.5, 0.75, 1.0]
    centred = [(x - null_mean) / width for x in values]
    evals = []
    for lam in lam_grid:
        s = 1.0
        for z in centred:
            s *= (1.0 + lam * z)
        evals.append(s)
    return sum(evals) / len(evals)


def alpha_certificate(values, alpha=0.05, method='hoeffding',
                      allocation='holm', m=1, null_mean=0.5, width=1.0):
    """Turn MUST-16 from a gate into a computation, without new inference theory.

    allocation: 'holm' or 'fixed_sequence' over m comparisons (existing schemes).
    Returns a computation record; it does NOT issue a statistical certificate.
    """
    if allocation == 'holm':
        alpha_eff = alpha / m
    elif allocation == 'fixed_sequence':
        alpha_eff = alpha / m
    else:
        raise ValueError('unknown allocation')
    n = len(values)
    if method == 'hoeffding':
        radius = hoeffding_radius(n, alpha_eff, width)
    elif method == 'empirical_bernstein':
        radius = empirical_bernstein_radius(values, alpha_eff, width)
    elif method == 'betting':
        e = betting_evalue(values, null_mean, width)
        radius = None
    else:
        raise ValueError('unknown method')
    mean = sum(values) / n if n else None
    rec = {
        'module': 'alpha_control_computation',
        'method_existing': method,
        'allocation_existing': allocation,
        'alpha': alpha, 'alpha_effective': alpha_eff, 'comparisons': m,
        'n': n, 'sample_mean': mean,
        'radius': radius,
        'e_value': betting_evalue(values, null_mean, width) if method == 'betting' else None,
        'computed_from_declared_assumptions': True,
        'independent_certification': 'NOT_EVALUATED',
        'certificate_issued': False,
        'note': 'computation only; adoption of CERTIFIED_STATISTICAL still gated by MUST-16 and MUST-31/32',
    }
    return rec


# --------------------------------------------------------------------------
# G2 / MUST-21/22: escalation policy execution with an escalation log
# --------------------------------------------------------------------------
EVIDENCE_ORDER = (
    'direct exact verification on the same page/source',   # §13 mandatory default
    'minimal sufficient bound over declared feasible set', # MUST-21
    'additional declared linear halfplanes',               # only if UNRESOLVED
    'independent channel transcription check',             # MUST-28 / SHOULD-05
)


def should_escalate(decision):
    return decision.get('state') == 'UNRESOLVED'


def escalate(decision, available_evidence, evaluate=None, cost_unit='NOT_MEASURED'):
    """Execute the prespecified evidence order; return (updated decision, log).

    evaluate(evidence_item) -> decision record, supplied by the caller. No real
    evidence acquisition is simulated: unavailable items are recorded and skipped.
    """
    log = {
        'trigger_state': decision.get('state'),
        'trigger_reason': 'UNRESOLVED with declared feasible set' if should_escalate(decision) else 'no escalation permitted',
        'prespecified_order': list(EVIDENCE_ORDER),
        'steps': [], 'cost_unit': cost_unit,
        'threshold_adjusted': False,
        'executed_on_real_data': evaluate is not None,
    }
    if not should_escalate(decision):
        log['steps'].append({'action': 'no_escalation', 'reason': 'state is not UNRESOLVED'})
        return decision, log
    before = decision.get('state')
    current = decision
    for item in EVIDENCE_ORDER:
        available = item in available_evidence
        step = {'evidence': item, 'available': available}
        if not available:
            step['action'] = 'skipped_unavailable'
            log['steps'].append(step)
            continue
        if evaluate is None:
            step['action'] = 'policy_recorded_only_no_acquisition'
            step['cost_unit'] = cost_unit
            log['steps'].append(step)
            continue
        after = evaluate(item)
        step['action'] = 'evaluated'
        step['state_before'] = current.get('state')
        step['state_after'] = after.get('state')
        step['cost_unit'] = cost_unit
        log['steps'].append(step)
        current = after
        if after.get('state') != 'UNRESOLVED':
            break
    log['state_before'] = before
    log['state_after'] = current.get('state')
    log['minimal_sufficient_bound_priority'] = True
    return current, log


# --------------------------------------------------------------------------
# G3 / MUST-24, SHOULD-04: instrumented three-layer cost ledger INTERFACE
# --------------------------------------------------------------------------
COST_LAYERS = ('fixed_preparation', 'per_query_evidence_and_interpretation',
               'adaptive_repeats_and_escalation')


def cost_record(preparation=NOT_MEASURED, per_query=NOT_MEASURED,
                adaptive=NOT_MEASURED, elapsed=NOT_MEASURED,
                person_hours=NOT_MEASURED, level='MEASURED',
                claims_economic_saving=False, unit='person-hours'):
    """Structure only. Unobserved values stay NOT_MEASURED; no numbers invented."""
    rec = {
        'level': level,
        'claims_economic_saving': claims_economic_saving,
        'unit': unit,
        'layers': {
            'fixed_preparation': preparation,
            'per_query_evidence_and_interpretation': per_query,
            'adaptive_repeats_and_escalation': adaptive,
        },
        'elapsed_time': elapsed,
        'person_hours': person_hours,
    }
    if level == 'COUNT_PROXY' and claims_economic_saving:
        raise ValueError('COUNT_PROXY cannot claim economic saving (MUST-24/NOT-05)')
    if level == 'MEASURED' and any(v == NOT_MEASURED for v in
                                  (preparation, per_query, adaptive, person_hours)):
        rec['measurement_status'] = 'INCOMPLETE_NOT_MEASURED'
    else:
        rec['measurement_status'] = 'MEASURED' if level == 'MEASURED' else 'COUNT_PROXY_ONLY'
    return rec


def cost_decomposition(costs):
    """Return (2)-(1) and (3)-(2) deltas if all three layers are measured.

    witness / fixed-prefix / online decomposition, per MUST-24 and v0.18 §10.
    Returns None deltas when any layer is NOT_MEASURED — never a guessed number.
    """
    L = costs['layers']
    vals = [L[k] for k in COST_LAYERS]
    measurable = all(isinstance(v, (int, float)) and
                     not isinstance(v, bool) for v in vals)
    out = {
        'witness_layer': vals[0], 'fixed_prefix_layer': vals[1], 'online_layer': vals[2],
        'delta_2_minus_1': (vals[1] - vals[0]) if measurable else None,
        'delta_3_minus_2': (vals[2] - vals[1]) if measurable else None,
        'status': 'COMPUTED' if measurable else 'NOT_MEASURED',
        'claim': None,  # no saving claim is generated by this module
    }
    return out
