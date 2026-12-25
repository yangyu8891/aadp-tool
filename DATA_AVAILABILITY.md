# Data availability statement / 数据可用性声明

状态：**§3 三项已确认（RIGHTS_AND_IDENTIFIERS_CONFIRMED）**；第 1、3 项于
2026-12-25 确认，第 2 项的公共仓库地址与 Zenodo 存档 DOI 于 2026-12-26 补齐。
本声明可用于投稿系统的数据可用性栏；这不改变任何研究结论的证据等级，
也不替代 `citation.py` 中保守保留的 D8 项。

## 1. 最小数据集

支撑本文/本软件全部数值结论的最小数据集由以下三部分组成，且均已随包提供：

- `fixtures/*.json`：`cp102_groups.json`（10 个官方分组）、`example_contract.json`、
  `expected_decisions.json`（37 契约 / 687 叶字段期望决策）、
  `archived_crosscheck_report.json`、`admission_record.json`、
  `candidate_register.json`。
- `MANIFEST.json`：覆盖包内全部文件的 SHA-256，用于复核完整性与版本一致性。
- 可运行实现与验收脚本：`core/*.py`、`cli.py`、`test_toolkit.py`、`crosscheck.py`、
  `build_manifest.py`；命令 `python -m aadp_tool verify` 可在无网络环境下重现
  全部字段级比对结果。

没有"data not shown"式的不可访问引用；没有仅在作者本地才存在的隐含数据。

## 2. 数据来源与口径

- 夹具中的判定契约、分组与期望决策来自归档研究包
  `Aggregation_Audit_Research_Bundle_2026-12-25`（AADP v0.1 profile）与
  `Aggregation_Audit_Research_Checkpoint_102`；本工具未生成新的实证数据。
- `candidate_register.json` 记录的是按预注册协议执行的系统性搜寻结果与逐条判定，
  其来源与口径在 `evidence_search_protocol.md` 中冻结。
- 成本、前瞻与真值类字段一律为 `NOT_MEASURED` / `NOT_EVALUATED` / `NOT_STARTED`；
  不存在需事后索取才能获得的数值。

## 3. 待确认的权利边界（不可由本工具自行解决）

PLOS 编辑与出版规定明确："结论完全来自对专有数据的分析（如商业利益中的数据或
版权数据）"属于不可接受的数据存取限制，并要求软件存于无需注册即可访问的公共
仓库、审稿人可直接运行。因此，正式投稿前必须由作者确认：

1. 归档研究包内夹具的再分发权利（是否允许以 MIT 随代码公开发布）；若不允许，
   需改为公开仓库链接 + 权利说明，或替换为作者自行构造的等价公共夹具。
   **已确认（2026-12-25，作者）：允许随 MIT 许可公开发布。**
2. 公共代码仓库地址与存档 DOI（GitHub + Zenodo/figshare），见 `CODE_METADATA.md` C2。
   **已完成（2026-12-26）：仓库地址 `https://github.com/yangyu8891/aadp-tool`，
   `private=false`、可无需注册访问；Zenodo 归档 record `25635437` 已发布，
   concept DOI `10.5281/zenodo.25635436`、version DOI `10.5281/zenodo.25635437`
   （V5 `PROVIDED`）。**
3. 真实作者、通讯地址与 ORCID（见 `CITATION.cff` 与 `CONTRIBUTING.md`）。
   **已提供：姓名、单位、ORCID、通讯邮箱（C8 已填实）。**

三项已确认后，本声明可用于投稿系统的数据可用性栏；这不改变任何研究结论的
证据等级，也不替代 `citation.py` 中保守保留的 D8 项。

## 4. 复现声明

`verify` 的离线自检不依赖原始归档包；`crosscheck.py` 的双实现互认在归档包在位时
执行，缺席时显式降级为 `SKIPPED_ARCHIVE_ABSENT`，不会假报成功。
