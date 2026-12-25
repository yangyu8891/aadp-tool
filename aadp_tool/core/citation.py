"""Citation-anchor and recognition-path judgement.

Makes "being citable" a first-class, checkable capability. Reads the frozen
anchor register and the real CITATION.cff, but NEVER invents an author, ORCID,
repository URL or DOI. This module changes no gate and claims no citation.
"""
from __future__ import annotations
from pathlib import Path
import json, re

HERE = Path(__file__).resolve().parent.parent  # package root (aadp_tool/)
REPO = HERE.parent                             # repository root, where CITATION.cff lives
FIX = HERE / 'fixtures' / 'citation_anchors.json'
CFF = REPO / 'CITATION.cff'


def load():
    return json.loads(FIX.read_text(encoding='utf-8'))


def cff_top_level():
    """Read only top-level scalar keys; indented author sub-keys are ignored."""
    out = {}
    for line in CFF.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-z][a-z-]*):\s*(.+)$', line)
        if m:
            out[m.group(1)] = m.group(2).strip().strip('"')
    return out


def cff_authors():
    """Parse the indented authors block of the real CITATION.cff."""
    lines = CFF.read_text(encoding='utf-8').splitlines()
    authors, cur, in_block = [], None, False
    for line in lines:
        if line.startswith('authors:'):
            in_block = True
            continue
        if not in_block:
            continue
        if line and not line[0].isspace():
            break
        m = re.match(r'^\s*-\s*([a-z][a-z-]*):\s*(.+)$', line)
        if m:
            if cur:
                authors.append(cur)
            cur = {m.group(1): m.group(2).strip().strip('"')}
        elif cur is not None:
            m2 = re.match(r'^\s+([a-z][a-z-]*):\s*(.+)$', line)
            if m2:
                cur[m2.group(1)] = m2.group(2).strip().strip('"')
    if cur:
        authors.append(cur)
    return authors


def real_author_display():
    """Return (display, has_orcid, has_affiliation, has_email) for a real author."""
    for a in cff_authors():
        name = a.get('name') or (a.get('family-names', '') + a.get('given-names', ''))
        if not name or 'AADP Tool contributors' in name:
            continue
        if 'PLACEHOLDER' in name.upper() or 'PENDING' in name.upper():
            continue
        return name, 'orcid' in a, 'affiliation' in a, 'email' in a
    return None, False, False, False


def principle_summary(d=None):
    d = d or load()
    states = {}
    for p in d['force11_principles']:
        states[p['state']] = states.get(p['state'], 0) + 1
    return states


def report(anchor=None):
    d = load()
    anchors = d['anchors']
    if anchor:
        anchors = [a for a in anchors if a['id'] == anchor.upper()]
        if not anchors:
            return {'module': 'citation_anchors', 'error': 'UNKNOWN_ANCHOR_ID',
                    'requested': anchor, 'available': [a['id'] for a in d['anchors']]}
    return {
        'module': 'citation_anchors',
        'tool': 'aadp_tool / cite',
        'date': d['date'],
        'kind': d['kind'],
        'direct_answer': d['direct_answer'],
        'empirical_evidence': d['empirical_evidence'],
        'two_gates': d['two_gates'],
        'anchors': anchors,
        'available_anchors': [a['id'] for a in d['anchors']],
        'force11_principles': d['force11_principles'],
        'force11_state_summary': principle_summary(d),
        'extractable_evidence': d['extractable_evidence'],
        'registered_reports': d['registered_reports'],
        'submission_packages': d['submission_packages'],
        'recognition_timeline': d['recognition_timeline'],
        'prohibited': d['prohibited'],
        'consistency': d['consistency'],
        'invariants_unchanged': d['invariants_unchanged'],
        'author_actions': d['author_actions'],
        'note': 'Publication is steerable; recognition is D-5 third-party behaviour and cannot be guaranteed.',
    }


def citation_format(anchor=None):
    """Suggest a citation string WITHOUT fabricating identifiers.

    Authorship, the public repository URL and the archived concept DOI are real
    values read from CITATION.cff. The D8 conservative item is not derivable
    from CITATION.cff, so the template is never marked usable as-is.
    """
    d = load()
    c = cff_top_level()
    a = anchor.upper() if anchor else None
    if a and a not in [x['id'] for x in d['anchors']]:
        return {'module': 'citation_anchors/format', 'error': 'UNKNOWN_ANCHOR_ID',
                'requested': anchor}
    placeholders = []
    for key in ('repository-code', 'doi', 'identifiers'):
        if key in c and ('PENDING' in c[key] or 'PLACEHOLDER' in c[key]):
            placeholders.append(key)
    display, has_orcid, has_affiliation, has_email = real_author_display()
    author_field = display or 'AADP Tool contributors (PLACEHOLDER_NOT_SUPPLIED)'
    if 'PENDING_PUBLIC_REPOSITORY' in c.get('repository-code', ''):
        placeholders.append('repository-code')
    blockers = []
    if not display or not has_orcid:
        blockers.append('real author name(s), affiliation(s) and ORCID (V6)')
    if 'PENDING_PUBLIC_REPOSITORY' in c.get('repository-code', ''):
        blockers.append('public repository URL (V1)')
    if 'doi' not in c or 'PENDING' in c.get('doi', ''):
        blockers.append('Zenodo concept DOI and versioned DOI (V5)')
    required = list(blockers) + [
        'fixture redistribution rights confirmation (D8) - recorded in '
        'ADOPTION_CLOCK.md V7, not derivable from CITATION.cff; retained conservatively'
    ]
    reason = ('unresolved before use: ' + '; '.join(blockers)
              + '; plus the D8 conservative item') if blockers else \
             'D8 conservative item retained (not derivable from CITATION.cff)'
    return {
        'module': 'citation_anchors/format',
        'anchor': a,
        'source': 'CITATION.cff at repository root (real file; top-level scalars and real authors block)',
        'suggested_citation_template': (
            f'{author_field}. {c.get("title", "NOT_FOUND")} '
            f'(Version {c.get("version", "NOT_FOUND")}). {c.get("date-released", "NOT_FOUND")}. '
            f'Zenodo. DOI: {c.get("doi", "PENDING_PUBLIC_ARCHIVE")}'
        ),
        'usable_as_is': False,
        'usable_as_is_reason': reason,
        'placeholder_fields': sorted(set(placeholders)),
        'author_metadata': {
            'display': display,
            'has_orcid': has_orcid,
            'has_affiliation': has_affiliation,
            'has_email': has_email,
        },
        'required_before_use': required,
        'force11_reminder': {
            'importance': 'cite the software itself in the reference list',
            'specificity': 'cite the exact version used',
            'warning': 'preferred-citation redirecting credit to a paper may violate the Importance principle (CFF guide)',
        },
        'recognition_gate': d['two_gates']['recognition'],
        'note': 'No author, ORCID, repository or DOI was invented by this command.',
    }
