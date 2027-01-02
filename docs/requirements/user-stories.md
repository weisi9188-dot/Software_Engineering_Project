# ChangeScope 用户故事（US01—US25）

> 本文件是仓库内 25 条用户故事的单一维护入口，已合并原 `issue-drafts/USxx.md` 与 `user-stories-index.md`。
> GitHub 上对应 Issue **#1—#25** 已全部创建并分配负责人；`US01—US22` 为功能故事，`US23—US25` 为性能、安全、可用性非功能故事。
> 当前所有故事仍是待真实调研核实的候选需求，Issue 保持 open 待后续实现；验收标准用于需求基线与后续测试设计，不代表功能已经通过验收。

> 2026-12-25，余浩然为 US01、US02、US16、US19、US21、US22 补充验收意见。意见用于后续场景设计，实际访谈、非作者评审和执行结果分别留证。

## 编号与维护规则

- 故事编号 `USxx` 对应需求 `FR-xx`/`NFR-xx`；功能故事另对应 `UCxx`，非功能故事对应验证场景 `VT-NFRxx`。
- 新增或变更需求先开 `[Change]` Issue，再经 PR 同步本文件、[SRS](SRS_v1.0.md)、[追溯矩阵](requirements-traceability.md)、模型与测试。
- 真实访谈完成后，将证据登记到 [访谈记录目录](interview-records/README.md)，并在对应故事、Issue 和追溯矩阵中填入真实证据链接。

## 总览

| 故事 | 标题 | 类型 | 需求 / 用例或验证场景 | 优先级 | GitHub Issue | 当前负责人 |
|---|---|---|---|---|---|---|
| US01 | GitHub 第三方登录 | 功能 | FR-01 / UC01 | P0 | [#1](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/1) | @weisi9188-dot |
| US02 | 选择授权分析的仓库 | 功能 | FR-02 / UC02 | P0 | [#2](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/2) | @weisi9188-dot |
| US03 | 初始化仓库历史数据 | 功能 | FR-03 / UC03 | P0 | [#3](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/3) | @wyz-water |
| US04 | 更新仓库分析数据 | 功能 | FR-04 / UC04 | P0 | [#4](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/4) | @wyz-water |
| US05 | 查看可分析的 PR 列表 | 功能 | FR-05 / UC05 | P0 | [#5](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/5) | @NikaidoHiro926 |
| US06 | 发起 PR 风险分析 | 功能 | FR-06 / UC06 | P0 | [#6](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/6) | @wyz-water |
| US07 | 查看 PR 风险解释报告 | 功能 | FR-07 / UC07 | P0 | [#7](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/7) | @waibibabo999 |
| US08 | 查看风险指标明细 | 功能 | FR-08 / UC08 | P1 | [#8](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/8) | @waibibabo999 |
| US09 | 查询历史关联文件 | 功能 | FR-09 / UC09 | P0 | [#9](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/9) | @wyz-water |
| US10 | 查看文件关联历史证据 | 功能 | FR-10 / UC10 | P0 | [#10](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/10) | @waibibabo999 |
| US11 | 比较 PR 不同版本的风险变化 | 功能 | FR-11 / UC11 | P1 | [#11](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/11) | @waibibabo999 |
| US12 | 查看个人 PR 风险记录 | 功能 | FR-12 / UC12 | P1 | [#12](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/12) | @NikaidoHiro926 |
| US13 | 查看待审查 PR 风险排序 | 功能 | FR-13 / UC13 | P1 | [#13](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/13) | @waibibabo999 |
| US14 | 查看审查员推荐结果 | 功能 | FR-14 / UC14 | P1 | [#14](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/14) | @wyz-water |
| US15 | 查看审查员推荐依据 | 功能 | FR-15 / UC15 | P1 | [#15](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/15) | @wyz-water |
| US16 | 记录风险提示有效性反馈 | 功能 | FR-16 / UC16 | P0 | [#16](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/16) | @weisi9188-dot |
| US17 | 记录关联文件核查结果 | 功能 | FR-17 / UC17 | P1 | [#17](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/17) | @waibibabo999 |
| US18 | 查看项目风险趋势 | 功能 | FR-18 / UC18 | P1 | [#18](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/18) | @waibibabo999 |
| US19 | 配置风险指标权重 | 功能 | FR-19 / UC19 | P0 | [#19](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/19) | @weisi9188-dot |
| US20 | 比较不同规则版本的评分结果 | 功能 | FR-20 / UC20 | P1 | [#20](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/20) | @wyz-water |
| US21 | 查看风险反馈统计 | 功能 | FR-21 / UC21 | P1 | [#21](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/21) | @weisi9188-dot |
| US22 | 导出项目风险分析报告 | 功能 | FR-22 / UC22 | P2 | [#22](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/22) | @weisi9188-dot |
| US23 | 风险分析性能（非功能） | 非功能·性能 | NFR-01 / VT-NFR01 | 待确认 | [#23](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/23) | @NikaidoHiro926 |
| US24 | 权限与数据安全（非功能） | 非功能·安全 | NFR-02 / VT-NFR02 | 待确认 | [#24](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/24) | @NikaidoHiro926 |
| US25 | 外部服务故障下的可用性（非功能） | 非功能·可用性 | NFR-03 / VT-NFR03 | 待确认 | [#25](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/25) | @NikaidoHiro926 |

## 故事与验收标准

## US01 GitHub 第三方登录

**映射：** FR-01 · UC01 · TC-UC01-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#1](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/1) ｜ **当前负责人：** @weisi9188-dot

**用户故事：** 作为ChangeScope 团队成员，我想通过 GitHub 身份认证进入系统，并获取本人获准访问的项目范围，以便不必额外维护课程项目密码。

**验收标准：**

- **Given**：用户尚未登录且 GitHub OAuth 可用。
- **When**：用户完成 GitHub 授权。
- **Then**：系统创建有效会话，仅展示其获授权项目；取消授权时不创建会话。

**需求负责人验收意见（余浩然签字，2026-12-25）**　登录后只展示本人有权访问的项目。取消授权或回调校验失败不建立会话。退出后原会话不能再读取报告。

**调研证据：** 待补充（REV-01）。

## US02 选择授权分析的仓库

**映射：** FR-02 · UC02 · TC-UC02-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#2](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/2) ｜ **当前负责人：** @weisi9188-dot

**用户故事：** 作为质量管理员，我想选择一个当前账户有访问权限的 GitHub 仓库作为分析对象，以便确定分析范围并限制越权读取。

**验收标准：**

- **Given**：质量管理员已登录并具备仓库访问许可。
- **When**：选择仓库并确认。
- **Then**：系统记录仓库标识、授权范围及操作者；无权限仓库被拒绝。

**需求负责人验收意见（余浩然签字，2026-12-25）**　质量管理员选择仓库时，服务端核实本人对该仓库的权限。拒绝越权、重复绑定和撤权后访问，按[第七课评审单](../design/review-record-07.md)第 4.1 节统一状态字段。

**调研证据：** 待补充（REV-01）。

## US03 初始化仓库历史数据

**映射：** FR-03 · UC03 · TC-UC03-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#3](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/3) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为质量管理员，我想采集指定仓库的历史提交与变更文件元数据，建立分析索引，以便为文件关联挖掘提供可靠输入。

**验收标准：**

- **Given**：仓库已授权且历史数据尚未初始化。
- **When**：发起初始化。
- **Then**：显示任务状态；成功时保存采集范围和最后处理提交，失败时保留错误原因。

**调研证据：** 待补充（REV-01）。

## US04 更新仓库分析数据

**映射：** FR-04 · UC04 · TC-UC04-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#4](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/4) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为质量管理员，我想同步新提交并更新文件共变更索引，以便分析结果能够跟上仓库变化。

**验收标准：**

- **Given**：仓库已完成首次初始化。
- **When**：发起增量同步。
- **Then**：仅纳入未处理提交并更新快照标识；重复同步不重复计数。

**调研证据：** 待补充（REV-01）。

## US05 查看可分析的 PR 列表

**映射：** FR-05 · UC05 · TC-UC05-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#5](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/5) ｜ **当前负责人：** @NikaidoHiro926

**用户故事：** 作为开发人员，我想按授权仓库浏览 PR 基本信息与当前版本，以便快速定位需分析或需审查的变更。

**验收标准：**

- **Given**：用户有仓库查看权限且 PR 数据可用。
- **When**：打开 PR 列表。
- **Then**：显示 PR 编号、标题、状态和最新 head SHA，并阻止查看未授权仓库。

**调研证据：** 待补充（REV-01）。

## US06 发起 PR 风险分析

**映射：** FR-06 · UC06 · TC-UC06-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#6](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/6) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为开发人员，我想选择 PR 生成与其最新提交绑定的风险评估结果，以便在审查前识别需要关注的修改。

**验收标准：**

- **Given**：PR 和历史快照可用，用户有分析权限。
- **When**：对某个 PR 发起分析。
- **Then**：系统生成带 PR head SHA、历史快照、规则版本的分析任务及结果或明确失败信息。

**调研证据：** 待补充（REV-01）。

## US07 查看 PR 风险解释报告

**映射：** FR-07 · UC07 · TC-UC07-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#7](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/7) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为开发人员，我想查看整体风险分数、等级和主要影响因素，以便快速决定审查重点。

**验收标准：**

- **Given**：选定 PR 存在已完成的分析结果。
- **When**：打开风险概览。
- **Then**：显示0—100分数、风险因素摘要、分析时间和过期标识。

**调研证据：** 待补充（REV-01）。

## US08 查看风险指标明细

**映射：** FR-08 · UC08 · TC-UC08-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#8](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/8) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为代码审查员，我想追查风险评分各因素的原始值、归一化值和贡献，以便能核查为何得出这一分数。

**验收标准：**

- **Given**：PR 风险报告已生成。
- **When**：展开指定风险指标。
- **Then**：展示该指标的原始值、归一化值、权重、贡献与计算依据。

**调研证据：** 待补充（REV-01）。

## US09 查询历史关联文件

**映射：** FR-09 · UC09 · TC-UC09-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#9](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/9) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为代码审查员，我想找出与 PR 修改文件有历史共变更关系的其他文件，以便降低遗漏潜在受影响文件的可能性。

**验收标准：**

- **Given**：历史共变更索引已建立且 PR 有修改文件。
- **When**：打开关联文件分析。
- **Then**：显示未在本次PR中修改的关联文件、关联比例及共同提交次数，低于阈值者不展示。

**调研证据：** 待补充（REV-01）。

## US10 查看文件关联历史证据

**映射：** FR-10 · UC10 · TC-UC10-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#10](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/10) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为代码审查员，我想查看某条关联推荐所依据的历史提交，以便判断关联是否可信或只是偶然同改。

**验收标准：**

- **Given**：存在关联文件推荐项。
- **When**：打开其中一条推荐的证据。
- **Then**：列出支撑该文件对的历史提交 SHA 与时间，且不会包含分析基准时间之后的提交。

**调研证据：** 待补充（REV-01）。

## US11 比较 PR 不同版本的风险变化

**映射：** FR-11 · UC11 · TC-UC11-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#11](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/11) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为开发人员，我想比较同一 PR 不同 head SHA 的风险分析结果，以便知道修改后关注点是否发生变化。

**验收标准：**

- **Given**：同一 PR 有两个不同提交版本的分析结果。
- **When**：选择两个版本比较。
- **Then**：系统并列展示风险分数、指标差异及各版本的分析快照。

**调研证据：** 待补充（REV-01）。

## US12 查看个人 PR 风险记录

**映射：** FR-12 · UC12 · TC-UC12-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#12](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/12) ｜ **当前负责人：** @NikaidoHiro926

**用户故事：** 作为开发人员，我想查看自己可访问 PR 的历史风险分析记录，以便方便追踪整改与复查过程。

**验收标准：**

- **Given**：用户已登录并有相关 PR 权限。
- **When**：打开个人分析历史。
- **Then**：按时间展示本人相关 PR、分析状态、版本和结果链接。

**调研证据：** 待补充（REV-01）。

## US13 查看待审查 PR 风险排序

**映射：** FR-13 · UC13 · TC-UC13-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#13](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/13) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为代码审查员，我想将可访问且待审查的 PR 按风险提示值排序，以便把有限审查时间优先用于值得关注的变更。

**验收标准：**

- **Given**：当前项目存在可见的待审查 PR 与对应风险结果。
- **When**：进入待审查视图。
- **Then**：按分数排序并展示分数时间、无数据标记及规则版本。

**调研证据：** 待补充（REV-01）。

## US14 查看审查员推荐结果

**映射：** FR-14 · UC14 · TC-UC14-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#14](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/14) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为代码审查员或质量管理员，我想对指定 PR 获取符合约束条件的候选审查员排序，以便辅助寻找具有相关代码经验的人员。

**验收标准：**

- **Given**：PR 已分析且有可访问的候选人信息。
- **When**：请求审查员推荐。
- **Then**：返回候选人排序，明确排除 PR 作者及不具备权限的人员。

**调研证据：** 待补充（REV-01）。

## US15 查看审查员推荐依据

**映射：** FR-15 · UC15 · TC-UC15-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#15](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/15) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为代码审查员或质量管理员，我想检查某候选人的代码经验和工作负载依据，以便验证推荐是否合理而非盲从排序。

**验收标准：**

- **Given**：指定 PR 已存在推荐结果。
- **When**：打开候选人的匹配依据。
- **Then**：显示与 PR 关联的历史经验、活跃度和负载信息或明确数据不足。

**调研证据：** 待补充（REV-01）。

## US16 记录风险提示有效性反馈

**映射：** FR-16 · UC16 · TC-UC16-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#16](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/16) ｜ **当前负责人：** @weisi9188-dot

**用户故事：** 作为代码审查员，我想对风险提示标记有效、无效或待确认并给出说明，以便为模型评价提供人工核查依据。

**验收标准：**

- **Given**：用户具有审查权限且已打开一项风险提示。
- **When**：提交反馈。
- **Then**：系统保存反馈目标、选项、备注、操作者和时间且可被授权查看。

**需求负责人验收意见（余浩然签字，2026-12-25）**　审查员可记录有效、无效或待确认，保留报告版本、操作者和时间。重复请求不重复计数，不改变 GitHub 原生审批。

**调研证据：** 待补充（REV-01）。

## US17 记录关联文件核查结果

**映射：** FR-17 · UC17 · TC-UC17-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#17](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/17) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为代码审查员，我想登记推荐关联文件已检查及发现情况，以便让潜在影响范围核查可追溯。

**验收标准：**

- **Given**：存在待核查的关联文件。
- **When**：选择已检查并填写结论。
- **Then**：保存文件、PR版本、核查结论及操作者，不改动 GitHub 原生审查状态。

**调研证据：** 待补充（REV-01）。

## US18 查看项目风险趋势

**映射：** FR-18 · UC18 · TC-UC18-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#18](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/18) ｜ **当前负责人：** @waibibabo999

**用户故事：** 作为质量管理员，我想查看授权项目不同时间段的风险分布，以便观察风险提示随时间的变化。

**验收标准：**

- **Given**：授权项目已有可比较的分析历史。
- **When**：选择时间段并查看趋势。
- **Then**：显示样本数、分数分布和使用的规则版本，对不可比版本加注说明。

**调研证据：** 待补充（REV-01）。

## US19 配置风险指标权重

**映射：** FR-19 · UC19 · TC-UC19-01 ｜ **类型：** 功能 ｜ **优先级：** P0 ｜ **GitHub Issue：** [#19](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/19) ｜ **当前负责人：** @weisi9188-dot

**用户故事：** 作为质量管理员，我想调整风险规模、历史活跃度和文件关联指标的权重，以便使风险排序与团队关注重点相匹配。

**验收标准：**

- **Given**：管理员已登录且拥有项目配置权限。
- **When**：提交一组新权重。
- **Then**：只接受各项在0—1且总和为1的配置，并生成新规则版本与审计记录。

**需求负责人验收意见（余浩然签字，2026-12-25）**　仅管理员可改。权重需分别合法且总和为 1。总和 1.20 时拒绝写入，合法时生成新版本并保留旧报告原始权重。

**调研证据：** 待补充（REV-01）。

## US20 比较不同规则版本的评分结果

**映射：** FR-20 · UC20 · TC-UC20-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#20](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/20) ｜ **当前负责人：** @wyz-water

**用户故事：** 作为质量管理员，我想在相同 PR 输入和历史快照下比较规则配置效果，以便评估规则调整带来的变化。

**验收标准：**

- **Given**：至少两个规则版本和固定分析输入可用。
- **When**：选择规则版本进行比较。
- **Then**：分别计算并展示结果差异，标明共享输入快照。

**调研证据：** 待补充（REV-01）。

## US21 查看风险反馈统计

**映射：** FR-21 · UC21 · TC-UC21-01 ｜ **类型：** 功能 ｜ **优先级：** P1 ｜ **GitHub Issue：** [#21](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/21) ｜ **当前负责人：** @weisi9188-dot

**用户故事：** 作为质量管理员，我想汇总审查员的反馈类别和样本数量，以便判断哪些风险提示可能需要改进。

**验收标准：**

- **Given**：项目存在可访问的人工反馈。
- **When**：筛选时间范围并查看统计。
- **Then**：展示有效、无效、待确认的数量和分母，禁止无样本时显示误导性比例。

**需求负责人验收意见（余浩然签字，2026-12-25）**　分开汇总报告反馈和逐文件核查，说明改判时按末次意见还是全部事件计数。样本为零时显示暂无数据。

**调研证据：** 待补充（REV-01）。

## US22 导出项目风险分析报告

**映射：** FR-22 · UC22 · TC-UC22-01 ｜ **类型：** 功能 ｜ **优先级：** P2 ｜ **GitHub Issue：** [#22](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/22) ｜ **当前负责人：** @weisi9188-dot

**用户故事：** 作为质量管理员，我想导出授权范围内的风险分析汇总报告，以便便于课程演示和团队复盘。

**验收标准：**

- **Given**：管理员有项目权限且存在可导出分析记录。
- **When**：点击导出报告。
- **Then**：得到包含项目范围、分析时间、规则版本、样本数的Markdown报告文件。

**需求负责人验收意见（余浩然签字，2026-12-25）**　仅导出授权项目汇总，写明时间范围、规则版本、样本数和生成时间。下载时再次核验授权，撤权后不可用旧链接继续读取。

**调研证据：** 待补充（REV-01）。

## US23 风险分析性能（非功能）

**映射：** NFR-01 · VT-NFR01 · TC-NFR01-01 ｜ **类型：** 非功能·性能 ｜ **优先级：** 待确认 ｜ **GitHub Issue：** [#23](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/23) ｜ **当前负责人：** @NikaidoHiro926

**用户故事：** 作为开发人员，我想在常规规模 PR 上及时得到分析结果，以便使风险工具不会阻塞审查流程。

**验收标准：**

- **Given**：首次全量采集为公开仓库 ≤1 万提交、≤5000 文件、4 核 8GB；增量分析为历史索引已缓存、PR 修改文件 ≤50、10 并发。
- **When**：先执行一次全量采集，再在缓存命中下执行增量分析请求。
- **Then**：全量采集 ≤10 分钟；增量分析 P95 ≤5 秒、成功率 ≥99%；记录硬件、仓库规模、测试脚本与原始时延。首次全量采集不计入 5 秒指标。

**调研证据：** 待补充（REV-01）。

## US24 权限与数据安全（非功能）

**映射：** NFR-02 · VT-NFR02 · TC-NFR02-01 ｜ **类型：** 非功能·安全 ｜ **优先级：** 待确认 ｜ **GitHub Issue：** [#24](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/24) ｜ **当前负责人：** @NikaidoHiro926

**用户故事：** 作为质量管理员，我想确保未授权用户无法读取其他项目数据或修改规则，以便保护代码元数据及配置。

**验收标准：**

- **Given**：存在无权限账户与需保护的仓库/规则。
- **When**：尝试访问受保护接口并进行越权写入。
- **Then**：全部请求被拒绝（401或403），数据库无越权写入，响应与日志均不暴露 GitHub 凭证。

**调研证据：** 待补充（REV-01）。

## US25 外部服务故障下的可用性（非功能）

**映射：** NFR-03 · VT-NFR03 · TC-NFR03-01 ｜ **类型：** 非功能·可用性 ｜ **优先级：** 待确认 ｜ **GitHub Issue：** [#25](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/25) ｜ **当前负责人：** @NikaidoHiro926

**用户故事：** 作为代码审查员，我想GitHub 暂时不可用时仍能查看已完成的缓存报告，以便在外部故障期间保留必要的审查信息。

**验收标准：**

- **Given**：已有缓存分析报告，模拟 GitHub API 超时或持续返回5xx。
- **When**：查看已有报告并尝试新数据同步。
- **Then**：缓存报告可查看且标注更新时间；同步任务在10秒内显示可重试的失败状态，服务恢复后可手动重试成功。

**调研证据：** 待补充（REV-01）。
