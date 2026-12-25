"""Admission gate: five prespecified conditions (PROSPECTIVE §2) + §5 disposition.

This is the tool's *refusal machinery*: it turns "should we run the matched
intervention?" into a checkable computation. It is not a data source. Evidence
is supplied by the caller; anything not marked SATISFIED is NOT_SATISFIED.
"""
from __future__ import annotations
from pathlib import Path
import json

FIX = Path(__file__).resolve().parent.parent / 'fixtures'

CONDITIONS = [
    ('C1', '预先独立标定的任务：不同统计来源未共同用于拟合/校准'),
    ('C2', '目标相同且误差可量化（有可复核参照，而非仅内部一致性）'),
    ('C3', '时间外数据：规则与阈值在观察结果之前冻结并留哈希'),
    ('C4', '确切真实取证成本：人时分列、采购/查询费用、错判后果；禁止替代终点'),
    ('C5', '目标、损失与阈值由操作方/业主书面认可（MUST-04）'),
]

DISPOSITION = ['实验不启动', '把本草案连同负证据收敛为短文', '停止扩张研究框架']
RULE = 'PROSPECTIVE §2 任一不满足即整体不启动，而不是降低标准'

RE_REVIEW_TRIGGERS = [
    'CP088 前瞻检查到期并完成实际观察（≥2027-02-12 UTC 且 2027-01 N-MFP 归档已发布），届时需重新核对 C1/C2/C4/C5 而非自动视为满足 C3',
    '出现档案外新公共系统且同时提供 C1–C5 五项可复核证据（含业主书面认可文件）',
    '业主/操作方出具书面认可的目标、损失与阈值文件',
]


def archived_record():
    """Return the reviewed archive judgement (9 candidates, 0/5 satisfied)."""
    return json.loads((FIX / 'admission_record.json').read_text(encoding='utf-8'))


def evaluate(evidence, candidate_id='user_supplied'):
    """Evaluate evidence for one candidate system.

    evidence: {condition_id: {'status': 'SATISFIED'|'NOT_SATISFIED'|'UNKNOWN',
                              'source': str, 'note': str}}  (missing = UNKNOWN)
    """
    conditions, satisfied = [], 0
    for cid, req in CONDITIONS:
        e = evidence.get(cid) or {}
        status = e.get('status', 'UNKNOWN')
        if status != 'SATISFIED':
            status = 'NOT_SATISFIED'
        else:
            satisfied += 1
        conditions.append({'id': cid, 'requirement': req, 'verdict': status,
                           'source': e.get('source', ''), 'note': e.get('note', '')})
    overall = 'STAGE3_ELIGIBLE_FOR_REVIEW' if satisfied == len(CONDITIONS) else 'STAGE3_NOT_STARTED'
    return {
        'module': 'admission_gate',
        'candidate_id': candidate_id,
        'source_rule': 'PROSPECTIVE §2 / §5',
        'conditions': conditions,
        'summary': {'satisfied': satisfied, 'not_satisfied': len(CONDITIONS) - satisfied,
                    'total': len(CONDITIONS), 'overall': overall, 'rule': RULE},
        'disposition': ['实验可进入 §5 设计审查（本工具不自动启动实验）'] if satisfied == len(CONDITIONS)
                       else DISPOSITION,
        'value_claim_fixed': '防止错误宣称 / 明确拒绝边界',
        're_review_triggers': RE_REVIEW_TRIGGERS,
        'note': 'SATISFIED 必须由可复核外部证据支持；内部一致性、历史回放与替代终点不计入。',
    }
