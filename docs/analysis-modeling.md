# ChangeScope 分析建模草稿

> **状态：DRAFT / 待组员评审。** 本文对应第 4 课“把文字需求画成图”的课前准备，覆盖类图、状态图和顺序图初稿。
> 本轮按 SRS v1.0 修订 UC06 的四项输入、任务失败和报告过期规则。图中包含完整系统的设计目标，仍待同伴评审。
> 独立图源：`models/class/class-diagram.mmd`、`models/state/*.mmd`、`models/sequence/*.mmd`；正文与图源需同步修改。

## 0. 建模范围

| 模型 | 覆盖范围 | 对应需求 / 用例 | 状态 |
|---|---|---|---|
| 类图 | 18 个分析类（C01—C18）及主要关系 | FR-01—FR-22 整体领域结构 | 初稿 |
| 状态图 A | 分析任务 `AnalysisJob` 生命周期 | FR-06、FR-09、FR-14 | 初稿 |
| 状态图 B | 风险评估结果 `RiskAssessment` 的有效性 | FR-06、FR-11、FR-20 | 初稿 |
| 顺序图 UC06 | 发起 PR 风险分析 | FR-06 / UC06 / US06 | 初稿 |
| 顺序图 UC09 | 查询历史关联文件 | FR-09、FR-10 / UC09、UC10 / US09 | 初稿 |
| 顺序图 UC19 | 配置风险指标权重 | FR-19、FR-20 / UC19、UC20 / US19 | 初稿 |

**暂未覆盖：** 其余 19 个用例的交互细节、部署图、组件图。按课程进度在后续迭代补齐。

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

### 1.1 关键类 CRC 卡（评审补充）

UC17 中，`RiskFeedback.scope` 表示文件核查，`targetPath` 必须出现在该版本的候选列表中。记录由 `reportId`、`targetPath` 和 `reviewerId` 定位，每次改判保存结论、说明及时间。UC16 的整份报告反馈不需要指定文件。原型仅实现 UC17，SQLite 中以 `file_checks` 表和外键连接固定版本的本地报告。

> 完整 18 类见类图；下表先补评审要求的关键 6 类，其余在详细设计阶段补齐。

| 类 | 职责（Responsibilities） | 协作类（Collaborators） |
|---|---|---|
| `User` | 维护 GitHub 身份；判定项目内角色与权限 | `ProjectMembership`、`ReviewerProfile` |
| `Repository` | 保存授权仓库元数据；触发历史同步；维护同步水位 | `Project`、`Commit`、`PullRequest`、`AnalysisJob` |
| `AnalysisJob` | 管理采集/分析任务生命周期；绑定数据快照；支持重试与失败记录 | `Repository`、`PullRequest`、`RiskAssessment` |
| `RiskAssessment` | 保存分数、等级与规则版本；判断是否过期 | `RiskFactor`、`RuleVersion`、`ReviewerRecommendation` |
| `CoChangeRelation` | 统计共同修改次数与关联强度；执行最小支持度过滤 | `FileHistory`、`ChangedFile` |
| `ReviewerRecommendation` | 生成候选审查员排序；保存推荐依据；排除 PR 作者与无权限者 | `ReviewerProfile`、`RiskAssessment` |

## 2. 状态图

### 2.1 分析任务 `AnalysisJob`

```mermaid
stateDiagram-v2
    state "待执行" as Pending
    state "执行中" as Running
    state "成功" as Succeeded
    state "失败，可重试" as Failed
    state "已放弃" as Aborted
    [*] --> Pending : 为固定输入创建任务
    Pending --> Running : 启动
    Running --> Succeeded : 报告与任务状态一起保存
    Running --> Failed : 采集或计算失败，记录原因
    Failed --> Pending : 相同输入重试
    Failed --> Aborted : 放弃
    Succeeded --> [*]
    Aborted --> [*]
```

同一项目、仓库、PR 和同一组 `(headSha, baseSha, snapshotId, ruleVersionId)` 复用任务。原输入失败后可以重试。输入变化时新建任务，已完成任务的执行状态不受影响。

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

有权限的用户可以查看标为“已过期”的旧报告。重新分析会保存一份新报告，旧报告继续保留。撤销仓库授权后禁止读取其报告。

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
    UI->>API: 请求分析
    API->>Auth: 检查项目分析权限
    alt 未授权
        API-->>UI: 拒绝访问
    else 已授权
        API->>GH: 获取 head SHA、base SHA 和对应变更
        API->>DB: 查询历史快照和有效规则
        alt 无法固定输入或无可用索引
            API->>DB: 记录准备失败原因与可重试状态，不生成报告
            API-->>UI: 说明原因，提示初始化或重试
        else 输入齐备
            API->>DB: 按 PR 和四项输入查找或创建任务
            alt 已有成功报告或任务执行中
                API-->>UI: 返回已有报告或任务状态
            else 新任务或重试失败任务
                API->>Engine: 用固定输入计算分数与因素贡献
                alt 采集或计算失败
                    API->>DB: 记录失败原因，保留任务且无报告
                    API-->>UI: 展示失败和重试入口
                else 计算成功
                    API->>GH: 再次核对当前 head SHA 和 base SHA
                    alt 核对成功
                        API->>DB: 保存不可覆盖的新报告并标记任务成功
                        API-->>UI: 任一 SHA 已变则显示历史报告并提示重新分析
                    else 暂时无法核对
                        API->>DB: 记录可重试失败
                        API-->>UI: 显示失败原因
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

## 4. 与需求 / 用例的追溯

| 分析模型 | 需求 | 用户故事 | 用例 | 计划测试 |
|---|---|---|---|---|
| 类图 C01—C18 | FR-01—FR-22 | US01—US25 | UC01—UC22 | — |
| 状态图 A `AnalysisJob` | FR-06、FR-09、FR-14 | US06、US09、US14 | UC06、UC09、UC14 | `TC-UC06-*` |
| 状态图 B `RiskAssessment` | FR-06、FR-11、FR-20 | US06、US11、US20 | UC06、UC11、UC20 | `TC-UC06-03`、`TC-UC11-01` |
| 顺序图 UC06 | FR-06 | US06 | UC06 | `TC-UC06-01`—`04` |
| 顺序图 UC09 | FR-09、FR-10 | US09、US10 | UC09、UC10 | `TC-UC09-01`—`04` |
| 顺序图 UC19 | FR-19、FR-20 | US19、US20 | UC19、UC20 | `TC-UC19-01`—`04` |

完整映射见[需求追溯矩阵](requirements/requirements-traceability.md)。本地文件核查原型已验证固定输入复用、仅 base 变化时标记旧报告以及重新分析保留旧记录。综合风险评分和在线权限流程仍待实现。

## 5. 待确认问题

1. `CoChangeRelation` 是否需要独立持久化，还是按查询实时计算（影响性能与索引设计）。
2. UC16 的整份风险提示反馈是否进一步细到风险因素仍待确认。UC17 的文件核查范围已经明确：一条记录属于一份固定版本报告、一个候选路径和一位操作者。改判保留旧记录，多人可以分别登记。
3. 审查负载指标的数据来源与更新频率（GitHub 审查请求 / 评论数）。
4. 状态图中“规则版本禁用”目前是假设场景，需与 FR-19/20 的规则生命周期一起确认。
5. 顺序图中的接口路径仅为示意，设计阶段再定 REST 资源命名。
