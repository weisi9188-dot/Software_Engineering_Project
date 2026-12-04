# 用户故事索引（US01—US25）

> 25 条故事：22 条功能 + 3 条非功能。仓库内全文见 [user-stories.md](user-stories.md)，线上权威版本为 GitHub Issue #1—#25。
> 这些故事基于设计方案整理，**真实调研证据仍待补充**；不得把设计假设写成用户结论。

| 故事 | 标题 | 角色 | 需求/用例 | 优先级 | 负责人 | GitHub Issue |
|---|---|---|---|---|---|---|
| US01 | GitHub 第三方登录 | 团队成员 | FR-01 / UC01 | P0 | A | [#1](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/1) |
| US02 | 选择授权分析的仓库 | 质量管理员 | FR-02 / UC02 | P0 | A | [#2](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/2) |
| US03 | 初始化仓库历史数据 | 质量管理员 | FR-03 / UC03 | P0 | B | [#3](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/3) |
| US04 | 更新仓库分析数据 | 质量管理员 | FR-04 / UC04 | P0 | B | [#4](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/4) |
| US05 | 查看可分析的 PR 列表 | 开发人员 | FR-05 / UC05 | P0 | D | [#5](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/5) |
| US06 | 发起 PR 风险分析 | 开发人员 | FR-06 / UC06 | P0 | B | [#6](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/6) |
| US07 | 查看 PR 风险解释报告 | 开发人员 | FR-07 / UC07 | P0 | C | [#7](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/7) |
| US08 | 查看风险指标明细 | 代码审查员 | FR-08 / UC08 | P1 | C | [#8](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/8) |
| US09 | 查询历史关联文件 | 代码审查员 | FR-09 / UC09 | P0 | B | [#9](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/9) |
| US10 | 查看文件关联历史证据 | 代码审查员 | FR-10 / UC10 | P0 | C | [#10](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/10) |
| US11 | 比较 PR 不同版本的风险变化 | 开发人员 | FR-11 / UC11 | P1 | C | [#11](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/11) |
| US12 | 查看个人 PR 风险记录 | 开发人员 | FR-12 / UC12 | P1 | D | [#12](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/12) |
| US13 | 查看待审查 PR 风险排序 | 代码审查员 | FR-13 / UC13 | P1 | C | [#13](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/13) |
| US14 | 查看审查员推荐结果 | 代码审查员或质量管理员 | FR-14 / UC14 | P1 | B | [#14](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/14) |
| US15 | 查看审查员推荐依据 | 代码审查员或质量管理员 | FR-15 / UC15 | P1 | B | [#15](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/15) |
| US16 | 记录风险提示有效性反馈 | 代码审查员 | FR-16 / UC16 | P0 | A | [#16](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/16) |
| US17 | 记录关联文件核查结果 | 代码审查员 | FR-17 / UC17 | P1 | C | [#17](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/17) |
| US18 | 查看项目风险趋势 | 质量管理员 | FR-18 / UC18 | P1 | C | [#18](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/18) |
| US19 | 配置风险指标权重 | 质量管理员 | FR-19 / UC19 | P0 | A | [#19](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/19) |
| US20 | 比较不同规则版本的评分结果 | 质量管理员 | FR-20 / UC20 | P1 | B | [#20](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/20) |
| US21 | 查看风险反馈统计 | 质量管理员 | FR-21 / UC21 | P1 | A | [#21](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/21) |
| US22 | 导出项目风险分析报告 | 质量管理员 | FR-22 / UC22 | P2 | A | [#22](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/22) |
| US23 | 风险分析性能 | 开发人员 | NFR-01 / VT-NFR01 | 待确认 | D | [#23](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/23) |
| US24 | 权限与数据安全 | 质量管理员 | NFR-02 / VT-NFR02 | 待确认 | D | [#24](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/24) |
| US25 | 外部服务故障下的可用性 | 代码审查员 | NFR-03 / VT-NFR03 | 待确认 | D | [#25](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/25) |

## 使用说明

1. 每条故事在 GitHub Issue 中有完整“作为/我想/以便”和 Given/When/Then；仓库内全文见 [user-stories.md](user-stories.md)。
2. `story` 标签覆盖全部 25 条，`nonfunctional` 覆盖 US23—US25。
3. 调研证据补齐后，回填到对应 Issue 的“真实调研证据链接”，并同步本表说明。
