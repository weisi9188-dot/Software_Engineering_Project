# ChangeScope 数据库设计（概要设计评审候选）

> **关联：** [概要设计规约](overview-design.md) · [ADR-002 PostgreSQL](../adr/ADR-002-postgresql.md)
>
> **边界：** 正式系统以 PostgreSQL 关系模型为准。`prototype/` 的 SQLite 仅验证本地算法，其四张实验表不等于本设计。所有时间字段为带时区 UTC；主键除明确说明外使用 UUID；枚举用 `CHECK` 或数据库枚举约束。

## 1. 设计原则

1. **一个事实只存一处：** PR 的 head/base 存在版本表，规则权重只存在不可变规则版本表，凭据单独加密存储；派生比例、贡献和总分不重复保存为可变业务字段。
2. **固定输入可审计：** 分析任务只引用不可变的 PR 版本、历史快照和规则版本；旧报告与核查追加保存，不覆盖历史。
3. **模块拥有数据：** 每张表只允许所属模块写入，其他模块通过公开查询端口读取。
4. **约束下沉：** 能用外键、唯一约束、检查约束保证的完整性，不只依赖前端或 AI 约定；跨表条件（如候选审查员不能是 PR 作者）由领域服务和事务测试保证。
5. **派生缓存可重建：** `snapshot_file_metric` 与 `cochange_relation` 是可从提交事实重算的不可变快照索引；报告统计正文用 JSONB 保存不可变导出结果，不用于跨实体关系。

## 2. 核心 ER 图

```mermaid
erDiagram
    APP_USER ||--o| GITHUB_CREDENTIAL : "拥有加密凭证"
    APP_USER ||--o{ GITHUB_CREDENTIAL_SCOPE : "获得授权范围"
    APP_USER ||--o{ USER_SESSION : "登录会话"
    APP_USER ||--o{ PROJECT : "创建"
    PROJECT ||--o{ PROJECT_MEMBERSHIP : "授权成员"
    APP_USER ||--o{ PROJECT_MEMBERSHIP : "持有角色"
    PROJECT ||--o{ REPOSITORY : "包含"
    REPOSITORY ||--o{ HISTORY_SYNC_JOB : "同步任务"
    HISTORY_SYNC_JOB ||--o| HISTORY_SNAPSHOT : "成功生成"
    HISTORY_SNAPSHOT ||--o{ HISTORY_SYNC_JOB : "成功任务指向"
    REPOSITORY ||--o{ HISTORY_SNAPSHOT : "拥有快照"
    REPOSITORY ||--o{ COMMIT_RECORD : "包含提交"
    COMMIT_RECORD ||--o{ COMMIT_FILE_CHANGE : "修改文件"
    HISTORY_SNAPSHOT ||--o{ SNAPSHOT_COMMIT : "选择提交窗口"
    COMMIT_RECORD ||--o{ SNAPSHOT_COMMIT : "被纳入"
    HISTORY_SNAPSHOT ||--o{ SNAPSHOT_FILE_METRIC : "统计文件"
    SNAPSHOT_FILE_METRIC ||--o{ COCHANGE_RELATION : "作为来源"
    SNAPSHOT_FILE_METRIC ||--o{ COCHANGE_RELATION : "作为目标"
    PROJECT ||--o{ RISK_RULE_SET : "拥有规则集"
    RISK_RULE_SET ||--o{ RULE_VERSION : "生成版本"
    SCORING_POLICY ||--o{ RULE_VERSION : "固定计算规则"
    REPOSITORY ||--o{ PULL_REQUEST : "托管"
    PULL_REQUEST ||--o{ PULL_REQUEST_VERSION : "观察版本"
    PULL_REQUEST_VERSION ||--o{ PULL_REQUEST_VERSION_FILE : "修改文件"
    PULL_REQUEST_VERSION ||--o{ RISK_ANALYSIS_JOB : "固定输入"
    HISTORY_SNAPSHOT ||--o{ RISK_ANALYSIS_JOB : "固定快照"
    RULE_VERSION ||--o{ RISK_ANALYSIS_JOB : "固定规则"
    APP_USER ||--o{ ANALYSIS_REQUEST : "发起"
    RISK_ANALYSIS_JOB ||--o{ ANALYSIS_REQUEST : "绑定"
    RISK_ANALYSIS_JOB ||--o| RISK_ASSESSMENT : "成功产出"
    RISK_ASSESSMENT ||--|{ RISK_FACTOR : "包含因素"
    RISK_ASSESSMENT ||--o{ REVIEWER_RECOMMENDATION : "给出推荐"
    APP_USER ||--o{ REVIEWER_RECOMMENDATION : "候选人"
    RISK_ASSESSMENT ||--o{ RISK_FEEDBACK : "接收反馈"
    APP_USER ||--o{ RISK_FEEDBACK : "填写"
    RISK_ASSESSMENT ||--o{ FILE_CHECK : "被逐文件核查"
    APP_USER ||--o{ FILE_CHECK : "登记"
    PROJECT ||--o{ REVIEWER_PROFILE : "维护档案"
    APP_USER ||--o{ REVIEWER_PROFILE : "对应档案"
    REVIEWER_PROFILE ||--o{ REVIEWER_FILE_EXPERIENCE : "包含文件经验"
    PROJECT ||--o{ EVALUATION_REPORT : "生成报告"
    APP_USER ||--o{ EVALUATION_REPORT : "导出/生成"
    RULE_VERSION |o--o{ EVALUATION_REPORT : "可选规则范围"
```

> 完整字段以下表字典为准。`GITHUB_CREDENTIAL_SCOPE` 按“用户 + scope”一行保存，避免在单列存逗号数组；`EVALUATION_REPORT.rule_version_id` 可空，趋势跨多个版本时不强行归到单一版本。

## 3. 表字典与约束

### 3.1 身份、项目与权限（`iam`）

| 表 | 关键字段 | 键、约束与说明 |
| --- | --- | --- |
| `app_user` | `user_id`、`github_user_id`、`github_login`、`display_name`、`created_at` | `user_id` PK；`github_user_id` 与 `github_login` 唯一；只存最小身份资料，不存邮箱正文 |
| `github_credential` | `user_id`、`access_token_ciphertext`、`key_version`、`updated_at` | `user_id` PK/FK 用户（1:1）；保存 AES-GCM 密文，禁止进入日志与 API DTO |
| `github_credential_scope` | `user_id`、`scope` | 复合 PK/FK；取值为最小授权 scope，撤销时随凭证清理 |
| `user_session` | `session_hash`、`user_id`、`expires_at`、`revoked_at` | `session_hash` PK；仅存随机 ID 哈希；到期/撤销后失效 |
| `project` | `project_id`、`name`、`description`、`created_by`、`created_at` | `project_id` PK；`UNIQUE(created_by, name)`；创建者 FK 用户 |
| `project_membership` | `project_id`、`user_id`、`role`、`status`、`joined_at`、`revoked_at` | PK(`project_id,user_id,role`)；`role ∈ {developer,reviewer,quality_admin}`；同一用户可在同项目兼任多角色，撤销保留审计行 |

### 3.2 仓库、提交与历史索引（`history`）

| 表 | 关键字段 | 键、约束与说明 |
| --- | --- | --- |
| `repository` | `repository_id`、`project_id`、`github_repo_id`、`full_name`、`default_branch`、`authorization_status`、`added_by`、`last_synced_at`、`revoked_at` | `repository_id` PK；`UNIQUE(project_id, github_repo_id)`；`github_repo_id` 为正整数，名称和默认分支取自 GitHub。`authorization_status` 仅取 `ACTIVE`（`revoked_at` 为空）或 `REVOKED`（时间非空），不物理删除历史报告 |
| `history_sync_job` | `job_id`、`repository_id`、`requested_by`、`idempotency_key`、`mode`、`target_ref`、`resolved_base_sha`、`window_limit`、`max_files_per_commit`、`min_support`、`snapshot_id`、`status`、`attempt_count`、`new_commit_count`、`error_code`、`error_message`、`created_at`、`started_at`、`finished_at` | `job_id` PK；`UNIQUE(repository_id,idempotency_key)`（空值除外）；`mode ∈ {full,incremental}`；`status ∈ {PENDING,RUNNING,SUCCEEDED,FAILED,ABORTED}`；窗口参数为正且范围与 OpenAPI 一致（默认 300/30/2）；`snapshot_id` 可空 FK 指向 `history_snapshot`（成功任务的结果；复用已有快照时也写入）；计数非负；部分唯一索引限制每仓库同时只有一个活动任务；`history_snapshot.source_job_id` 仍标识首次生成该快照的任务 |
| `history_snapshot` | `snapshot_id`、`repository_id`、`source_job_id`、`base_sha`、`window_limit`、`max_files_per_commit`、`min_support`、`commit_count`、`file_count`、`created_at` | `snapshot_id` PK；`source_job_id` UNIQUE FK；`UNIQUE(repository_id,base_sha,window_limit,max_files_per_commit,min_support)`；创建后不可修改 |
| `commit_record` | `commit_id`、`repository_id`、`commit_sha`、`committed_at`、`author_github_login`、`is_merge`、`changed_file_count` | `commit_id` PK；`UNIQUE(repository_id,commit_sha)`；同一提交只保存一份事实记录 |
| `commit_file_change` | `commit_id`、`path`、`previous_path`、`change_type`、`additions`、`deletions` | PK(`commit_id,path`)；FK 提交级联；`change_type ∈ {ADDED,MODIFIED,DELETED,RENAMED}`；非负行数检查；`previous_path` 保存改名证据 |
| `snapshot_commit` | `snapshot_id`、`commit_id`、`position` | PK(`snapshot_id,commit_id`)；`UNIQUE(snapshot_id,position)`；表示固定窗口与顺序，不复制提交内容 |
| `snapshot_file_metric` | `snapshot_id`、`file_path`、`change_count`、`last_modified_at` | PK(`snapshot_id,file_path`)；`change_count > 0`；从快照提交聚合的不可变索引，可重建 |
| `cochange_relation` | `snapshot_id`、`source_path`、`target_path`、`co_change_count` | PK(`snapshot_id,source_path,target_path`)；两路径 FK 指向同快照文件度量；`source_path <> target_path`、`co_change_count > 0`；强度由 `co_change_count / source.change_count` 计算，不重复存储 |

**文件关联证据查询：** 在固定快照中，将 `snapshot_commit` 与 `commit_file_change` 按来源/目标路径求交，即得到共同修改的提交 SHA 与时间；无需再建重复证据表。

### 3.3 风险规则与不可变版本（`rules`）

| 表 | 关键字段 | 键、约束与说明 |
| --- | --- | --- |
| `risk_rule_set` | `rule_set_id`、`project_id`、`name`、`created_by`、`created_at` | `rule_set_id` PK；`UNIQUE(project_id,name)`；FK 项目与创建人；每个项目可维护独立规则集 |
| `scoring_policy` | `policy_id`、`formula_version`、`scale_cap`、`history_cap`、`medium_from`、`high_from`、`created_at` | `policy_id` 文本 PK。上限为正整数，`0 < medium_from < high_from ≤ 100`。只允许插入，禁止修改、删除或复用 ID。公式版本对应固定的运算及舍入实现 |
| `rule_version` | `version_id`、`rule_set_id`、`version_no`、`policy_id`、`weight_scale`、`weight_history`、`weight_cochange`、`change_reason`、`status`、`created_by`、`idempotency_key`、`created_at`、`disabled_at`、`disabled_by` | `version_id` PK；`UNIQUE(rule_set_id,version_no)`、`UNIQUE(rule_set_id,idempotency_key)`（空值除外）；`policy_id` 非空 FK 指向 `scoring_policy`。三项权重以 `NUMERIC` 存储，CHECK 要求各值等于自身截断至六位小数的结果，分别 `BETWEEN 0 AND 1` 且和为 `1`；`status ∈ {ACTIVE,INACTIVE,DISABLED}`；部分唯一索引保证每个规则集最多一个 `ACTIVE`；版本内容不可更新，仅允许状态迁移并保留操作者/时间 |

### 3.4 PR、风险分析任务与报告（`analysis`）

| 表 | 关键字段 | 键、约束与说明 |
| --- | --- | --- |
| `pull_request` | `pull_request_id`、`repository_id`、`number`、`author_github_id`、`author_login`、`title`、`state`、`created_at`、`updated_at` | `pull_request_id` PK；`UNIQUE(repository_id,number)`；`state ∈ {OPEN,CLOSED,MERGED}`；不在此重复存易变 head/base |
| `pull_request_version` | `version_id`、`pull_request_id`、`head_sha`、`base_sha`、`additions`、`deletions`、`changed_file_count`、`is_current`、`observed_at` | `version_id` PK；`UNIQUE(pull_request_id,head_sha,base_sha)`；部分唯一索引保证每个 PR 仅一条 `is_current=true`；旧版本保留用于对比 |
| `pull_request_version_file` | `version_id`、`path`、`previous_path`、`change_type`、`additions`、`deletions` | PK(`version_id,path`)；FK 版本；保存该固定 PR 版本的直接变更路径，不混用历史共变更候选 |
| `risk_analysis_job` | `job_id`、`pr_version_id`、`snapshot_id`、`rule_version_id`、`status`、`attempt_count`、`error_code`、`error_message`、`created_by`、`created_at`、`started_at`、`finished_at` | `job_id` PK。三元组各列和状态均非空，快照与 PR 属同一仓库。`status ∈ {PENDING,RUNNING,SUCCEEDED,FAILED,ABORTED}`。`created_by` 只记录首位发起人。部分唯一索引见下文 |
| `analysis_request` | `actor_id`、`idempotency_key`、`request_fingerprint`、`job_id`、`created_at` | PK(`actor_id,idempotency_key`)。外键分别指向 `app_user` 和 `risk_analysis_job`，所有字段非空。仅保存发起分析的请求，指纹记录规范化的 PR ID 和显式选择（含缺省标记）。绑定创建后不可改绑或随放弃删除 |
| `risk_assessment` | `report_id`、`job_id`、`status`、`stale_reason`、`invalidated_at`、`created_at` | `report_id` PK；`job_id` UNIQUE/FK（1:0..1）；`status ∈ {CURRENT,STALE,INVALID}`；总分和等级由视图计算，不重复存储 |
| `risk_factor` | `report_id`、`factor_type`、`raw_num`、`raw_den`、`normalized_num`、`normalized_den` | PK(`report_id,factor_type`)。因素为 SCALE、HISTORY、COCHANGE，各用整数分子和正分母保存原始值与归一化值，归一化分子在 0 到分母之间。整数分母取 1，比例无损保存。API 从两对值派生 `raw_value`、`normalized_value` |

**请求与任务的约束**

```sql
CREATE UNIQUE INDEX uq_analysis_non_aborted
    ON risk_analysis_job (pr_version_id, snapshot_id, rule_version_id)
    WHERE status <> 'ABORTED';
```

此索引替代原三列全表唯一约束。`FAILED` 仍占用该输入，仅显式重试原行。`ABORTED` 终态行及其旧键永久留在原任务上，新键可为同一输入建立新行。创建或复用任务与插入请求绑定在同一事务完成。键冲突时整体回滚再比较指纹，防止留下孤立任务。`history_sync_job` 的幂等范围不变。

**结果视图 `v_risk_assessment_result`**

按报告连接任务、三项因素、固定规则及其策略。首个策略 `cs-score-v1` 对应 `weighted-v1`，参数依次为 500、30、40、70。按[详细设计第 4.7 节](detailed-design.md)计算贡献和总分。用精确整数运算（PostgreSQL `NUMERIC` 整数值）通分，以未舍入分子和阈值乘分母的结果比较等级。视图暴露精确分子、分母和等级，API 才舍入展示。禁止按当前活动策略重算旧报告。

**迁移与验证**

先建策略和请求表，再增加外键、部分唯一索引，确认索引生效后移除旧的三元组全表唯一约束。若已有数据，只为可核实的旧版本绑定策略，按原输入核对因素分数，并从有证据的原始请求回填键及指纹。无法还原时暂停切换，不猜测缺省值。验证绑定、历史报告和外键后才移除任务上的旧键列及其约束。空库从种子直接写新结构。

### 3.5 审查支持与人工反馈（`review`）

| 表 | 关键字段 | 键、约束与说明 |
| --- | --- | --- |
| `reviewer_profile` | `project_id`、`user_id`、`recent_review_count`、`current_load`、`updated_at` | PK(`project_id,user_id`)；计数非负；只保存项目内候选人聚合指标 |
| `reviewer_file_experience` | `project_id`、`user_id`、`file_path`、`activity_count`、`last_active_at` | PK(`project_id,user_id,file_path`)；复合 FK 到档案；用多行表达文件经验，不在单列塞数组/Map |
| `reviewer_recommendation` | `recommendation_id`、`report_id`、`candidate_user_id`、`rank`、`match_score`、`experience_score`、`activity_score`、`load_score`、`reason_summary` | `recommendation_id` PK；`UNIQUE(report_id,candidate_user_id)`、`UNIQUE(report_id,rank)`；`rank > 0`；保存生成时依据快照，历史不足时不生成假行 |
| `risk_feedback` | `feedback_id`、`report_id`、`reviewer_user_id`、`verdict`、`comment`、`client_request_id`、`created_at` | `feedback_id` PK；`UNIQUE(reviewer_user_id,client_request_id)` 保证请求重放幂等；`verdict ∈ {EFFECTIVE,INEFFECTIVE,UNCERTAIN}`；只追加，不改 GitHub 审批 |
| `file_check` | `check_id`、`report_id`、`target_path`、`reviewer_user_id`、`verdict`、`note`、`client_request_id`、`created_at` | `check_id` PK；`UNIQUE(reviewer_user_id,client_request_id)`；`verdict ∈ {NEEDS_TESTS,NEEDS_CHANGE,NO_IMPACT,UNCERTAIN}`；追加保存改判；服务校验 `target_path` 是该固定报告的候选，不把核查结果继承给新报告 |

### 3.6 统计与导出（`insights`）

| 表 | 关键字段 | 键、约束与说明 |
| --- | --- | --- |
| `evaluation_report` | `report_id`、`project_id`、`report_type`、`status`、`period_start`、`period_end`、`rule_version_id`、`parameters`、`metrics`、`content_markdown`、`error_message`、`generated_by`、`idempotency_key`、`generated_at` | `report_id` PK；`UNIQUE(project_id,idempotency_key)`（空值除外）；`report_type ∈ {TREND,FEEDBACK_SUMMARY,EXPORT}`；`status ∈ {PENDING,RUNNING,READY,FAILED}`；`rule_version_id` 可空；任务未完成时 `metrics/content_markdown/generated_at` 可空；`parameters/metrics` 为不可变 JSONB 报告快照，不替代关系事实；`period_end >= period_start` |

## 4. 三范式说明

| 范式 | 落实方式 |
| --- | --- |
| 1NF | 字段原子；角色拆为成员关系行，OAuth scope 拆表，审查员文件经验拆行；JSONB 仅用于不可变报告参数/汇总正文，不存放需要外键关联的实体 |
| 2NF | 所有非主属性完全依赖整个复合主键：如 `cochange_relation` 的计数依赖 `(snapshot_id,source_path,target_path)` 全键；提交事实与快照选择拆成 `commit_record` / `snapshot_commit`，避免快照内重复提交属性 |
| 3NF | 非主属性不传递依赖：PR 易变 head/base 仅在 `pull_request_version`；仓库不在提交/PR/分析表中反复存储；权重只在 `rule_version`；关联比例、贡献与总分由键连接后计算，避免修改异常；凭证与普通用户资料分离 |

**受控派生值：** `snapshot_file_metric`、`cochange_relation` 是固定快照的分析索引，能从 `snapshot_commit + commit_file_change` 完整重建；`reviewer_recommendation` 保存生成时评分依据，`evaluation_report` 保存导出时结果。这些是不可变结果/缓存，不反向作为主数据编辑。

## 5. 分析类到关系模型映射

| 分析类 | 关系模型 / 视图 | 说明 |
| --- | --- | --- |
| User、ProjectMembership | `app_user`、`project_membership` | 身份与项目角色分离，支持同项目多角色 |
| Project、Repository | `project`、`repository` | 项目授权仓库，撤销保留历史 |
| PullRequest | `pull_request` + `pull_request_version` + `pull_request_version_file` | 最新版本与历史版本分离，支撑过期与版本对比 |
| Commit、ChangedFile | `commit_record`、`commit_file_change` | 提交与文件变化事实 |
| FileHistory | `snapshot_file_metric`（查询端口） | 固定快照下的修改次数与最近时间 |
| CoChangeRelation | `cochange_relation` + `snapshot_file_metric` | 只存共变更次数，比例即时计算 |
| AnalysisJob | `risk_analysis_job`、`analysis_request`（历史采集另有 `history_sync_job`） | 固定输入、状态、重试与放弃 |
| RiskAssessment、RiskFactor | `risk_assessment`、`risk_factor`、`v_risk_assessment_result` | 报告状态持久化，分数/权重贡献从固定输入派生 |
| RiskRuleSet、RuleVersion | `scoring_policy`、`risk_rule_set`、`rule_version` | 规则集与不可变版本，检查权重合法性 |
| ReviewerProfile | `reviewer_profile`、`reviewer_file_experience` | 项目内活跃/负载与文件经验 |
| ReviewerRecommendation | `reviewer_recommendation` | 固定报告上的候选排序与依据快照 |
| RiskFeedback | `risk_feedback`、`file_check` | 报告级有效性与逐文件核查分表保存，避免混合词表 |
| EvaluationReport | `evaluation_report` | 趋势、反馈统计、导出报告不可变快照 |

## 6. 未定项与测试边界

- 风险归一化阈值、等级分界、推荐公式权重仍待真实调研/实验确定；它们属于配置或领域策略，不改变本设计的外键与快照边界。
- 正式实现前必须用迁移在空 PostgreSQL 创建全部表并运行约束测试：重复同步、同一输入复用任务、并发只产出一份报告、过期状态、改判追加、权重和约束、越权不写库及迁移回滚。
- 不将原型 SQLite 的 JSON payload 表直接迁移为正式表；可复用其共变更/推荐算法和回归样本作为领域测试。
