# Code metadata (SoftwareX OSP template, C1–C8)

状态：**仓库已绑定（REPOSITORY_BOUND）**。C1–C8 均已填实；Zenodo 存档 DOI
已于 2026-12-26 生成（V5 `PROVIDED`）。SoftwareX `Licence.txt` 仍待补，
**不得**在投稿前填入虚构值。

| Nr | Code metadata description | Metadata |
|---|---|---|
| C1 | Current code version | 0.5.0 |
| C2 | Permanent link to code/repository used for this code version | `https://github.com/yangyu8891/aadp-tool`（`public`、`main`、tag `v0.5.0`）；SoftwareX 强制的 GitHub 仓库已满足；Zenodo 存档 DOI 已生成（V5 `PROVIDED`）：concept DOI `10.5281/zenodo.25635436`、v0.5.0 version DOI `10.5281/zenodo.25635437`，归档件 `yangyu8891/aadp-tool-v0.5.0.zip` |
| C3 | Legal code license | MIT（见 `LICENSE`）；SoftwareX 要求的 `Licence.txt` 同内容别名已补；版权归个人的说明移至 `LICENSE_NOTE.md`，使 `LICENSE` 保持标准全文以供机器识别 |
| C4 | Code versioning system used | git（公开仓库已建立，见 C2；公开历史为正常 commit，无 force push） |
| C5 | Software code languages, tools and services used | Python 3（≥3.9），标准库；无第三方运行时依赖 |
| C6 | Compilation requirements, operating environments and dependencies | 无需编译；`python -m aadp_tool`；可选 `pip install -e .`（见 `pyproject.toml`）；GitHub Actions CI 见 `.github/workflows/ci.yml` |
| C7 | Link to developer documentation/manual | `https://github.com/yangyu8891/aadp-tool`（仓库根 README.md、CONTRIBUTING.md、DATA_AVAILABILITY.md、AI_USAGE_DISCLOSURE.md 已就绪） |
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
