# 在本地核查一个 PR 的关联文件

原型从目标分支的 Git 历史提取文件关系，向审查员推荐本次 PR 范围以外值得查看的文件。所有命令在仓库根目录执行，使用 Python 3.10+、Git 和 Python 标准库。无需 GitHub 凭证。

## 一分钟演示

```bash
python -m prototype.cochange --input examples/sample_git_history.json --pr-files src/auth.py src/permissions.py
python -m unittest discover -s tests -v
```

这份人工样例中，PR 已修改 `auth.py` 和 `permissions.py`。输出推荐 `src/api.py`（与 auth 在 6 次中共同修改 2 次，demo-02、demo-04）以及 `src/config.py`（与 permissions 在 6 次中共同修改 2 次，demo-05、demo-08）。两个已修改文件均不会出现在建议中。旧的单文件命令仍可使用：

```bash
python -m prototype.cochange --input examples/sample_git_history.json --file src/auth.py
```

## 用真实 Git 版本同步、分析、读取报告

下面是可在本项目克隆中执行的 PowerShell 示例，使用已合并的 PR #28。Git 中需要已有该合并提交及其父提交。数据库保存在已被 Git 忽略的本地目录中。

```powershell
New-Item -ItemType Directory -Force data/private | Out-Null
$db = "data/private/review.sqlite"
$base = git rev-parse "2dac048^1"
$head = git rev-parse "2dac048^2"
$s = python -m prototype.review --db $db sync --repo . --base $base | ConvertFrom-Json
$r = python -m prototype.review --db $db analyze --repo . --pr 28 --head $head --snapshot $s.snapshot_id | ConvertFrom-Json
python -m prototype.review --db $db show --id $r.report_id --repo . --base $base --head $head --github-repo weisi9188-dot/Software_Engineering_Project
```

在上述固定版本实际复跑，目标分支首次同步读入 26 条提交，再次同步新增 0 条。PR #28 涉及 18 个路径，默认阈值下没有范围以外的候选。保持 head 不变、用更新的目标分支版本核对原报告时，会显示 `已过期：base_sha`。课堂要展示有证据的推荐时，可以使用前面的人工样例。

- **同步历史**。同一克隆共享一个仓库标识。每个仓库内按 SHA 保存提交，同一快照重复同步新增 0 条。新的历史窗口复用已缓存的提交，只读取缺少的文件清单，再为该窗口重新统计文件对。当前没有实现逐对增量更新。
- **分析 PR**。通过 Git 的三点比较获得整个 PR 的路径。传入的 PR 编号是本地标签，调用者需提供正确的源、目标版本。推荐排除所有已变更路径，合并相同目标，保留每个来源的分母、共同修改次数和证据 SHA。默认按最强单项关联、该项支持次数、目标路径排序，取前 5 个。重复分析固定输入会返回相同报告。
- **查询报告**。文件核查报告保存 PR 的 head SHA、base SHA、历史快照、筛选规则版本和生成时间。`show --json` 导出完整证据及 Git 提交时间。提供两端当前版本时会核对是否过期。仅指定报告 ID 时可离线读取，界面显示“未核对当前版本”。输入新版本后重新分析会保留旧报告。
- **查证据**。真实完整 SHA 配合与输入仓库相符的 `--github-repo owner/name` 可生成提交链接。人工样例只显示样例编号。关联比例为历史频率，不代表缺陷概率。没有足够历史、无符合阈值的候选和本次无变更分别提示。

## 规则与边界

- 历史默认只看最近 300 次符合采集规则的非合并提交。忽略单次修改超过 30 个文件的提交，最小共同修改次数默认为 2。对单仓库 JSON 输入要求每条记录提供稳定 ID，重复 ID 若有不同文件集合会报错。
- Git 路径按 NUL 分隔。历史共变更保持原路径和 SHA。出报告前在固定 head 的文件树验证候选。对不存在的历史路径，沿最近 300 次第一父提交中唯一且内容未变的 Git 改名事件寻找现名，展示原路径和改名提交。无法确定或已经删除的路径跳过，再取前五。PR 自身涉及的重命名两端仍从候选排除。只有 JSON 提交列表的样例无法验证文件树，会标明限制。
- 历史采集见 `history.py`，计数见 `cochange.py`，PR 推荐见 `recommend.py`，SQLite 持久化见 `review_store.py`。SQLite 供受信任用户本地运行。在线系统仍需项目级鉴权、GitHub 同步、综合风险评分和性能验证，不能直接将本地命令暴露为多用户服务。
- 离线评估的固定输入、对照方法和结果见[公开仓库实验](../docs/experiments/file-recommendations.md)。

## 第五课演示逐文件核查

在仓库根目录运行 `python -m examples.file_check_demo`。演示在临时 Git 仓库生成一份报告，保留从 `old_api.py` 到 `api.py` 的提交依据，随后分别登记“需要补测”和“已查，无需改动”。数据为课堂构造样例，结束后自动清理。

使用自己的报告时，先从 `show` 输出中选一个真实候选路径。以下 PowerShell 示例沿用前文的数据库和报告变量：

```powershell
$report = python -m prototype.review --db $db show --id $r.report_id --json | ConvertFrom-Json
if ($report.analysis.candidates.Count -gt 0) {
    $file = $report.analysis.candidates[0].target
    python -m prototype.review --db $db check --id $r.report_id --file $file --reviewer demo-reviewer --verdict needs-tests --note "补边界测试"
    python -m prototype.review --db $db show --id $r.report_id --history
}
```

结论可选 `needs-tests`、`needs-change`、`no-impact`、`uncertain`。默认显示各人对各文件的最新记录，`--history` 显示历次改判。重复登记相同内容不会产生额外记录。核查属于指定版本的报告，保留旧报告不会把结论复制给新版本。操作者是本地填写的演示标识，尚未接入 GitHub 身份或审批。升级前生成的报告可以读取，需重新分析后才可登记核查。
