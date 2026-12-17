# ChangeScope

> 基于 Git 历史挖掘的代码变更风险分析与审查决策支持系统
>
> 软件工程课程设计项目 · 四人小组 · 当前处于需求基线与分析建模阶段

ChangeScope 面向多人 GitHub 协作场景：分析仓库历史提交与 Pull Request（PR）变更，提示历史上经常共同修改的关联文件，给出可解释的风险评分和审查员候选建议，帮助团队合理分配代码审查精力。

**系统不做的事：** 不替代 GitHub 的代码评论、审批、合并与 CI，不自动解决合并冲突，也不把风险评分等同于缺陷结论。

## 当前状态

| 产物 | 位置 | 状态 |
|---|---|---|
| 立项与技术方案 | [ChangeScope_Design.md](ChangeScope_Design.md) | 完成，随需求演进同步 |
| 需求调研材料 | [docs/requirements/research/](docs/requirements/research/) | 真实访谈证据延期补充（REV-01） |
| SRS 1.0 | [需求规格](docs/requirements/SRS_v1.0.md) · [评审记录](docs/requirements/SRS_review_record.md) | 组内评审结论已记录，正式交付见 [GitHub Releases](https://github.com/weisi9188-dot/Software_Engineering_Project/releases) |
| 用例模型 | [models/](models/) | 22 个功能用例 + 3 份详细用例 |
| 用户故事 | [docs/requirements/issue-drafts/](docs/requirements/issue-drafts/) | 25 条草稿（22 功能 + 3 非功能） |
| 需求追溯矩阵 v1 | [docs/requirements/requirements-traceability.md](docs/requirements/requirements-traceability.md) | 25 条需求逐项关联模型元素和计划测试 |
| 分析建模 v1.0 | [docs/analysis-modeling.md](docs/analysis-modeling.md) | 领域类图、状态图和关键用例顺序图 |
| 需求变更通道 | [.github/ISSUE_TEMPLATE/change_request.yml](.github/ISSUE_TEMPLATE/change_request.yml) + [变更记录](docs/requirements/change-log.md) | 已建立 |
| PR 文件核查原型 | [演示命令和架构](prototype/README.md) · [测试](tests/) · [双仓库排序实验](docs/experiments/ranking-by-file-type.md) | 核对固定版本的候选路径，保留改名证据，逐文件登记核查结论 |

> **证据边界：** 当前需求来自设计方案与组内选题讨论，尚不能声称已完成外部真实用户访谈。任何“用户验证”结论都必须有对应的访谈记录链接，不得补写或编造。

## 文档索引

- 需求规格：[SRS 1.0](docs/requirements/SRS_v1.0.md) · [发布说明](docs/release/v1.0-release-notes.md)
- 用例与场景：[三个详细用例及活动图](docs/requirements/detailed-use-cases.md)、[用例图源](models/use-case-all.puml)
- 用户故事索引：[user-stories-index.md](docs/requirements/user-stories-index.md)
- 需求追溯：[requirements-traceability.md](docs/requirements/requirements-traceability.md)
- 分析建模：[analysis-modeling.md](docs/analysis-modeling.md)
- 需求变更：[change-log.md](docs/requirements/change-log.md)
- 项目治理：[项目章程草案](docs/project/project-charter-draft.md)、[团队分工](docs/project/team-roles.md)、[风险登记](docs/project/risk-register.md)
- 课堂展示：[CLASS3_DEMO.md](CLASS3_DEMO.md)、[START_HERE.md](START_HERE.md)

## 编号体系

| 前缀 | 含义 | 示例 |
|---|---|---|
| `USxx` | 用户故事（`US01`—`US22` 功能，`US23`—`US25` 非功能） | `US09` 查询历史关联文件 |
| `FR-xx` | 功能需求 | `FR-09` |
| `UCxx` | 业务用例 | `UC09` |
| `NFR-xx` | 非功能需求（不是故事编号） | `NFR-01` 性能 |
| `VT-NFRxx` / `TC-UCxx-nn` | 质量验证场景 / 计划测试 | `TC-UC09-01` |
| `CR-xxx` | 需求变更记录 | `CR-001` |

追溯链示例：`US09 → FR-09 → UC09 → 顺序图 UC09 → TC-UC09-01 → 访谈证据（待补）`。

## 本地运行

原型只依赖 Python 标准库（建议 3.11+）：

```bash
python -m unittest discover -s tests -v
python -m prototype.cochange --input examples/sample_git_history.json --file src/auth.py --min-support 2
python -m prototype.cochange --input examples/sample_git_history.json --pr-files src/auth.py src/permissions.py
```

`examples/sample_git_history.json` 为虚构测试数据。用已合并 PR 的真实版本演示同步、分析和读报告，请见[原型使用说明](prototype/README.md)。本地文件建议已可运行，网页版、GitHub OAuth 和综合风险评估仍待实现。

## 协作流程

1. 每个变更先开 Issue：需求故事用 `[Story]` 模板，需求调整用 `[Change]` 模板。
2. 从 `main` 新建分支（如 `docs/xxx`、`feature/xxx`），禁止直接 push 到 `main`。
3. 提交 PR，写明关联 Issue、验证方式与人工评审人；至少 1 位组员 Review 通过后合并。
4. 需求变更合并后，在 [change-log.md](docs/requirements/change-log.md) 登记，并同步受影响的 FR / US / UC / 模型 / 测试。
5. 需求基线以 GitHub Release `v1.0` 为准；定稿后变更仍需走 Issue + PR。

> 评审口径：**可测试**（每条需求能变成一条测试）、**完整**（干系人都有对应需求）、**一致**（需求之间不冲突）。
