"""文件共变更关联分析：标准库实现，供早期技术可行性验证。

定义：CoChange(A, B) = N(A,B) / N(A)，方向性关联。
当前版本仅用于课程实验；不等于静态依赖，也不声称预测缺陷。
"""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from typing import Iterable


from .history import collect_git_history, resolve
from .recommend import display, for_revision, recommend


def calculate_cochanges(
    commits: Iterable[dict],
    *,
    max_files_per_commit: int = 30,
    min_support: int = 2,
) -> dict:
    """统计每个文件被改次数及共变更次数。

    - 相同提交内文件去重。
    - 太大的提交被过滤（可能是自动格式化/生成造成的噪声）。
    - 返回可追溯的共同提交 SHA 及方向性条件频率。
    """
    if max_files_per_commit < 1 or min_support < 1:
        raise ValueError("max_files_per_commit 与 min_support 必须为正整数")

    file_counts: Counter[str] = Counter()
    pair_counts: Counter[tuple[str, str]] = Counter()
    witnesses: dict[tuple[str, str], list[str]] = {}
    seen: dict[str, tuple[str, ...]] = {}
    commit_times: dict[str, int] = {}
    skipped_large = 0
    accepted = 0

    for index, commit in enumerate(commits):
        if not isinstance(commit, dict):
            raise ValueError(f"Record {index + 1} must be an object")
        sha = commit.get("sha")
        if not isinstance(sha, str) or not sha.strip() or sha != sha.strip():
            raise ValueError(f"Record {index + 1} requires a stable SHA")
        files = commit.get("files")
        if not isinstance(files, list) or any(not isinstance(f, str) or not f for f in files):
            raise ValueError(f"Invalid files for {sha}")
        distinct = tuple(sorted(set(files)))
        if sha in seen:
            if seen[sha] != distinct:
                raise ValueError(f"Conflicting file lists for SHA {sha}")
            continue
        seen[sha] = distinct
        if "time" in commit:
            commit_times[sha] = int(commit["time"])
        if len(distinct) > max_files_per_commit:
            skipped_large += 1
            continue
        if not distinct:
            continue

        accepted += 1
        file_counts.update(distinct)

        for left, right in combinations(distinct, 2):
            pair_counts[(left, right)] += 1
            witnesses.setdefault((left, right), []).append(sha)

    directed: list[dict] = []
    for (left, right), support in pair_counts.items():
        if support < min_support:
            continue
        for source, target in ((left, right), (right, left)):
            directed.append({
                "source": source,
                "target": target,
                "support": support,
                "source_change_count": file_counts[source],
                "score": round(support / file_counts[source], 6),
                "commits": witnesses[(left, right)],
            })
    directed.sort(key=lambda x: (x["source"], -x["score"], -x["support"], x["target"]))
    return {
        "accepted_commits": accepted,
        "skipped_large_commits": skipped_large,
        "file_counts": dict(file_counts),
        "commit_times": commit_times,
        "relations": directed,
    }


def related_to(result: dict, filename: str, *, limit: int = 10) -> list[dict]:
    """查询给定文件指向其他文件的历史关联。"""
    rows = [r for r in result["relations"] if r["source"] == filename]
    return sorted(rows, key=lambda r: (-r["score"], -r["support"], r["target"]))[:limit]


def main() -> None:
    parser = argparse.ArgumentParser(description="ChangeScope 文件共变更分析原型")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", help="JSON 提交历史文件（人工构造的示例也可）")
    group.add_argument("--repo", help="本地 Git 仓库路径")
    query = parser.add_mutually_exclusive_group(required=True)
    query.add_argument("--file", help="查询单个源文件")
    query.add_argument("--pr-files", nargs="+", metavar="PATH", help="本次 PR 修改的全部路径")
    parser.add_argument("--ref", help="固定本地仓库的历史版本，例如 PR 的目标分支 SHA")
    parser.add_argument("--head", help="本地 PR 的源版本，用于核对候选路径。默认使用 --ref 或 HEAD")
    parser.add_argument("--github-repo", help="用于生成提交证据链接的 owner/name")
    parser.add_argument("--top", type=int, default=5, help="PR 候选文件数")
    parser.add_argument("--min-score", type=float, default=0, help="PR 候选最低关联比例")
    parser.add_argument("--limit", type=int, default=300, help="读取的 Git 提交数")
    parser.add_argument("--min-support", type=int, default=2)
    parser.add_argument("--max-files-per-commit", type=int, default=30)
    args = parser.parse_args()

    if args.input:
        if args.ref or args.head:
            parser.error("--ref 和 --head 只适用于 --repo")
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        commits = payload["commits"]
    else:
        base = resolve(args.repo, args.ref or "HEAD")
        commits = collect_git_history(args.repo, limit=args.limit, ref=base)

    result = calculate_cochanges(
        commits,
        max_files_per_commit=args.max_files_per_commit,
        min_support=args.min_support,
    )
    print(f"有效提交：{result['accepted_commits']}；过滤大提交：{result['skipped_large_commits']}")
    if args.pr_files:
        opts = dict(top=args.top, min_score=args.min_score, min_support=args.min_support)
        report = (for_revision(result, args.pr_files, args.repo, args.head or base, **opts)
                  if args.repo else recommend(result, args.pr_files, **opts))
        display(report, args.github_repo)
        return
    print(f"目标文件：{args.file}；历史修改次数：{result['file_counts'].get(args.file, 0)}")
    recommendations = related_to(result, args.file)
    if not recommendations:
        print("当前历史窗口及阈值下无符合条件的关联文件。")
        return
    for item in recommendations:
        print(
            f"{item['target']}: score={item['score']:.3f}, "
            f"共同修改={item['support']}次, "
            f"支持提交={','.join(item['commits'][:5])}"
        )


if __name__ == "__main__":
    main()
