"""Status / capability matrix for the tool. Purely descriptive, no claims."""
from __future__ import annotations

# (capability id, CLI command, what it does, state)
CAPABILITIES = [
    ('K1', 'decide',   '精确有理数判定：可行域顶点枚举 → 尖锐界 → 状态/证书级别/拒绝', 'AVAILABLE'),
    ('K2', 'verify',   '离线夹具回归 + 可选双实现逐字段互认', 'AVAILABLE'),
    ('K3', 'admit',    '五准入条件判定与 §5 判决处置', 'AVAILABLE'),
    ('K4', 'alpha',    '既有界的 α 控制计算（不签发统计证书）', 'AVAILABLE'),
    ('K5', 'escalate', '预设证据顺序的升级策略执行与日志', 'AVAILABLE'),
    ('K6', 'cost',     '三层成本台账结构与分解（未计量值 NOT_MEASURED）', 'INTERFACE_ONLY'),
    ('K7', 'lint',     '引用格式与越界宣称静态检查', 'AVAILABLE'),
    ('K8', 'status',   '版本、能力矩阵、门控状态', 'AVAILABLE'),
    ('K9', 'evidence', '证据重寻登记册：T-A/T-B 条件分层、候选可达性、严格 0/5 判决', 'AVAILABLE'),
    ('K10', 'gaps',   '剩余缺口可补齐性判定：12 条原子声明、五类依赖、五层检测链、伪造后果', 'AVAILABLE'),
    ('K11', 'cite',   '引用锚点与认可路径：四类锚点、FORCE11 六原则、可提取证据、引用格式建议', 'AVAILABLE'),
]

GATES = {
    'L4_independent_certification': 'NOT_EVALUATED (MUST-08/09)；翻转需 MUST-31/32',
    'stage3_matched_intervention': 'NOT_STARTED (PROSPECTIVE §2 五条件 0/5)',
    'measured_incremental_utility': 'NOT_MEASURED',
    'real_cost_ledger': 'NOT_MEASURED',
    'tool_release': '0.5.0 (citation-anchor upgrade; not an AADP spec version bump)',
    'publication_readiness': 'L0_COMPLETE_TEMPLATES / public repo + 6-month history + research impact PENDING',
    'systematic_evidence_research': 'EXECUTED (protocol v1.0; 9 new candidates/layers; strict verdict 0/5)',
    'condition_taxonomy': 'T-A(C3) solvable by public systems; T-B(C1/C2/C4/C5) requires owner/operator',
}


def status(version):
    return {
        'tool': '基础设施方法论工具 / AADP Tool',
        'version': version,
        'capabilities': [dict(zip(('id', 'command', 'description', 'state'), c))
                         for c in CAPABILITIES],
        'gates': GATES,
        'offline': True,
        'third_party_dependencies': [],
    }
