# ChangeScope 需求分析规约与模型包 v1.0

> **版本 v1.0 · 第 5 课分析成品（组内评审进行中，教师签字待补）。** 本文依据 [SRS v1.0](requirements/SRS_v1.0.md)，覆盖领域类图与 CRC 卡、分析任务与报告状态图，以及 UC06、UC09、UC19 的关键交互。
> 正文与 `models/` 下独立图源同步维护，并由自动测试核对。需求、模型元素和计划测试的对应关系见[需求追溯矩阵 v1](requirements/requirements-traceability.md)。

## 0. 建模范围

| 模型源文件 | 覆盖范围 | 对应需求 / 用例 |
|---|---|---|
| [类图](../models/class/class-diagram.mmd) | 18 个分析类及主要关系 | FR-01—FR-22 整体领域结构 |
| [状态图 A](../models/state/analysis-job.mmd) | 分析任务 `AnalysisJob` 生命周期 | FR-06 / UC06 |
| [状态图 B](../models/state/risk-assessment.mmd) | 风险评估结果 `RiskAssessment` 的有效性 | FR-06、FR-11 / UC06、UC11 |
| [顺序图 UC06](../models/sequence/UC06-risk-analysis.mmd) | 发起 PR 风险分析 | FR-06 / UC06 |
| [顺序图 UC09](../models/sequence/UC09-cochange-query.mmd) | 查询历史关联文件与提交证据 | FR-09、FR-10 / UC09、UC10 |
| [顺序图 UC19](../models/sequence/UC19-rule-config.mmd) | 配置风险指标权重与比较版本 | FR-19、FR-20 / UC19、UC20 |

**版本边界：** 本版本交付课程要求的 1 张类图、2 张关键状态图、3 个重点用例的顺序图与活动图；其余 19 个用例尚未逐一绘制顺序图，其需求仍通过类图和追溯矩阵建立关联。部署图、组件图属于设计阶段交付物，不在分析规约中冒充已完成。

## 1. 类图（18 个分析类）

```mermaid
classDiagram
    class User {
        +String userId
        +String githubLogin
        +String displayName
        +login() bool
        +hasRole(projectId, role) bool
    }
    class Project {
        +String projectId
        +String name
        +addRepository(repoId) bool
    }
    class ProjectMembership {
        +String userId
        +String projectId
        +String role
        +checkPermission(action) bool
    }
    class Repository {
        +String repoId
        +String fullName
        +String defaultBranch
        +DateTime lastSyncedAt
        +syncHistory() AnalysisJob
    }
    class PullRequest {
        +String repoId
        +int number
        +String headSha
        +String baseSha
        +String state
        +isOutdated(headSha, baseSha) bool
    }
    class Commit {
        +String sha
        +DateTime committedAt
        +bool isMerge
    }
    class ChangedFile {
        +String path
        +String changeType
        +int additions
        +int deletions
    }
    class FileHistory {
        +String path
        +int commitCount
        +DateTime lastModifiedAt
    }
    class CoChangeRelation {
        +String fileA
        +String fileB
        +int coChangeCount
        +int supportCountA
        +double strength
        +isAboveThreshold(minSupport) bool
    }
    class AnalysisJob {
        +String jobId
        +String status
        +String headSha
        +String baseSha
        +String snapshotId
        +String ruleVersionId
        +start()
        +finish()
        +fail(reason)
    }
    class RiskAssessment {
        +String assessmentId
        +String headSha
        +String baseSha
        +String snapshotId
        +String ruleVersionId
        +double score
        +String level
        +DateTime createdAt
        +isStale() bool
    }
    class RiskFactor {
        +String factorType
        +double rawValue
        +double normalizedValue
        +double weight
        +double contribution
    }
    class RiskRuleSet {
        +String ruleSetId
        +String projectId
        +String name
    }
    class RuleVersion {
        +String versionId
        +double weightScale
        +double weightHistory
        +double weightCoChange
        +String createdBy
        +DateTime createdAt
        +validateWeights() bool
    }
    class ReviewerProfile {
        +String userId
        +Map fileExperience
        +int recentReviewCount
        +int currentLoad
    }
    class ReviewerRecommendation {
        +String recommendationId
        +double matchScore
        +int rank
        +String reason
    }
    class RiskFeedback {
        +String feedbackId
        +String reportId
        +String scope
        +String targetPath
        +String reviewerId
        +String verdict
        +String comment
        +DateTime createdAt
    }
    class EvaluationReport {
        +String reportId
        +String period
        +Map metrics
        +generate() void
    }

    Project "1" --> "*" Repository : 包含
    Project "1" --> "*" ProjectMembership : 授权
    Project "1" --> "*" RiskRuleSet : 配置
    User "1" --> "*" ProjectMembership : 属于
    User "1" --> "1" ReviewerProfile : 经验档案
    Repository "1" --> "*" PullRequest : 产生
    Repository "1" --> "*" FileHistory : 统计
    Repository "1" --> "*" Commit : 包含
    Commit "1" --> "*" ChangedFile : 变更
    PullRequest "1" --> "*" ChangedFile : 修改
    PullRequest "1" --> "*" AnalysisJob : 触发
    PullRequest "1" --> "*" RiskAssessment : 生成
    FileHistory "1" --> "*" CoChangeRelation : 形成
    AnalysisJob "1" --> "0..1" RiskAssessment : 成功时产出
    RiskAssessment "1" --> "*" RiskFactor : 由…组成
    RiskAssessment "*" --> "1" RuleVersion : 使用规则
    RiskRuleSet "1" --> "*" RuleVersion : 版本化
    RiskAssessment "1" --> "*" ReviewerRecommendation : 推荐
    ReviewerRecommendation "*" --> "1" ReviewerProfile : 依据
    RiskAssessment "1" --> "*" RiskFeedback : 被反馈
    User "1" --> "*" RiskFeedback : 登记核查
    Project "1" --> "*" EvaluationReport : 汇总
```

**建模说明**

- `CoChangeRelation` 的 `strength` 按 `N(A,B)/N(A)` 计算，有方向性，因此保留 `fileA`/`fileB` 的顺序。
- 每份风险报告固定记录 head SHA、base SHA、历史快照 ID 和规则版本 ID。一项任务成功时产出一份报告，失败或执行中时可以没有报告。
- `Commit` 与 `ChangedFile` 的聚合关系支持追溯“某条关联来自哪些历史提交”。
- 类图只表达分析领域，不含 GitHub 原生审批、评论等对象，避免与外部系统职责重叠。

### 1.1 分析类 CRC 卡（18 类）

UC17 中，`RiskFeedback.scope` 表示文件核查，`targetPath` 必须出现在该版本的候选列表中。记录由 `reportId`、`targetPath` 和 `reviewerId` 定位，每次改判保存结论、说明及时间。UC16 的整份报告反馈不需要指定文件。原型仅实现 UC17，SQLite 中以 `file_checks` 表和外键连接固定版本的本地报告。

| 类 | 职责（Responsibilities） | 协作类（Collaborators） |
|---|---|---|
| `User` | 维护 GitHub 身份；判定项目内角色与权限 | `ProjectMembership`、`ReviewerProfile` |
| `Project` | 组织授权范围、成员、仓库、规则与评价报告 | `Repository`、`ProjectMembership`、`RiskRuleSet`、`EvaluationReport` |
| `ProjectMembership` | 绑定用户与项目角色；校验具体操作权限 | `User`、`Project` |
| `Repository` | 保存授权仓库元数据；触发历史同步；维护同步水位 | `Project`、`Commit`、`PullRequest`、`AnalysisJob` |
| `PullRequest` | 保存 PR 编号、状态及 head/base；判断报告是否落后于版本 | `Repository`、`ChangedFile`、`AnalysisJob`、`RiskAssessment` |
| `Commit` | 保存不可变提交 SHA、时间与合并标记，为关联提供历史证据 | `Repository`、`ChangedFile` |
| `ChangedFile` | 记录一次提交或 PR 中的路径、变更类型和行数变化 | `Commit`、`PullRequest`、`FileHistory`、`CoChangeRelation` |
| `FileHistory` | 汇总单文件修改次数和最近修改时间，提供统计分母 | `Repository`、`ChangedFile`、`CoChangeRelation` |
| `CoChangeRelation` | 统计共同修改次数与有向关联强度；执行最小支持度过滤 | `FileHistory`、`ChangedFile` |
| `AnalysisJob` | 管理采集/分析任务生命周期；绑定数据快照；支持重试与失败记录 | `Repository`、`PullRequest`、`RiskAssessment` |
| `RiskAssessment` | 保存分数、等级与规则版本；判断是否过期 | `RiskFactor`、`RuleVersion`、`ReviewerRecommendation` |
| `RiskFactor` | 保存单因素原始值、归一化值、权重及对总分的贡献 | `RiskAssessment` |
| `RiskRuleSet` | 按项目组织风险规则及版本 | `Project`、`RuleVersion` |
| `RuleVersion` | 保存不可变权重、变更人、时间和理由；校验权重合法且和为 1 | `RiskRuleSet`、`RiskAssessment` |
| `ReviewerProfile` | 保存候选人文件经验、近期活跃度和当前审查负载 | `User`、`ReviewerRecommendation` |
| `ReviewerRecommendation` | 生成候选审查员排序；保存推荐依据；排除 PR 作者与无权限者 | `ReviewerProfile`、`RiskAssessment` |
| `RiskFeedback` | 记录报告级有效性反馈或逐文件核查；保留结论、说明、操作者与时间 | `RiskAssessment`、`User` |
| `EvaluationReport` | 汇总风险趋势、反馈统计或导出指标，标明周期和规则版本 | `Project`、`RiskAssessment`、`RiskFeedback` |

> CRC 卡由现有需求与模型整理，供小组逐类核对职责和协作关系；尚未填写的人工评审结论见第 6 节。

## 2. 状态图

### 2.1 分析任务 `AnalysisJob`

```mermaid
stateDiagram-v2
    state "待执行" as Pending
    state "执行中" as Running
    state "成功" as Succeeded
    state "失败，可重试" as Failed
    state "已放弃" as Aborted
    [*] --> Pending : 新键且无可复用任务时创建新 ID
    Pending --> Running : 启动
    Running --> Succeeded : 报告（当前有效或过期）与任务状态一起保存
    Running --> Failed : 采集、计算或版本核对失败或超时，记录原因
    Failed --> Pending : 相同输入重试
    Failed --> Aborted : 放弃
    Succeeded --> [*]
    Aborted --> [*]
    note right of Aborted
        旧键仍指向本任务。新键可另建任务。
        本任务不再迁移。
    end note
```

同一项目、仓库、PR 和同一组 `(headSha, baseSha, snapshotId, ruleVersionId)` 复用非放弃任务。放弃后旧键仍指向原任务，新键可为相同输入另建任务。采集、计算或最终版本核对失败/超时后进入 `Failed`，记录原因且本次不生成报告；用户可按相同输入重试或放弃。输入变化时新建任务，已完成任务的执行状态不受影响。

### 2.2 风险评估结果 `RiskAssessment`

```mermaid
stateDiagram-v2
    state "当前有效" as Current
    state "已过期" as Stale
    state "已失效" as Invalid
    [*] --> Current : 保存时 head SHA 与 base SHA 均未变
    [*] --> Stale : 计算期间 head SHA 或 base SHA 已变
    Current --> Stale : head SHA 或 base SHA 变化
    Current --> Invalid : 规则版本禁用或仓库撤权
    Stale --> Invalid : 规则版本禁用或仓库撤权
    Invalid --> [*]
```

计算成功但最终核对发现 `head SHA` 或 `base SHA` 已变化时，本次报告按原固定输入保存为 `Stale`，不能作为当前有效结果展示；任务可记为执行完成，但报告状态独立判断。重新分析会保存一份新报告，旧报告继续保留；有权限的用户可以查看标为“已过期”的报告，撤销仓库授权后禁止读取。

## 3. 顺序图

### 3.1 UC06 发起 PR 风险分析

```mermaid
sequenceDiagram
    actor Dev as 开发人员
    participant UI as 前端
    participant API as 分析服务
    participant Auth as 权限校验
    participant GH as GitHub
    participant DB as 数据库
    participant Engine as 评分引擎
    Dev->>UI: 选择 PR 并发起分析
    UI->>API: 提交 PR、幂等键和可选参数
    API->>Auth: 校验登录、开发人员角色、仓库授权和对象归属
    alt 无会话或无权
        API-->>UI: 401 或 403
    else 已授权
        API->>DB: 按用户和键查询绑定，比较请求指纹
        alt 同键改参
            API-->>UI: 409，不创建任务
        else 同键同参
            API-->>UI: 返回已绑定任务，包含已放弃的终态
        else 新键
            API->>DB: 读取缓存的 PR 版本、兼容快照和有效规则
            alt 无法固定输入
                API-->>UI: 409，提示初始化或选择规则
            else 已有非放弃任务
                API->>DB: 将本次请求绑定到已有任务
                API-->>UI: 返回任务与已有报告，失败需显式重试
            else 无非放弃任务
                API->>DB: 同事务创建新任务和绑定，保留已有放弃记录
                API-->>UI: 202，返回新任务 ID
                Note over UI,Engine: 后台执行，前端轮询获取下列结果
                API->>Engine: 用固定输入计算分数与因素贡献
                alt 采集失败、计算失败或超时
                    API->>DB: 记录失败原因，保留任务且无报告
                    API-->>UI: 展示失败和重试入口
                else 计算成功
                    API->>GH: 再次核对当前 head SHA 和 base SHA
                    alt 暂时无法核对
                        API->>DB: 记录可重试失败，不保存本次报告
                        API-->>UI: 说明版本核对失败并提示重试
                    else 核对请求成功
                        alt 两个 SHA 均未变化
                            API->>DB: 保存当前有效报告并标记任务成功
                            API-->>UI: 返回当前版本风险报告
                        else 任一 SHA 已变化
                            API->>DB: 保存标记为“已过期”的新报告并保留原输入证据
                            API-->>UI: 提示计算期间版本已变化，请重新分析
                        end
                    end
                end
            end
        end
    end
    Note over API,DB: 四项输入为 head SHA、base SHA、历史快照 ID 和规则版本 ID
```

### 3.2 UC09 查询历史关联文件

```mermaid
sequenceDiagram
    actor Reviewer as 代码审查员
    participant UI as 前端
    participant API as 后端 API
    participant Index as 共变更索引
    participant DB as 数据库

    Reviewer->>UI: 打开某 PR 的“关联文件”
    UI->>API: GET /prs/{id}/related-files
    API->>DB: 读取 PR 修改文件与索引快照时间
    DB-->>API: 文件集合 / snapshotTime
    loop 每个修改文件 A
        API->>Index: 查询 CoChange(A, B)
        Index-->>API: N(A,B) / N(A)
    end
    API->>API: 过滤阈值与本次已修改文件，按强度排序
    API-->>UI: 关联文件 / 强度 / 支持次数
    Reviewer->>UI: 查看某条关联的历史证据
    UI->>API: GET /relations/{id}/evidence
    API-->>UI: 历史提交 SHA 与时间列表
```

**空结果语义：** 无符合阈值的关系时显示“暂无符合条件的历史关联”，不得表述为“PR 无风险”。

### 3.3 UC19 配置风险指标权重

```mermaid
sequenceDiagram
    actor QA as 质量管理员
    participant UI as 前端
    participant API as 后端 API
    participant Auth as 权限校验
    participant DB as 数据库

    QA->>UI: 修改 S/H/C 权重并填写变更理由
    UI->>API: PUT /rules/weights
    API->>Auth: 校验项目规则管理权限
    alt 无权限
        Auth-->>API: 403
        API-->>UI: 拒绝，数据库不写入
    else 有权限
        API->>API: 校验 0≤w≤1 且 Σw=1
        alt 校验失败
            API-->>UI: 返回逐项错误，不保存
        else 校验通过
            API->>DB: 生成不可变 RuleVersion（操作者/时间/理由）
            DB-->>API: versionId
            API-->>UI: 返回新旧版本
        end
    end
    QA->>UI: 用固定快照比较 V1 与 V2
    UI->>API: GET /rules/compare?snapshot=...
    API-->>UI: 两版评分对比
```

## 4. 与需求、用例和测试的追溯

[需求追溯矩阵 v1](requirements/requirements-traceability.md)逐条链接具体的类、状态转换或顺序图交互，并记录对应的计划测试。UC06 的超时失败与同输入重试对应 `TC-UC06-04`。本地文件核查原型已验证固定输入复用、仅 base 变化时标记旧报告以及重新分析保留旧记录。综合风险评分、在线权限流程和任务超时仍待实现与验证。

## 5. 待确认问题

1. `CoChangeRelation` 是否需要独立持久化，还是按查询实时计算（影响性能与索引设计）。
2. UC16 的整份风险提示反馈是否进一步细到风险因素仍待确认。UC17 的文件核查范围已经明确：一条记录属于一份固定版本报告、一个候选路径和一位操作者。改判保留旧记录，多人可以分别登记。
3. 审查负载指标的数据来源与更新频率（GitHub 审查请求 / 评论数）。
4. 状态图中“规则版本禁用”目前是假设场景，需与 FR-19/20 的规则生命周期一起确认。
5. 顺序图中的接口路径仅为示意，设计阶段再定 REST 资源命名。

## 6. 评审与签字

### 6.1 已完成的自动检查

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| 类图、状态图、顺序图、活动图与正文内嵌图一致 | 自动测试通过 | `tests/test_models.py` |
| 18 个类均有 CRC 卡；25 条需求均能指到模型元素和计划测试 | 自动测试通过 | `tests/test_docs.py`、[追溯矩阵 v1](requirements/requirements-traceability.md) |
| UC06 版本复核、过期报告与任务状态口径 | 已统一到本文、`detailed-use-cases.md`、状态图和顺序图/活动图源 | UC06 第 2、3.1 节 |
| 真实访谈、人工语义评审与教师签字 | **部分完成：** C 已补充复核意见，A 已复核 #45 的 UC06 修订。第二位独立评审人与教师签字仍待补；真实访谈尚未完成 | 本表 6.2、[SRS 评审记录](requirements/SRS_review_record.md) |

### 6.2 人工评审记录（真实评审后填写）

| 评审主体 | 姓名 / GitHub | 评审结论与意见 | 日期 |
| --- | --- | --- | --- |
| 组内评审人 1 | 梁皓诚 / `waibibabo999` | 同意作为第五课分析模型 v1.0 候选。已核对 18 个分析类的职责、主要协作关系、两张状态图的异常出口，以及 UC06 的版本复核与过期处理口径；需求、用例和模型元素的追溯结构完整。保留意见：真实调研证据仍待补充，其余 19 个用例的交互细节属后续迭代范围，本意见不替代教师评审。 | 2026-12-17 |
| 组内评审人 2 | 待填写 | 待真实评审 | 待填写 |
| 教师课堂评审 | 待填写 | 待真实评审或补充课堂真实反馈 | 待填写 |

> 表中仅记录已取得的人工意见，其他空白项仍待本人真实评审后填写，不用 AI 自检、文件合并记录或补写签字替代。评审通过后应同步更新 [SRS 评审记录](requirements/SRS_review_record.md) 中的对应待办。

### 6.3 UC06 增量复核 · [#45](https://github.com/weisi9188-dot/Software_Engineering_Project/pull/45) 与 [#44](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/44)

这次整理保留了 25 条需求、18 个分析类的 CRC 卡及主要行为模型。对 UC06，我建议按同一口径验收。分析时固定 head、base、历史快照和规则版本。计算期间任一 SHA 改变，允许任务成功，但报告必须标为过期并保留原输入。无法完成版本核对时，任务应失败并保留重试入口，不能生成一份看似有效的结果。该处理与[任务状态图](https://github.com/weisi9188-dot/Software_Engineering_Project/blob/5013d461e7dcfed3c3de0cb471f970c1a9814ed0/models/state/analysis-job.mmd)和[报告状态图](https://github.com/weisi9188-dot/Software_Engineering_Project/blob/5013d461e7dcfed3c3de0cb471f970c1a9814ed0/models/state/risk-assessment.mmd)一致。

**结论：** 认可本次 UC06 修订。调研证据、第二位组内评审人和教师签字另行跟踪。本条为合并后的专项复核。

**签字：余浩然**（A，`weisi9188-dot`） · 2026-12-25 · 评审版本 [5013d46](https://github.com/weisi9188-dot/Software_Engineering_Project/tree/5013d461e7dcfed3c3de0cb471f970c1a9814ed0)
