# ChangeScope 概要设计规约（评审候选 v0.1）

> **文档编号：** CS-DD-001 ｜ **日期：** 2026-12-17 ｜ **课程节点：** 第 6 课概要设计
>
> **状态：** 待组内与教师真实评审签字；自动检查与文档整理不代替人工评审。AI 辅助起草内容须在 AI 使用报告中披露。
>
> **配套文档：** [数据库设计](database-design.md) · [OpenAPI 契约](openapi.yaml) · [ADR 索引](../adr/README.md) · [设计评审记录](review-record.md)

## 1. 目标、范围与约束

概要设计依据 [SRS v1.0](../requirements/SRS_v1.0.md)、[分析模型包 v1.0](../analysis-modeling.md) 和 [追溯矩阵 v1](../requirements/requirements-traceability.md)，为 22 个功能需求与 3 条非功能需求确定软件骨架。

- **团队与周期：** 4 人、一个仓库、课程内需逐步交付；优先保证可理解、可测试、可联调。
- **业务边界：** 分析 Git 历史共变更、计算可解释 PR 风险、给出审查员候选与反馈；不代替 GitHub 审批、评论与合并。
- **质量约束：** 权限由后端执行；同一固定输入幂等；报告固定 head/base、历史快照与规则版本；历史报告保留并可标记过期；外部 GitHub 故障不破坏已缓存报告读取。
- **原型边界：** `prototype/` 的 Python + SQLite CLI 已验证核心算法，本规约定义正式 Web 系统；原型代码不是正式数据库结构，也不直接暴露为多人在线服务。

## 2. 总体架构

**选择：模块化单体 + 分层架构。** 一个 Vue 3 SPA 通过 HTTPS 调用一个 FastAPI 后端代码库；后端包含六个高内聚模块，API 与后台 worker 共用同一代码库、同一 PostgreSQL。决策与备选方案见 [ADR-001](../adr/ADR-001-modular-monolith.md)。

```mermaid
flowchart LR
    subgraph Client["表现层：浏览器"]
        SPA["Vue 3 + TypeScript + ECharts<br/>页面展示 / 表单校验 / 调用 API"]
    end

    subgraph External["外部系统"]
        GH["GitHub<br/>OAuth + REST API / 只读 Git"]
    end

    subgraph Backend["模块化单体：FastAPI 同一代码库"]
        API["HTTP 接口层<br/>REST / 会话 / 项目级 RBAC / DTO"]
        WORKER["后台 Worker<br/>同步 / 分析 / 报告任务"]
        subgraph Modules["业务模块（只能通过公开应用接口或只读端口协作）"]
            IAM["iam<br/>身份、项目与权限"]
            HIST["history<br/>仓库授权、同步与快照"]
            RULES["rules<br/>规则集与不可变版本"]
            ANALY["analysis<br/>PR版本、风险任务、报告与证据"]
            REV["review<br/>审查员推荐、反馈与文件核查"]
            INS["insights<br/>趋势、反馈统计与导出"]
        end
    end

    PG[("PostgreSQL<br/>权威关系数据与任务状态")]

    SPA -->|"HTTPS /api/v1 JSON"| API
    API --> IAM
    API --> HIST
    API --> RULES
    API --> ANALY
    API --> REV
    API --> INS
    WORKER --> HIST
    WORKER --> ANALY
    WORKER --> INS

    ANALY -->|"读取固定快照与共变更索引"| HIST
    ANALY -->|"读取有效规则版本"| RULES
    REV -->|"读取报告、PR 与候选依据"| ANALY
    REV -->|"校验成员与角色"| IAM
    INS -->|"只读报告与反馈聚合"| ANALY
    INS -->|"只读反馈统计"| REV
    INS -->|"读取规则版本"| RULES

    IAM -->|"OAuth 授权码换令牌"| GH
    HIST -->|"元数据与历史采集"| GH
    IAM --> PG
    HIST --> PG
    RULES --> PG
    ANALY --> PG
    REV --> PG
    INS --> PG
```

**分层职责（每层一句话）：**

| 层 | 职责 | 允许依赖 |
| --- | --- | --- |
| 表现层（Vue SPA） | 展示数据、收集输入、调用 API；不承担权限或评分决策 | 只依赖公开 HTTP 契约 |
| 接口层（FastAPI Router） | 协议转换、DTO 校验、会话与 RBAC 入口、调用应用服务 | 应用层；不写 SQL |
| 应用层 | 编排用例、事务边界、幂等、调用领域对象与端口 | 领域层、自身基础设施端口、其他模块公开应用接口 |
| 领域层 | 风险评分、权重校验、快照过期、推荐过滤、报告状态等业务规则 | 纯 Python 类型/值对象；不依赖 FastAPI、SQLAlchemy 或 GitHub SDK |
| 基础设施层 | PostgreSQL、GitHub/Git 适配、任务轮询、日志与加密 | 实现领域/应用层定义的端口 |

**建议代码边界：** `web/src/modules/*` 对应页面域；`backend/app/modules/{iam,history,rules,analysis,review,insights}/{api,application,domain,infrastructure}`；`backend/app/worker` 仅装配任务；`shared` 只放无业务规则的配置、时间、请求 ID 与日志工具，禁止成为“万能模块”。

## 3. 模块职责与数据所有权

| 模块 | 一句话职责 | 拥有的主要表 | 允许依赖 | 覆盖需求 |
| --- | --- | --- | --- | --- |
| `iam` 身份与权限 | 维护 GitHub 身份、项目成员角色并执行服务端授权 | `app_user`、`github_credential`、`user_session`、`project`、`project_membership` | 仅外部 GitHub OAuth 适配 | FR-01、FR-02 权限、NFR-02 |
| `history` 仓库与历史 | 管理授权仓库、采集提交并生成不可变历史快照与共变更索引 | `repository`、`history_sync_job`、`history_snapshot`、`commit_record`、`commit_file_change`、`snapshot_commit`、`snapshot_file_metric`、`cochange_relation` | 外部 GitHub/Git 适配 | FR-02—FR-04、FR-09/10 数据基础、NFR-01/03 |
| `rules` 风险规则 | 校验权重、生成不可变规则版本并维护启停状态 | `risk_rule_set`、`rule_version` | 无业务模块依赖 | FR-19、FR-20 规则来源 |
| `analysis` 风险分析 | 固定 PR 版本/快照/规则，管理分析任务，产出可解释风险报告与关联证据 | `pull_request`、`pull_request_version`、`pull_request_version_file`、`risk_analysis_job`、`risk_assessment`、`risk_factor` | `history` 只读端口、`rules` 只读端口 | FR-05—FR-13、FR-20、NFR-01/03 |
| `review` 审查支持 | 生成排除作者/无权限者的推荐，记录报告反馈与逐文件核查 | `reviewer_profile`、`reviewer_file_experience`、`reviewer_recommendation`、`risk_feedback`、`file_check` | `analysis` 只读报告、`iam` 成员与角色 | FR-14—FR-17、NFR-02 |
| `insights` 规则评价 | 在授权项目范围汇总风险趋势、反馈统计并生成导出报告 | `evaluation_report` | `analysis`、`review`、`rules` 只读查询端口 | FR-18、FR-21、FR-22 |

**边界规则：** 每个表只有一个写入模块；其他模块只能通过公开只读查询端口取数。依赖方向保持无环：`iam/history/rules` 为基础，`analysis` 依赖 `history/rules`，`review` 依赖 `analysis/iam`，`insights` 只读前三者结果。前端模块边界与 API 资源边界一致。

## 4. 关键运行流程

### 4.1 仓库授权与历史同步（UC02—UC04）

1. 质量管理员经 `POST /projects/{project_id}/repositories` 关联自己有权访问的 GitHub 仓库；`history` 仅保存仓库标识、owner/name、默认分支与授权状态，不在仓库记录中存 Token。
2. 管理员经 `POST /repositories/{repository_id}/syncs` 创建同步任务；`history_sync_job` 状态为 `PENDING -> RUNNING -> SUCCEEDED/FAILED`，失败保存原因并允许重试。
3. Worker 通过 `HistorySource` 端口读取提交与文件变化；GitHub REST 提供 PR/仓库元数据，GitPython 或只读 Git 适配器可读取批量历史，二者对领域层隐藏。
4. 同一 `(repository_id, commit_sha)` 去重；提交仅纳入窗口一次。成功后生成 `history_snapshot` 与派生索引 `snapshot_file_metric`、`cochange_relation`；重复同步不重复计数，失败不替换上一次可用快照。
5. 共变更强度 `N(A,B)/N(A)` 由关系计数与来源文件计数计算，不在数据库中重复保存冗余比例。

### 4.2 PR 风险分析（UC05—UC13）

1. 后端同步 PR 元数据与 `pull_request_version`；同一 PR 的每次 `(head_sha, base_sha)` 观察值独立保存，当前版本由标志与部分唯一索引保证，旧报告不被覆盖。
2. `POST /pull-requests/{pull_request_id}/analyses` 在权限通过后固定 `pr_version_id、snapshot_id、rule_version_id`；相同四项输入的重复请求复用同一 `risk_analysis_job` 或成功报告。
3. Worker 计算变更规模 `S`、历史活跃度 `H`、关联风险 `C`，保存归一化指标；权重来自不可变 `rule_version`，归一化值与权重计算贡献，不把可推导的贡献/总分作为独立可变源数据。
4. 计算完成后重新核对 GitHub 当前 head/base：均未变则报告为 `CURRENT`；任一变化则本次报告保存为 `STALE` 并提示重新分析；无法核对或超时则任务失败且不产生本次报告，可按相同输入重试或放弃。
5. `GET /risk-reports/{report_id}` 返回冻结输入、动态计算的分数/等级与因素；关联文件查询仅从该报告固定快照返回未在本 PR 修改的候选及提交证据；目标分支变化即使 head 未变也判过期。

### 4.3 审查支持、反馈与规则（UC14—UC22）

- **推荐：** `review` 读取报告与项目成员，排除 PR 作者和无权限者；按相关文件历史经验、近期活跃度、当前负载形成排序和可解释依据。历史不足时返回“暂无可靠推荐”及原因，不虚构分数。
- **反馈：** 报告反馈与文件核查分开存储；文件核查只接受该报告固定候选列表中的路径，每次改判追加记录，不改写 GitHub 审查状态。新版本报告不继承旧核查结论。
- **规则：** 质量管理员提交权重，领域校验每项 `[0,1]` 且总和为 `1`，生成新不可变版本并保留操作者/时间/理由；旧版本只读，可禁用但不能静默覆盖。
- **对比与洞察：** 规则版本对比固定同一 PR 版本和历史快照；趋势、反馈统计与导出只读取授权项目范围，报告保存生成周期与所用规则版本。

## 5. 非功能与横切设计

| 主题 | 设计 | 验证方式 |
| --- | --- | --- |
| 性能 NFR-01 | 首采由 worker 异步执行并记录耗时；分析复用已缓存快照与索引；列表强制分页，相关文件默认 Top-5；任务表按状态/创建时间建索引 | 公开仓库 1 万提交、5000 文件首采 ≤10 分钟；缓存命中、≤50 文件、10 并发下 P95 ≤5 秒且成功率 ≥99% |
| 安全 NFR-02 | OAuth Token 仅服务端 AES-GCM 加密；不透明会话 Cookie；后端逐操作 RBAC；参数化查询；响应/日志脱敏；撤销仓库授权后拒绝读取报告 | 3 角色 × 12 受控接口越权矩阵；检查响应、日志、截图无凭证 |
| 可用性 NFR-03 | 已生成报告不依赖 GitHub 实时可用；同步/分析失败进入可重试状态并记录原因；缓存页面显示生成/索引时间与过期标记 | 模拟 GitHub 429/5xx/超时：缓存报告可读；10 秒内显示可重试失败；恢复后手动重试成功 |
| 可测试性 | 领域规则纯 Python；GitHub/Git/PostgreSQL 通过端口注入；算法使用固定输入与随机种子；OpenAPI 契约测试 | Pytest 单元/集成/契约/验收测试，CI 每次 PR 运行 |
| 可演进性 | 模块表所有权、DTO 与领域对象隔离、版本化 `/api/v1`、迁移由 Alembic 管理 | 禁止跨模块内部导入的架构检查；数据库迁移评审 |
| 可观测性 | 每个响应与日志带 `request_id`；任务记录 `job_id`、状态、尝试次数、错误码与时间戳；不记录 Token/源码正文 | 集成测试断言日志脱敏；任务页面可追踪失败原因 |

## 6. 部署与运行视图

课程部署使用 Docker Compose：`web` 提供构建后的静态 SPA；`api` 运行 FastAPI；`worker` 使用同一后端镜像启动 worker 入口；`db` 为 PostgreSQL 并挂载持久卷。生产/演示环境通过环境变量提供 OAuth Client、数据库连接与加密主密钥，不写入仓库。详细服务器/网络拓扑、部署步骤、回滚与监控将在第 7 课部署图和运维文档中展开；本规约先固定进程和依赖边界。

## 7. 需求到设计映射

| 需求 | 模块 | 核心数据 | API / 设计入口 |
| --- | --- | --- | --- |
| FR-01 | `iam` | `app_user`、`github_credential`、`user_session` | `/auth/github/login`、`/auth/github/callback`、`/auth/me`、`/auth/logout` |
| FR-02 | `iam/history` | `project_membership`、`repository` | `POST /projects/{project_id}/repositories` |
| FR-03 | `history` | `history_sync_job`、`history_snapshot` | `POST /repositories/{repository_id}/syncs`（`mode=full`） |
| FR-04 | `history` | `commit_record`、`snapshot_commit`、`cochange_relation` | 同一同步端点（`mode=incremental`）与任务查询 |
| FR-05 | `analysis` | `pull_request`、`pull_request_version` | `GET /repositories/{repository_id}/pull-requests` |
| FR-06 | `analysis` | `risk_analysis_job`、`risk_assessment`、`risk_factor` | `POST /pull-requests/{id}/analyses`、任务重试/放弃 |
| FR-07 | `analysis` | `risk_assessment`、`risk_factor` | `GET /risk-reports/{id}` |
| FR-08 | `analysis` | `risk_factor`、`rule_version` | `GET /risk-reports/{id}/factors` |
| FR-09 | `analysis/history` | `cochange_relation`、`snapshot_file_metric` | `GET /risk-reports/{id}/related-files` |
| FR-10 | `analysis/history` | `snapshot_commit`、`commit_file_change` | `GET /risk-reports/{id}/evidence?path=...` |
| FR-11 | `analysis` | `pull_request_version`、`risk_assessment` | `GET /pull-requests/{id}/risk-comparison` |
| FR-12 | `analysis` | `pull_request_version`、`risk_assessment` | `GET /users/me/risk-reports` |
| FR-13 | `analysis` | `pull_request_version`、报告结果视图 | `GET /repositories/{repository_id}/risk-queue` |
| FR-14 | `review` | `reviewer_profile`、`reviewer_recommendation` | `GET /risk-reports/{id}/reviewers` |
| FR-15 | `review` | `reviewer_file_experience`、推荐依据快照 | `GET /risk-reports/{id}/reviewers/{user_id}` |
| FR-16 | `review` | `risk_feedback` | `POST /risk-reports/{id}/feedback` |
| FR-17 | `review` | `file_check` | `POST /risk-reports/{id}/file-checks`、历史查询 |
| FR-18 | `insights` | `evaluation_report`、报告聚合 | `GET /projects/{project_id}/risk-trends` |
| FR-19 | `rules` | `risk_rule_set`、`rule_version` | `POST /rule-sets/{rule_set_id}/versions` |
| FR-20 | `analysis` | `rule_version`、固定输入报告对比 | `POST /rule-comparisons` |
| FR-21 | `insights/review` | `risk_feedback`、`file_check`、`evaluation_report` | `GET /projects/{project_id}/feedback-statistics` |
| FR-22 | `insights` | `evaluation_report` | `POST /projects/{project_id}/reports`、报告下载 |
| NFR-01 | `history/analysis` | 快照缓存、任务/查询索引 | 任务异步、分页、Top-5；见第 5 节性能验证 |
| NFR-02 | `iam` + 各模块 | 会话、成员角色、加密凭证 | 后端 RBAC 中间件与各接口 401/403；越权矩阵测试 |
| NFR-03 | `history/analysis` | 不可变报告、任务重试状态 | 缓存报告可读、失败重试/放弃、时间戳与过期状态 |

## 8. 关键取舍与风险

- **统一发布 vs 独立扩容：** 选择模块化单体，以边界清楚的单进程事务换掉微服务运维成本；若某模块以后需要独立扩容，再按 ADR-001 的模块边界拆分。
- **强关系模型 vs 原型 JSON：** 正式数据用 PostgreSQL 关系表；原型 JSON/SQLite 仅用于离线评估，避免把实验实现固化成生产模型。
- **固定输入与可解释性：** 报告不静默覆盖；如果实时 GitHub 不可用，保留上次报告并明确标记时间和过期状态，不把“旧结果”说成“最新”。
- **未决性能参数：** 归一化阈值、风险等级分界、推荐公式具体权重尚未由样本/真实调研确定，留给详细设计与实验评审；API/数据库只固定输入输出结构，不虚构效果。

## 9. 评审与签字

评审检查项、自检结果和真实签字栏见 [概要设计评审记录](review-record.md)。当前文档为评审候选；只有完成组内与教师真实评审后才能标记“已通过”。
