"""Single entry point for the infrastructure methodology tool.

No third-party dependencies; standard library only; works offline with bundled
fixtures. Every command emits JSON (or a short human summary with --summary).
"""
from __future__ import annotations
from pathlib import Path
import argparse, hashlib, json, sys

from . import VERSION
from .core import admission, citation, contracts, evidence, gaps, reporting, toolkit
from .core import decision as impl

HERE = Path(__file__).resolve().parent
FIX = HERE / 'fixtures'
DEFAULT_ARCHIVE = (HERE.parent.parent.parent / '_audit_work/bundle/'
                   'Aggregation_Audit_Research_Bundle_2026-12-25/01_aadp_profile')
# HERE is the package directory; its parent is the repository root, so the
# archived research bundle sits three levels up in the original workspace.
# In a public clone the bundle is absent and verify reports SKIPPED_ARCHIVE_ABSENT.


def dump(obj, out=None):
    text = json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + '\n'
    if out:
        p = Path(out)
        # A fresh clone has no results/ directory: create it instead of
        # failing with FileNotFoundError. write_bytes keeps LF on Windows so
        # emitted reports are byte-identical across platforms.
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode('utf-8'))
        print(f'written: {out}')
    else:
        sys.stdout.write(text)
    return text


def leaf_paths(obj, prefix=''):
    if isinstance(obj, dict):
        return [p for k in sorted(obj) for p in leaf_paths(obj[k], f'{prefix}/{k}')]
    if isinstance(obj, list):
        return [p for i, v in enumerate(obj) for p in leaf_paths(v, f'{prefix}/{i}')]
    return [prefix or '/']


def diff(a, b, path=''):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = f'{path}/{k}'
            if k not in a:
                out.append((p, '<missing>', b[k]))
            elif k not in b:
                out.append((p, a[k], '<missing>'))
            else:
                out += diff(a[k], b[k], p)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((f'{path}/#len', len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, f'{path}/{i}')
    elif a != b or type(a) is not type(b):
        out.append((path or '/', a, b))
    return out


# --------------------------------------------------------------------------
def cmd_decide(a):
    c = json.loads(Path(a.contract).read_text(encoding='utf-8'))
    return dump(impl.decide(c), a.out)


def cmd_verify(a):
    items = contracts.build_contract_set()
    expected = json.loads((FIX / 'expected_decisions.json').read_text(encoding='utf-8'))
    exp = {e['label']: e['decision'] for e in expected}
    discrepancies, total, per_case = [], 0, []
    for label, c in items:
        got = impl.decide(c)
        want = exp.get(label)
        d = [] if want is not None else [('/<fixture>', '<absent>', '')]
        if want is not None:
            d = diff(got, want)
        n = len(leaf_paths(got))
        total += n
        per_case.append({'label': label, 'state': got['state'], 'fields': n,
                         'differences': len(d)})
        discrepancies += [{'label': label, 'path': p, 'got': x, 'expected': y}
                          for p, x, y in d]

    cross = {'status': 'SKIPPED_ARCHIVE_ABSENT', 'archive': str(a.archive)}
    if a.archive and Path(a.archive).is_dir():
        sys.path.insert(0, str(a.archive))
        try:
            import aadp  # archived reference implementation
            xdis, xfields, xstates = [], 0, {}
            for label, c in items:
                r1, r2 = aadp.decide(c), impl.decide(c)
                xdis += [{'label': label, **dict(zip(('path', 'reference', 'independent'), z))}
                         for z in diff(r1, r2)]
                xfields += len(leaf_paths(r1))
                xstates[r1['state']] = xstates.get(r1['state'], 0) + 1
            cross = {'status': 'EXECUTED', 'archive': str(a.archive),
                     'reference_sha256': hashlib.sha256(
                         (Path(a.archive) / 'aadp.py').read_bytes()).hexdigest(),
                     'independent_sha256': hashlib.sha256(
                         (HERE / 'core/decision.py').read_bytes()).hexdigest(),
                     'contracts_compared': len(items),
                     'leaf_fields_compared': xfields,
                     'discrepancies': len(xdis),
                     'state_distribution': xstates,
                     'differences': xdis}
        except Exception as e:  # archive present but unusable: report, do not crash
            cross = {'status': 'ARCHIVE_IMPORT_FAILED', 'error': repr(e)}

    report = {
        'module': 'verify',
        'tool_version': VERSION,
        'offline_self_check': {
            'fixture': 'fixtures/expected_decisions.json',
            'contracts_compared': len(items),
            'leaf_fields_compared': total,
            'discrepancies': len(discrepancies),
            'per_case': per_case,
            'differences': discrepancies,
            'interpretation': '回归一致性（夹具由同一独立实现生成），不是独立真值认证',
        },
        'cross_implementation_mutual_recognition': cross,
        'governance': 'L4.claimed 翻转需 MUST-31/32；本命令不翻转任何门控状态',
    }
    out = a.out or str(HERE.parent / 'results/verify_report.json')
    dump(report, out)
    print(f"self-check: {len(items)} contracts / {total} fields / "
          f"{len(discrepancies)} discrepancies; cross: {cross['status']}")
    if discrepancies or cross.get('discrepancies'):
        sys.exit(1)


def cmd_admit(a):
    if a.archived:
        rec = admission.archived_record()
        rec['module'] = 'admission_gate/archived_review'
        return dump(rec, a.out)
    ev = json.loads(Path(a.evidence).read_text(encoding='utf-8')) if a.evidence else {}
    return dump(admission.evaluate(ev, a.candidate), a.out)


def cmd_alpha(a):
    values = [float(x) for x in a.values.split(',') if x.strip() != '']
    rec = toolkit.alpha_certificate(values, alpha=a.alpha, method=a.method,
                                    allocation=a.allocation, m=a.m, width=a.width)
    rec['module'] = 'alpha_control_computation/cli'
    return dump(rec, a.out)


def cmd_escalate(a):
    d = json.loads(Path(a.decision).read_text(encoding='utf-8'))
    available = a.available.split('|') if a.available else []
    updated, log = toolkit.escalate(d, available)
    return dump({'module': 'escalation_policy/cli', 'decision_after': updated,
                 'escalation_log': log}, a.out)


def cmd_cost(a):
    def num(s):
        return toolkit.NOT_MEASURED if s in (None, '', 'NOT_MEASURED') else float(s)
    rec = toolkit.cost_record(preparation=num(a.preparation), per_query=num(a.per_query),
                              adaptive=num(a.adaptive), elapsed=num(a.elapsed),
                              person_hours=num(a.person_hours), level=a.level,
                              claims_economic_saving=a.claims_saving)
    return dump({'module': 'cost_ledger/cli', 'record': rec,
                 'decomposition': toolkit.cost_decomposition(rec)}, a.out)


def cmd_lint(a):
    p = Path(a.text)
    text = p.read_text(encoding='utf-8') if p.is_file() else a.text
    hits = toolkit.check_overclaims(text)
    return dump({
        'module': 'claim_discipline_lint/cli',
        'characters': len(text),
        'valid_citations': toolkit.check_citations(text),
        'blanket_conformance_detected': toolkit.check_generic_conformance(text),
        'overclaim_families': sorted({h[0] for h in hits}),
        'hits': [{'family': f, 'text': t} for f, t in hits],
        'note': '检测仅扩大宣称可核查性，不构成一致性判决',
    }, a.out)


def cmd_evidence(a):
    return dump(evidence.report(a.candidate), a.out)


def cmd_gaps(a):
    if a.simulate_overclaim:
        return dump(gaps.simulate_overclaim(a.simulate_overclaim), a.out)
    return dump(gaps.report(a.claim), a.out)


def cmd_cite(a):
    if a.format:
        return dump(citation.citation_format(a.anchor), a.out)
    return dump(citation.report(a.anchor), a.out)


def cmd_status(a):
    return dump(reporting.status(VERSION), a.out)


# --------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='aadp-tool',
        description='基础设施方法论工具：判定、互认、准入、α 控制、升级、成本、宣称检查')
    ap.add_argument('--version', action='version', version=f'aadp-tool {VERSION}')
    sub = ap.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('decide', help='对契约 JSON 出判定记录')
    p.add_argument('contract'); p.add_argument('-o', '--out'); p.set_defaults(f=cmd_decide)

    p = sub.add_parser('verify', help='离线夹具回归 + 可选双实现互认')
    p.add_argument('--archive', default=str(DEFAULT_ARCHIVE)); p.add_argument('-o', '--out')
    p.set_defaults(f=cmd_verify)

    p = sub.add_parser('admit', help='五准入条件判定（默认空证据 → 不启动）')
    p.add_argument('evidence', nargs='?'); p.add_argument('--candidate', default='user_supplied')
    p.add_argument('--archived', action='store_true', help='输出档案内 9 候选的审查记录')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_admit)

    p = sub.add_parser('alpha', help='既有界的 α 控制计算')
    p.add_argument('--values', required=True); p.add_argument('--alpha', type=float, default=0.05)
    p.add_argument('--method', default='hoeffding',
                   choices=['hoeffding', 'empirical_bernstein', 'betting'])
    p.add_argument('--allocation', default='holm', choices=['holm', 'fixed_sequence'])
    p.add_argument('-m', type=int, default=1); p.add_argument('--width', type=float, default=1.0)
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_alpha)

    p = sub.add_parser('escalate', help='按预设证据顺序执行升级策略')
    p.add_argument('decision'); p.add_argument('--available', default='')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_escalate)

    p = sub.add_parser('cost', help='三层成本台账结构与分解')
    for n in ('preparation', 'per_query', 'adaptive', 'elapsed', 'person_hours'):
        p.add_argument('--' + n, default='NOT_MEASURED')
    p.add_argument('--level', default='MEASURED', choices=['MEASURED', 'COUNT_PROXY'])
    p.add_argument('--claims-saving', action='store_true')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_cost)

    p = sub.add_parser('lint', help='引用格式与越界宣称检查')
    p.add_argument('text'); p.add_argument('-o', '--out'); p.set_defaults(f=cmd_lint)

    p = sub.add_parser('evidence', help='证据重寻登记册：条件分层、候选可达性与严格判决')
    p.add_argument('--candidate', default=None, help='只看某个候选，如 E1')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_evidence)

    p = sub.add_parser('gaps', help='剩余缺口可补齐性判定：五类依赖、检测链、伪造后果')
    p.add_argument('--claim', default=None, help='只看某条原子声明，如 A01')
    p.add_argument('--simulate-overclaim', default=None, metavar='CLAIM_ID',
                   help='不生成伪造件，只展示 S 型补齐会触犯什么')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_gaps)

    p = sub.add_parser('cite', help='引用锚点与认可路径：四类锚点、FORCE11 六原则、可提取证据')
    p.add_argument('--anchor', default=None, help='只看某个锚点，如 P-B')
    p.add_argument('--format', action='store_true',
                   help='给出引用格式建议（不编造作者/ORCID/仓库/DOI）')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_cite)

    p = sub.add_parser('status', help='版本与能力矩阵')
    p.add_argument('-o', '--out'); p.set_defaults(f=cmd_status)

    a = ap.parse_args(argv)
    a.f(a)


if __name__ == '__main__':
    main()
