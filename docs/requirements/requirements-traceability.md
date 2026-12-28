# ChangeScope 需求追溯矩阵 v1

> 本矩阵对应 [SRS v1.0](SRS_v1.0.md)和[分析建模 v1.0](../analysis-modeling.md)，按 **需求 ID ↔ 用户故事 ↔ 用例或非功能验证 ↔ 模型元素 ↔ 计划测试** 逐项关联。
> 真实调研补证按 REV-01 延期。`TC-*` 是计划测试编号，已运行的原型测试见下方执行证据。`tests/test_docs.py` 自动检查 25 条需求、用户故事、模型元素和计划测试编号的结构完整性；自动检查不替代真人评审或真实测试结果。
> 第六课概要设计到需求的映射见 [概要设计第 7 节](../design/overview-design.md)，数据库与 API 的细化不改变本矩阵的需求编号。
> 第 7 课实现级测试计划（`UT-*`、`IT-*`、`CT-*`、`E2E-*`、`PT-*` 等）见 [测试计划](../design/test-plan.md)；本矩阵的 `TC-*` 保持需求级编号，实现后把脚本和结果回填到本表。

| 需求编号 | 用户故事 | 用例/验证场景 | 模型元素 | 计划测试 | 真实调研证据 |
|---|---|---|---|---|---|
| `FR-01` | [US01 #1](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/1) | `UC01` | [类图][class] `User.login()`、`ProjectMembership` | `TC-UC01-01` | 待补充 |
| `FR-02` | [US02 #2](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/2) | `UC02` | [类图][class] `Project.addRepository()`、`Repository`、`ProjectMembership.checkPermission()` | `TC-UC02-01`、CT-REPO-01、IT-REPO-01 | 待补充 |
| `FR-03` | [US03 #3](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/3) | `UC03` | [类图][class] `Repository.syncHistory()`、`Commit`、`ChangedFile`、`CoChangeRelation` | `TC-UC03-01` | 待补充 |
| `FR-04` | [US04 #4](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/4) | `UC04` | [类图][class] `Repository.lastSyncedAt`、`Commit.sha`、`CoChangeRelation` | `TC-UC04-01` | 待补充 |
| `FR-05` | [US05 #5](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/5) | `UC05` | [类图][class] `Repository` 与 `PullRequest` 的一对多关系、`PullRequest.state` | `TC-UC05-01` | 待补充 |
| `FR-06` | [US06 #6](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/6) | [UC06][uc06] | [类图][class] `AnalysisJob` 与 `RiskAssessment` 的 `1 → 0..1` 关系、[任务状态图][job] `Running → Failed` 及重试和放弃、[UC06 顺序图][seq06] 固定四项输入并保存报告 | `TC-UC06-01`、`TC-UC06-02`、`TC-UC06-03`、`TC-UC06-04`、IT-ANALYSIS-04/05/06 | 待补充 |
| `FR-07` | [US07 #7](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/7) | `UC07` | [类图][class] `RiskAssessment.score`、`RiskAssessment.level`、`RiskFactor.contribution` | `TC-UC07-01`、UT-SCORE-02、IT-POLICY-01 | 待补充 |
| `FR-08` | [US08 #8](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/8) | `UC08` | [类图][class] `RiskFactor.rawValue`、`RiskFactor.normalizedValue`、`RiskFactor.weight`、`RiskFactor.contribution` | `TC-UC08-01`、UT-SCORE-02、IT-POLICY-01 | 待补充 |
| `FR-09` | [US09 #9](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/9) | [UC09][uc09] | [类图][class] `ChangedFile`、`FileHistory`、`CoChangeRelation.strength`、[UC09 顺序图][seq09] 查询、过滤与排序 | `TC-UC09-01`、`TC-UC09-02`、`TC-UC09-03`、`TC-UC09-04`、UT-SCORE-02 | 待补充 |
| `FR-10` | [US10 #10](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/10) | `UC10` | [类图][class] `CoChangeRelation`、`Commit.sha`、`Commit.committedAt`、`ChangedFile`、[UC09 顺序图][seq09] 返回提交 SHA 与时间 | `TC-UC10-01` | 待补充 |
| `FR-11` | [US11 #11](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/11) | `UC11` | [类图][class] `PullRequest` 与 `RiskAssessment` 的 `headSha/baseSha`、[报告状态图][report] `Current → Stale` | `TC-UC11-01` | 待补充 |
| `FR-12` | [US12 #12](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/12) | `UC12` | [类图][class] `PullRequest` 与 `RiskAssessment` 的一对多关系、`RiskAssessment.createdAt`、`ProjectMembership` | `TC-UC12-01` | 待补充 |
| `FR-13` | [US13 #13](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/13) | `UC13` | [类图][class] `PullRequest.state`、`RiskAssessment.score` | `TC-UC13-01` | 待补充 |
| `FR-14` | [US14 #14](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/14) | `UC14` | [类图][class] `ReviewerRecommendation.rank`、`ReviewerRecommendation.matchScore`、`ReviewerProfile`、`ProjectMembership` | `TC-UC14-01` | 待补充 |
| `FR-15` | [US15 #15](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/15) | `UC15` | [类图][class] `ReviewerRecommendation.reason`、`ReviewerProfile.fileExperience`、`ReviewerProfile.currentLoad` | `TC-UC15-01` | 待补充 |
| `FR-16` | [US16 #16](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/16) | `UC16` | [类图][class] `RiskFeedback.reportId`、`RiskFeedback.scope`、`RiskFeedback.verdict`、`RiskFeedback.comment` | `TC-UC16-01` | 待补充 |
| `FR-17` | [US17 #17](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/17) | `UC17` | [类图][class] `RiskFeedback` 的报告 ID、候选路径、核查人、结论、时间，及其与 `RiskAssessment`、`User` 的关系 | `TC-UC17-01` | 待补充 |
| `FR-18` | [US18 #18](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/18) | `UC18` | [类图][class] `Project`、`RiskAssessment.level`、`RiskAssessment.createdAt`、`EvaluationReport.period` | `TC-UC18-01` | 待补充 |
| `FR-19` | [US19 #19](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/19) | [UC19][uc19] | [类图][class] `RiskRuleSet`、`RuleVersion.validateWeights()`、[UC19 顺序图][seq19] 校验权限与权重并生成规则版本 | `TC-UC19-01`、`TC-UC19-02`、`TC-UC19-03`、`TC-UC19-04`、UT-SCORE-03、IT-POLICY-01 | 待补充 |
| `FR-20` | [US20 #20](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/20) | `UC20` | [类图][class] `RiskAssessment.snapshotId`、`RiskAssessment.ruleVersionId`、`RuleVersion`、[UC19 顺序图][seq19] 用固定快照比较两版评分 | `TC-UC20-01` | 待补充 |
| `FR-21` | [US21 #21](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/21) | `UC21` | [类图][class] `RiskFeedback.verdict`、`RiskFeedback.createdAt`、`EvaluationReport.metrics` | `TC-UC21-01` | 待补充 |
| `FR-22` | [US22 #22](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/22) | `UC22` | [类图][class] `Project` 与 `EvaluationReport` 的一对多关系、`EvaluationReport.generate()` | `TC-UC22-01` | 待补充 |
| `NFR-01` | [US23 #23](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/23) | `VT-NFR01` | [类图][class] `Repository.syncHistory()`、[UC06 顺序图][seq06] 按固定输入查找并复用任务或报告 | `TC-NFR01-01`、PT-NFR01-01/02/03 | 待补充 |
| `NFR-02` | [US24 #24](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/24) | `VT-NFR02` | [类图][class] `ProjectMembership.checkPermission()`、[UC06][seq06]、[UC19][seq19] 顺序图中的未授权分支 | `TC-NFR02-01`、CT-AUTH-01、IT-ANALYSIS-04、ST-NFR02-01 | 待补充 |
| `NFR-03` | [US25 #25](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/25) | `VT-NFR03` | [任务状态图][job] 超时进入 `Failed` 并允许重试、[类图][class] `Repository.lastSyncedAt`、`RiskAssessment.createdAt` 为界面更新时间提供字段 | `TC-NFR03-01` | 待补充 |

[class]: ../../models/class/class-diagram.mmd
[job]: ../../models/state/analysis-job.mmd
[report]: ../../models/state/risk-assessment.mmd
[seq06]: ../../models/sequence/UC06-risk-analysis.mmd
[seq09]: ../../models/sequence/UC09-cochange-query.mmd
[seq19]: ../../models/sequence/UC19-rule-config.mmd
[uc06]: detailed-use-cases.md#uc06-发起-pr-风险分析
[uc09]: detailed-use-cases.md#uc09-查询历史关联文件
[uc19]: detailed-use-cases.md#uc19-配置风险指标权重

## 课堂演示追溯链

```text
FR-09 查询历史关联文件
  ↔ US09 / Issue #9
  ↔ UC09 查询历史关联文件
  ↔ 类图 CoChangeRelation.strength / UC09 顺序图 查询、过滤与排序
  ↔ TC-UC09-01 计划验收样例：N(A)=25, N(A,B)=18 → 关联值 0.72
```

25/18 是人工构造的验收样本。该行真实调研证据待补。

## 原型测试执行证据

| 需求与用例 | 具体模型元素 | 验证证据与范围 |
|---|---|---|
| FR-03 / UC03 初始化，FR-04 / UC04 更新历史 | `Repository`、`Commit`、`ChangedFile`、`CoChangeRelation` | [Git 集成测试](../../tests/test_history.py)和[快照测试](../../tests/test_pr_review.py)检查真实路径、重复同步和仅提取新增提交的文件清单。当前入口为本地 Git。 |
| FR-06 / UC06 发起分析 | [任务状态][job]、[分析顺序][seq06]、[类图][class]中的 `AnalysisJob → 0..1 RiskAssessment` | [报告测试](../../tests/test_pr_review.py)已验证固定输入复用与失败无报告。[模型一致性测试](../../tests/test_models.py)检查正文和图源同步。`TC-UC06-04` 的任务超时与状态转换仍待实现和验证。 |
| FR-09 / UC09 查询关联文件 | `FileHistory`、`ChangedFile`、`CoChangeRelation`、[UC09 查询顺序](../../models/sequence/UC09-cochange-query.mmd) | [PR 推荐测试](../../tests/test_pr_review.py)检查排除本次变更、多个来源合并、阈值、排序和证据不足提示。 |
| FR-10 / UC10 查看证据 | `CoChangeRelation`、`Commit`、`ChangedFile`，对应 UC09 顺序图末段 | [证据代码](../../prototype/recommend.py)和[报告存储](../../prototype/review_store.py)提供来源、比例、SHA 与真实提交时间。前端证据页面待实现。 |
| FR-11 / UC11 版本变化 | [报告状态](../../models/state/risk-assessment.mmd)中的 `Current → Stale`，`PullRequest` 和报告的 head/base SHA | [报告测试](../../tests/test_pr_review.py)验证仅 head 或仅 base 变化也可识别过期，重新分析后保留旧记录。风险分数版本对比仍待实现。 |
| FR-17 / UC17 逐文件登记核查 | [类图](../../models/class/class-diagram.mmd)中的 `RiskFeedback` 记录报告、候选路径、核查人、结论及时间，并关联 `User` | [逐文件测试](../../tests/test_file_checks.py)覆盖同报告两个不同结论、改判留痕、多人独立登记、新版本不继承旧结论及拒绝非候选路径。[课堂演示](../../examples/file_check_demo.py)可本地复跑。在线身份认证待实现。 |

## 变更维护规则

- 需求首次编号后尽量保持稳定。取消的需求保留编号并标记 `Removed`，不循环使用。
- 新增或变更需求应开变更Issue（`[Change]` 模板），说明受影响的故事、用例、模型、测试及评审人，合并后登记到 [change-log.md](change-log.md)。
- 收集真实用户反馈后把证据列改为真实仓库相对路径，引用具体访谈条目；避免写“很多人说”。
- 实现计划测试后，补上测试编号、脚本与执行结果的对应关系。
- 小组确认结论记入 [需求评审记录](SRS_review_record.md)，提交经同伴 Review 的 PR 合并后发布 Release `v1.0`。

## 口头反馈对应关系补充（不作为已确认的用户故事）

| 事后回忆线索 | 问题类型 | 对应候选需求 | 证据级别 |
|---|---|---|---|
| OR-02、OR-04 | PR审查繁琐 | FR-05、FR-07、FR-09等，重点关注审查信息与风险解释 | 组员事后回忆；需原受访者核对，关联功能未验证 |
| OR-04 | Git合并冲突 | `CR-CAND-01` PR合并状态提示（仅候选扩展） | 组员事后回忆；尚未证明需新功能，尚未进入FR/UC编号 |

**禁止将OR-04视为所有受访者的逐字原话或统计证明。** 原始当场记录不存在，后续同学核对证据如取得，需补充链接和真实日期。
