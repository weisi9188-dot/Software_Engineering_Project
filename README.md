# ChangeScope

> 基于 Git 历史挖掘的代码变更风险分析与审查决策支持系统
>
> 软件工程课程设计 · 四人小组 · 第五课成品已进入主线，第六课概要设计评审候选已形成

ChangeScope 面向多人 GitHub 协作场景：分析仓库历史提交和 Pull Request（PR）变更，提示历史上经常共同修改的文件，给出可解释的风险评分、审查员候选建议与人工反馈入口。实际评论、审批、合并和 CI 仍由 GitHub 完成；历史关联不等于缺陷，也不用于自动解决合并冲突。

## 当前状态

| 产物 | 当前状态 | 入口 |
| --- | --- | --- |
| 项目章程与治理 | v0.2 工作稿，已整合原技术方案；人工审批待补 | [项目章程](docs/project/project-charter.md)、[团队分工](docs/project/team-roles.md)、[风险登记](docs/project/risk-register.md) |
| 需求调研 | 有真实选题动机与事后回忆线索；**尚无真实外部访谈记录** | [调研报告与补证计划](docs/requirements/research/README.md) |
| 需求基线 | SRS v1.0、25 条编号需求（22 功能 + 3 非功能）、评审记录、变更记录；真实证据与部分 Review 待补 | [SRS](docs/requirements/SRS_v1.0.md)、[评审记录](docs/requirements/SRS_review_record.md)、[变更记录](docs/requirements/change-log.md)、[v1.0 发布说明](docs/release/v1.0-release-notes.md) |
| 用户故事与用例 | 25 条故事 Issue #1—#25 已创建并分配；22 个功能用例、3 个详细用例及活动图 | [用户故事总表](docs/requirements/user-stories.md)、[详细用例](docs/requirements/detailed-use-cases.md)、[全量用例图源](models/use-case-all.puml) |
| 分析规约与模型 | 18 个分析类及 CRC 卡、2 张状态图、3 张顺序图；自动检查通过，**人工评审签字待补** | [需求分析规约与模型包 v1.0](docs/analysis-modeling.md) |
| 需求追溯矩阵 v1 | 25 条需求逐项关联故事、用例/验证场景、模型元素和计划测试；真实调研证据列待补 | [追溯矩阵](docs/requirements/requirements-traceability.md) |
| 概要设计与 ADR | 第六课候选：模块化单体分层架构、数据库 ER、OpenAPI 3.1、4 条 ADR 与需求映射；**待真实评审签字** | [概要设计](docs/design/overview-design.md)、[数据库设计](docs/design/database-design.md)、[API 契约](docs/design/openapi.yaml)、[ADR 索引](docs/adr/README.md)、[评审记录](docs/design/review-record.md) |
| 技术原型与实验 | 本地 Git/SQLite 原型与离线排序实验可复现；不是完整 Web 系统 | [原型说明](prototype/README.md)、[实验汇总](docs/experiments/README.md) |

> **证据边界：** 当前需求是根据选题讨论、设计方案与事后回忆形成的待验证基线。不得把组内回忆写成正式访谈，不得声称评分或推荐已经提高审查效果。GitHub Release `v1.0` 是需求文档基线，不是可运行系统版本。

## 项目文档

- **需求与分析：** [SRS v1.0](docs/requirements/SRS_v1.0.md) · [用户故事 US01—US25](docs/requirements/user-stories.md) · [详细用例](docs/requirements/detailed-use-cases.md) · [追溯矩阵](docs/requirements/requirements-traceability.md) · [分析规约与模型](docs/analysis-modeling.md)
- **调研与证据：** [调研报告与补证计划](docs/requirements/research/README.md) · [立项证据与初步线索](docs/requirements/research/origin-evidence.md) · [访谈提纲与模板](docs/requirements/research/interview-kit.md) · [访谈记录目录](docs/requirements/interview-records/README.md)
- **项目管理：** [项目章程](docs/project/project-charter.md) · [团队分工](docs/project/team-roles.md) · [风险登记](docs/project/risk-register.md) · [需求评审记录](docs/requirements/SRS_review_record.md) · [需求变更记录](docs/requirements/change-log.md)
- **概要设计：** [概要设计规约](docs/design/overview-design.md) · [数据库设计](docs/design/database-design.md) · [OpenAPI 契约](docs/design/openapi.yaml) · [ADR 索引](docs/adr/README.md) · [设计评审记录](docs/design/review-record.md)
- **模型与实验：** `models/` 保存 Mermaid/PlantUML 图源，`docs/analysis-modeling.md` 与 `docs/requirements/detailed-use-cases.md` 负责展示与说明；[离线实验](docs/experiments/README.md) 保留可复算结果。
- **协作模板：** [.github/](.github/) 包含用户故事、需求变更 Issue 模板、PR 模板和自动测试工作流。

## 目录结构

```text
docs/
  project/             章程、分工、风险
  requirements/        SRS、详细用例、故事、追溯、评审、变更
    research/          调研入口、已有证据、访谈工具
    interview-records/ 真实访谈记录归档位置
  analysis-modeling.md 分析规约、完整 CRC 与内嵌模型
  design/              第六课概要设计、数据库 ER、OpenAPI 与评审记录
  adr/                 架构决策记录（一个决策一个文件）
  experiments/         离线实验说明与两份原始结果
  release/             v1.0 需求基线发布说明
models/                类图、状态图、顺序图、活动图、用例图源/预览
prototype/             本地历史分析、风险报告与文件核查原型
tests/                 原型、模型与文档一致性测试
examples/              虚构演示数据与逐文件核查演示
```

## 本地验证

要求 Python 3.10+（CI 使用 3.12）和 Git；原型仅依赖标准库。

```bash
python -m unittest discover -s tests -v
python -m prototype.cochange --input examples/sample_git_history.json --pr-files src/auth.py src/permissions.py
python -m examples.file_check_demo
```

`examples/sample_git_history.json` 为虚构数据，只用于演示与测试，不能作为调研或真实效果证据。真实仓库操作见 [原型说明](prototype/README.md)。

## 维护与协作规则

1. **单一事实来源：** 用户故事统一维护于 `user-stories.md`；风险编号与 SRS 对齐；实验说明合并于 `docs/experiments/README.md`。修改模型、故事或需求时同步追溯矩阵并运行测试。
2. **变更留痕：** 先建 Issue（故事用 `[Story]`，需求调整用 `[Change]`），从 `main` 新建分支，提交 PR；CI 与至少一名其他成员的真实 Review 通过后合并。不得直接推送 `main` 或倒签评审。
3. **证据真实：** 真实访谈、评审、测试和 AI 使用记录由小组据实填写；AI 可辅助整理、检查和生成草稿，但须声明用途与人工把关，不能代替需求确认、架构签字或答辩理解。
4. **当前优先事项：** 组织组内与教师真实评审，确认概要设计、数据库和 API 契约并取得签字；同时继续补真实调研证据与第五课教师签字，评审通过后再进入详细设计与迭代编码。
