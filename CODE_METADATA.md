# Code metadata (SoftwareX OSP template, C1–C8)

状态：**模板就绪（TEMPLATE_READY）**。C1/C3/C4/C5/C6/C8 已填实；C2/C7
依赖公共仓库，标为 `PENDING`，**不得**在投稿前填入虚构值。

| Nr | Code metadata description | Metadata |
|---|---|---|
| C1 | Current code version | 0.5.0 |
| C2 | Permanent link to code/repository used for this code version | `PENDING_PUBLIC_REPOSITORY` — GitHub 仓库为 SoftwareX 强制要求；需含 Zenodo/figshare 存档 DOI |
| C3 | Legal code license | MIT（见 `LICENSE`；SoftwareX 亦要求 `Licence.txt`，公开仓库中需按刊社模板补一份同名文件） |
| C4 | Code versioning system used | git（`PENDING_PUBLIC_REPOSITORY` 建立后生效；当前工作区无 git 历史） |
| C5 | Software code languages, tools and services used | Python 3（≥3.9），标准库；无第三方运行时依赖 |
| C6 | Compilation requirements, operating environments and dependencies | 无需编译；`python -m aadp_tool`；可选 `pip install -e .`（见 `pyproject.toml`）；GitHub Actions CI 见 `.github/workflows/ci.yml` |
| C7 | Link to developer documentation/manual | `PENDING_PUBLIC_REPOSITORY`（README.md、CONTRIBUTING.md、DATA_AVAILABILITY.md、AI_USAGE_DISCLOSURE.md 已就绪） |
| C8 | Support email for questions | yangyu8819@outlook.com |

## 配套就绪项

- SoftwareX OSP 五段模板骨架：`paper.md`（状态 `TEMPLATE_SKELETON`，非可投稿件）。
- 引用元数据：`CITATION.cff`；软件元数据：`codemeta.json`。
- 测试与 CI：`test_toolkit.py`（29/29）、`crosscheck.py`（37/687/0）、
  `fixtures/expected_decisions.json`、`.github/workflows/ci.yml`。

## 明确不构成的主张

补齐本表只解决**形式门槛**；不提供外部采纳、开发历史、研究影响或增量效用证据。
JOSS 2026 的 ≥6 个月公开开发历史与 "demonstrated research impact" 硬门槛
仍为 `NOT_MET`，与是否填好 C1–C8 无关。
