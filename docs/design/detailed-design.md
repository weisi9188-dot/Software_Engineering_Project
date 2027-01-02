# ChangeScope 构件级详细设计规约（第7课评审候选 v0.2）

> **文档编号：** CS-DD-002 ｜ **日期：** 2026-12-23 ｜ **课程节点：** 第 7 课详细设计与迭代计划 ｜ **修订日期** 2026-12-29
>
> **状态：** 评审候选。2026-12-25，余浩然提出“修改后复核”，王耀增提出“修改后通过”。两人的[评审意见](review-record-07.md#4-评审意见与结论)已归档，待修订复核和教师确认。
>
> **上游依据：** [SRS v1.0](../requirements/SRS_v1.0.md) · [分析模型包 v1.0](../analysis-modeling.md) · [概要设计规约](overview-design.md) · [数据库设计](database-design.md) · [OpenAPI 契约](openapi.yaml)
>
> **配套计划：** [迭代计划](../project/iteration-plan.md) · [测试计划](test-plan.md) · [第7课评审记录](review-record-07.md)
>
> **AI 使用声明：** 本稿由 AI 辅助起草、交叉检查和整理；构件边界、接口取舍、参数配置与评审结论须由小组核对并承担最终责任，不得以 AI 输出代替人工评审或签字。

## 1. 目标、范围与设计原则

### 1.1 本稿解决什么

[概要设计规约](overview-design.md)确定了模块化单体、六个业务模块、PostgreSQL 数据所有权和 OpenAPI 契约。本规约把首轮编码必须落地的两个核心模块展开到**可编码、可测试、可验收**的构件级：

1. `history`：仓库与历史。负责历史同步、不可变快照、文件度量与共变更索引，以及固定快照上的关联查询。
2. `analysis`：PR 版本、风险分析任务、固定输入报告、分数/因素解释、相关文件与提交证据查询。

`iam`、`rules`、`review`、`insights` 保留概要设计粒度；本稿只定义 `history` 与 `analysis` 实际消费的端口，不提前实现推荐、反馈、规则配置和趋势导出。

### 1.2 设计约束

- **接口以 OpenAPI 为准：** 不新增 REST 路径；本稿只细化为实现这些接口所需的内部构件、端口和事务规则。现有路径和 schema 见 [openapi.yaml](openapi.yaml)。
- **数据归属**　`analysis` 管理每次请求与任务的绑定，`rules` 管理不可变评分策略。两张新增表及约束见[数据库设计](database-design.md)第 3 节。
- **首轮切片优先：** 先完成审查员能观察到的“固定输入报告 → 关联文件 → 提交证据”路径，再扩展到真实 GitHub 同步与分析创建，具体切分见 [迭代计划](../project/iteration-plan.md)。
- **可解释优先于“预测”：** 共变更强度和历史活跃度只是启发式审查提示，不表述为缺陷概率、静态依赖或已证实的审查效果。
- **失败公开：** 任务失败保留状态和原因；报告不静默覆盖；版本变化显示过期；空结果不伪装成“无风险”。

### 1.3 术语

| 术语 | 在本稿中的含义 |
| --- | --- |
| 固定输入 | `pull_request_version`（head/base）、`history_snapshot`、`rule_version` 三者的组合 |
| 快照 | 一次成功历史同步生成的不可变窗口、提交集合、文件度量和共变更关系 |
| 报告 | 由一次成功分析任务产生的 `risk_assessment` 及其 `risk_factor`；生成后不可覆盖 |
| 过期 | PR 当前 head/base 与报告固定输入不一致；旧报告仍可读取用于审计 |
| 候选关联文件 | 与 PR 直接修改文件有历史共变更关系、且未被本次 PR 直接修改的目标文件 |

## 2. 构件模型与运行边界

### 2.1 构件与依赖图

图源：[component-diagram.mmd](../../models/component/component-diagram.mmd)。

```mermaid
flowchart LR
    UI["Vue 3 SPA<br/>PR 审查页 / 关联文件 / 证据"]
    API["FastAPI 接口层<br/>会话 / RBAC / DTO"]
    WK["Worker 进程<br/>同步与分析任务"]

    subgraph HIST["history 构件（拥有仓库、快照与索引）"]
        HA["HistoryApplicationService<br/>仓库授权/同步/快照读取"]
        SB["SnapshotBuilder + CoChangeIndexer"]
        CQ["CoChangeQueryService"]
        RA["RepositoryAccessPort<br/>授权状态"]
        GA["GitHistoryAdapter"]
        GRA["GitHubRepositoryAccessPort"]
        HA --> SB
        HA --> GA
        HA --> GRA
    end

    subgraph ANA["analysis 构件（拥有 PR、任务与报告）"]
        AA["AnalysisApplicationService<br/>发起/重试/放弃与报告查询"]
        PR["PullRequestSyncService / StalenessChecker"]
        PF["PullRequestRefreshRunner<br/>周期刷新"]
        GPS["GitHubPullRequestSourcePort<br/>/ GitHubRefPort"]
        RJ["RiskJobRunner"]
        SP["ScoringPolicy"]
        AA --> PR
        PF --> PR
        PR --> GPS
        RJ --> SP
    end

    subgraph SUP["其他模块（概要设计粒度）"]
        IAM["iam<br/>会话与项目 RBAC"]
        RULES["rules<br/>只读规则版本"]
    end

    GH["GitHub REST / 只读 Git"]
    DB[("PostgreSQL")]

    UI --> API
    API --> IAM
    API --> HA
    API --> AA
    WK --> HA
    WK --> RJ
    WK --> PF
    GA --> GH
    GRA --> GH
    GPS --> GH
    AA -->|"SnapshotQueryPort / CoChangeQueryPort"| CQ
    AA -->|"RepositoryAccessPort"| RA
    RJ -->|"CoChangeQueryPort"| CQ
    RJ -->|"RuleVersionQueryPort"| RULES
    HA --> DB
    CQ --> DB
    RA --> DB
    AA --> DB
    RJ --> DB
```

> **依赖方向：** `analysis → history`、`analysis → rules` 只通过公开查询端口；`history` 不依赖 `analysis`；`review`、`insights` 本轮不实现，后续仅只读 `analysis` 的公开查询端口。任何模块不得直接读写其他模块拥有的表。

### 2.2 运行单元与调用边界

| 运行单元 | 职责 | 允许调用 | 禁止事项 |
| --- | --- | --- | --- |
| `web` | 展示报告、关联文件、证据；收集输入；展示加载/空/过期/错误状态 | 只调用 `/api/v1` | 不在前端判定项目权限、分数或过期状态 |
| `api` | 协议转换、参数校验、会话与 RBAC 入口、调用应用服务 | `iam`、`history`、`analysis` 的公开应用接口 | 不写 SQL，不直接调用 worker 内部函数 |
| `worker` | 拉取并执行同步/分析任务，调用同一套应用服务 | 领域/应用层、公开端口 | 不复制评分/过滤规则，不接收浏览器请求 |
| `db` | 保存授权、快照、任务、报告、因素及审计字段 | 仅通过各模块的数据访问层访问 | 不保存 GitHub Token 明文、源码正文或前端会话原文 |

`api` 与 `worker` 共享同一代码库和 PostgreSQL；后台任务必须落库后再由 worker 执行，API 不得在请求线程中等待长时间同步。

## 3. `history` 构件详细设计

### 3.1 职责与边界

`history` 管理授权仓库的元数据、历史同步任务、历史快照、提交与文件变更事实、文件历史度量和共变更关系。**仓库授权、撤销和仓库元数据列表**也由本构件负责；它不计算风险分数、不读取规则权重、不生成 PR 报告。

**拥有的表：** `repository`、`history_sync_job`、`history_snapshot`、`commit_record`、`commit_file_change`、`snapshot_commit`、`snapshot_file_metric`、`cochange_relation`。

### 3.2 对外接口

#### 3.2.1 HTTP 接口（由接口层调用）

| 端点 | operationId | 行为 | 成功响应 | 主要异常 |
| --- | --- | --- | --- | --- |
| `GET /projects/{project_id}/repositories` | `listProjectRepositories` | 列出当前项目已关联的仓库（项目成员可读） | `200 RepositoryList` | 401；403 非项目成员；404 项目不存在 |
| `POST /projects/{project_id}/repositories` | `authorizeRepository` | 质量管理员把当前账号有权限访问的 GitHub 仓库关联到项目；校验 GitHub 访问权后写入授权状态 | `201 Repository` | 403 非质量管理员或 GitHub 无权限；409 重复授权；422 参数无效 |
| `DELETE /repositories/{repository_id}` | `revokeRepository` | 撤销仓库授权；保留历史记录和审计时间，立即阻止在线读取 | `204` | 403 非质量管理员；404 授权范围内仓库不存在 |
| `POST /repositories/{repository_id}/syncs` | `startRepositorySync` | 创建或复用同步任务；请求体含 `mode`、`target_ref` 及可选窗口参数 | `202 SyncJob` | 403 非质量管理员；404 授权范围内仓库不存在；409 已有活动任务或幂等键冲突；422 参数不合法 |
| `GET /sync-jobs/{job_id}` | `getSyncJob` | 查看状态、错误、尝试次数、结果快照 ID | `200 SyncJob` | 404 授权范围内任务不存在；403 无项目权限 |
| `POST /sync-jobs/{job_id}/retry` | `retrySyncJob` | 对失败任务以相同仓库、目标和参数重试 | `202 SyncJob` | 409 非失败状态；404 |
| `GET /repositories/{repository_id}/snapshots` | `listHistorySnapshots` | 按仓库分页列出历史快照，最新在前（项目成员可读） | `200 SnapshotPage` | 403；404 |

**角色边界：** `authorizeRepository`、`revokeRepository`、`startRepositorySync`、`retrySyncJob` 只允许项目内的质量管理员；仓库/快照/任务的读取允许项目成员；`GET /projects/{project_id}/repositories` 至少要求项目成员。接口层完成认证和项目 RBAC 检查；应用服务接收 `ActorContext`（用户、项目角色、请求 ID），不解析 Cookie，也不读取会话表。

**仓库授权/撤销流程：**

1. 质量管理员只提交 `{"github_repo_id": 123}`。缺少正整数 ID 或夹带 `full_name`、状态等字段返回 422。服务端通过 `GitHubRepositoryAccessPort` 核验当前账号的读取权限，按该 ID 取回 `full_name` 和 `default_branch`，写入 `authorization_status=ACTIVE` 后返回 201。无权返回 403，项目内重复绑定返回 409。
2. 仓库列表返回授权仓库；仓库撤销把状态改为 `REVOKED`并写 `revoked_at`，不物理删除历史行。撤销事务提交后，`analysis` 的报告读取通过 `RepositoryAccessPort` 立即拒绝该仓库；后台对受影响报告执行 `INVALID` 标记（允许最终一致，但不得再返回在线数据）。
3. 撤权后立即拒绝同步、重试、分析与在线读取，返回 403。先检查权限，再处理幂等键或任务状态。已保存的快照和报告仅供审计。

#### 3.2.2 供 `analysis` 使用的只读端口（非 HTTP）

```python
class SnapshotQueryPort(Protocol):
    def get(self, snapshot_id: UUID) -> SnapshotRef: ...
    def latest_for_repository(self, repository_id: UUID) -> SnapshotRef | None: ...

class RepositoryAccessPort(Protocol):
    def is_authorized(self, repository_id: UUID) -> bool: ...

class CoChangeQueryPort(Protocol):
    def query(
        self,
        *,
        snapshot_id: UUID,
        changed_paths: Sequence[str],
        min_strength: Decimal = Decimal("0"),
        top: int | None = 5,
    ) -> CoChangeQueryResult: ...
```

`top=None` 仅供评分内部查询使用，表示不应用 Top-N 限额；HTTP 查询的 `top` 仍为 1—20。`min_strength` 省略时为 `0.0`，与 OpenAPI 的默认值一致。

```python
@dataclass(frozen=True)
class RelatedPair:
    target_path: str
    source_path: str
    co_change_count: int
    source_change_count: int
    strength: Fraction             # 由两项计数构造，返回 API 时再转十进制
    commit_shas: tuple[str, ...]
    sample_limited: bool

@dataclass(frozen=True)
class FileMetric:
    path: str
    change_count: int

@dataclass(frozen=True)
class CoChangeQueryResult:
    status: str                    # OK | NO_CHANGES | INSUFFICIENT_HISTORY | NO_MATCH
    items: tuple[RelatedPair, ...]
    low_history: tuple[str, ...]   # 历史修改次数不足的 PR 修改文件
    changed_file_metrics: tuple[FileMetric, ...]  # PR 修改文件在固定快照中的完整修改次数
```

`SnapshotQueryPort` 是只读端口；`get` 找不到快照时抛出领域异常 `SnapshotNotFound`，不返回猜测值。`CoChangeQueryPort` 不访问 GitHub，只读取固定快照内的提交、度量和关系。

### 3.3 依赖端口

```python
class GitHistorySourcePort(Protocol):
    def resolve_ref(self, repository_id: UUID, ref: str) -> str: ...
    def collect_commits(
        self, repository_id: UUID, base_sha: str, limit: int
    ) -> Sequence[CommitFacts]: ...

class RepositoryStore(Protocol):
    def get_authorized(self, repository_id: UUID) -> RepositoryRecord | None: ...
    def list_for_project(self, project_id: UUID, page: int, limit: int) -> Page[RepositoryRecord]: ...

class GitHubRepositoryAccessPort(Protocol):
    def resolve_readable(self, actor: ActorContext, github_repo_id: int) -> RepositoryMetadata: ...

class SyncJobStore(Protocol):
    def create_or_get(self, job: NewSyncJob) -> tuple[SyncJobRecord, bool]: ...
    def claim_next(self, worker_id: str) -> SyncJobRecord | None: ...
    def mark_running(self, job_id: UUID, at: datetime) -> None: ...
    def mark_succeeded(self, job_id: UUID, snapshot_id: UUID, new_commits: int, at: datetime) -> None: ...
    def mark_failed(self, job_id: UUID, code: str, message: str, at: datetime) -> None: ...
```

- `GitHistorySourcePort` 有两个实现：`LocalGitAdapter`（课程与测试使用）和 `GitHubRestAdapter`（M2 接入）。两者对应用层返回相同的 `CommitFacts`，协议差异不进入领域逻辑。
- `GitHubRepositoryAccessPort` 由 `iam`/GitHub 适配层实现，使用当前用户已授权的 GitHub 凭证校验仓库读取权限并返回已核实的 ID、名称和默认分支；Token 不离开该端口，也不进入 `history` 的领域对象。
- `SyncJobStore` 的 `create_or_get` 在事务中按 `(repository_id, idempotency_key)` 复用任务；并发创建由数据库唯一约束兜底。`NewSyncJob` 包含 `mode`、`target_ref` 以及 `window_limit`、`max_files_per_commit`、`min_support`，供 worker 异步执行；这些参数随任务持久化，不能只存在请求内存中。
- `mark_succeeded` 将成功任务的结果快照写回 `history_sync_job.snapshot_id`：新建快照时指向新快照；复用已有快照时也指向该快照，因此 `GET /sync-jobs/{id}` 可稳定返回 `snapshot_id`。
- `claim_next` 使用 `SELECT … FOR UPDATE SKIP LOCKED` 或等价的行锁语义，保证同一任务不会被两个 worker 同时执行。
- 所有时间由统一的 `Clock` 提供 UTC 时间；ID 由 UUID 生成器提供。

**同步参数校验：** `SyncCreate` 的可选参数按 OpenAPI 范围校验：`window_limit` 1—10000、`max_files_per_commit` 1—500、`min_support ≥ 1`；省略时使用默认值 300/30/2 并写入任务。幂等键相同时，`mode/target_ref` 和所有窗口参数必须一致，否则 409。非质量管理员即使传入合法参数也返回 403。

### 3.4 内部构件

| 内部构件 | 类型 | 职责 | 关键方法 |
| --- | --- | --- | --- |
| `HistoryApplicationService` | 应用服务 | 仓库授权/撤销/列表；创建/复用/重试同步任务；查询任务和快照 | `authorize_repository`、`revoke_repository`、`list_repositories`、`start_sync`、`get_job`、`retry`、`list_snapshots` |
| `HistoryJobRunner` | Worker 用例 | 领取任务、解析首父提交、收集历史、调用快照构建，记录成功/失败 | `run(job_id)` |
| `SnapshotBuilder` | 领域服务 | 将提交窗口转换为不可变快照，写入提交选择和文件度量 | `build(repository, base_sha, commits, options)` |
| `CoChangeIndexer` | 领域服务 | 从提交事实计算文件修改次数与有向共变更关系 | `calculate(commits, min_support)` |
| `CoChangeQueryService` | 查询服务 | 对固定快照按 PR 修改文件和阈值返回候选及证据 | `query(...)` |
| `GitHistoryAdapter` | 基础设施 | 通过只读 Git 或 GitHub REST 读取提交与文件变化 | `resolve_ref`、`collect_commits` |

**协作边界：** `SnapshotBuilder` 不调用 GitHub；`CoChangeQueryService` 不计算新索引，只读已发布快照；`HistoryJobRunner` 不直接写快照表，必须调用 `SnapshotBuilder` 和仓储。

### 3.5 数据所有权与不变量

- 一个仓库同时最多只有一个 `PENDING` 或 `RUNNING` 的同步任务（部分唯一索引实现）。
- 仓库以 `(project_id, github_repo_id)` 唯一；撤销只改授权状态和 `revoked_at`，不物理删除历史；撤销后同步/读取写入路径拒绝该仓库。
- 同一 `(repository_id, commit_sha)` 只保存一份提交事实；同一提交在快照窗口内不重复计数。
- 快照一旦成功发布，`history_snapshot`、`snapshot_commit`、`snapshot_file_metric`、`cochange_relation` 不再修改；重新同步只能生成新的快照。
- 成功快照必须来自唯一一次 `history_sync_job`（`history_snapshot.source_job_id`）；成功任务的结果由 `history_sync_job.snapshot_id` 指向，复用已有快照时二者可以不同。
- 失败的同步任务不得替换当前可用快照；复用已有快照不产生新的快照行，成功任务通过 `snapshot_id` 关联已有快照。
- `cochange_relation` 只保存计数，不保存可变的派生比例；`strength = co_change_count / source_change_count` 在查询时计算。
- 快照构建只纳入指定窗口内的提交；证据提交必须属于该快照的 `snapshot_commit` 集合，不得出现快照基准时间以后的提交。
- 提交窗口、文件数上限和最小支持次数既保存在快照元数据中，也保存在成功任务中，用于解释和重现同一统计口径。

### 3.6 同步任务流程

```text
POST /syncs（或 retry）
  └─ API 鉴权、校验仓库属于当前项目且为 ACTIVE、校验 mode/target_ref 与窗口参数
     └─ HistoryApplicationService.start_sync
        ├─ 按 (repository_id, idempotency_key) 查/建 history_sync_job
        ├─ 写入 mode/target_ref/window_limit/max_files_per_commit/min_support
        ├─ 校验同一幂等键的请求参数一致；不一致返回 409
        └─ 提交事务，返回 202 与 job_id
Worker 循环
  └─ HistoryJobRunner.run(job_id)
     ├─ 原子 claim：PENDING → RUNNING，attempt_count + 1，写 started_at
     ├─ 通过 GitHistorySourcePort 解析 base_sha 并读取窗口提交
     ├─ 过滤合并提交、单次文件数超过上限的提交，并对重复 SHA 去重
     ├─ 若相同 (repository_id, base_sha, window_limit, max_files_per_commit, min_support)
     │  已有快照：
     │    在一个事务中把任务标为 SUCCEEDED、snapshot_id=已有快照、new_commit_count=0
     │    不新建快照，不改写已有快照
     └─ 否则在单个数据库事务中：
        1) 写入新 history_snapshot；
        2) 写入 snapshot_commit；
        3) 写入 snapshot_file_metric；
        4) 写入 cochange_relation；
        5) 把任务标为 SUCCEEDED，写 snapshot_id、new_commit_count 与 finished_at
```

- **失败规则：** 失败时回滚快照/索引事务，并在独立事务中把任务标为 `FAILED`、保存 `error_code/error_message`；已有快照仍可读、可查询。成功任务与快照结果同事务提交，避免出现“快照已发布但任务仍悬挂”的中间态。
- **增量同步口径：** `mode=incremental` 以新的目标分支 base 生成新快照，复用 `commit_record` 中已经采集的提交，只为缺少的提交读取文件清单；不修改旧快照，也不做逐对增量更新。此行为在 M2 验收，不在 M1 承诺。
- **默认参数与覆盖：** `window_limit=300`、`max_files_per_commit=30`、`min_support=2`；请求可以按 OpenAPI 范围覆盖，省略时使用默认值并写入任务。它们随任务保存，也随快照保存，作为查询时的统计口径。参数调整必须生成新快照，不能改写旧快照。

### 3.7 共变更计算与查询

**计算：**

1. 只考虑非合并提交；按 `base_sha` 向前取最近 `window_limit` 条符合采集规则的提交。
2. 单次提交的不同路径集合超过 `max_files_per_commit` 时丢弃该提交，避免格式化/生成文件造成噪声；相同 SHA 重复出现只计一次。
3. 对提交内按字典序排列的文件对 `(left, right)` 计数；每个文件维护修改次数。
4. 只保留共修改次数不少于 `min_support` 的关系；为两个方向分别保存 `(source, target, co_change_count)`，分母是 `source` 的文件修改次数。
5. 同时保存支撑该关系的提交 SHA（后续通过 `snapshot_commit` 与 `commit_file_change` 取时间），不保存未来提交。

**查询（对应 UC09）：**

1. 读取报告对应的固定 `pull_request_version_file` 路径集合 `changed`；为空时返回 `status=NO_CHANGES`。
2. 校验报告固定快照属于同一仓库；不存在返回 `404`，不跨仓库查询。
3. 对每个 `source ∈ changed`，从 `cochange_relation` 找 `target ∉ changed` 且 `co_change_count ≥ snapshot.min_support`、`strength ≥ min_strength` 的关系。
4. 如果 `changed` 中所有文件的历史修改次数都小于 `min_support`，返回 `INSUFFICIENT_HISTORY`；有候选且至少一个来源历史足够时返回 `OK`；经过过滤没有候选时返回 `NO_MATCH`。
5. 按目标路径分组。组内依次按精确强度降序、共修改次数降序、来源路径升序选首项。组间按首项强度降序、支持次数降序、目标路径升序排列。路径按 UTF-8 字节序比较，`top` 限制目标数。分母为零时跳过该关系。
6. 返回时每个 `(target, source)` 展开为一条 `RelatedFile`；同一目标保留多个来源时由前端按目标聚合展示。`sample_limited = source_change_count < 5`。
7. 证据 SHA 只从该快照的提交交集查询；提交时间取 `commit_record.committed_at`，不访问 GitHub。
8. `changed_file_metrics` 返回所有 PR 修改文件在固定快照中的 `change_count`（无历史记录为 0），供 `ScoringPolicy` 计算 `HISTORY` 原始值；它不依赖是否返回候选。

**查询参数与评分口径：** HTTP `min_strength` 省略时为 `0.0`，`top` 省略时为 5（范围 1—20）；评分内部使用同一快照和同一候选过滤规则，但不应用 UI 的 `min_strength`/`top` 参数（`min_strength=0.0`、`top=None`），只按快照 `min_support` 和“排除本次 PR 已修改文件”计算最大关联强度，避免同一固定输入因页面参数不同得到不同分数。

> **路径口径说明：** 首版正式设计只按固定快照中的历史路径返回候选，不在查询时调用 GitHub 核对 PR head 的文件树或自动跟随改名。原型 `prototype/` 的 head 路径验证用于研究验证，正式系统首版不依赖它；若后续要消除历史路径已删除/改名的歧义，应新增不可变候选快照表并按变更流程评审，不改变快照本身的不可变语义。

### 3.8 查询性能与索引

在 M1/M2 迁移中至少验证下列访问路径（索引名称可在实现时确定）：

- `cochange_relation(snapshot_id, source_path)` 按来源取关系；
- `snapshot_file_metric(snapshot_id, file_path)` 取来源历史次数；
- `snapshot_commit(snapshot_id, commit_id)` 与 `commit_file_change(commit_id, path)` 取共同提交证据；
- `history_snapshot(repository_id, created_at)` 取最新可用快照；
- `commit_record(repository_id, commit_sha)` 去重。

`history` 相对第六课基线补充以下同步字段：`history_sync_job` 增加 `window_limit`、`max_files_per_commit`、`min_support` 和可空 `snapshot_id`（见[数据库设计](database-design.md)）；本构件不新增表，不把查询结果写回快照。若迁移阶段发现现有索引不足，以新增索引解决；这些字段与 `RiskReport` 的快照时间字段作为本轮候选变更一并评审。默认 `top=5`，上限遵循 OpenAPI 的 `20`；列表结果使用固定排序，保证重复查询确定性。

### 3.9 主要失败与处理

| 情况 | 处理 | 可观察结果 |
| --- | --- | --- |
| GitHub 限流、网络失败、仓库不可访问 | 任务失败，记录 `GITHUB_UNAVAILABLE` / `GITHUB_RATE_LIMITED` 等错误；不生成新快照 | 任务页显示失败原因与重试；旧快照仍可用 |
| 跨项目或仓库已撤权，或授权范围内资源缺失 | 前两种返回 403，已授权范围内确实缺失返回 404 | 统一错误体 |
| 同步失败或 worker 中断 | 任务 `FAILED`；已提交事务回滚；下一次重试使用同一任务 | `attempt_count`、`error_code` 可查 |
| 重复幂等键但参数不同 | 409 `IDEMPOTENCY_KEY_REUSED` | 不创建第二任务 |
| 无候选、无变更、历史不足 | 正常 `200`，返回明确的 `status` | 页面不显示“无风险” |
| 快照参数变化 | 新快照；旧快照不变 | 旧报告仍可按旧快照复算 |

## 4. `analysis` 构件详细设计

### 4.1 职责与边界

`analysis` 拥有 PR 及 PR 版本、分析任务、风险报告、风险因素和报告查询；它通过只读端口取得历史快照/共变更与规则版本，通过外部端口核对 GitHub 当前 head/base。它不负责仓库历史采集，也不负责审查员推荐、人工反馈和导出。

**拥有的表：** `pull_request`、`pull_request_version`、`pull_request_version_file`、`risk_analysis_job`、`analysis_request`、`risk_assessment`、`risk_factor`。

> `pull_request` 的远端同步在本轮按 M2 落地；M1 只用种子脚本写入的演示 PR/版本和固定报告，所有查询仍走正式接口。

### 4.2 对外接口

| 端点 | operationId | 行为 | 成功响应 | 主要异常 |
| --- | --- | --- | --- | --- |
| `GET /repositories/{repository_id}/pull-requests` | `listPullRequests` | 读取授权仓库最近同步的 PR 列表和当前版本（缓存视图） | `200 PullRequestPage` | 403 非开发人员/审查员；404 |
| `POST /pull-requests/{pull_request_id}/analyses` | `startPrAnalysis` | 以 PR 当前版本、可选快照、可选规则版本创建或复用固定输入任务 | `202 AnalysisStartResponse` | 409 无可固定输入/幂等冲突；422；403 |
| `GET /analysis-jobs/{job_id}` | `getRiskAnalysisJob` | 读取任务状态、错误和固定输入 | `200 RiskAnalysisJob` | 404；403 |
| `POST /analysis-jobs/{job_id}/retry` | `retryRiskAnalysisJob` | 失败任务按相同固定输入重试 | `202 RiskAnalysisJob` | 409 非失败状态 |
| `POST /analysis-jobs/{job_id}/abort` | `abortRiskAnalysisJob` | 放弃失败任务 | `200 RiskAnalysisJob` | 409 非失败状态 |
| `GET /risk-reports/{report_id}` | `getRiskReport` | 返回固定输入、分数、等级和因素 | `200 RiskReport` | 404；403 |
| `GET /risk-reports/{report_id}/factors` | `listRiskFactors` | 返回因素明细与权重贡献 | `200 RiskFactorList` | 404；403 |
| `GET /risk-reports/{report_id}/related-files` | `listRelatedFiles` | 按报告固定快照查询关联文件 | `200 RelatedFileList` | 404；403；422；快照不存在 |
| `GET /risk-reports/{report_id}/evidence` | `getRelationEvidence` | 返回某目标文件的所有来源与提交证据 | `200 EvidenceDetail` | 404；422 非候选路径；403 |
| `GET /pull-requests/{id}/risk-comparison` | `comparePullRequestVersions` | M3 版本比较；本稿保留接口映射 | `200 RiskComparison` | 404；422 |
| `GET /risk-reports/{id}/reviewers` 等 | — | 属于 `review`，本稿不展开 | — | — |

**角色边界（按 SRS 权限矩阵）：**

- 发起分析（`startPrAnalysis`）只允许项目内开发人员；重试/放弃任务只允许项目内开发人员；任务读取允许项目内开发人员。
- PR 列表、报告总览、因素、关联文件、证据只允许项目内开发人员和代码审查员；质量管理员不得查看单个 PR 的解释、关联文件或证据（SRS FR-05—FR-10）。
- 所有读取都必须同时校验：项目成员角色、仓库 `authorization_status=ACTIVE`、对象（PR/任务/报告）属于该仓库/项目。质量管理员通过项目级趋势/反馈/导出获得信息，不经过这些单 PR 接口。
- 上述角色由 `iam` 的项目成员关系判定，接口层与应用服务都不得省略；应用服务接收 `ActorContext`，不自行信任前端传入的角色。

#### 4.2.1 内部应用接口

```python
class AnalysisApplicationService:
    def start(self, actor: ActorContext, pull_request_id: UUID,
              request: AnalysisStartRequest, idempotency_key: str) -> AnalysisStartResponse: ...
    def get_job(self, actor: ActorContext, job_id: UUID) -> RiskAnalysisJobView: ...
    def retry(self, actor: ActorContext, job_id: UUID) -> RiskAnalysisJobView: ...
    def abort(self, actor: ActorContext, job_id: UUID) -> RiskAnalysisJobView: ...

class PullRequestSyncService:
    def refresh_repository(self, repository_id: UUID) -> RefreshResult: ...
    def list(self, actor: ActorContext, repository_id: UUID, state: str,
             page: int, limit: int) -> PullRequestPageView: ...
    def freeze_current_version(self, actor: ActorContext,
                               pull_request_id: UUID) -> PullRequestVersionRecord: ...

class ReportQueryService:
    def get_report(self, actor: ActorContext, report_id: UUID) -> RiskReportView: ...
    def list_factors(self, actor: ActorContext, report_id: UUID) -> RiskFactorListView: ...
    def list_related_files(self, actor: ActorContext, report_id: UUID,
                           min_strength: Decimal, top: int) -> RelatedFileList: ...
    def get_evidence(self, actor: ActorContext, report_id: UUID,
                     target_path: str) -> EvidenceDetail: ...
```

### 4.3 依赖端口

```python
class RuleVersionQueryPort(Protocol):
    def get(self, version_id: UUID) -> RuleVersionRecord | None: ...
    def list_active(self, project_id: UUID) -> Sequence[RuleVersionRecord]: ...

class RepositoryAccessPort(Protocol):
    def is_authorized(self, repository_id: UUID) -> bool: ...

class GitHubRefPort(Protocol):
    def current_pr_refs(self, repository_id: UUID, number: int) -> PullRequestRefs | None: ...
    # None 表示暂时无法核对；异常表示应重试的外部故障

class GitHubPullRequestSourcePort(Protocol):
    def list_pull_requests(self, repository_id: UUID, state: str,
                           page: int, limit: int) -> Page[PullRequestFacts]: ...
    def list_changed_files(self, repository_id: UUID, number: int,
                           head_sha: str, base_sha: str) -> Sequence[ChangedFileFact]: ...

class PullRequestStore(Protocol):
    def upsert_pull_request(self, fact: PullRequestFacts) -> PullRequestRecord: ...
    def get_current_version(self, pull_request_id: UUID) -> PullRequestVersionRecord | None: ...
    def observe_version(self, observed: PullRequestVersionInput) -> PullRequestVersionRecord: ...
    def mark_reports_stale(self, pull_request_id: UUID, reason: str, at: datetime) -> int: ...
    def list_for_repository(self, repository_id: UUID, state: str,
                            page: int, limit: int) -> Page[PullRequestView]: ...

class ReportStore(Protocol):
    def get_binding(self, actor_id: UUID, key: UUID) -> AnalysisRequest | None: ...
    def bind_request(self, actor_id: UUID, key: UUID, fingerprint: str, job_id: UUID) -> None: ...
    def find_non_aborted_job(self, pr_version_id: UUID, snapshot_id: UUID,
                                rule_version_id: UUID) -> RiskAnalysisJobRecord | None: ...
    def save_success(self, job: RiskAnalysisJobRecord, factors: Sequence[ScoreFactor],
                     status: str, stale_reason: str | None) -> RiskAssessmentRecord: ...
```

- `RuleVersionQueryPort.list_active(project_id)` 返回项目下所有 `ACTIVE` 规则版本；只有恰好一个时才能省略 `rule_version_id`，否则要求显式指定，避免“项目默认规则集”在多个规则集之间产生歧义。
- `RepositoryAccessPort` 由 `history` 提供；报告读取和发起分析前先用它确认仓库仍为 `ACTIVE`，撤权后立即拒绝，不依赖报告状态是否已被后台改成 `INVALID`。
- `GitHubRefPort.current_pr_refs` 在 M2 的 worker 尾部调用，用来判断分析期间 head/base 是否变化；失败时任务失败，不保存本次报告。`GitHubPullRequestSourcePort` 用于 PR 列表刷新和变更文件读取，与历史适配器分开，不把 PR 元数据混入历史快照。
- `PullRequestStore.observe_version` 在同一事务中保存 PR 版本、取消旧版本的 `is_current`，并对绑定旧版本的 `CURRENT` 报告标记 `STALE` 及原因；旧报告行不删除、不改写固定输入。
- `ReportStore` 不提供覆盖报告分数的接口；报告只能新增、改变状态或失效。
- 对外部仓库的授权状态检查由接口层/应用服务完成；仓库撤权后不返回数据，不把 INVALID 报告当作当前结果展示。

**PR 同步触发与字段映射：**

- **触发：** worker 的 `PullRequestRefreshRunner` 周期刷新已授权仓库的 PR 列表（授权成功后立即触发一次），不在 `GET /pull-requests` 请求线程中同步调用 GitHub；`GET` 只读最近一次成功刷新的缓存。刷新失败保留上次成功列表并记录错误/重试，下一次周期继续。
- **写入：** 按 `(repository_id, number)` upsert `pull_request` 的稳定字段（title、state、author、created_at、updated_at）；读取 `head.sha/base.sha/additions/deletions/changed_file_count` 和改变文件列表后，按版本唯一约束写入 `pull_request_version` 与 `pull_request_version_file`。旧版本保留，新的当前版本触发旧报告 `STALE`。
- **分析前：** `start` 使用当前缓存版本作为固定输入；如果不存在当前版本，返回 409。worker 在计算结束时再通过 `GitHubRefPort` 核对当前 head/base，防止使用已变化的缓存版本；M2 不要求分析请求线程等待 GitHub 同步。
- **新鲜度：** 列表视图带版本时间（`observed_at`/`updated_at`）；后台刷新失败不静默把旧数据当新数据，缓存保留且可在日志/运维指标中追踪。

### 4.4 内部构件

| 内部构件 | 类型 | 职责 | 关键方法 |
| --- | --- | --- | --- |
| `AnalysisApplicationService` | 应用服务 | 固定输入、幂等创建/复用任务、重试/放弃、权限上下文 | `start`、`get_job`、`retry`、`abort` |
| `PullRequestSyncService` | 应用服务（M2） | 刷新/读取 PR 列表，冻结当前版本并维护版本唯一性 | `refresh_repository`、`list`、`freeze_current_version` |
| `PullRequestRefreshRunner` | Worker 调度（M2） | 周期触发已授权仓库的 PR 刷新；失败保留缓存并重试 | `tick()` |
| `RiskJobRunner` | Worker 用例 | 领取任务、调用 history/rules 端口、计算、核对版本、保存报告 | `run(job_id)` |
| `ScoringPolicy` | 领域服务 | 用 PR 版本、文件度量、评分候选和规则版本计算 `S/H/C` 原始/归一化值与贡献 | `evaluate(pr_version, file_metrics, candidates, rule_version)` |
| `StalenessChecker` | 领域服务 | 对比固定 head/base 与 GitHub 当前值，决定报告状态 | `check(fixed, current) -> StaleResult` |
| `ReportQueryService` | 查询服务 | 报告、因素、关联文件和证据的只读组合 | `get_report`、`list_factors`、`list_related_files`、`get_evidence` |

`RiskJobRunner` 只编排，不内嵌共变更算法或权重校验；共变更来自 `history` 的只读端口，规则校验来自 `rules`，分数计算由 `ScoringPolicy` 完成。

### 4.5 数据所有权与不变量

- `pull_request` 只保存稳定/可刷新元数据，易变 head/base 只保存在 `pull_request_version`；同一 `(repository_id, number)` 唯一，同一 PR 只能有一条 `is_current=true` 的版本；旧版本保留，新版本不改写旧报告。
- 同一 `(pr_version_id, snapshot_id, rule_version_id)` 至多有一个非 `ABORTED` 任务。`analysis_request` 按 `(actor_id, idempotency_key)` 唯一绑定任务，多名开发人员可以分别绑定同一任务。
- `risk_assessment` 对 `job_id` 唯一；任务成功时最多生成一份报告；失败和放弃不生成报告。
- 已生成报告的固定输入、因素值和任务绑定关系不可修改；只允许状态转为 `STALE` / `INVALID` 并保存原因。
- 报告的状态（`CURRENT/STALE/INVALID`）与任务状态（`PENDING/RUNNING/SUCCEEDED/FAILED/ABORTED`）是两套状态机，不得互相替代。
- 规则权重只从固定 `rule_version` 读取；不得从“当前最新规则”回填旧报告。项目内默认选择仅在恰好一个 `ACTIVE` 版本时成立，多个活动版本必须显式指定 `rule_version_id`。
- PR 作者、仓库所属项目和成员角色不作为报告输入字段重复存储；权限在接口层和应用服务按 `project_membership` 判定；单 PR 读取仅限开发人员/审查员，质量管理员不得读取。
- 仓库 `authorization_status` 为撤销时，PR/报告/证据读取在服务层立即拒绝；`INVALID` 仅作为审计状态保留，不作为可读取授权。

### 4.6 发起分析流程与幂等规则

`startPrAnalysis` 分开处理请求重放和任务复用。请求键只对当前用户有效，任务由固定输入决定。所有成功响应均为 202，只有创建任务的那次请求返回 `replayed=false`。

1. 先校验会话、项目开发人员角色、仓库 `ACTIVE` 和请求对象归属，再校验 UUID 请求键及请求体。跨项目或撤权返回 403，格式错误返回 422。
2. 将路径中的 PR ID、请求中显式提供的快照 ID 和规则版本 ID 按固定字段顺序编码为 `request_fingerprint`。UUID 使用规范形式，缺省字段用独立标记，拒绝显式 null。先按用户与键查 `analysis_request`。命中且指纹相同则直接返回绑定任务当前状态及可用的报告 ID，即使任务已放弃或默认版本已变化也不重选输入。指纹不同返回 409 `IDEMPOTENCY_KEY_REUSED`，不返回旧任务内容。
3. 新键才解析当前缓存的 PR 版本及指定或最新兼容快照（`created_at` 降序，`snapshot_id` 升序）。显式指定的规则必须属于本项目且可用。省略时仅选择唯一活动版本，多个返回 409 `RULE_VERSION_REQUIRED`。无当前版本、无可用快照或规则返回 409 `ANALYSIS_INPUT_UNAVAILABLE`。
4. 在同一事务内锁定并复用三元组下的非 `ABORTED` 任务，或插入 `PENDING` 任务。复用时同样写入调用者的请求绑定。成功提交后才返回任务，成功报告存在时同时返回 `report_id`。worker 只领取已提交的待执行行。
5. 两个事务竞争同一键或同一三元组时，由[数据库唯一约束](database-design.md)裁决。败者回滚整个事务（包括新任务），重新鉴权并从第 2 步回读。如此同键改参不会留下孤立任务，不同用户也不会覆盖彼此的键。

> PR 的当前 head/base 由 `PullRequestSyncService` 的后台刷新维护；worker 在计算结束后再次用 `GitHubRefPort` 核对，若期间发生变化则把本次报告保存为 `STALE`。这样分析请求不依赖 GitHub 实时可用，也不会把“过期缓存”静默当成当前结果。

**失败、放弃与重新发起**

- `FAILED` 仍占用三元组。再次 `start` 只返回该任务，显式 `/retry` 才让原任务回到 `PENDING`。`/abort` 仅接受 `FAILED`，以条件更新与重试互斥，竞争失败者返回 409 `INVALID_JOB_STATE`。
- `ABORTED` 为终态，保留原任务、失败原因与全部请求绑定，不生成报告。使用旧键重放仍返回该终态。对它执行 `/retry` 或再次 `/abort` 均返回 409 `INVALID_JOB_STATE`。
- 客户端自动重发必须沿用原键。用户选择“重新分析”时才生成新键并再次调用 `start`。若固定输入未变且没有非放弃任务，创建新 ID，旧行不动。若已有非放弃任务，复用该任务。多个新键并发也只产生一个新任务。

### 4.7 任务执行、评分与报告保存

```text
RiskJobRunner.run(job_id)
  ├─ 原子领取：PENDING → RUNNING，attempt_count + 1，写 started_at
  ├─ 读取固定 PR 版本、快照、规则版本
  ├─ 通过 CoChangeQueryPort.query(top=None, min_strength=0.0)
  │   取得评分候选和全部 PR 修改文件的 change_count（changed_file_metrics）
  ├─ ScoringPolicy.evaluate(pr_version, file_metrics, candidates, rule_version)
  │   得到 S/H/C 的 raw/normalized 与贡献
  ├─ 读取 GitHub 当前 PR head/base 并比较固定输入
  │    ├─ 无法核对/超时：任务 FAILED，不保存报告
  │    ├─ 任一变化：报告 status=STALE，记录 stale_reason，任务 SUCCEEDED
  │    └─ 均未变：报告 status=CURRENT，任务 SUCCEEDED
  └─ 单事务保存 risk_assessment + risk_factor + job 状态
```

**评分口径（基线策略，非效果结论）：**

| 因素 | 原始值 `raw_value` | 归一化 `normalized_value` | 权重来源 |
| --- | --- | --- | --- |
| `SCALE` | PR 版本 `additions + deletions` | `min(1, raw / 500)` | 固定 `rule_version.weight_scale` |
| `HISTORY` | PR 修改文件在固定快照中的最大 `change_count`（无记录为 0，取自 `changed_file_metrics`） | `min(1, raw / 30)` | `weight_history` |
| `COCHANGE` | 固定快照中评分候选的最大 `strength`（无候选为 0；不受页面 `min_strength/top` 影响） | `raw`（已在 `[0,1]`） | `weight_cochange` |

- 演示策略 `cs-score-v1` 将上表公式、500/30 两个常数、40/70 两个分界及精度规则绑定到不可变的 `scoring_policy`。`rule_version.policy_id` 在创建时固定，`rules` 按 ID 读取对应定义。变更常数、公式、分界或舍入算法须发布新策略和新规则版本。禁止复用旧 ID 修改实现。旧报告和旧任务始终按原版本解释，未知策略或缺失实现返回 `SCORING_CONFIG_INVALID`，不得回退到当前默认值。
- 三项权重从十进制文本解析，分别在 [0,1] 内且为 0.000001 的整数倍。按百万分之一转成整数，和必须恰为 1000000（容差 0）。禁止先舍入再校验。创建规则不合法返回 422，执行时发现无效配置则任务失败。演示权重为 0.40、0.25、0.35。
- 强度、归一化值和贡献由整数分子与正分母精确表示。`contribution = weight × normalized_value`，`score = 100 × Σ contribution`。用交叉相乘比较比值、筛选候选和判断等级，避免二进制浮点及逐项舍入。无共变更候选时 C 取 0。三项因素不齐时禁止发布成功报告。
- 按未舍入总分判断，低于 40 为 `LOW`，从 40 到不足 70 为 `MEDIUM`，达到 70 为 `HIGH`。仅 API 序列化时用十进制 `ROUND_HALF_UP`，总分保留两位小数，比例、归一化值及贡献保留六位。网页使用返回的等级，禁止从显示分数反推。例如 39.99996 显示 40.00，等级仍为 `LOW`。这些参数仅供演示，效果仍待验证。
- 报告只能由 `ReportStore.save_success` 在同一事务中写入 `risk_assessment`、三行 `risk_factor` 和任务成功状态；任务失败/放弃时没有报告行。
- 报告 score/level 是否由数据库视图还是查询服务计算：以 [数据库设计](database-design.md) 的 `v_risk_assessment_result` 为基线，不把分数或等级重新保存为可覆盖字段。

### 4.8 版本过期与报告读取

- 后台同步/刷新 PR 时，一旦观察到的 `(head_sha, base_sha)` 与旧版本不同，就插入新的 `pull_request_version`，取消旧版本 `is_current`，并将绑定旧版本的 `CURRENT` 报告标为 `STALE` 并记录 `head_sha` / `base_sha` 原因；旧报告及其固定输入保留。
- 对已有成功报告发起新计算时必须使用新的 PR 版本（或新的规则/快照）并产生新报告，不覆盖旧报告。`STALE` 报告仍可被有权限的**开发人员或审查员**读取，页面显示原因和“重新分析”入口；它不能作为当前结果无提示展示。
- 仓库撤权或规则版本禁用时，报告可按领域规则转为 `INVALID`；仓库撤权后在线读取被权限层立即拒绝，不以 `INVALID` 为理由继续提供数据。规则版本禁用产生的 `INVALID` 报告是否可读由项目权限与审计政策决定，但不得作为当前结果展示。
- `GET` 报告和关联文件只读数据库中的固定输入与快照，不依赖 GitHub 实时可用；worker 的版本核对失败只影响新任务，不破坏已保存报告的可读性（NFR-03）。

### 4.9 报告、关联文件和证据的查询规则

**统一权限前置（每个查询都执行）：**

1. 无会话或会话失效返回 401 `AUTH_REQUIRED`。报告及关联证据只允许项目开发人员或审查员读取。
2. 非成员、角色不符、跨项目、对象归属不一致均返回 403 `FORBIDDEN`。仓库 `REVOKED` 返回 403 `REPOSITORY_REVOKED`，优先于任务重放、缓存命中和报告状态检查。错误体不携带受保护的对象内容。
3. 仅在授权范围内资源确实不存在时返回 404 `NOT_FOUND`。无权请求不得借 404 代替 403。

**查询规则：**

1. **报告总览：** 读取报告、任务、固定 PR 版本、快照、规则版本和因素；返回 OpenAPI `RiskReport`。`STALE/INVALID` 的 status、stale_reason 和固定输入字段必须原样返回；`RiskReport` 的 `pr_version_id`、`head_sha`、`base_sha`、`snapshot_id`、`rule_version_id`、`policy_id`、`snapshot_created_at` 为必返字段。
2. **因素明细：** 读取同一报告的三类 `risk_factor`，关联固定规则版本返回 weight/contribution；不重新计算不同版本。
3. **关联文件：** 通过报告 → 任务 → 快照/PR 版本取得固定输入，调用 `CoChangeQueryPort.query`；`min_strength` 省略为 0.0、`top` 省略为 5，快照 `min_support` 作为下限。不访问 GitHub，不使用当前 PR 最新版本替换报告固定版本。
4. **证据：** 先确认 `path` 属于该报告关联结果的候选目标（否则 422），再返回该目标的所有来源、比例、支持次数及 `commit_shas` 对应的时间；时间来自固定快照内提交，不晚于快照。
5. **空状态：** `NO_CHANGES`、`INSUFFICIENT_HISTORY`、`NO_MATCH` 必须可区分；前端不得把空候选显示为“没有风险”。报告 `STALE` 时仍可查询关联文件，但页面显示过期提示。
6. **路径口径：** 首版关联文件来自固定快照的历史路径，不在读取时验证 PR head 文件树；详见 3.7 节说明。

### 4.10 任务状态机与并发控制

| 当前状态 | 事件 | 新状态 | 约束 |
| --- | --- | --- | --- |
| — | 新键且无可复用任务 | `PENDING` | 新 ID，保留历史放弃记录，不产生报告 |
| `PENDING` | worker 领取 | `RUNNING` | 行锁；记录 `started_at`、`attempt_count+1` |
| `RUNNING` | 计算与版本核对成功 | `SUCCEEDED` | 同事务写入 `risk_assessment` + `risk_factor` |
| `RUNNING` | 采集/计算/核对失败或超时 | `FAILED` | 写 `error_code/error_message`；不写报告 |
| `FAILED` | 显式重试 | `PENDING` | 保留原固定输入；重试次数累加 |
| `FAILED` | 显式放弃 | `ABORTED` | 终态；不写报告 |
| `SUCCEEDED` | 新版本观察 | 报告 `STALE` | 任务不改；旧报告可读 |

- **并发**　按第 4.6 节的部分唯一索引和请求绑定处理并发。重放不触发调度。worker 通过行锁领取任务，超时按 `started_at` 和阈值标记失败。提交结果须校验仍为本轮 `RUNNING` 且 `attempt_count` 匹配，迟到的结果不能覆盖重试或放弃状态。
- **报告唯一性：** `risk_assessment.job_id` 唯一保证一个成功任务最多一份报告；并发重复执行不会产生两份成功报告。
- **PR 版本唯一性：** `is_current` 部分唯一索引保证同一 PR 只有一个当前版本；版本观察与旧报告过期标记在同一事务中提交。
- **仓库/规则变化：** 撤权和禁用版本的状态变化由对应模块的公开事件/应用服务触发；`analysis` 不直接改 `repository`/`rule_version` 表。

### 4.11 错误码与 HTTP 映射

| 场景 | HTTP | `code` 示例 | 处理 |
| --- | --- | --- | --- |
| 未登录/会话失效 | 401 | `AUTH_REQUIRED` | 不进入业务服务 |
| 非项目成员/角色不足（含质量管理员读单 PR 报告） | 403 | `FORBIDDEN` | 不读写项目数据 |
| 仓库已撤销 | 403 | `REPOSITORY_REVOKED` | 立即拒绝，不读取历史内容 |
| 授权范围内报告或任务不存在 | 404 | `NOT_FOUND` | 仅在通过权限检查后返回 |
| 无当前 PR 版本、无可用快照/规则、任务状态不允许 | 409 | `ANALYSIS_INPUT_UNAVAILABLE` / `INVALID_JOB_STATE` | 不创建半成品报告 |
| 项目有多个活动规则版本且请求未指定 | 409 | `RULE_VERSION_REQUIRED` | 要求显式 `rule_version_id`，不猜默认版本 |
| 同一用户复用键但请求指纹不同 | 409 | `IDEMPOTENCY_KEY_REUSED` | 不写入，不返回旧任务 |
| 参数格式/阈值/权重不合法 | 422 | `VALIDATION_FAILED` | 不写数据库 |
| worker 外部依赖失败 | 任务内记录 | `GITHUB_UNAVAILABLE` / `HISTORY_UNAVAILABLE` / `TIMEOUT` | HTTP 任务仍是可查询的失败状态；不伪造报告 |
| 证据路径不属于候选 | 422 | `PATH_NOT_IN_REPORT` | 不返回其他文件证据 |
| GitHub 或数据库不可用 | 503/任务失败 | `SERVICE_UNAVAILABLE` | 允许重试；缓存报告仍可读 |

所有错误响应使用 OpenAPI 的 `Error { code, message, request_id, details? }`；日志带同一 `request_id`，不写 Token、源码正文或完整私有数据。

## 5. 前端切片与页面行为

### 5.1 页面和组件

首轮切片只做 **PR 审查页**（对应 `web/src/modules/review` 或同等目录）。完整页面组件如下；M1 强制交付 Header、Summary、RelatedFilesTable、EvidencePanel 和 ErrorState，`FactorList` 的完整明细留到后续迭代（M1 只显示报告摘要中的因素概要）：

| 组件 | 数据来源 | 交互 |
| --- | --- | --- |
| `PrReviewHeader` | `GET /risk-reports/{report_id}`（含 `snapshot_created_at` 与固定输入字段） | 展示 PR 号、固定 head/base、快照时间 `snapshot_created_at`、报告状态；过期/无效时显示提示与原因 |
| `ReportSummary` | 同一响应 | 显示分数、等级和因素摘要；未验证分数不代表缺陷概率 |
| `FactorList` | `GET /risk-reports/{report_id}/factors` 或报告响应 | 展示原始值、归一化值、权重和贡献 |
| `RelatedFilesTable` | `GET /risk-reports/{report_id}/related-files?top=5` | 按目标聚合来源；显示强度、支持次数、小样本标记；空状态区分 NO_CHANGES/INSUFFICIENT_HISTORY/NO_MATCH |
| `EvidencePanel` | `GET /risk-reports/{report_id}/evidence?path=...` | 展示来源文件、共修改次数、提交 SHA 与时间 |
| `ErrorState` | API 错误体 | 区分 401/403/404/422/503；不显示内部异常堆栈或 Token |

### 5.2 首轮切片的请求链

```text
GitHub OAuth 登录（既有 /auth/*） → 进入演示项目 → 打开固定报告
  → GET /risk-reports/{id}
  → GET /risk-reports/{id}/related-files?top=5
  → 点开候选：GET /risk-reports/{id}/evidence?path=<target>
```

M1 中 PR、快照、规则版本和报告由演示种子命令生成；页面和接口仍使用正式表、正式端口和固定输入，不使用前端假数据。M2 接入真实的仓库同步、PR 同步和 `POST /analyses`，页面无需改变数据来源。因素明细的 `FactorList` 组件和 `GET /risk-reports/{id}/factors` 的完整展示按迭代计划在 M3 补齐，不阻塞 US09 切片。

### 5.3 可访问性与状态要求

- 空状态必须具体说明“无本次变更 / 历史不足 / 无符合阈值关系”，不能使用“安全”或“无风险”字样。
- 报告状态为 `STALE` 或（对仍有权限者可见的）`INVALID` 时，分数和因素仍显示，但必须置于提示下方，不作为当前结论；仓库已撤销时页面显示无权限，不展示任何报告内容。
- 加载、重试、无权限和外部故障均有可见状态；不隐藏失败。
- 所有文本来自服务端/固定字典，不依赖只有颜色或图标传达状态。

## 6. 非功能设计与实现切分

### 6.1 非功能落实

| 需求 | 设计落点 | 验证入口 |
| --- | --- | --- |
| NFR-01 性能 | 同步/分析异步 worker；快照与索引复用；默认 Top-5；任务与查询索引；只读查询不触发 GitHub | [测试计划](test-plan.md) 性能组 PT-NFR01-* |
| NFR-02 安全 | 会话 Cookie 由 `iam` 处理；后端逐接口 RBAC；Token 加密，不进入日志/响应；证据接口校验候选路径 | ST-NFR02-*、IT-AUTH-01 |
| NFR-03 可用性 | 报告只读库内固定输入与快照；外部失败不破坏旧报告；任务可重试/放弃并保留原因 | AT-NFR03-*、IT-FAIL-01 |
| 可测试性 | 领域算法纯函数化；GitHub/Git、时钟、仓储通过端口注入；固定输入可构造测试样本 | UT-*、IT-* |
| 可演进性 | 模块公开端口与数据所有权；API/worker 复用应用服务；Alembic 迁移 | 架构检查、迁移测试 |

### 6.2 建议代码边界

```text
backend/app/modules/history/
  api/            仓库授权/撤销/列表、同步、任务、快照 HTTP 路由
  application/    HistoryApplicationService、HistoryJobRunner
  domain/         SnapshotBuilder、CoChangeIndexer、CoChangeQueryService
  infrastructure/ GitHistoryAdapter、GitHubRepositoryAccessAdapter、仓储、任务领取
backend/app/modules/analysis/
  api/            PR 列表、分析任务、报告/关联文件/证据路由
  application/    AnalysisApplicationService、PullRequestSyncService、PullRequestRefreshRunner、RiskJobRunner、ReportQueryService
  domain/         ScoringPolicy、StalenessChecker、状态机
  infrastructure/ PR/报告仓储、GitHubRefAdapter、GitHubPullRequestSourceAdapter
web/src/modules/review/   报告页、因素、关联文件、证据
```

- 领域层不得导入 FastAPI、SQLAlchemy、GitHub SDK 或浏览器相关代码。
- 跨模块只导入公开的 `application` 端口或 `domain` 类型；禁止 importing 其他模块的 `infrastructure`。
- OpenAPI 生成/校验在 CI 中执行；不手写重复的 DTO 约定。

### 6.3 实现切分

| 能力 | M1（审查切片） | M2（真实接入与可信报告） |
| --- | --- | --- |
| GitHub OAuth 登录与会话 | 使用既有认证契约打通登录 | 保持；补撤权/错误场景 |
| 仓库授权、历史同步 | 演示种子命令用本地 Git 适配器生成固定快照 | 质量管理员真实授权、全量/增量同步、重试 |
| PR 版本 | 种子命令写入演示 PR/版本 | 从 GitHub 同步 PR 与版本；观察新版本 |
| 分析任务与 worker | 种子命令以同一领域服务生成固定报告；不暴露创建接口 | `POST /analyses`、worker 执行、幂等、失败重试/放弃 |
| 报告与关联查询 | `GET report`（含 OpenAPI 定义的因素数据）、`GET related-files`、`GET evidence`；M1 页面展示报告摘要与关联文件 | 保持并补全权限与过期场景；因素数据契约可用，US08 完整明细页面留到 M3 |
| 版本过期 | 报告固定输入展示；不做版本推进 | head/base 变化标 `STALE`，旧报告保留，重新分析生成新报告 |
| 推荐/反馈/规则/导出 | 不做 | 不做，留到 M3/stretch |

> 切分是范围控制，不是把种子数据当最终能力。M1 只验证一条真实 UI→API→PostgreSQL→查询链路的可运行性；M2 完成后，M1 的固定报告路径应由真实分析流程替代或并存，种子命令仅用于演示/测试。

### 6.4 M1 种子命令契约

M1 的演示数据不是手写页面数据，也不是直接向数据库插入报告 JSON。约定根目录的可复跑种子命令（实现时在 README 固化入口名，建议形如 `python -m app.seed_demo`）：

- **固定标识：** 使用固定命名空间 UUIDv5 从 `changescope:demo:project`、`changescope:demo:repository`、`changescope:demo:pr:1`、`changescope:demo:snapshot`、`changescope:demo:rule-version`、`changescope:demo:report`、`changescope:demo:history-sync-job`、`changescope:demo:risk-analysis-job` 等键派生稳定 ID；第二次执行输出同一组 ID。
- **真实服务：** 通过 `SnapshotBuilder`/`CoChangeIndexer`/`CoChangeQueryService` 从本地 Git 夹具生成快照，通过 `ScoringPolicy` 和 `ReportStore` 生成固定报告与三行因素；不允许用静态 JSON 冒充报告。
- **任务行：** 先创建/复用固定 ID 的 `history_sync_job`（成功后 `snapshot_id` 指向演示快照，`history_snapshot.source_job_id` 指向它），再创建/复用固定 ID 的 `risk_analysis_job`（固定三元组、状态 `SUCCEEDED`），最后让 `risk_assessment.job_id` 指向该分析任务；重跑复用这两个任务行，不新增任务/报告行。
- **幂等：** 以自然键/唯一约束 upsert 项目、演示成员、仓库、PR 版本、规则版本、两个任务行；如果固定三元组已有报告，直接复用而不新建。重复执行不增加快照/任务/报告行，不覆盖旧的固定输入。
- **规则版本：** 为演示项目只创建一个规则集和一个 `ACTIVE` 版本（策略 `cs-score-v1`，演示权重 0.40/0.25/0.35），使省略 `rule_version_id` 有唯一选择；不预置多个活动版本。
- **输出与失败：** 成功时向 stdout 输出 JSON：`project_id`、`pull_request_id`、`snapshot_id`、`rule_version_id`、`report_id`、`history_sync_job_id`、`risk_analysis_job_id`；任一步失败返回非零并保留诊断，不做破坏性清库。清库由测试/本地迁移负责，默认不重置现有数据。
- **边界：** 不生成 GitHub Token，不创建真实 GitHub 授权；演示成员由固定 GitHub 登录名映射到 `app_user`/`project_membership`，供 OAuth 演示登录匹配。

测试 `IT-SEED-01` 断言第二次执行 ID 相同、快照/任务/报告/因素行数不增加、固定报告的输入与关联查询结果一致；种子命令不能作为 M1 的替代测试。

### 6.5 迁移与原型复用

- 原型 `prototype/` 的 `cochange.py`、`recommend.py`、`review_store.py` 只作为算法和回归样本参考；正式数据库不得照搬 SQLite 的 JSON payload 表。
- 正式迁移使用 Alembic，在空 PostgreSQL 上创建 [数据库设计](database-design.md) 的表和索引；不把 M1 种子数据当作迁移数据。
- 对测试固定样例 `N(A)=25, N(A,B)=18 → 0.72` 与 `example` 仓库，保持领域测试可从原始提交事实重建。

## 7. 需求追溯

| 需求 | 设计落点 | 计划测试 |
| --- | --- | --- |
| FR-01 GitHub 登录 | 第 2 章运行边界；既有 `iam` 认证接口 | TC-UC01-01、E2E-M1-01 |
| FR-02 仓库授权与撤销 | 3.2.1 仓库接口、3.2.2 `RepositoryAccessPort`、3.5 不变量 | TC-UC02-01、IT-REPO-01 |
| FR-03/04 历史初始化/更新 | 3.2—3.6 同步任务与快照 | TC-UC03-01、TC-UC04-01、IT-HIST-* |
| FR-05 PR 列表与版本 | 4.2—4.5 PR 列表/刷新触发、4.8 版本过期 | TC-UC05-01、IT-PR-01 |
| FR-06 发起分析 | 4.2、4.6、4.7、4.10 | TC-UC06-01—04、IT-ANALYSIS-* |
| FR-07/08 报告与因素解释 | 4.7、4.9、5.1 | TC-UC07-01、TC-UC08-01、UT-SCORE-01/02、IT-POLICY-01 |
| FR-09/10 关联文件与证据 | 3.7、4.9、5.1 | TC-UC09-01—04、TC-UC10-01、UT-REL-* |
| FR-11 版本比较/过期 | 4.8、4.10；版本比较接口映射 | TC-UC11-01、IT-STALE-01 |
| NFR-01/02/03 | 6.1 与各失败路径 | PT-NFR01-*、ST-NFR02-*、AT-NFR03-* |

完整计划测试编号和现有原型执行证据见 [需求追溯矩阵 v1](../requirements/requirements-traceability.md)；本稿新增的设计验证编号见 [测试计划](test-plan.md)。

## 8. 开放问题与评审重点

| 编号 | 状态 | 问题 / 风险 | 建议处理 | 责任角色 |
| --- | --- | --- | --- | --- |
| OPEN-DD-01 | 待确认 | 500/30 归一化常数、40/70 等级分界和演示权重是基线假设，未验证效果 | 在迭代实验中记录参数、样本与结果，不在文档中宣称有效性；评审确认演示口径 | B / D |
| OPEN-DD-02 | 已决定（首版） | 读取候选时不核对 PR head 文件树，历史路径可能已被删除或改名 | 首版保持快照历史路径并在 UI 明示；后续如需核对，新增不可变候选表并走变更流程 | B / A |
| OPEN-DD-03 | 待复核 | 放弃为终态，旧键保留绑定，新键可创建新任务 | 核对部分唯一索引和 IT-ANALYSIS-05 | A / B |
| OPEN-DD-04 | 待复核 | 规则版本固定不可变策略 ID | 核对历史重算及 IT-POLICY-01 | B / D |
| OPEN-DD-05 | 已补候选（待评审） | 部署图（服务器/客户端/网络拓扑）已补入概要设计第 6 节和 `models/deployment/deployment-diagram.mmd` | 随概要设计一起评审；生产级部署步骤、回滚和监控说明仍待补 | D |
| OPEN-DD-06 | 已核验 | 2026-12-25 已核对 [M1](https://github.com/weisi9188-dot/Software_Engineering_Project/milestone/1) 和 [M2](https://github.com/weisi9188-dot/Software_Engineering_Project/milestone/2) 共 9 条 Issue 关联 | 创建与关联完成，排期仍待团队和教师确认 | A |
| OPEN-DD-07 | 待评审 | 本轮为可实施性补充了 `history_sync_job` 的窗口参数/`snapshot_id` 字段，并把 `RiskReport` 的固定输入与 `snapshot_created_at` 设为必返、`min_strength` 设为默认 0 | 与数据库/OpenAPI 候选变更一起评审；确认前不把字段当作已生效基线；同步种子与测试 | A / B |
| OPEN-DD-08 | 待实现选择 | 仓库撤权后受影响报告 `INVALID` 的后台标记触发方式（应用事件或定时对账）未定；读路径已强制即时拒绝 | 实现时选择可测试机制，并保证撤销后不因后台状态未更新而泄露数据 | B / D |

## 9. 评审检查与签字

### 9.1 文档自检（待人工复核）

- [x] 明确两个核心构件 `history`、`analysis` 的职责、公开接口、依赖端口和数据所有权。
- [x] 固定输入、幂等、快照不可变、报告不覆盖和过期状态与概要设计/数据库设计一致。
- [x] 关联文件、证据、空状态和 PR 版本过期的路径与 OpenAPI 契约对齐。
- [x] 无新增 REST 路径。新增请求绑定和评分策略两张表，调整固定输入唯一索引并同步契约，待评审确认。
- [x] 明确 M1 固定报告种子与 M2 真实分析创建的边界，不把原型当正式系统；种子命令有幂等和固定 ID 约定。
- [x] 列出参数与路径口径的开放问题，未把未验证阈值写成效果结论。
- [x] 本稿由 AI 辅助起草。人工意见见第 9.2 节，最终结论待复核。

### 9.2 评审与签字

| 评审人 / 角色 | 意见与修改要求 | 个人意见或最终结论 | 日期 |
| --- | --- | --- | --- |
| 组内设计评审人 1 · 签字：余浩然（`weisi9188-dot`） | 认可 history 与 analysis 的边界。请统一仓库授权字段和错误码，明确多用户复用任务时的幂等键处理，拆分新分析和重放测试。详见[第七课评审记录](review-record-07.md)第 4.1 节。 | 修改后复核 | 2026-12-25 |
| 组内设计评审人 B（王耀增 / `wyz-water`） | 总体同意 `history`/`analysis` 边界、固定输入口径及 M1/M2 切分。请补充数值精度与舍入规则，冻结评分策略的语义版本，并在 M2 相关编码前确定 `ABORTED` 后再次分析的规则；详见[书面评审意见](review-record-07.md#42-b王耀增书面评审意见) | 修改后通过 | 2026-12-25 |
| 教师评审 | 待课堂/Issue 真实评审 | 待填写 | 待填写 |

签字不代替实际评审记录；评审意见和修改复核见 [第7课评审记录](review-record-07.md)。
