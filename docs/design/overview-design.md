# ChangeScope 概要设计规约（评审候选 v0.2）

> **文档编号：** CS-DD-001 ｜ **日期：** 2026-12-17 ｜ **课程节点：** 第 6 课概要设计
>
> **状态：** 余浩然已签署个人意见，暂缓定稿。待修订复核、另一位组员评审和教师确认。AI 辅助起草内容须在 AI 使用报告中披露。
>
> **配套文档：** [数据库设计](database-design.md) · [OpenAPI 契约](openapi.yaml) · [设计评审记录](review-record.md) · [构件级详细设计](detailed-design.md) · [测试计划](test-plan.md)
> **迭代计划：** [M1/M2 迭代计划与 Milestone 规划](../project/iteration-plan.md)（初拟，评审进行中）
> **架构决策：** [ADR-001 模块化单体](../adr/ADR-001-modular-monolith.md) · [ADR-002 PostgreSQL](../adr/ADR-002-postgresql.md) · [ADR-003 REST/OpenAPI](../adr/ADR-003-rest-openapi.md) · [ADR-004 OAuth/会话](../adr/ADR-004-github-oauth-session.md)

## 1. 目标、范围与约束

概要设计依据 [SRS v1.0](../requirements/SRS_v1.0.md)、[分析模型包 v1.0](../analysis-modeling.md) 和 [追溯矩阵 v1](../requirements/requirements-traceability.md)，为 22 个功能需求与 3 条非功能需求确定软件骨架。

- **团队与边界：** 4 人、一个仓库、课程内逐步交付；只做分析与建议，不代替 GitHub 审批、评论与合并，业务范围与验收指标沿用 SRS，不在此重复定义。
- **设计重点：** 可理解、可测试、可联调；权限在后端执行，固定输入幂等且报告不静默覆盖，外部故障不影响已缓存报告读取。
- **原型边界：** `prototype/` 的 Python + SQLite CLI 只验证核心算法；本规约定义正式 Web 系统和 PostgreSQL 模型，不把原型表直接当线上服务。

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
| `rules` 风险规则 | 校验权重、生成不可变规则版本并维护启停状态 | `scoring_policy`、`risk_rule_set`、`rule_version` | 无业务模块依赖 | FR-19、FR-20 规则来源 |
| `analysis` 风险分析 | 固定 PR 版本/快照/规则，管理分析任务，产出可解释风险报告与关联证据 | `pull_request`、`pull_request_version`、`pull_request_version_file`、`risk_analysis_job`、`analysis_request`、`risk_assessment`、`risk_factor` | `history` 只读端口、`rules` 只读端口 | FR-05—FR-13、FR-20、NFR-01/03 |
| `review` 审查支持 | 生成排除作者/无权限者的推荐，记录报告反馈与逐文件核查 | `reviewer_profile`、`reviewer_file_experience`、`reviewer_recommendation`、`risk_feedback`、`file_check` | `analysis` 只读报告、`iam` 成员与角色 | FR-14—FR-17、NFR-02 |
| `insights` 规则评价 | 在授权项目范围汇总风险趋势、反馈统计并生成导出报告 | `evaluation_report` | `analysis`、`review`、`rules` 只读查询端口 | FR-18、FR-21、FR-22 |

**边界规则：** 每个表只有一个写入模块；其他模块只能通过公开只读查询端口取数。依赖方向保持无环：`iam/history/rules` 为基础，`analysis` 依赖 `history/rules`，`review` 依赖 `analysis/iam`，`insights` 只读前三者结果。前端模块边界与 API 资源边界一致。

## 4. 关键运行流程

### 4.1 仓库授权与历史同步（UC02—UC04）

1. 质量管理员关联自己有权访问的 GitHub 仓库并创建同步任务；`history_sync_job` 持久化 `PENDING/RUNNING/SUCCEEDED/FAILED`、重试次数与错误，失败不替换上一次可用快照。
2. Worker 通过 `HistorySource` 端口读取提交与文件变化；GitHub REST 提供 PR/仓库元数据，GitPython/只读 Git 适配器读取批量历史，协议细节对领域层隐藏。
3. 同一 `(repository_id, commit_sha)` 去重；成功后生成固定 `history_snapshot` 与可重建索引 `snapshot_file_metric/cochange_relation`。共变更强度由关系计数和来源计数计算，不另存冗余比例。

### 4.2 PR 风险分析（UC05—UC13）

1. 同一 PR 的每次 `(head_sha, base_sha)` 观察值独立保存为 `pull_request_version`；当前版本仅一条，旧报告不被覆盖。
2. 发起分析先校验用户权限，按用户与请求键查绑定。新键按 PR 版本、快照和规则版本复用非放弃任务。已放弃任务保留原键，新键可以创建新任务。worker 按固定规则引用的不可变策略计算因素与等级，输出时再舍入。
3. 计算后重新核对 GitHub 当前 head/base：均未变报告为 `CURRENT`；任一变化保存 `STALE` 并提示重新分析；无法核对或超时则失败且不产生本次报告，可按相同输入重试或放弃。
4. 报告接口返回冻结输入与派生分数/因素；关联文件和证据只读该报告固定快照，目标分支变化即使 head 未变也判过期。具体异常分支沿用 [UC06 详细用例](../requirements/detailed-use-cases.md)。

### 4.3 审查支持、反馈与规则（UC14—UC22）

- **推荐与反馈：** `review` 排除 PR 作者与无权限者，历史不足返回“暂无可靠推荐”；报告反馈与文件核查分开、只追加，核查路径必须属于固定报告候选，新版本不继承旧结论。
- **规则与洞察：** `rules` 校验权重生成不可变版本；对比固定同一 PR 版本和快照。`insights` 只读授权项目的报告、反馈和规则聚合，导出保存周期与规则范围。

## 5. 非功能与横切设计

| 主题 | 设计 | 验证方式 |
| --- | --- | --- |
| 性能 NFR-01 | 首采由 worker 异步执行并记录耗时；分析复用快照与索引；列表分页，相关文件默认 Top-5；任务表按状态/创建时间建索引 | 沿用 SRS `6 的仓库规模、并发与时延阈值，不另立第二套指标；测试脚本与原始结果在测试阶段归档 |
| 安全 NFR-02 | OAuth Token 仅服务端 AES-GCM 加密；不透明会话 Cookie；后端逐操作 RBAC；参数化查询；响应/日志脱敏；撤权后拒绝读取 | 按 SRS NFR-02 的 3 角色 × 12 受控接口矩阵做越权测试并检查日志/截图无凭证 |
| 可用性 NFR-03 | 已生成报告不依赖 GitHub 实时可用；同步/分析失败进入可重试状态并记录原因；缓存页面显示生成/索引时间与过期标记 | 按 SRS NFR-03 模拟外部故障：缓存可读、限时可重试、恢复后可重试成功 |
| 可测试性 | 领域规则纯 Python；GitHub/Git/PostgreSQL 通过端口注入；算法使用固定输入与随机种子；OpenAPI 契约测试 | Pytest 单元/集成/契约/验收测试，CI 每次 PR 运行 |
| 可演进性 | 模块表所有权、DTO 与领域对象隔离、版本化 `/api/v1`、迁移由 Alembic 管理 | 禁止跨模块内部导入的架构检查；数据库迁移评审 |
| 可观测性 | 每个响应与日志带 `request_id`；任务记录 `job_id`、状态、尝试次数、错误码与时间戳；不记录 Token/源码正文 | 集成测试断言日志脱敏；任务页面可追踪失败原因 |

## 6. 部署与运行视图

课程部署图（单机 Docker Compose 演示环境）如下；图源见 [deployment-diagram.mmd](../../models/deployment/deployment-diagram.mmd)。

```mermaid
flowchart LR
    User["用户<br/>浏览器（Vue 3 SPA）"]

    subgraph Host["课程部署主机（Docker Compose）"]
        subgraph Edge["对外入口区（仅暴露 HTTPS 443）"]
            Web["web 容器<br/>静态 SPA + /api/v1 同源反向代理"]
        end
        subgraph Internal["内部服务网络（不直接暴露公网）"]
            API["api 容器<br/>FastAPI :8000"]
            Worker["worker 容器<br/>同步 / 分析任务<br/>无入站端口"]
            DB[("db 容器<br/>PostgreSQL :5432<br/>持久卷")]
        end
    end

    GH["GitHub<br/>OAuth / REST API / 只读 Git"]

    User -->|"HTTPS 443"| Web
    Web -->|"/api/v1 反向代理"| API
    API -->|"SQL（内网）"| DB
    Worker -->|"SQL（内网）"| DB
    API -->|"HTTPS 出站（OAuth / REST）"| GH
    Worker -->|"HTTPS 出站（只读 Git / REST）"| GH
```

- **网络边界：** 只暴露 `web` 的 HTTPS 443；`api`、`worker`、`db` 位于内部服务网络，不对公网暴露端口；浏览器不直接连接数据库。
- **进程与持久化：** `web` 提供构建后的静态 SPA 和同源 `/api/v1` 反向代理；`api` 运行 FastAPI；`worker` 使用同一后端镜像启动 worker 入口、无入站端口；`db` 为 PostgreSQL 并挂载持久卷。
- **外部与秘密：** GitHub OAuth、REST API 和只读 Git 通过 HTTPS 出站；OAuth Client、数据库连接、加密主密钥通过环境变量/秘密机制提供，不写入仓库、日志或镜像。
- **环境边界：** 这是课程演示用单机部署，不宣称生产级高可用；实际服务器地址、端口、部署步骤、回滚和监控在部署/运维文档中补充，不把演示部署结果当作生产验证。

## 7. 需求到设计映射

| 需求 | 模块 | 核心数据 | API / 设计入口 |
| --- | --- | --- | --- |
| FR-01 | `iam` | `app_user`、`github_credential`、`user_session` | `/auth/github/login`、`/auth/github/callback`、`/auth/me`、`/auth/logout` |
| FR-02 | `iam/history` | `project_membership`、`repository` | `POST /projects/{project_id}/repositories` |
| FR-03 | `history` | `history_sync_job`、`history_snapshot` | `POST /repositories/{repository_id}/syncs`（`mode=full`） |
| FR-04 | `history` | `commit_record`、`snapshot_commit`、`cochange_relation` | 同一同步端点（`mode=incremental`）与任务查询 |
| FR-05 | `analysis` | `pull_request`、`pull_request_version` | `GET /repositories/{repository_id}/pull-requests` |
| FR-06 | `analysis` | `risk_analysis_job`、`analysis_request`、`risk_assessment`、`risk_factor` | `POST /pull-requests/{id}/analyses`、任务重试/放弃 |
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
| FR-19 | `rules` | `scoring_policy`、`risk_rule_set`、`rule_version` | `POST /rule-sets/{rule_set_id}/versions` |
| FR-20 | `analysis` | `rule_version`、固定输入报告对比 | `POST /rule-comparisons` |
| FR-21 | `insights/review` | `risk_feedback`、`file_check`、`evaluation_report` | `GET /projects/{project_id}/feedback-statistics` |
| FR-22 | `insights` | `evaluation_report` | `POST /projects/{project_id}/reports`、报告下载 |
| NFR-01 | `history/analysis` | 快照缓存、任务/查询索引 | 任务异步、分页、Top-5；见第 5 节性能验证 |
| NFR-02 | `iam` + 各模块 | 会话、成员角色、加密凭证 | 后端 RBAC 中间件与各接口 401/403；越权矩阵测试 |
| NFR-03 | `history/analysis` | 不可变报告、任务重试状态 | 缓存报告可读、失败重试/放弃、时间戳与过期状态 |

## 8. 评审与签字

评审检查项、自检结果和真实签字栏见 [概要设计评审记录](review-record.md)。余浩然支持 ADR-001～004 的方向，请在定稿前统一仓库授权、错误响应和数据删除要求。签字与复核条件见评审记录第 4.1 节。

构件级展开见 [详细设计规约](detailed-design.md)，对应的测试与迭代安排分别见 [测试计划](test-plan.md)、[迭代计划](../project/iteration-plan.md)；这些文档同样处于评审候选状态，不因本文已引用而视为已签字。
