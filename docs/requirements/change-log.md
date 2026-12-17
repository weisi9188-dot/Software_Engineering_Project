# ChangeScope 需求变更记录

> 规则：任何 `FR` / `US` / `UC` / `NFR` 的新增、修改、取消或澄清，都先开一条 `[Change]` Issue（模板见 `.github/ISSUE_TEMPLATE/change_request.yml`），再提 PR 修改文档；合并后在此登记。
> 口头讨论、群聊结论和直接改文档都不算变更记录。已分配的编号不复用；取消的需求保留编号并标记 `Removed`。

## 1. 需求变更记录（CR）

| 变更编号 | 日期 | 类型 | 变更内容 | 影响范围 | 关联 Issue / PR | 评审人 | 目标版本 |
|---|---|---|---|---|---|---|---|
| CR-001 | 2026-12-03 | 文档修订 | 整理 SRS 1.0，记录组内评审、调研延期和组长发布授权 | SRS、评审记录、追溯矩阵、发布说明 | [Issue #27](https://github.com/weisi9188-dot/Software_Engineering_Project/issues/27) · [PR #28](https://github.com/weisi9188-dot/Software_Engineering_Project/pull/28) | 组内已评审，GitHub 同伴 Review 待补 | 1.0 |

CR-001 随关联交付 PR 合并生效。

## 2. 文档修订记录

| 日期 | 修订内容 | 涉及文档 | 是否改变需求基线 |
|---|---|---|---|
| 2026-11-26 | 首次整理完整需求、用例与验收指标，形成 SRS 0.9 候选稿 | `SRS_v1.0_候选稿.md`、`user-stories-index.md`、`requirements-traceability.md` | 否（候选稿） |
| 2026-12-03 | 统一权限矩阵与 FR-07/FR-08 的参与者口径；补充分析建模引用；建立需求变更通道与变更记录 | `SRS_v1.0_候选稿.md`、`README.md`、`analysis-modeling.md`、本文件 | 否（仍为候选稿） |
| 2026-12-03 | 按第 1 轮评审意见（D）修订：NFR-01/02 可测性、隐私与 OAuth 治理、AI 使用声明、用例粒度说明；补增量 DoD 与关键类 CRC | `SRS_v1.0_候选稿.md`、`ChangeScope_Design.md`、`analysis-modeling.md`、`SRS_review_record.md` | 否（仍为候选稿，编号与范围未变） |
| 2026-12-03 | 按 B/A 评审意见统一 FR-14/15 角色表述、补 FR-06/11 的 base SHA 规则，并同步 Issue #14/#15/#23 | `SRS_v1.0_候选稿.md`、`issue-drafts/US14.md`、`US15.md`、`US23.md`、`SRS_review_record.md` | 否（澄清与一致性修订，编号未变） |
| 2026-12-03 | 按小组确认整理 SRS 1.0，记录待补证据和第 3 课交付 | `SRS_v1.0.md`、`SRS_review_record.md`、`requirements-traceability.md`、发布说明 | 初始基线待合并和发布 |

## 3. 与 Release 的关系

- `v1.0` 发布时，Release 说明中应列出：SRS 版本、用例图版本、追溯矩阵版本，以及自上一版本以来的 CR 清单。
- 基线发布后的任何需求变化，都必须关联新的 `CR-xxx` Issue 与 PR，并在下一次 Release 说明中列出。
- 本文件只记录**已合并**的变更；未合并的申请保留在对应 Issue 中，不提前写入。

> 维护说明：上表保留当时的历史文件名。仓库精简后，原 25 份故事草稿与索引已合并为 [user-stories.md](user-stories.md)，调研文档合并说明见 [research/README.md](research/README.md)；这些整理不改变任何需求编号或验收口径。
