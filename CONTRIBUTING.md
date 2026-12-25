# Contributing / 贡献与治理说明

状态：**作者身份与通讯方式已登记、公共仓库已绑定（AUTHOR_REGISTERED / REPOSITORY_BOUND）**。
本文件描述流程；`has_issues=true` 只说明可提 issue，**不构成"已有社区贡献"的证据**。

## 1. 参与路径

- 问题与建议：在 `https://github.com/yangyu8891/aadp-tool/issues` 提交（见 `CODE_METADATA.md` C2）。
- 代码变更：fork + pull request，须附：变更动机、影响的命令、新增/更新的夹具、以及 `python -m aadp_tool verify` 的输出。
- 夹具变更：任何 `fixtures/` 下的修改必须同步重跑 `build_manifest.py`，并在 PR 中说明哈希变化原因。

## 2. 不可变更的边界

本工具服务于 AADP v0.1 判定规约与预注册协议，以下变更会被拒绝，除非先走 MUST-31 提案 + MUST-32 套件：

- 改判定阈值、把 `L4.claimed` 翻为 `true`、签发独立认证证书；
- 把 `NOT_MEASURED` 成本字段填成数字、把 `NOT_EVALUATED` 门控状态改写为已评估；
- 把历史回放、字段访问数、脚本秒数、10 组分组吻合当作前瞻或成本证据；
- 用新数学框架、新定理、新普适方法论扩张规约；
- 改写归档的 `conformance_report.json` 或原研究包文件。

## 3. 本地验收（提交前必跑）

```
python -m aadp_tool verify           # 37 契约 / 687 字段 / 0 分歧
python -m aadp_tool status
python test_toolkit.py               # 29 checks / 0 failures（仓库根）
python crosscheck.py                 # 档案在位时的双实现互认
python build_manifest.py
```

CI 在 `.github/workflows/ci.yml` 执行同样的命令集。

## 4. 支持与治理预期

- 维护者：杨宇（太平养老保险股份有限公司；ORCID 0009-0000-1360-9120）。
- 维护模式：单人/小团队维护，issue 响应时间不作承诺（公开仓库已绑定，本段待有实际贡献记录后再修订）。
- 支持邮箱：yangyu8819@outlook.com（见 `CODE_METADATA.md` C8）。
- 行为准则与许可：MIT（见 `LICENSE`；SoftwareX 别名 `Licence.txt`）；版权归属说明见 `LICENSE_NOTE.md`；贡献即视为同意按 MIT 授权。
- AI 使用披露：见 `AI_USAGE_DISCLOSURE.md`（JOSS 2026 要求）。
