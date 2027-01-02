# ChangeScope

> 基于 Git 历史挖掘的代码变更风险分析与审查决策支持系统
>
> 软件工程课程设计 · 四人小组 · 第六课概要设计评审候选已形成，第 7 课详细设计、迭代计划与测试计划评审候选已形成

ChangeScope 面向多人 GitHub 协作场景：分析仓库历史提交和 Pull Request（PR）变更，提示历史上经常共同修改的文件，给出可解释的风险评分、审查员候选建议与人工反馈入口。实际评论、审批、合并和 CI 仍由 GitHub 完成；历史关联不等于缺陷，也不用于自动解决合并冲突。

## 当前状态

| 产物 | 当前状态 | 入口 |
| --- | --- | --- |
| 项目章程与治理 | v0.2 工作稿，已整合原技术方案；人工审批待补 | [项目章程](docs/project/project-charter.md)、[团队分工](docs/project/team-roles.md)、[风险登记](docs/project/risk-register.md) |
| 需求调研 | 有真实选题动机与事后回忆线索；**尚无真实外部访谈记录** | [调研报告与补证计划](docs/requirements/research/README.md) |
| 需求基线 | SRS v1.0、25 条编号需求（22 功能 + 3 非功能）、评审记录、变更记录；真实证据与部分 Review 待补 | [SRS](docs/requirements/SRS_v1.0.md)、[评审记录](docs/requirements/SRS_review_record.md)、[变更记录](docs/requirements/change-log.md)、[v1.0 发布说明](docs/release/v1.0-release-notes.md) |
| 用户故事与用例 | 25 条故事 Issue #1—#25 已创建并分配；22 个功能用例、3 个详细用例及活动图 | [用户故事总表](docs/requirements/user-stories.md)、[详细用例](docs/requirements/detailed-use-cases.md)、[全量用例图源](models/use-case-all.puml) |
| 分析规约与模型 | 18 个分析类及 CRC 卡、2 张状态图、3 张顺序图；C 已评审，A 已复核 UC06，待第二位独立评审人与教师签字 | [需求分析规约与模型包 v1.0](docs/analysis-modeling.md) |
| 需求追溯矩阵 v1 | 25 条需求逐项关联故事、用例/验证场景、模型元素和计划测试；真实调研证据列待补 | [追溯矩阵](docs/requirements/requirements-traceability.md) |
| 概要设计与 ADR | 第六课候选：模块化单体、数据库 ER、OpenAPI 3.1、4 条 ADR 与需求映射。A 已签署个人意见，暂缓定稿 | [概要设计总入口](docs/design/overview-design.md) · [ADR 决策](docs/adr/) |
| 详细设计与迭代准备 | 第 7 课候选：`history`/`analysis` 构件级详细设计、部署图、M1/M2（合计两周）迭代计划、测试计划和评审记录；余浩然建议修改后复核，王耀增的结论为“修改后通过”。修订复核及教师签字待完成。两项 Milestone 已关联 9 条 Issue，日期待确认 | [详细设计](docs/design/detailed-design.md) · [概要设计部署图](docs/design/overview-design.md#6-部署与运行视图) · [迭代计划](docs/project/iteration-plan.md) · [测试计划](docs/design/test-plan.md) · [第7课评审记录](docs/design/review-record-07.md) |
| 技术原型与实验 | 本地 Git/SQLite 原型与离线排序实验可复现；不是完整 Web 系统 | [原型说明](prototype/README.md)、[实验汇总](docs/experiments/README.md) |

> **证据边界：** 当前需求是根据选题讨论、设计方案与事后回忆形成的待验证基线。不得把组内回忆写成正式访谈，不得声称评分或推荐已经提高审查效果。GitHub Release `v1.0` 是需求文档基线，不是可运行系统版本。第 7 课计划中的日期为初拟，须经教师确认；GitHub Milestones 是否已创建以仓库页面为准。

## 项目文档

- **需求与分析：** [SRS v1.0](docs/requirements/SRS_v1.0.md) · [用户故事 US01—US25](docs/requirements/user-stories.md) · [详细用例](docs/requirements/detailed-use-cases.md) · [追溯矩阵](docs/requirements/requirements-traceability.md) · [分析规约与模型](docs/analysis-modeling.md)
- **调研与证据：** [调研报告与补证计划](docs/requirements/research/README.md) · [立项证据与初步线索](docs/requirements/research/origin-evidence.md) · [访谈提纲与模板](docs/requirements/research/interview-kit.md) · [访谈记录目录](docs/requirements/interview-records/README.md)
- **项目管理：** [项目章程](docs/project/project-charter.md) · [团队分工](docs/project/team-roles.md) · [风险登记](docs/project/risk-register.md) · [需求评审记录](docs/requirements/SRS_review_record.md) · [需求变更记录](docs/requirements/change-log.md)
- **概要设计：** [概要设计规约](docs/design/overview-design.md)（含数据库设计、OpenAPI 与 ADR 的入口） · [设计评审记录](docs/design/review-record.md)
- **详细设计与迭代准备：** [构件级详细设计](docs/design/detailed-design.md) · [迭代计划与 Milestone 规划](docs/project/iteration-plan.md) · [测试计划](docs/design/test-plan.md) · [第7课评审记录](docs/design/review-record-07.md)
- **模型与实验：** `models/` 保存类图、状态图、顺序图、活动图、用例图及构件/部署图源，`docs/analysis-modeling.md` 与 `docs/requirements/detailed-use-cases.md` 负责展示与说明；[离线实验](docs/experiments/README.md) 保留可复算结果。
- **协作模板：** [.github/](.github/) 包含用户故事、需求变更 Issue 模板、PR 模板和自动测试工作流。

## 目录结构

```text
docs/
  project/             章程、分工、风险、迭代计划与 Milestone 规划
  requirements/        SRS、详细用例、故事、追溯、评审、变更
    research/          调研入口、已有证据、访谈工具
    interview-records/ 真实访谈记录归档位置
  analysis-modeling.md 分析规约、完整 CRC 与内嵌模型
  design/              概要设计、详细设计、测试计划、数据库 ER、OpenAPI 与评审记录
  adr/                 架构决策记录（一个决策一个文件）
  experiments/         离线实验说明与两份原始结果
  release/             v1.0 需求基线发布说明
.github/               用户故事/需求变更模板、PR 模板、CI 与 Milestones 配置
models/                类图、状态图、顺序图、活动图、用例图、构件图、部署图源/预览
prototype/             本地历史分析、风险报告与文件核查原型
scripts/               GitHub Milestone 同步等辅助脚本
tests/                 原型、模型与文档一致性测试
examples/              虚构演示数据与逐文件核查演示
```

## 本地验证

要求 Python 3.10+（CI 使用 3.12）和 Git；原型仅依赖标准库。

```bash
python -m unittest discover -s tests -v
python -m prototype.cochange --input examples/sample_git_history.json --pr-files src/auth.py src/permissions.py
python -m examples.file_check_demo
python scripts/sync_github_milestones.py   # 仅展示 GitHub Milestone 计划，不写 GitHub
```

`examples/sample_git_history.json` 为虚构数据，只用于演示与测试，不能作为调研或真实效果证据。真实仓库操作见 [原型说明](prototype/README.md)。

## 维护与协作规则

1. **单一事实来源：** 用户故事统一维护于 `user-stories.md`；风险编号与 SRS 对齐；实验说明合并于 `docs/experiments/README.md`。修改模型、故事或需求时同步追溯矩阵并运行测试。
2. **变更留痕：** 先建 Issue（故事用 `[Story]`，需求调整用 `[Change]`），从 `main` 新建分支，提交 PR；CI 与至少一名其他成员的真实 Review 通过后合并。不得直接推送 `main` 或倒签评审。
3. **证据真实：** 真实访谈、评审、测试和 AI 使用记录由小组据实填写；AI 可辅助整理、检查和生成草稿，但须声明用途与人工把关，不能代替需求确认、架构签字或答辩理解。
4. **当前优先事项：** 按[第六课评审单](docs/design/review-record.md)和[第七课评审单](docs/design/review-record-07.md)修订并复核，补齐其他评审意见与教师签字。[M1](https://github.com/weisi9188-dot/Software_Engineering_Project/milestone/1)、[M2](https://github.com/weisi9188-dot/Software_Engineering_Project/milestone/2) 已创建，需核实投入和验收安排。真实调研和历史同伴评审证据继续跟踪。
