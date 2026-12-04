# ChangeScope

> 基于 Git 历史挖掘的代码变更风险分析与审查决策支持系统
>
> 软件工程课程设计 · 四人小组 · 需求基线 v1.0 + 分析建模阶段

ChangeScope 面向多人 GitHub 协作：分析仓库历史提交与 Pull Request（PR），提示历史上经常共同修改的关联文件，给出可解释的风险评分和审查员候选建议。

**系统不做的事：** 不替代 GitHub 的代码评论、审批、合并与 CI，不自动解决冲突，也不把风险评分等同于缺陷结论。

## 当前状态

| 产物 | 位置 | 状态 |
|---|---|---|
| 需求规格 SRS 1.0 | [SRS_v1.0.md](docs/requirements/SRS_v1.0.md) | 已发布，对应 Release `v1.0` |
| 需求评审记录 | [SRS_review_record.md](docs/requirements/SRS_review_record.md) | 组内意见已记录，证据与 PR Review 待补 |
| 用例模型 | [models/](models/) | 22 个业务用例 + 3 份详细用例 |
| 用户故事 | [索引](docs/requirements/user-stories-index.md) · [全文](docs/requirements/user-stories.md) | 25 条，对应 Issue #1—#25 |
| 需求追溯 | [requirements-traceability.md](docs/requirements/requirements-traceability.md) | FR↔US↔UC↔TC，25 行 |
| 分析建模 | [analysis-modeling.md](docs/analysis-modeling.md) | 18 类、2 张状态图、3 张顺序图 |
| 变更通道 | [change-log.md](docs/requirements/change-log.md) | CR-001 已登记 |
| 算法原型 | [prototype/](prototype/) · [tests/](tests/) | 5 个单元测试 |

> **证据边界：** 需求来自设计方案与组内选题讨论，尚未完成正式真人访谈（REV-01）；不得把假设写成用户验证结论。

## 目录

```
docs/
  requirements/     SRS、评审记录、用例、追溯矩阵、故事、研究材料
  project/          分工、章程、风险登记
  release/          v1.0 发布说明
  demo/             课堂展示页
  analysis-modeling.md
models/             用例图、类图、状态图、顺序图、活动图
prototype/          共变更统计原型
tests/              单元测试
examples/           样例 Git 历史
.github/            Issue/PR 模板与 CI
```

## 关键入口

- 需求与评审：[SRS 1.0](docs/requirements/SRS_v1.0.md) · [评审记录](docs/requirements/SRS_review_record.md)
- 用例与场景：[详细用例](docs/requirements/detailed-use-cases.md) · [用例图](models/use-case-all.svg)
- 分析模型：[类图](models/class/class-diagram.mmd) · [状态图](models/state/) · [顺序图](models/sequence/)
- 调研材料：[research/](docs/requirements/research/) · [访谈模板](docs/requirements/interview-records/INTERVIEW_TEMPLATE.md)
- 课堂展示：[class3-demo.md](docs/demo/class3-demo.md)
- 发布记录：[GitHub Releases v1.0](https://github.com/weisi9188-dot/Software_Engineering_Project/releases/tag/v1.0)

## 编号体系

| 前缀 | 含义 | 示例 |
|---|---|---|
| `USxx` | 用户故事（01—22 功能，23—25 非功能） | US09 |
| `FR-xx` / `NFR-xx` | 功能 / 非功能需求 | FR-09 / NFR-01 |
| `UCxx` | 业务用例 | UC09 |
| `VT-NFRxx` / `TC-UCxx-nn` | 质量验证场景 / 计划测试 | TC-UC09-01 |
| `CR-xxx` | 需求变更记录 | CR-001 |

追溯链示例：`US09 → FR-09 → UC09 → 顺序图 → TC-UC09-01 → 调研证据（待补）`。

## 本地运行

```bash
python -m unittest discover -s tests -v
python -m prototype.cochange --input examples/sample_git_history.json --file src/auth.py --min-support 2
```

样例数据为虚构数据，不能作为调研证据或真实效果。

## 协作流程

1. 每个变更先开 Issue：故事用 `[Story]`，需求调整用 `[Change]`。
2. 从 `main` 新建分支，禁止直接 push 到 `main`。
3. 提交 PR，写明关联 Issue、验证方式和评审人；至少 1 人 Review 通过后合并。
4. 需求变更合并后在 [change-log.md](docs/requirements/change-log.md) 登记，并同步 FR / US / UC / 模型 / 测试。
5. 需求基线以 Release `v1.0` 为准，定稿后变更仍需 Issue + PR。
