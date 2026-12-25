# 基础设施方法论工具（AADP Tool 0.5.0）

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25635436.svg)](https://doi.org/10.5281/zenodo.25635436)

> 0.5.0 是**引用锚点升级**（工具包版本），不是 AADP 规约版本升级，不翻转 `L4.claimed`，不改变任何门控的实质状态，不宣称外部采纳、被引次数或研究影响，也不编造作者/ORCID/仓库/DOI。0.1.0–0.4.0 清单归档在研究工作区的 `results/manifest_0.1.0.json` 等（公开仓库不含该目录），早期引用仍可核对。本版新增 `cite`：把"如何被正经引用、如何获得认可"做成可查询判定（详见 §10），并同步修正 `CITATION.cff` / `codemeta.json` 的版本漂移；**判定能力与证据状态不变**。

一个**自包含、离线可用、零第三方依赖**的判定与治理工具。它把"聚合审计"研究里的判定规约、拒绝机制、准入门控、α 控制、升级策略、成本台账接口与宣称检查收拢成单一入口，让任何人拿到目录就能跑、能复核、能复用。

```
python -m aadp_tool --help        # 从仓库根目录运行（或 pip install -e . 后任意目录）
python -m aadp_tool status        # 版本与能力矩阵
```

## 1. 五分钟上手

```bash
cd infrastructure_advance

# ① 判定一份契约（输出完整决策记录）
python -m aadp_tool decide aadp_tool/fixtures/example_contract.json

# ② 自检：37 份契约 / 687 个字段，与内置夹具逐字段比对
python -m aadp_tool verify

# ③ 准入门控：五条件是否满足，不满足给出 §5 处置
python -m aadp_tool admit --archived

# ④ α 控制、升级策略、成本台账、宣称检查
python -m aadp_tool alpha --values 0.1,0.2,0.3,0.4 --method hoeffding -m 3
python -m aadp_tool lint "AADP v0.1, §7, [MUST-19]"
python -m aadp_tool cost
python -m aadp_tool evidence --candidate E1
python -m aadp_tool gaps --claim A01
python -m aadp_tool gaps --simulate-overclaim A06   # 只展示后果，不生成伪造件
python -m aadp_tool cite --anchor P-B
python -m aadp_tool cite --format                  # 引用格式建议，不编造标识
```

不带 `-o` 时结果打印到 stdout（纯 JSON，便于管道与二次处理）；带 `-o FILE` 时写文件。

## 2. 命令一览

| 命令 | 作用 | 状态 |
|---|---|---|
| `decide CONTRACT.json` | 精确有理数判定：可行域顶点 → 尖锐界 → 状态/证书级别/拒绝 | 可用 |
| `verify [--archive PATH]` | 离线夹具回归；档案存在时追加双实现逐字段互认 | 可用 |
| `admit [EVIDENCE.json] [--archived]` | 五准入条件判定 + §5 判决处置 | 可用 |
| `alpha --values ...` | 既有界（Hoeffding / empirical Bernstein / betting e-value）α 控制计算 | 可用 |
| `escalate DECISION.json` | 按预设证据顺序执行升级策略并输出日志 | 可用 |
| `cost` | 三层成本台账结构与分解（未计量值 `NOT_MEASURED`） | 接口 |
| `lint TEXT_OR_FILE` | 引用格式与 12 类 MUST-NOT 越界宣称静态检查 | 可用 |
| `evidence [--candidate E1]` | 证据重寻登记册：T-A/T-B 条件分层、候选可达性、严格 0/5 判决 | 可用 |
| `gaps [--claim A01] [--simulate-overclaim ID]` | 剩余缺口可补齐性：12 条原子声明、五类依赖、五层检测链 | 可用 |
| `cite [--anchor P-B] [--format]` | 引用锚点、FORCE11 六原则、可提取证据、引用格式建议 | 可用 |
| `status` | 版本、能力矩阵、门控状态 | 可用 |

## 3. 目录结构

```
aadp_tool/
├── __init__.py / __main__.py / cli.py     # 单一入口与参数解析
├── core/
│   ├── decision.py     # 独立实现：自写整数有理数 Q + 高斯消元求交 + 排序约束可行性
│   ├── contracts.py    # 公共契约夹具构造（仅复现契约 schema，不含判定语义）
│   ├── toolkit.py      # α 控制 / 升级策略 / 成本台账 / 宣称检查
│   ├── admission.py    # 五准入条件与 §5 处置
│   ├── evidence.py     # 证据登记册、条件类型分层与严格判决
│   ├── gaps.py         # 缺口可补齐性判定与伪造后果推演
│   ├── citation.py     # 引用锚点、FORCE11 六原则、引用格式建议（不编造标识）
│   └── reporting.py    # 能力矩阵与门控状态
├── fixtures/
│   ├── cp102_groups.json           # 10 个官方分组
│   ├── example_contract.json       # CLI 示例契约
│   ├── expected_decisions.json     # 37 契约 / 687 字段的期望决策记录
│   ├── admission_record.json       # 档案内 9 候选准入审查记录
│   ├── candidate_register.json     # 档案外 9 项/层证据重寻登记册
│   ├── evidence_search_protocol.md # 写于结果之前的搜寻协议
│   ├── gap_closure_analysis.json   # 12 条原子声明与五类依赖的冻结判定
│   ├── citation_anchors.json       # 四类引用锚点、六原则、可提取证据、认可路径
│   └── archived_crosscheck_report.json
├── README.md
└── MANIFEST.json       # 全部文件 SHA-256
```

## 4. 设计取向：把"拒绝"做成能力

这套工具不追求给出更多"通过"，而是让**拒绝边界可计算、可复核**：

- 目标不一致、范围不符、证据缺失、假设未声明、代理指标冒充成本、阈值迁就结果等，都会落到明确的 refusal 状态，且 `output_valid=false`；
- 尖锐界是"声明可行集上的最紧界"，不是置信区间，不等同于总体真值；
- `independent_certification` 恒为 `NOT_EVALUATED`，α 模块只计算、不签发统计证书；
- 准入门控对任一条件不满足即整体不启动，而不是降低标准；
- 成本台账接口不生成任何成本数字，未观测值保持 `NOT_MEASURED`。

## 5. 门控状态（工具不替使用者翻转）

| 门控 | 状态 |
|---|---|
| L4 独立认证 | `NOT_EVALUATED`，翻转需 MUST-31 提案 + MUST-32 套件通过 |
| 阶段 3 匹配对照实验 | `NOT_STARTED`（五准入条件 0/5） |
| 实测增量效用 / 真实成本台账 | `NOT_MEASURED` |
| 工具发布 | 0.5.0，属**引用锚点升级**，不是 AADP 规约版本升级 |
| 投稿就绪度 | L0 工程模板已齐；公共仓库 / 6 个月公开历史 / 研究影响仍 `PENDING`、`NOT_MET` |
| 系统性证据重寻 | 已执行（协议 v1.0，9 项/层新候选，严格判决 0/5） |
| 条件类型分层 | T-A（C3）公共系统可解；T-B（C1/C2/C4/C5）需业主/操作方 |

`verify` 的自检夹具由同一独立实现生成，因此是**回归一致性**检查；档案在位时的双实现互认是**语义互操作**证据，两者都不是独立真值认证。

## 6. 证据重寻登记册（`evidence`）

`evidence` 读取 `fixtures/candidate_register.json`（按 `evidence_search_protocol.md` 在结果之前冻结的口径，执行本地→brze→公开网络三层搜寻），输出：
- **条件类型分层**：T-A 协议/机制条件（C3）公共系统可结构性满足；T-B 任务/机构条件（C1/C2/C4/C5）原理性不可由公开数据源满足；
- **候选可达性**：9 项/层新登记的逐条 C1–C5 判定与决定性缺口（`--candidate E1` 可只看一个）；
- **严格判决**：按 `PROSPECTIVE §2` 只把 `SATISFIED` 计入，`PARTIAL_AT_PROTOCOL_LEVEL` 不计入 → 0/5 → `STAGE3_NOT_STARTED` 与 §5 处置。

分层是**分析视图，不构成准入判定**；命令不改写 `uncovered_clauses`、不翻转 L4、不启动阶段 3。搜寻结论仅为"在本次协议范围内未找到"，不证明不存在合格系统。

## 7. 复用与二次开发

- 想把工具接到自己的数据：按 `fixtures/example_contract.json` 的字段写契约，跑 `decide`；不合规契约会得到明确拒绝状态而非异常崩溃。
- 想接入自己的准入门证据：写 `{"C1": {"status": "SATISFIED", "source": "...", "note": "..."}, ...}` 再跑 `admit`，缺项按 `UNKNOWN → NOT_SATISFIED` 处理。
- 想扩展能力：在 `core/` 加模块、在 `cli.py` 挂子命令；`MANIFEST.json` 需重新生成以留痕。
- 仅需标准库（Python 3.9+），无网络、无凭证、无外部服务。

## 8. 投稿就绪度文件（0.3.0 新增）

| 文件 | 用途 | 状态 |
|---|---|---|
| `LICENSE` / `pyproject.toml` | MIT 许可与标准打包/安装元数据 | 已就绪；版权持有人已由作者确认为个人；`Licence.txt` 别名与 `LICENSE_NOTE.md` 已补，`LICENSE` 保持标准全文 |
| `CITATION.cff` / `codemeta.json` | 引用与软件元数据 | 已就绪；真实作者、单位、ORCID、通讯邮箱、仓库地址与 Zenodo concept DOI `10.5281/zenodo.25635436` 已填 |
| `CONTRIBUTING.md` | 贡献路径、不可变更边界、本地验收 | 作者身份与维护邮箱已登记 |
| `.github/workflows/ci.yml` | 3 个 Python 版本跑 `verify` + 命令冒烟 + 套件 | 已生效（runner 固定 `ubuntu-24.04`，覆盖 3.11/3.12/3.13） |
| `AI_USAGE_DISCLOSURE.md` | JOSS 2026 要求的 AI 使用披露 | 已披露；模型版本号需按实际记录补全 |
| `DATA_AVAILABILITY.md` | 最小数据集、来源口径、权利边界 | §3 三项已确认；`citation.py` 仍保守保留 D8 项 |
| `CODE_METADATA.md` | SoftwareX OSP C1–C8 元数据表 | C1–C8 均已填实；SoftwareX `Licence.txt` 别名待补 |
| `paper.md` | OSP 五段 / JOSS 论文骨架 | `TEMPLATE_SKELETON`，**不可投稿** |

这些只解决**形式门槛**，不提供开发历史、外部使用或增量效用证据。JOSS 2026 的
「公开开发历史 ≥ 6 个月」与「demonstrated research impact」硬门槛仍为 `NOT_MET`；
`build_manifest.py` 会逐项复核并把结果写入 `results/tool_release_report.json` 的
`publication_readiness` 段。

## 9. 剩余缺口可补齐性判定（0.4.0 新增 `gaps`）

`gaps` 读取 `fixtures/gap_closure_analysis.json`（与本包同目录、随 `MANIFEST` 留哈希），把"补齐"拆成三类：

| 类型 | 含义 | 立场 |
|---|---|---|
| **F** 形式补齐 | 文字、结构、披露、模块、模板、矩阵 | 从未受限，历轮已完成 |
| **T** 真值补齐 | 让声明在世界里真的成立 | 不能由工具完成，但**可起草、可启动、可写清关闭条件** |
| **S** 伪造式补齐 | 把 `NOT_MET` 改写成 `MET` 而无对应外部事实 | 能生成但拒绝：自相矛盾且机器可检出 |

并给出**五类依赖**（D-1 内部产物 / D-2 纲领裁决 / D-3 外部凭证 / D-4 时间 / D-5 第三方行为）、12 条原子声明的逐条判定、以及五层检测链（规范／状态／完整性／执行／文本）。当前统计：D-1 3、D-2 4、D-3 6、D-4 3、D-5 5（有交叉），**纯 D-1 可由本会话关闭的声明为 0 条**。

```bash
python -m aadp_tool gaps                       # 完整判定
python -m aadp_tool gaps --claim A06           # 单条原子声明
python -m aadp_tool gaps --simulate-overclaim A06  # 只推演会触犯什么，不生成伪造件
```

配套的可启动产物（均在包外 `../`）：`纲领变更提案_D10.md`（待签署）、`真实案例准入协议_D11.md` 与 `real_case/CHECKLIST.md`（空值模板）、`ADOPTION_CLOCK.md`（T0=2026-12-25，最早可满足日 2027-06-25）。**这些不改变任何门控、不提供证据、不启动阶段 3。**

## 10. 引用锚点与认可路径（0.5.0 新增 `cite`）

`cite` 读取 `fixtures/citation_anchors.json`，把"负结果会不会没人引用"变成可核验判定：

- **经验证据 E1–E6**：正结果平均被引多约 32%，但优势只在部分学科显著(*Scientometrics* 2012)；期刊编辑实际接受零结果与阳性结果无差异(AMPPS 2025 综述)；负结果对元分析/系统评价有结构性价值;Registered Reports 中阳性率 44% vs 标准文献 96%(Scheel 2021);FORCE11 软件引用六原则与 `CITATION.cff`/Zenodo 机制。
- **两个门**：发表门(编辑/审稿,可通过选通道与口径对齐提高)、认可门(**D-5 纯第三方行为,不可保证**,只能提高"可被依赖"概率)。
- **四类引用锚点** P-A 负结果证据 / P-B 可执行制品 / P-C 预注册协议 / P-D 结构化发现,各带最可能的引用者、出口与阻塞项。
- **FORCE11 六原则状态**：Importance 与 Specificity 已对齐,Credit/Unique identification 待真实署名与 DOI,Persistence/Accessibility 部分具备。
- **可提取证据条目**：0.0057%、0.56%、209 周/4 预测器/44 任务、尖锐界≠置信区间、0/5 准入、37/687/0 复现锚点,按元分析可编码口径组织。

```bash
python3 -m aadp_tool cite                    # 完整判定
python3 -m aadp_tool cite --anchor P-B       # 单锚点
python3 -m aadp_tool cite --format           # 引用格式建议
```

`--format` 直接读真实 `CITATION.cff`;作者、ORCID、仓库、DOI 仍为占位时输出 `usable_as_is=false` 并列出 `required_before_use`,**不编造任何标识**。它也提醒:用 `preferred-citation` 把软件引用全部导流到论文可能违反 FORCE11 的 Importance 主原则。

配套 `../正经发表与获得认可路径.md`(拆包 A/B/C、时间线、禁止项、一致/张力/冲突、D7/D8/D9/D12)。**`cite` 不宣称任何已被引用或被认可,不改变任何门控。**

